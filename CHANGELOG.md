# Changelog

<!-- towncrier release notes start -->

<a name="release-1-9-9"></a>

## 1.9.9 (2026-12-15)

<a name="release-1-9-9-packaging"></a>

### Packaging

- Distribution packagers can set `PYTHON_SBOM_DISABLE=1` to build wheels without installing `python-sbom`
  ([#372](https://github.com/tox-dev/tox-gh/pull/372)) by [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-9-8"></a>

## 1.9.8 (2026-12-14)

<a name="release-1-9-8-fixed"></a>

### Fixed

- `tox schema` now always includes the `gh` section and emits valid JSON in GitHub Actions
  ([#368](https://github.com/tox-dev/tox-gh/pull/368)) by [@cosmoh8sgrass](https://github.com/cosmoh8sgrass) and
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-9-7"></a>

## 1.9.7 (2026-12-11)

<a name="release-1-9-7-fixed"></a>

### Fixed

- `tox list` and `tox depends` no longer crash in GitHub Actions ([#367](https://github.com/tox-dev/tox-gh/pull/367)) by
  [@levox00](https://github.com/levox00) and [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-9-6"></a>

## 1.9.6 (2026-12-09)

<a name="release-1-9-6-fixed"></a>

### Fixed

- With `tox p`, each log group now wraps its environment's output instead of showing up empty before it
  ([#363](https://github.com/tox-dev/tox-gh/pull/363)) by [@vinilpolepalli](https://github.com/vinilpolepalli) and
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-9-5"></a>

## 1.9.5 (2026-12-06)

<a name="release-1-9-5-fixed"></a>

### Fixed

- Close the `tox:install` log group when an environment ends without running its commands, with `--notest` or after a
  failed install, and open none for the provision environment; before, the rest of the run, the final report included,
  stayed inside that group ([#361](https://github.com/tox-dev/tox-gh/pull/361)) by
  [@vinilpolepalli](https://github.com/vinilpolepalli) and [@gaborbernat](https://github.com/gaborbernat).
- Fall back to the standard version key when `TOX_GH_MAJOR_MINOR` names a freethreaded version: `3.14t` now tries `3.14`
  before `3`, as automatic detection already did ([#362](https://github.com/tox-dev/tox-gh/pull/362)) by
  [@vinilpolepalli](https://github.com/vinilpolepalli) and [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-9-4"></a>

## 1.9.4 (2026-11-18)

<a name="release-1-9-4-packaging"></a>

### Packaging

- Every wheel now carries a [PEP 770](https://peps.python.org/pep-0770/) CycloneDX SBOM in its `.dist-info/sboms`
  directory, written at build time by [python-sbom](https://github.com/tox-dev/python-sbom)
  ([#337](https://github.com/tox-dev/tox-gh/pull/337)) by [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-9-3"></a>

## 1.9.3 (2026-11-06)

<a name="release-1-9-3-fixed"></a>

### Fixed

- Expand factor expressions in `[gh.python]` environment lists so each matching environment runs
  ([#330](https://github.com/tox-dev/tox-gh/pull/330)) by [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-9-2"></a>

## 1.9.2 (2026-11-04)

<a name="release-1-9-1"></a>

## 1.9.1 (2026-10-27)

<a name="release-1-9-1-fixed"></a>

### Fixed

- Fix repository links in the PyPI project description ([#310](https://github.com/tox-dev/tox-gh/pull/310)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-9-0"></a>

## 1.9.0 (2026-10-10)

<a name="release-1-9-0-added"></a>

### Added

- Require Python 3.11 ([#305](https://github.com/tox-dev/tox-gh/pull/305)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-9-0-changes"></a>

### Changes

- Use Python 3.15 by default ([#305](https://github.com/tox-dev/tox-gh/pull/305)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-8-0"></a>

## 1.8.0 (2026-07-21)

<a name="release-1-8-0-added"></a>

### Added

- Support Python 3.15 ([#282](https://github.com/tox-dev/tox-gh/pull/282)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-8-0-fixed"></a>

### Fixed

- Report an error when the Python version cannot be detected ([#246](https://github.com/tox-dev/tox-gh/pull/246)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-8-0-documentation"></a>

### Documentation

- Add tox.ini configuration examples ([#246](https://github.com/tox-dev/tox-gh/pull/246)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-7-1"></a>

## 1.7.1 (2026-02-23)

<a name="release-1-7-1-documentation"></a>

### Documentation

- Organize the README by task and reference ([#238](https://github.com/tox-dev/tox-gh/pull/238)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-7-0"></a>

## 1.7.0 (2026-02-23)

<a name="release-1-7-0-added"></a>

### Added

- Detect free-threaded Python variants ([#236](https://github.com/tox-dev/tox-gh/pull/236)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-7-0-fixed"></a>

### Fixed

- Persist Python version keys for provisioned subprocesses ([#237](https://github.com/tox-dev/tox-gh/pull/237)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-6-1"></a>

## 1.6.1 (2025-12-12)

<a name="release-1-6-1-fixed"></a>

### Fixed

- Handle runners that bypass the tox_on_install hook ([#222](https://github.com/tox-dev/tox-gh/pull/222)) by
  [@huynguyengl99](https://github.com/huynguyengl99).

<a name="release-1-6-1-documentation"></a>

### Documentation

- Show Python 3.14 and 3.14t in the examples ([#210](https://github.com/tox-dev/tox-gh/pull/210)) by
  [@cclauss](https://github.com/cclauss).

<a name="release-1-6-0"></a>

## 1.6.0 (2025-10-09)

<a name="release-1-6-0-added"></a>

### Added

- Support Python 3.14 ([#209](https://github.com/tox-dev/tox-gh/pull/209)) by
  [@gaborbernat](https://github.com/gaborbernat).
- End support for Python 3.9 ([#209](https://github.com/tox-dev/tox-gh/pull/209)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-5-0"></a>

## 1.5.0 (2025-01-16)

<a name="release-1-5-0-changes"></a>

### Changes

- Omit the GitHub summary when only one tox environment runs ([#166](https://github.com/tox-dev/tox-gh/pull/166)) by
  [@kemzeb](https://github.com/kemzeb) and [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-4-4"></a>

## 1.4.4 (2024-10-10)

<a name="release-1-4-4-documentation"></a>

### Documentation

- Add a minimal configuration example ([#145](https://github.com/tox-dev/tox-gh/pull/145)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-4-3"></a>

## 1.4.3 (2024-10-10)

<a name="release-1-4-3-documentation"></a>

### Documentation

- Simplify the configuration example ([#144](https://github.com/tox-dev/tox-gh/pull/144)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-4-2"></a>

## 1.4.2 (2024-10-10)

<a name="release-1-4-2-documentation"></a>

### Documentation

- Use tox.toml in the configuration example ([#143](https://github.com/tox-dev/tox-gh/pull/143)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-4-1"></a>

## 1.4.1 (2024-09-17)

<a name="release-1-4-1-documentation"></a>

### Documentation

- Update the Python environment mapping example by [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-4-0"></a>

## 1.4.0 (2024-09-17)

<a name="release-1-4-0-added"></a>

### Added

- Allow the Python major and minor version to be set before environment selection
  ([#134](https://github.com/tox-dev/tox-gh/pull/134)) by [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-3-3"></a>

## 1.3.3 (2024-09-08)

<a name="release-1-3-3-added"></a>

### Added

- Support Python 3.13 ([#128](https://github.com/tox-dev/tox-gh/pull/128)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-3-2"></a>

## 1.3.2 (2024-06-22)

<a name="release-1-3-1"></a>

## 1.3.1 (2023-07-25)

<a name="release-1-3-1-fixed"></a>

### Fixed

- Avoid a warning when tox-gh selects the configured environments ([#77](https://github.com/tox-dev/tox-gh/pull/77)) by
  [@nedbat](https://github.com/nedbat).

<a name="release-1-3-0"></a>

## 1.3.0 (2023-07-23)

<a name="release-1-3-0-changes"></a>

### Changes

- Collapse installation preliminaries in the GitHub Actions log ([#75](https://github.com/tox-dev/tox-gh/pull/75)) by
  [@nedbat](https://github.com/nedbat).

<a name="release-1-2-0"></a>

## 1.2.0 (2023-06-11)

<a name="release-1-2-0-added"></a>

### Added

- Support Python 3.12 ([#65](https://github.com/tox-dev/tox-gh/pull/65)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-1-0"></a>

## 1.1.0 (2023-06-11)

<a name="release-1-1-0-added"></a>

### Added

- Add a summary to each step run ([#63](https://github.com/tox-dev/tox-gh/pull/63)) by
  [@lengau](https://github.com/lengau).

<a name="release-1-0-0"></a>

## 1.0.0 (2023-01-13)

<a name="release-0-0-4"></a>

## 0.0.4 (2022-01-08)

<a name="release-0-0-4-fixed"></a>

### Fixed

- Adapt to tox 4.0.0a10 by [@gaborbernat](https://github.com/gaborbernat).

<a name="release-0-0-3"></a>

## 0.0.3 (2021-09-17)

<a name="release-0-0-3-added"></a>

### Added

- Support Python 3.10 by [@gaborbernat](https://github.com/gaborbernat).

<a name="release-0-0-2"></a>

## 0.0.2 (2021-09-17)

<a name="release-0-0-2-added"></a>

### Added

- Add a tox run group by [@gaborbernat](https://github.com/gaborbernat).

<a name="release-0-0-1"></a>

## 0.0.1 (2021-09-17)

<a name="release-0-0-1-added"></a>

### Added

- Publish the initial tox-gh plugin by [@gaborbernat](https://github.com/gaborbernat).
