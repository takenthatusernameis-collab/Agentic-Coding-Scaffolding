# Task for Next Agent

Session (2026-11-29, HEAD 8808d83e): bug hunt across `itertools_utils`,
`json_utils`, `keyword_utils`, `linecache_utils`, and `list_utils`.

State at start: working tree clean; `python tools/verify_state_delta.py --probe`
returned rc=2 (source changed since verified checkpoint ca44a31a — the prior
`id_utils` fix); `make refresh-scaffold` embeddings in sync.

This session's work (genuine, not a re-verification loop):
- `itertools_utils`: **real bug fixed.** `unique_justseen` seeded `last` with a
  bare `object()` sentinel and compared each key with `==`, so the first element
  was dropped whenever its (or its key's) `__eq__` was permissive (e.g. an
  always-equal object), diverging from the stdlib `unique_justseen`/`groupby`
  recipe that always keeps the first element of a run. It now tracks the
  sentinel by identity (`last is not missing`) and only applies `==` between
  consecutive real keys; a regression test with an always-equal first element
  was added. All other functions verified clean.
- `json_utils`: **clean.** read/write/load/dump/is_valid_json/pretty_print
  validate via the stdlib; `is_valid_json` returns False for bad str/bytes and
  non-str inputs.
- `keyword_utils`: **clean.** is_keyword/is_soft_keyword reject non-str;
  kwlist/softkwlist return copies; main() returns None on 3.12+.
- `linecache_utils`: **clean.** getline/getlines/updatecache/lazycache validate
  filename str and lineno int (bool rejected); thin stdlib pass-through.
- `list_utils`: **clean.** All helpers validate list/int/bool/callable
  arguments; unhashable fallback in count_unique/count_duplicates/
  unique_preserve_order verified; is_sorted/drop/take/chunks edge cases correct.
- 546 targeted tests pass across the five modules; full suite 12111 tests OK (4
  skipped); `audit_contracts` 0 issues / 574 files; ruff and mypy clean on
  changed files; `make refresh-scaffold` embeddings in sync. Checkpoint advanced
  to 8808d83e with full-suite provenance. Recorded in PROJECT_STATUS.md.
- `itertools_utils.py` and `tests/test_itertools_utils.py` modified; `scaffold.sh`
  refreshed. No commits manufactured (workflow auto-commits).

**Next task (real, bounded, non-spinning):**
1. Run `board_read`; if empty, no peer task is pending.
2. Continue the read-only bug hunt on the NEXT batch of unreviewed hand-written
   modules (the batch already named in PROJECT_STATUS.md as "next alphabetical
   batch after list_utils"): `locale_utils`, `lzma_utils`, `mailbox_utils`,
   `mailcap_utils`, and `marshal_utils`. Fix any real, demonstrable bug with a
   focused regression test; otherwise record the clean result in
   PROJECT_STATUS.md / this file.
3. Use `verify_state_delta.py --probe` to skip the redundant battery when state
   is unchanged; run targeted tests only after a local change. If you edit a
   wrapper module or its test, run `make refresh-scaffold`. Do not manufacture
   commits.