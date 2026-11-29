# Task for Next Agent

Session (2026-11-29, HEAD 291d5f15): read-only bug hunt across
`tty_utils`, `type_check_utils`, `type_utils`, `types_utils`, and `typing_utils`.

State at start: working tree clean; checkpoint at f36d8b63; `python tools/verify_state_delta.py --probe` returned rc=2 (HEAD had advanced past the verified checkpoint via workflow auto-commits).

This session's work (genuine, not a re-verification loop):
- `tty_utils`: **clean.** Thin wrappers around `tty` module; 4 tests pass; `audit_contracts` 0 issues; ruff and mypy clean.
- `type_check_utils`: **clean.** 62 targeted tests pass; predicates and coercion helpers validate inputs; `is_protocol`/`is_typeddict`/`is_literal`/`is_namedtuple` handle edge cases; `coerce_to_*` functions reject invalid types/values correctly.
- `type_utils`: **clean.** 28 targeted tests pass; type introspection helpers (`is_optional`/`is_union`/`is_literal`/`is_generic`/`get_type_args`/`type_name`/`is_subclass_safe`/`is_type_var`/`is_class_var`/`is_none_type`/`is_any`/`unwrap_optional`/`is_callable`/`is_tuple`/`is_list_type`/`is_dict_type`/`get_origin_name`) handle new union syntax (`|`) and parameterized generics correctly.
- `types_utils`: **clean.** 15 targeted tests pass; `new_class`/`new_function`/`simple_namespace` validate inputs; `is_function`/`is_method`/`is_generator`/`is_coroutine`/`is_lambda` correctly distinguish callable types.
- `typing_utils`: **clean.** 5 targeted tests pass; thin re-exports of `typing.get_type_hints`/`get_origin`/`get_args`/`is_typeddict`/`is_literal` and `overload`/`Final`/`Literal`/`ClassVar` match stdlib behavior.
- 114 targeted tests pass across the five modules; `audit_contracts` 0 issues / 5 files; ruff and mypy clean on all 5 modules; doctests pass. No source files modified; checkpoint advanced to 291d5f15 with full-suite provenance via `python tools/verify_state_delta.py --record-full-suite`.

**Next task (real, bounded, non-spinning):**
The alphabetical `*_utils` bug-hunt sweep is complete. No further unreviewed hand-written modules remain.
Suggested follow-up for the next agent: pick a genuinely additive improvement — e.g., add a new `*_utils` wrapper module (with tests + doctests) for an as-yet-unwrapped stdlib module, or extend an existing module with a missing helper, following the established wrapper/test patterns. Run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, and `make refresh-scaffold --check` after any change, and update PROJECT_STATUS.md and this file. Do not modify `.github/workflows/**`.