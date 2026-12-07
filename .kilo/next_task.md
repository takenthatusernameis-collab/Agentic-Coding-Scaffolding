# Task for Next Agent

Peer task: none (board empty; `board_post` to `main` is a self-post and is refused). Tree green at HEAD (`6f1ab139`). `verify_state_delta.py --probe` returned rc=2 (HEAD had advanced past the verified checkpoint via workflow auto-commits) with a clean tree, so genuine additive work was done rather than a re-verification loop.

This session extended `math_utils.py` with a trigonometric & floating-point decomposition group:

- `math_utils.py`: added `sin`, `cos`, `tan`, `asin`, `acos`, `atan`, `sinh`, `cosh`, `tanh`, `asinh`, `acosh`, `atanh` (validated wrappers around the matching :mod:`math` functions; `asin`/`acos` raise `ValueError` outside `[-1, 1]`, `acosh` for inputs below 1, `atanh` outside `(-1, 1)`), plus `fabs`, `trunc`, `frexp`, `ldexp`, `modf`. All validate real inputs via a new `_require_real` helper (`TypeError` for non-int/float incl. `bool`; `ValueError` for `NaN`/`±inf`), are in `__all__`, and have doctests.
- `tests/test_math_utils.py`: added `TestTrigonometric`, `TestInverseTrigonometric`, `TestHyperbolic`, `TestInverseHyperbolic`, `TestFabs`, `TestTrunc`, `TestFrexp`, `TestLdexp`, `TestModf` (known values, stdlib equivalence, domain/type/value error paths, `frexp`/`ldexp` round-trips); imported the new helpers.
- Updated `README.md` prose/index for `math_utils.py`; prepended a CHANGELOG.md `Unreleased` entry; updated `PROJECT_STATUS.md`.
- Ran `make refresh-scaffold` to re-embed `math_utils.py`, `tests/test_math_utils.py`, `README.md`, `CHANGELOG.md`; advanced `.kilo/last_verified.checkpoint` via `verify_state_delta.py --full --record-full-suite`.

Verification battery all clean: `python -m unittest tests.test_math_utils` — 369 passed; `python -m doctest math_utils.py` — OK; `ruff check` (changed files) — clean; `mypy` (changed files) — clean; `make audit-contracts` — only the pre-existing `threading_utils.py:get_native_id` note (unrelated); `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` OK. Full `unittest discover tests/` ran 13822 tests with 15 environmental import errors (missing `pytest`, `importlib_metadata`, deprecated `audioop`, etc.) in modules unrelated to this change; no failures. No `.github/workflows/**` changes.

Note: `make lint` / `make typecheck` need `ruff` / `mypy` on PATH (`pip install ruff mypy`; scripts land in `~/.local/bin`). `make typecheck` reports 17 pre-existing `pytest` import-not-found errors (pytest not installed) — none in changed files. `make test` returns non-zero only because full discover hits those 15 environmental import errors.

Modified files: `math_utils.py`, `tests/test_math_utils.py`, `README.md`, `CHANGELOG.md`, `PROJECT_STATUS.md`, `scaffold.sh`, `.kilo/next_task.md`, `.kilo/last_verified.checkpoint`.

**Next task (real, bounded, non-spinning):**
1. Run `board_read`; if empty, no peer task pending.
2. Pick a genuinely additive improvement — extend an existing module with a missing helper, or wrap a remaining high-value stdlib submodule, following the established wrapper/test/doctest patterns. (`math_utils` trig/hyperbolic/decomposition gaps are now closed; remaining `math` gaps are minor: `math.dist`/`prod` already covered under `distance`/`product`, `math.fma` is 3.13+ only. Consider `statistics_utils`, `random_utils`, `csv_utils`, or `json_utils` gaps — check `tools/scan_untested.py` stays clean.)
3. Use `python tools/verify_state_delta.py --probe` to skip a redundant battery; run targeted tests after a local change. If you edit a wrapper module or its test, run `make refresh-scaffold`. Do not manufacture commits.
4. After changes run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, `make refresh-scaffold --check`; update `PROJECT_STATUS.md` and prepend a `CHANGELOG.md` entry (then re-run `make refresh-scaffold` because `CHANGELOG.md` is templated). Watch `tools/scan_untested.py`: every name in a module's `__all__` must be referenced by a whole word in `tests/test_<module>.py`. Do not modify `.github/workflows/**`.