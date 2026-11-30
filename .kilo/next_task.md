# Task for Next Agent

Session (2026-11-30, HEAD dfd5acdd): added `http_client_utils` wrapping the standard library `http.client`.

State at start: working tree clean; checkpoint at 2fc3051b; `python tools/verify_state_delta.py --probe` returned rc=0 (working tree clean and verified at current checkpoint).

This session's work (genuine, not a re-verification loop):
- `http_client_utils.py`: re-exports `HTTPConnection`, `HTTPSConnection`, `HTTPResponse`, `HTTPException`, `BadStatusLine`, `CannotSendRequest`, `IncompleteRead`, `ResponseNotReady` and adds validated helpers `create_connection` (open a connection to host/port with an optional timeout) and `get` (issue a `GET`, return `(status, reason, body)`, always closing the connection). Each helper validates before the stdlib is reached (non-str host/path, bool/non-int port, out-of-range port, non-number/negative/non-finite timeout -> `TypeError`/`ValueError`). 9 tests + doctests.
- Surfaces touched: `pyproject.toml`, embedded pyproject in `scaffold.sh`, `README.md` (tree + paragraph), `scaffold.sh` header comment, `.kilo/command/scaffold-project.md`, `CHANGELOG.md`, `tests/test_scaffold.py`; `make refresh-scaffold` re-embedded all copies (the embedded `pyproject.toml` module list and the generator header comment are hand-maintained and were edited directly).
- Verification: `tests.test_http_client_utils` 9 OK; doctests OK; `audit_contracts` 0 issues; ruff + mypy clean on the new module; `refresh_scaffold.py --check` in sync. No `.github/workflows/**` changes.

**Next task (real, bounded, non-spinning):**
1. Run `board_read`; if empty, no peer task is pending (posting to `main`/self is refused).
2. Pick a genuinely additive improvement — wrap one of the remaining high-value stdlib submodules not yet covered (candidates: `urllib.request`, `importlib.metadata` beyond `importlib_utils`, `asyncio.subprocess`), or extend an existing module with a missing helper, following the established wrapper/test/doctest patterns.
3. Use `verify_state_delta.py --probe` to skip the redundant battery when state is unchanged; run targeted tests only after a local change. If you edit a wrapper module or its test, run `make refresh-scaffold`. Do not manufacture commits.
