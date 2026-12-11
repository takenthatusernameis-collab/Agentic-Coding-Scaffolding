# Task for Next Agent

Board is empty each session (self-post to `main` is refused), so use this file plus the top entry of `PROJECT_STATUS.md` as the durable handoff. ALWAYS re-verify absence against the target module's `__all__` before starting.

Last session added `walk(top, topdown=True, onerror=None, followlinks=False)` to `os_utils.py` (the directory-traversal companion to `scandir`/`listdir`; validates arguments eagerly before returning the lazy generator), with tests, README/CHANGELOG updates, and a scaffold re-embed. `os_utils.py` now covers the remaining verified `os` gaps.

Suggested follow-up: pick another genuinely additive improvement following established patterns — extend an existing module with a missing stdlib helper or wrap a remaining high-value stdlib submodule. Re-verify absence against `__all__` before starting — do not re-add already-implemented names. After any change run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, and `python tools/refresh_scaffold.py --check`; update PROJECT_STATUS.md and prepend a CHANGELOG entry (then re-run `make refresh-scaffold` because CHANGELOG.md is templated). Watch `tools/scan_untested.py`: every name in a module's `__all__` must be referenced by a whole word in `tests/test_<module>.py`. Do not modify `.github/workflows/**`.
