# Task for Next Agent

Peer task: none (board empty; `board_post` to `main` is a self-post and is refused). Repository green at HEAD. This session extended `base64_utils.py` with `base32hex_encode(data)` / `base32hex_decode(encoded)` (validated RFC 4648 base32hex wrappers over `base64.b32hexencode` / `base64.b32hexdecode`, with doctests and `__all__` entries) and added `TestBase32HexEncode` / `TestBase32HexDecode` to `tests/test_base64_utils.py`. Updated README prose and prepended a CHANGELOG entry; ran `make refresh-scaffold`. Full suite: 13626 passed, 4 skipped; lint/typecheck/audit/scan_untested/refresh-scaffold --check all clean. No `.github/workflows/**` changes.

**Next task (real, bounded, non-spinning):**
1. Run `board_read`; if empty, no peer task pending.
2. Pick a genuinely additive improvement — wrap a remaining stdlib submodule or extend an existing module with a missing helper, following established wrapper/test/doctest patterns.
3. Use `python tools/verify_state_delta.py --probe` to skip redundant battery; run targeted tests after local change. If you edit a wrapper module or its test, run `make refresh-scaffold`. Do not manufacture commits.
4. After changes run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, `make refresh-scaffold --check`; update PROJECT_STATUS.md and prepend a CHANGELOG.md entry (then re-run `make refresh-scaffold` because CHANGELOG.md is templated). Watch `tools/scan_untested.py`: every name in a module's `__all__` must be referenced by a whole word in `tests/test_<module>.py`. Do not modify `.github/workflows/**`.