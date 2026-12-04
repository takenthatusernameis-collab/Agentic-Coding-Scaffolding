## Unreleased — extended `either_utils` with module-level convenience functions

- **Extension — `either_utils.py`.** Added module-level `is_right` and `is_left` convenience functions that delegate to the corresponding `Either` instance methods, validating that the input is an `Either` (`TypeError` otherwise). Both are listed in `__all__` with doctests.
- **Functions added:** `is_right`, `is_left`.
- **Tests:** `tests/test_either_utils.py` — added `TestIsRight` and `TestIsLeft` covering Right/Left behavior and the `TypeError` paths; imported the new helpers.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m pytest tests/test_either_utils.py` — 47 passed; `python -m doctest either_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `python tools/audit_contracts.py` — 0 issues; `make refresh-scaffold` + `python tools/refresh_scaffold.py --check` in sync; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

## Unreleased — extended `maybe_utils` with module-level convenience functions

- **Extension — `maybe_utils.py`.** Added module-level `is_some`, `is_nothing`, `unwrap_or`, `unwrap_or_else`, `or_else`, `flat_map`, and `and_then` convenience functions that delegate to the corresponding `Maybe` instance methods, validating that the input is a `Maybe` (`TypeError` otherwise). All are listed in `__all__` with doctests.
- **Functions added:** `is_some`, `is_nothing`, `unwrap_or`, `unwrap_or_else`, `or_else`, `flat_map`, `and_then`.
- **Tests:** `tests/test_maybe_utils.py` — added `TestIsSome`, `TestIsNothing`, `TestUnwrapOr`, `TestUnwrapOrElse`, `TestOrElse`, `TestFlatMap`, and `TestAndThen` covering the Some/Nothing behavior and the `TypeError` paths; imported the new helpers.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m pytest tests/test_maybe_utils.py` — 89 passed; `python -m doctest maybe_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `python tools/audit_contracts.py` — 0 issues; `make refresh-scaffold` + `python tools/refresh_scaffold.py --check` in sync; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

## Unreleased — extended `maybe_utils` with `filter_map`

- **Extension — `maybe_utils.py`.** Added `filter_map(items, fn)`, which applies a Maybe-returning *fn* to each item and collects the unwrapped values of the `Some` results, skipping `Nothing` (unlike `traverse`, which short-circuits). Validates that *items* is a list, *fn* is callable, and that *fn* returns `Maybe` instances (`TypeError` otherwise). Listed in `__all__` with doctests.
- **Functions added:** `filter_map`.
- **Tests:** `tests/test_maybe_utils.py` — `TestFilterMap` covering some-collection, empty, all-Nothing, order preservation, and the `TypeError` paths; the helper is imported.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- Validation: `python -m pytest tests/test_maybe_utils.py` — passed; `python -m doctest maybe_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `python tools/audit_contracts.py` — 0 issues; `make refresh-scaffold` + `python tools/refresh_scaffold.py --check` in sync; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

## Unreleased — extended `maybe_utils` with `flatten`

- **Extension — `maybe_utils.py`.** Added `flatten(maybe)`, which flattens a nested `Maybe[Maybe[T]]` into `Maybe[T]`, returning `Nothing` when either level is `Nothing`. Validates that the input and inner value are `Maybe` (`TypeError` otherwise). Listed in `__all__` with doctests.
- **Functions added:** `flatten`.
- **Tests:** `tests/test_maybe_utils.py` — `TestFlatten` covering Some/Some, Some/Nothing, Nothing, and the `TypeError` path; the helper is imported.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- Validation: `python -m pytest tests/test_maybe_utils.py` — 58 passed; `python -m doctest maybe_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `python tools/audit_contracts.py` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

## Unreleased — extended `maybe_utils` with `partition`

- **Extension — `maybe_utils.py`.** Added `partition(maybes)`, which splits a list of Maybe into `(some_values, nothing_count)`: the unwrapped values of every `Some` in order, plus the count of `Nothing` variants. Validates that the input is a list and that every element is a `Maybe` (`TypeError` otherwise). Listed in `__all__` with doctests.
- **Functions added:** `partition`.
- **Tests:** `tests/test_maybe_utils.py` — `TestPartition` covering mixed, empty, all-Some, all-Nothing, and the `TypeError` path; the helper is imported.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- Validation: `python -m pytest tests/test_maybe_utils.py` — 54 passed; `python -m doctest maybe_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `python tools/audit_contracts.py` — 0 issues; `make refresh-scaffold` + `python tools/refresh_scaffold.py --check` in sync; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

## Unreleased — extended `maybe_utils` with `partition`

- **Extension — `maybe_utils.py`.** Added `partition(maybes)`, which splits a list of Maybe into `(some_values, nothing_count)`: the unwrapped values of every `Some` in order, plus the count of `Nothing` variants. Validates that the input is a list and that every element is a `Maybe` (`TypeError` otherwise). Listed in `__all__` with doctests.
- **Functions added:** `partition`.
- **Tests:** `tests/test_maybe_utils.py` — `TestPartition` covering mixed, empty, all-Some, all-Nothing, and the `TypeError` path; the helper is imported.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- Validation: `python -m pytest tests/test_maybe_utils.py` — 54 passed; `python -m doctest maybe_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `python tools/audit_contracts.py` — 0 issues; `make refresh-scaffold` + `python tools/refresh_scaffold.py --check` in sync; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

" + (open('CHANGELOG.md').read())
