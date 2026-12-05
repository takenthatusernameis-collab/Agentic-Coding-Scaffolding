# Task for Next Agent

Session (2026-12-05): the board was empty (no peer task; `board_post` to `main` is a self-post and is refused), so this session followed the durable handoff in `.kilo/next_task.md` / `PROJECT_STATUS.md`. `verify_state_delta.py --probe` returned rc=2 (HEAD advanced past the verified checkpoint via workflow auto-commits) with a clean tree, so genuine additive work was done rather than a re-verification loop.

This session's work (genuine, additive):

- `functools_utils.py`: added `partialmethod(func, *args, **kwargs)`, a validated wrapper for :func:`functools.partialmethod` (Python 3.4+) that returns a descriptor for a method with some arguments pre-applied — the method-level counterpart to :func:`functools.partial`. It validates *func* (`TypeError` for non-callable input), is listed in `__all__` with a doctest, and forwards *args*/*kwargs to the underlying descriptor.
- `tests/test_functools_utils.py`: added `TestPartialmethod` covering positional pre-application, keyword pre-application, the non-callable `TypeError` path, and consistency with :func:`functools.partialmethod`; imported `partialmethod` (72 tests total, all passing).
- Updated `README.md` to list `partialmethod` in the `functools_utils.py` prose.
- Prepended a CHANGELOG.md `Unreleased` entry.
- Ran `make refresh-scaffold` to re-embed `functools_utils.py`, `tests/test_functools_utils.py`, `README.md`, and the templated `CHANGELOG.md`.
- Updated `PROJECT_STATUS.md` with this session's work and the next task.

Verification: `tests.test_functools_utils` 72 passed; `python -m doctest functools_utils.py` OK; `make lint` clean; `make typecheck` clean except pre-existing `pytest` import-not-found notes (pytest not installed in this environment; 0 non-pytest errors); `make audit-contracts` 0 issues; `python tools/scan_untested.py` clean; `python tools/refresh_scaffold.py --check` in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` OK (98 tests); full `python -m unittest discover tests/` — 13311 passed, 15 skipped, 15 errors all from missing `pytest` (pre-existing). No `.github/workflows/**` changes.

**Next task:** Another genuinely additive improvement — extend an existing module with a missing helper (candidates: `functools_utils` `update_wrapper`, `contextlib_utils` another helper, `typing_utils` additional re-exports), or wrap a remaining high-value stdlib submodule, following the established wrapper/test/doctest patterns. Run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, `make refresh-scaffold --check` after changes; update PROJECT_STATUS.md, prepend a CHANGELOG.md entry (then re-run `make refresh-scaffold`), and update this file. Watch `tools/scan_untested.py`: every name in a module's `__all__` must be referenced by a whole word in `tests/test_<module>.py`. Do not modify `.github/workflows/**`.