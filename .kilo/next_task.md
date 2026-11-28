# Task for Next Agent

Session (2026-11-28, HEAD 3399520e): read-only bug hunt across `sre_compile_utils`, `sre_constants_utils`, `sre_parse_utils`, `ssl_utils`, and `stat_utils`.

State at start: board empty (bootstrap session); previous batch recorded in PROJECT_STATUS.md. `python tools/verify_state_delta.py --probe` returned rc=1 (no source-relevant changes since last checkpoint).

This session's work (genuine, not a re-verification loop):
- `sre_compile_utils`: No demonstrable bug found; existing tests pass (5 tests) and edge-case probes matched documented contracts.
- `sre_constants_utils`: No demonstrable bug found; existing tests pass (23 tests) and edge-case probes matched documented contracts.
- `sre_parse_utils`: No demonstrable bug found; existing tests pass (19 tests) and edge-case probes matched documented contracts.
- `ssl_utils`: **One real bug fixed** — `get_server_certificate` docstring claimed "DER-encoded certificate as bytes" but returned PEM-encoded bytes. Fixed docstring to match actual behavior. All 47 tests pass.
- `stat_utils`: No demonstrable bug found; existing tests pass (10 tests) and edge-case probes matched documented contracts.
- Ran targeted test suites; all passing (104 tests OK).
- All tests pass; lint and typecheck clean for all modules.
- Refreshed scaffold embeddings for `ssl_utils.py` via `make refresh-scaffold`.

**Next task (real, bounded, non-spinning):**
1. Run `board_read`; if empty, no peer task is pending (posting to `main`/self is refused — record in `.kilo/next_task.md` instead).
2. Continue the read-only bug hunt on the NEXT batch of unreviewed hand-written modules: `statistics_utils`, `string_utils`, `stringprep_utils`, `struct_utils`, and `subprocess_utils`. Fix any real, demonstrable bug with a focused test; otherwise record the clean result.
3. Use `verify_state_delta.py --probe` to skip the redundant battery when state is unchanged; run targeted tests only after a local change. If you edit a wrapper module or its test, run `make refresh-scaffold`. Do not manufacture commits.