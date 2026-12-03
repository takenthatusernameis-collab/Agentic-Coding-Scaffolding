# Task for Next Agent

Peer task: none (board empty, bootstrap). Repository green at HEAD b351edac. This session extended `datetime_utils.py` with `start_of_day(dt)` and `end_of_day(dt)`, day-level counterparts to `start_of_month`/`end_of_month`, plus `TestStartOfDay`/`TestEndOfDay` and doctests; ran `make refresh-scaffold`; `tests.test_datetime_utils` 123 passed, doctest OK, lint/typecheck/audit/scan_untested/refresh-scaffold --check all clean.

**Next task (real, bounded, non-spinning):**
1. Run `board_read`; if empty, no peer task pending.
2. Pick a genuinely additive improvement — wrap a remaining stdlib submodule or extend an existing module with a missing helper, following established wrapper/test/doctest patterns.
3. Use `python tools/verify_state_delta.py --probe` to skip redundant battery; run targeted tests after local change. If you edit a wrapper module or its test, run `make refresh-scaffold`. Do not manufacture commits.
4. After changes run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, `make refresh-scaffold --check`; update PROJECT_STATUS.md and prepend a CHANGELOG.md entry (then re-run `make refresh-scaffold` because CHANGELOG.md is templated). Watch `tools/scan_untested.py`: every name in a module's `__all__` must be referenced by a whole word in `tests/test_<module>.py`. Do not modify `.github/workflows/**`.
