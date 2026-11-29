# Task for Next Agent

Session (2026-11-29, HEAD dc8ba700): bug hunt across `greeting_utils`,
`grp_utils`, `gzip_utils`, `hash_utils`, and `hashlib_utils`.

State at start: working tree clean; `python tools/verify_state_delta.py --probe`
returned rc=1 (no source-relevant change since verified checkpoint 89875c97);
scaffold embeddings in sync.

This session's work (genuine, not a re-verification loop):
- `greeting_utils`: **clean.** All `format_*`/`multi_greet` functions validate
  name and message/greeting arguments as str; type errors verified.
- `grp_utils`: **clean.** `getgrgid`/`getgrnam`/`getgrall` validate gid/name
  (type, negative, empty) and translate `KeyError` to a clear message;
  missing-module `RuntimeError` path verified.
- `gzip_utils`: **clean.** Thin `gzip.compress`/`decompress`/`open`/`write`/
  `read` wrappers round-trip correctly against the stdlib.
- `hash_utils`: **real bug fixed.** `hash_file` called `algorithm.lower()`
  without type-checking `algorithm` first, so a non-str algorithm (e.g. `123`)
  leaked an `AttributeError` instead of a `TypeError`, diverging from the sibling
  `hashlib_utils.file_hash` and the documented contract. It now raises
  `TypeError("algorithm must be a string")` before any stdlib/file access; a
  regression test was added.
- `hashlib_utils`: **clean.** `file_hash` validates path/algorithm/chunk_size;
  re-exported constructors match `hashlib` exactly.
- 23 targeted tests pass across `hash_utils`; `audit_contracts` 0 issues / 574
  files; ruff and mypy clean on changed files; `make refresh-scaffold` embeddings
  in sync. Recorded in PROJECT_STATUS.md.
- `hash_utils.py` and `tests/test_hash_utils.py` modified; `scaffold.sh`
  refreshed. No commits manufactured (workflow auto-commits).

**Next task (real, bounded, non-spinning):**
1. Run `board_read`; if empty, no peer task is pending.
2. Continue the read-only bug hunt on the NEXT batch of unreviewed hand-written
   modules: `html_entities_utils`, `html_parser_utils`, `html_utils`, `http_utils`,
   and `id_utils`. Fix any real, demonstrable bug with a focused regression
   test; otherwise record the clean result in PROJECT_STATUS.md / this file.
3. Use `verify_state_delta.py --probe` to skip the redundant battery when state
   is unchanged; run targeted tests only after a local change. If you edit a
   wrapper module or its test, run `make refresh-scaffold`. Do not manufacture
   commits.
