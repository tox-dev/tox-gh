from __future__ import annotations

import json
import os
import re
import sys
from typing import TYPE_CHECKING, Final

import pytest
from virtualenv.discovery.py_info import PythonInfo

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from pytest_mock import MockerFixture
    from tox.pytest import MonkeyPatch, ToxProjectCreator


@pytest.fixture(autouse=True)
def _clear_env_var(monkeypatch: MonkeyPatch) -> Iterator[None]:
    monkeypatch.delenv("TOX_GH_MAJOR_MINOR", raising=False)
    yield
    # the plugin exports the variable itself, and tox's environment check runs before monkeypatch restores it
    os.environ.pop("TOX_GH_MAJOR_MINOR", None)


@pytest.fixture
def summary_output_path(monkeypatch: MonkeyPatch, tmp_path: Path) -> Path:
    path = tmp_path / "gh_out"
    path.touch()
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(path))
    return path


def test_gh_not_in_actions(monkeypatch: MonkeyPatch, tox_project: ToxProjectCreator) -> None:
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    result = tox_project({"tox.ini": "[testenv]\npackage=skip"}).run("-vv")
    result.assert_success()
    assert "tox-gh won't override envlist because tox is not running in GitHub Actions" in result.out


def test_gh_not_in_actions_quiet(monkeypatch: MonkeyPatch, tox_project: ToxProjectCreator) -> None:
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    result = tox_project({"tox.ini": "[testenv]\npackage=skip"}).run()
    result.assert_success()
    assert "tox-gh won't override envlist because tox is not running in GitHub Actions" not in result.out


def test_gh_e_flag_set(monkeypatch: MonkeyPatch, tox_project: ToxProjectCreator) -> None:
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    monkeypatch.delenv("TOXENV", raising=False)
    result = tox_project({"tox.ini": "[testenv]\npackage=skip"}).run("-e", "py", "-vv")
    result.assert_success()
    assert "tox-gh won't override envlist because envlist is explicitly given via -e flag" in result.out


def test_gh_toxenv_set(monkeypatch: MonkeyPatch, tox_project: ToxProjectCreator) -> None:
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    monkeypatch.setenv("TOXENV", "py")
    result = tox_project({"tox.ini": "[testenv]\npackage=skip"}).run("-vv")
    result.assert_success()
    assert "tox-gh won't override envlist because envlist is explicitly given via TOXENV" in result.out


def test_gh_no_matching_python_mapping(monkeypatch: MonkeyPatch, tox_project: ToxProjectCreator) -> None:
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    monkeypatch.delenv("TOXENV", raising=False)
    result = tox_project({"tox.ini": "[testenv]\npackage=skip\n[gh]\npython=\n    0=a"}).run()
    result.assert_success()
    assert "running tox-gh" in result.out
    assert "tox-gh set" not in result.out


@pytest.mark.parametrize(
    ("command", "toxenv", "expected"),
    [
        pytest.param("list", "", "ci -> [no description]", id="list"),
        pytest.param("depends", "", "Execution order: ci", id="depends"),
        pytest.param("list", "explicit", "local -> [no description]", id="list-bypass"),
        pytest.param("depends", "explicit", "Execution order: local", id="depends-bypass"),
    ],
)
def test_gh_commands_without_env_option(
    monkeypatch: MonkeyPatch, tox_project: ToxProjectCreator, command: str, toxenv: str, expected: str
) -> None:
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    monkeypatch.setenv("TOX_GH_MAJOR_MINOR", "3.12")
    monkeypatch.setenv("TOXENV", toxenv)
    result = tox_project({
        "tox.ini": "[tox]\nenv_list = local\n[testenv]\npackage = skip\n[gh]\npython =\n    3.12 = ci"
    }).run(command)
    result.assert_success()
    assert expected in result.out.splitlines()


@pytest.mark.parametrize(
    ("github_actions", "toxenv", "config"),
    [
        pytest.param("", "", 'env_list = ["py"]', id="no-section"),
        pytest.param("", "", '[gh]\nbase = "https://github.com"', id="non-list-base"),
        pytest.param("true", "", '[gh.python]\n"3" = ["ci"]', id="github-actions"),
        pytest.param("true", "explicit", '[gh.python]\n"3" = ["ci"]', id="github-actions-toxenv"),
    ],
)
def test_gh_schema(
    monkeypatch: MonkeyPatch, tox_project: ToxProjectCreator, github_actions: str, toxenv: str, config: str
) -> None:
    monkeypatch.setenv("GITHUB_ACTIONS", github_actions)
    monkeypatch.setenv("TOXENV", toxenv)
    result = tox_project({"tox.toml": config}).run("schema", "--strict")
    result.assert_success()

    section = json.loads(result.out)["properties"]["gh"]
    assert section["additionalProperties"] is False
    assert set(section["properties"]) == {"python", "base"}
    assert "TOX_GH_MAJOR_MINOR" not in os.environ


@pytest.mark.parametrize(
    ("github_actions", "toxenv", "args"),
    [
        pytest.param("", "", ("list",), id="local"),
        pytest.param("true", "py", ("list",), id="toxenv"),
        pytest.param("true", "", ("config", "-e", "py"), id="e-flag"),
    ],
)
def test_gh_inactive_does_not_load_gh_section(
    monkeypatch: MonkeyPatch,
    tox_project: ToxProjectCreator,
    github_actions: str,
    toxenv: str,
    args: tuple[str, ...],
) -> None:
    monkeypatch.setenv("GITHUB_ACTIONS", github_actions)
    monkeypatch.setenv("TOXENV", toxenv)
    result = tox_project({
        "tox.toml": (
            'env_list = ["py"]\n'
            '[gh]\nbase = "https://github.com"\n'
            '[env.py]\npackage = "skip"\n'
            'description = { replace = "ref", of = ["gh", "base"] }\n'
        )
    }).run(*args)
    result.assert_success()
    assert "https://github.com" in result.out


@pytest.mark.parametrize(
    "version_env",
    [
        pytest.param(f"{sys.version_info.major}.{sys.version_info.minor}", id="env-var"),
        pytest.param("", id="detected"),
    ],
)
def test_gh_ok(
    monkeypatch: MonkeyPatch,
    mocker: MockerFixture,
    tox_project: ToxProjectCreator,
    summary_output_path: Path,
    version_env: str,
) -> None:
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    monkeypatch.setenv("PATH", "")
    monkeypatch.setenv("TOX_GH_MAJOR_MINOR", version_env)
    monkeypatch.delenv("TOXENV", raising=False)
    ini = f"""
    [testenv]
    package = editable
    deps = -r empty.txt
    [gh]
    python =
        {sys.version_info[0]} = a, b
    """
    result = tox_project({"tox.ini": ini, "empty.txt": ""}).run()
    result.assert_success()
    assert _group_lines(result.out) == [
        "ROOT: running tox-gh",
        "ROOT: tox-gh set a, b",
        "::group::tox:install",
        "a: install_deps> python -I -m pip install -r empty.txt",
        mocker.ANY,  # pip install setuptools wheel
        mocker.ANY,  # .pkg: _optional_hooks
        mocker.ANY,  # .pkg: get_requires_for_build_editable
        ".pkg: freeze> python ... freeze --all",
        mocker.ANY,  # freeze list
        mocker.ANY,  # .pkg: build_editable
        mocker.ANY,  # a: install_package
        "a: freeze> python ... freeze --all",
        mocker.ANY,  # freeze list
        "::endgroup::",
        "::group::tox:a",
        "::endgroup::",
        mocker.ANY,  # a finished
        "::group::tox:install",
        "b: install_deps> python -I -m pip install -r empty.txt",
        mocker.ANY,  # b: install_package
        "b: freeze> python ... freeze --all",
        mocker.ANY,  # freeze list
        "::endgroup::",
        "::group::tox:b",
        "::endgroup::",
        mocker.ANY,  # a status
        mocker.ANY,  # b status
        mocker.ANY,  # outcome
    ]

    assert "a: OK" in result.out
    assert "b: OK" in result.out

    summary_text = summary_output_path.read_text(encoding="utf-8")
    assert ":white_check_mark:: a" in summary_text
    assert ":white_check_mark:: b" in summary_text


def _group_lines(output: str) -> list[str]:
    # The Python flags and quoting used to launch pip vary by tox version and platform.
    return [_FREEZE.sub(": freeze> python ... freeze --all", line) for line in output.splitlines()]


_FREEZE: Final[re.Pattern[str]] = re.compile(r": freeze> python .+ freeze --all$")


def test_gh_fail(
    monkeypatch: MonkeyPatch, mocker: MockerFixture, tox_project: ToxProjectCreator, summary_output_path: Path
) -> None:
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    monkeypatch.delenv("TOXENV", raising=False)
    ini = f"""
    [testenv]
    package = skip
    commands = python -c exit(1)
    [gh]
    python =
        {sys.version_info[0]} = a, b
    """
    result = tox_project({"tox.ini": ini}).run()
    result.assert_failed()

    assert _group_lines(result.out) == [
        "ROOT: running tox-gh",
        "ROOT: tox-gh set a, b",
        "::group::tox:install",
        "a: freeze> python ... freeze --all",
        mocker.ANY,  # freeze list
        "::endgroup::",
        "::group::tox:a",
        mocker.ANY,  # "a: commands[0]> python -c 'exit(1)'", but without the quotes on Windows.
        mocker.ANY,  # process details
        "::endgroup::",
        mocker.ANY,  # a finished
        "::group::tox:install",
        "b: freeze> python ... freeze --all",
        mocker.ANY,  # freeze list
        "::endgroup::",
        "::group::tox:b",
        mocker.ANY,  # "b: commands[0]> python -c 'exit(1)'", but without the quotes on Windows.
        mocker.ANY,  # b process details
        "::endgroup::",
        mocker.ANY,  # a status
        mocker.ANY,  # b status
        mocker.ANY,  # outcome
    ]

    assert "a: FAIL code 1" in result.out
    assert "b: FAIL code 1" in result.out

    summary_text = summary_output_path.read_text(encoding="utf-8")
    assert ":negative_squared_cross_mark:: a" in summary_text
    assert ":negative_squared_cross_mark:: b" in summary_text


def test_gh_notest_closes_install_group(
    monkeypatch: MonkeyPatch, mocker: MockerFixture, tox_project: ToxProjectCreator
) -> None:
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    monkeypatch.delenv("TOXENV", raising=False)
    ini = f"""
    [testenv]
    package = skip
    [gh]
    python =
        {sys.version_info[0]} = a, b
    """
    result = tox_project({"tox.ini": ini}).run("r", "--notest")
    result.assert_success()

    assert _group_lines(result.out) == [
        "ROOT: running tox-gh",
        "ROOT: tox-gh set a, b",
        "::group::tox:install",
        "a: freeze> python ... freeze --all",
        mocker.ANY,  # freeze list
        "::endgroup::",
        mocker.ANY,  # a finished
        "::group::tox:install",
        "b: freeze> python ... freeze --all",
        mocker.ANY,  # freeze list
        "::endgroup::",
        mocker.ANY,  # a status
        mocker.ANY,  # b status
        mocker.ANY,  # outcome
    ]


@pytest.mark.parametrize("name", ["a", "b"])
def test_gh_parallel_groups_wrap_env_output(
    monkeypatch: MonkeyPatch, tox_project: ToxProjectCreator, name: str
) -> None:
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    monkeypatch.delenv("TOXENV", raising=False)
    ini = f"""
    [testenv]
    package = skip
    commands = python show.py {{env_name}}
    [gh]
    python =
        {sys.version_info[0]} = a, b
    """
    # a script keeps the command free of quoting, which differs between POSIX and Windows
    result = tox_project({"tox.ini": ini, "show.py": "import sys\nprint('output of', sys.argv[1])\n"}).run("p")
    result.assert_success()

    lines = _group_lines(result.out)
    at = lines.index(f"{name}: freeze> python ... freeze --all")
    # the line after the freeze command lists the seeded packages, whose versions vary
    assert lines[at - 1 : at + 1] + lines[at + 2 : at + 7] == [
        "::group::tox:install",
        f"{name}: freeze> python ... freeze --all",
        "::endgroup::",
        f"::group::tox:{name}",
        f"{name}: commands[0]> python show.py {name}",
        f"output of {name}",
        "::endgroup::",
    ]


def test_gh_install_fail_closes_install_group(
    monkeypatch: MonkeyPatch, mocker: MockerFixture, tox_project: ToxProjectCreator
) -> None:
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    monkeypatch.setenv("PIP_NO_INDEX", "1")
    monkeypatch.delenv("TOXENV", raising=False)
    ini = f"""
    [testenv]
    package = skip
    [testenv:a]
    deps = tox-gh-missing-dependency
    [gh]
    python =
        {sys.version_info[0]} = a, b
    """
    result = tox_project({"tox.ini": ini}).run()
    result.assert_failed()

    assert _group_lines(result.out) == [
        "ROOT: running tox-gh",
        "ROOT: tox-gh set a, b",
        "::group::tox:install",
        "a: install_deps> python -I -m pip install tox-gh-missing-dependency",
        mocker.ANY,  # a: exit 1
        "::endgroup::",
        mocker.ANY,  # a finished
        "::group::tox:install",
        "b: freeze> python ... freeze --all",
        mocker.ANY,  # freeze list
        "::endgroup::",
        "::group::tox:b",
        "::endgroup::",
        mocker.ANY,  # a status
        mocker.ANY,  # b status
        mocker.ANY,  # outcome
    ]


def test_gh_provision_opens_no_install_group(monkeypatch: MonkeyPatch, tox_project: ToxProjectCreator) -> None:
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    monkeypatch.setenv("PIP_NO_INDEX", "1")
    monkeypatch.delenv("TOXENV", raising=False)
    ini = """
    [tox]
    requires = tox-gh-missing-dependency
    [testenv]
    package = skip
    """
    result = tox_project({"tox.ini": ini}).run("r")
    result.assert_failed()

    provision_install = "install_deps> python -I -m pip install tox tox-gh-missing-dependency"
    assert (provision_install in result.out, "::group::tox:install" in result.out) == (True, False)


def test_gh_single_env_ok(monkeypatch: MonkeyPatch, tox_project: ToxProjectCreator, summary_output_path: Path) -> None:
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    monkeypatch.delenv("TOXENV", raising=False)
    ini = f"""
    [testenv]
    package = editable
    [gh]
    python =
        {sys.version_info[0]} = a
    """
    tox_project({"tox.ini": ini}).run().assert_success()

    summary_text = summary_output_path.read_text(encoding="utf-8")
    assert len(summary_text) == 0


def test_gh_expands_toml_factors(
    monkeypatch: MonkeyPatch, tox_project: ToxProjectCreator, summary_output_path: Path
) -> None:
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    monkeypatch.delenv("TOXENV", raising=False)
    version = f"{sys.version_info.major}.{sys.version_info.minor}"
    project = tox_project({
        "tox.toml": f"""
            [tox]
            env_list = [{{ product = [["unit", "lint"], ["{version}"]] }}]

            [env_run_base]
            package = "skip"

            [gh.python]
            "{version}" = ["{{unit,lint}}-{version}"]
            """,
    })
    result = project.run()
    result.assert_success()
    assert f"ROOT: tox-gh set unit-{version}, lint-{version}" in result.out
    assert f"unit-{version}: OK" in result.out
    assert f"lint-{version}: OK" in result.out
    assert summary_output_path.read_text(encoding="utf-8").splitlines() == [
        f":white_check_mark:: unit-{version}",
        f":white_check_mark:: lint-{version}",
    ]


@pytest.mark.parametrize(
    ("free_threaded", "expected"),
    [
        pytest.param(True, "threaded", id="freethreaded"),
        pytest.param(False, "standard", id="standard"),
    ],
)
def test_freethreaded_python_detection(
    monkeypatch: MonkeyPatch,
    mocker: MockerFixture,
    tox_project: ToxProjectCreator,
    *,
    free_threaded: bool,
    expected: str,
) -> None:
    monkeypatch.delenv("TOX_GH_MAJOR_MINOR", raising=False)
    mock_info = mocker.create_autospec(
        PythonInfo,
        instance=True,
        version_info=(3, 13, 1, "final", 0),
        implementation="CPython",
        free_threaded=free_threaded,
    )
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    mocker.patch.object(PythonInfo, "from_exe", autospec=True, return_value=mock_info)
    result = tox_project({
        "tox.ini": "[testenv]\npackage=skip\n[gh]\npython=\n    3.13t=threaded\n    3.13=standard"
    }).run("-l")
    result.assert_success()
    assert f"tox-gh set {expected}" in result.out


@pytest.mark.parametrize(
    ("major_minor", "ini_python", "expected"),
    [
        pytest.param("3.14t", "3.14t=threaded\n    3.14=standard\n    3=major", "threaded", id="freethreaded-key"),
        pytest.param("3.14t", "3.14=standard\n    3=major", "standard", id="freethreaded-falls-back-to-minor"),
        pytest.param("3.14", "3.14t=threaded\n    3.14=standard\n    3=major", "standard", id="standard"),
        pytest.param("3.14t", "3=major", "major", id="freethreaded-falls-back-to-major"),
        pytest.param("pypy-3.13", "pypy3=legacy", "legacy", id="pypy-falls-back-to-legacy-major"),
        pytest.param("pypy-3", "pypy3=legacy", "legacy", id="pypy-major-falls-back-to-legacy-major"),
        pytest.param(
            "pypy-3.13",
            "pypy-3.13=minor\n    pypy-3=major\n    pypy3=legacy",
            "minor",
            id="pypy-prefers-minor",
        ),
        pytest.param("pypy-3.13", "pypy-3=major\n    pypy3=legacy", "major", id="pypy-prefers-major"),
        pytest.param("pypy3.13", "pypy-3.13=minor\n    pypy3=legacy", "minor", id="pypy-without-dash-finds-minor"),
        pytest.param("pypy3.13", "pypy-3=major\n    pypy3=legacy", "major", id="pypy-without-dash-finds-major"),
        pytest.param("pypy-3.13-v7.3.20", "pypy-3.13=minor", "minor", id="pypy-release-falls-back-to-minor"),
        pytest.param("pypy3.13-nightly", "pypy-3=major", "major", id="pypy-nightly-falls-back-to-major"),
    ],
)
def test_major_minor_env_var_fallback(
    monkeypatch: MonkeyPatch, tox_project: ToxProjectCreator, major_minor: str, ini_python: str, expected: str
) -> None:
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    monkeypatch.setenv("TOX_GH_MAJOR_MINOR", major_minor)
    result = tox_project({"tox.ini": f"[testenv]\npackage=skip\n[gh]\npython=\n    {ini_python}"}).run("-l")
    result.assert_success()
    assert f"tox-gh set {expected}" in result.out


def test_python_detection_fails(
    monkeypatch: MonkeyPatch, mocker: MockerFixture, tox_project: ToxProjectCreator
) -> None:
    monkeypatch.delenv("TOX_GH_MAJOR_MINOR", raising=False)
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    mocker.patch.object(PythonInfo, "from_exe", autospec=True, return_value=None)
    with pytest.raises(RuntimeError, match="failed to detect Python version"):
        tox_project({"tox.ini": "[testenv]\npackage=skip\n[gh]\npython=\n    3=selected"}).run()


def test_override_sets_tox_gh_major_minor(monkeypatch: MonkeyPatch, tox_project: ToxProjectCreator) -> None:
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    monkeypatch.delenv("TOXENV", raising=False)
    ini = f"""
    [testenv]
    package = skip
    [gh]
    python =
        {sys.version_info[0]}.{sys.version_info[1]} = a
    """
    result = tox_project({"tox.ini": ini}).run()
    result.assert_success()
    assert "tox-gh set a" in result.out
    assert os.environ.get("TOX_GH_MAJOR_MINOR") == f"{sys.version_info[0]}.{sys.version_info[1]}"


def test_gh_single_env_fail(
    monkeypatch: MonkeyPatch, tox_project: ToxProjectCreator, summary_output_path: Path
) -> None:
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    monkeypatch.delenv("TOXENV", raising=False)
    ini = f"""
    [testenv]
    package = skip
    commands = python -c exit(1)
    [gh]
    python =
        {sys.version_info[0]} = a
    """
    tox_project({"tox.ini": ini}).run().assert_failed()

    summary_text = summary_output_path.read_text(encoding="utf-8")
    assert len(summary_text) == 0
