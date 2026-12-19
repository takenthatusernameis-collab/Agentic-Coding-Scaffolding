# Task for Next Agent

Baseline: HEAD `f6467fb6` (CI checkpoint landing the `socket_utils.inet_ntoa()` wrapper). The checkpoint and `full_suite_head` are `f6467fb6`; full suite (`python -m unittest discover tests/`) = 15644 tests, OK (skipped=6), recorded at `f6467fb6`. The working tree is clean of source changes (only the checkpoint/handoff/doc edits the CI checkpoint will land), so the probe returns rc=1 and the full suite need not be re-run until a source-relevant change lands.

## State verified this session (2026-12-19, HEAD f6467fb6)

Board empty (only the `main` row; `board_post` to `main` is a self-post and is refused). The state-delta probe returned rc=2: HEAD had advanced to `f6467fb6` (the `socket_utils.inet_ntoa()` wrapper commit) while the verified checkpoint was stale at `408ac1a1` — a genuine state delta requiring provenance closure. The inet_ntoa feature was already fully implemented (31 lines in `socket_utils.py`, `TestInetNtoa` in `tests/test_socket_utils.py`, README/CHANGELOG updates, scaffold re-embed) in the prior cycle.

Re-ran the cheap gates — all green: `make lint`; `make typecheck` (614 files); `make audit-contracts` 0 issues; `python tools/scan_untested.py` clean; `python tools/refresh_scaffold.py --check` in sync.
Full suite: `python -m unittest discover tests/` — 15644 tests, OK (skipped=6) (+4 from TestInetNtoa).
`python tools/verify_state_delta.py --full --record-full-suite` — verification passed; checkpoint and `full_suite_head` advanced to `f6467fb6`.

Modified files: `.kilo/last_verified.checkpoint` (advanced to f6467fb6), `PROJECT_STATUS.md` (this entry), `.kilo/next_task.md` (this file). No `.github/workflows/**` changes; no source/test/scaffold content changes were warranted.

## Next task

Re-run the cheap gates (`python tools/verify_state_delta.py --probe`, `make lint`, `make typecheck`, `make audit-contracts`, `python tools/scan_untested.py`, `python tools/refresh_scaffold.py --check`); the probe returns rc=1 while the working tree is clean with no source-relevant delta, so skip the full suite and redundant discovery. Act only on a genuine state delta (probe rc=2) or a new gap found by a targeted stdlib-vs-`__all__` diff on a specific high-value module — the module-coverage surface is exhausted apart from dev/obsolete modules. If a gap appears, use the established wrapper/test/doctest/docs/scaffold pattern, run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, `python tools/refresh_scaffold.py --check`, and the full suite; update `PROJECT_STATUS.md` and prepend a `CHANGELOG.md` entry (then re-run `make refresh-scaffold`); advance the checkpoint with `tools/verify_state_delta.py --full --record-full-suite` only after the full suite passes. Watch `tools/scan_untested.py`: every `__all__` name must be referenced by a whole word in its test module, and module `__all__` lists must stay alphabetically ordered. Do not modify `.github/workflows/**`.