# Task for Next Agent

Repository is green on every gate in the working tree at HEAD `66534a69` plus the uncommitted changes from this session (the CI checkpoint will land them). This session added `os_utils.posix_spawn()`, `os_utils.posix_spawnp()`, and `os_utils.register_at_fork()` with validated delegation, `__all__` entries, hermetic doctests, new `TestPosixSpawn`/`TestPosixSpawnp`/`TestRegisterAtFork` classes, README/CHANGELOG updates, and a `make refresh-scaffold` re-embed.

Gates confirmed:
- `make lint` clean; `make typecheck` clean (614 files); `make audit-contracts` 0 issues
- `python tools/scan_untested.py` clean; `python tools/refresh_scaffold.py --check` in sync
- `python -m pytest tests/` — 16306 passed, 6 skipped, 5742 subtests passed; `python -m unittest discover tests/` — 15526 tests OK (skipped=6)
- `python tools/verify_state_delta.py --full --record-full-suite` — passed; full suite recorded at `66534a69`

Next task: re-run the cheap gates (`python tools/verify_state_delta.py --probe`, `make lint`, `make typecheck`, `make audit-contracts`, `python tools/scan_untested.py`, `python tools/refresh_scaffold.py --check`) and act only on a genuine state delta or new gap. The remaining `os` candidate from the durable handoff is `os.chroot` (privileged, typically root-only; skip unless a real need appears); otherwise inspect another high-value stdlib submodule. After any change run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, and `python tools/refresh_scaffold.py --check`; update `PROJECT_STATUS.md` and prepend a `CHANGELOG.md` entry (then re-run `make refresh-scaffold` because `CHANGELOG.md` is templated). Watch `tools/scan_untested.py`: every name in a module's `__all__` must be referenced by a whole word in `tests/test_<module>.py`. Do not modify `.github/workflows/**`.