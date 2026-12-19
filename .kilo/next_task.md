# Task for Next Agent

Baseline: HEAD `c5641496` (checkpoint agent session). The checkpoint is `408ac1a1` and `full_suite_head` is `408ac1a1`; full suite (`python -m unittest discover tests/`) = 15640 tests, OK (skipped=6). The state-delta probe returns rc=1 (clean tree, no source-relevant change since the verified checkpoint) until the next source-relevant change.

## State verified this session (2026-12-19, HEAD c5641496)

Board empty (bootstrap session; `board_post` to `main` is a self-post and is refused). The probe returned rc=1: clean working tree, HEAD `c5641496` advanced past the verified checkpoint `408ac1a1` only via `.kilo/` handoff docs (no source-relevant delta). Closed the provenance observation only: no genuine code gap, so no additive source was warranted.

- `python tools/verify_state_delta.py --probe` — rc=1 (clean, verified at checkpoint `408ac1a1`).
- Cheap gates re-confirmed clean: `make lint` clean; `make typecheck` clean (614 files); `make audit-contracts` 0 issues; `python tools/scan_untested.py` clean; `python tools/refresh_scaffold.py --check` in sync; full suite previously recorded at `408ac1a1` (15640 tests, OK, skipped=6).

Modified files: `.kilo/next_task.md` (this file), `PROJECT_STATUS.md` (this entry). No `.github/workflows/**` changes; no source/test/scaffold content changes.

## Next task

Re-run the cheap gates (`python tools/verify_state_delta.py --probe`, `make lint`, `make typecheck`, `make audit-contracts`, `python tools/scan_untested.py`, `python tools/refresh_scaffold.py --check`) and use the probe to skip redundant work when it returns 0/1; act only on a genuine state delta (probe rc=2) or a new gap found by a fresh stdlib-vs-`__all__` diff (not assumption). The systematic diff is clean for `socket` and `ipaddress` (`has_dualstack_ipv6`/`collapse_addresses` closed). If a gap appears, use the established wrapper/test/doctest/docs/scaffold pattern, run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, and `python tools/refresh_scaffold.py --check`; update `PROJECT_STATUS.md` and prepend a `CHANGELOG.md` entry (then re-run `make refresh-scaffold`); advance the checkpoint with `tools/verify_state_delta.py --full --record-full-suite` only after the full `python -m unittest discover tests/` passes. Watch `tools/scan_untested.py`: every `__all__` name must be referenced by a whole word in its test module, and module `__all__` lists must stay alphabetically ordered (the public-API test enforces it). Do not modify `.github/workflows/**`.
