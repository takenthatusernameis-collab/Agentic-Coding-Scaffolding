# Task for Next Agent

Baseline: HEAD `6aa206b6` (checkpoint agent session). The `--full --record-full-suite` run recorded below advances `.kilo/last_verified.checkpoint` and `full_suite_head` to `6aa206b6`; full suite (`python -m unittest discover tests/`) = 15640 tests, OK (skipped=6), including 13 new tests for `socket_utils.has_dualstack_ipv6` and `ipaddress_utils.collapse_addresses`. The working tree also carries uncommitted source/test/doc edits plus the `PROJECT_STATUS.md`/`.kilo/next_task.md` updates from this session; the CI checkpoint will land them, after which HEAD advances by one commit and `--probe` returns 1 (clean tree, no source-relevant delta) until the next verification.

## State verified this session (2026-12-19, HEAD 6aa206b6)

Board empty (solo session; `board_post` to `main` is a self-post and is refused). The systematic stdlib-vs-`__all__` diff was re-run across high-value modules; most hits are covered under helper names (`json.dump` → `write_json`, `itertools.chain` → `chain_iterables`, `shutil.rmtree` → `remove_tree`, etc.). Two genuine, non-redundant gaps were found and closed:

- `socket_utils.has_dualstack_ipv6` — added, tested, documented, re-embedded.
- `ipaddress_utils.collapse_addresses` — added, tested, documented, re-embedded (the per-version split is required by the typeshed constrained TypeVar).

Verification: targeted 220 passed / 3 subtests; doctests OK; full suite 15640 OK (skipped=6); `make lint`, `make typecheck` (614 files), `make audit-contracts` (0), `scan_untested` clean, `refresh_scaffold --check` in sync. `python tools/verify_state_delta.py --full --record-full-suite` advances the checkpoint to `6aa206b6` with full-suite provenance.

## Next task

Re-run the cheap gates (`python tools/verify_state_delta.py --probe`, `make lint`, `make typecheck`, `make audit-contracts`, `python tools/scan_untested.py`, `python tools/refresh_scaffold.py --check`) and use the probe to skip redundant work when it returns 0/1. The systematic diff is now clean for `socket` and `ipaddress`; any further work must come from a new genuine gap found by a fresh diff, not assumption. If a gap appears, use the established wrapper/test/doctest/docs/scaffold pattern, run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, `python tools/refresh_scaffold.py --check`, and the full suite; update `PROJECT_STATUS.md` and prepend a `CHANGELOG.md` entry (then re-run `make refresh-scaffold`); advance the checkpoint with `tools/verify_state_delta.py --full --record-full-suite` only after the full suite passes. Watch `tools/scan_untested.py`: every `__all__` name must be referenced by a whole word in its test module, and module `__all__` lists must stay alphabetically ordered (the public-API test enforces it). Do not modify `.github/workflows/**`.