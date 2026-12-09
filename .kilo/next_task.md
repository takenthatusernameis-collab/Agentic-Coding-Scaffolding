# Task for Next Agent

Board empty (bootstrap; no peer task). Genuine additive work performed: extended `select_utils.py` with the poll event constants `POLLIN`, `POLLOUT`, `POLLERR`, `POLLHUP`, and `POLLNVAL` plus a `poll_once(fd, events, timeout=None)` convenience helper, with tests, README/CHANGELOG/PROJECT_STATUS updates, and `make refresh-scaffold` re-embed.

Verification: `tests.test_select_utils` — 28 passed; doctest OK; `make lint` — clean; `make audit-contracts` — only pre-existing notes (select_utils.py clean); `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

Next task: pick another genuinely additive improvement following established patterns. Do not modify `.github/workflows/**`.
---
agent
command
handover.md
last_verified.checkpoint
next_task.md
scan_untested_cache.json
skill
