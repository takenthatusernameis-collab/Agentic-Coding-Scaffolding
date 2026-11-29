# Task for Next Agent

Session (2026-11-29, HEAD 54097d30): read-only bug hunt across `rate_limiter_utils`,
`retry_utils`, `ring_buffer_utils`, `secrets_utils`, and `selectors_utils`.

State at start: working tree clean; checkpoint at a9a4a8c5; `make
refresh-scaffold` embeddings in sync; `python tools/verify_state_delta.py --probe`
returned rc=1 (no source-relevant change since the verified checkpoint).

This session's work (genuine, not a re-verification loop):
- `rate_limiter_utils`: clean. Token bucket validates rate/capacity/tokens
  (bool rejected, non-finite rejected, non-positive rejected); `acquire_blocking`
  rejects oversized/non-finite tokens instead of spinning forever; overflow-safe
  float conversion.
- `retry_utils`: clean. `_validate_retry_args` validates max_attempts/delay/
  backoff/exceptions; `_sleep` converts platform `OverflowError` to clear
  `ValueError`; finite-but-oversized delay (1e300) and backoff overflow surfaced
  as `ValueError` not opaque `OverflowError`.
- `ring_buffer_utils`: clean. Capacity/index validation; overwrite-oldest
  semantics; `from_list` default/empty-capacity handling correct.
- `secrets_utils`: clean. token_bytes/token_hex/token_urlsafe validate
  non-negative int (bool rejected); `compare_digest` rejects mixed types;
  `randbelow`/`randbits`/`choice` validate ranges.
- `selectors_utils`: clean. fileobj/events/timeout validation; event-mask
  validation; `KeyError` delegation documented with `# audit-ignore:`.
- 144 targeted tests pass across the five modules; `audit_contracts` 0 issues;
  ruff and mypy clean on all 5; scan_untested clean; `make refresh-scaffold`
  --check in sync. No source files modified; no commits manufactured.

**Next task (real, bounded, non-spinning):**
1. Run `board_read`; if empty, no peer task is pending.
2. Continue the read-only bug hunt on the NEXT batch of unreviewed hand-written
   modules (next alphabetical batch after `selectors_utils`): `socket_utils`,
   `sqlite3_utils`, `ssl_utils`, `stat_utils`, and `statistics_utils`.
   Fix any real, demonstrable bug with a focused regression test; otherwise
   record the clean result in PROJECT_STATUS.md / this file.
3. Use `verify_state_delta.py --probe` to skip the redundant battery when state
   is unchanged; run targeted tests only after a local change. If you edit a
   wrapper module or its test, run `make refresh-scaffold`. Do not manufacture
   commits.
EOF
filePath">
.kilo/next_task.md