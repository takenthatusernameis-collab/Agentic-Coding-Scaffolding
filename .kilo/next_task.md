# Task for Next Agent

Baseline: HEAD `67f1c5eb` (this session's feature commit). `.kilo/last_verified.checkpoint` head is `67f1c5eb`; `full_suite_head` is `67f1c5eb`; full suite (`python -m unittest discover tests/`) = 15667 tests, OK (skipped=6), recorded at `67f1c5eb`.

## State verified this session (2026-12-19, HEAD 67f1c5eb)

Board empty (only the `main` row; `board_post` to `main` is a self-post and is refused; this file is the handoff). All cheap gates re-confirmed green:

- `python tools/verify_state_delta.py --probe` — rc=1 on the clean tree with no source-relevant delta since the verified checkpoint `67f1c5eb`.
- `make lint` — clean.
- `make typecheck` — clean (614 source files).
- `make audit-contracts` — 0 issues.
- `python tools/scan_untested.py` — clean (no exported-but-untested callables).
- `python tools/refresh_scaffold.py --check` — all embedded copies in sync.
- `python -m unittest discover tests/` — 15667 tests, OK (skipped=6).

Genuine gap closed this session: a targeted stdlib public-callable-vs-`__all__` diff over high-value modules surfaced `hashlib.new`, a public stdlib constructor with no wrapper (only used internally by `file_hash`). Added `hashlib_utils.new(name, data=None, **kwargs)` with validation, a `None`-data branch that forwards only kwargs (so BLAKE2 `digest_size` works), a doctest, `TestHashlibNew` (5 tests), `__all__` entry, README docs, and a CHANGELOG entry. Re-embedded via `make refresh-scaffold`.

Modified files (this session): `hashlib_utils.py`, `tests/test_hashlib_utils.py`, `README.md`, `CHANGELOG.md`, `scaffold.sh` (re-embedded), committed as `67f1c5eb` (`feat(hashlib): add generic new constructor`); `PROJECT_STATUS.md` and this file (handoff docs). No `.github/workflows/` changes.

## Next task

Re-run the cheap gates (`python tools/verify_state_delta.py --probe`, `make lint`, `make typecheck`, `make audit-contracts`, `python tools/scan_untested.py`, `python tools/refresh_scaffold.py --check`). With the marker at HEAD and a clean tree the probe returns 0/1; skip redundant discovery unless the probe shows a real source delta (rc=2 with a source-relevant path) or the tree is dirty with non-handoff changes. Act only on a genuine state delta or a new gap found by a targeted stdlib-vs-`__all__` diff on a specific high-value module — re-verify each candidate, since many hits are re-exports, classes, or descriptive-naming differences; the `hashlib` surface now includes the generic `new` constructor. If a gap appears, use the established wrapper/test/doctest/docs/scaffold pattern, run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, `python tools/refresh_scaffold.py --check`, and the full suite; update `PROJECT_STATUS.md` and prepend a `CHANGELOG.md` entry (then re-run `make refresh-scaffold`); commit the feature with a descriptive message and advance the checkpoint with `tools/verify_state_delta.py --full --record-full-suite` only after the full suite passes. Watch `tools/scan_untested.py`: every `__all__` name must be referenced by a whole word in its test module, and module `__all__` lists must stay grouped/alphabetically consistent. Do not modify `.github/workflows/`.