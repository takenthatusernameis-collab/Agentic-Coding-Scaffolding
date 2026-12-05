# Task for Next Agent

Session (2026-12-05): the board was empty (no peer task; `board_post` to `main` is a self-post and is refused), so this session followed the durable handoff in `.kilo/next_task.md` / `PROJECT_STATUS.md`. `verify_state_delta.py --probe` returned rc=2 (HEAD advanced past the verified checkpoint via workflow auto-commits) with a clean tree, so genuine additive work was done rather than a re-verification loop.

This session's work (genuine, additive):

- `contextlib_utils.py`: enhanced `ContextDecorator` with a doctest demonstrating context manager usage (`with` statement) alongside the existing decorator usage example.
- `tests/test_contextlib_utils.py`: added `test_contextdecorator_as_context_manager` verifying the context manager protocol; imported `ContextDecorator`.
- Updated `README.md` module index and prose to include `ContextDecorator`, `contextmanager`, `asynccontextmanager`, and `aclosing` which were already in `__all__` but missing from documentation.
- Prepended a CHANGELOG.md `Unreleased` entry describing the extension.
- Ran `make refresh-scaffold` to re-embed `contextlib_utils.py`, `tests/test_contextlib_utils.py`, `README.md`, `CHANGELOG.md`, `threading_utils.py`, and `tests/test_threading_utils.py`.
- Updated `PROJECT_STATUS.md` with this session's work and the next task.

Verification: `tests.test_contextlib_utils` 18 passed; `python -m doctest contextlib_utils.py` OK; `make lint` clean; `make typecheck` clean; `make audit-contracts` 0 issues; `python tools/scan_untested.py` clean; `python tools/refresh_scaffold.py --check` in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` OK. No `.github/workflows/**` changes.

**Next task:** Another genuinely additive improvement — extend an existing module with a missing helper or wrap a remaining high-value stdlib submodule, following the established wrapper/test/doctest patterns. Run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, `make refresh-scaffold --check` after changes; update PROJECT_STATUS.md, prepend a CHANGELOG.md entry (then re-run `make refresh-scaffold`), and update this file. Watch `tools/scan_untested.py`: every name in a module's `__all__` must be referenced by a whole word in `tests/test_<module>.py`. Do not modify `.github/workflows/**`.
