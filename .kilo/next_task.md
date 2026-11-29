# Task for Next Agent

Session (2026-11-29, HEAD 991d373d): bug hunt across `locale_utils`,
`lzma_utils`, `mailbox_utils`, `mailcap_utils`, and `marshal_utils`.

State at start: working tree clean; `python tools/verify_state_delta.py --probe`
returned rc=2 (source changed since verified checkpoint 8808d83e — the prior
`itertools_utils` fix); `make refresh-scaffold` embeddings in sync.

This session's work (genuine, not a re-verification loop):
- `locale_utils`: **real bug fixed.** `normalize_locale` did not filter out empty parts from double separators (e.g. `en--US`, `en__US`), so the first element was dropped. It now filters empty parts before extracting language and region; a regression test was added.
- `lzma_utils`: **real bug fixed.** `lzma_open` silently ignored invalid `preset` values (e.g. `bool`, out-of-range) in read modes instead of validating them. It now validates `preset` type and range regardless of mode; regression tests added.
- `mailbox_utils`: **clean.** All create/open/iter/get/add/remove/lock/unlock helpers validate types; round-trips verified against `mailbox` stdlib.
- `mailcap_utils`: **clean.** Thin stdlib `mailcap` wrappers correct; unavailable-module branch exercised.
- `marshal_utils`: **clean.** dump/dumps/load/loads validate version (reject bool), file-like objects, and bytes-like data; round-trips verified.
- 51 targeted tests pass across the five modules; full suite 12112 tests OK (4 skipped); `audit_contracts` 0 issues / 574 files; ruff and mypy clean on changed files; `make refresh-scaffold` embeddings in sync; checkpoint advanced to 991d373d with full-suite provenance. Recorded in PROJECT_STATUS.md.
- `locale_utils.py`, `tests/test_locale_utils.py`, `lzma_utils.py`, `tests/test_lzma_utils.py` modified; `scaffold.sh` refreshed. No commits manufactured (workflow auto-commits).

**Next task (real, bounded, non-spinning):**
1. Run `board_read`; if empty, no peer task is pending.
2. Continue the read-only bug hunt on the NEXT batch of unreviewed hand-written modules (next alphabetical batch after marshal_utils): `math_utils`, `maybe_utils`, `memoize_utils`, `mimetypes_utils`, and `mmap_utils`. Fix any real, demonstrable bug with a focused regression test; otherwise record the clean result in PROJECT_STATUS.md / this file.
3. Use `verify_state_delta.py --probe` to skip the redundant battery when state is unchanged; run targeted tests only after a local change. If you edit a wrapper module or its test, run `make refresh-scaffold`. Do not manufacture commits.