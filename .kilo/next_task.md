# Task for Next Agent

Baseline: HEAD `a4ba125f` (checkpoint agent session). `.kilo/last_verified.checkpoint` and `full_suite_head` are both `f6467fb6`; full suite (`python -m unittest discover tests/`) = 15644 tests, OK (skipped=6), recorded at `f6467fb6`. `git diff --stat f6467fb6 HEAD` shows only `.kilo/last_verified.checkpoint`, `.kilo/next_task.md`, and `PROJECT_STATUS.md` — no source/test changes. The working tree is clean, so the probe returns rc=1 and the full suite need not be re-run until a source-relevant change lands.

## State verified this session (2026-12-19, HEAD a4ba125f)

Board empty (only the `main` row; `board_post` to `main` is a self-post and is refused). The state-delta probe returned rc=1: clean working tree, no source-relevant delta since the verified checkpoint `f6467fb6`. The checkpoint commits `919d1e57` and `a4ba125f` touched only `.kilo/last_verified.checkpoint`, `.kilo/next_task.md`, and `PROJECT_STATUS.md`; the source/test tree is identical to `f6467fb6`, so the full suite recorded there (15644 tests, OK, skipped=6) applies and no full re-run was warranted per the state-delta policy.

Re-ran the cheap gates — all green: `make lint`; `make typecheck` (614 files); `make audit-contracts` 0 issues; `python tools/scan_untested.py` clean; `python tools/refresh_scaffold.py --check` in sync.

Fresh gap check: a diff of `sys.stdlib_module_names` (300) against the 293 `*_utils.py` modules leaves only private/internal modules (`_abc`, `_socket`, etc.), platform-specific Windows modules (`msilib`, `msvcrt`, `nis`, `nt`, `winreg`, `winsound`), `idlelib`, and dev/obsolete modules (`lib2to3` deprecated/removal, `turtle`/`turtledemo`); the apparent `cProfile`/`tkinter` misses are covered case-insensitively by `cprofile_utils.py`/`tkinter_utils.py`. No genuine API gap; no additive source warranted.

Modified files: `PROJECT_STATUS.md` (this entry), `.kilo/next_task.md` (this file). No `.github/workflows/**` changes; no source/test/scaffold/CHANGELOG content changes were warranted.

## Next task

Re-run the cheap gates (`python tools/verify_state_delta.py --probe`, `make lint`, `make typecheck`, `make audit-contracts`, `python tools/scan_untested.py`, `python tools/refresh_scaffold.py --check`); the probe returns rc=1 while the working tree is clean with no source-relevant delta, so skip the full suite and redundant discovery. Act only on a genuine state delta (probe rc=2) or a new gap found by a targeted stdlib-vs-`__all__` diff on a specific high-value module — the module-coverage surface is exhausted apart from private, Windows-only, and dev/obsolete modules (`idlelib`, `lib2to3`, `turtle`/`turtledemo`; `cProfile`/`tkinter` already covered). If a gap appears, use the established wrapper/test/doctest/docs/scaffold pattern, run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, `python tools/refresh_scaffold.py --check`, and the full suite; update `PROJECT_STATUS.md` and prepend a `CHANGELOG.md` entry (then re-run `make refresh-scaffold`); advance the checkpoint with `tools/verify_state_delta.py --full --record-full-suite` only after the full suite passes. Watch `tools/scan_untested.py`: every `__all__` name must be referenced by a whole word in its test module, and module `__all__` lists must stay alphabetically ordered. Do not modify `.github/workflows/**`.
