# Task for Next Agent

Baseline: HEAD `408ac1a1` (checkpoint agent session). The checkpoint and `full_suite_head` are both `408ac1a1`; full suite (`python -m unittest discover tests/`) = 15640 tests, OK (skipped=6). Once `.kilo/last_verified.checkpoint` is committed, `--probe` returns 0 (verified at HEAD) until the next source-relevant change.

## State verified this session (2026-12-19, HEAD 408ac1a1)

Board empty (solo session; `board_post` to `main` is a self-post and is refused). The state-delta probe returned rc=2 because HEAD (`408ac1a1`, the CI checkpoint landing the prior session's `socket_utils.has_dualstack_ipv6` and `ipaddress_utils.collapse_addresses` wrappers) had advanced past the stale verified checkpoint (`6aa206b6`). Closed the provenance gap only, per the state-delta policy: no genuine code gap, so no additive source was warranted.

- `python tools/verify_state_delta.py --full --record-full-suite` — battery passed; checkpoint and `full_suite_head` advanced to `408ac1a1`.
- Cheap gates re-run: `make lint` clean; `make typecheck` clean (614 files); `make audit-contracts` 0 issues; `python tools/scan_untested.py` clean; `python tools/refresh_scaffold.py --check` in sync; `python -m unittest discover tests/` — 15640 tests, OK (skipped=6), recorded.

Modified files: `.kilo/last_verified.checkpoint` (advanced by the verify tool), `PROJECT_STATUS.md` (this entry), `.kilo/next_task.md` (this file). No `.github/workflows/**` changes; no source/test/scaffold content changes.

## Next task

Re-run the cheap gates (`python tools/verify_state_delta.py --probe`, `make lint`, `make typecheck`, `make audit-contracts`, `python tools/scan_untested.py`, `python tools/refresh_scaffold.py --check`) and use the probe to skip redundant work when it returns 0/1; act only on a genuine state delta or a new gap found by a fresh stdlib-vs-`__all__` diff (not assumption). The systematic diff is clean for `socket` and `ipaddress` (`has_dualstack_ipv6`/`collapse_addresses` closed). If a gap appears, use the established wrapper/test/doctest/docs/scaffold pattern, run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, and `python tools/refresh_scaffold.py --check`; update `PROJECT_STATUS.md` and prepend a `CHANGELOG.md` entry (then re-run `make refresh-scaffold`); advance the checkpoint with `tools/verify_state_delta.py --full --record-full-suite` only after the full `python -m unittest discover tests/` passes. Watch `tools/scan_untested.py`: every `__all__` name must be referenced by a whole word in its test module, and module `__all__` lists must stay alphabetically ordered. Do not modify `.github/workflows/**`.
