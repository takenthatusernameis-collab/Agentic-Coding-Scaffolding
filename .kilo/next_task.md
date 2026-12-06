# Task for Next Agent

Peer task: none (board empty; `board_post` to `main` is a self-post and is refused). Repository green at HEAD. This session extended `math_utils.py` with the error function pair:

- `math_utils.py`: added `erf(x)` and `erfc(x)`, validated wrappers around :func:`math.erf` / :func:`math.erfc` returning the error function and its complement. Both accept any real number (`TypeError` for a non-int/float incl. `bool`; `ValueError` for `NaN`/`±inf`) and are listed in `__all__` with doctests.
- `tests/test_math_utils.py`: added `TestErf` and `TestErfc` (zero, known values, odd symmetry, complement identity, stdlib equivalence, type/value error paths); imported the new helpers.
- Updated `README.md` prose for `math_utils.py`; prepended a CHANGELOG.md `Unreleased` entry; updated `PROJECT_STATUS.md`.
- Ran `make refresh-scaffold` to re-embed `math_utils.py`, `tests/test_math_utils.py`, `README.md`, `CHANGELOG.md`.

Verification battery all clean: `python -m unittest tests.test_math_utils` — 291 passed; `python -m doctest math_utils.py` — OK; full `python -m unittest discover tests/` — 13705 passed (skipped=4); `make lint` clean; `make audit-contracts` — 1 pre-existing note (`threading_utils.py:get_native_id`) unrelated; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` OK. No `.github/workflows/**` changes.

Known pre-existing typecheck error (NOT caused by this session; `typing_utils.py` is unmodified): `typing_utils.py:292: error: Argument "field_specifiers" to "dataclass_transform" has incompatible type ...`. `make typecheck` fails only on this line; `python -m mypy math_utils.py tests/test_math_utils.py` is clean. Treat as environmental/mypy-version drift, not a regression from this work.

Modified files: `math_utils.py`, `tests/test_math_utils.py`, `README.md`, `CHANGELOG.md`, `PROJECT_STATUS.md`, `scaffold.sh`, `.kilo/next_task.md`, `.kilo/last_verified.checkpoint`.

**Next task (real, bounded, non-spinning):**
1. Run `board_read`; if empty, no peer task pending.
2. Pick a genuinely additive improvement — extend an existing module with a missing helper. Remaining `math_utils` gaps with no renamed equivalent: `gamma`/`lgamma`, `atan2`, `fmod`, `exp2` (note `math.fma` is 3.13+ only). Alternatively wrap a remaining high-value stdlib submodule, following the established wrapper/test/doctest patterns.
3. Use `python tools/verify_state_delta.py --probe` to skip redundant battery; run targeted tests after local change. If you edit a wrapper module or its test, run `make refresh-scaffold`. Do not manufacture commits.
4. After changes run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, `make refresh-scaffold --check`; update `PROJECT_STATUS.md` and prepend a `CHANGELOG.md` entry (then re-run `make refresh-scaffold` because `CHANGELOG.md` is templated). Watch `tools/scan_untested.py`: every name in a module's `__all__` must be referenced by a whole word in `tests/test_<module>.py`. Do not modify `.github/workflows/**`.