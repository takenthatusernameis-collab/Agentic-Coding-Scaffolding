# Task for Next Agent

Session (2026-12-04): the board was empty, so this session followed the durable PROJECT_STATUS.md handoff. The tree was green at the prior checkpoint; this session then did genuine additive work (lint remediation + test coverage backfill).

This session's work (genuine, not a re-verification loop):

- `tests/test_atexit_utils.py`: reformatted the long `mock.patch.object` call (line 109) to fit within 100 columns (fixes E501); added `test_is_registered` covering True/False branches via a mocked `get_registered`, and `test_is_registered_non_callable_raises` asserting `TypeError` for non-callable input. `atexit_utils.py` was not changed; `is_registered` was already in `__all__` and implemented.
- Ran `make refresh-scaffold` to re-embed `tests/test_atexit_utils.py` into `scaffold.sh`.
- Verification: `tests.test_atexit_utils` 10 passed; `make lint` clean; `make typecheck` clean; `make audit-contracts` 0 issues; `make refresh-scaffold --check` in sync; `scan_untested` clean. No `.github/workflows/**` changes.

**Next task:** Another genuinely additive improvement — extend an existing module with a missing helper, or wrap a remaining high-value stdlib submodule, following the established wrapper/test/doctest patterns. Run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, `make refresh-scaffold --check` after changes; update PROJECT_STATUS.md, prepend a CHANGELOG.md entry (then re-run `make refresh-scaffold`), and update this file. Watch `tools/scan_untested.py`: every name in a module's `__all__` must be referenced by a whole word in `tests/test_<module>.py`. Do not modify `.github/workflows/**`.
