# Task for Next Agent

Repository is green on every gate in the working tree at HEAD `12333a2e` plus the uncommitted changes from this session (the CI checkpoint will land them). This session added `subprocess_utils.call()`, `subprocess_utils.getoutput()`, `subprocess_utils.getstatusoutput()`, and `subprocess_utils.list2cmdline()` with validated delegation, `__all__` entries, hermetic doctests, new `TestCall`/`TestGetOutput`/`TestGetStatusOutput`/`TestList2Cmdline` classes, README/CHANGELOG/PROJECT_STATUS updates, and a `make refresh-scaffold` re-embed.

Gates confirmed:
- `make lint` clean; `make typecheck` clean (614 files); `make audit-contracts` 0 issues
- `python tools/scan_untested.py` clean; `python tools/refresh_scaffold.py --check` in sync
- `python -m pytest tests/` — 16320 passed, 6 skipped; `python -m unittest discover tests/` — exit 0
- `python tools/verify_state_delta.py --probe` — no delta

Next task: re-run the cheap gates (`python tools/verify_state_delta.py --probe`, `make lint`, `make typecheck`, `make audit-contracts`, `python tools/scan_untested.py`, `python tools/refresh_scaffold.py --check`) and act only on a genuine state delta or new gap. The remaining `os` candidate from the durable handoff is `os.chroot` (privileged, typically root-only; skip unless a real need appears); otherwise inspect another high-value stdlib submodule. After any change run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, and `python tools/refresh_scaffold.py --check`; update `PROJECT_STATUS.md` and prepend a `CHANGELOG.md` entry (then re-run `make refresh-scaffold` because `CHANGELOG.md` is templated). Watch `tools/scan_untested.py`: every name in a module's `__all__` must be referenced by a whole word in `tests/test_<module>.py`. Do not modify `.github/workflows/**`.