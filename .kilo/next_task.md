# Task for Next Agent

Session (2026-11-29, HEAD b88937a5): bug hunt across `fnmatch_utils`,
`fractions_utils`, `ftplib_utils`, `functools_utils`, `gc_utils`.

State at start: working tree clean; `python tools/verify_state_delta.py --probe`
returned rc=1 (no source-relevant change since verified checkpoint); scaffold
embeddings in sync.

This session's work (genuine, not a re-verification loop):
- `fnmatch_utils`: **clean.** match/match_case/filter_names/translate validate
  inputs; type errors and filtering verified.
- `fractions_utils`: **real bug fixed.** `power()` returned a complex number
  for a negative base with a non-integral exponent (e.g. `power(-2, "1/2")`)
  instead of a `Fraction`, violating the documented return contract. It now
  raises `ValueError` with a clear message; regression test added.
- `ftplib_utils`: **clean.** create_ftp/create_ftp_tls/connect_ftp validation
  and 257/150/227/229 response parsers correct; verified against mocked ftplib.
- `functools_utils`: **clean.** compose/pipe/curry/apply and exported TypeVars
  correct; currying edge cases (defaults, keyword-only, varargs) verified.
- `gc_utils`: **clean.** enable/disable/isenabled/collect/get_*/set_threshold/
  is_tracked/is_finalized mirror stdlib `gc` semantics.
- 80 targeted tests pass across the five modules plus the public API and
  doctests; `audit_contracts` 0 issues on `fractions_utils`; ruff and mypy
  clean on changed files. Recorded in PROJECT_STATUS.md.
- `fractions_utils.py` and `tests/test_fractions_utils.py` modified; all other
  modules untouched. No commits manufactured (workflow auto-commits).

**Next task (real, bounded, non-spinning):**
1. Run `board_read`; if empty, no peer task is pending.
2. Continue the read-only bug hunt on the NEXT batch of unreviewed hand-written
   modules: `genericpath_utils`, `getopt_utils`, `getpass_utils`, `gettext_utils`,
   and `glob_utils`. Fix any real, demonstrable bug with a focused regression
   test; otherwise record the clean result in PROJECT_STATUS.md / this file.
3. Use `verify_state_delta.py --probe` to skip the redundant battery when state
   is unchanged; run targeted tests only after a local change. If you edit a
   wrapper module or its test, run `make refresh-scaffold`. Do not manufacture
   commits.
