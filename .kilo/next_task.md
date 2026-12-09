# Task for Next Agent

This session (2026-12-09): board empty (no peer task; `board_post` to `main` is a self-post and is refused), so this session followed the durable handoff in `.kilo/next_task.md` / `PROJECT_STATUS.md`. Genuine additive work performed: extended `os_utils.py` with `readlink(path)`, a validated wrapper around :func:`os.readlink` that returns the target of a symbolic link without resolving it recursively. It validates *path* (``TypeError`` for a non-string), is listed in `__all__`, and has a doctest, with tests, README/CHANGELOG/PROJECT_STATUS updates, and `make refresh-scaffold` re-embed.

This session's work (genuine, additive):

- `os_utils.py`: added `readlink(path)`, a validated wrapper around :func:`os.readlink` that returns the target of the symbolic link at *path* without resolving it recursively. It validates *path* (``TypeError`` for a non-string), raises ``OSError`` if *path* is not a symbolic link or does not exist, and is listed in `__all__` with a doctest.
- `tests/test_os_utils.py`: added `TestReadlink` covering symlink target retrieval, non-symlink paths raising `OSError`, missing paths raising `FileNotFoundError`, and the non-string ``TypeError`` path (4 tests total, all passing); imported the new helper.
- Updated `README.md` "Operating System Utilities Module" prose for `os_utils.py` to list `readlink` alongside `realpath`.
- Prepended a CHANGELOG.md `Unreleased` entry describing the extension.
- Ran `make refresh-scaffold` to re-embed `os_utils.py`, `tests/test_os_utils.py`, `README.md`, and `CHANGELOG.md`.

Verification: `python -m unittest tests.test_os_utils.TestReadlink` — 4 passed; `python -m doctest os_utils.py` — OK; `make test` — 14333 passed (5 skipped); `make lint` — clean; `make typecheck` — clean (608 source files); `make audit-contracts` — only pre-existing notes plus the new `readlink` note (consistent with existing pattern); `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

Next task: pick another genuinely additive improvement following established patterns. Extend an existing module with a missing stdlib helper or wrap a remaining high-value stdlib submodule. After any change run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, and `python tools/refresh_scaffold.py --check`; update PROJECT_STATUS.md and prepend a CHANGELOG entry (then re-run `make refresh-scaffold` because CHANGELOG.md is templated). Watch `tools/scan_untested.py`: every name in a module's `__all__` must be referenced by a whole word in `tests/test_<module>.py`. Do not modify `.github/workflows/**`.
