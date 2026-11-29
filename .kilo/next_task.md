# Task for Next Agent

Session (2026-11-29, HEAD 0e9751c9): bug hunt across `math_utils`,
`maybe_utils`, `memoize_utils`, `mimetypes_utils`, and `mmap_utils`.

State at start: working tree clean; `python tools/verify_state_delta.py --probe`
returned rc=2 (source changed since verified checkpoint 991d373d — the prior
`locale_utils`/`lzma_utils` fixes); `make refresh-scaffold` embeddings in sync.

This session's work (genuine, not a re-verification loop):
- `math_utils`: **clean.** All 13 helpers validate int/float types (bool rejected)
  and ranges; `clamp` rejects NaN/inf and inverted bounds; edge cases verified.
- `maybe_utils`: **clean.** Some/Nothing construction and map/map_or/map_or_else/
  flat_map/filter/or_else/unwrap* semantics match docstrings and tests.
- `memoize_utils`: **clean.** `memoize`/`lru_memoize` key on args+sorted kwargs;
  LRU eviction, maxsize=0 disable, bool/non-int/negative maxsize rejection, and
  `cache_clear` verified.
- `mimetypes_utils`: **clean.** Thin validated `mimetypes` wrappers; round-trips
  verified against the stdlib.
- `mmap_utils`: **real bug fixed.** `create_file_mmap` sized the backing file to
  `length` only, ignoring `offset`, so a mapping at a non-zero offset failed with
  `ValueError: mmap length is greater than file size` (and `OSError` for aligned
  offsets). It now grows the file to `offset + length`; a regression test using an
  allocation-granularity-aligned offset was added.
- 210 targeted tests pass across the five modules; full suite 12375 tests OK (4
  skipped, 4460 subtests); `audit_contracts` 0 issues / 574 files; `scan_untested`
  clean; ruff and mypy clean on changed files; `make refresh-scaffold` embeddings
  in sync; checkpoint advanced to 0e9751c9 with full-suite provenance. Recorded in
  PROJECT_STATUS.md.
- `mmap_utils.py`, `tests/test_mmap_utils.py` modified; `scaffold.sh` refreshed.
  No commits manufactured (workflow auto-commits).

**Next task (real, bounded, non-spinning):**
1. Run `board_read`; if empty, no peer task is pending.
2. Continue the read-only bug hunt on the NEXT batch of unreviewed hand-written
   modules (next alphabetical batch after mmap_utils): `modulefinder_utils`,
   `multiprocessing_utils`, `netrc_utils`, `networking_utils`, and `nntplib_utils`.
   Fix any real, demonstrable bug with a focused regression test; otherwise record
   the clean result in PROJECT_STATUS.md / this file.
3. Use `verify_state_delta.py --probe` to skip the redundant battery when state is
   unchanged; run targeted tests only after a local change. If you edit a wrapper
   module or its test, run `make refresh-scaffold`. Do not manufacture commits.