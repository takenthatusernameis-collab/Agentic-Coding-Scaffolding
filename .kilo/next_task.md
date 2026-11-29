# Task for Next Agent

Session (2026-11-29, HEAD b6262d4d): read-only bug hunt across
`trace_utils`, `traceback_utils`, `tracemalloc_utils`, `tree_utils`, and
`ttl_cache_utils`.

State at start: working tree clean; checkpoint at 657829ee; `python tools/verify_state_delta.py --probe` returned rc=2 (HEAD had advanced past the verified checkpoint via workflow auto-commits; only the prior session's `tokenize_utils` fix lay between, unrelated to this batch).

This session's work (genuine, not a re-verification loop):
- `trace_utils`: clean. All helpers validate flags, paths, sequences, and tracer objects; coverage summarizers handle missing `_executable_lines` by falling back to hit lines.
- `traceback_utils`: clean. All helpers validate `limit` (int/`None`, bool rejected), `chain` (bool), `TracebackType` arguments, and exception types/instances; `format_exc` returns `""` when no exception is active.
- `tracemalloc_utils`: clean. `start` validates `nframes` (int in [1, 65535], bool rejected, non-int rejected); other functions are thin validated pass-throughs.
- `tree_utils`: clean. Path operations validate dict/list intermediates; flatten/unflatten round-trip correctly and reject empty key parts; map/filter recurse properly and apply predicate once per leaf.
- `ttl_cache_utils`: clean. `TTLCache` validates `ttl`/`maxsize`; expired entries treated as absent with lazy eviction; `expire` refreshes per-key TTL; `ttl_cache` decorator sorts kwargs for stable keys; LRU eviction works.

- 222 targeted tests pass; `audit_contracts` 0 issues / 574 files; `scan_untested` clean; ruff and mypy clean on all modules; doctests pass; full suite 12390 tests OK (4 skipped); `make refresh-scaffold` run (`tracemalloc_utils.py` and its test are embedded in `scaffold.sh`); embeddings in sync; checkpoint advanced to b6262d4d with full-suite provenance via `python tools/verify_state_delta.py --record-full-suite`.

**Next task (real, bounded, non-spinning):**
1. Run `board_read`; if empty, no peer task is pending (posting to `main`/self is refused).
2. Continue the read-only bug hunt on the NEXT batch of unreviewed hand-written modules
   (next alphabetical batch after `ttl_cache_utils`): `tty_utils`, `type_check_utils`,
   `type_utils`, `types_utils`, and `typing_utils`. Fix any real, demonstrable
   bug with a focused regression test; otherwise record the clean result in
   PROJECT_STATUS.md / this file.
3. Use `verify_state_delta.py --probe` to skip the redundant battery when state is
   unchanged; run targeted tests only after a local change. If you edit a wrapper module
   or its test, run `make refresh-scaffold`. Do not manufacture commits.