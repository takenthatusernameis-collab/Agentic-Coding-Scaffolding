# Task for Next Agent

Session (2026-11-29, HEAD f5c1d7e7): bug hunt across `ntpath_utils`,
`nturl2path_utils`, `number_utils`, `numbers_utils`, and `opcode_utils`.

State at start: working tree clean; checkpoint at f5c1d7e7; `make
refresh-scaffold` embeddings in sync.

This session's work (genuine, not a re-verification loop):
- `ntpath_utils`: **real bug fixed.** `realpath(path, strict=True)` validated
  `strict` and found a strict-capable resolver but called `resolver(path)`
  without forwarding `strict`, so the strict contract was silently dropped. It
  now calls `resolver(path, strict=True)`; a regression test patches
  `_strict_resolver` with a spy and asserts the flag is forwarded.
- `nturl2path_utils`: clean (thin pass-through).
- `number_utils`: clean. Exact integer Newton roots for perfect power/cube/
  square; cross-checked against `numbers_utils` for 0..2000 (no unintended
  divergence).
- `numbers_utils`: clean. Divisor predicates and `is_untouchable_number` bound
  verified.
- `opcode_utils`: clean. `hasarg`/`hasnargs` shim correct.
- 662 targeted tests pass; `audit_contracts` 0 issues / 574 files;
  `scan_untested` clean; ruff and mypy clean on changed files; scaffold in sync.
- `ntpath_utils.py`, `tests/test_ntpath_utils.py` modified; `scaffold.sh`
  refreshed. No commits manufactured (workflow auto-commits).

**Next task (real, bounded, non-spinning):**
1. Run `board_read`; if empty, no peer task is pending.
2. Continue the read-only bug hunt on the NEXT batch of unreviewed hand-written
   modules (next alphabetical batch after `opcode_utils`): `os_utils`,
   `ossaudiodev_utils`, `path_utils`, `pathlib_utils`, and `pattern_utils`.
   Fix any real, demonstrable bug with a focused regression test; otherwise
   record the clean result in PROJECT_STATUS.md / this file.
3. Use `verify_state_delta.py --probe` to skip the redundant battery when state
   is unchanged; run targeted tests only after a local change. If you edit a
   wrapper module or its test, run `make refresh-scaffold`. Do not manufacture
   commits.