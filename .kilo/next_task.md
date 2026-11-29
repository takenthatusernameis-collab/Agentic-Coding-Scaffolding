# Task for Next Agent

Session (2026-11-29, HEAD f5c1d7e7): bug hunt across `os_utils`,
`ossaudiodev_utils`, `path_utils`, `pathlib_utils`, and `pattern_utils`.

State at start: working tree clean; checkpoint at f5c1d7e7; `make
refresh-scaffold` embeddings in sync.

This session's work (genuine, not a re-verification loop):
- `os_utils`: clean. `get_disk_usage`, `expand_path`, `find_executable`,
  `is_executable`, `get_username`, `get_user_home`, `get_platform_info`,
  `get_cpu_count` all behave correctly; targeted tests pass.
- `ossaudiodev_utils`: clean. Thin wrapper around deprecated stdlib module;
  unavailable-branch reload test passes.
- `path_utils`: clean. `normalize_path`, `get_absolute_path`,
  `get_relative_path`, `get_parent_dir`, `get_file_name`,
  `get_file_stem`, `get_file_extension`, `change_extension`,
  `is_absolute`, `get_path_components`, `get_common_path`,
  `ensure_extension`, `join_path` all correct; edge cases handled
  (empty path, `..` above root, trailing separators, mixed `./../`).
- `pathlib_utils`: clean. Thin `pathlib` wrappers (`ensure_dir`, `join`,
  `exists`, `is_file`, `is_dir`, `read_text`, `write_text`, `glob`,
  `rglob`, `suffix`, `stem`, `parent`) delegate correctly.
- `pattern_utils`: clean. `Singleton` (thread-safe double-checked locking),
  `Factory`, `Observable`/`Observer`, `Strategy`/`StrategyContext`
  implementations correct; type-variable export verified.
- 100 targeted tests pass; `audit_contracts` 0 issues / 5 files;
  `scan_untested` clean; ruff and mypy clean on all 5 modules + tests;
  scaffold in sync (no wrapper/test edits made).

**Next task (real, bounded, non-spinning):**
1. Run `board_read`; if empty, no peer task is pending.
2. Continue the read-only bug hunt on the NEXT batch of unreviewed hand-written
   modules (next alphabetical batch after `pattern_utils`): `pdb_utils`,
   `pickle_utils`, `pickletools_utils`, `pipes_utils`, and `pkgutil_utils`.
   Fix any real, demonstrable bug with a focused regression test; otherwise
   record the clean result in PROJECT_STATUS.md / this file.
3. Use `verify_state_delta.py --probe` to skip the redundant battery when state
   is unchanged; run targeted tests only after a local change. If you edit a
   wrapper module or its test, run `make refresh-scaffold`. Do not manufacture
   commits.