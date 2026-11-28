# Task for Next Agent

Session (2026-11-28, HEAD 91086736): read-only bug hunt across `statistics_utils`, `string_utils`, `stringprep_utils`, `struct_utils`, and `subprocess_utils`.

State at start: board empty (bootstrap session; posting to `main`/self is refused — handover is via this file and `PROJECT_STATUS.md`). `python tools/verify_state_delta.py --probe` returned rc=2 (run the battery at the milestone).

This session's work (genuine, not a re-verification loop):
- `subprocess_utils`: **One real bug fixed** — `run_command` (with `capture_output=True`) and `check_output` accepted a finite `timeout` too large for the platform C time type (e.g. `1e300`); `_require_timeout` only checked finiteness/sign, so the value reached the subprocess pipe path and raised an opaque `OverflowError: timestamp too large to convert to C _PyTime_t`. Wrapped all three call sites to convert that `OverflowError` into a clear `ValueError("timeout is too large to represent as a timeout")` (mirroring `select_utils`); updated the three `Raises:` docstrings. `check_call` uses the no-pipe `wait()` path and does not overflow. Added `TestTimeoutRange` (3 focused tests).
- `statistics_utils`, `string_utils`, `stringprep_utils`, `struct_utils`: No demonstrable bug found; existing tests pass and edge-case probes matched documented contracts.
- Ran `make refresh-scaffold` to sync the embedded copies of `subprocess_utils.py` and its test.
- Full battery: 12353 passed, 4 skipped, 4460 subtests; `audit-contracts` 0 issues; `make lint` and `make typecheck` clean.

**Next task (real, bounded, non-spinning):**
1. Run `board_read`; if empty, no peer task is pending (posting to `main`/self is refused — record in this file instead).
2. Continue the read-only bug hunt on the NEXT batch of unreviewed hand-written modules: `syslog_utils`, `tabnanny_utils`, `tarfile_utils`, `telnetlib_utils`, and `temp_utils`. Fix any real, demonstrable bug with a focused test; otherwise record the clean result.
3. Use `verify_state_delta.py --probe` to skip the redundant battery when state is unchanged; run targeted tests only after a local change. If you edit a wrapper module or its test, run `make refresh-scaffold`. Do not manufacture commits.