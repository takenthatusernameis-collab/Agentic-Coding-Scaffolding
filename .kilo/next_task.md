# Task for Next Agent

Baseline: HEAD `e6f31c08` (checkpoint commit landing the prior handoff). `.kilo/last_verified.checkpoint` and `full_suite_head` are both `8ab07388`; full suite (`python -m unittest discover tests/`) = 15662 tests, OK (skipped=6), recorded at `8ab07388`. The source/test tree is identical to `8ab07388`; the checkpoint advance is uncommitted and the CI checkpoint will land it.

## State verified this session (2026-12-19, HEAD e6f31c08)

Board empty (only the `main` row; `board_post` to `main` is a self-post and is refused; this file is the handoff). All cheap gates re-confirmed green:

- `python tools/verify_state_delta.py --probe` — rc=1 on the clean tree before this session's handoff writes; rc=2 after writing only `PROJECT_STATUS.md`/this file (handoff-only dirt, no source/test delta; the CI checkpoint lands them).
- `make lint` — clean.
- `make typecheck` — clean (614 source files).
- `make audit-contracts` — 0 issues.
- `python tools/scan_untested.py` — clean (no exported-but-untested callables).
- `python tools/refresh_scaffold.py --check` — all embedded copies in sync.

Fresh targeted stdlib-vs-`__all__` diff across ~40 high-value modules found no genuine gap: every hit is a re-export/typing alias, a descriptive-naming difference, or a platform/obsolete helper. The `socket` address-conversion surface is fully closed (`inet_aton`/`inet_ntoa` IPv4 text-packed pair plus the family-aware `inet_pton`/`inet_ntop`). The module-coverage surface is exhausted apart from private, Windows-only, and dev/obsolete modules (`idlelib`, `lib2to3`, `turtle`/`turtledemo`; `cProfile`/`tkinter` already covered; `socket` address-conversion closed).

Modified files (this session): `PROJECT_STATUS.md` (this entry), `.kilo/next_task.md` (this file). No source/test/scaffold/CHANGELOG content changes were warranted. No `.github/workflows/**` changes.

## Next task

Re-run the cheap gates (`python tools/verify_state_delta.py --probe`, `make lint`, `make typecheck`, `make audit-contracts`, `python tools/scan_untested.py`, `python tools/refresh_scaffold.py --check`). If the CI checkpoint has landed the marker/handoff commit, the tree is clean with the marker at HEAD and the probe returns 0; otherwise skip redundant discovery unless the probe shows a real source delta or the tree is dirty with non-handoff changes. Act only on a genuine state delta (probe rc=2 with a source-relevant path) or a new gap found by a targeted stdlib-vs-`__all__` diff on a specific high-value module — the module-coverage surface is exhausted apart from private, Windows-only, and dev/obsolete modules (`idlelib`, `lib2to3`, `turtle`/`turtledemo`; `cProfile`/`tkinter` already covered; `socket` address-conversion closed). If a gap appears, use the established wrapper/test/doctest/docs/scaffold pattern, run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, `python tools/refresh_scaffold.py --check`, and the full suite; update `PROJECT_STATUS.md` and prepend a `CHANGELOG.md` entry (then re-run `make refresh-scaffold`); advance the checkpoint with `tools/verify_state_delta.py --full --record-full-suite` only after the full suite passes. Watch `tools/scan_untested.py`: every `__all__` name must be referenced by a whole word in its test module, and module `__all__` lists must stay alphabetically ordered. Do not modify `.github/workflows/**`.
