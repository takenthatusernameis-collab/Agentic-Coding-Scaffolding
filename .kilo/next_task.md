# Task for Next Agent

Baseline: HEAD `0f1de498` (docs-only commit over verified source `67f1c5eb`; clean tree). `.kilo/last_verified.checkpoint` head is `67f1c5eb`; `full_suite_head` is `67f1c5eb`; full suite (`python -m unittest discover tests/`) = 15667 tests, OK (skipped=6), recorded at `67f1c5eb` and re-confirmed OK at HEAD `0f1de498`.

## State verified this session (2026-12-19, HEAD 0f1de498)

Board empty (only the `main` row; `board_post` to `main` is a self-post and is refused; this file is the handoff). All cheap gates re-confirmed green:

- `python tools/verify_state_delta.py --probe` — rc=1 on the clean tree with no source-relevant delta since the verified checkpoint `67f1c5eb`.
- `make lint` — clean.
- `make typecheck` — clean (614 source files).
- `make audit-contracts` — 0 issues.
- `python tools/scan_untested.py` — clean (no exported-but-untested callables).
- `python tools/refresh_scaffold.py --check` — all embedded copies in sync.
- Full suite re-confirmed OK at HEAD `0f1de498` — 15667 tests (skipped=6); source/test tree identical to `67f1c5eb`, no source delta.
- Targeted stdlib-vs-`__all__` diff over the high-value modules (and a sweep of the 291 `*_utils` wrappers): no genuine gap. Remaining hits are re-exports, classes, descriptive-naming differences, platform/privileged names, or data/exception constants intentionally outside the behavioral wrapper surface (e.g. `hashlib.algorithms_available`/`algorithms_guaranteed`, `statistics.StatisticsError`); the `hashlib` surface already includes the generic `new` constructor.

No genuine gap identified; no additive source warranted. The module-coverage surface is exhausted apart from private, Windows-only, and dev/obsolete modules (`idlelib`, `lib2to3`, `turtle`/`turtledemo`; `cProfile`/`tkinter` already covered; `socket` address-conversion closed). The wrapper convention is behavioral helpers, so stdlib data constants and exception classes are not re-exported unless they carry behavior (`hashlib.new`, `ast.get_source_segment`).

Modified files (this session): `PROJECT_STATUS.md` (this entry), `.kilo/next_task.md` (handoff docs, baseline advanced to `0f1de498`). No `.github/workflows/` changes; no source/test/scaffold/CHANGELOG content changes were warranted.

## Next task

Re-run the cheap gates (`python tools/verify_state_delta.py --probe`, `make lint`, `make typecheck`, `make audit-contracts`, `python tools/scan_untested.py`, `python tools/refresh_scaffold.py --check`). With the marker at HEAD and a clean tree the probe returns 0/1; skip redundant discovery unless the probe shows a real source delta (rc=2 with a source-relevant path) or the tree is dirty with non-handoff changes. Act only on a genuine state delta or a new gap found by a targeted stdlib-vs-`__all__` diff on a specific high-value module — re-verify each candidate, since many hits are re-exports, classes, descriptive-naming differences, platform/privileged names, or data/exception constants that are intentionally outside the behavioral wrapper surface (e.g. `hashlib.algorithms_available`/`algorithms_guaranteed`, `statistics.StatisticsError`); the `hashlib` surface now includes the generic `new` constructor. If a gap appears, use the established wrapper/test/doctest/docs/scaffold pattern, run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, `python tools/refresh_scaffold.py --check`, and the full suite; update `PROJECT_STATUS.md` and prepend a `CHANGELOG.md` entry (then re-run `make refresh-scaffold`); commit the feature with a descriptive message and advance the checkpoint with `tools/verify_state_delta.py --full --record-full-suite` only after the full suite passes. Watch `tools/scan_untested.py`: every `__all__` name must be referenced by a whole word in its test module, and module `__all__` lists must stay grouped/alphabetically consistent. Do not modify `.github/workflows/`.
