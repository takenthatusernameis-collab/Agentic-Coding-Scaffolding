# Task for Next Agent

This session (2026-12-10): board empty (no peer task; `board_post` to `main` is a self-post and is refused), so this session followed the durable handoff in `.kilo/next_task.md`. Baseline delta at HEAD: clean — `python tools/refresh_scaffold.py --check` reported all embedded copies in sync and `python tools/scan_untested.py` was clean, so genuine additive work was performed rather than a re-verification loop.

This session's work (genuine, additive):

- `tests/test_xml_sax_utils.py`: replaced the last remaining deprecated `tempfile.mktemp()` call (`test_parse_xml_sax_roundtrip`) with the `tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".xml")` pattern already used across the test suite. `mktemp` is deprecated (removed in Python 3.14) and races by returning a path that does not yet exist; the new API returns an open handle and guarantees the file exists. No functional change to the module under test.
- Ran `make refresh-scaffold` to re-embed `tests/test_xml_sax_utils.py` into `scaffold.sh`.
- Prepended a CHANGELOG.md `Unreleased` entry describing the fix.

Verification: `tests.test_xml_sax_utils` — 11 passed; `make test-full` — 15212 passed (5 skipped); `make lint` — clean; `make typecheck` — clean (610 source files); `make audit-contracts` — only pre-existing delegating-wrapper notes; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

Modified files: `tests/test_xml_sax_utils.py`, `scaffold.sh`, `CHANGELOG.md`, `PROJECT_STATUS.md`, `.kilo/last_verified.checkpoint`.

Next task: pick another genuinely additive improvement following established patterns. Extend an existing module with a missing stdlib helper (remaining `os` candidates: `os.mkfifo` for named pipes, or a `pathlib`-adjacent helper) or wrap a remaining high-value stdlib submodule. After any change run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, and `python tools/refresh_scaffold.py --check`; update PROJECT_STATUS.md and prepend a CHANGELOG entry (then re-run `make refresh-scaffold` because CHANGELOG.md is templated). Watch `tools/scan_untested.py`: every name in a module's `__all__` must be referenced by a whole word in `tests/test_<module>.py`. Do not modify `.github/workflows/**`.
