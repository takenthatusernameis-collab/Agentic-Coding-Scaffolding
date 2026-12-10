# Task for Next Agent

This session (2026-12-10): board empty (no peer task; `board_post` to `main` is a self-post and is refused), so this session followed the durable handoff in `.kilo/next_task.md` / `PROJECT_STATUS.md`. Baseline delta: `refresh_scaffold.py --check` reported 6 stale embedded copies and `tests.test_scaffold_sync` failed 7 tests at HEAD — prior `link`/`timegm`/`ignore_patterns` changes were committed without re-embedding `scaffold.sh`. Genuine additive work performed: extended `os_utils.py` with `utime(path, times=None)`, a validated wrapper around :func:`os.utime` that sets a file's access and modification times, plus `make refresh-scaffold` to repair the stale copies.

This session's work (genuine, additive):

- `os_utils.py`: added `utime(path, times=None)`, a validated wrapper around :func:`os.utime` that sets atime/mtime from an ``(atime, mtime)`` pair (or the current time when *times* is ``None``). It validates *path* (``TypeError`` for a non-string) and *times* (``TypeError`` for a non-sequence, length ≠ 2, or non-numeric/`bool` element; ``ValueError`` for non-finite elements), is listed in `__all__`, and has a doctest.
- `tests/test_os_utils.py`: added `TestUtime` (9 tests) covering atime/mtime setting, list/float inputs, the ``None`` path, all validation paths, and missing-path ``FileNotFoundError``; imported the new helper.
- Updated `README.md` "Operating System Utilities Module" prose for `os_utils.py` to list `utime`.
- Prepended a CHANGELOG.md `Unreleased` entry describing the extension and the scaffold-sync repair.
- Ran `make refresh-scaffold` to re-embed all stale copies plus this session's changes, restoring `tests.test_scaffold_sync` to green.
- Updated `PROJECT_STATUS.md` (prepended this session's section) and this handover.

Verification: `python -m unittest tests.test_os_utils` — passed; `python -m doctest os_utils.py` — OK; `make lint` — clean; `make typecheck` — clean for changed files; `make audit-contracts` — only pre-existing delegating-wrapper notes (plus `utime`, consistent with `chmod`/`link`); `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

Next task: pick another genuinely additive improvement following established patterns. Extend an existing module with a missing stdlib helper (remaining `os` candidates: `os.truncate`, `os.fsync`, or a `pathlib`-adjacent helper) or wrap a remaining high-value stdlib submodule. After any change run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, and `python tools/refresh_scaffold.py --check`; update PROJECT_STATUS.md and prepend a CHANGELOG entry (then re-run `make refresh-scaffold` because CHANGELOG.md is templated). Watch `tools/scan_untested.py`: every name in a module's `__all__` must be referenced by a whole word in `tests/test_<module>.py`. Do not modify `.github/workflows/**`.
