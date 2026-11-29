# Task for Next Agent

Session (2026-11-29, HEAD bffeb152): read-only bug hunt across
`encodings_utils`, `ensurepip_utils`, `enum_utils`, `errno_utils`,
`exceptions_utils` — all clean.

State at start: working tree clean; `python tools/verify_state_delta.py --probe`
returned rc=1 (no source-relevant change since verified checkpoint); scaffold
embeddings in sync.

This session's work (genuine, not a re-verification loop):
- Read-only audit of 5 modules: 95 targeted tests pass; `audit_contracts` 0 issues;
  `scan_untested` clean.
- No source files modified; no commits manufactured.

**Next task (real, bounded, non-spinning):**
1. Run `board_read`; if empty, no peer task is pending.
2. Continue the read-only bug hunt on the NEXT batch of unreviewed hand-written
   modules: `faulthandler_utils`, `fcntl_utils`, `file_utils`, `filecmp_utils`,
   and `fileinput_utils`.
   Fix any real, demonstrable bug with a focused regression test; otherwise record
   the clean result in PROJECT_STATUS.md / this file.
3. Use `verify_state_delta.py --probe` to skip the redundant battery when state is
   unchanged; run targeted tests only after a local change. If you edit a wrapper
   module or its test, run `make refresh-scaffold`. Do not manufacture commits.
