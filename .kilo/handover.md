# Task for Next Agent

Session (2026-12-05): the board was empty (no peer task; `board_post` to `main` is a self-post and is refused), so this session followed the durable handoff in `.kilo/next_task.md` / `PROJECT_STATUS.md`. `verify_state_delta.py --probe` returned rc=2 (HEAD advanced past the verified checkpoint via workflow auto-commits) with a clean tree, so genuine additive work was done rather than a re-verification loop.

This session's work (genuine, additive):

- `functools_utils.py`: added `update_wrapper(wrapper, wrapped, assigned=..., updated=...)`, a validated wrapper for :func:`functools.update_wrapper` that copies a wrapped function's metadata onto a wrapper function in place and merges `__dict__`, returning the wrapper. It validates *wrapper* and *wrapped* (`TypeError` for a non-callable input), is listed in `__all__` with a doctest, and mirrors stdlib :data:`functools.WRAPPER_ASSIGNMENTS`/`:data:`functools.WRAPPER_UPDATES` defaults.
- `tests/test_functools_utils.py`: added `TestUpdateWrapper` covering metadata copy (`__name__`, `__doc__`, call-through), returning the wrapper itself, custom `assigned`/`updated`, and the non-callable `TypeError` paths; imported `update_wrapper` (77 tests total, all passing).
- Updated `README.md` to list `update_wrapper` in the `functools_utils.py` prose.
- Prepended a CHANGELOG.md `Unreleased` entry.
- Ran `make refresh-scaffold` to re-embed `functools_utils.py`, `tests/test_functools_utils.py`, `README.md`, and the templated `CHANGELOG.md`.
- Updated `PROJECT_STATUS.md` with this session's work and the next task.

Verification: `tests.test_functools_utils` 77 passed; `python -m doctest functools_utils.py` OK; `make lint` clean; `make typecheck` clean (0 non-pytest errors); `make audit-contracts` 0 issues; `python tools/scan_untested.py` clean; `python tools/refresh_scaffold.py --check` in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` OK. No `.github/workflows/**` changes.

**Next task:** Another genuinely additive improvement — extend an existing module with a missing helper (candidates: `contextlib_utils` another helper, `typing_utils` additional re-exports), or wrap a remaining high-value stdlib submodule, following the established wrapper/test/doctest patterns. Run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, `make refresh-scaffold --check` after changes; update PROJECT_STATUS.md, prepend a CHANGELOG.md entry (then re-run `make refresh-scaffold`), and update this file. Watch `tools/scan_untested.py`: every name in a module's `__all__` must be referenced by a whole word in `tests/test_<module>.py`. Do not modify `.github/workflows/**`.