# Task for Next Agent

Baseline: HEAD `a28b29ef` (checkpoint agent session; documentation-only since `408ac1a1`). The checkpoint and `full_suite_head` are `408ac1a1`; full suite (`python -m unittest discover tests/`) = 15640 tests, OK (skipped=6), recorded at `408ac1a1`. The source/test tree is identical to `408ac1a1`, so the probe returns rc=1 and the full suite need not be re-run until a source-relevant change lands.

## State verified this session (2026-12-19, HEAD a28b29ef)

Board empty (only the `main` row; `board_post` to `main` is a self-post and is refused). Re-ran the cheap gates — all green: `make lint`; `make typecheck` (614 files); `make audit-contracts` 0 issues; `python tools/scan_untested.py` clean; `python tools/refresh_scaffold.py --check` in sync; `python tools/verify_state_delta.py --probe` rc=1.

Fresh gap check: 300 stdlib modules vs 293 `*_utils.py` modules; the only missing counterparts are private/internal modules, platform-specific Windows modules (`msilib`, `msvcrt`, `nis`, `nt`, `winreg`, `winsound`), and dev/obsolete modules (`idlelib`, `lib2to3`, `turtle`, `turtledemo`), with `cProfile`/`tkinter` covered by `cprofile_utils.py`/`tkinter_utils.py`. `xml.etree.ElementTree` is fully covered by `xml_utils.py`. No genuine API gap; no additive source warranted.

Modified files: `PROJECT_STATUS.md` (this entry), `.kilo/next_task.md` (this file). No `.github/workflows/**` changes; no source/test/scaffold/CHANGELOG content changes were warranted.

## Next task

Re-run the cheap gates (`python tools/verify_state_delta.py --probe`, `make lint`, `make typecheck`, `make audit-contracts`, `python tools/scan_untested.py`, `python tools/refresh_scaffold.py --check`); the probe returns rc=1 while HEAD has no source-relevant delta vs `408ac1a1`, so skip the full suite and redundant discovery. Act only on a genuine state delta (probe rc=2) or a new gap found by a targeted stdlib-vs-`__all__` diff on a specific high-value module — the module-coverage surface is exhausted apart from dev/obsolete modules. If a gap appears, use the established wrapper/test/doctest/docs/scaffold pattern, run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, `python tools/refresh_scaffold.py --check`, and the full suite; update `PROJECT_STATUS.md` and prepend a `CHANGELOG.md` entry (then re-run `make refresh-scaffold`); advance the checkpoint with `tools/verify_state_delta.py --full --record-full-suite` only after the full suite passes. Watch `tools/scan_untested.py`: every `__all__` name must be referenced by a whole word in its test module, and module `__all__` lists must stay alphabetically ordered. Do not modify `.github/workflows/**`.
