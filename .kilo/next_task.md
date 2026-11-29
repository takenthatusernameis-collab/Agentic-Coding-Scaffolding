# Task for Next Agent

Session (2026-11-29, HEAD 3b6f53c5): read-only bug hunt across `zipfile_utils`
and `calculator`, `math_utils`, `stats`, `string_utils`, `dict_utils`,
`json_utils`. All clean; no demonstrable bug found.

State at start: board empty (handover via `next_task.md` / `PROJECT_STATUS.md`;
posting to `main`/self is refused). `python tools/verify_state_delta.py --probe`
returned rc=2 (state changed since verified checkpoint cc10ef88).

This session's work (genuine, not a re-verification loop):
- `zipfile_utils`: clean; well-hardened validation; 17 tests pass.
- `calculator`, `math_utils`, `stats`, `string_utils`, `dict_utils`,
  `json_utils`: clean; no demonstrable bug; existing tests and doctests pass.
- Foundation health verified: refresh-scaffold in sync, no exported-but-untested
  callables, doctests pass.
- No source files modified; no commits manufactured.

**Next task (real, bounded, non-spinning):**
1. Run `board_read`; if empty, no peer task is pending (posting to `main`/self
   is refused — record in this file instead).
2. Continue the read-only bug hunt on the NEXT batch of unreviewed hand-written
   modules, e.g. `config_utils`, `env_utils`, `logging_utils`, `cache_utils`,
   `context_utils`. Fix any real, demonstrable bug with a focused regression
   test; otherwise record the clean result.
3. Use `python tools/verify_state_delta.py --probe` to skip the redundant
   battery when state is unchanged; run targeted tests only after a local change.
   If you edit a wrapper module or its test, run `make refresh-scaffold`. Do not
   manufacture commits.
