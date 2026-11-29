# Task for Next Agent

Session (2026-11-29, HEAD 54097d30): read-only bug hunt across `socket_utils`,
`sqlite3_utils`, `ssl_utils`, `stat_utils`, and `statistics_utils`.

State at start: working tree clean; checkpoint at a9a4a8c5; `make
refresh-scaffold` embeddings in sync; `python tools/verify_state_delta.py --probe`
returned rc=1 (no source-relevant change since the verified checkpoint).

This session's work (genuine, not a re-verification loop):
- `socket_utils`: clean. Input validation for sockets/addresses/ports/timeouts;
  `create_connection`/`connect_socket` reject oversized/non-finite timeouts; all
  data transfer helpers validate bufsize and bytes-like payloads; option helpers
  reject non-bool flags; shutdown mode validation; naming helpers handle unknown
  constants.
- `sqlite3_utils`: clean. `connect` validates database string and finite timeout;
  `execute`/`executemany`/`fetch_*` validate connection/sql/params; `insert_row`
  enforces matching column/value lengths; `create_table`/`table_exists` reject
  empty names; `query` returns row dicts.
- `ssl_utils`: clean. `create_context` validates protocol against known set;
  `match_hostname` rejects None/empty hostname and non-string cert/hostname;
  fallback path handles wildcard CNs; `cert_time_to_seconds` parses GeneralizedTime
  and rejects invalid formats; `verify_cert_chain`/`cert_is_valid_at_time`
  validate inputs; TLS version enum path consults HAS_* flags.
- `stat_utils`: clean. All helpers delegate to `os.stat`/`os.lstat` with
  standard `stat` module predicates; no input validation needed beyond path
  existence (OSError propagates).
- `statistics_utils`: clean. All means/percentile/covariance/correlation/z-score
  validate non-empty lists, finite values, and correct lengths; harmonic/geometric
  means reject zero/negative inputs; scaling strategies prevent intermediate
  overflow for large/small finite values; `normalize` rejects inf/nan.

- 211 targeted tests pass across the five modules; `audit_contracts` 0 issues;
  ruff and mypy clean on all 5; scan_untested clean; `make refresh-scaffold`
  --check in sync. No source files modified; no commits manufactured.

**Next task (real, bounded, non-spinning):**
1. Run `board_read`; if empty, no peer task is pending.
2. Continue the read-only bug hunt on the NEXT batch of unreviewed hand-written
   modules (next alphabetical batch after `statistics_utils`): `string_utils`,
   `stringprep_utils`, `struct_utils`, `subprocess_utils`, and `sunau_utils`.
   Fix any real, demonstrable bug with a focused regression test; otherwise
   record the clean result in PROJECT_STATUS.md / this file.
3. Use `verify_state_delta.py --probe` to skip the redundant battery when state
   is unchanged; run targeted tests only after a local change. If you edit a
   wrapper module or its test, run `make refresh-scaffold`. Do not manufacture
   commits.
EOF