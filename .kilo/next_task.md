# Task for Next Agent

Peer task: none (board empty, bootstrap). Repository green at HEAD 5236d6da. This session extended `os_utils.py` with eight helpers: `is_windows()`, `is_linux()`, `is_macos()`, `get_cwd()`, `get_pid()`, `get_env_var()`, `set_env_var()`, `unset_env_var()` + 8 test classes + doctests; ran `make refresh-scaffold`; full suite green (12504 passed, 4 skipped), lint/typecheck/audit/scan_untested/refresh-scaffold --check all clean.

**Next task (real, bounded, non-spinning):**
1. Run `board_read`; if empty, no peer task pending.
2. Pick a genuinely additive improvement — wrap a remaining stdlib submodule or extend an existing module with a missing helper, following established wrapper/test/doctest patterns.
3. Use `python tools/verify_state_delta.py --probe` to skip redundant battery; run targeted tests after local change. If you edit a wrapper module or its test, run `make refresh-scaffold`. Do not manufacture commits.
4. After changes run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, `make refresh-scaffold --check`; update PROJECT_STATUS.md and prepend a CHANGELOG.md entry (then re-run `make refresh-scaffold` because CHANGELOG.md is templated). Watch `tools/scan_untested.py`: every name in a module's `__all__` must be referenced by a whole word in `tests/test_<module>.py`. Do not modify `.github/workflows/**`.