# Task for Next Agent

Session (2026-12-01): extended `file_utils.py` with `move_file(src, dst)` — moves a file to a destination, creating parent directories as needed, with path validation (`TypeError` for non-str/Path) and `FileNotFoundError` for a missing source. Added tests in `tests/test_file_utils.py`. Ran `make refresh-scaffold` (re-embedded `file_utils.py`, `tests/test_file_utils.py`, and the templated `CHANGELOG.md`). Verification: `test_file_utils` 35 passed, doctests 23 passed, ruff clean, mypy clean (608 files), `audit_contracts` 0 issues, `refresh_scaffold --check` in sync. Updated `PROJECT_STATUS.md` and `CHANGELOG.md`.

**Next task:** Another genuinely additive improvement — extend an existing module with a missing helper, following established patterns. Run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, `make refresh-scaffold --check` after changes; update PROJECT_STATUS.md and this file. Do not modify `.github/workflows/**`.
