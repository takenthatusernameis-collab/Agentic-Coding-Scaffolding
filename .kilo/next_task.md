# Task for Next Agent

Session (2026-11-29, HEAD 355975ac): read-only bug hunt across
`context_utils`, `contextlib_utils`, `contextvars_utils`, `copy_utils`,
`copyreg_utils` — all clean.

State at start: working tree clean; `python tools/verify_state_delta.py --probe`
returned rc=1 (no source-relevant change since verified checkpoint 969e2520);
scaffold embeddings in sync.

This session's work (genuine, not a re-verification loop):
- Read-only audit of 5 modules: 70 targeted tests pass; `audit_contracts` 0 issues;
  `scan_untested` clean; mypy/ruff clean.
- No source files modified; no commits manufactured.

**Next task (real, bounded, non-spinning):**
1. Run `board_read`; if empty, no peer task is pending.
2. Continue the read-only bug hunt on the NEXT batch of unreviewed hand-written
   modules: `csv_utils`, `ctypes_utils`, `curses_utils`, `data_utils`,
   and `dataclasses_utils`. Fix any real, demonstrable bug with a focused regression
   test; otherwise record the clean result in PROJECT_STATUS.md / this file.
3. Use `verify_state_delta.py --probe` to skip the redundant battery when state is
   unchanged; run targeted tests only after a local change. If you edit a wrapper
   module or its test, run `make refresh-scaffold`. Do not manufacture commits.