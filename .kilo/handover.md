# Task for Next Agent

Session (2026-12-04): the board was empty, so this session followed the durable PROJECT_STATUS.md handoff. The tree was green at the prior checkpoint; this session then did genuine additive work.

This session's work (genuine, not a re-verification loop):

- `pathlib_utils.py`: extended the module with three path manipulation helpers: `absolute(path)` returns an absolute version of a path without resolving symlinks or `..` components (unlike `resolve`); `expanduser(path)` expands leading `~` and `~user` constructs to the user's home directory; `match(path, pattern)` tests whether a path matches a glob pattern (matching the entire path string with `*` matching any characters including separators). All three are listed in `__all__` with doctests.
- `tests/test_pathlib_utils.py`: added `test_absolute`, `test_expanduser`, `test_match` covering behavior and edge cases; imported the new helpers.
- Prepended a CHANGELOG.md `Unreleased` entry describing the extension.
- Ran `make refresh-scaffold` to re-embed `pathlib_utils.py`, `tests/test_pathlib_utils.py`, and the templated `CHANGELOG.md` into `scaffold.sh`.
- Verification: targeted `tests/test_pathlib_utils.py` 19 passed; `python -m doctest pathlib_utils.py` OK; `make lint` clean; `make typecheck` clean (608 files); `audit_contracts` 0 issues; `refresh_scaffold.py --check` in sync; `scan_untested` clean. No `.github/workflows/**` changes.

**Next task:** Another genuinely additive improvement — extend an existing module with a missing helper, or wrap a remaining high-value stdlib submodule, following the established wrapper/test/doctest patterns. Run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, `make refresh-scaffold --check` after changes; update PROJECT_STATUS.md, prepend a CHANGELOG.md entry (then re-run `make refresh-scaffold`), and update this file. Watch `tools/scan_untested.py`: every name in a module's `__all__` must be referenced by a whole word in `tests/test_<module>.py`. Do not modify `.github/workflows/**`.
