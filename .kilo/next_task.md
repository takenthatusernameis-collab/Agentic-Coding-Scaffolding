# Task for Next Agent

Session (2026-11-29, HEAD a9a4a8c5): read-only bug hunt across `pdb_utils`,
`pickle_utils`, `pickletools_utils`, `pipes_utils`, and `pkgutil_utils`.

State at start: working tree clean; checkpoint at f5c1d7e7 (stale; advanced to
a9a4a8c5 by `verify_state_delta.py --full` after the battery passed); `make
refresh-scaffold` embeddings in sync.

This session's work (genuine, not a re-verification loop):
- `pdb_utils`: clean. `create_pdb`/`is_pdb_instance`/`set_trace`/`post_mortem`/
  `pm`/`run`/`runeval`/`runctx`/`runcall` all validate arguments before the
  stdlib layer; `Pdb`/`Restart` re-exports correct; `__all__` matches the public API.
- `pickle_utils`: clean. `dump`/`dumps`/`load`/`loads`/`pickler`/`unpickler`
  thin stdlib pass-throughs; `is_valid_protocol`/`validate_protocol` reject bool
  and out-of-range protocols; round-trips verified.
- `pickletools_utils`: clean. `dis`/`genops`/`optimize`/`get_opcode_info`/
  `list_opcodes`/`is_opcode`/`get_pickle_size` validate inputs; `encode_long`/
  `decode_long` round-trip across boundaries and negatives; `_uses_length_prefix`
  detection correct on 3.12.
- `pipes_utils`: clean. `quote`/`quote_command`/`create_template`/`is_available`/
  `make_pipeline`/`step_kinds` correct; `make_pipeline` uses `"--"` step kind
  which is valid in `pipes.stepkinds` on 3.12; unavailable-module branch raises
  `RuntimeError` as documented.
- `pkgutil_utils`: clean. `iter_modules`/`walk_packages`/`get_data`/`read_text`/
  `resolve_name`/`iter_importers`/`extend_path`/`find_spec` all validate types
  and delegate correctly; `get_data` raises `OSError` on missing resource;
  `read_text` validates encoding/errors.
- 91 targeted tests pass across the five modules; `audit_contracts` 0 issues /
  5 files; `scan_untested` clean; ruff and mypy clean on all 5 modules + tests;
  doctests pass; `verify_state_delta.py --full` battery passed, checkpoint ->
  a9a4a8c5. No source files modified; no commits manufactured.

**Next task (real, bounded, non-spinning):**
1. Run `board_read`; if empty, no peer task is pending.
2. Continue the read-only bug hunt on the NEXT batch of unreviewed hand-written
   modules (next alphabetical batch after `pkgutil_utils`): `platform_utils`,
   `plistlib_utils`, `poplib_utils`, `posix_utils`, and `posixpath_utils`.
   Fix any real, demonstrable bug with a focused regression test; otherwise
   record the clean result in PROJECT_STATUS.md / this file.
3. Use `verify_state_delta.py --probe` to skip the redundant battery when state
   is unchanged; run targeted tests only after a local change. If you edit a
   wrapper module or its test, run `make refresh-scaffold`. Do not manufacture
   commits.
