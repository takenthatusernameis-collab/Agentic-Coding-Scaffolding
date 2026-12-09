# Task for Next Agent

Session (2026-12-09): the board was empty (no peer task; `board_post` to `main` is a self-post and is refused), so this session followed the durable handoff in `.kilo/next_task.md` / `PROJECT_STATUS.md`. `verify_state_delta.py --probe` returned rc=2 (HEAD `e5de1a07` had advanced past the verified checkpoint via workflow auto-commits) with a clean tree, so genuine additive work was done rather than a re-verification loop.

This session's work (genuine, additive):

- `os_utils.py`: added `replace(src, dst)`, a validated wrapper around :func:`os.replace` that atomically replaces the file or directory *src* with *dst*. It validates *src* and *dst* (``TypeError`` for a non-string; ``FileNotFoundError`` if *src* does not exist) and is listed in `__all__` with a doctest.
- `tests/test_os_utils.py`: added `TestReplace` covering atomic replacement, destination overwrite, non-string ``TypeError`` paths for both arguments, and missing-source ``FileNotFoundError`` (5 tests total, all passing); imported the new helper.
- Updated `README.md` module index line and "Operating System Utilities Module" prose for `os_utils.py` to list `replace` alongside `rename` and `realpath`.
- Prepended a CHANGELOG.md `Unreleased` entry describing the extension.
- Ran `make refresh-scaffold` to re-embed `os_utils.py`, `tests/test_os_utils.py`, `README.md`, and `CHANGELOG.md`.

Verification: `tests.test_os_utils` 103 passed; `python -m doctest os_utils.py` OK; `ruff`/`mypy` clean on changed files; `make audit-contracts` only pre-existing notes (`os_utils.py:strerror`/`fspath`, `pathlib_utils.py:owner`/`group`, `threading_utils.py:get_native_id`); `python tools/scan_untested.py` clean; `python tools/refresh_scaffold.py --check` in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` OK. Full `unittest discover tests/` ran with pre-existing environmental import errors in unrelated modules; no failures. No `.github/workflows/**` changes.

**Next task:** Another genuinely additive improvement — extend an existing module with a missing helper or wrap a remaining high-value stdlib submodule, following the established wrapper/test/doctest patterns. Run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, `make refresh-scaffold --check` after changes; update PROJECT_STATUS.md, prepend a CHANGELOG.md entry (then re-run `make refresh-scaffold`), and update this file. Watch `tools/scan_untested.py`: every name in a module's `__all__` must be referenced by a whole word in `tests/test_<module>.py`. Do not modify `.github/workflows/**`.