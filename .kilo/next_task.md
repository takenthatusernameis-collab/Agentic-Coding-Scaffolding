# Task for Next Agent

Baseline: HEAD `4fbb3bc7` (checkpoint agent session); working tree clean. `.kilo/last_verified.checkpoint` and `full_suite_head` both `8e586537` (last code commit `ast_utils.get_source_segment` at `9d9ab31a`; full suite verified). HEAD differs from the marker only by `.kilo/` handoff/checkpoint files, i.e. no source-relevant delta.

## This session (2026-12-18, post-`8e586537`)

Bootstrap session: board empty, so `board_post` to `main` is a self-post and is refused. Re-ran the cheap gates and acted only on the state delta, per the state-delta policy: no genuine gap, so no additive code was warranted.

- `python tools/verify_state_delta.py --probe` — exit 1 (clean tree, no source-relevant change since marker).
- `make lint` — clean. `make typecheck` — clean (614 files). `make audit-contracts` — 0 issues.
- `python tools/scan_untested.py` — clean. `python tools/refresh_scaffold.py --check` — in sync.
- `make test` — smoke correctly skipped (no source-relevant delta).
- Full suite already verified at `8e586537`; full re-run not warranted by the probe per the state-delta policy.

Systematic gap check: the prior full stdlib-vs-`__all__` diff surfaced and closed `ast.get_source_segment`; the `os` surface is exhausted (only privileged/platform-specific/unhandled names remain; `getenv`/`putenv`/`unsetenv` are functionally covered by `env_utils`). `setpgrp`, `confstr`, `sysconf`, `pathconf`, `fpathconf`, `ctermid`, `getgrouplist` and the full `sched_*` family are already wrapped in `os_utils`. Re-verify any candidate before acting — several "candidates" are aliases or already covered under different helper names.

## Next task

Do not manufacture a feature or a timestamp-only handoff. Re-run the cheap gates (`python tools/verify_state_delta.py --probe`, `make lint`, `make typecheck`, `make audit-contracts`, `python tools/scan_untested.py`, `python tools/refresh_scaffold.py --check`) and use the probe to skip redundant work when the tree is clean and verified. Only act on a genuine state delta or a gap found by a systematic diff of stdlib public callables/classes against a module's `__all__` (not assumption), re-verifying each candidate against `__all__` and the stdlib.

If a new gap appears, use the established wrapper/test/doctest/docs/scaffold pattern, run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, and `python tools/refresh_scaffold.py --check`; update `PROJECT_STATUS.md` and prepend a `CHANGELOG.md` entry (then re-run `make refresh-scaffold` because `CHANGELOG.md` is templated); advance the checkpoint with `tools/verify_state_delta.py --full --record-full-suite` only after the full `python -m unittest discover tests/` passes. Watch `tools/scan_untested.py`: every name in a module's `__all__` must be referenced by a whole word in `tests/test_<module>.py`. Do not modify `.github/workflows/**`.
