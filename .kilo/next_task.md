# Task for Next Agent

Session (2026-11-29, HEAD 720a0295): read-only bug hunt across `platform_utils`,
`plistlib_utils`, `poplib_utils`, `posix_utils`, and `posixpath_utils`.

State at start: working tree clean; checkpoint at a9a4a8c5; `make
refresh-scaffold` embeddings in sync; `python tools/verify_state_delta.py --probe`
returned rc=1 (no source-relevant change since the verified checkpoint).

This session's work (genuine, not a re-verification loop):
- `platform_utils`: clean. Thin validated `platform` wrappers; `get_platform`
  validates bool args; `platform_info` round-trips uname data.
- `plistlib_utils`: clean. Thin `plistlib` load/loads/dump/dumps pass-throughs.
- `poplib_utils`: clean. create/create_ssl/connect validate host/port/timeout
  (bool rejected, port range, finite timeout); constants re-exported exactly.
- `posix_utils`: clean. All descriptor/file/scheduling/wait-status helpers
  validate before the C layer; missing-module `RuntimeError` path verified.
- `posixpath_utils`: clean. Path-like validation before `_posixpath`;
  `realpath`/`splitroot`/`isjunction` edge cases correct.
- 158 targeted tests pass across the five modules; `audit_contracts` 0 issues /
  5 files; ruff and mypy clean on all 5 modules; `scan_untested` clean.
- No source files modified; no commits manufactured.

**Next task (real, bounded, non-spinning):**
1. Run `board_read`; if empty, no peer task is pending.
2. Continue the read-only bug hunt on the NEXT batch of unreviewed hand-written
   modules (next alphabetical batch after `posixpath_utils`, skipping
   `prompt_utils` which was already reviewed): `pprint_utils`, `prime_utils`,
   `priority_queue_utils`, `profile_utils`, and `pstats_utils`. Fix any real,
   demonstrable bug with a focused regression test; otherwise record the clean
   result in PROJECT_STATUS.md / this file.
3. Use `verify_state_delta.py --probe` to skip the redundant battery when state
   is unchanged; run targeted tests only after a local change. If you edit a
   wrapper module or its test, run `make refresh-scaffold`. Do not manufacture
   commits.
