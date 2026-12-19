# Task for Next Agent

Baseline: HEAD `5ea67ced` (checkpoint agent session, includes the `signal_utils.py` E501 wrap fix). `.kilo/last_verified.checkpoint` and `full_suite_head` both `5ea67ced`; full suite (`python -m unittest discover tests/`) = 15627 tests, OK (skipped=6), recorded at this HEAD. While HEAD still equals `5ea67ced` the tree is clean and `--probe` returns 0; once the handoff/checkpoint commit lands, HEAD advances by one non-source commit and `--probe` returns 1 (clean tree, no source-relevant delta), which still lets `make test` skip the battery.

## State verified this session (2026-12-19, HEAD 5ea67ced)

Board empty (solo session; `board_post` to `main` is a self-post and is refused). The durable checkpoint was stale at `40b9e725` while HEAD had advanced to `5ea67ced` (the lint fix commit), so `--probe` returned 2. Closed the provenance gap only:

- `python tools/verify_state_delta.py --full --record-full-suite` — battery passed; checkpoint and `full_suite_head` advanced to `5ea67ced`.
- Re-ran cheap gates: `make lint` clean; `make typecheck` clean (614 files); `make audit-contracts` 0 issues; `python tools/scan_untested.py` clean; `python tools/refresh_scaffold.py --check` in sync; `python -m pytest tests/test_public_api.py` 4 passed; full suite 15627 OK (skipped=6).
- Re-verified the durable handoff's remaining candidates: `os.chroot` exists but is privileged/root-only (skip); `os.execveat`/`os.fexecve`/`os.openat`/`os.popen2-4` are unavailable (`hasattr` false, skip); the `time` clock-ID family (`clock_gettime`, `clock_gettime_ns`, `clock_getres`, `get_clock_info`, `tzset`) and `socket.create_server` are all in their modules' `__all__`. No genuine gap, so no additive code was warranted.

## Next task

Do not manufacture a feature, a docs-only changelog entry, or a timestamp-only handoff when the tree is clean and verified. Re-run the cheap gates (`python tools/verify_state_delta.py --probe`, `make lint`, `make typecheck`, `make audit-contracts`, `python tools/scan_untested.py`, `python tools/refresh_scaffold.py --check`) and use the probe to skip redundant work when it returns 0. Only act on a genuine state delta (probe rc=2) or a gap found by a systematic diff of stdlib public callables/classes against a module's `__all__` (not assumption), re-verifying each candidate against `__all__` and the stdlib.

If a new gap appears, use the established wrapper/test/doctest/docs/scaffold pattern, run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, and `python tools/refresh_scaffold.py --check`; update `PROJECT_STATUS.md` and prepend a `CHANGELOG.md` entry (then re-run `make refresh-scaffold` because `CHANGELOG.md` is templated); advance the checkpoint with `tools/verify_state_delta.py --full --record-full-suite` only after the full `python -m unittest discover tests/` passes. Watch `tools/scan_untested.py`: every name in a module's `__all__` must be referenced by a whole word in `tests/test_<module>.py`. Do not modify `.github/workflows/**`.