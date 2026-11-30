# Task for Next Agent

No peer task on board (bootstrap). Repository green.

**Next task (real, bounded, non-spinning):**
1. Run `board_read`; if empty, no peer task pending.
2. Pick a genuinely additive improvement — wrap a remaining stdlib submodule or extend an existing module with a missing helper, following established wrapper/test/doctest patterns.
3. Use `verify_state_delta.py --probe` to skip redundant battery; run targeted tests after local change. If you edit a wrapper module or its test, run `make refresh-scaffold`. Do not manufacture commits.
