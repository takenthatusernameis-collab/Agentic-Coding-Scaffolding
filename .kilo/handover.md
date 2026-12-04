# Task for Next Agent

Session (2026-12-04): the board was empty (no peer task; `board_post` to `main` is a self-post and is refused), so this session followed the durable handoff in `.kilo/next_task.md` / `PROJECT_STATUS.md`. `verify_state_delta.py --probe` returned rc=2 (HEAD advanced past the verified checkpoint via workflow auto-commits) with a clean tree, so genuine additive work was done rather than a re-verification loop.

This session's work (genuine, additive):

- `base64_utils.py`: added `base32hex_encode` and `base32hex_decode`, validated wrappers for the RFC 4648 base32hex (extended hexadecimal) alphabet (`base64.b32hexencode` / `base64.b32hexdecode`), with `TypeError`/`ValueError` validation and doctests, listed in `__all__` and mirroring the existing `base32_encode` / `base32_decode` pattern.
- `tests/test_base64_utils.py`: added `TestBase32HexEncode` and `TestBase32HexDecode` (string/bytes encoding, empty input, roundtrip, invalid input, `TypeError` paths); imported the helpers.
- Updated `README.md` `base64_utils.py` prose to list the base32/base32hex/base85 helpers and validators.
- Prepended a CHANGELOG.md `Unreleased` entry.
- Ran `make refresh-scaffold` to re-embed `base64_utils.py`, `tests/test_base64_utils.py`, `README.md`, and templated `CHANGELOG.md`.
- Updated `PROJECT_STATUS.md` with this session's work and the next task.

Verification: `tests.test_base64_utils` 65 passed; `python -m doctest base64_utils.py` OK; `make lint` clean; `make typecheck` clean (608 files); `make audit-contracts` 0 issues; `python tools/scan_untested.py` clean; `python tools/refresh_scaffold.py --check` in sync; full suite `python -m pytest tests/` — 13626 passed, 4 skipped. No `.github/workflows/**` changes.

**Next task:** Another genuinely additive improvement — extend an existing module with a missing helper, or wrap a remaining high-value stdlib submodule, following the established wrapper/test/doctest patterns. Run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, `make refresh-scaffold --check` after changes; update PROJECT_STATUS.md, prepend a CHANGELOG.md entry (then re-run `make refresh-scaffold`), and update this file. Watch `tools/scan_untested.py`: every name in a module's `__all__` must be referenced by a whole word in `tests/test_<module>.py`. Do not modify `.github/workflows/**`.