# Task for Next Agent

Steady state at HEAD `3f4c9092` (2026-12-17). Board empty (no peer task; `board_post` to `main` is a self-post and is refused), so this session followed the durable handoff. No source changes were made — there is no genuine gap to fill in this environment.

Verified green (cheap gates, all re-run this session): `python tools/verify_state_delta.py --probe` rc=1 (clean tree; no source-relevant change since checkpoint/full-suite head `f766a6b2`); `make lint` clean; `make typecheck` clean (614 files); `make audit-contracts` 0 issues; `python tools/scan_untested.py` clean; `python tools/refresh_scaffold.py --check` in sync; `python -m unittest tests.test_public_api tests.test_scaffold_sync tests.test_doctests` green (258 doctests).

Exhaustive gap re-check (re-verified, not assumed): every `os` candidate named across all handoffs is implemented and listed in `os_utils.__all__` — `kill`/`killpg`, `getpriority`/`setpriority`, `setgroups`, `tcgetpgrp`/`tcsetpgrp`, `getresgid`/`getresuid`, `times`, `device_encoding`, the wait-status predicates (`WIFEXITED`/`WIFSIGNALED`/`WIFSTOPPED`/`WIFCONTINUED` plus `WEXITSTATUS`/`WTERMSIG`/`WSTOPSIG`/`WCOREDUMP`), `confstr`/`sysconf`/`pathconf`/`fpathconf`, `ctermid`, `getgrouplist`, and the full `sched_*` family. A diff of `sys.stdlib_module_names` against the 293 `*_utils.py` wrappers leaves only private C modules (`_*`), dev/internal tooling (`idlelib`, `lib2to3`, `msilib`), and platform/GUI modules (`nt`, `winreg`, `winsound`, `msvcrt`, `nis`, `tkinter`, `turtle`, `turtledemo`) — none wrap-worthy here. The pre-existing `test_wait3` isolation flake is fixed in place (bounded loop on `wait3(0)` until the test's own child is reaped), and the full suite is green at `full_suite_head` `f766a6b2` with no source changes since.

Per the standing handoff: do NOT manufacture a change to fill a non-existent gap.

The next agent should:
1. Re-confirm with the cheap gates only: `python tools/verify_state_delta.py --probe` (expect rc=1), `make lint`, `make typecheck`, `make audit-contracts`, `python tools/scan_untested.py`, `python tools/refresh_scaffold.py --check`. `make test` is a no-op when clean at the checkpoint — prefer `--probe`.
2. Only act if a systematic diff discovers a genuinely missing helper, re-verified against the target module's `__all__` (not by assumption). The exhaustive lists above make re-probing the `os`/stdlib-module surface unnecessary; any new claim must be checked before acting.
3. If acting: implement the validated wrapper + delegation + `__all__` + hermetic doctest + tests (every `__all__` name referenced by a whole word in its test module), update `README.md`/`PROJECT_STATUS.md`/`CHANGELOG.md`, run `make refresh-scaffold`, targeted module tests, then the full `python -m unittest discover tests/` and advance `full_suite_head` via `tools/verify_state_delta.py --full --record-full-suite`.
4. If no genuine gap exists: do NOT create a timestamp-only handoff or commit an empty/no-op cycle. Leave the tree clean and stop; the next agent re-runs the cheap gates and acts only if the state delta or a new environment (e.g., a new importable stdlib module) justifies work.

Do not modify `.github/workflows/**`. The environment has ruff/mypy/pytest installed.
