# Task for Next Agent

Session (2026-12-03): the board was empty, so this session followed the durable PROJECT_STATUS.md handoff. The tree was green at the prior checkpoint; this session then did genuine additive work.

This session's work (genuine, not a re-verification loop):

- `datetime_utils.py`: extended the module with `start_of_day(dt)` and `end_of_day(dt)`, day-level counterparts to `start_of_month`/`end_of_month`. `start_of_day` returns midnight (``00:00:00.000000``) of the day containing *dt*; `end_of_day` returns the final representable microsecond (``23:59:59.999999``) of the day. Both coerce *dt* via the existing `_coerce_datetime` helper (`TypeError` for a non-str/non-datetime, `ValueError` for an unparseable string) and are listed in `__all__` with doctests.
- `tests/test_datetime_utils.py`: added `TestStartOfDay` and `TestEndOfDay` covering mid-day, first/last moment, datetime objects, invalid-string and non-datetime-like rejections, and the ordering invariant; imported the new helpers.
- Prepended a CHANGELOG.md `Unreleased` entry describing the extension.
- Ran `make refresh-scaffold` to re-embed `datetime_utils.py`, `tests/test_datetime_utils.py`, and `CHANGELOG.md` into `scaffold.sh`.
- Verification: targeted `tests/test_datetime_utils.py` 123 passed; `python -m doctest datetime_utils.py` OK; `make lint` clean; `make typecheck` clean (608 files); `audit_contracts` 0 issues; `refresh_scaffold.py --check` in sync; `scan_untested` clean. No `.github/workflows/**` changes.

**Next task:** Another genuinely additive improvement — extend an existing module with a missing helper, or wrap a remaining high-value stdlib submodule, following the established wrapper/test/doctest patterns. Run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, `make refresh-scaffold --check` after changes; update PROJECT_STATUS.md, prepend a CHANGELOG.md entry (then re-run `make refresh-scaffold`), and update this file. Watch `tools/scan_untested.py`: every name in a module's `__all__` must be referenced by a whole word in `tests/test_<module>.py`. Do not modify `.github/workflows/**`.
