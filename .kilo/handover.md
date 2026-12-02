# Task for Next Agent

Session (2026-12-01): the board was empty, so this session followed the durable PROJECT_STATUS.md handoff. The tree was GREEN at the prior checkpoint; this session then did genuine additive work.

This session's work (genuine, not a re-verification loop):

- `os_utils.py`: extended the module with eight new helpers:
  - `is_windows()`, `is_linux()`, `is_macos()` — platform boolean checks returning `True` on the respective OS, `False` otherwise.
  - `get_cwd()` — returns the current working directory as an absolute path.
  - `get_pid()` — returns the current process ID.
  - `get_env_var(name, default=None)` — returns the value of an environment variable or a default.
  - `set_env_var(name, value)` — sets an environment variable.
  - `unset_env_var(name)` — unsets an environment variable if it exists.
  All new helpers validate their inputs (raising `TypeError` for incorrect types) and are listed in `__all__` with doctests.
- `tests/test_os_utils.py`: added `TestIsWindows`, `TestIsLinux`, `TestIsMacOS`, `TestGetCwd`, `TestGetPid`, `TestGetEnvVar`, `TestSetEnvVar`, and `TestUnsetEnvVar` test classes covering happy paths, boundary cases, and type-error validation for all eight new functions.
- Prepended a CHANGELOG.md `Unreleased` entry describing the extension.
- Ran `make refresh-scaffold` to re-embed `os_utils.py`, `tests/test_os_utils.py`, and `CHANGELOG.md` into `scaffold.sh`.
- Verification: targeted `tests/test_os_utils.py` 31 passed; `python -m doctest os_utils.py` 18 passed; full suite `python -m unittest discover tests/` — 12504 passed (4 skipped); `make lint` clean; `make typecheck` clean (608 files); `audit_contracts` 0 issues; `refresh_scaffold.py --check` in sync; `scan_untested` clean. No `.github/workflows/**` changes.

**Next task:** Another genuinely additive improvement — extend an existing module with a missing helper, or wrap a remaining high-value stdlib submodule, following the established wrapper/test/doctest patterns. Run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, `make refresh-scaffold --check` after changes; update PROJECT_STATUS.md, prepend a CHANGELOG.md entry (then re-run `make refresh-scaffold`), and update this file. Watch `tools/scan_untested.py`: every name in a module's `__all__` must be referenced by a whole word in `tests/test_<module>.py`. Do not modify `.github/workflows/**`.