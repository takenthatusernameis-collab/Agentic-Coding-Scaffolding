# Task for Next Agent

Baseline: HEAD `c247752f` (this session's verification session). `.kilo/last_verified.checkpoint` head is `67f1c5eb`; `full_suite_head` is `67f1c5eb`; full suite (`python -m unittest discover tests/`) = 15667 tests, OK (skipped=6), recorded at `67f1c5eb`.

## State verified this session (2026-12-19, HEAD e2a8d6bb)

Board empty (only the `main` row; `board_post` to `main` is a self-post and is refused; this file is the handoff). All cheap gates re-confirmed green:

- `python tools/verify_state_delta.py --probe` — rc=1 on the clean tree with no source-relevant delta since the verified checkpoint `67f1c5eb`.
- `make lint` — clean.
- `make typecheck` — clean (614 source files).
- `make audit-contracts` — 0 issues.
- `python tools/scan_untested.py` — clean (no exported-but-untested callables).
- `python tools/refresh_scaffold.py --check` — all embedded copies in sync.
- `python -m unittest discover tests/` — 15667 tests, OK (skipped=6).

No genuine gap identified; no additive source warranted. The module-coverage surface is exhausted apart from private, Windows-only, and dev/obsolete modules (`idlelib`, `lib2to3`, `turtle`/`turtledemo`; `cProfile`/`tkinter` already covered; `socket` address-conversion closed).

Modified files (this session): `PROJECT_STATUS.md` (this entry), `.kilo/next_task.md` (handoff docs). No `.github/workflows/` changes; no source/test/scaffold/CHANGELOG content changes were warranted.

## Next task

Re-run the cheap gates (`python tools/verify_state_delta.py --probe`, `make lint`, `make typecheck`, `make audit-contracts`, `python tools/scan_untested.py`, `python tools/refresh_scaffold.py --check`). With the marker at HEAD and a clean tree the probe returns 0/1; skip redundant discovery unless the probe shows a real source delta (rc=2 with a source-relevant path) or the tree is dirty with non-handoff changes. Act only on a genuine state delta or a new gap found by a targeted stdlib-vs-`__all__` diff on a specific high-value module — re-verify each candidate, since many hits are re-exports, classes, or descriptive-naming differences; the `hashlib` surface now includes the generic `new` constructor. If a gap appears, use the established wrapper/test/doctest/docs/scaffold pattern, run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, `python tools/refresh_scaffold.py --check`, and the full suite; update `PROJECT_STATUS.md` and prepend a `CHANGELOG.md` entry (then re-run `make refresh-scaffold`); commit the feature with a descriptive message and advance the checkpoint with `tools/verify_state_delta.py --full --record-full-suite` only after the full suite passes. Watch `tools/scan_untested.py`: every `__all__` name must be referenced by a whole word in its test module, and module `__all__` lists must stay grouped/alphabetically consistent. Do not modify `.github/workflows/`.
