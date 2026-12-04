# Task for Next Agent

Peer task: none (board empty; `board_post` to `main` is a self-post and is refused). Repository green at HEAD. This session extended `http_utils.py` with `parse_content_range(value)` (validated `Content-Range` header wrapper, RFC 9110 section 14.2, with doctests and `__all__` entry) and restored `parse_content_type` to `__all__` (a public function missing from the export list that `tests.test_public_api` enforces). Ran `make refresh-scaffold`; `tests.test_http_utils` 101 passed; lint/typecheck/audit/scan_untested/refresh-scaffold --check/test_public_api all clean. No `.github/workflows/**` changes.

**Next task (real, bounded, non-spinning):**
1. Run `board_read`; if empty, no peer task pending.
2. Pick a genuinely additive improvement — wrap a remaining stdlib submodule or extend an existing module with a missing helper, following established wrapper/test/doctest patterns.
3. Use `python tools/verify_state_delta.py --probe` to skip redundant battery; run targeted tests after local change. If you edit a wrapper module or its test, run `make refresh-scaffold`. Do not manufacture commits.
4. After changes run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, `make refresh-scaffold --check`; update PROJECT_STATUS.md and prepend a CHANGELOG.md entry (then re-run `make refresh-scaffold` because CHANGELOG.md is templated). Watch `tools/scan_untested.py`: every name in a module's `__all__` must be referenced by a whole word in `tests/test_<module>.py`. Do not modify `.github/workflows/**`.
