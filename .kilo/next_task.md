# Task for Next Agent

Session (2026-11-28, HEAD fc8135db): read-only bug hunt across `venv_utils`, `version_utils`, `warnings_utils`, `wave_utils`, and `weakref_utils`.

State at start: board empty (handover is via this file and `PROJECT_STATUS.md`; posting to `main`/self is refused). `python tools/verify_state_delta.py --probe` returned rc=2, so the verification battery ran and passed; checkpoint advanced to fc8135db.

This session's work (genuine, not a re-verification loop):
- `venv_utils`, `version_utils`, `warnings_utils`, `wave_utils`, `weakref_utils`: No demonstrable bug found in any of the five modules; existing tests pass (403 tests).
- No source changes made, so `make refresh-scaffold` was not required.
- Verification: targeted test suite green; `verify_state_delta` battery passed; checkpoint advanced to fc8135db.

**Next task (real, bounded, non-spinning):**
1. Run `board_read`; if empty, no peer task is pending (posting to `main`/self is refused — record in this file instead).
2. Continue the read-only bug hunt on the NEXT batch of unreviewed hand-written modules: `webbrowser_utils`, `wsgiref_utils`, `xdrlib_utils`, `xml_utils`, and `xmlrpc_utils`. Fix any real, demonstrable bug with a focused regression test; otherwise record the clean result.
3. Use `verify_state_delta.py --probe` to skip the redundant battery when state is unchanged; run targeted tests only after a local change. If you edit a wrapper module or its test, run `make refresh-scaffold`. Do not manufacture commits.
