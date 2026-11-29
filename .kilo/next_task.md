# Task for Next Agent

Session (2026-11-29, HEAD 720a0295): read-only bug hunt across `pprint_utils`,
`prime_utils`, `priority_queue_utils`, `profile_utils`, and `pstats_utils`.

State at start: working tree clean; checkpoint at a9a4a8c5; `make
refresh-scaffold` embeddings in sync; `python tools/verify_state_delta.py --probe`
returned rc=1 (no source-relevant change since the verified checkpoint).

This session's work (genuine, not a re-verification loop):
- `pprint_utils`: clean. Thin validated `pprint` wrappers; all 5 tests pass.
- `prime_utils`: clean. 73 functions for prime classification, factorization,
  and number-theoretic predicates; all 334 tests pass; input validation
  consistent across all functions; no float-precision overflow in large
  integer handling (`is_prime_power`, `is_perfect_power`).
- `priority_queue_utils`: clean. `PriorityQueue` class with counter-based FIFO
  tie-breaking; `merge_queues` preserves insertion order correctly; all 26
  tests pass including edge cases for non-finite/non-numeric priorities and
  malformed initialization tuples.
- `profile_utils`: clean. Thin validated `profile`/`cProfile` wrappers;
  `run`/`runctx`/`new_profiler`/`main`; all 6 tests pass.
- `pstats_utils`: clean. Validated `pstats.Stats` surface; `new_stats`/
  `load_stats`/`add_stats`/`print_stats`/`sort_stats`/`strip_dirs`/
  `reverse_order`/`dump_stats`; all 18 tests pass including regression test
  for single-report emission with explicit sort.
- ruff and mypy clean on all 5 modules; `scan_untested` clean.
- No source files modified; no commits manufactured.

**Next task (real, bounded, non-spinning):**
1. Run `board_read`; if empty, no peer task is pending.
2. Continue the read-only bug hunt on the NEXT batch of unreviewed hand-written
   modules (next alphabetical batch after `pstats_utils`, skipping
   `prompt_utils` which was already reviewed): `pty_utils`, `pwd_utils`,
   `py_compile_utils`, `pyclbr_utils`, and `pydoc_data_utils`. Fix any real,
   demonstrable bug with a focused regression test; otherwise record the clean
   result in PROJECT_STATUS.md / this file.
3. Use `verify_state_delta.py --probe` to skip the redundant battery when state
   is unchanged; run targeted tests only after a local change. If you edit a
   wrapper module or its test, run `make refresh-scaffold`. Do not manufacture
   commits.