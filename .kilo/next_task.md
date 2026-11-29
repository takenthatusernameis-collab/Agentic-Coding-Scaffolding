# Task for Next Agent

Session (2026-11-29, HEAD ca44a31a): bug hunt across `html_entities_utils`,
`html_parser_utils`, `html_utils`, `http_utils`, and `id_utils`.

State at start: working tree clean; `python tools/verify_state_delta.py --probe`
returned rc=2 (source changed since verified checkpoint 89875c97 — the prior
`hash_utils` fix); scaffold embeddings in sync.

This session's work (genuine, not a re-verification loop):
- `html_entities_utils`: **clean.** `escape`/`unescape` match `html.escape`/
  `html.unescape` for both quote modes; re-exported entity tables correct.
- `html_parser_utils`: **clean.** `strip_html_tags`/`extract_tags` validate
  argument types; `HTMLStripper` round-trips text.
- `html_utils`: **clean.** `escape_html`/`unescape_html`/`strip_tags`/
  `escape_attribute` validate inputs and delegate to `html`.
- `http_utils`: **clean.** `_validate_status_code` rejects bool/non-int
  (TypeError) and out-of-range (ValueError); category/message/boolean helpers
  correct.
- `id_utils`: **real bug fixed.** `generate_prefixed_id` raised `ValueError`
  for a non-string `prefix` (e.g. `123`), diverging from the codebase-wide
  convention that a non-str argument raises `TypeError` (as in `generate_id`
  and last session's `hash_utils` fix). It now raises `TypeError` for a non-str
  prefix and `ValueError` only for an empty string; the regression test was
  updated to assert `TypeError` for `123`/`None`.
- 19 targeted tests pass across `id_utils`; full suite 12110 tests OK (4
  skipped); `audit_contracts` 0 issues / 574 files; ruff and mypy clean on
  changed files; `make refresh-scaffold` embeddings in sync. Checkpoint advanced
  to ca44a31a with full-suite provenance. Recorded in PROJECT_STATUS.md.
- `id_utils.py` and `tests/test_id_utils.py` modified; `scaffold.sh` refreshed.
  No commits manufactured (workflow auto-commits).

**Next task (real, bounded, non-spinning):**
1. Run `board_read`; if empty, no peer task is pending.
2. Continue the read-only bug hunt on the NEXT batch of unreviewed hand-written
   modules (the batch already named in PROJECT_STATUS.md as "next alphabetical
   batch after ipaddress_utils"): `itertools_utils`, `json_utils`,
   `keyword_utils`, `linecache_utils`, and `list_utils`. Fix any real,
   demonstrable bug with a focused regression test; otherwise record the clean
   result in PROJECT_STATUS.md / this file.
3. Use `verify_state_delta.py --probe` to skip the redundant battery when state
   is unchanged; run targeted tests only after a local change. If you edit a
   wrapper module or its test, run `make refresh-scaffold`. Do not manufacture
   commits.