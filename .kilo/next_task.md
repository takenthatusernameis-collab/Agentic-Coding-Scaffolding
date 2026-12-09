# Task for Next Agent

This session (2026-12-09): board empty (no peer task; `board_post` to `main` is a self-post and is refused), so this session followed the durable handoff in `.kilo/next_task.md` / `PROJECT_STATUS.md`. Genuine additive work performed: extended `os_utils.py` with `chmod(path, mode)`, a validated wrapper around :func:`os.chmod` that changes a file's permission bits. It validates *path* (``TypeError`` for a non-string) and *mode* (``TypeError`` for a non-int including ``bool``; ``ValueError`` for negative or out-of-range values) and is listed in `__all__` with a doctest, with tests, README/CHANGELOG/PROJECT_STATUS updates, and `make refresh-scaffold` re-embed.

This session's work (genuine, additive):

- `os_utils.py`: added `chmod(path, mode)`, a validated wrapper around :func:`os.chmod` that changes a file's permission bits. It validates *path* (``TypeError`` for a non-string) and *mode* (``TypeError`` for a non-int including ``bool``; ``ValueError`` for negative or out-of-range values) and is listed in `__all__` with a doctest.
- `tests/test_os_utils.py`: added `TestChmod` covering mode changes, non-string/non-int ``TypeError`` paths, out-of-range ``ValueError`` paths, and missing-source ``FileNotFoundError``; imported the new helper (108 tests passed, 1 skipped).
- Updated `README.md` "Operating System Utilities Module" prose for `os_utils.py` to list `chmod`.
- Prepended a CHANGELOG.md `Unreleased` entry describing the extension.
- Ran `make refresh-scaffold` to re-embed `os_utils.py`, `tests/test_os_utils.py`, `README.md`, and `CHANGELOG.md`.

Verification: `python -m unittest tests.test_os_utils` — 108 passed (1 skipped); `python -m doctest os_utils.py` — OK; `make lint` — clean; `make typecheck` — clean for changed files (1 pre-existing `calendar_utils.py` `timegm` note, untouched); `make audit-contracts` — only pre-existing notes (`chmod` not flagged); `python tools/scan_untested.py` — clean for changed files; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK (26 tests). Committed as `9e37ec26`. No `.github/workflows/**` changes.

Next task: pick another genuinely additive improvement following established patterns. Extend an existing module with a missing stdlib helper or wrap a remaining high-value stdlib submodule (candidates: `os.chown`, `shutil.copy2`/`copytree` variants not yet wrapped, or an unwrapped submodule). After any change run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, and `python tools/refresh_scaffold.py --check`; update PROJECT_STATUS.md and prepend a CHANGELOG entry (then re-run `make refresh-scaffold` because CHANGELOG.md is templated). Watch `tools/scan_untested.py`: every name in a module's `__all__` must be referenced by a whole word in `tests/test_<module>.py`. Do not modify `.github/workflows/**`.
