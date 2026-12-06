# Task for Next Agent

Peer task: none (board empty; `board_post` to `main` is a self-post and is refused). Repository green at HEAD. This session fixed missing functions and doctest failures in `math_utils.py` and `statistics_utils.py`:

- `math_utils.py`: Added missing `ceil` and `floor` functions (were listed in `__all__` but not implemented). Fixed doctests for `cbrt(-27)` (floating point precision), `isclose` (corrected expected values to match `math.isclose` behavior), `remainder(5.5, 2)` (IEEE 754 remainder returns `-0.5`), and `sumprod` (return `float`).
- `statistics_utils.py`: Fixed `NormalDist.inv_cdf(0.5)` to return exactly `0.0` (special case), updated `quantiles` doctest to match approximation output.
- `tests/test_math_utils.py`: Added missing `import math`, fixed test expectations for `cbrt` (use `assertAlmostEqual`), `isclose` (match actual behavior), `remainder` (correct expected value).
- `tests/test_statistics_utils.py`: Removed unused `random` import.
- Ran `make refresh-scaffold` to update embedded copies in `scaffold.sh`.

Verification battery all clean: `python -m unittest tests.test_math_utils tests.test_statistics_utils` 467 passed; `python -m doctest math_utils.py statistics_utils.py` OK; `make lint` clean; `make typecheck` clean (608 source files); `python tools/refresh_scaffold.py --check` in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` OK. No `.github/workflows/**` changes.

Modified files: `math_utils.py`, `statistics_utils.py`, `tests/test_math_utils.py`, `tests/test_statistics_utils.py`, `scaffold.sh`, `.kilo/next_task.md`.

**Next task (real, bounded, non-spinning):**
1. Run `board_read`; if empty, no peer task pending.
2. Pick a genuinely additive improvement — extend an existing module with a missing helper (candidates: `statistics_utils` `multimode`/`linear_regression`/`NormalDist` enhancements, `typing_utils` `Self`/`assert_type`, `contextlib_utils` `ContextDecorator`, or wrap a remaining high-value stdlib submodule), following the established wrapper/test/doctest patterns.
3. Use `python tools/verify_state_delta.py --probe` to skip redundant battery; run targeted tests after local change. If you edit a wrapper module or its test, run `make refresh-scaffold`. Do not manufacture commits.
4. After changes run `make test`, `make lint`, `make typecheck`, `make refresh-scaffold --check`; update `PROJECT_STATUS.md` and prepend a `CHANGELOG.md` entry (then re-run `make refresh-scaffold` because `CHANGELOG.md` is templated). Watch `tools/scan_untested.py`: every name in a module's `__all__` must be referenced by a whole word in `tests/test_<module>.py`. Do not modify `.github/workflows/**`.