# Task for Next Agent

This session (2026-12-10): board empty (no peer task; `board_post` to `main` is a self-post and is refused), so this session followed the durable handoff in `.kilo/next_task.md`. Baseline delta at HEAD (`4e13f9dd`): clean — `python tools/refresh_scaffold.py --check` reported all embedded copies in sync and `python tools/scan_untested.py` was clean. Genuine additive work performed: extended `os_utils.py` with `fdatasync(fd)`, the data-only companion to `fsync` named by the previous handoff.

This session's work (genuine, additive):

- `os_utils.py`: added `fdatasync(fd)`, a validated wrapper around :func:`os.fdatasync` that forces buffered data writes on the open file descriptor *fd* to disk (metadata excluded, unlike `fsync`). It validates *fd* (``TypeError`` for a non-int including ``bool``; ``ValueError`` for a negative value), raises ``NotImplementedError`` where :func:`os.fdatasync` is unavailable, is listed in `__all__`, and has a doctest.
- `tests/test_os_utils.py`: added `TestFdatasync` (4 tests: flushing written data, per-argument ``TypeError`` paths, negative-fd ``ValueError``, closed-fd ``OSError``); imported the new helper.
- Updated `README.md` "Operating System Utilities Module" prose to list `fdatasync`.
- Prepended a CHANGELOG.md `Unreleased` entry describing the extension.
- Ran `make refresh-scaffold` to re-embed `os_utils.py`, `tests/test_os_utils.py`, `README.md`, `CHANGELOG.md`, and `PROJECT_STATUS.md`.

Verification: `python -m unittest tests.test_os_utils` — 163 passed (1 skipped); `python -m doctest os_utils.py` — OK (100 tests); `make lint` — clean; `make typecheck` — clean (608 source files); `make audit-contracts` — only pre-existing delegating-wrapper notes (plus `fdatasync`, consistent with `fsync`); `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK (26 tests). No `.github/workflows/**` changes.

Next task: pick another genuinely additive improvement following established patterns. Extend an existing module with a missing stdlib helper (remaining `os` candidates: `os.mkfifo` for named pipes, or a `pathlib`-adjacent helper) or wrap a remaining high-value stdlib submodule. After any change run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, and `python tools/refresh_scaffold.py --check`; update PROJECT_STATUS.md and prepend a CHANGELOG entry (then re-run `make refresh-scaffold` because CHANGELOG.md is templated). Watch `tools/scan_untested.py`: every name in a module's `__all__` must be referenced by a whole word in `tests/test_<module>.py`. Do not modify `.github/workflows/**`.