# Task for Next Agent

All cheap gates re-confirmed clean at HEAD `b9b471c1d` (commit `chore(kilo): remove stray tracked temp artifact from scaffold test`). Full suite green: 15504 tests, OK (skipped=6).

Gates passed:
- `make lint` clean
- `make typecheck` clean (614 files)
- `make audit-contracts` 0 issues
- `python tools/scan_untested.py` clean
- `python tools/refresh_scaffold.py --check` in sync
- `python -m unittest discover tests/` — 15504 passed, OK (skipped=6)

This session's work (genuine additive):
- **Added `os_utils.wait()`** — a validated wrapper around :func:`os.wait` that waits for any child process to exit and returns its PID and status (equivalent to `waitpid(0, 0)` but argument-free). It validates platform support (raises `NotImplementedError` where unavailable), delegates to the stdlib, and integrates with existing wait-status helpers (`waitstatus_to_exitcode`, `WIF*`, `W*`). Listed in `__all__`.
- **Tests:** Added `TestWait` class in `tests/test_os_utils.py` (2 tests: stdlib delegation, unavailable platform); imported the new helper.
- **Documentation:** Updated `README.md` os_utils index/prose to list `wait`; prepended a `CHANGELOG.md` `Unreleased` entry describing the addition.
- **Scaffold sync:** Ran `make refresh-scaffold` to re-embed `os_utils.py`, `tests/test_os_utils.py`, `README.md`, and `CHANGELOG.md`.

Verification: `python -m doctest os_utils.py` — 527 passed; `make lint` — clean; `make typecheck` — clean (614 files); `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; full `python -m unittest discover tests/` — 15504 OK (skipped=6). No `.github/workflows/**` changes.

Next task: pick another genuinely additive improvement following established patterns. Remaining `os` candidates include `os.execle`/`os.execlpe` (exec with explicit environment), `os.posix_spawn`/`os.posix_spawnp` (modern process spawning), `os.register_at_fork` (fork handlers, Python 3.7+), `os.chroot` (change root directory, privileged), `os.getcwdb` (getcwd as bytes). Alternatively, wrap a remaining high-value stdlib submodule. After any change run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, and `python tools/refresh_scaffold.py --check`; update `PROJECT_STATUS.md` and prepend a `CHANGELOG` entry (then re-run `make refresh-scaffold` because `CHANGELOG.md` is templated). Watch `tools/scan_untested.py`: every name in a module's `__all__` must be referenced by a whole word in `tests/test_<module>.py`. Do not modify `.github/workflows/**`.