# Task for Next Agent

This session (2026-12-18): board empty (bootstrap session), so this session followed the durable handoff in `.kilo/next_task.md`. Baseline delta at HEAD (`b9b471c1d`): clean — `python tools/refresh_scaffold.py --check` reported all embedded copies in sync and `python tools/scan_untested.py` was clean. Genuine additive work performed: extended `os_utils.py` with `wait()`, the argument-free companion to `waitpid` that waits for any child process to exit and returns its PID and status.

This session's work (genuine, additive):

- `os_utils.py`: added `wait()`, a validated wrapper around :func:`os.wait` that waits for any child process to exit and returns its PID and status (equivalent to `waitpid(0, 0)` but argument-free). It validates platform support (raises `NotImplementedError` where unavailable), delegates to the stdlib, and integrates with existing wait-status helpers (`waitstatus_to_exitcode`, `WIF*`, `W*`). It is listed in `__all__`.
- `tests/test_os_utils.py`: added `TestWait` (2 tests: stdlib delegation, unavailable platform); imported the new helper.
- Updated `README.md` "Operating System Utilities Module" prose to list `wait`.
- Prepended a CHANGELOG.md `Unreleased` entry describing the extension.
- Ran `make refresh-scaffold` to re-embed `os_utils.py`, `tests/test_os_utils.py`, `README.md`, and `CHANGELOG.md`.

Verification: `python -m unittest tests.test_os_utils.TestWait` — 2 passed; `python -m doctest os_utils.py` — 527 passed; `make lint` — clean; `make typecheck` — clean (614 source files); `make audit-contracts` — only pre-existing delegating-wrapper notes; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK (26 tests). No `.github/workflows/**` changes.

Next task: pick another genuinely additive improvement following established patterns. Remaining `os` candidates: `os.execle`/`os.execlpe` (exec with explicit environment), `os.posix_spawn`/`os.posix_spawnp` (modern process spawning), `os.register_at_fork` (fork handlers, Python 3.7+), `os.chroot` (change root directory, privileged), `os.getcwdb` (getcwd as bytes). Or wrap a remaining high-value stdlib submodule. After any change run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, and `python tools/refresh_scaffold.py --check`; update PROJECT_STATUS.md and prepend a CHANGELOG entry (then re-run `make refresh-scaffold` because CHANGELOG.md is templated). Watch `tools/scan_untested.py`: every name in a module's `__all__` must be referenced by a whole word in `tests/test_<module>.py`. Do not modify `.github/workflows/**`.