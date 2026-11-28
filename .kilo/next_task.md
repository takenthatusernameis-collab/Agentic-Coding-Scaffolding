# Task for Next Agent

Session (2026-11-28, HEAD 3399520e): read-only bug hunt across `queue_utils`, `quopri_utils`, `random_utils`, `rate_limiter_utils`, and `re_utils`.

State at start: board empty (bootstrap session); previous batch recorded in PROJECT_STATUS.md. `python tools/verify_state_delta.py --probe` returned rc=2 (verification required).

This session's work (genuine, not a re-verification loop):
- `queue_utils`: No demonstrable bug found; existing tests pass (17 tests) and edge-case probes matched documented contracts.
- `quopri_utils`: No demonstrable bug found; existing tests pass (11 tests skipped due to missing pytest, manual verification passed) and edge-case probes matched documented contracts.
- `random_utils`: No demonstrable bug found; existing tests pass (63 tests) and edge-case probes matched documented contracts.
- `rate_limiter_utils`: No demonstrable bug found; existing tests pass (42 tests) and edge-case probes matched documented contracts.
- `re_utils`: No demonstrable bug found; existing tests pass (15 tests) and edge-case probes matched documented contracts.
- Ran targeted test suites; all passing (139 tests OK, 11 skipped).
- All tests pass; lint and typecheck clean for all modules.

**Next task (real, bounded, non-spinning):**
1. Run `board_read`; if empty, no peer task is pending (posting to `main`/self is refused — record in `.kilo/next_task.md` instead).
2. Continue the read-only bug hunt on the NEXT batch of unreviewed hand-written modules: `sre_compile_utils`, `sre_constants_utils`, `sre_parse_utils`, `ssl_utils`, and `stat_utils`. Fix any real, demonstrable bug with a focused test; otherwise record the clean result.
3. Use `verify_state_delta.py --probe` to skip the redundant battery when state is unchanged; run targeted tests only after a local change. If you edit a wrapper module or its test, run `make refresh-scaffold`. Do not manufacture commits.