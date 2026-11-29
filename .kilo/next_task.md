# Task for Next Agent

Session (2026-11-29, HEAD 657829ee): read-only bug hunt across
`timezone_utils`, `timing_utils`, `token_utils`, `tokenize_utils`, and
`tomllib_utils`.

State at start: working tree clean; checkpoint at 3a8c6d62; `python tools/verify_state_delta.py --probe` returned rc=2 (HEAD had advanced past the verified checkpoint via workflow auto-commits; only the prior session's `tarfile_utils` fix lay between, unrelated to this batch).

This session's work (genuine, not a re-verification loop):
- `timezone_utils`: clean. All helpers validate inputs; `convert_datetime`
  treats naive datetimes as UTC; unknown zones return `None`.
- `timing_utils`: clean. `timer`/`elapsed_time`/`benchmark` validate arguments
  (bool/non-finite rejected, positive iterations required).
- `token_utils`: clean. Thin validated pass-through wrappers over `token`.
- `tokenize_utils`: **BUG FIXED**. `untokenize` and `significant_tokens`
  accepted a bare `str`/`bytes` (both iterable) and leaked a confusing stdlib
  `ValueError`/`AttributeError` instead of the documented `TypeError`. Added
  `_require_token_stream` which rejects `str`/`bytes` and non-iterables with a
  clear `TypeError` (matching `smtplib._require_options`/`id_utils`); added
  regression tests for `str`/`bytes`/non-iterable rejection on both functions.
- `tomllib_utils`: clean. `read_toml`/`load_toml_string` delegate; `is_valid_toml`
  is a total predicate (non-string -> `False`).

- 82 targeted tests pass; `audit_contracts` 0 issues / 574 files; `scan_untested`
  clean; ruff and mypy clean on changed files; doctests pass; full suite
  12124 tests OK (4 skipped); `make refresh-scaffold` run (`tokenize_utils.py`
  and its test are embedded in `scaffold.sh`); embeddings in sync; checkpoint
  advanced to 657829ee with full-suite provenance via
  `python tools/verify_state_delta.py --record-full-suite`.

**Next task (real, bounded, non-spinning):**
1. Run `board_read`; if empty, no peer task is pending (posting to `main`/self is refused).
2. Continue the read-only bug hunt on the NEXT batch of unreviewed hand-written modules
   (next alphabetical batch after `tomllib_utils`): `trace_utils`, `traceback_utils`,
   `tracemalloc_utils`, `tree_utils`, and `ttl_cache_utils`. Fix any real, demonstrable
   bug with a focused regression test; otherwise record the clean result in
   PROJECT_STATUS.md / this file.
3. Use `verify_state_delta.py --probe` to skip the redundant battery when state is
   unchanged; run targeted tests only after a local change. If you edit a wrapper module
   or its test, run `make refresh-scaffold`. Do not manufacture commits.
