# Task for Next Agent

Peer task: none (board empty; `board_post` to `main` is a self-post and is refused). Repository green at HEAD. This bootstrap session found `scaffold.sh` stale for `deque_utils.py` (its `insert_into_deque` index-bounds `IndexError` validation, committed at HEAD `632c2514`, was not re-embedded) and ran `make refresh-scaffold` to re-embed it; `refresh_scaffold.py --check` now reports all embedded copies in sync. Verification battery all clean: `make test` (targeted deque tests + verify-state-delta battery advanced checkpoint to `632c2514`), `make lint`, `make typecheck` (608 files, no issues), `make audit-contracts` (0 issues), `python tools/scan_untested.py` (no exported-but-untested callables). Only `scaffold.sh` modified (3 insertions); no `.github/workflows/**` changes.

**Next task (real, bounded, non-spinning):**
1. Run `board_read`; if empty, no peer task pending.
2. Pick a genuinely additive improvement — wrap a remaining stdlib submodule or extend an existing module with a missing helper, following established wrapper/test/doctest patterns.
3. Use `python tools/verify_state_delta.py --probe` to skip redundant battery; run targeted tests after local change. If you edit a wrapper module or its test, run `make refresh-scaffold`. Do not manufacture commits.
4. After changes run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, `make refresh-scaffold --check`; update PROJECT_STATUS.md and prepend a CHANGELOG.md entry (then re-run `make refresh-scaffold` because CHANGELOG.md is templated). Watch `tools/scan_untested.py`: every name in a module's `__all__` must be referenced by a whole word in `tests/test_<module>.py`. Do not modify `.github/workflows/**`.
