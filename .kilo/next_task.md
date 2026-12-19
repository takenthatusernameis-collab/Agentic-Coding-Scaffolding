# Task for Next Agent

Baseline: HEAD `89d3fe8d` (checkpoint commit landing the prior handoff). `.kilo/last_verified.checkpoint` head is `db386dbb`; `full_suite_head` is `8ab07388`; full suite (`python -m unittest discover tests/`) = 15662 tests, OK (skipped=6), recorded at `8ab07388`. The source/test tree is identical to `8ab07388`.

## State verified this session (2026-12-19, HEAD 89d3fe8d)

Board empty (only the `main` row; `board_post` to `main` is a self-post and is refused; this file is the handoff). All cheap gates re-confirmed green:

- `python tools/verify_state_delta.py --probe` — rc=1 on the clean tree with no source-relevant delta since the verified checkpoint `8ab07388`.
- `make lint` — clean.
- `make typecheck` — clean (614 source files).
- `make audit-contracts` — 0 issues.
- `python tools/scan_untested.py` — clean (no exported-but-untested callables).
- `python tools/refresh_scaffold.py --check` — all embedded copies in sync.
- `make test` — correctly skipped the smoke test (clean tree, no source-relevant delta).

Fresh targeted stdlib-vs-`__all__` diff across ~40 high-value modules (prior sweep) plus a new ~20-module sweep (`csv`, `argparse`, `logging`, `socket`, `email`, `xml`, `sqlite3`, `uuid`, `decimal`, `calendar`, `zoneinfo`, `configparser`, `shlex`, `inspect`, `multiprocessing`, `concurrent.futures`, `signal`, `ssl`, `datetime`, `time`) found no genuine gap: every hit is a re-exported class/type or a descriptive-naming difference under the project's convention (`generate_uuid` for uuid4/1/3/5, `get_signature` for `inspect.signature`, `to_decimal`/`add` for Decimal arithmetic, `is_leap_year`/`month_calendar` for calendar, `parse_datetime`/`format_datetime`, `register_handler`/`signal_info` for signal, `create_default_context` for SSL, `sleep`/`perf_counter`/`monotonic`/`strftime`/`strptime` for time, `read_csv`/`write_csv` for csv, `parse_args` for argparse, `get_logger` for logging, `create_connection`/`create_server` for socket, `execute`/`connect` for sqlite3, `load_config`/`save_config` for configparser, `split`/`join`/`quote` for shlex, `cpu_count` for multiprocessing). The `socket` address-conversion surface is fully closed (`inet_aton`/`inet_ntoa` IPv4 text-packed pair plus the family-aware `inet_pton`/`inet_ntop`). The module-coverage surface is exhausted apart from private, Windows-only, and dev/obsolete modules (`idlelib`, `lib2to3`, `turtle`/`turtledemo`; `cProfile`/`tkinter` already covered; `socket` address-conversion closed).

Modified files (this session): `.kilo/last_verified.checkpoint` (advanced to `db386dbb`), `.kilo/next_task.md` (this entry, baseline advanced to `89d3fe8d`). No source/test/scaffold/CHANGELOG content changes were warranted. No `.github/workflows/**` changes.

## Next task

Re-run the cheap gates (`python tools/verify_state_delta.py --probe`, `make lint`, `make typecheck`, `make audit-contracts`, `python tools/scan_untested.py`, `python tools/refresh_scaffold.py --check`). With the marker at HEAD and a clean tree the probe returns 0/1; skip redundant discovery unless the probe shows a real source delta or the tree is dirty with non-handoff changes. Act only on a genuine state delta (probe rc=2 with a source-relevant path) or a new gap found by a targeted stdlib-vs-`__all__` diff on a specific high-value module — the module-coverage surface is exhausted apart from private, Windows-only, and dev/obsolete modules (`idlelib`, `lib2to3`, `turtle`/`turtledemo`; `cProfile`/`tkinter` already covered; `socket` address-conversion closed). If a gap appears, use the established wrapper/test/doctest/docs/scaffold pattern, run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, `python tools/refresh_scaffold.py --check`, and the full suite; update `PROJECT_STATUS.md` and prepend a `CHANGELOG.md` entry (then re-run `make refresh-scaffold`); advance the checkpoint with `tools/verify_state_delta.py --full --record-full-suite` only after the full suite passes. Watch `tools/scan_untested.py`: every `__all__` name must be referenced by a whole word in its test module, and module `__all__` lists must stay alphabetically ordered. Do not modify `.github/workflows/**`.
