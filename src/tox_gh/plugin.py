"""GitHub Actions integration."""

from __future__ import annotations

import logging
import os
import pathlib
import re
import shutil
import sys
import threading
from typing import TYPE_CHECKING, Any, Final, cast

if sys.version_info >= (3, 12):
    from typing import override
else:
    from typing_extensions import override

from tox.config.loader.ini.factor import extend_factors
from tox.config.loader.memory import MemoryLoader
from tox.config.loader.section import Section
from tox.config.sets import ConfigSet
from tox.config.types import EnvList
from tox.execute import Outcome
from tox.plugin import impl
from virtualenv.discovery.py_info import PythonInfo

if TYPE_CHECKING:
    from tox.session.state import State
    from tox.tox_env.api import ToxEnv

_WILL_RUN_MULTIPLE_ENVS = False
_LOGGER: Final[logging.Logger] = logging.getLogger(__name__)


@impl
def tox_add_core_config(core_conf: ConfigSet, state: State) -> None:
    """
    Add core configuration flags.

    :param core_conf: the core configuration
    :param state: tox state object
    """
    global _WILL_RUN_MULTIPLE_ENVS  # ruff:ignore[global-statement] shared with tox_after_run_commands

    # https://docs.github.com/en/actions/reference/environment-variables#default-environment-variables
    core_conf.add_constant(
        keys="is_on_gh_action", desc="flag for running on Github", value=os.environ.get("GITHUB_ACTIONS") == "true"
    )
    if state.conf.options.command == "schema":
        # Passing base=[] makes tox read the project's base value before it can describe the schema.
        gh_config = state.conf.get_section_config(
            Section(None, "gh"), base=None, of_type=_GhActionsConfigSet, for_env=None
        )
        gh_config.add_config(
            keys="base",
            of_type=list[str],
            desc="inherit missing keys from these sections",
            default=[],
        )
        return

    bail_reason = None
    if not core_conf["is_on_gh_action"]:
        bail_reason = "tox is not running in GitHub Actions"
    # Commands without -e omit env from the parsed options. TOXENV still bypasses the GitHub mapping.
    elif getattr(state.conf.options, "env", os.environ.get("TOXENV", "")):
        bail_reason = f"envlist is explicitly given via {'TOXENV' if os.environ.get('TOXENV', '') else '-e flag'}"
    if bail_reason is not None:
        _LOGGER.debug("tox-gh won't override envlist because %s", bail_reason)
        return

    _LOGGER.warning("running tox-gh")
    gh_config = state.conf.get_section_config(Section(None, "gh"), base=[], of_type=_GhActionsConfigSet, for_env=None)
    python_mapping = cast("dict[str, EnvList]", gh_config["python"])

    python_version_keys = _get_python_version_keys()
    if (
        env_list := next((python_mapping[i] for i in python_version_keys if i in python_mapping), None)
    ) is not None:  # override the env_list core configuration with our values
        env_list = EnvList([env for expression in env_list for env in extend_factors(expression)])
        _LOGGER.warning("tox-gh set %s", ", ".join(env_list))
        state.conf.core.loaders.insert(0, MemoryLoader(env_list=env_list))
        _WILL_RUN_MULTIPLE_ENVS = len(env_list.envs) > 1
        if not os.environ.get("TOX_GH_MAJOR_MINOR", ""):
            os.environ["TOX_GH_MAJOR_MINOR"] = next(i for i in python_version_keys if i in python_mapping)


class _GhActionsConfigSet(ConfigSet):
    @override
    def register_config(self) -> None:
        self.add_config(
            "python",
            of_type=dict[str, EnvList],
            default={},
            desc="python version to mapping",
        )


def _get_python_version_keys() -> list[str]:
    if os.environ.get("TOX_GH_MAJOR_MINOR", ""):
        major_minor_version = os.environ["TOX_GH_MAJOR_MINOR"]
        # a freethreaded version such as 3.14t falls back to 3.14, as it does when detected
        if _FREETHREADED_VERSION.fullmatch(major_minor_version):
            keys = [major_minor_version, major_minor_version[:-1], major_minor_version.split(".")[0]]
        # a PyPy version such as pypy3.13 falls back to pypy-3.13, pypy-3 and pypy3, as it does when detected
        elif match := _PYPY_VERSION.fullmatch(major_minor_version):
            major = match["major"]
            keys = [major_minor_version, f"pypy-{match['version']}", f"pypy-{major}", f"pypy{major}"]
        else:
            keys = [major_minor_version, major_minor_version.split(".")[0]]
        return list(dict.fromkeys(keys))
    python_exe = shutil.which("python") or sys.executable
    if (info := PythonInfo.from_exe(exe=python_exe)) is None:
        msg = f"failed to detect Python version from {python_exe}, set TOX_GH_MAJOR_MINOR environment variable"
        raise RuntimeError(msg)
    major_version = str(info.version_info[0])
    major_minor_version = ".".join([str(i) for i in info.version_info[:2]])
    if info.implementation == "PyPy":
        return [f"pypy-{major_minor_version}", f"pypy-{major_version}", f"pypy{major_version}"]
    if hasattr(sys, "pyston_version_info"):  # Pyston
        return [f"piston-{major_minor_version}", f"pyston-{major_version}"]
    if getattr(info, "free_threaded", False):
        return [f"{major_minor_version}t", major_minor_version, major_version]
    return [major_minor_version, major_version]


_FREETHREADED_VERSION: Final[re.Pattern[str]] = re.compile(r"\d+\.\d+t")
_PYPY_VERSION: Final[re.Pattern[str]] = re.compile(
    r"""
    pypy-?              # setup-python accepts both pypy3.13 and pypy-3.13
    (?P<version>
        (?P<major>\d+)  # major version
        (?:\.\d+)?      # optional minor version
    )
    (?:-.+)?            # optional PyPy release or nightly suffix, such as -v7.3.20
    """,
    re.VERBOSE,
)


_STATE: Final[threading.local] = threading.local()


@impl
def tox_on_install(tox_env: ToxEnv, arguments: Any, section: str, of_type: str) -> None:  # ruff:ignore[any-type, unused-function-parameter] tox's hook spec fixes the signature
    """
    Run before installing to prepare an environment.

    :param tox_env: the tox environment
    :param arguments: installation arguments
    :param section: section of the installation
    :param of_type: type of the installation
    """
    # the provisioned tox runs before any hook could close a group, so its output would land inside this one
    if (
        tox_env.core["is_on_gh_action"]
        and tox_env.name != tox_env.core["provision_tox_env"]
        and not getattr(_STATE, "installing", False)
    ):
        _STATE.installing = True
        _workflow_command(tox_env, "::group::tox:install")


def _workflow_command(tox_env: ToxEnv, command: str) -> None:
    # tox p buffers each environment's output until it ends, so the command must go to that same buffer
    print(command, file=tox_env.log_handler.stdout, flush=True)


@impl
def tox_before_run_commands(tox_env: ToxEnv) -> None:
    """
    Run logic before tox run commands.

    :param tox_env: the tox environment
    """
    if tox_env.core["is_on_gh_action"]:
        _end_install_group(tox_env)
        # Always open the test execution group
        _workflow_command(tox_env, f"::group::tox:{tox_env.name}")


def _end_install_group(tox_env: ToxEnv) -> None:
    # lock-based runners may run commands without an install, so the group may not be open
    if getattr(_STATE, "installing", False):
        _STATE.installing = False
        _workflow_command(tox_env, "::endgroup::")


@impl
def tox_after_run_commands(tox_env: ToxEnv, exit_code: int, outcomes: list[Outcome]) -> None:  # ruff:ignore[unused-function-parameter] tox's hook spec fixes the signature
    """
    Run logic before after run commands.

    :param tox_env: the tox environment
    :param exit_code: command exit code
    :param outcomes: list of outcomes
    """
    if tox_env.core["is_on_gh_action"]:
        _workflow_command(tox_env, "::endgroup::")
        if _WILL_RUN_MULTIPLE_ENVS:
            _write_to_summary(success=exit_code == Outcome.OK, message=tox_env.name)


def _write_to_summary(*, success: bool, message: str) -> None:
    # GITHUB_STEP_SUMMARY is only set inside a GitHub Actions step, so elsewhere there is no summary to write to.
    if not (summary_path := os.getenv("GITHUB_STEP_SUMMARY", "")):
        return
    success_str = ":white_check_mark:" if success else ":negative_squared_cross_mark:"
    with pathlib.Path(summary_path).open("a+", encoding="utf-8") as summary_file:
        print(f"{success_str}: {message}", file=summary_file)


@impl
def tox_env_teardown(tox_env: ToxEnv) -> None:
    """
    Close the install group of an environment that ends without running its commands.

    :param tox_env: the tox environment
    """
    # with --notest, or when the setup fails, tox_before_run_commands never runs to close the group
    if tox_env.core["is_on_gh_action"]:
        _end_install_group(tox_env)


__all__: list[str] = []
