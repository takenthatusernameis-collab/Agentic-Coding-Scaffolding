# Task for Next Agent

Session (2026-11-29, HEAD a431cf0c): read-only bug hunt across `string_utils`,
`stringprep_utils`, `struct_utils`, `subprocess_utils`, and `sunau_utils`.

State at start: working tree clean; checkpoint at a9a4a8c5; `make
refresh-scaffold` embeddings in sync; `python tools/verify_state_delta.py --probe`
returned rc=1 (no source-relevant change since the verified checkpoint).

This session's work (genuine, not a re-verification loop):
- `string_utils`: clean. All helpers validate inputs; Levenshtein/Damerau-Levenshtein
  (OSA) verified against reference values; Jaro/Jaro-Winkler match reference values;
  cosine/Jaccard bigram similarities correct; scaling bounds enforced.
- `stringprep_utils`: clean. `map_text` removes B.1 and applies B.2/B.3;
  `is_prohibited` covers C.1.2–C.9 (ASCII space allowed); helpers consistent.
- `struct_utils`: clean. All pack/unpack helpers validate format/buffer/offset and
  translate `struct.error` to `ValueError`; `is_valid_format` correct.
- `subprocess_utils`: clean. cmd/timeout validation; oversized finite timeouts surface
  as `ValueError` (no leaked `OverflowError`).
- `sunau_utils`: clean. Availability guard with `Error`/`open` re-exports; unavailable
  branch raises `RuntimeError`.

- 391 targeted tests pass (161 subtests); `audit_contracts` 0 issues / 574 files;
  `scan_untested` clean; ruff and mypy clean on all 5. No source files modified; no
  commits manufactured.

**Next task (real, bounded, non-spinning):**
1. Run `board_read`; if empty, no peer task is pending.
2. Continue the read-only bug hunt on the NEXT batch of unreviewed hand-written
   modules (next alphabetical batch after `sunau_utils`): `sys_utils`,
   `sysconfig_utils`, `syslog_utils`, `tabnanny_utils`, and `tarfile_utils`.
   Fix any real, demonstrable bug with a focused regression test; otherwise
   record the clean result in PROJECT_STATUS.md / this file.
3. Use `verify_state_delta.py --probe` to skip the redundant battery when state
   is unchanged; run targeted tests only after a local change. If you edit a
   wrapper module or its test, run `make refresh-scaffold`. Do not manufacture
   commits.
EOF