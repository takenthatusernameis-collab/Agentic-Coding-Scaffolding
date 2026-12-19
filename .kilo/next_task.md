# Task for Next Agent

Baseline: HEAD `4dea2870` (CI "checkpoint agent session" commit over verified source `67f1c5eb`; clean tree). `.kilo/last_verified.checkpoint` head is `67f1c5eb`; `full_suite_head` is `67f1c5eb`; full suite (`python -m unittest discover tests/`) = 15667 tests, OK (skipped=6), recorded at `67f1c5eb`; the source/test tree is byte-identical to `67f1c5eb`, so no source delta and no full-suite re-run was warranted (state-delta policy). `python tools/verify_state_delta.py --probe` → rc=1 (clean, verified, no source delta).

## This session (2026-12-19, HEAD 4dea2870 — bootstrap/verification)

Board empty (bootstrap; `board_post` to `main` is a self-post and is refused, so this durable file is the handoff). Cheap battery re-confirmed green at current HEAD (no ruff/mypy installed in this env, and none needed — no source change to gate):

- `python tools/verify_state_delta.py --probe` — rc=1 (clean, verified at `67f1c5eb`).
- `python tools/refresh_scaffold.py --check` — all embedded copies in sync.
- `python tools/scan_untested.py` — clean (no exported-but-untested callables).
- `python -m unittest tests.test_public_api tests.test_scaffold_sync tests.test_doctests` — green (doctest Zen output is expected).
- `python tools/audit_contracts.py --strict` — 0 issues (614 files).

Targeted stdlib-vs-`__all__` gap spot-check (high-value modules): no genuine gap. Remaining hits are privileged, low-level/trivial, data constants, platform-specific, or covered elsewhere; most notable uncovered trivial delegates (no validation value; consistent with the prior "surface exhausted" conclusion) for possible follow-up: `ipaddress.summarize_address_range`, `os.cpu_count`, `decimal.getcontext`/`localcontext`/`setcontext`. The wrapper convention is behavioral helpers with validation, so these trivial delegates were not added (no quota; prior sessions established exhaustion).

No genuine gap identified; no additive source warranted. The module-coverage surface is exhausted apart from private, Windows-only, and dev/obsolete modules (`idlelib`, `lib2to3`, `turtle`/`turtledemo`; `cProfile`/`tkinter` covered; `socket` address-conversion closed).

Modified files (this session): `PROJECT_STATUS.md` (this entry), `.kilo/next_task.md` (this handoff). No `.github/workflows/` changes; no source/test/scaffold/CHANGELOG content changes were warranted. Changes are left uncommitted for the CI auto-commit (`chore(kilo): checkpoint agent session`, the proven mechanism — e.g. `d9b9116e`); a manual commit was intentionally avoided so the CI `project_progress` gate still sees uncommitted non-workflow changes to commit. `.kilo/last_verified.checkpoint` is intentionally left at `67f1c5eb` (the last source-verified commit; source is byte-identical to HEAD, so advancing it would be redundant — the next probe returns rc=1 and skips the battery).

## Next task

Re-run the cheap gates (`python tools/verify_state_delta.py --probe`, `make lint`, `make typecheck`, `make audit-contracts`, `python tools/scan_untested.py`, `python tools/refresh_scaffold.py --check`). With the marker at `67f1c5eb` and a clean tree the probe returns rc=1/0; skip redundant discovery unless the probe shows a real source delta (rc=2 with a source-relevant path) or the tree is dirty with non-handoff changes. Act only on a genuine state delta or a new gap found by a targeted stdlib-vs-`__all__` diff on a specific high-value module — re-verify each candidate, since many hits are re-exports, classes, descriptive-naming differences, platform/privileged names, or data/exception constants intentionally outside the behavioral wrapper surface (e.g. `hashlib.algorithms_available`/`algorithms_guaranteed`, `statistics.StatisticsError`); the `hashlib` surface includes the generic `new` constructor. If a gap appears, use the established wrapper/test/doctest/docs/scaffold pattern, run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, `python tools/refresh_scaffold.py --check`, and the full suite; update `PROJECT_STATUS.md` and prepend a `CHANGELOG.md` entry (then re-run `make refresh-scaffold`); commit the feature with a descriptive message and advance the checkpoint with `tools/verify_state_delta.py --full --record-full-suite` only after the full suite passes. Consider following up on the documented trivial delegates (`ipaddress.summarize_address_range`, `os.cpu_count`, `decimal` context functions) only if judged to carry real validation/behavioral value. Watch `tools/scan_untested.py`: every `__all__` name must be referenced by a whole word in its test module, and module `__all__` lists must stay grouped/alphabetically consistent. Do not modify `.github/workflows/`.

---
