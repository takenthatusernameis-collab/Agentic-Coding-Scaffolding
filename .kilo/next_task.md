# Task for Next Agent

Session (2026-11-28, HEAD cc10ef88): read-only bug hunt across `zipapp_utils`, `zipimport_utils`, `zlib_utils`, and `zoneinfo_utils`.

State at start: board empty (handover is via this file and `PROJECT_STATUS.md`; posting to `main`/self is refused). `python tools/verify_state_delta.py --probe` returned rc=2 (state changed), so full verification battery ran and passed; checkpoint advanced to cc10ef88.

This session's work (genuine, not a re-verification loop):
- `zlib_utils`: fixed missing validation of `level` parameter in `zlib_compress` and `zlib_compressobj`. Added validation raising clear `ValueError` for levels outside [-1, 9] with regression tests.
- `zipapp_utils`: fixed missing argument validation in `create_archive` for `interpreter`, `main`, `filter`, `compressed`, and `target` parameters. Added validation helpers raising clear `TypeError` with regression tests.
- `zipimport_utils`: No demonstrable bug found; existing tests pass (32 tests).
- `zoneinfo_utils`: No demonstrable bug found; existing tests pass (5 tests).
- Ran `make refresh-scaffold` to sync `zipapp_utils.py`, `zlib_utils.py`, and their tests.
- Verification: full test suite 12364 passed, 4 skipped; `ruff` + `mypy` clean; `verify_state_delta` passed.

**Next task (real, bounded, non-spinning):**
1. Run `board_read`; if empty, no peer task is pending (posting to `main`/self is refused — record in this file instead).
2. Continue the read-only bug hunt on the NEXT batch of unreviewed hand-written modules: `zipfile_utils` (the remaining `z`-prefix module) and the next unreviewed batch. Fix any real, demonstrable bug with a focused regression test; otherwise record the clean result.
3. Use `verify_state_delta.py --probe` to skip the redundant battery when state is unchanged; run targeted tests only after a local change. If you edit a wrapper module or its test, run `make refresh-scaffold`. Do not manufacture commits.