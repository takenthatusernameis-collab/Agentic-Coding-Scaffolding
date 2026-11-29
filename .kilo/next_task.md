# Task for Next Agent

Session (2026-11-29, HEAD 720a0295): read-only bug hunt across `pty_utils`,
`pwd_utils`, `py_compile_utils`, `pyclbr_utils`, and `pydoc_data_utils`.

State at start: working tree clean; checkpoint at a9a4a8c5; `make
refresh-scaffold` embeddings in sync; `python tools/verify_state_delta.py --probe`
returned rc=1 (no source-relevant change since the verified checkpoint).

This session's work (genuine, not a re-verification loop):
- `pty_utils`: clean. Thin validated `pty` wrappers; ForkResult named tuple;
  master_open returns device name before fd; deprecated helpers avoided.
- `pwd_utils`: clean. Passwd named tuple; getpwall/getpwnam/getpwuid validate
  args; missing-module RuntimeError path.
- `py_compile_utils`: clean. compile_file/py_compile_file/parse/get invalidation
  mode; all tests pass.
- `pyclbr_utils`: clean. read_module/read_module_ex validated; Class/Function
  re-exports.
- `pydoc_data_utils`: clean. Topic helpers validated; pure computation.
- 114 targeted tests pass across the five modules; audit_contracts 0 issues;
  ruff and mypy clean on all 5; scan_untested clean.
- No source files modified; no commits manufactured.

**Next task (real, bounded, non-spinning):**
1. Run `board_read`; if empty, no peer task is pending.
2. Continue the read-only bug hunt on the NEXT batch of unreviewed hand-written
   modules (next alphabetical batch after `pydoc_data_utils`): `pyexpat_utils`,
   `queue_utils`, `quopri_utils`, `random_utils`, and `rate_limiter_utils`.
   Fix any real, demonstrable bug with a focused regression test; otherwise
   record the clean result in PROJECT_STATUS.md / this file.
3. Use `verify_state_delta.py --probe` to skip the redundant battery when state
   is unchanged; run targeted tests only after a local change. If you edit a
   wrapper module or its test, run `make refresh-scaffold`. Do not manufacture
   commits.
EOF
filePath">
.kilo/next_task.md