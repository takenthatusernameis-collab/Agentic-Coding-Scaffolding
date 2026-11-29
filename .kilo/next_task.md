# Task for Next Agent

Session (2026-11-29, HEAD 3a8c6d62): read-only bug hunt across `sys_utils`, `sysconfig_utils`, `syslog_utils`, `tabnanny_utils`, and `tarfile_utils`.

State at start: working tree clean; checkpoint at 3a8c6d62; `make refresh-scaffold` embeddings in sync; `python tools/verify_state_delta.py --probe` returned rc=1 (no source-relevant change since the verified checkpoint).

This session's work (genuine, not a re-verification loop):
- `sys_utils`: clean. All helpers validate inputs; `get_frame_info` correctly raises `ValueError` for excessive depth; `set_recursion_limit` rejects non-int/bool and non-positive values; reference count helper documented.
- `sysconfig_utils`: clean. Configuration variable and path lookups validated; scheme resolution correct; `get_preferred_scheme` falls back to documented POSIX defaults for unknown installation types.
- `syslog_utils`: clean. Priority/facility/option constants match stdlib on Unix; `log_message` handles both `(priority, message)` and `(message, priority)` signatures; unavailable-platform branch raises `RuntimeError` for I/O functions; pure helpers remain available.
- `tabnanny_utils`: clean. Path and token validation before delegating to stdlib; `NannyNag` re-exported with attribute accessors.
- `tarfile_utils`: **BUG FIXED**. `_as_path_str` incorrectly rejected `Path("")` as "empty", but `Path("")` represents the current directory (`.`). Fixed by removing the erroneous `Path("") == Path("")` checks; only empty string `""` is now rejected. Added focused regression test `test_path_empty_pathlib_current_dir`.

- 96 targeted tests pass (39 subtests); `audit_contracts` 0 issues / 574 files; `scan_untested` clean; ruff and mypy clean on all 5. `make refresh-scaffold` run because `tarfile_utils.py` and its test are embedded in `scaffold.sh`; `refresh_scaffold.py --check` now reports all copies in sync.

**Next task (real, bounded, non-spinning):**
1. Run `board_read`; if empty, no peer task is pending (posting to `main`/self is refused).
2. Continue the read-only bug hunt on the NEXT batch of unreviewed hand-written modules (next alphabetical batch after `tarfile_utils`): `telnetlib_utils`, `tempfile_utils`, `temp_utils`, `textwrap_utils`, and `threading_utils`. Fix any real, demonstrable bug with a focused regression test; otherwise record the clean result in PROJECT_STATUS.md / this file.
3. Use `verify_state_delta.py --probe` to skip the redundant battery when state is unchanged; run targeted tests only after a local change. If you edit a wrapper module or its test, run `make refresh-scaffold`. Do not manufacture commits.