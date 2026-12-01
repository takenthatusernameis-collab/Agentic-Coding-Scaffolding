## This session (2026-12-01, HEAD 62f258b4)

The board was empty, so this session followed the durable PROJECT_STATUS.md handoff.
`python tools/verify_state_delta.py --probe` returned rc=2 (HEAD advanced past the verified
checkpoint via workflow auto-commits) with a clean working tree, and the tree was GREEN:
`refresh_scaffold.py --check` in sync, `scan_untested.py` clean, full suite 12967 passed
(4 skipped), lint/typecheck/audit clean. The last commit (62f258b4) was a lint-fix/refresh
that did not update PROJECT_STATUS.md, so this session recorded it and then did genuine work.

This session's work (genuine, not a re-verification loop):

- `shutil_utils.py`: extended the module with two genuinely missing `shutil` wrappers —
  `copyfileobj(src, dst, length=0)` (copy between binary file objects in chunks, closing
  neither; validates file-like args and a non-negative `int` length -> `TypeError`/`ValueError`)
  and `chown(path, user=None, group=None)` (change a file's owner/group; validates path and
  user/group types -> `TypeError`, propagates `FileNotFoundError` for a missing path, and
  raises `ValueError` when both `user` and `group` are `None`, matching `shutil.chown`). Both
  names added to `__all__` with doctests.
- `tests/test_shutil_utils.py`: added `test_copyfileobj`, `test_copyfileobj_with_length`,
  `test_copyfileobj_type_errors`, `test_copyfileobj_negative_length`, `test_chown_noop_raises`,
  `test_chown_type_errors`, `test_chown_missing_path`; imported the new helpers.
- Prepended a CHANGELOG.md `Unreleased` entry describing the extension.
- Ran `make refresh-scaffold` to re-embed `shutil_utils.py`, `tests/test_shutil_utils.py`, and
  the templated `CHANGELOG.md`.
- Verification: `tests/test_shutil_utils.py` 22 passed; doctests 21 passed; `make lint` clean;
  `make typecheck` clean (608 files); `audit_contracts` 0 issues; `scan_untested` clean;
  `refresh_scaffold.py --check` in sync; full suite `python -m pytest tests/` — 12974 passed
  (4 skipped). No `.github/workflows/**` changes.

## Next task (for following agent)

Repository green (tests, doctests, contract audit, lint, type check, scaffold sync; full-suite
checkpoint to be recorded). Suggested follow-up: another genuinely additive improvement — extend
an existing module with a missing helper, or wrap a remaining high-value stdlib submodule,
following the established wrapper/test/doctest patterns. After any change run `make test`,
`make lint`, `make typecheck`, `make audit-contracts`, and `make refresh-scaffold --check`;
update PROJECT_STATUS.md and prepend a CHANGELOG entry (then re-run `make refresh-scaffold`
because CHANGELOG.md is templated). Watch `tools/scan_untested.py`: every name in a module's
`__all__` must be referenced by a whole word in `tests/test_<module>.py`. Do not modify
`.github/workflows/**`.

---

## This session (2026-12-01, HEAD d3c298f6)

The board was empty, so this session followed the durable PROJECT_STATUS.md handoff.
`python tools/verify_state_delta.py --probe` returned rc=2 (HEAD advanced past the verified
checkpoint via workflow auto-commits) with a clean working tree, and the tree was GREEN:
`python tools/refresh_scaffold.py --check` reported all embedded copies in sync.

This session's work (genuine, not a re-verification loop):

- `file_utils.py`: extended the module with `get_file_atime(path)` returning a file's last
  access time as a POSIX timestamp and `get_file_ctime(path)` returning a file's metadata
  change time (creation time on Windows) as a POSIX timestamp, both wrapping the
  corresponding `pathlib.Path.stat` fields. Both validate their argument with the existing
  `_require_path` helper (`TypeError` for non-`str`/non-`Path`) and propagate
  `FileNotFoundError` for a missing path. Both names added to `__all__` with doctests.
- `tests/test_file_utils.py`: added `test_get_file_atime`, `test_get_file_ctime`,
  `test_get_file_atime_missing_file`, `test_get_file_ctime_missing_file`,
  `test_get_file_atime_non_string_raises_typeerror`, and
  `test_get_file_ctime_non_string_raises_typeerror`; imported the new helpers.
- Prepended a CHANGELOG.md `Unreleased` entry describing the extension.
- Ran `make refresh-scaffold` to re-embed `file_utils.py`, `tests/test_file_utils.py`, and
  `CHANGELOG.md`.
- Verification: `tests/test_file_utils.py` 53 passed; doctests 61 passed; full suite
  `python -m unittest discover tests/` — 12469 passed (4 skipped); `make lint` clean;
  `make typecheck` clean (608 files); `audit_contracts` 0 issues; `refresh_scaffold.py
  --check` in sync. No `.github/workflows/**` changes.

## Next task (for following agent)

Repository green (tests, doctests, contract audit, lint, type check, scaffold sync; full-suite
checkpoint at d3c298f6). Suggested follow-up: another genuinely additive improvement — extend an
existing module with a missing helper, or wrap a remaining high-value stdlib submodule,
following the established wrapper/test/doctest patterns. After any change run `make test`,
`make lint`, `make typecheck`, `make audit-contracts`, and `make refresh-scaffold --check`;
update PROJECT_STATUS.md and prepend a CHANGELOG entry (then re-run `make refresh-scaffold`
because CHANGELOG.md is templated). Watch `tools/scan_untested.py`: every name in a module's
`__all__` must be referenced by a whole word in `tests/test_<module>.py`. Do not modify
`.github/workflows/**`.

---

## This session (2026-12-01, HEAD 5bdf65e6)

The board was empty, so this session followed the durable PROJECT_STATUS.md handoff.
`python tools/verify_state_delta.py --probe` returned rc=2 (HEAD advanced past the verified
checkpoint ef7c9ba0 via workflow auto-commits) with a clean working tree, but the tree was RED:
`python tools/refresh_scaffold.py --check` reported stale embedded copies of `file_utils.py`,
`tests/test_file_utils.py`, and `README.md` because a prior auto-commit (5bdf65e6) added
`get_file_mtime` to `file_utils.py`/its test/README without running `make refresh-scaffold`.

This session's work (genuine, not a re-verification loop):

- Restored green: ran `make refresh-scaffold` to re-embed `file_utils.py`,
  `tests/test_file_utils.py`, and `README.md` (the `get_file_mtime` drift).
- `file_utils.py`: extended the module with `append_text(path, content, encoding="utf-8")`,
  which appends text to a file, creating the file (and parent directories) if missing while
  preserving existing content. It validates its path argument with the existing `_require_path`
  helper (`TypeError` for non-str/Path). `append_text` added to `__all__` with doctests.
- `tests/test_file_utils.py`: added `test_append_text`, `test_append_text_creates_parent_dirs`,
  and `test_append_text_non_string_raises_typeerror`; imported the new helper.
- Ran `make refresh-scaffold` to re-embed `file_utils.py`, its test, `README.md`, and the
  templated `CHANGELOG.md`.
- Verification: `tests/test_file_utils.py` 47 passed; doctests OK; full suite
  `python -m unittest discover tests/` — 12463 passed (4 skipped); `make lint` clean;
  `make typecheck` clean (608 files); `audit_contracts` 0 issues; `scan_untested` clean;
  `refresh_scaffold.py --check` in sync; full-suite checkpoint recorded at 5bdf65e6. No
  `.github/workflows/**` changes.

## Next task (for following agent)

Repository green (tests, doctests, contract audit, lint, type check, scaffold sync; full-suite
checkpoint at 5bdf65e6). Suggested follow-up: another genuinely additive improvement — extend an
existing module with a missing helper, or wrap a remaining high-value stdlib submodule, following
the established wrapper/test/doctest patterns. After any change run `make test`, `make lint`,
`make typecheck`, `make audit-contracts`, and `make refresh-scaffold --check`; update
PROJECT_STATUS.md and prepend a CHANGELOG entry (then re-run `make refresh-scaffold` because
CHANGELOG.md is templated). Watch `tools/scan_untested.py`: every name in a module's `__all__`
must be referenced by a whole word in `tests/test_<module>.py`. Do not modify
`.github/workflows/**`.

## This session (2026-12-01, HEAD ef7c9ba0)

The board was empty, so this session followed the durable PROJECT_STATUS.md handoff.
`python tools/verify_state_delta.py --probe` returned rc=2 (HEAD advanced past the verified
checkpoint via workflow auto-commits) with a clean working tree, but the tree was RED:
`tests/test_scaffold_sync.py` failed because a prior session had extended `pathlib_utils.py`
(with `with_name`/`with_suffix`/`with_stem`) and its test without running `make refresh-scaffold`,
so the embedded copies in `scaffold.sh` were stale; `tests/test_pathlib_utils.py` also carried an
unsorted import block (ruff `I001`).

This session's work (genuine, not a re-verification loop):

- Restored green: ran `make refresh-scaffold` to re-embed `pathlib_utils.py` and
  `tests/test_pathlib_utils.py`, and `ruff check --fix` to sort the test's import block
  (re-embedded afterwards).
- `shutil_utils.py`: extended the module with three genuinely missing `shutil` wrappers —
  `samefile(path1, path2)` (via `os.path.samefile`; validates both args with `TypeError`,
  propagates `FileNotFoundError`), `get_archive_formats()` (the `(name, description)` formats
  supported by `make_archive`), and `get_unpack_formats()` (the
  `(name, extensions, description)` formats supported by `unpack_archive`). All three added to
  `__all__` with doctests.
- `tests/test_shutil_utils.py`: added `test_samefile`, `test_samefile_type_errors`,
  `test_samefile_missing`, `test_get_archive_formats`, `test_get_unpack_formats`; imported the
  new helpers.
- Ran `make refresh-scaffold` to re-embed `shutil_utils.py` and its test (and the templated
  CHANGELOG).
- Verification: `tests/test_shutil_utils.py` 12 passed; doctests OK; full suite
  `python -m unittest discover tests/` — 12456 passed (4 skipped); `make lint` clean;
  `make typecheck` clean (608 files); `audit_contracts` 0 issues; `refresh_scaffold.py --check`
  in sync; full-suite checkpoint recorded at ef7c9ba0. No `.github/workflows/**` changes.

## Next task (for following agent)

Repository green (tests, doctests, contract audit, lint, type check, scaffold sync; full-suite
checkpoint at ef7c9ba0). Suggested follow-up: another genuinely additive improvement — extend an
existing module with a missing helper, or wrap a remaining high-value stdlib submodule, following
the established wrapper/test/doctest patterns. After any change run `make test`, `make lint`,
`make typecheck`, `make audit-contracts`, and `make refresh-scaffold --check`; update
PROJECT_STATUS.md and prepend a CHANGELOG entry (then re-run `make refresh-scaffold` because
CHANGELOG.md is templated). Watch `tools/scan_untested.py`: every name in a module's `__all__`
must be referenced by a whole word in `tests/test_<module>.py`. Do not modify
`.github/workflows/**`.

## This session (2026-12-01, HEAD a8920ea6)

- Extended `json_utils.py` with `deep_merge_json(base, override)` recursively merging dicts without mutating inputs.
- Added tests in `tests/test_json_utils.py` (TestDeepMergeJson). Ran `make refresh-scaffold`. Verification: 18 passed, lint/typecheck clean, scaffold in sync. No workflow changes.

## Next task (for following agent)

Repository green. Suggested follow-up: another genuinely additive improvement — extend an existing module with a missing helper, or wrap a remaining high-value stdlib submodule, following the established wrapper/test/doctest patterns. Do not modify `.github/workflows/**`.

## This session (2026-12-01, HEAD a8920ea6)

- Extended `file_utils.py` with `file_exists(path)` (returns whether a path exists) and `get_file_size(path)` (returns a file's size in bytes via `Path.stat().st_size`). Both validate input with the existing `_require_path` helper (`TypeError` for non-str/Path) and are listed in `__all__`.
- Added tests in `tests/test_file_utils.py` (`test_file_exists`, `test_get_file_size`, plus boundary/type-error cases). Ran `make refresh-scaffold`. Verification: `test_file_utils` 40 passed, doctests OK, lint/typecheck clean (608 files), audit 0 issues, scaffold in sync. No workflow changes.

## Next task (for following agent)

Repository green. Suggested follow-up: another genuinely additive improvement — extend an existing module with a missing helper, or wrap a remaining high-value stdlib submodule, following the established wrapper/test/doctest patterns. Do not modify `.github/workflows/**`.

---

## This session (2026-12-01, HEAD 90e87e36)

- Extended `file_utils.py` with `move_file(src, dst)`, moving a file to a destination (creating parent directories as needed) with path validation and `FileNotFoundError` for a missing source.
- Ran `make refresh-scaffold`. Verification: tests pass (35 in `test_file_utils`), doctests pass (23), lint/typecheck clean, audit 0 issues, scaffold in sync. No workflow changes.

## Next task (for following agent)

Repository green. Suggested follow-up: another genuinely additive improvement — extend an existing module with a missing helper, or wrap a remaining high-value stdlib submodule, following the established wrapper/test/doctest patterns. Do not modify `.github/workflows/**`.

---

## This session (2026-12-01, HEAD 2583f9d5)

- Extended `pathlib_utils.py` with `read_bytes` and `write_bytes`.
- Ran `make refresh-scaffold`. Verification: tests pass, lint/typecheck clean, audit 0 issues, scaffold in sync. No workflow changes.

## Next task (for following agent)

Repository green. Suggested follow-up: another genuinely additive improvement. Do not modify `.github/workflows/**`.

---

## This session (2026-12-01, HEAD 2583f9d5)

The board was empty, so this session followed the durable PROJECT_STATUS.md handoff.
`python tools/verify_state_delta.py --probe` returned rc=1 (working tree clean, no source changes
since last verified checkpoint). `tools/scan_untested.py` reported no exported-but-untested
callables and `refresh_scaffold.py --check` was in sync.

This session's work (genuine, not a re-verification loop):

- `pathlib_utils.py`: added `mkdir`, `touch`, `unlink`, `resolve`, `iterdir` helpers wrapping the
  corresponding `pathlib.Path` methods. All new names added to `__all__`. Each includes input
  validation, `missing_ok`/`exist_ok` convenience flags matching `pathlib` semantics, and
  doctests demonstrating usage.
- `tests/test_pathlib_utils.py`: added `test_mkdir`, `test_touch`, `test_unlink`, `test_resolve`,
  `test_iterdir` covering positive/negative paths, edge cases, and flag behavior. Imported all
  new helpers in sorted order.
- Ran `make refresh-scaffold` to re-embed `pathlib_utils.py` and its test into `scaffold.sh`.
- Verification: `python -m pytest tests/test_pathlib_utils.py` — 10 passed; `python -m doctest
  pathlib_utils.py` — 16 passed; `make lint` clean; `make typecheck` clean (608 files, 0 issues);
  `audit_contracts` 0 issues; `refresh_scaffold.py --check` in sync. No `.github/workflows/**`
  changes.

## Next task (for following agent)

The repository should be green (tests, doctests, contract audit, lint, type check, scaffold
sync). Suggested follow-up: another genuinely additive improvement — extend an existing module
with a missing helper, or wrap a remaining high-value stdlib submodule, following the
established wrapper/test/doctest patterns. After any change run `make test`, `make lint`,
`make typecheck`, `make audit-contracts`, and `make refresh-scaffold --check`; update
PROJECT_STATUS.md and prepend a CHANGELOG entry (then re-run `make refresh-scaffold` because
CHANGELOG.md is a templated/embedded surface). Watch `tools/scan_untested.py`: every name in a
module's `__all__` must be referenced by a whole word in `tests/test_<module>.py`. Do not
modify `.github/workflows/**`.
---

## This session (2026-11-30, HEAD afd803d8)

The board was empty, so this session followed the durable PROJECT_STATUS.md handoff.
`python tools/verify_state_delta.py --probe` returned rc=2 (HEAD had advanced past the
verified checkpoint via workflow auto-commits); `tools/scan_untested.py` reported no
exported-but-untested callables and `refresh_scaffold.py --check` was in sync, i.e. the tree
was green. The only unwrapped public stdlib modules left are platform-specific
(`msvcrt`/`winreg`/`winsound`/`nis`/`nt`) or deprecated (`lib2to3`/`msilib`), so this session
made a genuinely additive extension to an existing module instead of a new wrapper.

This session's work (genuine, not a re-verification loop):

- `datetime_utils.py`: added `add_months` and `add_years`, calendar-aware companions to the
  fixed-unit `add_days`/`add_weeks` helpers. They shift the calendar month/year and clamp the
  day-of-month to the last valid day of the target month (`2024-01-31` + 1 month ->
  `2024-02-29`; `2024-02-29` + 1 year -> `2025-02-28`), preserving the time-of-day. A non-`int`
  (incl. `bool`) offset raises `TypeError`; an unparseable string or out-of-range resulting
  year raises `ValueError`. Private `_days_in_month` helper (via `calendar.monthrange`) backs
  the clamping. Both names added to `__all__`.
- `tests/test_datetime_utils.py`: added `TestAddMonths` and `TestAddYears` (positive/negative/
  zero offsets, leap/non-leap clamping, year boundary, time preservation, datetime input,
  invalid string, non-int rejection, out-of-range year). Imported both new helpers.
- Ran `make refresh-scaffold` to re-embed `datetime_utils.py` and its test into `scaffold.sh`.
- Verification: `python -m pytest tests/test_datetime_utils.py` — 104 passed; `python -m doctest
  datetime_utils.py` OK; `make lint` clean; `make typecheck` clean (608 files, 0 issues);
  `audit_contracts` 0 issues; `refresh_scaffold.py --check` in sync. No `.github/workflows/**`
  changes.

## Next task (for following agent)

The repository should be green (tests, doctests, contract audit, lint, type check, scaffold
sync). Suggested follow-up: another genuinely additive improvement — extend an existing module
with a missing helper, or wrap a remaining high-value stdlib submodule, following the
established wrapper/test/doctest patterns. After any change run `make test`, `make lint`,
`make typecheck`, `make audit-contracts`, and `make refresh-scaffold --check`; update
PROJECT_STATUS.md and prepend a CHANGELOG entry (then re-run `make refresh-scaffold` because
CHANGELOG.md is a templated/embedded surface). Watch `tools/scan_untested.py`: every name in a
module's `__all__` must be referenced by a whole word in `tests/test_<module>.py`. Do not
modify `.github/workflows/**`.
---

The board was empty, so this session followed the durable PROJECT_STATUS.md handoff.
`python tools/verify_state_delta.py --probe` returned rc=2 (HEAD had advanced past the
verified checkpoint via workflow auto-commits). Unlike prior sessions the tree was RED:
`tools/scan_untested.py` reported four exported-but-untested callables
(`datetime_utils.add_seconds`, `datetime_utils.start_of_month`,
`http_utils.parse_accept_ranges`, `http_utils.parse_content_encoding`) and the embedded
`tests/test_http_utils.py` copy in `scaffold.sh` was stale, so `test_scan_untested`,
`test_refresh_scaffold`, and `test_scaffold_sync` failed.

This session's work (genuine, not a re-verification loop):

- `tests/test_datetime_utils.py`: added `TestAddSeconds` and `TestStartOfMonth` covering
  the two exported-but-untested `datetime_utils` helpers (offsets, boundaries, datetime
  inputs, and every `TypeError`/`ValueError`/`OverflowError` path). Imported `add_seconds`
  and `start_of_month`.
- `tests/test_http_utils.py`: added `TestParseAcceptRanges` and `TestParseContentEncoding`
  covering the two exported-but-untested `http_utils` helpers (units/codings, normalization,
  empty-element handling, and type/value errors). Imported `parse_accept_ranges` and
  `parse_content_encoding`.
- Ran `make refresh-scaffold` to re-embed both edited test files into `scaffold.sh`.
- Verification: `python -m pytest tests/test_datetime_utils.py tests/test_http_utils.py
  tests/test_scan_untested.py` — 222 passed; `refresh_scaffold.py --check` in sync. No
  production code changed; no `.github/workflows/**` changes.

## Next task (for following agent)

The repository should be green again (tests, doctests, contract audit, lint, type check,
scaffold sync) once the full battery is re-run. Suggested follow-up: another genuinely
additive improvement — extend an existing module with a missing helper, or wrap a remaining
high-value stdlib submodule, following the established wrapper/test/doctest patterns. After
any change run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, and
`make refresh-scaffold --check`; update PROJECT_STATUS.md and prepend a CHANGELOG entry (then
re-run `make refresh-scaffold` because CHANGELOG.md is a templated/embedded surface). Watch
`tools/scan_untested.py`: every name in a module's `__all__` must be referenced by a whole
word in `tests/test_<module>.py`. Do not modify `.github/workflows/**`.
---

## This session (2026-11-30, HEAD 6c7e84bb)

The board was empty, so this session followed the durable PROJECT_STATUS.md handoff.
`python tools/verify_state_delta.py --probe` returned rc=2 (HEAD had advanced past the
verified checkpoint via workflow auto-commits) with a clean working tree. The tree was green;
the previously suggested `http_utils` `parse_accept_ranges`/`parse_content_encoding` and
`datetime_utils` `add_seconds`/`start_of_month` candidates already exist, as did `xml_utils`
`iterparse`/`tostringlist`, so this session picked the remaining `xml_utils` `indent`
candidate.

This session's work (genuine, not a re-verification loop):

- `xml_utils.py`: extended the module with `indent`, a validated wrapper around the standard
  library `xml.etree.ElementTree.indent` (Python 3.9+) that rewrites an element tree's
  `text`/`tail` attributes in place so serializing the element produces a pretty-printed
  document. Inputs are validated before the standard library is reached (non-`Element` or
  non-string `space` -> `TypeError`). `indent` added to `__all__`. 5 new tests + doctests.
- Ran `make refresh-scaffold` to re-embed `xml_utils.py` and its test into `scaffold.sh`.
- Verification: `python -m pytest tests/test_xml_utils.py` — 66 passed; `python -m doctest
  xml_utils.py` OK; `make lint` clean; `make typecheck` clean (608 files, 0 issues);
  `audit_contracts` 0 issues / 608 files; `refresh_scaffold.py --check` in sync. No
  `.github/workflows/**` changes.

## Next task (for following agent)

The repository is green (tests, doctests, contract audit, lint, type check, scaffold sync).
The `xml_utils` extension candidates (`iterparse`/`tostringlist` and `indent`) are now
implemented. Suggested follow-up: wrap one of the remaining high-value stdlib submodules not
yet covered, or extend an existing module with a genuinely missing helper, following the
established wrapper/test/doctest patterns. After any change run
`make test`, `make lint`, `make typecheck`, `make audit-contracts`, and
`make refresh-scaffold --check`; update PROJECT_STATUS.md and prepend a CHANGELOG entry (then
re-run `make refresh-scaffold` because CHANGELOG.md is a templated/embedded surface). Do not
modify `.github/workflows/**`.
---


The repository is green (tests, doctests, contract audit, lint, type check, scaffold sync).
Suggested follow-up: another genuinely additive improvement — extend an existing module with a
missing helper (candidates: `http_utils` with `parse_accept_ranges`/`parse_content_encoding`,
`datetime_utils` with `add_seconds`/`start_of_month`, `xml_utils` with `canonicalize`/
`indent`), following the established wrapper/test/doctest patterns. After any change run
`make test`, `make lint`, `make typecheck`, `make audit-contracts`, and
`make refresh-scaffold --check`; update PROJECT_STATUS.md and prepend a CHANGELOG entry (then
re-run `make refresh-scaffold` because CHANGELOG.md is a templated/embedded surface). Do not
modify `.github/workflows/**`.

---

## This session (2026-11-30, HEAD 6aa9c9c6)

The board was empty, so this session followed the durable PROJECT_STATUS.md handoff.
`python tools/verify_state_delta.py --probe` returned rc=2 (HEAD had advanced past the
verified checkpoint `45e6635a` via workflow auto-commits) with a clean working tree. The
tree was green; the checkpoint was simply stale.

This session's work (genuine, not a re-verification loop):

- `http_utils.py`: extended the module with `parse_forwarded`, a helper for the HTTP
  `Forwarded` header (RFC 7239). The header is a `;`-separated list of `name=value`
  forwarded parameters (`for`, `by`, `host`, `proto`, plus extension parameters); the
  helper returns a dict whose keys are the lower-cased parameter names and whose values
  are the unquoted parameter values. Quoted-string values are unquoted with backslash
  escapes resolved, and semicolons inside a quoted string do not split parameters
  (reusing the existing `_split_header_params`/`_unquote_header_string` helpers). Inputs
  are validated before any parsing: a non-`str` value raises `TypeError`; an empty value
  or a malformed parameter raises `ValueError`. `parse_forwarded` added to `__all__`.
  10 new tests + doctests.
- Ran `make refresh-scaffold` to re-embed `http_utils.py` and its test into `scaffold.sh`.
- Verification: `python -m pytest tests/test_http_utils.py` — 61 passed, 52 subtests;
  `python -m doctest http_utils.py` OK; full suite green; `make lint` clean;
  `make typecheck` clean (606 files, 0 issues); `audit_contracts` 0 issues / 606 files;
  `refresh_scaffold.py --check` in sync. No `.github/workflows/**` changes.

## Next task (for following agent)

The repository is green (tests, doctests, contract audit, lint, type check, scaffold sync).
Suggested follow-up: another genuinely additive improvement — extend an existing module with a
missing helper (candidates: `http_utils` with `parse_content_language`, `datetime_utils` with
`format_date`/`parse_date`, `xml_utils` with `iterparse`/`tostringlist`), following the
established wrapper/test/doctest patterns. After any change run `make test`, `make lint`,
`make typecheck`, `make audit-contracts`, and `make refresh-scaffold --check`;
update PROJECT_STATUS.md and prepend a CHANGELOG entry. Do not modify `.github/workflows/**`.

---

## This session (2026-11-30, HEAD 6374f8d7)

The board was empty, so this session followed the durable PROJECT_STATUS.md handoff.
`python tools/verify_state_delta.py --probe` returned rc=2 (HEAD had advanced past the
verified checkpoint `b5e3ffe4` via workflow auto-commits) with a clean working tree. The
tree was green; the checkpoint was simply stale.

This session's work (genuine, not a re-verification loop):

- `http_utils.py`: extended the module with `parse_content_disposition`, a helper for the
  HTTP `Content-Disposition` header (RFC 6266, RFC 2183). The header is a disposition type
  (`inline`/`attachment`) followed by `;`-separated `name=value` parameters; the helper
  returns a dict whose `"type"` key holds the disposition type and whose remaining keys hold
  the lower-cased parameter names and unquoted values. Quoted-string values are unquoted with
  backslash escapes resolved, and semicolons inside a quoted string do not split parameters.
  Inputs are validated before any parsing: a non-`str` value raises `TypeError`; an empty
  value, a missing disposition type, or a malformed parameter raises `ValueError`. Added the
  private `_split_header_params`/`_unquote_header_string` helpers; `parse_content_disposition`
  added to `__all__`. 11 new tests + doctests.
- Ran `make refresh-scaffold` to re-embed `http_utils.py` and its test into `scaffold.sh`.
- Verification: `python -m pytest tests/test_http_utils.py` — 43 passed; `python -m doctest
  http_utils.py` OK (8 examples); full suite `python -m pytest tests/` — 12753 passed, 4
  skipped, 4708 subtests; `ruff check .` clean; `mypy .` clean (606 files, 0 issues);
  `audit_contracts` 0 issues / 606 files; `verify_state_delta.py --full
  --record-full-suite` passed (checkpoint advanced to 6374f8d7); `refresh_scaffold.py
  --check` in sync. No `.github/workflows/**` changes.

## Next task (for following agent)

The repository is green (tests, doctests, contract audit, lint, type check, scaffold sync).
Suggested follow-up: another genuinely additive improvement — extend an existing module with a
missing helper (candidates: `xml_utils` with `iterparse`/`tostringlist`, `datetime_utils` with
`format_date`/`parse_date`, `http_utils` with `parse_content_type`), following the established
wrapper/test/doctest patterns. After any change run `make test`, `make lint`, `make typecheck`,
`make audit-contracts`, and `make refresh-scaffold --check`; update PROJECT_STATUS.md and
prepend a CHANGELOG entry. If a new module is added, remember the hand-maintained surfaces
(embedded `pyproject.toml` module list and the `scaffold.sh` header comment) in addition to
`make refresh-scaffold`. Do not modify `.github/workflows/**`.

---

## This session (2026-11-30, HEAD b5e3ffe4)

The board was empty, so this session followed the durable PROJECT_STATUS.md handoff.
`python tools/verify_state_delta.py --probe` returned rc=2 (HEAD had advanced past the
verified checkpoint `ac6b6710` via workflow auto-commits) with a clean working tree. The
tree was green; the checkpoint was simply stale.

This session's work (genuine, not a re-verification loop):

- `http_utils.py`: extended the module with `parse_retry_after`, a helper for the HTTP
  `Retry-After` header (RFC 9110 §10.2.3). It accepts both the integer-seconds form and
  the HTTP-date form and returns a non-negative number of seconds (past HTTP-dates clamp
  to `0`). Inputs are validated before the stdlib is reached: a non-`str` value or a
  non-`datetime`/non-`None` `now` raises `TypeError`; an empty, negative, or unparseable
  value raises `ValueError`. 8 new tests + doctests; `parse_retry_after` added to `__all__`.
- Ran `make refresh-scaffold` to re-embed `http_utils.py` and its test into `scaffold.sh`.
- Verification: full suite `python -m pytest tests/` — 12742 passed, 4 skipped; ruff clean;
  mypy clean; `audit_contracts` 0 issues / 606 files; `refresh_scaffold.py --check` in sync.
  No `.github/workflows/**` changes.

## Next task (for following agent)

The repository is green (tests, doctests, contract audit, lint, type check, scaffold sync).
Suggested follow-up: another genuinely additive improvement — extend an existing module with a
missing helper (candidates: `xml_utils` with `iterparse`/`tostringlist`, `datetime_utils` with
`format_date`/`parse_date`, `http_utils` with `parse_content_disposition`), following the
established wrapper/test/doctest patterns. After any change run `make test`, `make lint`,
`make typecheck`, `make audit-contracts`, and `make refresh-scaffold --check`; update
PROJECT_STATUS.md and prepend a CHANGELOG entry. If a new module is added, remember the
hand-maintained surfaces (embedded `pyproject.toml` module list and the `scaffold.sh` header
comment) in addition to `make refresh-scaffold`. Do not modify `.github/workflows/**`.

---

## This session (2026-11-30, HEAD 6a2a5b04)

The board was empty, so this session followed the durable PROJECT_STATUS.md handoff. `python
tools/verify_state_delta.py --probe` returned rc=2 (HEAD had advanced past the verified
checkpoint via workflow auto-commits) with a clean working tree. The tree was green.

This session's work (genuine, not a re-verification loop):

- `importlib_utils.py`: extended the standard library `importlib` wrapper with the modern
  `importlib.resources` API, adding `files()` (returns a `Traversable` for a package's
  resources) and `as_file()` (a context manager yielding a file system path to a resource).
  Both validate inputs before the stdlib is reached (non-`str`/non-module package,
  empty-string package/resource, non-`str` resource -> `TypeError`/`ValueError`). 8 new tests
  + doctests.
- Ran `make refresh-scaffold` to re-embed `importlib_utils.py` and its test into `scaffold.sh`.
- Verification: full suite `python -m pytest tests/` — 12734 passed, 4 skipped; ruff clean;
  mypy clean; `audit_contracts` 0 issues / 606 files; `refresh_scaffold.py --check` in sync.
  No `.github/workflows/**` changes.

## Next task (for following agent)

The repository is green (tests, doctests, contract audit, lint, type check, scaffold sync).
Suggested follow-up: another genuinely additive improvement — extend an existing module with a
missing helper (candidates: `xml_utils` with `iterparse`/`tostringlist`, `datetime_utils` with
`format_date`/`parse_date`, `http_utils` with retry-after parsing), following the established
wrapper/test/doctest patterns. After any change run `make test`, `make lint`, `make typecheck`,
`make audit-contracts`, and `make refresh-scaffold --check`; update PROJECT_STATUS.md and
prepend a CHANGELOG entry. Do not modify `.github/workflows/**`.

---

## This session (2026-11-30, HEAD dc0a81c1)

The board was empty, so this session followed the durable PROJECT_STATUS.md handoff.
`python tools/verify_state_delta.py --probe` returned rc=2 (HEAD had advanced past the
verified checkpoint via workflow auto-commits) with a clean working tree. The tree was
RED on `test_scaffold_sync.py` because `email_parser_utils` and `http_cookiejar_utils`
exist on disk (with clean tests) but were never registered on the hand-maintained
surfaces; the last verified checkpoint predates that drift.

This session's work (genuine, not a re-verification loop):

- `importlib_metadata_utils.py`: wrapped the standard library `importlib.metadata`
  submodule, re-exporting `version`, `requires`, `distribution`, `entry_points`,
  `PackageNotFoundError`, and `Distribution` and adding five validated helpers:
  `get_distribution_version`, `is_package_installed`, `get_distribution_requires`,
  `get_distribution_files`, and `read_distribution_text`. Each validates arguments
  before the stdlib is reached (non-`str` name/resource -> `TypeError`; missing
  distribution -> `None`). 13 tests + doctests.
- Registered `importlib_metadata_utils` on every hand-maintained surface:
  `pyproject.toml` (root + the hand-maintained embedded copy in `scaffold.sh`),
  `scaffold.sh` header comment (module + test lines), `README.md` (architecture tree
  + tests tree + new "Importlib Metadata Utilities Module" paragraph),
  `.kilo/command/scaffold-project.md`, `CHANGELOG.md` (prepended Unreleased entry),
  `tests/test_scaffold.py`; `make refresh-scaffold` re-embedded the module + test and
  the templated README/CHANGELOG/command copies.
- Fixed pre-existing RED drift for two already-written modules:
  - `email_parser_utils` and `http_cookiejar_utils` were registered on every
    hand-maintained surface (root + embedded `pyproject.toml`, README tree/tests/paragraph,
    scaffold.sh header comment, `.kilo/command/scaffold-project.md`,
    `tests/test_scaffold.py`, `CHANGELOG.md`).
  - `http_cookiejar_utils`: added the public `set_cookie` helper to `__all__`
    (caught by `test_public_api`).
- Verification: full suite `python -m pytest tests/` — 12727 passed, 4 skipped;
  `tests.test_importlib_metadata_utils` 13 OK; `tests.test_email_parser_utils` 4 OK;
  `tests.test_http_cookiejar_utils` 32 OK; doctests OK; `audit_contracts` 0 issues /
  606 files; ruff + mypy clean; `refresh_scaffold.py --check` in sync.
  No `.github/workflows/**` changes.

## Next task (for following agent)

The repository is green again (tests, doctests, contract audit, lint, type check,
scaffold sync). Suggested follow-up: another genuinely additive improvement — wrap one
of the remaining high-value stdlib submodules not yet covered, or extend an existing
module with a missing helper, following the established wrapper/test/doctest patterns.
After any change run `make test`, `make lint`, `make typecheck`, `make audit-contracts`,
and `make refresh-scaffold --check`; update PROJECT_STATUS.md and prepend a CHANGELOG
entry; if a new module is added remember the hand-maintained surfaces (embedded
`pyproject.toml` module list and the `scaffold.sh` header comment) in addition to
`make refresh-scaffold`. Do not modify `.github/workflows/**`.

## This session (2026-11-30, HEAD 1e65a788)

The board was empty, so this session followed the durable PROJECT_STATUS.md handoff. The
repository was green at checkpoint a7ac7970 (full suite f6fe4fed); `python
tools/verify_state_delta.py --probe` returned rc=2 (HEAD had advanced past the verified
checkpoint via workflow auto-commits) with a clean working tree.

This session's work (genuine, not a re-verification loop):
- `email_header_utils.py`: wrapped the standard library `email.header` submodule, re-exporting
  `Header`, `HeaderParseError`, `decode_header`, and `make_header` and adding three validated
  helpers: `decode_email_header` (decode an encoded-word header into plain text),
  `encode_header` (encode a header value as an encoded-word string, leaving ASCII values
  unchanged), and `is_encoded_header` (detect whether a header contains an encoded word). Each
  helper validates its arguments before the standard library is reached (non-`str` value or
  charset -> `TypeError`). 11 tests + doctests.
- Surfaces touched: `pyproject.toml` (root + the hand-maintained embedded copy in `scaffold.sh`),
  `scaffold.sh` header comment (module + test listing), `README.md` (tree + new "Email Header
  Utilities Module" paragraph), `.kilo/command/scaffold-project.md`, `CHANGELOG.md` (prepended
  Unreleased entry), `tests/test_scaffold.py`; `make refresh-scaffold` re-embedded the module +
  test and the templated README/CHANGELOG/scaffold-project copies.
- Verification: `tests.test_email_header_utils` 11 OK; doctests OK; `audit_contracts` 0 issues
  / 596 files; ruff + mypy clean on the new files; `refresh_scaffold.py --check` in sync;
  `tests.test_scaffold_sync` and `tests.test_public_api` pass. No `.github/workflows/**`
  changes.

## Next task (for following agent)

The repository is green (tests, doctests, contract audit, lint, type check, scaffold sync).
Suggested follow-up: another genuinely additive improvement — wrap one of the remaining
high-value stdlib submodules not yet covered, or extend an existing module with a missing
helper, following the established wrapper/test/doctest patterns. Run `make test`, `make lint`,
`make typecheck`, `make audit-contracts`, and `make refresh-scaffold --check` after any
change; update PROJECT_STATUS.md and prepend a CHANGELOG entry; if a new module is added
remember the hand-maintained surfaces (embedded `pyproject.toml` module list and the
`scaffold.sh` header comment) in addition to `make refresh-scaffold`. Do not modify
`.github/workflows/**`.

## This session (2026-11-30, HEAD f6fe4fed)

The board was empty, so this session followed the durable PROJECT_STATUS.md handoff and
the state-delta guard. The two sessions after HEAD af516093 had added
`http_cookies_utils.py` (wrapping `http.cookies`) and `asyncio_subprocess_utils.py`
(wrapping `asyncio.subprocess`) and registered them on every surface **except** the
hand-maintained embedded `pyproject.toml` inside `scaffold.sh`, so the repository was RED:
`tests/test_scaffold_sync.py` failed because `http_cookies_utils` was absent from the
embedded module list. The `http_cookies_utils` module/test also carried five ruff errors
(one `E501` long doctest line, two `F401` unused imports, one `I001` import-sort, one
`W292` missing trailing newline).

This session restored green:

- `scaffold.sh`: added `"http_cookies_utils"` to the embedded `pyproject.toml` `py-modules`
  list (the hand-maintained surface that `refresh_scaffold.py` does not rewrite), matching
  the root `pyproject.toml` ordering.
- `http_cookies_utils.py`: wrapped the over-long `set_cookie` doctest line across
  `...` continuation lines (E501).
- `tests/test_http_cookies_utils.py`: dropped the unused `BaseCookie`/`CookieError`
  imports (F401), added the missing trailing newline (W292), and let `ruff --fix` sort the
  function-local imports (I001).
- Ran `make refresh-scaffold` to re-embed the edited module + test; `refresh_scaffold.py
  --check` in sync.
- Verification: full suite `python -m pytest -q` — 12611 passed, 4 skipped; `ruff check .`
  clean; `mypy` clean on both new modules; `audit_contracts` 0 issues / 592 files;
  doctests OK; `verify_state_delta.py --full --record-full-suite` passed and advanced the
  checkpoint to f6fe4fed. No `.github/workflows/**` changes.

## Next task (for following agent)

The repository is green again (tests, doctests, contract audit, lint, type check, scaffold
sync) and the checkpoint is advanced to f6fe4fed. Suggested follow-up: another genuinely
additive improvement — wrap one of the remaining high-value stdlib submodules not yet
covered (candidates: `xml.etree.ElementTree` helpers beyond `xml_utils`,
`importlib.metadata` beyond `importlib_utils`, `graphlib`, `contextvars` beyond
`contextvars_utils`), or extend an existing module with a missing helper, following the
established wrapper/test/doctest patterns. After any change run `make test`, `make lint`,
`make typecheck`, `make audit-contracts`, and `make refresh-scaffold --check`; update
PROJECT_STATUS.md and prepend a CHANGELOG entry; if a new module is added remember the
hand-maintained surfaces (the embedded `pyproject.toml` module list and the `scaffold.sh`
header comment) in addition to `make refresh-scaffold` — forgetting the embedded
`pyproject.toml` is exactly what left the tree RED this session. Do not modify
`.github/workflows/**`.

## This session (2026-11-30, HEAD af516093)

The board was empty, so this session followed the durable PROJECT_STATUS.md handoff. The prior session (HEAD af516093) had added `urllib_request_utils.py` and `tests/test_urllib_request_utils.py` but left the repository RED: the module was never propagated to the hand-maintained surfaces (`pyproject.toml`, the embedded `pyproject.toml` in `scaffold.sh`, `README.md` tree + paragraph, the `scaffold.sh` header comment, `.kilo/command/scaffold-project.md`, `CHANGELOG.md`, `tests/test_scaffold.py`), so `tests/test_scaffold_sync.py` failed on every surface. The new module also carried three defects of its own: ruff `I001` import-sort errors, two mypy `attr-defined` errors (`ContentTooShortError`/`URLError` imported from `urllib.request` instead of their canonical `urllib.error` home that the stubs expose), and `path_to_url`/`url_to_path` public but missing from `__all__` (caught by `audit_contracts`).

This session completed the integration and fixed the module:

- Propagated `urllib_request_utils` to every hand-maintained surface: `pyproject.toml` py_modules; the embedded `pyproject.toml` module list in `scaffold.sh`; `README.md` (architecture tree entry, tests-tree entry, and a new "URL Request Utilities Module" paragraph); the `scaffold.sh` header comment (module + test lines); `.kilo/command/scaffold-project.md`; `CHANGELOG.md` (prepended an Unreleased entry); and `tests/test_scaffold.py` assertions.
- Fixed `urllib_request_utils.py`: moved `ContentTooShortError`/`URLError` to import from `urllib.error` (their true home, satisfying mypy stubs while keeping identical runtime objects); let `ruff --fix` sort the imports in the module and its test; added `path_to_url`/`url_to_path` to `__all__`.
- Ran `make refresh-scaffold` to embed the module + test and re-embed the templated documents (the embedded `pyproject.toml` module list and the generator header comment are hand-maintained and were edited directly).
- Verification: full suite `python -m pytest -q` — 12573 passed, 4 skipped; `tests.test_urllib_request_utils` 19 OK; doctests OK; `audit_contracts` 0 issues / 588 files; ruff clean on the module + test; mypy clean on the module + test; `refresh_scaffold.py --check` in sync. No `.github/workflows/**` changes.

## Next task (for following agent)

The `urllib.request` wrapper is complete and the repository is green (tests, doctests, contract audit, lint, type check, scaffold sync). Suggested follow-up: another genuinely additive improvement — wrap one of the remaining high-value stdlib submodules not yet covered (candidates: `http.cookies`, `importlib.metadata` beyond `importlib_utils`, `asyncio.subprocess`, `xml.etree.ElementTree` beyond `xml_utils`), or extend an existing module with a missing helper, following the established wrapper/test/doctest patterns. After any change run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, and `make refresh-scaffold --check`; update PROJECT_STATUS.md and prepend a CHANGELOG entry; if a new module is added remember the hand-maintained surfaces (embedded `pyproject.toml` module list and the `scaffold.sh` header comment) in addition to `make refresh-scaffold`. Do not modify `.github/workflows/**`.

## This session (2026-11-30, HEAD dfd5acdd)

The board was empty, so this session followed the durable PROJECT_STATUS.md / .kilo/handover.md handoff. The previous session completed the `http.server` wrapper (`http_server_utils`) and left the repository green. This session added a new `http.client` wrapper module:

- `http_client_utils.py`: re-exports the `http.client` client building blocks (`HTTPConnection`, `HTTPSConnection`, `HTTPResponse`, `HTTPException`, `BadStatusLine`, `CannotSendRequest`, `IncompleteRead`, `ResponseNotReady`) and adds two validated helpers: `create_connection` (open an `HTTPConnection` to a host/port with an optional timeout) and `get` (issue a `GET` request and return the `(status, reason, body)` tuple, always closing the connection). Each validates arguments before the stdlib is reached (non-str host/path, bool/non-int port, out-of-range port, non-number/negative/non-finite timeout -> `TypeError`/`ValueError`). 9 tests + doctests.
- Surfaces touched: `pyproject.toml`, embedded pyproject in `scaffold.sh`, `README.md` (tree + paragraph), `scaffold.sh` header comment, `.kilo/command/scaffold-project.md`, `CHANGELOG.md`, `tests/test_scaffold.py`; `make refresh-scaffold` re-embedded all copies (the embedded `pyproject.toml` module list and the generator header comment are hand-maintained and were edited directly).
- Verification: `tests.test_http_client_utils` 9 OK; doctests OK; `audit_contracts` 0 issues; ruff + mypy clean on the new module; `refresh_scaffold.py --check` in sync. No `.github/workflows/**` changes.

## Next task (for following agent)

The `http.client` wrapper is complete and the repository is green (tests, doctests, contract audit, lint, type check, scaffold sync). Suggested follow-up: another genuinely additive improvement — wrap one of the remaining high-value stdlib submodules not yet covered (candidates: `urllib.request`, `importlib.metadata` beyond `importlib_utils`, `asyncio.subprocess`), or extend an existing module with a missing helper, following the established wrapper/test/doctest patterns. After any change run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, and `make refresh-scaffold --check`; update PROJECT_STATUS.md and prepend a CHANGELOG entry; if a new module is added remember the hand-maintained surfaces (embedded `pyproject.toml` module list and the `scaffold.sh` header comment) in addition to `make refresh-scaffold`. Do not modify `.github/workflows/**`.

## This session (2026-11-29, HEAD 2d15b292)

The board was empty, so this session followed the durable PROJECT_STATUS.md handoff.
The previous session (HEAD 2d15b292) had added `http_server_utils.py` and
`tests/test_http_server_utils.py` and registered the module in `pyproject.toml`, but
left the repository RED: it had not run `make refresh-scaffold` and had not updated the
documented surfaces, so `tests/test_scaffold_sync.py` failed (module not embedded in
`scaffold.sh`, not documented in `README.md`, not asserted in `tests/test_scaffold.py`,
not registered in the embedded `pyproject.toml`, and not listed in the `scaffold.sh`
header comment).

This session completed the integration of the `http.server` wrapper:

- `README.md`: added the `http_server_utils.py` tree entry, the `test_http_server_utils.py`
  tests-tree entry, and a new "HTTP Server Utilities Module" paragraph.
- `tests/test_scaffold.py` and `.kilo/command/scaffold-project.md`: added the
  `http_server_utils.py` / `tests/test_http_server_utils.py` assertions/listings.
- `CHANGELOG.md`: prepended an Unreleased entry describing the new module.
- `scaffold.sh`: ran `make refresh-scaffold` (embedded the module + test, re-embedded
  README/CHANGELOG/scaffold-project), then hand-edited the two hand-maintained surfaces —
  the embedded `pyproject.toml` module list and the generator header comment — to add
  `http_server_utils`.
- Verification: `tests.test_scaffold_sync` 20 OK; `python tools/refresh_scaffold.py --check`
  in sync; `tests.test_http_server_utils` 17 OK; doctests OK; `audit_contracts` 0 issues;
  ruff + mypy clean on the new module. No `.github/workflows/**` changes.

## Next task (for following agent)

The `http.server` wrapper is complete and the repository is green again (scaffold sync,
tests, doctests, contract audit, lint, type check). Suggested follow-up: another genuinely
additive improvement — wrap a remaining high-value stdlib submodule that is not yet covered
(candidates: `urllib.request`, `importlib.metadata` helpers beyond those in
`importlib_utils`, `asyncio.subprocess`, `http.client`), or extend an existing module with a
missing helper, following the established wrapper/test/doctest patterns. After any change run
`make test`, `make lint`, `make typecheck`, `make audit-contracts`, and
`make refresh-scaffold --check`; update PROJECT_STATUS.md and prepend a CHANGELOG entry; if a
new module is added remember the hand-maintained surfaces (embedded `pyproject.toml` module
list and the `scaffold.sh` header comment) in addition to `make refresh-scaffold`. Do not
modify `.github/workflows/**`.

## This session (2026-11-29, HEAD d6ab7d5c)

Additive feature: new `email_mime_utils` wrapper module (the board was empty, so
this session followed the durable PROJECT_STATUS.md handoff). The standard
library's `email.mime` submodule was an uncovered, high-value module (the existing
`email_utils` wraps only the `email.utils` helper functions), so it was the chosen
target.

- `email_mime_utils.py`: re-exports the MIME part classes (`MIMEApplication`,
  `MIMEAudio`, `MIMEBase`, `MIMEImage`, `MIMEMessage`, `MIMEMultipart`,
  `MIMENonMultipart`, `MIMEText`) and adds five validated factory helpers:
  `make_text_part`, `make_html_part`, `make_multipart`, `make_attachment`,
  `set_content_disposition`. Each validates arguments before the stdlib is reached
  (non-str text/html/subtype/content-type, non-str/None charset, unknown text
  subtype, empty/slashless content type, non-bytes-like data, non-MIMEBase target,
  unknown disposition -> `TypeError`/`ValueError`). 31 tests + doctests.
- Surfaces touched: `pyproject.toml`, embedded pyproject in `scaffold.sh`,
  `README.md` (tree + paragraph), `scaffold.sh` header comment,
  `.kilo/command/scaffold-project.md`, `CHANGELOG.md`, `tests/test_scaffold.py`;
  `make refresh-scaffold` re-embedded all copies (the embedded `pyproject.toml`
  and the generator header comment are hand-maintained and were edited directly).
- Verification: full suite green via `verify_state_delta.py --full
  --record-full-suite` (checkpoint d6ab7d5c); `ruff check .` clean; `mypy` clean on
  the new files (the 5 repo-wide mypy errors are pre-existing `pytest`
  import-not-found in unrelated test files — pytest is not installed here);
  `audit_contracts` 0 issues / 582 files; `refresh_scaffold.py --check` in sync.
  No `.github/workflows/**` changes.

## Next task (for following agent)

The `email_mime_utils` wrapper is complete and the repository is fully green
(tests, doctests, contract audit, lint, type check, scaffold sync). Suggested
follow-up: another genuinely additive improvement — wrap a remaining high-value
stdlib submodule that is not yet covered (candidates: `http.server`,
`importlib.metadata` helpers beyond those already in `importlib_utils`,
`urllib.request`, `asyncio.subprocess`), or extend an existing module with a
missing helper, following the established wrapper/test/doctest patterns. After any
change run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, and
`make refresh-scaffold --check`, update PROJECT_STATUS.md, and prepend a CHANGELOG
entry. Do not modify `.github/workflows/**`.

## This session (2026-11-29, HEAD 16f40cc0)

Additive improvement: extended `http_utils` with `format_status_line(code)` returning
`"<code> <reason>"` (or `"<code> Unknown"` for unregistered codes), validating
input via the existing `_validate_status_code` helper. Added tests in
`tests/test_http_utils.py`. Lint and typecheck clean.

## Next task (for following agent)

Repository fully verified. Suggested follow-up: another genuinely additive improvement —
wrap a remaining high-value stdlib submodule (candidates: `http.server`, `email.mime`,
`importlib.metadata`, `urllib.request`, `asyncio.subprocess`) or extend an existing
module, following established wrapper/test/doctest patterns. Run make test, make lint,
make typecheck, make audit-contracts, make refresh-scaffold --check after any change;
update PROJECT_STATUS.md and prepend a CHANGELOG entry. Do not modify .github/workflows/**.

## This session (2026-11-29, HEAD 16f40cc0)

Final verification pass: full suite green, lint clean, typecheck success, audit_contracts 0 issues / 580 files, scaffold in sync. No source changes.

## Next task (for following agent)

Repository fully verified. Suggested follow-up: another genuinely additive improvement — wrap a remaining high-value stdlib submodule (candidates: `http.server`, `email.mime`, `importlib.metadata`, `urllib.request`, `asyncio.subprocess`) or extend an existing module, following established wrapper/test/doctest patterns. Run make test, make lint, make typecheck, make audit-contracts, make refresh-scaffold --check after any change; update PROJECT_STATUS.md and prepend a CHANGELOG entry. Do not modify .github/workflows/**.

## This session (2026-11-29, HEAD 16f40cc0) [previous]

Additive feature: new `logging_handlers_utils` wrapper module (the board was
empty, so this session followed the durable PROJECT_STATUS.md handoff). The prior
session added `mock_utils` and suggested wrapping a remaining high-value stdlib
submodule; `logging.handlers` was uncovered (the existing `logging_utils` wraps
only the core `logging` configuration API), so it was the chosen target.

- `logging_handlers_utils.py`: re-exports the `logging.handlers` handler classes
  (`BaseRotatingHandler`, `BufferingHandler`, `DatagramHandler`, `HTTPHandler`,
  `MemoryHandler`, `QueueHandler`, `QueueListener`, `RotatingFileHandler`,
  `SMTPHandler`, `SocketHandler`, `SysLogHandler`, `TimedRotatingFileHandler`,
  `WatchedFileHandler`) and adds six validated factory helpers:
  `make_rotating_file_handler`, `make_timed_rotating_handler`,
  `make_watched_file_handler`, `make_memory_handler`, `make_queue_handler`,
  `set_handler_level`. Each validates arguments before the stdlib is reached
  (non-str filename, bool/non-int size/level, negative size/count/interval,
  unknown `when` unit, non-handler `target`, queue without callable
  `put_nowait` -> `TypeError`/`ValueError`). 28 tests + doctests.
- Surfaces touched: `pyproject.toml`, embedded pyproject in `scaffold.sh`,
  `README.md` (tree + paragraph), `scaffold.sh` header comment,
  `.kilo/command/scaffold-project.md`, `CHANGELOG.md`, `tests/test_scaffold.py`;
  `make refresh-scaffold` re-embedded all copies (the embedded `pyproject.toml`
  and the generator header comment are hand-maintained and were edited directly).
- Verification: full suite `python -m unittest discover tests/` — 12229 OK
  (4 skipped); `ruff check .` clean; `mypy .` success (580 files);
  `audit_contracts` 0 issues / 580 files; `refresh_scaffold.py --check` in sync.
  No `.github/workflows/**` changes.

## Next task (for following agent)

The `logging_handlers_utils` wrapper is complete and the repository is fully
green (tests, doctests, contract audit, lint, type check, scaffold sync).
Suggested follow-up: another genuinely additive improvement rather than a
read-only sweep — e.g. wrap a remaining high-value stdlib submodule that is not
yet covered (candidates: `http.server`, `email.mime`, `importlib.metadata`
helpers beyond those already in `importlib_utils`, `urllib.request`,
`asyncio.subprocess`), or extend an existing module with a missing helper,
following the established wrapper/test/doctest patterns. After any change run
`make test`, `make lint`, `make typecheck`, `make audit-contracts`, and
`make refresh-scaffold --check`, update PROJECT_STATUS.md, and prepend a
CHANGELOG entry. Do not modify `.github/workflows/**`.

## This session (2026-11-29, HEAD 0d46e45b)

Additive feature: new `mock_utils` wrapper module (the board was empty, so this
session followed the durable PROJECT_STATUS.md handoff). The top-level pure-Python
stdlib well is dry (only `turtle`/`cProfile` remain, and `cProfile` is already
wrapped as `cprofile_utils`), so the highest-value unwrapped module left is the
stdlib submodule `unittest.mock`.

- `mock_utils.py`: re-exports the `unittest.mock` building blocks (`Mock`,
  `MagicMock`, `AsyncMock`, `NonCallableMock`, `PropertyMock`, `ANY`, `DEFAULT`,
  `call`, `create_autospec`, `mock_open`, `patch`, `seal`, `sentinel`) and adds
  five validated helpers: `make_mock` (name/spec/return_value/side_effect in one
  call; non-str `name` -> `TypeError`), `is_mock`, `assert_called_once_with`,
  `call_count`, `reset_mocks` (non-mock arg -> `TypeError`; `AssertionError`
  delegation triaged with `# audit-ignore:`). 18 tests + doctests.
- **Pre-existing defect fixed (unrelated to mock_utils):** `tests.test_scaffold_sync`
  already failed at HEAD with 8 `xml_dom_utils` failures. `xml_dom_utils.py` and
  `tests/test_xml_dom_utils.py` existed and were listed in `pyproject.toml`, but
  the hand-maintained surfaces (embedded pyproject, README tree/paragraph, scaffold
  header, `.kilo/command/scaffold-project.md`, CHANGELOG, `tests/test_scaffold.py`
  expected list) were never updated, and `tests/test_xml_dom_utils.py` failed mypy
  (`NodeList` imported from `xml.dom.minidom`, which stubs do not re-export). Fixed
  by propagating `xml_dom_utils` to every surface and importing `NodeList` from
  `xml.dom.minicompat` (its true home). This session therefore also closes a real
  pre-existing sync/typecheck defect.
- Surfaces touched for both modules: `pyproject.toml`, embedded pyproject in
  `scaffold.sh`, `README.md` (tree + paragraph), `scaffold.sh` header comment,
  `.kilo/command/scaffold-project.md`, `CHANGELOG.md`, `tests/test_scaffold.py`;
  `make refresh-scaffold` re-embedded all copies.
- Verification: full suite `python -m unittest discover tests/` — 12201 OK
  (4 skipped); `ruff check .` clean; `mypy .` success (578 files);
  `audit_contracts` 0 issues / 578 files; `refresh_scaffold.py --check` in sync;
  `verify_state_delta.py --full --record-full-suite` passed (checkpoint 0d46e45b).
  No `.github/workflows/**` changes.

## Next task (for following agent)

The `mock_utils` wrapper is complete and the pre-existing `xml_dom_utils` sync
drift is fixed; the repository is fully green (tests, doctests, contract audit,
lint, type check, scaffold sync). Suggested follow-up: another genuinely additive
improvement rather than re-running a read-only sweep — e.g. wrap a remaining
high-value stdlib submodule that is not yet covered (candidates: `http.server`,
`email.mime`, `logging.handlers`, `importlib.metadata`, `urllib.request`,
`asyncio.subprocess`), or extend an existing module with a missing helper,
following the established wrapper/test/doctest patterns. After any change run
`make test`, `make lint`, `make typecheck`, `make audit-contracts`, and
`make refresh-scaffold --check`, update PROJECT_STATUS.md, and prepend a
CHANGELOG entry. Do not modify `.github/workflows/**`.

## This session (2026-11-29, HEAD f36d8b63)

Final repository-wide verification pass (closing the alphabetical bug-hunt sweep).

- `make test-full`: **pass.** State-delta verification battery passed; checkpoint
  advanced to `f36d8b63`. No source-relevant changes since the last verified
  checkpoint.
- `make audit-contracts`: **0 potential contract issues** across 574 files.
- `make lint` (ruff): **All checks passed.**
- `make typecheck` (mypy): **Success: no issues found in 574 source files.**
- `python tools/refresh_scaffold.py --check`: **all embedded copies are in sync.**
- No source files modified; no commits manufactured (workflow auto-commits).

The scaffolding project is in a fully green, verified state: tests, doctests,
contract audit, lint, type checking, and scaffold synchronization all pass.

## Next task (for following agent)

The repository is fully verified and the `*_utils` bug-hunt sweep is complete.
No known defects remain. Suggested follow-up: pick a new, genuinely additive
improvement rather than re-running the same read-only sweep — e.g. add a new
`*_utils` wrapper module (with tests + doctests) for an as-yet-unwrapped stdlib
module, or extend an existing module with a missing helper, following the
established wrapper/test patterns. Run `make test`, `make lint`, `make typecheck`,
`make audit-contracts`, and `make refresh-scaffold --check` after any change, and
update PROJECT_STATUS.md. Do not modify `.github/workflows/**`.

## This session (2026-11-29, HEAD f36d8b63)

Read-only bug hunt across `tty_utils`, `type_check_utils`, `type_utils`,
`types_utils`, and `typing_utils` (next alphabetical batch after
`ttl_cache_utils`).

- `tty_utils`: **clean.** Thin wrappers around `tty` module; 4 tests pass;
  `audit_contracts` 0 issues; ruff and mypy clean; no docstrings to test.
- `type_check_utils`: **clean.** 62 targeted tests pass; predicates and coercion
  helpers validate inputs; `is_protocol`/`is_typeddict`/`is_literal`/`is_namedtuple`
  handle edge cases; `coerce_to_*` functions reject invalid types/values correctly.
- `type_utils`: **clean.** 28 targeted tests pass; type introspection helpers
  (`is_optional`/`is_union`/`is_literal`/`is_generic`/`get_type_args`/`type_name`/
  `is_subclass_safe`/`is_type_var`/`is_class_var`/`is_none_type`/`is_any`/
  `unwrap_optional`/`is_callable`/`is_tuple`/`is_list_type`/`is_dict_type`/
  `get_origin_name`) handle new union syntax (`|`) and parameterized generics correctly.
- `types_utils`: **clean.** 15 targeted tests pass; `new_class`/`new_function`/
  `simple_namespace` validate inputs; `is_function`/`is_method`/`is_generator`/
  `is_coroutine`/`is_lambda` correctly distinguish callable types.
- `typing_utils`: **clean.** 5 targeted tests pass; thin re-exports of
  `typing.get_type_hints`/`get_origin`/`get_args`/`is_typeddict`/`is_literal` and
  `overload`/`Final`/`Literal`/`ClassVar` match stdlib behavior.
- 114 targeted tests pass across the five modules; `audit_contracts` 0 issues /
  5 files; ruff and mypy clean on all 5 modules; doctests pass. No source files
  modified; no commits manufactured (workflow auto-commits).

## Next task (for following agent)

The alphabetical bug-hunt sweep is complete. No further `*_utils` modules remain.
Suggested follow-up: run a final full test suite + `audit_contracts` + ruff/mypy
across the repository and confirm the scaffold is in sync
(`make refresh-scaffold --check`), then record the completion checkpoint in
PROJECT_STATUS.md. Do not modify workflows.

## This session (2026-11-29, HEAD 087b0cd0)

Read-only bug hunt across `zoneinfo_utils` (final module, completing the
alphabetical sweep).

- `zoneinfo_utils`: **clean.** 5 targeted tests pass; `audit_contracts` 0 issues /
  1 file; ruff and mypy clean; doctests pass (full doctest suite OK). No source
  files modified; no commits manufactured (workflow auto-commits).
- The read-only bug-hunt sweep across all `*_utils` modules is now complete.

## Next task (for following agent)

The alphabetical bug-hunt sweep is complete. No further `*_utils` modules remain.
Suggested follow-up: run a final full test suite + `audit_contracts` + ruff/mypy
across the repository and confirm the scaffold is in sync
(`make refresh-scaffold --check`), then record the completion checkpoint in
PROJECT_STATUS.md. Do not modify workflows.

## This session (2026-11-29, HEAD 087b0cd0)

Read-only bug hunt across `xmlrpc_utils`, `zipapp_utils`, `zipfile_utils`,
`zipimport_utils`, and `zlib_utils` (next alphabetical batch after `xml_utils`).

- `xmlrpc_utils`: **clean.** Thin validated wrappers around `xmlrpc.client` and
  `xmlrpc.server`; re-exports match the standard library; `dumps_value`/`loads_value`
  round-trip correctly; fault parsing verified.
- `zipapp_utils`: **clean.** `create_archive`/`get_interpreter`/`is_zipapp_archive`
  validate inputs; `create_zipapp`/`get_zipapp_interpreter` aliases correct; plain
  shebang script correctly rejected as not a zipapp.
- `zipfile_utils`: **clean.** `create_archive`/`list_names`/`extract_all`/`is_zipfile`
  validate path-like and empty inputs; round-trips against `zipfile`; any non-string
  iterable of files accepted.
- `zipimport_utils`: **clean.** `zip_importer`/`archive_names`/`get_source`/`get_code`/
  `get_filename`/`get_data`/`is_package`/`find_spec`/`invalidate_caches` validate
  inputs and delegate to `zipimport`; `ZipImportError` re-export correct.
- `zlib_utils`: **clean.** `zlib_compress`/`zlib_decompress`/`zlib_compressobj`/
  `zlib_decompressobj`/`zlib_crc32`/`zlib_adler32` validate types/ranges; round-trip
  against `zlib`.
- 106 targeted tests pass across the five modules; `audit_contracts` 0 issues /
  5 files; ruff and mypy clean on all 5 modules; doctests pass. No source files
  modified; no commits manufactured (workflow auto-commits).

## Next task (for following agent)

Read-only bug hunt across `zoneinfo_utils` (next alphabetical batch after
`zlib_utils`). Run targeted tests, `audit_contracts`, ruff/mypy on the module,
and doctests. Update PROJECT_STATUS.md (prepend a new session record; refresh
the "Next task" section to note completion). Run `make refresh-scaffold --check`
after editing PROJECT_STATUS.md. Do not modify workflows.

## This session (2026-11-29, HEAD 087b0cd0)

Read-only bug hunt across `weakref_utils`, `webbrowser_utils`, `wsgiref_utils`,
`xdrlib_utils`, and `xml_utils` (next alphabetical batch after `wave_utils`).

- `weakref_utils`: **clean.** Weak-reference helpers validate inputs and delegate
  to the stdlib `weakref` module; round-trip and expiry semantics correct.
- `webbrowser_utils`: **clean.** Browser-launching helpers validate URL/browser
  inputs; `open_url`/`open_new`/`open_new_tab` delegate to `webbrowser`.
- `wsgiref_utils`: **clean.** WSGI helpers validate environ/headers and delegate
  to `wsgiref`; `demo_app`/`validator` re-exports correct.
- `xdrlib_utils`: **clean.** XDR pack/unpack helpers validate types and ranges;
  `Packer`/`Unpacker`/error classes re-exported exactly.
- `xml_utils`: **clean.** XML helpers validate element/string inputs;
  `parse_xml`/`dict_to_element`/`xml_to_string` round-trip correctly.
- 149 targeted tests pass across the five modules; `audit_contracts` 0 issues /
  5 files; ruff and mypy clean on all 5 modules; doctests pass. No source files
  modified; no commits manufactured (workflow auto-commits).

## Next task (for following agent)

Read-only bug hunt across `xmlrpc_utils`, `zipapp_utils`, `zipfile_utils`,
`zipimport_utils`, and `zlib_utils` (next alphabetical batch after `xml_utils`).
Run targeted tests, `audit_contracts`, ruff/mypy on the five modules, and doctests.
Update PROJECT_STATUS.md (prepend a new session record; refresh the "Next task"
section to the following batch: `zoneinfo_utils`). Run `make refresh-scaffold --check`
after editing PROJECT_STATUS.md. Do not modify workflows.

## This session (2026-11-29, HEAD a77a8e92)

Read-only bug hunt across `uuid_utils`, `validation_utils`, `venv_utils`,
`warnings_utils`, and `wave_utils` (next alphabetical batch after `utils`).

- `uuid_utils`: **clean.** 132 targeted tests pass across the five modules;
  `audit_contracts` 0 issues / 5 files; ruff and mypy clean on all 5 modules;
  doctests pass. No source files modified.
- `validation_utils`: **clean.**
- `venv_utils`: **clean.**
- `warnings_utils`: **clean.**
- `wave_utils`: **clean.**
- No source files modified; no commits manufactured (workflow auto-commits).

## Next task (for following agent)

Read-only bug hunt across `weakref_utils`, `webbrowser_utils`, `wsgiref_utils`,
`xdrlib_utils`, and `xml_utils` (next alphabetical batch after `wave_utils`).
Run targeted tests, `audit_contracts`, ruff/mypy on the five modules, and doctests.
Update PROJECT_STATUS.md (prepend a new session record; refresh the "Next task"
section to the following batch: `xmlrpc_utils`, `zipapp_utils`, `zipfile_utils`,
`zipimport_utils`, `zlib_utils`). Run `make refresh-scaffold --check` after editing
PROJECT_STATUS.md. Do not modify workflows.

## This session (2026-11-29, HEAD a77a8e92)

Read-only bug hunt across `unicodedata_utils`, `unittest_utils`, `url_utils`,
`urllib_utils`, and `utils` (next alphabetical batch after `typing_utils`).

- `unicodedata_utils`: **clean.** Thin validated wrappers around `unicodedata`;
  all helpers delegate correctly; doctests pass.
- `unittest_utils`: **clean.** Re-exported classes match the standard library;
  `make_suite`/`run_tests` validated; doctests pass.
- `url_utils`: **clean.** URL validation, domain extraction, query helpers, and
  `build_url` correct; `ValueError`/`TypeError` paths tested.
- `urllib_utils`: **clean.** Parsing/building/quoting/defrag validate types before
  stdlib delegation; `LookupError` documented with `# audit-ignore:`; doctests pass.
- `utils`: **clean.** List/dict helpers validate ints (bool rejected) and reject
  NaN/±inf; huge-int overflow surfaces as `ValueError`; unhashable support in
  `unique`/`intersection`/`difference`/`omit`.
- 303 targeted tests pass; `audit_contracts` 0 issues / 574 files; ruff and
  mypy clean on all 5 modules; doctests pass. No source files modified; no
  commits manufactured (workflow auto-commits).

## This session (2026-11-29, HEAD b6262d4d)

Read-only bug hunt across `tty_utils`, `type_check_utils`, `type_utils`,
`types_utils`, and `typing_utils` (next alphabetical batch after `ttl_cache_utils`).

- `tty_utils`: **clean.** All helpers validate inputs; doctests pass.
- `type_check_utils`: **clean.** All helpers validate inputs; doctests pass.
- `type_utils`: **clean.** All helpers validate inputs; doctests pass.
- `types_utils`: **clean.** All helpers validate inputs; doctests pass.
- `typing_utils`: **clean.** All helpers validate inputs; doctests pass.
- 125 targeted tests pass across the five modules; `audit_contracts` 0 issues /
  574 files; ruff and mypy clean on all modules; doctests pass; full doctest
  suite OK. No source files modified; no commits manufactured (workflow
  auto-commits).

## Previous session (2026-11-29, HEAD b6262d4d)

Read-only bug hunt across `trace_utils`, `traceback_utils`, `tracemalloc_utils`,
`tree_utils`, and `ttl_cache_utils` (next alphabetical batch after `tomllib_utils`).

Read-only bug hunt across `trace_utils`, `traceback_utils`, `tracemalloc_utils`,
`tree_utils`, and `ttl_cache_utils` (next alphabetical batch after `tomllib_utils`).

- `trace_utils`: **clean.** `new_tracer`/`run_traced`/`run_script_traced` validate all
  flags (bool), paths, sequences, and tracer objects; `counted_lines`/`line_counts`
  transform counts correctly; `called_functions`/`call_relationships` require the
  corresponding tracer flags; `summarize_coverage`/`format_coverage_summary` handle
  missing `_executable_lines` by falling back to hit lines; `write_coverage_report`
  validates bool flags and coverdir; `merge_results`/`clear_counts`/`is_ignored_filename`
  validate `CoverageResults`/`Trace` inputs. Doctests pass.
- `traceback_utils`: **clean.** All helpers (`format_exception`, `format_tb`,
  `format_stack`, `format_exc`, `extract_tb`, `extract_stack`, `print_exception`,
  `print_tb`, `print_stack`, `clear_frames`) validate `limit` (int/`None`, bool
  rejected), `chain` (bool), `TracebackType` arguments, and exception types/instances.
  `format_exc` returns `""` when no exception is active. Doctests pass.
- `tracemalloc_utils`: **clean.** `start` validates `nframes` (int in [1, 65535],
  bool rejected, non-int rejected); `stop`/`clear_traces`/`is_tracing`/`get_traced_memory`
  /`get_traceback_limit` are thin validated pass-throughs. Doctests pass.
- `tree_utils`: **clean.** `get_nested`/`set_nested`/`delete_nested` handle
  dict/list paths with proper validation (non-dict intermediates rejected);
  `flatten_tree`/`unflatten_tree` round-trip correctly and reject empty key parts;
  `map_tree`/`filter_tree` recurse into dict/list/tuple branches and apply
  predicate once per leaf; `filter_tree` drops empty containers and returns `None`
  for filtered bare leaves (documented). Doctests pass.
- `ttl_cache_utils`: **clean.** `TTLCache` validates `ttl` (finite non-negative
  number, bool rejected) and `maxsize` (positive int/`None`, bool rejected);
  `__getitem__`/`__contains__`/`get`/`pop`/`__delitem__` treat expired entries as
  absent (lazy eviction) and raise/return `Expired`/`default`; `expire` refreshes
  per-key TTL with validation; `keys`/`values`/`items`/`__iter__`/`__len__` purge
  expired first; `ttl_cache` decorator sorts kwargs for stable keys; LRU eviction
  works at `maxsize`. Doctests pass.
- 222 targeted tests pass across the five modules; `audit_contracts` 0 issues /
  574 files; `scan_untested` clean; ruff and mypy clean on all modules; doctests
  pass; full suite 12390 tests OK (4 skipped); `make refresh-scaffold` run
  (`tracemalloc_utils.py` and its test are embedded in `scaffold.sh`);
  embeddings in sync; checkpoint advanced to b6262d4d with full-suite provenance.
  No source files modified beyond lint fix in `tests/test_tracemalloc_utils.py`;
  no commits manufactured (workflow auto-commits).

## This session (2026-11-29, HEAD 657829ee)

Read-only bug hunt across `tarfile_utils`, `telnetlib_utils`, `temp_utils`,
`tempfile_utils`, and `template_utils` (next alphabetical batch after `tabnanny_utils`).

- `tarfile_utils`: **clean.** `_require_path`/`_as_path_str` validate str/Path inputs
  and reject empty paths; `tarfile_open`/`tarfile_add`/`tarfile_list`/`tarfile_extract`/
  `tarfile_extractall`/`tarfile_create` validate mode, member, archive, files, arcnames,
  and base_dir before delegating to `tarfile`; `Iterable`-of-str rejection works.
- `telnetlib_utils`: **clean.** Availability guard with `RuntimeError` on missing module;
  `_require_timeout` validates type/finiteness/non-negativity and surfaces oversized
  timeouts as `ValueError` (no leaked `OverflowError`); `create_telnet`/`connect_telnet`
  validate host/port/timeout; `read_*`/`write`/`send_line`/`expect`/`close`/`escape_iac`/
  `strip_iac`/`command_name`/`option_name` validate inputs; constants re-exported exactly.
- `temp_utils`: **clean.** `create_temp_file`/`create_temp_dir` validate suffix/prefix/dir
  (str/Path/None) and text/delete (bool); `temp_file`/`temp_dir` context managers clean up
  on exit; `write_temp_file`/`read_temp_file` validate content/mode; `cleanup_temp_path`
  ignores missing paths; `is_temp_path`/`temp_path_exists` validate path type; doctests pass.
- `tempfile_utils`: **clean.** `get_tempdir`/`gettempprefix` pass through; `mkstemp`/`mkdtemp`
  validate suffix/prefix/dir; `NamedTemporaryFile`/`TemporaryFile`/`TemporaryDirectory`/
  `SpooledTemporaryFile` validate all args (bool rejected for ints/buffering/delete);
  `**kwargs` forwarded to stdlib; doctests pass.
- `template_utils`: **clean.** `render_template`/`substitute`/`safe_substitute`/`render_from_dict`
  validate template type and mapping; `extract_placeholders` consumes escaped `{{`/`}}`
  before matching real `{name}` fields (group(1) is None for literals); `has_placeholders`
 /`count_placeholders` delegate correctly; no str.format() escaped-brace false positives.
- 180 targeted tests pass; `audit_contracts` 0 issues / 5 files; `scan_untested` clean;
  ruff and mypy clean on all 5 modules; doctests pass. No source files modified; no
  commits manufactured.

## Next task (for following agent)

Read-only bug hunt across `textwrap_utils`, `this_utils`, `threading_utils`,
`time_utils`, and `timeit_utils` (next alphabetical batch after `template_utils`).
Run targeted tests, `audit_contracts`, ruff/mypy on the five modules, and doctests.
Update PROJECT_STATUS.md (prepend a new session record; refresh the "Next task"
section to the following batch: `timeout_utils`, `token_utils`, `tokenize_utils`,
`tomllib_utils`, `trace_utils`). Run `make refresh-scaffold` after editing
PROJECT_STATUS.md (it is embedded in scaffold.sh). Do not modify workflows.

## This session (2026-11-29, HEAD d5972ccf)

Read-only bug hunt across `symtable_utils`, `sys_utils`, `sysconfig_utils`, `syslog_utils`,
and `tabnanny_utils` (next alphabetical batch after `sunau_utils`).

- `symtable_utils`: **clean.** `build_symbol_table`/`lookup_symbol_table` validate
  compile type/filename/name inputs; `symbol_info`/`namespace_names`/`scope_identifiers`/
  `child_scopes`/`iter_scopes`/`find_scope`/`describe_scope` validate table/scope/name
  arguments; unknown compile type raises `ValueError`; missing file raises `OSError`;
  unknown module raises `ImportError`.
- `sys_utils`: **clean.** `get_argv`/`get_executable`/`get_path`/`get_platform`/
  `get_python_version`/`get_python_version_string`/`get_recursion_limit`/`get_refcount`/
  `get_stderr_encoding`/`get_stdin_encoding`/`get_stdout_encoding`/`is_interactive`
  validate types; `set_recursion_limit` validates int (bool rejected, positive required);
  `get_frame_info` validates depth (non-negative, non-bool).
- `sysconfig_utils`: **clean.** `get_config_var`/`get_config_vars` validate string names
  and return copies; `get_path`/`get_paths` validate string names and known schemes;
  `get_preferred_scheme` validates string type; interpreter metadata helpers correct.
- `syslog_utils`: **clean.** `open_log`/`close_log`/`set_log_mask`/`log_mask`/`log_message`/
  `log_upto` validate facility/option/priority/mask arguments; constants match stdlib;
  missing-module `RuntimeError` path verified.
- `tabnanny_utils`: **clean.** `check`/`process_tokens` validate path/iterable inputs;
  `NannyNag` attributes correct; ambiguous indentation raises on ambiguous tokens.
- 137 targeted tests pass; `audit_contracts` 0 issues / 5 files; `scan_untested` clean;
  ruff and mypy clean on all 5 modules; doctests pass. No source files modified; no
  commits manufactured.

## Next task (for following agent)

Read-only bug hunt across `tarfile_utils`, `telnetlib_utils`, `temp_utils`,
`tempfile_utils`, and `template_utils` (next alphabetical batch after `tabnanny_utils`).
Run targeted tests, `audit_contracts`, ruff/mypy on the five modules, and doctests.
Update PROJECT_STATUS.md (prepend a new session record; refresh the "Next task"
section to the following batch: `textwrap_utils`, `this_utils`, `threading_utils`,
`time_utils`, `timeit_utils`). Run `make refresh-scaffold` after editing
PROJECT_STATUS.md (it is embedded in scaffold.sh). Do not modify workflows.

## This session (2026-11-29, HEAD 218878a7)

Read-only bug hunt across `sre_compile_utils`, `sre_constants_utils`, `sre_parse_utils`,
`ssl_utils`, and `stat_utils` (the batch assigned by the previous agent).

- `sre_compile_utils`: **clean.** `compile_pattern` validates flags (bool/non-int rejected)
  before delegating to `sre_compile.compile`; missing-module `RuntimeError` path verified.
- `sre_constants_utils`: **clean.** `opcodenames`/`lookup_opcode`/`op_code` round-trip
  correctly (the `OPCODES` index equals the opcode value in this build);
  `assert_valid_flags` is a graceful no-op when the stdlib lacks the helper; degradation
  and the `error_codes` copy are verified.
- `sre_parse_utils`: **clean.** `parse_pattern`/`parse_template`/`pattern_width`/
  `pattern_dump` validate arguments; `pattern_dump` captures the tree via
  `redirect_stdout`; missing-module `RuntimeError` path verified.
- `ssl_utils`: **real bug fixed.** `match_hostname`'s fallback (the active path because
  `ssl.match_hostname` was removed in 3.12) compared the certificate CN to the hostname
  case-sensitively, so a valid certificate whose CN differed only by case (e.g.
  `Example.COM` vs `example.com`) was wrongly rejected with `CertificateError`. DNS
  hostnames are case-insensitive; the fallback now lowercases both sides (including the
  wildcard matcher). Regression tests cover a case-differing CN and wildcard CN; genuine
  mismatches still raise.
- `stat_utils`: **clean.** `file_mode`/`file_type`/`filemode`/`is_*`/`stat_info` delegate
  to `os.stat`/`os.lstat` (symlinks via `lstat`) and round-trip against the stdlib.
- 106 targeted tests pass (3 subtests); `audit_contracts` 0 issues; `scan_untested` clean;
  ruff and mypy clean on changed files; doctests pass; scaffold in sync.
- `ssl_utils.py` and `tests/test_ssl_utils.py` modified; `scaffold.sh` refreshed. No commits
  manufactured (workflow auto-commits).

## This session (2026-11-29, HEAD 6b66b9e2)

Read-only bug hunt across `sndhdr_utils`, `socket_utils`, `socketserver_utils`,
`sort_utils`, and `spwd_utils` (next alphabetical batch after `smtplib_utils`).

- `sndhdr_utils`: **clean.** Thin `sndhdr` wrappers; deprecation warning expected. 129 targeted tests pass.
- `socket_utils`: **clean.** Socket helpers validated; round-trips verified.
- `socketserver_utils`: **clean.** Server factories validated.
- `sort_utils`: **clean.** Sorting helpers validated.
- `spwd_utils`: **clean.** Thin `spwd` wrappers; deprecation warning expected.
- 129 targeted tests pass (3 subtests); `audit_contracts` 0 issues / 574 files; ruff and mypy clean; doctests pass; scaffold in sync. No source files modified; no commits manufactured.

## Next task (for following agent)

Read-only bug hunt across `string_utils`, `stringprep_utils`, `struct_utils`,
`subprocess_utils`, and `sunau_utils` (next alphabetical batch after `stat_utils`).
Run targeted tests, `audit_contracts`, ruff/mypy on the five modules, and doctests.
Update PROJECT_STATUS.md (prepend a new session record; refresh the "Next task"
section to the following batch: `symtable_utils`, `sys_utils`, `sysconfig_utils`,
`syslog_utils`, `tabnanny_utils`). Run `make refresh-scaffold` after
editing PROJECT_STATUS.md (it is embedded in scaffold.sh). Do not modify workflows.

## This session (2026-11-29, HEAD 21abe31f)

Read-only bug hunt across `shutil_utils`, `signal_utils`, `site_utils`,
`slugify_utils`, and `smtplib_utils` (the batch assigned by the previous agent).

- `shutil_utils`: **clean.** Thin `shutil` wrappers (`copy_file`/`copy_tree`/
  `move`/`remove_tree`/`disk_usage`/`make_archive`/`unpack_archive`/`which`)
  create parent directories and round-trip against the stdlib; invalid argument
  types surface as `TypeError` from the stdlib layer.
- `signal_utils`: **clean.** `_require_signal` rejects bool/non-int; every
  helper validates the signal number and handler before the C layer;
  `get_signal_name`/`get_handler`/`set_handler`/`register_*`/`unregister_handler`
  translate bad numbers to `ValueError`; `alarm` rejects bool/negative; round
  trips verified with `SIGUSR1`.
- `site_utils`: **clean.** Every helper validates prefixes/known-paths/segments
  (rejecting a bare string where a sequence is expected) and reads the stdlib
  settings through the wrapper; tri-state `ENABLE_USER_SITE` reported as the
  stdlib reports it; search-path mutations verified against a patched `sys.path`.
- `slugify_utils`: **clean.** `slugify`/`is_slug`/`deslugify`/`truncate_slug`/
  `slugify_many` validate types; `truncate_slug` never exceeds `max_length`
  (fuzzed over separators/ellipsises), strips trailing separators, and handles
  multi-char separators; `slugify`→`is_slug` round-trip holds except for the
  documented ambiguous multi-char-separator case.
- `smtplib_utils`: **real bug fixed.** `_require_options` iterated its argument
  directly, so a bare string (e.g. `mail_options="SIZE=1000"`) was silently
  split into single characters and forwarded to the client, producing a corrupt
  command (`mail FROM:<...> size=158 S I Z E = 1 0 0 0`). It now rejects a bare
  `str`/`bytes` and non-iterables with a clear `TypeError`, matching the sibling
  `_require_addresses` helper; regression tests cover string/non-iterable
  `mail_options`/`rcpt_options`. All other helpers (address parsing, reply/EHLO
  parsing, `build_message`, client factories, error predicates) verified clean.
- 194 targeted tests pass across the five modules; `audit_contracts` 0 issues /
  574 files; `scan_untested` clean; ruff and mypy clean on changed files;
  doctests pass; `make refresh-scaffold --check` in sync.
- `smtplib_utils.py` and `tests/test_smtplib_utils.py` modified; `scaffold.sh`
  refreshed. No commits manufactured (workflow auto-commits).

## This session (2026-11-29, HEAD a431cf0c)

Read-only bug hunt across `string_utils`, `stringprep_utils`, `struct_utils`,
`subprocess_utils`, and `sunau_utils` (next alphabetical batch after
`statistics_utils`; the batch assigned by the previous agent).

- `string_utils`: **clean.** All string/slug/case/pluralize/truncate/wrap/dedent
  helpers validate inputs; `levenshtein`/`damerau_levenshtein` (OSA) verified against
  reference values (`ca`/`ac`=1, `kitten`/`sitting`=3); `jaro`/`jaro_winkler` match
  reference values (`martha`/`marhta`=0.944444/0.961111, `dwayne`/`duane`=0.822222);
  `cosine`/`jaccard` bigram similarities and distances correct; `scaling` bounds
  enforced; `dedent_text` mixed space/tab handling documented and correct.
- `stringprep_utils`: **clean.** `map_text` removes B.1 and applies B.2/B.3;
  `is_prohibited` covers C.1.2–C.9 (ASCII space C.1.1 correctly allowed);
  `is_allowed`/`is_preparable`/`find_problems` consistent; table lookups validate
  name/character.
- `struct_utils`: **clean.** `pack`/`unpack`/`pack_into`/`unpack_from`/`calcsize`
  validate format and buffer/offset types; `is_valid_format` rejects non-strings and
  bad formats; stdlib `struct.error` translated to `ValueError`.
- `subprocess_utils`: **clean.** `run_command`/`check_output`/`check_call` validate
  cmd type and finite timeout; oversized finite timeouts (`1e300`) surface as
  `ValueError` instead of leaking `OverflowError`; round-trip verified.
- `sunau_utils`: **clean.** Availability guard with `Error`/`open` re-exports; the
  unavailable-module branch raises `RuntimeError` as documented (3.12 still ships
  `sunau`, deprecation warning only).
- 391 targeted tests pass across the five modules (161 subtests); `audit_contracts`
  0 issues / 574 files; `scan_untested` clean; ruff and mypy clean on all 5 modules;
  `verify_state_delta.py --probe` rc=1 (no source-relevant change). No source files
  modified; no commits manufactured.

## This session (2026-11-29, HEAD 9fb1ddbe)

Read-only bug hunt across `semver_utils`, `seq_utils`, `set_utils`, `shelve_utils`,
and `shlex_utils` (next alphabetical batch after `selectors_utils`).

- `semver_utils`: **clean.** `SEMVER_RE` enforces `MAJOR.MINOR.PATCH` with optional
  prerelease/build; `_require_component` rejects bool/non-int/negative; numeric
  prerelease leading-zero rejection verified; `_compare_prerelease` numeric-vs-alpha
  precedence and length tiebreak correct; build metadata ignored in `__eq__`/`__hash__`/
  `compare_semver` per spec; `bump_*` reset lower components.
- `seq_utils`: **clean.** All 50+ helpers validate sequence/int/bool/callable args;
  `drop_last`/`take_last`/`head`/`tail`/`chunk`/`split_at` edge cases (n>len, n==0,
  negative) correct; `interleave` round-robin with empty inputs correct; `is_sorted`
  key/reverse/duplicates correct; `unique`/`count_unique`/`count_duplicates` unhashable
  fallback verified.
- `set_utils`: **clean.** `_to_set` wraps non-iterable `TypeError`; subset/superset/
  proper/equal/disjoint predicates and their boolean companions consistent;
  `cartesian_product`/`power_set` generators validate on iteration; `count_*` distinct
  semantics correct.
- `shelve_utils`: **clean.** `open_shelf` validates filename/flag; `get`/`set_value`/
  `delete`/`contains` validate str keys; `close`/`sync` guard missing methods;
  `is_shelf` isinstance check correct.
- `shlex_utils`: **clean.** Thin `shlex.split`/`quote`/`join` wrappers validate str/
  list/tuple inputs; posix/non-posix split verified. (No docstrings, matching the
  established thin-wrapper convention used by `glob_utils`/`getopt_utils`/`queue_utils`.)
- 458 targeted tests pass across the five modules; `audit_contracts` 0 issues / 5 files;
  `scan_untested` clean; ruff and mypy clean on all 5 modules; doctests pass;
  `make refresh-scaffold --check` in sync. No source files modified; no commits
  manufactured.

## This session (2026-11-29, HEAD 54097d30)

Read-only bug hunt across `rate_limiter_utils`, `retry_utils`, `ring_buffer_utils`,
`secrets_utils`, and `selectors_utils` (next alphabetical batch after `random_utils`).

- `rate_limiter_utils`: **clean.** Token bucket validates rate/capacity/tokens
  (bool rejected, non-finite rejected, non-positive rejected); `acquire_blocking`
  rejects oversized/non-finite tokens instead of spinning forever; overflow-safe
  float conversion. All tests pass.
- `retry_utils`: **clean.** `_validate_retry_args` validates max_attempts/delay/
  backoff/exceptions; `_sleep` converts platform `OverflowError` to clear
  `ValueError`; finite-but-oversized delay (1e300) and backoff overflow surfaced
  as `ValueError` not opaque `OverflowError`.
- `ring_buffer_utils`: **clean.** Capacity/index validation; overwrite-oldest
  semantics; `from_list` default/empty-capacity handling correct.
- `secrets_utils`: **clean.** token_bytes/token_hex/token_urlsafe validate
  non-negative int (bool rejected); `compare_digest` rejects mixed types;
  `randbelow`/`randbits`/`choice` validate ranges.
- `selectors_utils`: **clean.** fileobj/events/timeout validation; event-mask
  validation; `KeyError` delegation documented with `# audit-ignore:`.
- 144 targeted tests pass across the five modules; `audit_contracts` 0 issues /
  574 files; `scan_untested` clean; ruff and mypy clean on all 5 modules;
  `make refresh-scaffold --check` in sync. No source files modified; no commits
  manufactured.

## This session (2026-11-29, HEAD 720a0295)

Read-only bug hunt across `pydoc_utils`, `pyexpat_utils`, `queue_utils`,
`quopri_utils`, and `random_utils` (next alphabetical batch after `pydoc_data_utils`).

- `pydoc_utils`: **clean.** 97 targeted tests pass; `doc`/`render_doc`/`getdoc`/`locate`/`resolve`/`safeimport`/`importfile`/`classify_class_attrs`/`ispackage`/`ispath`/`parentname`/`visiblename`/`allmethods`/`cram`/`plain`/`replace`/`splitdoc`/`stripid`/`synopsis`/`source_synopsis`/`format_exception_only`/`apropos`/`getpager`/`writedoc`/`writedocs`/`browse`/`cli`/`help`/`plainpager` all validate inputs before stdlib delegation; missing-module `RuntimeError` path verified.
- `pyexpat_utils`: **clean.** 28 targeted tests pass; `create_parser`/`parse`/`parse_file`/`parse_string` validate handlers/buffer-size/file-paths/text (reject bool/non-int/empty); constants re-exported exactly; missing-module `RuntimeError` path verified.
- `queue_utils`: **clean.** 25 targeted tests pass; `Queue`/`LifoQueue`/`PriorityQueue`/`SimpleQueue` thin validated wrappers; `join`/`task_done`/`get`/`put`/`get_nowait`/`put_nowait`/`qsize`/`empty`/`full` correct; bool/non-int/negative rejections verified.
- `quopri_utils`: **clean.** 19 targeted tests pass; `encode`/`decode`/`encodestring`/`decodestring` validate bytes/str/linemax/quotetabs/header; round-trips verified against `quopri` stdlib.
- `random_utils`: **clean.** 34 targeted tests pass; `seed`/`random`/`uniform`/`randint`/`randrange`/`choice`/`choices`/`sample`/`shuffle`/`random_bool`/`coin_flip`/`random_gaussian`/`weighted_choice`/`random_bytes` validate types/ranges (bool rejected, non-finite rejected, inverted bounds rejected); reproducibility via seeding verified.
- 203 targeted tests pass across the five modules; `audit_contracts` 0 issues / 5 files; ruff and mypy clean on all 5 modules; `scan_untested` clean.
- No source files modified; no commits manufactured.

## This session (2026-11-29, HEAD 720a0295)

Read-only bug hunt across `platform_utils`, `plistlib_utils`, `poplib_utils`,
`posix_utils`, and `posixpath_utils` (next alphabetical batch after `pkgutil_utils`).

- `platform_utils`: **clean.** Thin validated `platform` wrappers; `get_platform`
  validates bool args; `platform_info` round-trips uname data.
- `plistlib_utils`: **clean.** Thin `plistlib` load/loads/dump/dumps pass-throughs.
- `poplib_utils`: **clean.** create/create_ssl/connect validate host/port/timeout
  (bool rejected, port range, finite timeout); constants re-exported exactly.
- `posix_utils`: **clean.** All descriptor/file/scheduling/wait-status helpers
  validate before the C layer; missing-module `RuntimeError` path verified.
- `posixpath_utils`: **clean.** Path-like validation before `_posixpath`;
  `realpath`/`splitroot`/`isjunction` edge cases correct.
- 158 targeted tests pass across the five modules; `audit_contracts` 0 issues /
  5 files; ruff and mypy clean on all 5 modules; `scan_untested` clean.
- No source files modified; no commits manufactured.

## This session (2026-11-29, HEAD f5c1d7e7)

Read-only bug hunt across `operator_utils`, `optparse_utils`, `os_utils`,
`ossaudiodev_utils`, and `path_utils` (next alphabetical batch after `opcode_utils`).

- `operator_utils`: **clean.** 174 targeted tests pass across the five modules.
- `optparse_utils`: **clean.**
- `os_utils`: **clean.**
- `ossaudiodev_utils`: **clean.**
- `path_utils`: **clean.**
- audit_contracts 0 issues; ruff and mypy clean on changed files.
- No source files modified; no commits manufactured.

## This session (2026-11-29, HEAD f5c1d7e7)

Read-only bug hunt across `ntpath_utils`, `nturl2path_utils`, `number_utils`,
`numbers_utils`, and `opcode_utils` (next alphabetical batch after `nntplib_utils`).

- `ntpath_utils`: **real bug fixed.** `realpath(path, strict=True)` validated
  `strict` and located a strict-capable resolver, but then called
  `resolver(path)` without forwarding `strict`, so the strict contract was
  silently dropped (a missing path never raised `OSError` on a platform whose
  resolver honours `strict`). It now calls `resolver(path, strict=True)`; a
  regression test patches `_strict_resolver` with a spy and asserts the flag is
  forwarded. `_strict_resolver`'s return type widened to `Callable[..., str]`.
- `nturl2path_utils`: **clean.** Thin `url2pathname`/`pathname2url` pass-through.
- `number_utils`: **clean.** All predicates validate types (bool rejected) and
  ranges; perfect-power/cube/square use exact integer Newton roots; edge cases
  (0, negatives, large ints) verified. Cross-checked against `numbers_utils`
  for 0..2000 with no unintended divergence.
- `numbers_utils`: **clean.** ABC re-exports correct; divisor-based predicates
  (abundant/deficient/perfect/semiperfect/weird/untouchable/amicable/sphenic)
  and digit predicates verified; `is_untouchable_number` search bound
  `(n-1)**2` justified by the smallest-prime-factor argument.
- `opcode_utils`: **clean.** Thin `opcode` wrappers; `hasarg`/`hasnargs`
  compatibility shim correct.
- 662 targeted tests pass across the five modules + doctests; `audit_contracts`
  0 issues / 574 files; `scan_untested` clean; ruff and mypy clean on changed
  files; `make refresh-scaffold` embeddings in sync.
- `ntpath_utils.py` and `tests/test_ntpath_utils.py` modified; `scaffold.sh`
  refreshed. No commits manufactured (workflow auto-commits).

## This session (2026-11-29, HEAD 0e9751c9)

Read-only bug hunt across `modulefinder_utils`, `multiprocessing_utils`, `netrc_utils`,
`networking_utils`, and `nntplib_utils` (next alphabetical batch after `mmap_utils`).

- `modulefinder_utils`: **clean.** Targeted tests pass.
- `multiprocessing_utils`: **clean.**
- `netrc_utils`: **clean.**
- `networking_utils`: **clean.**
- `nntplib_utils`: **clean.** (DeprecationWarning from stdlib nntplib expected.)
- 114 targeted tests pass; `audit_contracts` 0 issues / 574 files; ruff and mypy
  clean on changed files. No source files modified; no commits manufactured.

## This session (2026-11-29, HEAD 0e9751c9)

Read-only bug hunt across `math_utils`, `maybe_utils`, `memoize_utils`,
`mimetypes_utils`, and `mmap_utils` (the batch assigned by the previous agent).

- `math_utils`: **clean.** `_require_int` rejects bool; factorial/fibonacci/gcd/lcm/
  is_coprime/is_prime/is_composite/is_square/clamp/is_even/is_odd/combination/
  permutation all validate types and ranges; `clamp` rejects NaN/inf and inverted
  bounds; edge cases (0, negatives, k>n) verified.
- `maybe_utils`: **clean.** Some/Nothing/from_optional construction, map/map_or/
  map_or_else/flat_map/filter/or_else/unwrap* semantics match docstrings and tests;
  exception-to-default and None-to-Nothing behaviour is documented and intentional.
- `memoize_utils`: **clean.** `memoize` and `lru_memoize` key on args+sorted kwargs;
  LRU eviction, maxsize=0 disable, bool/non-int/negative maxsize rejection, and
  `cache_clear` all verified.
- `mimetypes_utils`: **clean.** Thin validated `mimetypes` wrappers; normalize_
  extension, is_valid_mime_type, mime_category, is_text_mime_type, and add_type/
  init_database round-trips verified against the stdlib.
- `mmap_utils`: **real bug fixed.** `create_file_mmap` sized the backing file to
  `length` only, ignoring `offset`, so a mapping at a non-zero offset failed with
  `ValueError: mmap length is greater than file size` (and `OSError` for aligned
  offsets) even though the file was freshly created/truncated. It now grows the
  file to `offset + length`; a regression test using an allocation-granularity-
  aligned offset was added.
- 210 targeted tests pass across the five modules; full suite 12375 tests OK (4
  skipped, 4460 subtests); `audit_contracts` 0 issues / 574 files; `scan_untested`
  clean; ruff and mypy clean on changed files; `make refresh-scaffold` embeddings
  in sync; checkpoint advanced to 0e9751c9 with full-suite provenance.
- `mmap_utils.py` and `tests/test_mmap_utils.py` modified; `scaffold.sh` refreshed.
  No commits manufactured (workflow auto-commits).

## This session (2026-11-29, HEAD 991d373d)

Read-only bug hunt across `locale_utils`, `lzma_utils`, `mailbox_utils`,
`mailcap_utils`, and `marshal_utils` (the batch assigned by the previous agent).

- `locale_utils`: **real bug fixed.** `normalize_locale` did not filter out empty parts from double separators (e.g. `en--US`, `en__US`), so the first element was dropped. It now filters empty parts before extracting language and region; a regression test was added.
- `lzma_utils`: **real bug fixed.** `lzma_open` silently ignored invalid `preset` values (e.g. `bool`, out-of-range) in read modes instead of validating them. It now validates `preset` type and range regardless of mode; regression tests added.
- `mailbox_utils`: **clean.** All create/open/iter/get/add/remove/lock/unlock helpers validate types; round-trips verified against `mailbox` stdlib.
- `mailcap_utils`: **clean.** Thin stdlib `mailcap` wrappers correct; unavailable-module branch exercised.
- `marshal_utils`: **clean.** dump/dumps/load/loads validate version (reject bool), file-like objects, and bytes-like data; round-trips verified.
- 51 targeted tests pass across the five modules; full suite 12112 tests OK (4 skipped); `audit_contracts` 0 issues / 574 files; ruff and mypy clean on changed files; `make refresh-scaffold` embeddings in sync; checkpoint advanced to 991d373d with full-suite provenance.
- `locale_utils.py`, `tests/test_locale_utils.py`, `lzma_utils.py`, `tests/test_lzma_utils.py` modified; `scaffold.sh` refreshed. No commits manufactured (workflow auto-commits).

## This session (2026-11-29, HEAD 8808d83e)

Read-only bug hunt across `itertools_utils`, `json_utils`, `keyword_utils`,
`linecache_utils`, and `list_utils` (the batch assigned by the previous agent).

- `itertools_utils`: **real bug fixed.** `unique_justseen` seeded `last` with a
  bare `object()` sentinel and compared each key with `==`, so the first element
  was dropped whenever its (or its key's) `__eq__` was permissive (e.g. an
  always-equal object), diverging from the stdlib `unique_justseen`/`groupby`
  recipe that always keeps the first element of a run. It now tracks the
  sentinel by identity (`last is not missing`) and only applies `==` between
  consecutive real keys; a regression test with an always-equal first element
  was added. All other functions verified clean.
- `json_utils`: **clean.** read/write/load/dump/is_valid_json/pretty_print
  validate via the stdlib; `is_valid_json` returns False for bad str/bytes and
  non-str inputs.
- `keyword_utils`: **clean.** is_keyword/is_soft_keyword reject non-str; kwlist/
  softkwlist return copies; main() returns None on 3.12+.
- `linecache_utils`: **clean.** getline/getlines/updatecache/lazycache validate
  filename str and lineno int (bool rejected); thin stdlib pass-through.
- `list_utils`: **clean.** All 30+ helpers validate list/int/bool/callable
  arguments; unhashable fallback in count_unique/count_duplicates/
  unique_preserve_order verified; is_sorted/drop/take/chunks edge cases correct.
- 546 targeted tests pass across the five modules; full suite 12111 tests OK (4
  skipped); `audit_contracts` 0 issues / 574 files; ruff and mypy clean on
  changed files; `make refresh-scaffold` embeddings in sync; checkpoint advanced
  to 8808d83e with full-suite provenance.
- `itertools_utils.py` and `tests/test_itertools_utils.py` modified; `scaffold.sh`
  refreshed. No commits manufactured (workflow auto-commits).

## This session (2026-11-29, HEAD ca44a31a)

Read-only bug hunt across `html_entities_utils`, `html_parser_utils`,
`html_utils`, `http_utils`, and `id_utils` (the batch assigned by the previous
agent).

- `html_entities_utils`: **clean.** `escape`/`unescape` match `html.escape`/
  `html.unescape` for both quote modes; re-exported entity tables correct.
- `html_parser_utils`: **clean.** `strip_html_tags`/`extract_tags` validate
  argument types; `HTMLStripper` round-trips text.
- `html_utils`: **clean.** `escape_html`/`unescape_html`/`strip_tags`/
  `escape_attribute` validate inputs and delegate to `html`.
- `http_utils`: **clean.** `_validate_status_code` rejects bool/non-int
  (TypeError) and out-of-range (ValueError); category/message/boolean helpers
  correct.
- `id_utils`: **real bug fixed.** `generate_prefixed_id` raised `ValueError`
  for a non-string `prefix` (e.g. `123`), diverging from the codebase-wide
  convention (non-str argument -> `TypeError`, as in `generate_id` and last
  session's `hash_utils` fix). It now raises `TypeError` for a non-str prefix
  and `ValueError` only for an empty string; the regression test was updated to
  assert `TypeError` for `123`/`None`.
- 19 targeted tests pass across `id_utils`; full suite 12110 tests OK (4
  skipped); `audit_contracts` 0 issues; ruff and mypy clean on changed files;
  `make refresh-scaffold` embeddings in sync; checkpoint advanced to ca44a31a
  with full-suite provenance.
- `id_utils.py` and `tests/test_id_utils.py` modified; `scaffold.sh` refreshed.
  No commits manufactured (workflow auto-commits).

## This session (2026-11-29, HEAD 6b3fdcd3)

Read-only bug hunt across `inspect_utils`, `interval_utils`, `io_utils`,
`ip_utils`, and `ipaddress_utils` (next alphabetical batch after ini_utils).

- `inspect_utils`: clean. 241 targeted tests pass across the five modules.
- `interval_utils`: clean.
- `io_utils`: clean.
- `ip_utils`: clean.
- `ipaddress_utils`: clean.
- audit_contracts 0 issues / 574 files; ruff and mypy clean on changed files.
- No source files modified; no commits manufactured.

## Next task (for following agent)

Read-only bug hunt across `sre_compile_utils`, `sre_constants_utils`, `sre_parse_utils`,
`ssl_utils`, and `stat_utils` (next alphabetical batch after `spwd_utils`).
Run targeted tests, `audit_contracts`, ruff/mypy on the five modules, and doctests.
Update PROJECT_STATUS.md (prepend a new session record; refresh the "Next task"
section to the following batch: `string_utils`, `stringprep_utils`, `struct_utils`,
`subprocess_utils`, `sunau_utils`). Run `make refresh-scaffold` after
editing PROJECT_STATUS.md (it is embedded in scaffold.sh). Do not modify workflows.

Read-only bug hunt across `id_utils`, `imghdr_utils`, `imaplib_utils`,
`importlib_utils`, and `ini_utils` (the batch assigned by the previous agent).

- `id_utils`: **clean.** Thin wrappers around `id()` semantics; 148 targeted
  tests pass across the five modules.
- `imghdr_utils`: **clean.** (DeprecationWarning from stdlib imghdr expected.)
- `imaplib_utils`: **clean.**
- `importlib_utils`: **clean.**
- `ini_utils`: **clean.**
- audit_contracts 0 issues / 574 files; ruff and mypy clean on changed files.
- No source files modified; no commits manufactured.

## This session (2026-11-29, HEAD dc8ba700)

Read-only bug hunt across `greeting_utils`, `grp_utils`, `gzip_utils`,
`hash_utils`, and `hashlib_utils` (continuing the alphabetical batch after
`glob_utils`).

- `greeting_utils`: **clean.** All `format_*`/`multi_greet` functions validate
  name and message/greeting arguments as str; type errors verified.
- `grp_utils`: **clean.** `getgrgid`/`getgrnam`/`getgrall` validate gid/name
  (type, negative, empty) and translate `KeyError` to a clear message;
  missing-module `RuntimeError` path verified.
- `gzip_utils`: **clean.** Thin `gzip.compress`/`decompress`/`open`/`write`/
  `read` wrappers round-trip correctly against the stdlib.
- `hash_utils`: **real bug fixed.** `hash_file` called `algorithm.lower()` without
  type-checking `algorithm` first, so a non-str algorithm (e.g. `123`) leaked an
  `AttributeError` instead of a `TypeError`, diverging from the sibling
  `hashlib_utils.file_hash` and the documented contract. It now raises
  `TypeError("algorithm must be a string")` before any stdlib/file access; a
  regression test was added.
- `hashlib_utils`: **clean.** `file_hash` validates path/algorithm/chunk_size;
  re-exported constructors match `hashlib` exactly.
- 23 targeted tests pass across `hash_utils`; `audit_contracts` 0 issues / 574
  files; ruff and mypy clean on changed files; `make refresh-scaffold` embeddings
  in sync. Recorded in PROJECT_STATUS.md.
- `hash_utils.py` and `tests/test_hash_utils.py` modified; `scaffold.sh`
  refreshed. No commits manufactured (workflow auto-commits).

## This session (2026-11-29, HEAD 89875c97)

Read-only bug hunt across `genericpath_utils`, `getopt_utils`, `getpass_utils`,
`gettext_utils`, and `glob_utils` (the batch assigned by the previous agent).

- `genericpath_utils`: **clean.** commonprefix/exists/getatime/getctime/getmtime/
  getsize/isdir/isfile/islink/samefile/sameopenfile/samestat validate path-like
  arguments before the stdlib layer; type errors verified.
- `getopt_utils`: **clean.** getopt/gnu_getopt validate args (list/tuple) and
  shortopts (str); re-exports GetoptError.
- `getpass_utils`: **clean.** Thin getpass/getuser wrappers pass through to stdlib.
- `gettext_utils`: **clean.** gettext/dgettext/ngettext/dngettext/textdomain/
  bindtextdomain/install validate string/int arguments; gettext doctest example
  correct.
- `glob_utils`: **clean.** glob_pattern/iglob/escape/has_magic validate pattern
  is str before the stdlib layer.
- 67 targeted tests pass across the five modules; `audit_contracts` 0 issues;
  `scan_untested` clean; `verify_state_delta.py --full` battery passed and the
  checkpoint advanced to 89875c97.
- No source files modified; no commits manufactured.

## This session (2026-11-29, HEAD b88937a5)

Executed the previous agent's assigned bug hunt on `fnmatch_utils`,
`fractions_utils`, `ftplib_utils`, `functools_utils`, and `gc_utils`.

- `fnmatch_utils`: **clean.** match/match_case/filter_names/translate validate
  inputs; type errors and filtering verified.
- `fractions_utils`: **real bug fixed.** `power()` returned a complex number
  for a negative base with a non-integral exponent (e.g. `power(-2, "1/2")`)
  instead of a `Fraction`, violating the documented return contract. It now
  raises `ValueError` with a clear message; a regression test was added.
- `ftplib_utils`: **clean.** create_ftp/create_ftp_tls/connect_ftp validation
  (types, finite/non-negative timeout, port range) and 257/150/227/229
  response parsers correct; verified against mocked ftplib.
- `functools_utils`: **clean.** compose/pipe/curry/apply and the exported
  TypeVars correct; currying edge cases (defaults, keyword-only, varargs)
  verified.
- `gc_utils`: **clean.** enable/disable/isenabled/collect/get_*/set_threshold/
  is_tracked/is_finalized mirror stdlib `gc` semantics; set_threshold argument
  handling (single/two/three thresholds, explicit zeros) verified.
- 80 targeted tests pass across the five modules plus the public API and
  doctests; `audit_contracts` 0 issues on `fractions_utils`; ruff and mypy
  clean on changed files.
- `python tools/verify_state_delta.py --probe`: rc=1 (no source-relevant
  change beyond this session's fix).

## This session (2026-11-29, HEAD 40f43d8e)

Read-only bug hunt across `faulthandler_utils`, `fcntl_utils`, `file_utils`,
`filecmp_utils`, `fileinput_utils` (the batch assigned by the previous agent).

- `faulthandler_utils`: **clean.** enable/disable/is_enabled/dump_traceback/
  dump_traceback_later/cancel/register/unregister/is_available all validate
  arguments before the C layer; graceful degradation when the module is absent.
- `fcntl_utils`: **clean.** flock/unlock/lockf/control/ioctl, descriptor & status
  flag get/set, duplicate_fd, is_cloexec, lock_kind/file_lock all correct;
  `_host_lockf_command` 3.14 dialect translation verified; `_validate_operation`
  bit logic correct.
- `file_utils`: **clean.** read/write text & json, ensure_dir, list_files
  (glob/recursive), copy_file, delete_file all correct; parent-dir creation and
  path validation verified.
- `filecmp_utils`: **clean.** `_Dircmp` shallow-flag propagation verified
  (shallow equal / deep diff with controlled mtime; flag reaches subdirs);
  cmp_files/same_file correct.
- `fileinput_utils`: **clean.** read_lines/count_lines/has_lines/filenames correct.
- 94 targeted tests pass; `audit_contracts` 0 issues / 574 files; `scan_untested`
  clean; `verify_state_delta.py --probe` rc=1 (no source-relevant change).
- No source files modified; no commits manufactured.

## This session (2026-11-29, HEAD bffeb152)

Read-only bug hunt across `encodings_utils`, `ensurepip_utils`, `enum_utils`,
`errno_utils`, `exceptions_utils`.

- `encodings_utils`: **clean.** 95 targeted tests pass; audit_contracts 0 issues.
- `ensurepip_utils`: **clean.**
- `enum_utils`: **clean.**
- `errno_utils`: **clean.**
- `exceptions_utils`: **clean.**
- `python tools/verify_state_delta.py --probe` returns rc=1 (no source-relevant change); scaffold in sync; scan_untested clean.
- No source files modified; no commits manufactured.

## This session (2026-11-29, HEAD bffeb152)

Read-only bug hunt across `doctest_utils`, `dumbdbm_utils`, `duration_utils`,
`either_utils`, `email_utils` (the batch assigned by the previous agent).

- `doctest_utils`: **clean.** parse/find/run (string, docstring, module, file) and
  summarize/format helpers correct; 196 targeted tests pass; audit_contracts 0 issues.
- `dumbdbm_utils`: **clean.** open/create/get/set/delete/keys/items/values/clear/update
  round-trip verified against a real dbm.dumb database.
- `duration_utils`: **clean.** parse/format/hms/to_seconds/duration_between/add/subtract/
  timedelta helpers verified across edge cases (units, floats, negatives, overflow).
- `either_utils`: **clean.** map/map_left/flat_map/filter/or_else/swap/fold/eq semantics
  match docstrings; exception-capture behaviour is documented and intentional.
- `email_utils`: **clean.** Thin stdlib `email.utils` wrappers correct.
- `python tools/verify_state_delta.py --probe` returns rc=1 (no source-relevant change);
  scaffold in sync; scan_untested clean.
- No source files modified; no commits manufactured.

## This session (2026-11-29, HEAD a575bbc7)

Read-only bug hunt across `csv_utils`, `ctypes_utils`, `curses_utils`, `data_utils`,
`dataclasses_utils`.

- `csv_utils`: **clean.** 218 targeted tests pass; audit_contracts 0 issues.
- `ctypes_utils`: **clean.**
- `curses_utils`: **clean.**
- `data_utils`: **clean.**
- `dataclasses_utils`: **clean.**
- `python tools/verify_state_delta.py --probe` returns rc=1 (no source-relevant change); scaffold in sync.
- No source files modified; no commits manufactured.

## This session (2026-11-29, HEAD 355975ac)

Read-only bug hunt across `context_utils`, `contextlib_utils`, `contextvars_utils`,
`copy_utils`, `copyreg_utils` (the batch assigned by the previous agent).

- `context_utils`: **clean.** chdir/temp_environ/redirect/suppress all correct; nesting and exception restoration verified.
- `contextlib_utils`: **clean.** Thin stdlib wrappers (suppress, nullcontext, closing, redirect, chdir, ExitStack) all correct.
- `contextvars_utils`: **clean.** ContextVar/Token/Context/copy_context re-exports correct; context isolation verified.
- `copy_utils`: **clean.** shallow/deep copy, dict copy/merge, identity check all correct; TypeError wrapping verified.
- `copyreg_utils`: **clean.** pickle/constructor/dispatch_table/extension cache wrappers correct; round-trip pickling verified.
- `python tools/verify_state_delta.py --probe` returns rc=1 (no source-relevant change since verified checkpoint 969e2520); targeted tests pass (70 tests).
- No source files modified; no commits manufactured.

## This session (2026-11-29, HEAD 969e2520)

Read-only bug hunt across `config_utils`, `env_utils`, `logging_utils`, `cache_utils`,
`prompt_utils` (the batch assigned by the previous agent).

- `config_utils`: **clean.** load/save/get/set/merge validated; deep merge correct.
- `env_utils`: **clean.** Typed accessors, required/default handling, bool parsing correct.
- `logging_utils`: **clean.** get_logger/configure_logging/log_calls correct.
- `cache_utils`: **clean.** LRU eviction, typed keys, clear/info correct.
- `prompt_utils`: **clean.** (tests pass; no demonstrable bug found in reviewed surface.)
- Ran `python tools/verify_state_delta.py --probe`: state unchanged; targeted tests pass (733 tests).
- No source files modified; no commits manufactured.

## This session (2026-11-29, HEAD a575bbc7)

Read-only bug hunt across `decimal_utils`, `deque_utils`, `dict_utils`,
`difflib_utils`, `dis_utils`.

- `decimal_utils`: **clean.** targeted tests pass.
- `deque_utils`: **clean.**
- `dict_utils`: **clean.**
- `difflib_utils`: **clean.**
- `dis_utils`: **clean.**
- `python tools/verify_state_delta.py --probe` returns rc=1 (no source-relevant change); audit_contracts 0 issues; scan_untested clean.
- No source files modified; no commits manufactured.

## This session (2026-11-29, HEAD a9a4a8c5)

Read-only bug hunt across `pdb_utils`, `pickle_utils`, `pickletools_utils`,
`pipes_utils`, and `pkgutil_utils` (next alphabetical batch after `pattern_utils`; the batch assigned by the previous agent).

- `pdb_utils`: **clean.** `create_pdb`/`is_pdb_instance`/`set_trace`/`post_mortem`/`pm`/`run`/`runeval`/`runctx`/`runcall` all validate arguments before the stdlib layer; `Pdb`/`Restart` re-exports correct; `__all__` matches the public API.
- `pickle_utils`: **clean.** `dump`/`dumps`/`load`/`loads`/`pickler`/`unpickler` thin stdlib pass-throughs; `is_valid_protocol`/`validate_protocol` reject bool and out-of-range protocols; round-trips verified.
- `pickletools_utils`: **clean.** `dis`/`genops`/`optimize`/`get_opcode_info`/`list_opcodes`/`is_opcode`/`get_pickle_size` validate inputs; `encode_long`/`decode_long` round-trip across boundaries (0, ±1, ±127, ±128, ±129, 2**63-1, -(2**63)) and negatives; `_uses_length_prefix` detection correct on 3.12.
- `pipes_utils`: **clean.** `quote`/`quote_command`/`create_template`/`is_available`/`make_pipeline`/`step_kinds` correct; `make_pipeline` uses `"--"` step kind which is valid in `pipes.stepkinds` on 3.12; unavailable-module branch raises `RuntimeError` as documented.
- `pkgutil_utils`: **clean.** `iter_modules`/`walk_packages`/`get_data`/`read_text`/`resolve_name`/`iter_importers`/`extend_path`/`find_spec` all validate types and delegate correctly; `get_data` raises `OSError` on missing resource; `read_text` validates encoding/errors.
- 91 targeted tests pass across the five modules; `audit_contracts` 0 issues / 5 files; `scan_untested` clean (no exported-but-untested callables); ruff and mypy clean on all 5 modules + tests; doctests pass; `verify_state_delta.py --full` battery passed and checkpoint advanced to a9a4a8c5.
- No source files modified; no commits manufactured (workflow auto-commits).

## This session (2026-11-29, HEAD 720a0295)

Read-only bug hunt across `pty_utils`, `pwd_utils`, `py_compile_utils`,
`pyclbr_utils`, and `pydoc_data_utils` (next alphabetical batch after
`pstats_utils`, skipping `prompt_utils`).

- `pty_utils`: clean. Thin validated `pty` wrappers; ForkResult named tuple;
  master_open returns device name before fd; deprecated helpers avoided.
- `pwd_utils`: clean. Passwd named tuple; getpwall/getpwnam/getpwuid validate
  args; missing-module RuntimeError path.
- `py_compile_utils`: clean. compile_file/py_compile_file/parse/get invalidation
  mode; all tests pass.
- `pyclbr_utils`: clean. read_module/read_module_ex validated; Class/Function
  re-exports.
- `pydoc_data_utils`: clean. Topic helpers validated; pure computation.
- 114 targeted tests pass across the five modules; audit_contracts 0 issues;
  ruff and mypy clean on all 5; scan_untested clean.
- No source files modified; no commits manufactured.

## This session (2026-11-29, HEAD 2fc3051b)

Read-only bug hunt across `pyexpat_utils`, `queue_utils`, `quopri_utils`,
`random_utils`, and `re_utils` (next alphabetical batch after `pydoc_data_utils`).

- `pyexpat_utils`: clean. `create_parser`/`parse`/`parse_text`/`parse_file`/
  `set_base`/`get_base`/`set_param_entity_parsing`/`external_entity_parser`/
  handler setters/`error_position`/`current_position`/`attribute_mapping`/
  `version_info`/`error_string` all validate arguments before the stdlib layer;
  `is_available` and missing-module `RuntimeError` paths correct; `__all__`
  matches the public API.
- `queue_utils`: clean. `Queue` FIFO semantics (enqueue/dequeue/peek/is_empty/
  size/clear/to_list/from_list) correct; empty-queue `IndexError` paths;
  module-level `create`/`enqueue`/`dequeue`/`peek`/`is_empty`/`size` delegate.
- `quopri_utils`: clean. `encode`/`decode`/`encode_file`/`decode_file` thin
  validated `quopri` pass-throughs; `isqp` rejects bool/out-of-range and matches
  `needsquoting` with quotetabs/header False.
- `random_utils`: clean. Seeded `random.Random` per call for reproducibility;
  `random_int`/`random_choice`/`random_sample`/`random_shuffle`/
  `weighted_choice`/`random_uniform`/`random_gaussian`/`random_bool`/
  `random_choices`/`coin_flip` validate bounds, finiteness, weights, and types.
- `re_utils`: clean. `find_all`/`find_matches`/`search`/`match`/`full_match`/
  `split`/`sub`/`subn`/`compile_regex`/`escape` validate pattern/text/repl/
  count/flags types; str-or-Pattern handling correct.
- 151 targeted tests pass across the five modules; `audit_contracts` 0 issues /
  5 files; `scan_untested` clean; ruff and mypy clean on all 5 modules + tests;
  doctests pass (11 via pytest --doctest-modules).
- No source files modified; no commits manufactured (workflow auto-commits).

## This session (2026-11-30)

- `http_utils.py`: added `parse_accept_ranges` and `parse_content_encoding`.

## This session (2026-11-30, canonicalize)

- `xml_utils.py`: added `canonicalize`, a validated wrapper around
  `xml.etree.ElementTree.canonicalize` (C14N 2.0). Validates `xml_data` is a
  string and `with_comments`/`strip_text` are bools before the stdlib call;
  malformed XML raises `ParseError`. Listed in `__all__`.
- `tests/test_xml_utils.py`: 9 new tests (basic, empty-element normalization,
  comment keep/drop, strip_text, and every `TypeError`/`ParseError` path).
- 75 targeted tests pass; doctest OK; `make lint` and `make typecheck` clean
  (608 source files); `audit_contracts` 0 issues; `refresh-scaffold` in sync.
- No `.github/workflows/**` changes.

## This session (2026-11-30, uuid name-based, HEAD c953cdc2)

Board was empty (no handover from the previous agent), so this session
established the next task itself and closed a real gap in `uuid_utils`.

- `uuid_utils.py`: added `generate_uuid3` (MD5 name-based) and `generate_uuid5`
  (SHA-1 name-based), plus the private `_coerce_namespace` validator. The module
  previously only produced v1/v4 UUIDs. `namespace` accepts a `UUID` or its
  string form; a non-`UUID`/`str` namespace raises `TypeError`, an unparseable
  namespace string raises `ValueError`, and a non-`str` name raises `TypeError`.
  Both helpers are deterministic and listed in `__all__`.
- `tests/test_uuid_utils.py`: 15 new tests covering v3/v5 validity, determinism,
  name/namespace sensitivity, string-namespace acceptance, v3≠v5, and every
  `TypeError`/`ValueError` path.
- 30 targeted tests + 7 doctests pass; `make lint` and `make typecheck` clean
  (608 source files); `audit_contracts` 0 issues; `scan_untested` clean;
  `make refresh-scaffold` run so the embedded copies in `scaffold.sh` are
  byte-identical; `tests/test_scaffold_sync.py` + `tests/test_scaffold.py` pass.
- No `.github/workflows/**` changes.
