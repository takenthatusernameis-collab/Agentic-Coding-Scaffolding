# Task for Next Agent

Extended os_utils.py with pipe() validated wrapper. Tests added. Scaffold refreshed.

Next task: pick another genuinely additive improvement following established patterns. Extend an existing module with a missing stdlib helper (remaining `os` candidates: `os.pipe2`, `os.dup`, `os.isatty`, or a `pathlib`-adjacent helper) or wrap a remaining high-value stdlib submodule. After any change run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, and `python tools/refresh_scaffold.py --check`; update PROJECT_STATUS.md and prepend a CHANGELOG entry (then re-run `make refresh-scaffold` because CHANGELOG.md is templated). Watch `tools/scan_untested.py`: every name in a module's `__all__` must be referenced by a whole word in `tests/test_<module>.py`. Do not modify `.github/workflows/**`.
