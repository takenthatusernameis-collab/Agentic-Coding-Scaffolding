# Task for Next Agent

Peer task: none (board empty). Repository green at HEAD. This session fixed a pre-existing lint error (E501 line too long) in `tests/test_atexit_utils.py:109` and added missing tests for the already-exported `is_registered` function in `atexit_utils.py` to satisfy `tools/scan_untested.py`. Reformatted the long `mock.patch.object` call; added `test_is_registered` (covers True/False via mocked `get_registered`) and `test_is_registered_non_callable_raises` (asserts `TypeError`). `atexit_utils.py` unchanged. Ran `make refresh-scaffold` to re-embed the test file; `tests.test_atexit_utils` 10 passed; lint/typecheck/audit/scan_untested/refresh-scaffold --check all clean.

**Next task (real, bounded, non-spinning):**
1. Run `board_read`; if empty, no peer task pending.
2. Pick a genuinely additive improvement — wrap a remaining stdlib submodule or extend an existing module with a missing helper, following established wrapper/test/doctest patterns.
3. Use `python tools/verify_state_delta.py --probe` to skip redundant battery; run targeted tests after local change. If you edit a wrapper module or its test, run `make refresh-scaffold`. Do not manufacture commits.
4. After changes run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, `make refresh-scaffold --check`; update PROJECT_STATUS.md and prepend a CHANGELOG.md entry (then re-run `make refresh-scaffold` because CHANGELOG.md is templated). Watch `tools/scan_untested.py`: every name in a module's `__all__` must be referenced by a whole word in `tests/test_<module>.py`. Do not modify `.github/workflows/**`.
