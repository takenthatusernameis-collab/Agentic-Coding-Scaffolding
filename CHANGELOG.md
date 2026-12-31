## Unreleased

- **Feature — `os_utils.chroot()` added (`os_utils.py`, `tests/test_os_utils.py`, `README.md`).** Added a validated wrapper around :func:`os.chroot` that changes the root directory of the current process to *path*. `chroot(path)` validates *path* is a non-empty string (raising ``TypeError`` otherwise and ``ValueError`` for empty input), delegates to :func:`os.chroot` (which raises :class:`NotImplementedError` on platforms without it, :class:`PermissionError` when not permitted, and :class:`FileNotFoundError` if *path* does not exist), and is listed in `__all__` with a hermetic doctest. Covered by `TestChroot` (delegation, type error, empty-value error) in `tests/test_os_utils.py`. Requires appropriate privileges (typically root) at runtime. Updated `README.md` os_utils prose. Re-embedded via `make refresh-scaffold`. No behavior change to any existing caller.
- **Functions added:** `os_utils.chroot`.
- **Tests:** `tests/test_os_utils.py` — added `TestChroot` (3 tests); imported the new helper via `os_utils`.
- **Documentation:** `README.md`/`CHANGELOG.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** feature (additive stdlib wrapper; no behavior change to any existing caller).
- **Validation:** `python -m doctest os_utils.py` — OK; `python -m unittest tests.test_os_utils` — green; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed. No `.github/workflows/**` changes.


## Unreleased

- **Feature — `pathlib_extensions_utils` file-content helpers added (`pathlib_extensions_utils.py`, `tests/test_pathlib_extensions_utils.py`, `README.md`).** Added validated wrappers around common :mod:`pathlib` file-content operations not provided by :mod:`pathlib` itself: `ensure_file`, `append_text`, `prepend_text`, `replace_text`, `clear_file`, `file_size`, `list_files`, `list_dirs`, `walk_files`, `copy`, `move`, `read_json`, `write_json`, and `read_toml`. Each validates its path argument (``TypeError`` for a non-``str``/:class:`~pathlib.Path`), creates parent directories where helpful, propagates the stdlib exceptions (``FileNotFoundError``, ``NotADirectoryError``, ``OSError``, ``json.JSONDecodeError``, ``tomllib.TOMLDecodeError``), and is listed in `__all__` with a hermetic doctest and unit tests in `tests/test_pathlib_extensions_utils.py` covering behavior, string-path acceptance, and per-argument error paths. Re-embedded via `make refresh-scaffold`. No behavior change to any existing caller.
- **Functions added:** `pathlib_extensions_utils.append_text`, `pathlib_extensions_utils.clear_file`, `pathlib_extensions_utils.copy`, `pathlib_extensions_utils.ensure_file`, `pathlib_extensions_utils.file_size`, `pathlib_extensions_utils.list_dirs`, `pathlib_extensions_utils.list_files`, `pathlib_extensions_utils.move`, `pathlib_extensions_utils.prepend_text`, `pathlib_extensions_utils.read_json`, `pathlib_extensions_utils.read_toml`, `pathlib_extensions_utils.replace_text`, `pathlib_extensions_utils.walk_files`, `pathlib_extensions_utils.write_json`.
- **Tests:** `tests/test_pathlib_extensions_utils.py` — added 35 tests; imported the new helpers via `pathlib_extensions_utils`.
- **Documentation:** `README.md`/`CHANGELOG.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** feature (additive stdlib wrapper; no behavior change to any existing caller).
- **Validation:** `python -m doctest pathlib_extensions_utils.py` — OK; `python -m pytest tests/test_pathlib_extensions_utils.py` — 35 passed; `make lint` — clean; `make typecheck` — clean (618 files); `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed. No `.github/workflows/**` changes.


## Unreleased

- **Feature — `ssl_utils.pem_to_der()` and `ssl_utils.der_to_pem()` added (`ssl_utils.py`, `tests/test_ssl_utils.py`, `README.md`).** Added validated wrappers around the stdlib :func:`ssl.PEM_cert_to_DER_cert` and :func:`ssl.DER_cert_to_PEM_cert` conversions, which were used by certificate handling but not exposed. `pem_to_der(cert)` accepts a PEM string (``TypeError`` otherwise, ``ValueError`` for empty or invalid PEM) and returns DER bytes; `der_to_pem(der)` accepts bytes-like data (``TypeError`` otherwise) and returns a PEM string. Both are listed in `__all__` with hermetic doctests and covered by `TestPemDerConversion` (stdlib comparison, exact PEM/DER round-trip, `bytearray`/`memoryview` acceptance, parseable output, and `TypeError`/`ValueError` paths). The `README.md` prose for `get_server_certificate` also corrected from "DER-encoded" to PEM-encoded, matching its implementation and tests. Re-embedded via `make refresh-scaffold`. No behavior change to any existing caller.
- **Functions added:** `ssl_utils.pem_to_der`, `ssl_utils.der_to_pem`.
- **Doc corrected:** `README.md` now states `get_server_certificate` returns PEM-encoded bytes.
- **Tests:** `tests/test_ssl_utils.py` — added `TestPemDerConversion` (8 tests) and a `TEST_CERT_PEM` fixture; imported the new helpers via `ssl_utils`.
- **Documentation:** `README.md`/`CHANGELOG.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** feature (additive stdlib wrapper) plus documentation correction (no behavior change to any existing caller).
- **Validation:** `python -m doctest ssl_utils.py` — OK; `python -m unittest tests.test_ssl_utils` — 57 passed; `make lint` — clean; `make typecheck` — clean (614 files); `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; full `python -m unittest discover tests/` — 15675 tests, OK (skipped=6). No `.github/workflows/**` changes.


## Unreleased

- **Feature — `hashlib_utils.new()` generic constructor added (`hashlib_utils.py`, `tests/test_hashlib_utils.py`, `README.md`).** Added a validated wrapper around :func:`hashlib.new` that creates a hash object for an arbitrary algorithm and constructor options, filling the gap left by the re-exported constructors and the `*_hash` helpers. `new(name, data=None, **kwargs)` validates *name* is a string and *data* is bytes-like when provided, then delegates; when *data* is `None` it forwards only the keyword arguments (because `hashlib.new` interprets an explicit `None` as the buffer for BLAKE2). It raises `TypeError` for a non-string name or non-bytes-like data and propagates the stdlib `ValueError` for an unsupported algorithm. Listed in `__all__` with a hermetic doctest and covered by `TestHashlibNew` (all re-exported constructors, BLAKE2 `digest_size` with/without initial data, optional data and incremental `update`, `TypeError` paths, and unknown-algorithm `ValueError`). Updated `README.md` hashlib index/prose. Re-embedded via `make refresh-scaffold`. No behavior change to any existing caller.
- **Functions added:** `hashlib_utils.new`.
- **Tests:** `tests/test_hashlib_utils.py` — added `TestHashlibNew` (5 tests); imported the new helper.
- **Documentation:** `README.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** feature (additive stdlib wrapper; no behavior change to any existing caller).
- **Validation:** `python -m doctest hashlib_utils.py` — OK; `python -m unittest tests.test_hashlib_utils` — 33 passed; `make lint` — clean; `make typecheck` — clean (614 files); `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; full `python -m unittest discover tests/` — green. No `.github/workflows/**` changes.


## Unreleased

- **Feature — `socket_utils.inet_pton()` and `socket_utils.inet_ntop()` documented (`socket_utils.py`, `README.md`, `CHANGELOG.md`, `scaffold.sh` re-embed).** The wrappers added in commit `187264f2` — validated around :func:`socket.inet_pton` and :func:`socket.inet_ntop` with family checks (`AF_INET`/`AF_INET6`), exact packed-length validation (4 bytes for IPv4, 16 for IPv6), and propagation of the stdlib :exc:`OSError` for an invalid address — are now documented. `README.md`'s socket_utils line now lists `inet_pton` and `inet_ntop`, and this entry closes the documentation gap left by the feature commit. This session also added `# audit-ignore: OSError` to the two `Raises:` clauses because `make audit-contracts` flagged that the wrappers document a delegating `OSError` they do not raise directly (the stdlib does). No runtime behavior change. Validation: `make audit-contracts` — 0 issues; `python -m doctest socket_utils.py` — OK; `python -m pytest tests/test_socket_utils.py` — 148 passed, 19 subtests; `make lint` clean; `make typecheck` clean; `python tools/scan_untested.py` clean; `python tools/refresh_scaffold.py --check` in sync after re-embed; full `python -m unittest discover tests/` — 15662 tests, OK (skipped=6). No `.github/workflows/**` changes.

## Unreleased

- **Feature — `socket_utils.inet_aton()` helper added (`socket_utils.py`, `tests/test_socket_utils.py`).** Added a validated wrapper around :func:`socket.inet_aton` that converts a dotted-quad IPv4 string into its packed four-byte form. `inet_aton(ip_string)` validates *ip_string* is a ``str`` (raising ``TypeError`` otherwise) and delegates to the stdlib, which raises :exc:`OSError` for an invalid address; it is listed in `__all__` with a hermetic doctest and covered by a new `TestInetAton` class (known addresses, round-trip with `inet_ntoa`, stdlib comparison, non-string ``TypeError``, and invalid-address ``OSError`` paths) in `tests/test_socket_utils.py`. Also corrected the `inet_ntoa` docstring, which had claimed sixteen-byte IPv6 support that the implementation (and `socket.inet_ntoa`) does not provide. Updated `README.md` socket_utils prose to list `inet_aton`. Re-embedded via `make refresh-scaffold`.
- **Functions added:** `socket_utils.inet_aton`.
- **Doc corrected:** `socket_utils.inet_ntoa` now documents IPv4-only (exactly four bytes) behavior, matching its implementation and tests.
- **Tests:** `tests/test_socket_utils.py` — added `TestInetAton` (5 tests); imported the new helper.
- **Documentation:** `README.md`/`CHANGELOG.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** feature (additive stdlib wrapper) plus documentation correction (no behavior change to any existing caller).
- **Validation:** `python -m doctest socket_utils.py` — OK; `python -m pytest tests/test_socket_utils.py` — green; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; full `python -m unittest discover tests/` — exit 0. No `.github/workflows/**` changes.


## Unreleased

- **Feature — `socket_utils.inet_ntoa()` helper added (`socket_utils.py`, `tests/test_socket_utils.py`).** Added a validated wrapper around :func:`socket.inet_ntoa` that converts a packed IPv4 address into its text form. `inet_ntoa(packed)` validates *packed* is bytes-like and holds exactly four bytes, raising ``TypeError`` otherwise and ``ValueError`` for any other length, then delegates to the stdlib and returns the address string. Listed in `__all__` with a hermetic doctest and covered by a new `TestInetNtoa` class (IPv4 round-trip, stdlib comparison, type/value error paths) in `tests/test_socket_utils.py`. Updated `README.md` socket_utils prose to list `inet_ntoa`. Listed in `__all__`; `scan_untested` stays clean. No behavior change to any caller.
- **Functions added:** `socket_utils.inet_ntoa`.
- **Tests:** `tests/test_socket_utils.py` — added `TestInetNtoa`; imported the new helper.
- **Documentation:** `README.md`/`CHANGELOG.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** feature (additive stdlib wrapper; no behavior change to any existing caller).
- **Validation:** `python -m doctest socket_utils.py` — OK; `python -m pytest tests/test_socket_utils.py` — green; `make lint` — clean; `make typecheck` — Success: no issues found; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; full `python -m unittest discover tests/` — exit 0. No `.github/workflows/**` changes.


## Unreleased

- **Feature — `socket_utils.has_dualstack_ipv6` and `ipaddress_utils.collapse_addresses` added (`socket_utils.py`, `ipaddress_utils.py`, `tests/test_socket_utils.py`, `tests/test_ipaddress_utils.py`).** Added validated wrappers around two public stdlib helpers that were used internally but not exposed: `has_dualstack_ipv6()` reports whether the platform supports dual-stack IPv6 sockets (raising `NotImplementedError` where the stdlib check is unavailable), and `collapse_addresses(addresses)` returns the smallest set of networks covering a sequence of IPv4/IPv6 addresses and networks, merging adjacent/nested entries and converting addresses to `/32` host networks, with `TypeError` for strings/non-iterables/non-address items and `ValueError` for mixed versions. Both are listed in `__all__` with doctests and covered by new `TestHasDualstackIpv6` (delegation True/False, missing-capability `NotImplementedError`, real-platform bool) and `TestCollapseAddresses` (sibling merge, nesting, addresses to `/32`, empty list, generator input, mixed-version `ValueError`, unknown-type/string/non-iterable `TypeError`) cases. Updated `README.md` prose and prepended this entry.
- **Functions added:** `socket_utils.has_dualstack_ipv6`, `ipaddress_utils.collapse_addresses`.
- **Tests:** `tests/test_socket_utils.py` — added `TestHasDualstackIpv6` (4 tests); `tests/test_ipaddress_utils.py` — added `TestCollapseAddresses` (9 tests).
- **Documentation:** `README.md` updated for both modules; re-embedded via `make refresh-scaffold`.
- **Defect class:** feature (additive stdlib wrappers; no behavior change to any existing caller).
- **Validation:** `python -m pytest tests/test_socket_utils.py tests/test_ipaddress_utils.py` — 220 passed, 3 subtests passed; `python -m doctest socket_utils.py ipaddress_utils.py` — OK; full `python -m unittest discover tests/` — 15640 tests, OK (skipped=6); `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed. No `.github/workflows/**` changes.


## Unreleased

- **Maintenance — fixed `make lint` E501 regressions in `signal_utils.py` (`signal_utils.py`, `scaffold.sh`).** The `# audit-ignore: InterruptedError` triage comments added to three `Raises:` entries (`sigwaitinfo`, `sigtimedwait`, `sigwait`) pushed those lines past the 100-char limit, failing `make lint`. Wrapped each onto a 12-space continuation matching the existing `Raises:` convention so every line is under 100 chars. No behavior change; the six `# audit-ignore:` suppressions remain intact and `make audit-contracts` reports 0 issues. Re-embedded via `make refresh-scaffold`.
- **Files changed:** `signal_utils.py`, `scaffold.sh` (re-embedded).
- **Defect class:** maintenance/regression (lint gate red on docstring line length; no runtime behavior change).
- **Validation:** `make lint` — clean; `make typecheck` — Success: no issues found in 614 source files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; `python -m doctest signal_utils.py` — OK; `python -m pytest tests/test_signal_utils.py` — 74 passed. No `.github/workflows/**` changes.


## Unreleased

- **Feature — `signal_utils` signal wrappers added (`signal_utils.py`, `tests/test_signal_utils.py`).** Extended signal coverage with validated wrappers around :func:`signal.setitimer`, :func:`signal.getitimer`, :func:`signal.siginterrupt`, :func:`signal.sigpending`, :func:`signal.sigwaitinfo`, :func:`signal.sigtimedwait`, :func:`signal.sigwait`, :func:`signal.pthread_sigmask`, :func:`signal.pthread_kill`, :func:`signal.raise_signal`, :func:`signal.set_wakeup_fd`, and :func:`signal.pidfd_send_signal`, plus the shared validators `_require_signal_set` and `_require_timeout`. Each validates its arguments (rejecting ``bool`` where an int is required, non-finite or negative timeouts, empty signal sets, invalid signal numbers, and non-string/bytes/``None`` siginfo payloads) raising ``TypeError`` or ``ValueError`` before delegating; unavailable platform functions raise ``AttributeError`` (or ``NotImplementedError`` for ``pidfd_send_signal``). All thirteen are listed in `__all__` with hermetic doctests and covered by new `TestSetitimer`, `TestGetitimer`, `TestSiginterrupt`, `TestSigpending`, `TestWaitFunctions`, `TestPthreadSigmask`, `TestPthreadKill`, `TestRaiseSignal`, `TestSetWakeupFd`, and `TestPidfdSendSignal` classes plus `TestRealSignalPaths` exercising the real platform where safe. Updated `README.md` signal_utils prose and prepended this entry.
- **Functions added:** `signal_utils.setitimer`, `signal_utils.getitimer`, `signal_utils.siginterrupt`, `signal_utils.sigpending`, `signal_utils.sigwaitinfo`, `signal_utils.sigtimedwait`, `signal_utils.sigwait`, `signal_utils.pthread_sigmask`, `signal_utils.pthread_kill`, `signal_utils.raise_signal`, `signal_utils.set_wakeup_fd`, `signal_utils.pidfd_send_signal`.
- **Tests:** `tests/test_signal_utils.py` — added the ten new test classes and imported the new helpers.
- **Documentation:** `README.md`/`CHANGELOG.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** feature (additive signal wrappers; no behavior change to any existing caller).
- **Validation:** `python -m doctest signal_utils.py` — OK; `python -m pytest tests/test_signal_utils.py` — green; `make lint` — clean; `make typecheck` — Success: no issues found in 614 files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; full `python -m pytest tests/` — green. No `.github/workflows/**` changes.


## Unreleased

- **Feature — `difflib_utils.restore()` and `zoneinfo_utils.zoneinfo_reset_tzpath()` helpers added (`difflib_utils.py`, `zoneinfo_utils.py`, `tests/test_difflib_utils.py`, `tests/test_zoneinfo_utils.py`).** Added a validated wrapper around :func:`difflib.restore` that extracts the lines originating from one side of a diff delta (`which` is ``1`` for the first sequence or ``2`` for the second; other values raise `ValueError`, matching the stdlib) and a validated wrapper around :func:`zoneinfo.reset_tzpath` that resets the global IANA timezone search path, accepting a sequence of strings or ``None`` to restore the default and raising `TypeError` for a bare string, non-string entries, or a non-iterable. Both are listed in `__all__` with doctests and covered by new cases in `tests/test_difflib_utils.py` and `TestZoneinfoResetTzpath` in `tests/test_zoneinfo_utils.py` (the latter including a subprocess-based check that a custom path hides ``UTC`` and that resetting to the default restores it). Updated `README.md` prose for both modules and prepended this entry.
- **Functions added:** `difflib_utils.restore`, `zoneinfo_utils.zoneinfo_reset_tzpath`.
- **Tests:** `tests/test_difflib_utils.py` — added import and four `restore` tests; `tests/test_zoneinfo_utils.py` — added imports and four `TestZoneinfoResetTzpath` tests (three in-process validation cases plus one subprocess reset/restore case).
- **Documentation:** `README.md`/`CHANGELOG.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** feature (additive stdlib wrappers; no behavior change to any existing caller).
- **Validation:** `python -m doctest difflib_utils.py zoneinfo_utils.py` — OK; `python -m pytest tests/test_difflib_utils.py tests/test_zoneinfo_utils.py` — 19 passed; `make lint` — clean; `make typecheck` — Success: no issues found in 614 files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed. No `.github/workflows/**` changes.


## Unreleased

- **Feature — `ast_utils.get_source_segment()` helper added (`ast_utils.py`, `tests/test_ast_utils.py`).** Added a validated wrapper around :func:`ast.get_source_segment` that returns the exact source text spanned by a node (including leading indentation when *padded* is true for a multi-line statement), or `None` when the node has no usable location. It validates *source* (`str`), *node* (`ast.AST`), and *padded* (`bool`), raising `TypeError` otherwise. Added to `__all__` with a doctest and covered by new `TestGetSourceSegment` cases (node text, padded vs. non-padded multi-line, missing location, and each `TypeError` path). Updated `README.md` ast_utils prose and prepended this entry.
- **Functions added:** `ast_utils.get_source_segment`.
- **Tests:** `tests/test_ast_utils.py` — added `TestGetSourceSegment` cases and imported the helper.
- **Documentation:** `README.md`/`CHANGELOG.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** feature (additive AST source-segment wrapper; no behavior change to any existing caller).
- **Validation:** `python -m doctest ast_utils.py` — OK; `python -m unittest tests.test_ast_utils` — passed; `make lint` — clean; `make typecheck` — Success: no issues found; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed. No `.github/workflows/**` changes.


## Unreleased

- **Feature — `os_utils.spawnl`/`spawnle`/`spawnlp`/`spawnlpe`/`spawnv`/`spawnve`/`spawnvp`/`spawnvpe` helpers added (`os_utils.py`, `tests/test_os_utils.py`).** Extended process-creation coverage with validated wrappers around the eight `os.spawn*` family entry points: `spawnl`/`spawnle`/`spawnlp`/`spawnlpe` take a variadic argument vector (the `*e` variants use the last element as the environment mapping) and `spawnv`/`spawnve`/`spawnvp`/`spawnvpe` take an explicit argument-vector sequence (the `*e` variants take an environment, and the `*p` variants resolve a bare name through `PATH`). Each validates *mode* (non-negative int, rejecting ``bool``), *file*/*path* (non-empty str), the argument vector (non-empty sequence of str), and the environment (mapping of str to str), raising `TypeError`/`ValueError` before delegating and returning the child's exit status for ``os.P_WAIT`` or the child's process ID for ``os.P_NOWAIT``/``os.P_NOWAITO``; unavailable platforms raise ``NotImplementedError``. All eight are listed in `__all__` with hermetic doctests and covered by new `TestSpawnl`, `TestSpawnle`, `TestSpawnlp`, `TestSpawnlpe`, `TestSpawnv`, `TestSpawnve`, `TestSpawnvp`, and `TestSpawnvpe` classes (mock delegation, real spawn/reap via `waitpid`, invalid arguments, and unavailable platforms). Updated `README.md` os_utils prose to list the new helpers. Re-embedded via `make refresh-scaffold`. No behavior change to any existing caller.
- **Functions added:** `os_utils.spawnl`, `os_utils.spawnle`, `os_utils.spawnlp`, `os_utils.spawnlpe`, `os_utils.spawnv`, `os_utils.spawnve`, `os_utils.spawnvp`, `os_utils.spawnvpe`.
- **Tests:** `tests/test_os_utils.py` — added the eight classes and imported the new helpers.
- **Documentation:** `README.md`/`PROJECT_STATUS.md`/`CHANGELOG.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** feature (additive process-spawning wrappers; no behavior change to any caller).
- **Validation:** `python -m doctest os_utils.py` — OK; `python -m pytest tests/test_os_utils.py` — 875 passed, 2 skipped; `make lint` — clean; `make typecheck` — Success: no issues found in 614 files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; full `python -m pytest tests/` — green. No `.github/workflows/**` changes.


## Unreleased

- **Verification checkpoint advanced to HEAD `a8ccb2cb` (`.kilo/last_verified.checkpoint`).** The durable checkpoint was stale at `585898a8` while HEAD had advanced through the `subprocess_utils` wrapper commit (`12333a2e`) and the CI checkpoint (`a8ccb2cb`). This session ran the full suite (15540 tests, OK, 6 skipped) and `verify_state_delta --full --record-full-suite`, advancing the checkpoint and recording `full_suite_head`; no source behavior changed. Cheap gates re-confirmed clean and no new wrapper gap was identified (the `time` clock-ID family and `socket.create_server` are already wrapped; `os.chroot` is privileged; `os.openat`/`execveat`/`fexecve`/`popen2-4` are unavailable in this environment). No `.github/workflows/**` changes.


## Unreleased

- **Feature — `subprocess_utils.call()`, `subprocess_utils.getoutput()`, `subprocess_utils.getstatusoutput()`, and `subprocess_utils.list2cmdline()` helpers added (`subprocess_utils.py`, `tests/test_subprocess_utils.py`).** Extended subprocess coverage with validated wrappers around :func:`subprocess.call`, :func:`subprocess.getoutput`, :func:`subprocess.getstatusoutput`, and :func:`subprocess.list2cmdline`. `call(cmd, *, timeout=None)` runs a command and returns the exit code without raising on non-zero exit (unlike `check_call`). `getoutput(cmd)` runs a shell command and returns stdout as a string (trailing newline stripped). `getstatusoutput(cmd)` runs a shell command and returns a tuple of `(exit_code, stdout)` (trailing newline stripped). `list2cmdline(seq)` converts a sequence of arguments into a Windows command line string following Microsoft C runtime quoting rules. All four validate their arguments (`TypeError` for invalid types, `ValueError` for non-finite/too-large timeouts) before delegating to the stdlib. All four are listed in `__all__` with hermetic doctests and covered by new `TestCall` (5 tests), `TestGetOutput` (2 tests), `TestGetStatusOutput` (3 tests), and `TestList2Cmdline` (4 tests) classes (stdlib delegation, type/value error paths, and for `list2cmdline` boundary/quoting cases). Updated `README.md` subprocess_utils prose to list the new helpers. Re-embedded via `make refresh-scaffold`. No behavior change to any existing caller.
- **Functions added:** `subprocess_utils.call`, `subprocess_utils.getoutput`, `subprocess_utils.getstatusoutput`, `subprocess_utils.list2cmdline`.
- **Tests:** `tests/test_subprocess_utils.py` — added the four classes and imported the new helpers.
- **Documentation:** `README.md`/`PROJECT_STATUS.md`/`CHANGELOG.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** feature (additive subprocess wrappers; no behavior change to any caller).
- **Validation:** `python -m doctest subprocess_utils.py` — OK; `python -m pytest tests/test_subprocess_utils.py` — 33 passed; `make lint` — clean; `make typecheck` — Success: no issues found in 614 files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; full `python -m pytest tests/` — green. No `.github/workflows/**` changes.


## Unreleased

- **Feature — `os_utils.posix_spawn()`, `os_utils.posix_spawnp()`, and `os_utils.register_at_fork()` helpers added (`os_utils.py`, `tests/test_os_utils.py`).** Extended process-creation coverage with validated wrappers around :func:`os.posix_spawn`, :func:`os.posix_spawnp`, and :func:`os.register_at_fork`. `posix_spawn(path, argv, env, *, file_actions=(), setpgroup=None, resetids=False, setsid=False, setsigmask=(), setsigdef=(), scheduler=...)` executes an explicit program path (no `PATH` search) in a new process and returns the child PID without waiting; `posix_spawnp` is the same but resolves a bare name through the `PATH` in *env*. Both validate *path*/*file* (str), *argv* (sequence of str), *env* (mapping of str to str), *file_actions* (sequence of tuples whose first entry is an integer action), *setpgroup* (non-negative int or `None`), *resetids*/*setsid* (bool), *setsigmask*/*setsigdef* (sequences of non-negative ints), and *scheduler* (a `(policy, os.sched_param)` pair), raising `TypeError`/`ValueError` otherwise, then delegate and return the child PID. `register_at_fork(*, before=None, after_in_parent=None, after_in_child=None)` validates that any supplied callbacks are callable and delegates to the stdlib, raising `NotImplementedError` where unavailable. All three are listed in `__all__` with hermetic doctests and covered by new `TestPosixSpawn` (6 tests), `TestPosixSpawnp` (4 tests), and `TestRegisterAtFork` (4 tests) classes (delegation with mocks, optional-argument pass-through, real child spawn/reap via `waitpid`, and type/value/unavailable paths). Updated `README.md` os_utils prose to list the new helpers. Re-embedded via `make refresh-scaffold`. No behavior change to any existing caller.
- **Functions added:** `os_utils.posix_spawn`, `os_utils.posix_spawnp`, `os_utils.register_at_fork`.
- **Tests:** `tests/test_os_utils.py` — added the three classes and imported the new helpers; added `signal`/`sys` imports.
- **Documentation:** `README.md`/`PROJECT_STATUS.md`/`CHANGELOG.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** feature (additive process-spawning/fork-hook wrappers; no behavior change to any caller).
- **Validation:** `python -m doctest os_utils.py` — OK; `python -m pytest tests/test_os_utils.py` — 846 passed, 2 skipped; `make lint` — clean; `make typecheck` — Success: no issues found in 614 files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; full `python -m pytest tests/` — green. No `.github/workflows/**` changes.


## Unreleased

- **Test coverage for `os_utils.execle()` / `os_utils.execlpe()` (`tests/test_os_utils.py`).** `execle`/`execlpe` were already implemented and listed in `__all__`, but `tests/test_os_utils.py` had no `TestExecle`/`TestExeclpe` classes, so `tools/scan_untested.py` reported both as exported-but-untested callables. This session added `TestExecle` (delegation with variadic argv plus env mapping, invalid file/argv/env-mapping/mapping-value/key `TypeError` paths including the empty-args case, and unavailable-platform `NotImplementedError`) and `TestExeclpe` (same coverage for `os.execlpe`), and imported both helpers. No source-code behavior change; `os_utils.py` retains the `# type: ignore[arg-type]` annotations added in the prior commit. `scan_untested` now reports clean; `scaffold.sh` re-embedded via `make refresh-scaffold` (the embedded `os_utils.py` was stale after the type-ignore commit). No `.github/workflows/**` changes.


## Unreleased

- **Feature — `os_utils.getcwdb()` helper added (`os_utils.py`, `tests/test_os_utils.py`).** Extended process-wait coverage with a validated wrapper around :func:`os.getcwdb` that returns the current working directory as bytes. It validates platform support (raising ``NotImplementedError`` otherwise) and delegates to the stdlib; the returned bytes decode to match :func:`get_cwd`. Listed in ``__all__`` with a hermetic doctest and covered by a new `TestGetcwdb` class (returns bytes, matches get_cwd decoded, unavailable platform) in `tests/test_os_utils.py`. Updated `README.md` os_utils index/prose to list `getcwdb`. Listed in ``__all__`; `scan_untested` stays clean. No behavior change to any caller.
- **Functions added:** `os_utils.getcwdb`.
- **Tests:** `tests/test_os_utils.py` — added `TestGetcwdb` (3 tests); imported the new helper.
- **Defect class:** feature (additive getcwdb wrapper; no behavior change to any caller).
- **Validation:** `python -m doctest os_utils.py` — OK; `python -m unittest tests.test_os_utils.TestGetcwdb` — green; `make lint` — clean; `make typecheck` — Success: no issues found; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; full `python -m unittest discover tests/` — green. No `.github/workflows/**` changes.


## Unreleased

- **Feature — `locale_utils.setlocale()`, `locale_utils.localeconv()`, and `locale_utils.nl_langinfo()` helpers added (`locale_utils.py`, `tests/test_locale_utils.py`).** Extended locale coverage with validated wrappers around :func:`locale.setlocale`, :func:`locale.localeconv`, and :func:`locale.nl_langinfo`. `setlocale(category, locale=None)` sets or queries the locale for *category*, validating *category* is a plain ``int`` (rejecting ``bool``) and *locale* is a ``str``, a tuple of ``str``, or ``None`` (``TypeError`` otherwise), then delegates and returns the new locale setting as a string; passing ``locale=None`` queries the current setting without mutation. `localeconv()` returns the locale conventions dictionary with no arguments. `nl_langinfo(key)` returns locale-specific information for *key*, validating *key* is a plain ``int`` (rejecting ``bool``) (``TypeError`` otherwise), then delegates. All three are listed in `__all__` with hermetic doctests that only query global locale state (no mutation) and are covered by new `TestSetlocale`, `TestLocaleConv`, and `TestNlLanginfo` classes in `tests/test_locale_utils.py` covering stdlib delegation via mock, type errors, tuple locale acceptance, and None-locale query. Updated `README.md` locale_utils index/prose to list the new helpers. Listed in `__all__`; `scan_untested` stays clean. No behavior change to any caller.
- **Functions added:** `locale_utils.setlocale`, `locale_utils.localeconv`, `locale_utils.nl_langinfo`.
- **Tests:** `tests/test_locale_utils.py` — added `TestSetlocale`, `TestLocaleConv`, and `TestNlLanginfo` classes; imported the new helpers.
- **Defect class:** feature (additive locale family wrappers; no behavior change to any caller).
- **Validation:** `python -m doctest locale_utils.py` — OK; `python -m pytest tests/test_locale_utils.py` — green; `make lint` — clean; `make typecheck` — Success: no issues found; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; full `python -m pytest tests/` — green. No `.github/workflows/**` changes.


## Unreleased

- **Feature — `socket_utils.create_server()` helper added (`socket_utils.py`, `tests/test_socket_utils.py`).** Extended server-socket coverage with a validated convenience wrapper around :func:`socket.create_server` that creates a ``SOCK_STREAM`` socket, applies the platform's address-reuse options, binds a ``(host, port)`` address (optionally with the IPv6 ``flowinfo``/``scope_id`` extension), and puts it into listening mode. It validates the address tuple (2 or 4 elements, str host, int port in ``[0, 65535]``, int flowinfo/scope_id when present), that *family* is ``AF_INET``/``AF_INET6``, that *backlog* is a non-negative int or ``None``, and that *reuse_port*/*dualstack_ipv6* are bools, raising ``TypeError``/``ValueError`` otherwise; it also rejects ``dualstack_ipv6`` with a non-``AF_INET6`` family and options the platform does not support. It then delegates to the stdlib and returns the listening socket (the caller closes it). Listed in `__all__` with a hermetic doctest and covered by a new `TestCreateServer` class (ephemeral bind, accept round-trip, list address, IPv6 4-tuple, and type/value/error paths) in `tests/test_socket_utils.py`. Updated `README.md` socket_utils index/prose to list `create_server`. Listed in `__all__`; `scan_untested` stays clean. No behavior change to any caller.
- **Functions added:** `socket_utils.create_server`.
- **Tests:** `tests/test_socket_utils.py` — added `TestCreateServer` (13 tests); imported the new helper.
- **Defect class:** feature (additive server-socket convenience wrapper; no behavior change to any caller).
- **Validation:** `python -m doctest socket_utils.py` — OK; `python -m pytest tests/test_socket_utils.py` — green; `make lint` — clean; `make typecheck` — Success: no issues found; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; full `python -m pytest tests/` — green. No `.github/workflows/**` changes.


## Unreleased

- **Feature — `hashlib_utils.pbkdf2_hmac()`, `hashlib_utils.scrypt()`, `hashlib_utils.shake_128()`, and `hashlib_utils.shake_256()` helpers added (`hashlib_utils.py`, `tests/test_hashlib_utils.py`).** Extended hashing coverage with validated wrappers around :func:`hashlib.pbkdf2_hmac`, :func:`hashlib.scrypt`, :func:`hashlib.shake_128`, and :func:`hashlib.shake_256`. `pbkdf2_hmac(hash_name, password, salt, iterations, dklen=None)` derives a PBKDF2 key; `scrypt(password, salt, n, r, p, *, maxmem=0, dklen=64)` derives a memory-hard key; `shake_128(data, length)` and `shake_256(data, length)` return XOF output. Each validates its arguments (rejecting non-bytes-like passwords/salts and booleans where ints are required with ``TypeError``; rejecting non-positive iteration/length/parameter values with ``ValueError``), delegates to the stdlib, and converts delegated ``ValueError`` cases (unsupported hash, invalid scrypt parameters, memory-limit exceedance) into a clear ``ValueError``. All four are listed in `__all__` with hermetic doctests (RFC 6070 PBKDF2-HMAC-SHA1 vector, SHAKE known-answer digests, stdlib delegation) and covered by new `TestPbkdf2Hmac`, `TestScrypt`, and `TestShake` classes (stdlib comparison, bytearray acceptance, known-answer, type/value errors) in `tests/test_hashlib_utils.py`. Updated `README.md` hashlib index/prose to list the new helpers. Listed in `__all__`; `scan_untested` stays clean. No behavior change to any caller.
- **Functions added:** `hashlib_utils.pbkdf2_hmac`, `hashlib_utils.scrypt`, `hashlib_utils.shake_128`, `hashlib_utils.shake_256`.
- **Tests:** `tests/test_hashlib_utils.py` — added `TestPbkdf2Hmac` (6 tests), `TestScrypt` (4 tests), and `TestShake` (4 tests); imported the new helpers.
- **Documentation:** `README.md`/`PROJECT_STATUS.md`/`CHANGELOG.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** feature (additive hashlib KDF/XOF helpers; no behavior change to any caller).
- **Validation:** `python -m doctest hashlib_utils.py` — OK; `python -m unittest tests.test_hashlib_utils` — 28 passed; `make lint` — clean; `make typecheck` — Success: no issues found in 614 source files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; `python -m unittest discover tests/` — exit 0. No `.github/workflows/**` changes.


## Unreleased

- **Maintenance — restored `make typecheck` to green after the `os_utils` exec* doctest refactor.** Under the installed mypy 2.5.0, HEAD `b6e61ac9` reported six errors: five `list-item`/`dict-item` sub-errors on the mixed-argument `execv`/`execve`/`execvp`/`execvpe` rejection cases (their `# type: ignore[arg-type]` did not cover the inner literal element) plus pre-existing `Any`/return-type issues in `builtins_utils.iterator` (two `Any` returns), `filecmp_utils._Dircmp.phase3` (`AnyStr`/PathLike), and `os_utils.popen` (`_wrap_close` vs `IO[str]`). Added the missing ignore codes, wrapped the three `Any` returns in `cast(Iterator[Any], ...)`, cast the two dircmp paths to `str`, and cast `os.popen` to `IO[str]`; refreshed the embedded scaffold copies. No behavior change to any caller.
- **Files changed:** `tests/test_os_utils.py`, `builtins_utils.py`, `filecmp_utils.py`, `os_utils.py`, `scaffold.sh` (re-embedded).
- **Defect class:** maintenance/regression (typecheck gate red with mypy 2.5.0; no runtime behavior change).
- **Validation:** `make typecheck` — Success: no issues found in 614 source files; `make lint` — clean; `python -m unittest tests.test_os_utils tests.test_builtins_utils tests.test_filecmp_utils` — 861 passed (2 skipped); `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `python -m unittest discover tests/` — exit 0. No `.github/workflows/**` changes.


## Unreleased

- **Feature — `socket_utils.htonl()`, `socket_utils.htons()`, `socket_utils.ntohl()`, `socket_utils.ntohs()` helpers added (`socket_utils.py`, `tests/test_socket_utils.py`).** Extended socket coverage with validated wrappers around :func:`socket.htonl`, :func:`socket.htons`, :func:`socket.ntohl`, and :func:`socket.ntohs` for converting integers between host and network byte order. Each validates its argument is a plain ``int`` (rejecting ``bool``) within the relevant bit width (``TypeError`` otherwise; ``ValueError`` outside ``[0, 65535]`` for the 16-bit functions or ``[0, 2**32 - 1]`` for the 32-bit functions) and then delegates to the stdlib. Listed in `__all__` with hermetic doctests and covered by a new `TestByteOrder` class (round-trip, stdlib comparison, boundary values, type/value errors) in `tests/test_socket_utils.py`. Updated `README.md` socket_utils prose to list the new helpers. Listed in `__all__`; `scan_untested` stays clean. No behavior change to any caller.
- **Functions added:** `socket_utils.htonl`, `socket_utils.htons`, `socket_utils.ntohl`, `socket_utils.ntohs`.
- **Tests:** `tests/test_socket_utils.py` — added `TestByteOrder` (round-trip, stdlib comparison, boundary values, type/value errors); imported the new helpers.
- **Documentation:** `README.md`/`PROJECT_STATUS.md`/`CHANGELOG.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** feature (additive socket byte-order helpers; no behavior change to any caller).
- **Validation:** `python -m doctest socket_utils.py` — OK; `python -m unittest tests.test_socket_utils` — green; `make lint` — clean; `make typecheck` — Success: no issues found in 614 source files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; `python -m unittest discover tests/` — exit 0. No `.github/workflows/**` changes.


## Unreleased

- **Feature — `xml_utils.create_sub_element()` helper added (`xml_utils.py`, `tests/test_xml_utils.py`).** Extended ElementTree coverage with a validated wrapper around :func:`xml.etree.ElementTree.SubElement` that creates a new element with *tag*, optional *text*, and *attributes*, appends it to *parent*, and returns it: `create_sub_element(parent, tag, text=None, **attributes)` validates *parent* is an Element, *tag* is a str, *text* is a str or None, and each attribute name/value is a str (``TypeError`` otherwise), then delegates to :func:`xml.etree.ElementTree.SubElement` and sets *text* when provided. Listed in `__all__` with a hermetic doctest and covered by a new `TestCreateSubElement` class (create-and-append round-trip, tag/text/attribute checks, parent identity, no-text/no-attribute case, type errors) in `tests/test_xml_utils.py`. Updated `README.md` xml_utils prose to list `create_sub_element`. Listed in `__all__`; `scan_untested` stays clean. No behavior change to any caller.
- **Functions added:** `xml_utils.create_sub_element`.
- **Tests:** `tests/test_xml_utils.py` — added `TestCreateSubElement` (create-and-append round-trip, tag/text/attribute checks, parent identity, no-text/no-attribute case, type errors); imported `create_sub_element`.
- **Documentation:** `README.md`/`PROJECT_STATUS.md`/`CHANGELOG.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** feature (additive ElementTree helper; no behavior change to any caller).
- **Validation:** `python -m doctest xml_utils.py` — OK; `python -m unittest tests.test_xml_utils` — green; `make lint` — clean; `make typecheck` — Success: no issues found; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; `python -m unittest discover tests/` — exit 0. No `.github/workflows/**` changes.

## Unreleased

- **Feature — `os_utils.join()`, `os_utils.split()`, `os_utils.splitext()`, `os_utils.normcase()` helpers added (`os_utils.py`, `tests/test_os_utils.py`).** Extended os path coverage with four validated wrappers around :func:`os.path.join`, :func:`os.path.split`, :func:`os.path.splitext`, and :func:`os.path.normcase`. `join(*paths)` joins path components after validating each is a str (``TypeError`` otherwise); `split(path)` divides a path into a ``(head, tail)`` pair; `splitext(path)` separates a path into ``(root, ext)``; `normcase(path)` normalizes path case. Each delegates to its stdlib counterpart, is listed in `__all__`, and has a hermetic doctest. Covered by new `TestJoin`, `TestSplit`, `TestSplitext`, and `TestNormcase` classes (stdlib comparison, edge cases, type errors) in `tests/test_os_utils.py`. Updated `README.md` os_utils prose to list the new helpers. Listed in `__all__`; `scan_untested` stays clean. No behavior change to any caller.
- **Functions added:** `os_utils.join`, `os_utils.split`, `os_utils.splitext`, `os_utils.normcase`.
- **Tests:** `tests/test_os_utils.py` — added `TestJoin`, `TestSplit`, `TestSplitext`, `TestNormcase` (stdlib comparison, edge cases, type errors); imported the new helpers.
- **Documentation:** `README.md`/`PROJECT_STATUS.md`/`CHANGELOG.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** feature (additive os.path helpers; no behavior change to any caller).
- **Validation:** `python -m doctest os_utils.py` — OK; `python -m unittest tests.test_os_utils` — green; `make lint` — clean; `make typecheck` — Success: no issues found in 614 source files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; `python -m unittest discover tests/` — exit 0. No `.github/workflows/**` changes.

- **Feature — `os_utils.ismount()` helper added (`os_utils.py`, `tests/test_os_utils.py`).** Extended os path coverage with a mount-point check: `ismount(path)` returns ``True`` if *path* is the root of a mounted filesystem and ``False`` otherwise. It validates *path* is a str (``TypeError`` otherwise, including ``bool``/``bytes``) and delegates to :func:`os.path.ismount`. Listed in `__all__` with a hermetic doctest and covered by a new `TestIsmount` class (stdlib comparison for a temp directory, ``"/"``, and a missing path; type errors) in `tests/test_os_utils.py`. Updated `README.md` os_utils prose to list `ismount`. Listed in `__all__`; `scan_untested` stays clean. No behavior change to any caller.
- **Functions added:** `os_utils.ismount`.
- **Tests:** `tests/test_os_utils.py` — added `TestIsmount` (stdlib comparison for a temp directory, root, and missing path; type errors); full suite ran green.
- **Documentation:** `README.md`/`PROJECT_STATUS.md`/`CHANGELOG.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** feature (additive os helper; no behavior change to any caller).
- **Validation:** `python -m doctest os_utils.py` — OK; `python -m unittest tests.test_os_utils` — green; `make lint` — clean; `make typecheck` — Success: no issues found in 614 source files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; `python -m unittest discover tests/` — exit 0. No `.github/workflows/**` changes.

- **Feature — `os_utils.relpath()` helper added (`os_utils.py`, `tests/test_os_utils.py`).** Extended os path coverage with a relative-path computation: `relpath(path, start=None)` returns *path* relative to *start* (defaulting to the current directory). It validates *path* is a str and *start* is a str or ``None`` (``TypeError`` otherwise, including ``bool``/``bytes``) and delegates to :func:`os.path.relpath`. Listed in `__all__` with a hermetic doctest and covered by a new `TestRelpath` class (same directory, beneath start, default current directory, absolute start, type errors) in `tests/test_os_utils.py`. Updated `README.md` os_utils prose to list `relpath`. Listed in `__all__`; `scan_untested` stays clean. No behavior change to any caller.
- **Functions added:** `os_utils.relpath`.
- **Tests:** `tests/test_os_utils.py` — added `TestRelpath` (same directory, beneath start via stdlib comparison, default current directory, absolute start via stdlib comparison, type errors); full suite ran green.
- **Documentation:** `README.md`/`PROJECT_STATUS.md`/`CHANGELOG.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** feature (additive os helper; no behavior change to any caller).
- **Validation:** `python -m doctest os_utils.py` — OK; `python -m unittest tests.test_os_utils` — green; `make lint` — clean; `make typecheck` — Success: no issues found in 614 source files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; `python -m unittest discover tests/` — exit 0. No `.github/workflows/**` changes.

- **Feature — `os_utils.islink()` helper added (`os_utils.py`, `tests/test_os_utils.py`).** Extended os path coverage with a symlink check: `islink(path)` returns ``True`` if *path* is a symbolic link (including a broken one whose target is missing) and ``False`` otherwise. It validates *path* is a str (``TypeError`` otherwise, including ``bool``/``bytes``) and delegates to :func:`os.path.islink`. Listed in `__all__` with a hermetic doctest and covered by a new `TestIslink` class (missing path, symlink, broken symlink, regular file/directory, type errors) in `tests/test_os_utils.py`. Updated `README.md` os_utils prose to list `islink`. Listed in `__all__`; `scan_untested` stays clean. No behavior change to any caller.
- **Functions added:** `os_utils.islink`.
- **Tests:** `tests/test_os_utils.py` — added `TestIslink` (false for missing path, true for symlink, true for broken symlink, false for regular file/directory, type errors); full suite ran green.
- **Documentation:** `README.md`/`PROJECT_STATUS.md`/`CHANGELOG.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** feature (additive os helper; no behavior change to any caller).
- **Validation:** `python -m doctest os_utils.py` — OK; `python -m unittest tests.test_os_utils` — green; `make lint` — clean; `make typecheck` — Success: no issues found in 614 source files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; `python -m unittest discover tests/` — exit 0. No `.github/workflows/**` changes.

- **Feature — `os_utils.isabs()` helper added (`os_utils.py`, `tests/test_os_utils.py`).** Extended os path coverage with an absolute-path check: `isabs(path)` returns ``True`` if *path* is an absolute path and ``False`` otherwise. It validates *path* is a str (``TypeError`` otherwise, including ``bool``/``bytes``) and delegates to :func:`os.path.isabs`. Listed in `__all__` with a hermetic doctest and covered by a new `TestIsabs` class (absolute/relative paths, stdlib comparison, type errors) in `tests/test_os_utils.py`. Updated `README.md` os_utils prose to list `isabs`. Listed in `__all__`; `scan_untested` stays clean. No behavior change to any caller.
- **Functions added:** `os_utils.isabs`.
- **Tests:** `tests/test_os_utils.py` — added `TestIsabs` (true for absolute paths, false for relative paths, stdlib comparison, type errors); full suite ran green.
- **Documentation:** `README.md`/`PROJECT_STATUS.md`/`CHANGELOG.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** feature (additive os helper; no behavior change to any caller).
- **Validation:** `python -m doctest os_utils.py` — OK; `python -m unittest tests.test_os_utils` — green; `make lint` — clean; `make typecheck` — Success: no issues found in 614 source files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; `python -m unittest discover tests/` — exit 0. No `.github/workflows/**` changes.

## Unreleased

- **Feature — `os_utils.isdir()` helper added (`os_utils.py`, `tests/test_os_utils.py`).** Extended os path coverage with a single-directory check: `isdir(path)` returns ``True`` if *path* is an existing directory (or a symlink to one) and ``False`` otherwise. It validates *path* is a str (``TypeError`` otherwise, including ``bool``/``bytes``) and delegates to :func:`os.path.isdir`. Listed in `__all__` with a hermetic doctest and covered by a new `TestIsdir` class (missing path, existing directory, file, type errors) in `tests/test_os_utils.py`. Updated `README.md` os_utils prose to list `isdir`. Listed in `__all__`; `scan_untested` stays clean. No behavior change to any caller.
- **Functions added:** `os_utils.isdir`.
- **Tests:** `tests/test_os_utils.py` — added `TestIsdir` (false for missing path, true for existing directory, false for file, type errors); full suite ran green.
- **Documentation:** `README.md`/`PROJECT_STATUS.md`/`CHANGELOG.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** feature (additive os helper; no behavior change to any caller).
- **Validation:** `python -m doctest os_utils.py` — OK; `python -m unittest tests.test_os_utils` — green; `make lint` — clean; `make typecheck` — Success: no issues found in 614 source files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; `python -m unittest discover tests/` — exit 0. No `.github/workflows/**` changes.

- **Feature — `os_utils.isfile()` helper added (`os_utils.py`, `tests/test_os_utils.py`).** Extended os path coverage with a single-file check: `isfile(path)` returns ``True`` if *path* is an existing regular file (or a symlink to one) and ``False`` otherwise. It validates *path* is a str (``TypeError`` otherwise, including ``bool``/``bytes``) and delegates to :func:`os.path.isfile`. Listed in `__all__` with a hermetic doctest and covered by a new `TestIsfile` class (missing path, existing file, directory, type errors) in `tests/test_os_utils.py`. Updated `README.md` os_utils prose to list `isfile`. Listed in `__all__`; `scan_untested` stays clean. No behavior change to any caller.
- **Functions added:** `os_utils.isfile`.
- **Tests:** `tests/test_os_utils.py` — added `TestIsfile` (false for missing path, true for existing file, false for directory, type errors); full suite ran green.
- **Documentation:** `README.md`/`PROJECT_STATUS.md`/`CHANGELOG.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** feature (additive os helper; no behavior change to any caller).
- **Validation:** `python -m doctest os_utils.py` — OK; `python -m unittest tests.test_os_utils` — green; `make lint` — clean; `make typecheck` — Success: no issues found in 614 source files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; `python -m unittest discover tests/` — exit 0. No `.github/workflows/**` changes.

---

## Unreleased

- **Feature — `sqlite3_utils.complete_statement()` helper added (`sqlite3_utils.py`, `tests/test_sqlite3_utils.py`).** Extended SQLite coverage with a validated wrapper around :func:`sqlite3.complete_statement` that reports whether SQL text is a complete statement: `complete_statement(sql)` validates *sql* is a str (``TypeError`` otherwise) and delegates to :func:`sqlite3.complete_statement` without opening a database connection, returning ``True`` for complete, semicolon-terminated statements and ``False`` for incomplete or empty text. Listed in `__all__` with a hermetic doctest and covered by a new `TestCompleteStatement` class (complete statements, incomplete statements, type errors) in `tests/test_sqlite3_utils.py`. Updated `README.md` sqlite3_utils prose to list `complete_statement`. Listed in `__all__`; `scan_untested` stays clean. No behavior change to any caller.
- **Functions added:** `sqlite3_utils.complete_statement`.
- **Tests:** `tests/test_sqlite3_utils.py` — added `TestCompleteStatement` (complete statements, incomplete statements, type errors); full suite ran green.
- **Documentation:** `README.md`/`PROJECT_STATUS.md`/`CHANGELOG.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** feature (additive sqlite3 helper; no behavior change to any caller).
- **Validation:** `python -m doctest sqlite3_utils.py` — OK; `python -m unittest tests.test_sqlite3_utils` — green; `make lint` — clean; `make typecheck` — Success: no issues found; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; `python -m unittest discover tests/` — exit 0. No `.github/workflows/**` changes.

---

## Unreleased

- **Feature — `tarfile_utils.tarfile_read_member()` helper added (`tarfile_utils.py`, `tests/test_tarfile_utils.py`).** Extended tar archive coverage with a single-member content reader: `tarfile_read_member(archive, member)` reads the contents of *member* from the tar archive at *archive* and returns them as ``bytes``. It validates *archive* is a str or Path and *member* is a non-empty str (``TypeError`` otherwise; ``ValueError`` for an empty value), opens the archive with ``r:*``, and delegates to :meth:`tarfile.TarFile.extractfile`; a missing member raises ``KeyError`` and a non-tar archive raises ``tarfile.TarError`` (``# audit-ignore:`` on the delegating call). A hermetic doctest builds a one-member archive in a ``TemporaryDirectory`` and reads it back as ``b'hello'``. Added four `TestTarfileUtilsBoundary` tests (content round-trip, missing-member ``KeyError``, non-archive ``TarError``, and type/value ``TypeError``/``ValueError`` paths) to `tests/test_tarfile_utils.py` and imported `tarfile_read_member`. Listed in `__all__`; `scan_untested` stays clean. No behavior change to any caller.
- **Functions added:** `tarfile_utils.tarfile_read_member`.
- **Tests:** `tests/test_tarfile_utils.py` — added 4 tests; full suite ran green.
- **Documentation:** `README.md`/`PROJECT_STATUS.md`/`CHANGELOG.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** feature (additive tarfile helper; no behavior change to any caller).
- **Validation:** `python -m doctest tarfile_utils.py` — OK; `python -m unittest tests.test_tarfile_utils` — 11 passed; `make lint` — clean; `make typecheck` — Success: no issues found; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; `python -m unittest discover tests/` — exit 0. No `.github/workflows/**` changes.

---

## Unreleased

- **Feature — `zipfile_utils.extract_member()` helper added (`zipfile_utils.py`, `tests/test_zipfile_utils.py`).** Extended ZIP archive coverage with a single-member extraction helper: `extract_member(path, member, dest=".")` extracts one member named *member* from the archive at *path* into *dest* (defaulting to the current directory) and returns ``None``. It validates *path*/*dest* are str or Path and non-empty and *member* is a non-empty str (``TypeError`` otherwise; ``ValueError`` for an empty value), then delegates to :meth:`zipfile.ZipFile.extract`; a missing member raises ``KeyError`` and a non-ZIP archive raises ``BadZipFile`` (``# audit-ignore:`` on the delegating call). A hermetic doctest builds a two-member archive in a ``TemporaryDirectory`` and extracts one member. Added `TestExtractMember` (8 tests: single/nested member extraction, Path acceptance for path and dest, type/value error paths, missing-member ``KeyError``, non-ZIP ``BadZipFile``) to `tests/test_zipfile_utils.py` and imported `extract_member` and `zipfile`. Listed in `__all__`; `scan_untested` stays clean. No behavior change to any caller.
- **Functions added:** `zipfile_utils.extract_member`.
- **Tests:** `tests/test_zipfile_utils.py` — added `TestExtractMember` (8 tests); full suite ran green.
- **Documentation:** `README.md`/`PROJECT_STATUS.md`/`CHANGELOG.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** feature (additive zipfile helper; no behavior change to any caller).
- **Validation:** `python -m doctest zipfile_utils.py` — OK; `python -m unittest tests.test_zipfile_utils` — 25 passed; `make lint` — clean; `make typecheck` — Success: no issues found in 614 source files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; `python -m unittest discover tests/` — exit 0. No `.github/workflows/**` changes.

---

## Unreleased

- **Feature — `shutil.register_unpack_format()`/`shutil.unregister_unpack_format()` helpers added to `shutil_utils.py` (`shutil_utils.py`, `tests/test_shutil_utils.py`).** Extended shutil unpack coverage with validated wrappers around :func:`shutil.register_unpack_format` and :func:`shutil.unregister_unpack_format`: `register_unpack_format(name, extensions, function, extra_args=None, description='')` registers an unpack format after validating *name* is a non-empty str, *extensions* is a sequence of str, *function* is callable, *extra_args* is a sequence of (name, value) pairs or None, and *description* is a str (``TypeError`` otherwise; ``ValueError`` for an empty name); `unregister_unpack_format(name)` removes a registered format, validating *name* is a str (``TypeError`` otherwise) and raising ``KeyError`` for an unknown format. Both delegate to the stdlib, are listed in `__all__`, and have hermetic doctests that register then unregister a test format (net-zero registry mutation). Added `TestUnpackFormatRegistration` (6 tests: register/unregister round-trip, name/extensions/type/extra_args/description ``TypeError`` paths, valid extra_args acceptance, ``TypeError`` for non-str unregister name, ``KeyError`` for unknown format) to `tests/test_shutil_utils.py` and imported both helpers. Listed in `__all__`; `scan_untested` stays clean. No behavior change to any caller.
- **Functions added:** `shutil_utils.register_unpack_format`, `shutil_utils.unregister_unpack_format`.
- **Tests:** `tests/test_shutil_utils.py` — added `TestUnpackFormatRegistration` (6 tests); full suite ran green.
- **Documentation:** `README.md`/`PROJECT_STATUS.md`/`CHANGELOG.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** feature (additive shutil helper; no behavior change to any caller).
- **Validation:** `python -m doctest shutil_utils.py` — OK; `python -m unittest tests.test_shutil_utils` — green; `make lint` — clean; `make typecheck` — Success: no issues found; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; `python -m unittest discover tests/` — exit 0. No `.github/workflows/**` changes.

---

## Unreleased

- **Feature — `shutil.register_archive_format()`/`shutil.unregister_archive_format()` helpers added to `shutil_utils.py` (`shutil_utils.py`, `tests/test_shutil_utils.py`).** Extended shutil archive coverage with validated wrappers around :func:`shutil.register_archive_format` and :func:`shutil.unregister_archive_format`: `register_archive_format(name, function, extra_args=None, description='')` registers an archive format after validating *name* is a non-empty str, *function* is callable, *extra_args* is a sequence of (name, value) pairs or None, and *description* is a str (``TypeError`` otherwise; ``ValueError`` for an empty name); `unregister_archive_format(name)` removes a registered format, validating *name* is a str (``TypeError`` otherwise) and raising ``KeyError`` for an unknown format. Both delegate to the stdlib, are listed in `__all__`, and have hermetic doctests that register then unregister a test format (net-zero registry mutation). Added `TestArchiveFormatRegistration` (6 tests: register/unregister round-trip, name/type/extra_args/description ``TypeError`` paths, valid extra_args acceptance, ``TypeError`` for non-str unregister name, ``KeyError`` for unknown format) to `tests/test_shutil_utils.py` and imported both helpers. Listed in `__all__`; `scan_untested` stays clean. No behavior change to any caller.
- **Functions added:** `shutil_utils.register_archive_format`, `shutil_utils.unregister_archive_format`.
- **Tests:** `tests/test_shutil_utils.py` — added `TestArchiveFormatRegistration` (6 tests); full suite ran green.
- **Documentation:** `README.md`/`PROJECT_STATUS.md`/`CHANGELOG.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** feature (additive shutil helper; no behavior change to any caller).
- **Validation:** `python -m doctest shutil_utils.py` — OK; `python -m unittest tests.test_shutil_utils` — green; `make lint` — clean; `make typecheck` — Success: no issues found; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; `python -m unittest discover tests/` — exit 0. No `.github/workflows/**` changes.

---

## Unreleased

- **Feature — `shutil.get_terminal_size()` helper added to `shutil_utils.py` (`shutil_utils.py`, `tests/test_shutil_utils.py`).** Extended shutil coverage with a terminal size wrapper: `get_terminal_size(fallback=None)` returns the terminal dimensions as an :class:`os.terminal_size` named tuple with positive integer `columns` and `lines` attributes, delegating to :func:`shutil.get_terminal_size` after validating *fallback* is an ``(int, int)`` pair (rejecting ``bool`` via exact type checks). Default fallback is ``(80, 24)``. A hermetic doctest asserts ``isinstance(..., os.terminal_size)`` and positive columns/lines. Added `TestGetTerminalSize` (6 tests: positive ints, fallback mock, explicit fallback pass-through, string fallback ``TypeError``, short tuple ``TypeError``, bool element ``TypeError``) to `tests/test_shutil_utils.py` and imported `get_terminal_size`. Listed in `__all__`; `scan_untested` stays clean. No behavior change to any caller.
- **Functions added:** `shutil_utils.get_terminal_size`.
- **Tests:** `tests/test_shutil_utils.py` — added `TestGetTerminalSize` (6 tests); full suite ran green.
- **Documentation:** `README.md`/`PROJECT_STATUS.md`/`CHANGELOG.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** feature (additive shutil helper; no behavior change to any caller).
- **Validation:** `python -m doctest shutil_utils.py` — OK; `python -m unittest tests.test_shutil_utils` — green; `make lint` — clean; `make typecheck` — Success: no issues found; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; `python -m unittest discover tests/` — exit 0. No `.github/workflows/**` changes.

---

## Unreleased

- **Feature — `os.path.commonpath()` helper added to `os_utils.py` (`os_utils.py`, `tests/test_os_utils.py`).** Extended os path coverage with a longest-common-sub-path wrapper: `commonpath(paths)` returns the longest common sub-path shared by a sequence of paths (component-wise, unlike `commonprefix` which compares character by character), delegating to :func:`os.path.commonpath` after validating *paths* is a non-``str``/``bytes`` sequence of strings (``TypeError`` otherwise); an empty sequence or mixed absolute/relative inputs raise ``ValueError`` (``# audit-ignore: ValueError``). A hermetic doctest uses only fixed literal paths. Added `TestCommonpath` (8 tests: shared path, relative paths, single path, empty sequence, bare-string/bytes/non-sequence/non-str-element ``TypeError`` paths) to `tests/test_os_utils.py` and imported `commonpath`. Listed in `__all__`; `scan_untested` stays clean. No behavior change to any caller.
- **Functions added:** `os_utils.commonpath`.
- **Tests:** `tests/test_os_utils.py` — added `TestCommonpath` (8 tests); full suite ran green.
- **Documentation:** `README.md`/`PROJECT_STATUS.md`/`CHANGELOG.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** feature (additive os helper; no behavior change to any caller).
- **Validation:** `python -m doctest os_utils.py` — OK; `python -m unittest tests.test_os_utils` — green; `make lint` — clean; `make typecheck` — Success: no issues found; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; `python -m unittest discover tests/` — exit 0. No `.github/workflows/**` changes.

---

## Unreleased

- **Feature — `os.path.expanduser()` helper added to `os_utils.py` (`os_utils.py`, `tests/test_os_utils.py`).** Extended os path coverage with a tilde-expansion wrapper: `expanduser(path)` replaces an initial ``~``/``~user`` component with the named user's home directory (unknown user names left unchanged), delegating to :func:`os.path.expanduser` after validating *path* is a string (``TypeError`` otherwise). Unlike `expand_path`, it does not expand environment variables or make the path absolute; unlike `expandvars`, it does not touch ``$var`` references. A hermetic doctest uses plain/absolute literal paths plus comparisons against the stdlib result for ``~`` (no ``os.environ`` mutation). Added `TestExpanduser` (5 tests: ``~`` expansion and ``~/``-prefixed expansion under a patched ``HOME``, named-user stdlib comparison, plain/absolute/empty paths, ``TypeError`` for invalid types) to `tests/test_os_utils.py` and imported `expanduser`. Listed in `__all__`; `scan_untested` stays clean. No behavior change to any caller.
- **Functions added:** `os_utils.expanduser`.
- **Tests:** `tests/test_os_utils.py` — added `TestExpanduser` (5 tests); full suite 15339 ran (6 skipped).
- **Documentation:** `README.md`/`PROJECT_STATUS.md`/`CHANGELOG.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** feature (additive os helper; no behavior change to any caller).
- **Validation:** `python -m doctest os_utils.py` — OK; `python -m unittest tests.test_os_utils` — 735 ran (2 skipped); `make lint` — clean; `make typecheck` — Success: no issues found in 614 source files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; `python -m unittest discover tests/` — exit 0 (15339 ran, 6 skipped). No `.github/workflows/**` changes.

---
## Unreleased

- **Feature — `os.path.commonprefix()` helper added to `os_utils.py` (`os_utils.py`, `tests/test_os_utils.py`).** Extended os path coverage with a longest-common-prefix wrapper: `commonprefix(paths)` returns the longest common character-wise leading substring shared by a sequence of paths (unlike `get_common_path`, which operates on path components), delegating to :func:`os.path.commonprefix` after validating *paths* is a non-``str``/``bytes`` sequence of strings (``TypeError`` otherwise); an empty sequence returns ``""``. A hermetic doctest uses only fixed literal paths. Added `TestCommonprefix` (9 tests: shared prefix, two paths, no shared prefix, empty sequence, single path, bare-string/bytes/non-sequence/non-str-element ``TypeError`` paths) to `tests/test_os_utils.py` and imported `commonprefix`. Listed in `__all__`; `scan_untested` stays clean. No behavior change to any caller.
- **Functions added:** `os_utils.commonprefix`.
- **Tests:** `tests/test_os_utils.py` — added `TestCommonprefix` (9 tests); full suite 15334 ran (6 skipped).
- **Documentation:** `README.md`/`PROJECT_STATUS.md`/`CHANGELOG.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** feature (additive os helper; no behavior change to any caller).
- **Validation:** `python -m doctest os_utils.py` — OK; `python -m unittest tests.test_os_utils` — 730 ran (2 skipped); `make lint` — clean; `make typecheck` — Success: no issues found in 614 source files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; `python -m unittest discover tests/` — exit 0 (15334 ran, 6 skipped). No `.github/workflows/**` changes.

---
## Unreleased

- **Feature — `os.path.expandvars()` helper added to `os_utils.py` (`os_utils.py`, `tests/test_os_utils.py`).** Extended os path coverage with an environment-variable expansion wrapper: `expandvars(path)` replaces ``$var``/``${var}`` references with their values from the process environment (unknown variables left unchanged), delegating to :func:`os.path.expandvars` after validating *path* is a string (``TypeError`` otherwise). Unlike `expand_path`, it does not expand ``~`` or make the path absolute. A hermetic doctest uses only a plain path, an unknown variable name, and a comparison against the stdlib result (no ``os.environ`` mutation). Added `TestExpandvars` (5 tests: ``$var`` expansion, ``${var}`` expansion, unknown variable left unchanged, plain/empty path, ``TypeError`` for invalid types) to `tests/test_os_utils.py` and imported `expandvars`. Listed in `__all__`; `scan_untested` stays clean. No behavior change to any caller.
- **Functions added:** `os_utils.expandvars`.
- **Tests:** `tests/test_os_utils.py` — added `TestExpandvars` (5 tests); full suite 15322 ran (6 skipped).
- **Documentation:** `README.md`/`PROJECT_STATUS.md`/`CHANGELOG.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** feature (additive os helper; no behavior change to any caller).
- **Validation:** `python -m doctest os_utils.py` — OK; `python -m unittest tests.test_os_utils` — 718 ran (2 skipped); `make lint` — clean; `make typecheck` — Success: no issues found in 614 source files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; `python -m unittest discover tests/` — exit 0 (15322 ran, 6 skipped). No `.github/workflows/**` changes.

---
## Unreleased

- **Feature — `os.path.normpath()` helper added to `os_utils.py` (`os_utils.py`, `tests/test_os_utils.py`).** Extended os path coverage with a path-normalization wrapper: `normpath(path)` collapses redundant separators and up-level references (``.``/``..``) without resolving symlinks or making the path absolute, delegating to :func:`os.path.normpath` after validating *path* is a string (``TypeError`` otherwise). A hermetic doctest uses only fixed literal paths. Added `TestNormpath` (5 tests: separator collapsing, dot/dotdot resolution, absolute path, empty string, ``TypeError`` for invalid types) to `tests/test_os_utils.py` and imported `normpath`. Listed in `__all__`; `scan_untested` stays clean. No behavior change to any caller.
- **Functions added:** `os_utils.normpath`.
- **Tests:** `tests/test_os_utils.py` — added `TestNormpath` (5 tests); full suite ran green.
- **Documentation:** `README.md`/`PROJECT_STATUS.md`/`CHANGELOG.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** feature (additive os helper; no behavior change to any caller).
- **Validation:** `python -m doctest os_utils.py` — OK; `python -m unittest tests.test_os_utils` — green; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; `python -m unittest discover tests/` — exit 0. No `.github/workflows/**` changes.

---
## Unreleased

- **Feature — `os.path.lexists()` helper added to `os_utils.py` (`os_utils.py`, `tests/test_os_utils.py`).** Extended os coverage with a symlink-aware existence check: `lexists(path)` returns ``True`` when *path* exists, including broken symbolic links (unlike `os.path.exists` which returns ``False`` for a dangling symlink). Delegates to :func:`os.path.lexists` after validating *path* is a string (``TypeError`` otherwise). A hermetic doctest uses only fixed paths under ``tempfile.TemporaryDirectory``. Added `TestLexists` (existing file, broken symlink, nonexistent path, ``TypeError`` for invalid types) to `tests/test_os_utils.py` and imported `lexists`. Listed in `__all__`; `scan_untested` stays clean. No behavior change to any caller.
- **Functions added:** `os_utils.lexists`.
- **Tests:** `tests/test_os_utils.py` — added `TestLexists` (4 tests); full suite 15312 ran (6 skipped).
- **Documentation:** `PROJECT_STATUS.md`/`CHANGELOG.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** feature (additive os helper; no behavior change to any caller).
- **Validation:** `python -m doctest os_utils.py` — OK (406 tests); `python -m pytest tests/test_os_utils.py` — 706 passed (2 skipped); `make lint` — clean; `make typecheck` — Success: no issues found in 614 source files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; `python -m unittest discover tests/` — exit 0 (15312 ran, 6 skipped). No `.github/workflows/**` changes.

---
## Unreleased

- **Feature — `pathlib.is_within()` helper added to `pathlib_utils.py` (`pathlib_utils.py`, `tests/test_pathlib_utils.py`).** Extended pathlib coverage with a directory-containment check: `is_within(parent, child)` returns ``True`` when *child* is *parent* or any descendant beneath it, delegating to :meth:`pathlib.Path.is_relative_to` after validating both arguments are ``str`` or :class:`Path` (``TypeError`` otherwise). A hermetic doctest uses only fixed absolute paths, so it does not touch ``os.environ`` or process-global state. Added `test_is_within` to `tests/test_pathlib_utils.py` (child beneath parent, child equals parent, child outside parent, string paths accepted, ``TypeError`` for invalid types) and imported `is_within`. Listed in `__all__`; `scan_untested` stays clean. No behavior change to any caller.
- **Functions added:** `pathlib_utils.is_within`.
- **Tests:** `tests/test_pathlib_utils.py` — added `test_is_within`; `python -m pytest tests/test_pathlib_utils.py` — 90 passed.
- **Documentation:** `PROJECT_STATUS.md`/`CHANGELOG.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** feature (additive pathlib helper; no behavior change to any caller).
- **Validation:** `python -m doctest pathlib_utils.py` — OK (90 tests); `python -m pytest tests/test_pathlib_utils.py` — 90 passed; `make lint` — clean; `make typecheck` — Success: no issues found in 614 source files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; `python -m unittest discover tests/` — exit 0 (15308 ran, 6 skipped). No `.github/workflows/**` changes.

---
## Unreleased

- **Maintenance — doctest temp-path hermeticity `for`-line creation with loop-body `finally` (`tests/test_doctests.py`).** Closed the highest-value remaining probed false positive handed over last session: a creation on the `for` line itself (`for fd, path in [tempfile.mkstemp()]:`, `for tmpdir in [tempfile.mkdtemp()]:`, `for fh in [tempfile.NamedTemporaryFile(delete=False)]:`) whose cleanup `try`/`finally` is nested as the first statement of the loop body was flagged because the creation line sits outside that `try` and `_finally_cleanup_targets()` only credited lines strictly inside a `try`. It now also credits the governing `for` line when the `try` opens the loop body — the nearest preceding non-blank/non-comment example line is a `for` target line at a smaller indent holding exactly one guarded creation (counted by the new `_creation_call_count()` helper) — unioning that `finally`'s cleanup kinds onto the `for` line so the existing per-kind target checks (distinct fd/path targets, aliases, `.name` forms) decide exemption unchanged. The credit is withheld when a statement precedes the `try` in the body (the resource sits unprotected until the `try` is entered), when the `try` is nested under another body statement (conditional or inner `for`), when the `try` has no `finally`, or when the `for` line creates more than one resource (later ones are created eagerly, before earlier iterations clean up, so an abort leaks them). Flipped the pinned `test_flags_mkstemp_for_target_finally_inside_loop` to an allows-test and added 13 tests (`mkdtemp`/`delete=False`/single-pair/starred/alias/outer-`try` inside-loop forms allowed; other-variable, swapped, partial, preceding-statement, conditional-`try`, and two-creations forms flagged); `TestDoctestHermeticity` grows from 243 to 256 tests (258 in the module). A repo-wide sweep confirmed no doctest example uses a `for`-line creation, so no example conversions were needed. No behavior change to any caller (test guard + docstrings only).
- **Functions added:** none (test guard only).
- **Tests:** `tests/test_doctests.py` — flipped 1 pinned test and added 13 new tests for `for`-line creations cleaned by a loop-body `finally`; all 256 hermeticity tests pass (258 in the module); full suite 15308 ran (6 skipped).
- **Documentation:** `PROJECT_STATUS.md`/`CHANGELOG.md`/`.kilo/next_task.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** maintenance (doctest-hermeticity guard precision; no behavior change).
- **Validation:** `python -m unittest tests.test_doctests.TestDoctestHermeticity` — 256 passed; `python -m unittest tests.test_doctests` — 258 passed; `make test` (delta-aware; selected `tests.test_doctests`) — exit 0; `python -m unittest discover tests/` — exit 0 (15308 ran, 6 skipped); `make lint` — clean; `make typecheck` — Success: no issues found in 614 source files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed. No `.github/workflows/**` changes.

---
## Unreleased

- **Maintenance — doctest temp-path hermeticity underscore-separated `mkstemp()` subscripts (`tests/test_doctests.py`).** Closed the highest-value remaining probed false positive handed over last session: `pair[0_0]`/`pair[0_1]` cleanups were flagged because both subscript regexes captured only `[+-]?\s*\d+` with no underscores. `_SUBSCRIPTED_NAME_RE`/`_SUBSCRIPTED_NAME_SEARCH_RE` now capture `[+-]?\s*\d(?:_?\d)*` (digits with single underscores between them) and `_subscript_index_text()` strips underscores before stripping the sign and leading zeros, so values canonicalise without materialising them: `0_0` → `0`, `0_1`/`+0_1` → `1`, `-0_1` → `-1`, `-0_2` → `-2`, `0_2` → `2`, `1_0` → `10`. Canonicalisation remains by value only (never length-dependent equivalence, so `-0_1` stays `-1`), preserving starred semantics: `rest[0_0]` is the one-element path for `fd, *rest`, while `rest[0_1]`/`rest[1_0]` and out-of-range `pair[1_0]`/`pair[0_2]`/`pair[-0_3]` still flag; invalid placements (`pair[0__0]`, trailing `pair[0_]`) match neither regex and still flag. Because all subscript consumers route through `_subscript_index_text()`, the forms work in cleanup arguments, compound expressions, variable aliases, whole-pair aliases, attribute names, and sole-starred targets. Added 18 tests (underscore/negative/plus/spaced/compound/variable-alias/whole-alias/attribute/sole-starred allowed; swapped, multi-digit, `0_2`, negative out-of-range, double/trailing underscore, and starred out-of-range flagged); `TestDoctestHermeticity` grows from 225 to 243 tests (245 in the module). A repo-wide sweep confirmed no doctest example uses an underscore-separated subscript, so no example conversions were needed. No behavior change to any caller (test guard + docstrings only).
- **Functions added:** none (test guard only).
- **Tests:** `tests/test_doctests.py` — 18 new tests for underscore-separated `mkstemp()` subscripts; all 243 hermeticity tests pass (245 in the module); full suite 15295 ran (6 skipped).
- **Documentation:** `PROJECT_STATUS.md`/`CHANGELOG.md`/`.kilo/next_task.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** maintenance (doctest-hermeticity guard precision; no behavior change).
- **Validation:** `python -m unittest tests.test_doctests.TestDoctestHermeticity` — 243 passed; `python -m unittest tests.test_doctests` — 245 passed; `make test` (delta-aware; selected `tests.test_doctests`) — exit 0; `python -m unittest discover tests/` — exit 0 (15295 ran, 6 skipped); `make lint` — clean; `make typecheck` — Success: no issues found in 614 source files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed. No `.github/workflows/**` changes.

---
## Unreleased

- **Maintenance — doctest temp-path hermeticity second level of a later chained unpacking (`tests/test_doctests.py`).** Closed the highest-value remaining probed false positive handed over last session: `pair = tempfile.mkstemp()` then `fd, path = alias = pair` allowed cleanup via `fd`/`path` but not via `alias[0]`/`alias[1]`. `_expand_creation_targets()` read only the first level of a later chained assignment (`_assignment_levels(content)[0]`); it now classifies *every* level the way `_creation_targets()` classifies a creation-line chain — an unpacking level seeds its element names via `_element_seeds_for_level()`, and a single plain level holds the whole pair so its subscript forms are seeds (registered in `subscript_by_whole`, so a still later `alias2 = alias` carries them through). This also seeds the second unpacking of `fd, path = x, y = pair`, an alias-first chain (`alias = fd, path = pair`), starred-plus-alias chains (`fd, *rest = alias = pair`), multiple whole-alias levels, and attribute aliases (`self.alias`), and it tightens the alias-first form so `fd[0]`/`path[1]` no longer count (they were seeded as whole-pair subscripts when the first level was single — probed). The new `_assignment_rhs()` helper returns the text after the final chain level's `=` instead of after the first `=`, so later chain targets are not mistaken for operands: without it, a rescan saw `x`/`y` in the "right-hand side" of `fd, path = x, y = pair` and the bare-alias branch polluted the fd targets with every chained name (probed: swapped `os.close(y)`/`os.unlink(x)` wrongly passed). Added 16 tests (alias subscripts and negative equivalents, mixed `fd` + `alias[1]`, starred+alias via `rest[0]` and via `alias[1]`, alias-first via `fd`/`path` and via subscripts, second unpacking `x`/`y`, two whole aliases, transitive `alias2`, attribute alias allowed; swapped alias, bare alias (both chain orders), out-of-range `alias[2]`, and swapped second unpacking flagged); `TestDoctestHermeticity` grows from 209 to 225 tests (227 in the module). A repo-wide sweep confirmed no doctest example uses a chained later unpacking (the only `>>>` lines containing two `=` are string literals in `ast_utils`/`code_utils`/`symtable_utils`), so no example conversions were needed. No behavior change to any caller (test guard + docstrings only).
- **Functions added:** none (test guard only).
- **Tests:** `tests/test_doctests.py` — 16 new tests for the second level of a later chained unpacking; all 225 hermeticity tests pass (227 in the module); full suite 15277 ran (6 skipped).
- **Documentation:** `PROJECT_STATUS.md`/`CHANGELOG.md`/`.kilo/next_task.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** maintenance (doctest-hermeticity guard precision; no behavior change).
- **Validation:** `python -m unittest tests.test_doctests.TestDoctestHermeticity` — 225 passed; `python -m unittest tests.test_doctests` — 227 passed; `make test` (delta-aware; selected `tests.test_doctests`) — exit 0; `python -m unittest discover tests/` — exit 0 (15277 ran, 6 skipped); `make lint` — clean; `make typecheck` — Success: no issues found in 614 source files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed. No `.github/workflows/**` changes.

---
## Unreleased

- **Feature — `os.unlink()` wrapper added to `os_utils.py` (`os_utils.py`, `tests/test_os_utils.py`).** Closed a real gap in the os wrapper coverage: `os.unlink()` (remove a file or link) was the only common `os` path-removal function missing from `os_utils.__all__` alongside the already-wrapped `os.remove()`/`os.rmdir()`. Added `unlink(path)` with string validation (`TypeError` for a non-str including `bool`), delegation to `os.unlink`, a hermetic `tempfile.TemporaryDirectory` doctest, and `TestUnlink` (unlinks a file, `TypeError` for non-str, `FileNotFoundError` for a missing path). Listed in `__all__` and covered by tests so `scan_untested` stays clean. No behavior change to any caller.
- **Functions added:** `os_utils.unlink`.
- **Tests:** `tests/test_os_utils.py` — added `TestUnlink` (3 tests); imported `unlink`.
- **Documentation:** `PROJECT_STATUS.md`/`CHANGELOG.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** feature (additive os wrapper; no behavior change to any caller).
- **Validation:** `python -m unittest tests.test_os_utils.TestUnlink` — 3 passed; `python -m doctest os_utils.py` — 401 passed; `make lint` — clean; `make typecheck` — Success: no issues found; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `python -m unittest discover tests/` — exit 0. No `.github/workflows/**` changes.

---
## Unreleased

- **Maintenance — doctest temp-path hermeticity explicit-plus/zero-padded `mkstemp()` subscripts (`tests/test_doctests.py`).** Closed the integer-literal hole handed over last session: `pair[+0]`/`pair[+1]` and `pair[00]`/`pair[01]` cleanups were flagged because `_SUBSCRIPTED_NAME_RE`/`_SUBSCRIPTED_NAME_SEARCH_RE` captured only `-?\s*[012]` and written forms were compared verbatim. Both regexes now capture `[+-]?\s*\d+` (any magnitude, spaced sign included) and `_subscript_index_text()` canonicalises by integer value — `+0`/`00`/`-0` → `0`, `+1`/`01` → `1`, `-01` → `-1`, `002` → `2`, `010` → `10` — by stripping sign and leading zeros directly (equivalent to `str(int(...))` for digit literals, and safe on a contrived multi-thousand-digit literal instead of hitting the int-string digit limit; probed: a 5000-digit subscript flags rather than crashing). Canonicalisation is by value only, not length-dependent equivalence (`-1` is never folded onto `1`/`0`), so starred semantics are preserved: `rest[+0]`/`rest[00]`/`rest[-0]`/`rest[-01]` name the one-element starred path for `fd, *rest`, while `rest[01]`/`rest[+1]`/`rest[10]` satisfy neither target; multi-digit magnitudes flag by value (`pair[10]`, `pair[+2]`, `pair[-03]`). `_subscript_forms()` no longer emits a separate `-0` form (canonical `0` covers it) and `_expand_creation_targets()` canonicalises subscript seeds. Added 21 tests (single-variable plus/padded/padded-negative/spaced-plus allowed, plus compound/whole-alias/variable-alias allowed, swapped plus/padded and multi-digit/plus out-of-range flagged; trailing-starred plus/padded/padded-negative allowed and plus/padded/multi-digit out-of-range flagged; leading-starred padded allowed/out-of-range flagged; sole-starred padded allowed; later-starred padded allowed/out-of-range flagged); `TestDoctestHermeticity` grows from 168 to 189 tests (191 in the module). A repo-wide sweep confirmed no doctest example uses a plus/zero-padded subscript, so no example conversions were needed. No behavior change to any caller (test guard + docstrings only).
- **Functions added:** none (test guard only).
- **Tests:** `tests/test_doctests.py` — 21 new tests for explicit-plus/zero-padded `mkstemp()` subscripts; all 189 hermeticity tests pass (191 in the module); full suite 15238 ran (6 skipped).
- **Documentation:** `PROJECT_STATUS.md`/`CHANGELOG.md`/`.kilo/next_task.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** maintenance (doctest-hermeticity guard precision; no behavior change).
- **Validation:** `python -m unittest tests.test_doctests.TestDoctestHermeticity` — 189 passed; `python -m unittest tests.test_doctests` — 191 passed; `make test` (delta-aware; selected `tests.test_doctests`) — exit 0; `python -m unittest discover tests/` — exit 0 (15238 ran, 6 skipped); `make lint` — clean; `make typecheck` — Success: no issues found in 614 source files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed. No `.github/workflows/**` changes.

## Unreleased

- **Maintenance — doctest temp-path hermeticity starred `mkstemp()` unpacking targets (`tests/test_doctests.py`).** Closed the starred-unpacking hole handed over last session: `fd, *rest = tempfile.mkstemp()` cleaned via `os.close(fd)` + `os.unlink(rest[0])` was flagged because `_ASSIGNED_NAMES_RE` could not match `*rest`, so the creation was classified anonymous. Binding recognition is now structured: `_parse_target_list()`/`_assignment_levels()` parse each level of a (possibly chained) assignment into `(name, starred)` pairs — parenthesised and list-bracket targets and spaced stars (`* rest`) included — and `_element_seeds_for_level()` maps plain and starred targets onto the fd/path elements of the two-element `mkstemp()` pair (trailing star: `rest[0]`/`rest[-1]`/`rest[-0]` are the path; leading star: they are the fd; sole star `*rest,`: the pair subscripts; a star left with no elements, `a, *rest, path`, seeds nothing). `_creation_targets()` classifies every chain level that way and treats a walrus name that is not itself an unpacking target as binding the whole pair. Subscript indices are now kept in written (whitespace-stripped) form with equivalence expanded at seed time by `_subscript_forms(name, index, length)`, replacing the `-2`→`0`/`-1`→`1` normalization, which would have collided `rest[-1]` (path, one-element list) with the out-of-range `rest[1]`; `_target_names()`, `_expr_target_names()`, and `_expand_creation_targets()` route through the written form, and whole-value aliases now carry a *set* of written subscripts (`rest_alias[-1]` follows `rest[-1]`; `rest_alias[1]` still flags). `_expand_creation_targets()` also handles a later starred unpacking (`fd, *rest = pair`, `*rest, path = pair`). Added 29 tests (trailing/leading/sole starred allowed, negative and `-0` forms, swapped and out-of-range (`rest[1]`, `rest[-2]`) flagged, bare `rest` flagged, element/whole aliases, spaced, parenthesised, list, attribute, compound, empty-star allowed/flagged, later starred unpacking allowed/swapped flagged, starred-then-chain, walrus pair); `TestDoctestHermeticity` grows from 139 to 168 tests (170 in the module). A repo-wide sweep confirmed no doctest example uses a starred unpacking (the sole `>>>` temp creation is still the assigned `tmpdir` in `importlib_resources_utils.as_file`; the `mkstemp()` calls in `io_utils`/`tempfile_utils` are real code, not example lines), so no example conversions were needed. No behavior change to any caller (test guard + docstrings only).
- **Functions added:** none (test guard only).
- **Tests:** `tests/test_doctests.py` — 29 new tests for starred `mkstemp()` unpacking targets; all 168 hermeticity tests pass (170 in the module); full suite 15217 ran (6 skipped).
- **Documentation:** `PROJECT_STATUS.md`/`CHANGELOG.md`/`.kilo/next_task.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** maintenance (doctest-hermeticity guard precision; no behavior change).
- **Validation:** `python -m unittest tests.test_doctests.TestDoctestHermeticity` — 168 passed; `python -m unittest tests.test_doctests` — 170 passed; `make test` (delta-aware; selected `tests.test_doctests`) — exit 0; `python -m unittest discover tests/` — exit 0 (15217 ran, 6 skipped); `make lint` — clean; `make typecheck` — Success: no issues found in 614 source files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed. No `.github/workflows/**` changes.

## Unreleased

- **Maintenance — doctest temp-path hermeticity negative `mkstemp()` subscript targets (`tests/test_doctests.py`).** Closed the non-literal-subscript precision hole handed over last session: a single-variable `mkstemp()` cleaned via the equivalent negative literals (`os.close(pair[-2])` + `os.unlink(pair[-1])`) was flagged (safe false positive), as were mixed/spaced/compound/alias/walrus/attribute negative forms. `_SUBSCRIPTED_NAME_RE`/`_SUBSCRIPTED_NAME_SEARCH_RE` now capture an optional-sign in-range literal (`-?\s*[012]`, so `pair[ -2 ]`/`pair[- 1]` match while `pair[10]`/`pair[01]` never do), and the new `_normalized_subscript_index()` helper maps `-2`→`0`, `-1`→`1`, `-0`→`0` (whitespace ignored); out-of-range literals (`2`, `-3`) return `None` and satisfy neither target. `_target_names()`, `_expr_target_names()`, and `_expand_creation_targets()` route through the helper, so negative forms normalize to the canonical positive fd/path targets in cleanup arguments, compound expressions, alias right-hand sides, whole-pair aliases, and walrus/attribute names. Non-literal subscripts (`pair[i]`) intentionally still satisfy neither target (the index cannot be resolved statically) — now pinned by a test. Added 12 tests (negative allowed/swapped flagged, mixed, `-0`, spaced, compound, alias, whole-pair alias, walrus, attribute; variable and out-of-range flagged); `TestDoctestHermeticity` grows from 127 to 139 tests (141 in the module). A repo-wide sweep confirmed no doctest example uses a negative subscript (the sole creation is still the assigned `tmpdir` in `importlib_resources_utils.as_file`), so no example conversions were needed. No behavior change to any caller (test guard + docstrings only).
- **Functions added:** none (test guard only).
- **Tests:** `tests/test_doctests.py` — 12 new tests for negative/right-sized `mkstemp()` subscripts; all 139 hermeticity tests pass (141 in the module); full suite 15188 ran (6 skipped).
- **Documentation:** `PROJECT_STATUS.md`/`CHANGELOG.md`/`.kilo/next_task.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** maintenance (doctest-hermeticity guard precision; no behavior change).
- **Validation:** `python -m unittest tests.test_doctests.TestDoctestHermeticity` — 139 passed; `python -m unittest tests.test_doctests` — 141 passed; `make test` (delta-aware; selected `tests.test_doctests`) — exit 0; `python -m unittest discover tests/` — exit 0 (15188 ran, 6 skipped); `make lint` — clean; `make typecheck` — Success: no issues found in 614 source files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed. No `.github/workflows/**` changes.

## Unreleased

- **Maintenance — doctest temp-path hermeticity chained-assignment precision completed (`tests/test_doctests.py`).** Closed the chained-assignment hole in `_assigned_names()`/`_creation_targets()`: `x = y = tempfile.mkstemp()` cleaned via `y[0]`/`y[1]` was flagged but via `x[0]`/`x[1]` passed because the regex captured only the first target before the first `=`. `_assigned_names()` now iterates through chained `=` (stopping at `==` or augmented assignments) and returns every bound target; `_creation_targets()` propagates chained targets past a leading tuple unpacking (`fd, path = x = y = ...`) so `x[0]`/`x[1]` and `y[0]`/`y[1]` are valid fd/path seeds. Added 12 tests (two-way chain via either name, three-way chain, tuple-then-chain via `fd`/`path` and subscripts, attribute chain, walrus chain; swapped/bare flagged); `TestDoctestHermeticity` grows from 115 to 127 tests (129 in the module). A repo-wide sweep confirmed no doctest example uses a chained `mkstemp()` creation (the sole creation is the assigned `tmpdir` in `importlib_resources_utils.as_file`), so no example conversions were needed. No behavior change to any caller (test guard + docstring only).
- **Functions added:** none (test guard only).
- **Tests:** `tests/test_doctests.py` — 12 new tests for chained-assignment `mkstemp()` cleanup; all 127 hermeticity tests pass (129 in the module); full suite 15176 ran (6 skipped).
- **Documentation:** `PROJECT_STATUS.md`/`CHANGELOG.md`/`.kilo/next_task.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** maintenance (doctest-hermeticity guard precision; no behavior change).
- **Validation:** `python -m unittest tests.test_doctests.TestDoctestHermeticity` — 127 passed; `python -m unittest tests.test_doctests` — 129 passed; `make test` (delta-aware; selected `tests.test_doctests`) — exit 0; `python -m unittest discover tests/` — exit 0 (15176 ran, 6 skipped); `make lint` — clean; `make typecheck` — Success: no issues found in 614 source files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed. No `.github/workflows/**` changes.

## Unreleased

- **Maintenance — doctest temp-path hermeticity single-variable `mkstemp()` subscript targets completed (`tests/test_doctests.py`).** Completed the single-variable `mkstemp()` precision work: the prior session's first implementation (`pair[0]`/`pair[1]` kept distinct from bare `pair`) landed without tests for the remaining binding forms, and probing found three holes. `_creation_targets()` now distinguishes a genuine tuple unpacking (`fd, path = ...`, detected from the assignment targets alone) from `x = (pair := tempfile.mkstemp())`, which binds both names to the same pair — previously classified as tuple unpacking, so subscript cleanup via either name was wrongly flagged and a bare swapped `os.close(x)`/`os.unlink(pair)` was wrongly allowed; each binding now contributes its own `name[0]` fd and `name[1]` path seeds. `_expand_creation_targets()` carries a subscript seed through whole-pair aliases (`alias = pair` contributes `alias[0]`/`alias[1]`, while bare `alias` still cleans neither) and through a later unpacking (`fd, path = pair`, including via an alias, contributes only `fd`/`path` respectively, so swapped cleanup still flags). `_expr_target_names()` normalizes spaced subscripts (`pair[ 0 ]`), and `_target_names()` includes normalized subscripted names from compound expressions, so `os.close(int(pair[0]))` and `Path(pair[1]).unlink()` name their targets. Added 12 tests (walrus+assignment allowed via either name, swapped/bare flagged; attribute `self.pair` allowed/swapped flagged; whole-pair alias and later unpacking allowed/swapped flagged; spaced subscript and compound allowed); `TestDoctestHermeticity` grows from 103 to 115 tests (117 in the module; the prior session's 7 single-variable tests brought it from 96 to 103). A repo-wide sweep confirmed no doctest example uses a single-variable `mkstemp()` (the sole creation is the assigned `tmpdir` in `importlib_resources_utils.as_file`), so no example conversions were needed. No behavior change to any caller (test guard only).
- **Functions added:** none (test guard only).
- **Tests:** `tests/test_doctests.py` — 12 new tests for walrus+assignment, attribute, whole-pair alias, later-unpacking, spaced-subscript, and compound single-variable `mkstemp()` cleanup; all 115 hermeticity tests pass (117 in the module); full suite 15164 ran (6 skipped).
- **Documentation:** `PROJECT_STATUS.md`/`CHANGELOG.md`/`.kilo/next_task.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** maintenance (doctest-hermeticity guard precision; no behavior change).
- **Validation:** `python -m unittest tests.test_doctests.TestDoctestHermeticity` — 115 passed; `python -m unittest tests.test_doctests` — 117 passed; `make test` (delta-aware; selected `tests.test_doctests`) — exit 0; `python -m unittest discover tests/` — exit 0 (15164 ran, 6 skipped); `make lint` — clean; `make typecheck` — Success: no issues found in 614 source files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed. No `.github/workflows/**` changes.

## Unreleased

- **Maintenance — doctest temp-path hermeticity attribute/walrus bindings completed (`tests/test_doctests.py`).** Finished the `_creation_targets()` attribute/walrus binding recognition landed by the prior sessions (which added no tests for the new forms): `_assigned_names()` now unions a walrus target with any assignment targets on the same line, so `x = (tmpdir := tempfile.mkdtemp())` seeds both `x` and `tmpdir` instead of only `x` (a `finally` cleaning up `tmpdir` was wrongly flagged before). Added `_expr_target_names()`: a bare identifier or dotted name used as a cleanup argument or alias right-hand side now contributes only itself rather than its bare components, so `shutil.rmtree(other.tmpdir)` no longer exempts a plain `tmpdir = tempfile.mkdtemp()` creation and `alias = self.tmpdir` no longer aliases a plain `tmpdir` (both wrongly exempted through `_target_names()` splitting dotted names); compound expressions keep the previous extraction. Wired into `_cleanup_targets_in_line()` and `_expand_creation_targets()`; updated the `_creation_targets()` and `hermeticity_violations()` docstrings. Added 18 tests mirroring the existing anonymous/named cases — attribute variable/alias cleanup allowed, other-attribute and bare-name cleanup of an attribute creation flagged, alias-of-other-attribute and dotted-other cleanup of a plain creation flagged, uncleaned attribute creation flagged, `delete=False` attribute `.name` unlink allowed/flagged variants, `with ... as self.fh` allowed, `mkstemp()` attribute fd/path cleanup allowed and swapped flagged, walrus cleaned/other/uncleaned/aliased cases, and both names of `x = (tmpdir := ...)` cleaned by either name allowed; `TestDoctestHermeticity` grows from 78 to 96 tests. A repo-wide sweep confirmed no doctest example binds a creation via an attribute or walrus target (the sole creation is the assigned `tmpdir` in `importlib_resources_utils.as_file`), so no example conversions were needed. No behavior change to any caller (test guard + docstrings only).
- **Functions added:** none (test guard + docstrings only).
- **Tests:** `tests/test_doctests.py` — 18 new tests for attribute/walrus temp bindings and dotted-name cleanup precision; all 96 hermeticity tests pass (98 in the module); full suite 15145 passed (6 skipped).
- **Documentation:** `PROJECT_STATUS.md`/`CHANGELOG.md`/`.kilo/next_task.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** maintenance (doctest-hermeticity guard precision/completion; no behavior change).
- **Validation:** `python -m unittest tests.test_doctests.TestDoctestHermeticity` — 96 passed; `python -m unittest tests.test_doctests` — 98 passed; `make test` (delta-aware; selected `tests.test_doctests`) — OK; `python -m unittest discover tests/` — exit 0 (15145 ran, 6 skipped); `make lint` — clean; `make typecheck` — Success: no issues found in 614 source files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed. No `.github/workflows/**` changes.

## Unreleased

- **Maintenance — `test_wait3` isolation flake fixed (`tests/test_os_utils.py`).** `TestWait3.test_wait3_returns_child_pid_status_and_rusage` spawned `subprocess.Popen([sys.executable, "-c", "pass"])` and then asserted a single `wait3(0)` returned that child's pid, but `wait3(0)` reaps *any* child, so in a full-process `unittest discover` run it returned an earlier test's unreaped zombie first (the repository's only full-suite failure, proven pre-existing last session: identical on clean HEAD and passing in isolation). The test now loops `wait3(0)` (bounded at 100 iterations), discarding stray pids — their `Popen` objects tolerate an externally reaped child — and asserts status/rusage only for the matching pid, then calls `proc.poll()` so the `Popen` object learns of the external reap instead of emitting a `ResourceWarning` at garbage collection. Verified against a deliberately planted unreaped zombie child: the fixed test passes where the old single-call assertion would have compared the stray's pid. No behavior change to any caller (test only).
- **Functions added:** none (test only).
- **Tests:** `tests/test_os_utils.py` — `TestWait3` passes in isolation (5 tests) and in the full discover run; no new test count change.
- **Documentation:** `PROJECT_STATUS.md`/`CHANGELOG.md`/`.kilo/next_task.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** maintenance (test-isolation flake: any-child reap racing an earlier test's zombie).
- **Validation:** `python -m unittest tests.test_os_utils.TestWait3` — 5 passed; planted-zombie reproduction — passed; `make test` (delta-aware; selected `tests.test_os_utils`, 701 tests) — OK; `python -m unittest discover tests/` — exit 0 after re-embed (15127 ran, 6 skipped; before re-embed the only failures were the 3 expected scaffold-sync failures for the changed test file); `make lint` — clean; `make typecheck` — Success: no issues found in 614 source files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed. No `.github/workflows/**` changes.

## Unreleased

- **Maintenance — doctest temp-path hermeticity anonymous creations always flagged (`tests/test_doctests.py`).** Removed the anonymous-creation fallback from the temp-path guard added last session: `_kind_cleans_target()` previously returned `True` for a creation with no statically determinable variable (no assignment target or `with ... as` binding) whenever the enclosing `finally` performed a cleanup of the right kind on *any* variable. Since an anonymous creation discards its path/fd, no `finally` variable can actually clean it up, so empty targets now never count as cleaned — anonymous `mkdtemp()`/`delete=False`/`mkstemp()` lines are flagged even when the `finally` `rmtree`s/`unlink`s/`close`s some other variable (for `mkstemp()` both the fd and path targets are empty). Added 4 tests (`test_flags_anonymous_mkdtemp_with_finally_rmtree`, `test_flags_anonymous_delete_false_with_finally_unlink`, `test_flags_anonymous_mkstemp_with_finally_cleanup`, `test_flags_delete_false_with_without_as_binding`); `TestDoctestHermeticity` grows from 74 to 78 tests. A repo-wide sweep before starting confirmed the only doctest example line creating a temp resource is still the assigned `tmpdir = tempfile.mkdtemp()` in `importlib_resources_utils.as_file` (cleaned by `rmtree(tmpdir)` in its `finally`), so no example conversions were needed and the repo-wide assertion stays green. Updated the module and `hermeticity_violations()` docstrings to state that anonymous creations are always flagged. No behavior change to any caller (test guard + docstring only).
- **Functions added:** none (test guard + docstring only).
- **Tests:** `tests/test_doctests.py` — 4 new tests for anonymous creations; all 78 hermeticity tests pass (80 in the module).
- **Documentation:** `PROJECT_STATUS.md`/`CHANGELOG.md`/`.kilo/next_task.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** maintenance (doctest-hermeticity guard precision; no behavior change).
- **Validation:** `python -m unittest tests.test_doctests.TestDoctestHermeticity` — 78 passed; `make test` (delta-aware; selected `tests.test_doctests`) — OK; `python -m unittest discover tests/` — 15127 ran, 1 pre-existing failure (`test_wait3_returns_child_pid_status_and_rusage` test-isolation flake; passes in isolation and reproduces identically on clean HEAD `414bb400` without this change: 15123 ran, same 1 failure, 6 skipped — the +4 delta is this session's new tests); `make lint` — clean; `make typecheck` — Success: no issues found in 614 source files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed. No `.github/workflows/**` changes.

## Unreleased

- **Maintenance — scaffold re-embed (`scaffold.sh`).** Re-embedded two stale copies into `scaffold.sh` after the `os_utils.py` and `tests/test_os_utils.py` embeds had gone stale: `openpty` was added to `os_utils.py` and its `__all__`/import block, and `tests/test_os_utils.py` gained `TestOpenpty` plus a correctly sorted `initgroups` import (restoring the import order the stale embed had broken). No source or test behavior changes — only the generator embeds were refreshed. Restores `tests.test_scaffold_sync`, `tests.test_refresh_scaffold`, and `python tools/refresh_scaffold.py --check` to green.
- **Functions added:** none (re-embed only).
- **Tests:** `tests/test_scaffold_sync.py` and `tests/test_refresh_scaffold.py` pass after re-embed; `python tools/refresh_scaffold.py --check` — all embedded copies in sync.
- **Documentation:** `PROJECT_STATUS.md`/`CHANGELOG.md`/`.kilo/next_task.md` updated.
- **Defect class:** maintenance (stale scaffold embed; no behavior change to any caller).
- **Validation:** `make lint` — clean; `make typecheck` — Success: no issues found in 614 source files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — all embedded copies in sync; `python -m unittest tests.test_scaffold_sync tests.test_refresh_scaffold tests.test_public_api tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Maintenance — doctest global-state hermeticity extended process-global mutator coverage (`tests/test_doctests.py`).** Extended `_PROCESS_STATE_KIND_RES` in `global_state_mutation_violations()` with five new process-global mutators that have a symmetric same-call restore: `os.umask`, `signal.signal`, `locale.setlocale`, `threading.stack_size`, `socket.setdefaulttimeout`. Added 15 tests (flags-without-finally, allows-with-matching-finally, and flags-with-unrelated-finally per kind); `TestDoctestHermeticity` grows from 51 to 66 tests. A repo-wide sweep found zero doctest example lines using any of these mutators, so the repo-wide `test_no_repository_doctest_mutates_global_state_without_finally` assertion stays green with no example conversions needed. No behavior change to any caller (test guard + docstring only).
- **Functions added:** none (test guard + docstring only).
- **Tests:** `tests/test_doctests.py` — 15 new tests for the five new mutator kinds; all 66 hermeticity tests pass; full suite 15113 passed (5 skipped).
- **Documentation:** `PROJECT_STATUS.md`/`CHANGELOG.md`/`.kilo/next_task.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** maintenance (doctest-hermeticity guard coverage; no behavior change).
- **Validation:** `python -m unittest tests.test_doctests.TestDoctestHermeticity` — 66 passed; `python -m unittest tests.test_doctests tests.test_env_utils tests.test_os_utils tests.test_scaffold_sync tests.test_public_api` — OK (828 tests, 1 skipped); `python -m unittest discover tests/` — 15113 passed (5 skipped); `make lint` — clean; `make typecheck` — Success: no issues found in 614 source files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed. No `.github/workflows/**` changes.

## Unreleased

- **Maintenance — doctest environ hermeticity `patch.dict` scoping and per-variable `finally` restore (`tests/test_doctests.py`).** Tightened `environ_mutation_violations()`, the last docstring-level exemption among the three hermeticity guards: it previously returned clean for a whole docstring when any `patch.dict(os.environ, ...)` line appeared anywhere, and accepted a success-path `del`/`pop`/`unset_env*` restore. A mutation is now safe only when it sits lexically inside a `with patch.dict(os.environ, ...)` block (`_patch_dict_scoped_lines()`: lines indented deeper than the `with`, until dedent) or inside the `try` whose `finally` body removes/restores that same variable (`_finally_environ_restored_vars()` extracts per-variable names from enclosing `finally` bodies via the new `_environ_mutation()` classifier, unioned across enclosing `try` constructs so an outer `finally` can restore an inner mutation); `finally`-body restoration lines themselves are exempt, while a success-path `del`/`pop`/`unset_*`, an unrelated-variable `finally` restore, or a mutation before/after the `patch.dict` block is flagged. `environ.clear()` remains flagged unless inside a `patch.dict` block. Replaced `test_allows_environ_assignment_restored_by_del` and `test_allows_environ_assignment_restored_by_unset_helper` with success-path-flagging variants and added `test_allows_environ_assignment_restored_by_del_in_finally`, `test_allows_environ_assignment_restored_by_unset_in_finally`, `test_allows_environ_assignment_restored_by_outer_finally`, `test_flags_environ_assignment_restored_by_unrelated_finally`, `test_flags_environ_assignment_with_restore_inside_try_body`, `test_allows_mutating_helper_inside_patch_dict`, `test_flags_environ_assignment_after_patch_dict_block`, and `test_flags_environ_assignment_before_patch_dict_block`; `TestDoctestHermeticity` grows from 43 to 51 tests. A repo-wide sweep before starting confirmed the only environ-mutating example lines in the repository (`env_utils` `ensure_env`; `os_utils` `set_env_var`/`unset_env_var`) already sit inside `patch.dict` blocks, so the repo-wide assertion stays green with no example conversions needed. No behavior change to any caller (test guard + docstring only).
- **Functions added:** none (test guard + docstring only).
- **Tests:** `tests/test_doctests.py` — `patch.dict` lexical scoping and per-variable `finally` restore for the environ guard; 8 net new tests (8 added, 2 replaced); all 51 hermeticity tests pass; full suite 15094 passed (5 skipped).
- **Documentation:** `PROJECT_STATUS.md`/`CHANGELOG.md`/`.kilo/next_task.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** maintenance (doctest-hermeticity guard precision; no behavior change).
- **Validation:** `python -m unittest tests.test_doctests.TestDoctestHermeticity` — 51 passed; `python -m unittest tests.test_doctests tests.test_env_utils tests.test_os_utils tests.test_scaffold_sync tests.test_public_api` — OK (813 tests, 1 skipped); `python -m unittest discover tests/` — 15094 passed (5 skipped); `make lint` — clean; `make typecheck` — Success: no issues found in 614 source files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed. No `.github/workflows/**` changes.

## Unreleased

- **Maintenance — doctest temp-path hermeticity per-resource `finally` matching for `mkdtemp()` (`tests/test_doctests.py`, `importlib_resources_utils.py`).** Extended the `delete=False`/`mkstemp()` per-resource `finally` matching to `mkdtemp()`: `hermeticity_violations()` previously exempted a `mkdtemp()` line when any `rmtree` existed anywhere in the docstring, even on the success path or in an unrelated/later construct. A `mkdtemp()` creation (now detected with `\bmkdtemp\s*\(`, so calls with arguments and the `tempfile_utils.mkdtemp` wrapper are covered) is exempted only when it sits inside the `try` whose `finally` body performs a `rmtree` cleanup; `_finally_cleanup_kinds()` gained a `"rmtree"` kind, unioned across enclosing `try` constructs so an outer `finally` can remove an inner directory. Replaced `test_allows_mkdtemp_with_rmtree_cleanup` with `test_flags_mkdtemp_with_success_path_rmtree_only` and added `test_allows_mkdtemp_with_finally_rmtree_cleanup`, `test_flags_mkdtemp_with_argument_without_finally_cleanup`, `test_flags_mkdtemp_inside_try_without_finally_rmtree`, `test_flags_mkdtemp_inside_try_with_unrelated_finally`, `test_flags_mkdtemp_after_try_finally_with_rmtree`, and `test_allows_mkdtemp_removed_by_outer_finally`; `TestDoctestHermeticity` grows from 37 to 43 tests. Converted the sole repo-wide usage it flagged: the `importlib_resources_utils.as_file` doctest moved `tempfile.mkdtemp()` and all package setup inside the `try` whose `finally` removes `sys.path` and `rmtree`s the directory, so a failing example no longer leaks it. No behavior change to any caller (test guard + docstring example only).
- **Functions added:** none (test guard + doctest example only).
- **Tests:** `tests/test_doctests.py` — per-resource `finally` matching for `mkdtemp()`; 6 net new tests (7 added, 1 replaced); all 43 hermeticity tests pass; full suite 15086 passed (5 skipped).
- **Documentation:** `PROJECT_STATUS.md`/`CHANGELOG.md`/`.kilo/next_task.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** maintenance (doctest-hermeticity guard precision; no behavior change).
- **Validation:** `python -m unittest tests.test_doctests.TestDoctestHermeticity` — 43 passed; `python -m unittest tests.test_doctests tests.test_importlib_resources_utils tests.test_scaffold_sync tests.test_public_api` — OK; `python -m doctest importlib_resources_utils.py` — OK; `python -m unittest discover tests/` — 15086 passed (5 skipped); `make lint` — clean; `make typecheck` — Success: no issues found in 614 source files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed. No `.github/workflows/**` changes.

## Unreleased

- **Maintenance — doctest temp-path hermeticity per-file `finally` matching (`tests/test_doctests.py`).** Strengthened `hermeticity_violations()` so a `delete=False` or `mkstemp()` creation is exempted only when it sits inside the `try` whose `finally` body actually cleans up the created resource: `delete=False` needs an `os.unlink`/`os.remove`/`.unlink()` cleanup in the `finally`; `mkstemp()` needs both `os.close` and `os.unlink`/`os.remove` cleanup. A `finally` that exists but does not clean up the specific resource no longer exempts the line; lines outside any `try`/`finally` are always flagged. Modeled the `try`/`finally` block parsing on `global_state_mutation_violations()`, with cleanup kinds (`unlink`, `close`) unioned across enclosing `try` constructs. Added 5 tests (`test_flags_delete_false_inside_try_without_finally_unlink`, `test_flags_delete_false_inside_try_with_unrelated_finally`, `test_flags_mkstemp_inside_try_without_finally_close`, `test_flags_mkstemp_inside_try_without_finally_unlink`, `test_allows_delete_false_restored_by_outer_finally`) and moved the two existing "allows" tests to place the creation inside the `try`. `TestDoctestHermeticity` grows from 32 to 37 tests; the repo-wide `test_no_repository_doctest_uses_shared_temp_locations` assertion stays green with no example conversions needed. No behavior change to any caller (test guard + docstring only).
- **Functions added:** none (test guard + docstring only).
- **Tests:** `tests/test_doctests.py` — per-file `finally` matching for `delete=False`/`mkstemp()`; 5 new tests; all 39 hermeticity tests pass; full suite 15080 passed (5 skipped).
- **Documentation:** `PROJECT_STATUS.md`/`CHANGELOG.md`/`.kilo/next_task.md` updated; will re-embed via `make refresh-scaffold`.
- **Defect class:** maintenance (doctest-hermeticity guard precision; no behavior change).
- **Validation:** `python -m unittest tests.test_doctests` — 39 passed; `python -m unittest discover tests/` — 15080 passed (5 skipped); `make lint` — clean; `make typecheck` — Success: no issues found in 614 source files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Maintenance — doctest global-state hermeticity per-variable `finally` matching (`tests/test_doctests.py`).** Strengthened `global_state_mutation_violations()` so a mutation inside a `try` is exempted only when the matching `finally` restores that specific state variable. Split the mutator pattern into per-variable kinds (`_PROCESS_STATE_KIND_RES`: cwd grouping `chdir`/`fchdir`, `sys.path`, `settrace`, `setprofile`, `setrecursionlimit`, `set_int_max_str_digits`, `setswitchinterval`) with a `_process_state_kinds()` helper; restored kinds are unioned across enclosing `try` constructs so an outer `finally` can restore an inner mutation. A repo-wide sweep found only 13 mutation lines (all already correctly restored, including `fchdir` restored by `chdir(original)` — hence the cwd grouping), so no example conversions were needed. Added 4 tests (`test_flags_global_state_mutation_not_restored_by_matching_finally`, `test_allows_each_mutation_restored_by_matching_finally`, `test_allows_fchdir_restored_by_chdir_in_finally`, `test_allows_mutation_restored_by_outer_finally`); `TestDoctestHermeticity` grows from 28 to 32 tests. No behavior change to any caller (test logic only).
- **Functions added:** none (test guard + docstring only).
- **Tests:** `tests/test_doctests.py` — per-variable `finally` matching; 4 new tests; all 32 hermeticity tests pass; full suite 15075 passed (5 skipped).
- **Documentation:** `PROJECT_STATUS.md`/`CHANGELOG.md`/`.kilo/next_task.md` updated; will re-embed via `make refresh-scaffold`.
- **Defect class:** maintenance (doctest-hermeticity guard precision; no behavior change).
- **Validation:** `python -m unittest tests.test_doctests.TestDoctestHermeticity` — 32 passed; `python -m unittest discover tests/` — 15075 passed (5 skipped); `make lint` — clean; `make typecheck` — Success: no issues found in 614 source files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Maintenance — doctest global-state hermeticity try-scoped check (`tests/test_doctests.py`).** Strengthened `global_state_mutation_violations()` so only mutations lexically inside a `try`/`finally` construct are exempted; a mutation after the construct (or outside any `try`) is flagged as a violation. Finally-body lines remain exempted because they contain intentional restoration calls and always execute. Updated the docstring to describe the try-scoped check instead of the previous docstring-level exemption ("any `finally:` anywhere exempts every mutation"). Added `test_flags_global_state_mutation_after_try_finally` — a `chdir` after a `try`/`finally` construct is flagged. Doctest hermeticity test count rises from 29 to 30. No behavior change to any caller (test logic only).
- **Functions added:** none (test guard + docstring only).
- **Tests:** `tests/test_doctests.py` — strengthened `global_state_mutation_violations()` to a try-scoped check; added `test_flags_global_state_mutation_after_try_finally`; all 30 hermeticity tests pass; full suite 15071 passed (5 skipped).
- **Documentation:** `PROJECT_STATUS.md`/`CHANGELOG.md`/`.kilo/next_task.md` updated; will re-embed via `make refresh-scaffold`.
- **Defect class:** maintenance (doctest-hermeticity guard scope clarification; no behavior change).
- **Validation:** `python -m unittest tests.test_doctests` — 30 passed; `python -m unittest discover tests/` — 15071 passed (5 skipped); `make lint` — clean; `make typecheck` — Success: no issues found in 614 source files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Maintenance — doctest global-state hermeticity guard wired and extended (`tests/test_doctests.py`, `sys_utils.py`, `importlib_resources_utils.py`).** The previous session's `global_state_mutation_violations()` checker was dead code: referenced only at its definition, with no unit tests and no repo-wide assertion, so nothing enforced the documented rule that doctests mutating process-global state (`chdir`, `sys.path`, `settrace`, `set_int_max_str_digits`, `setswitchinterval`) must restore it from a `finally` clause. Wired it into `TestDoctestHermeticity` (8 new tests: flags each mutator without `finally` restore, allows `finally` restore and prose mentions, repo-wide clean assertion), extended the mutator pattern to `fchdir` (previously missed by `\bchdir`), `setprofile`, `setrecursionlimit`, `sys.path` `remove`/`pop`/`extend`/`clear`, and `sys.path` assignment/item-assignment, and extended the runner's snapshot/restore to the profile function and recursion limit. Moved the two mutations that sat before their `try` block (uncovered by their `finally`) inside it: `importlib_resources_utils.as_file` inserts into `sys.path` inside the `try`, and `sys_utils.settrace` captures the previous trace via `gettrace()` and installs the tracer inside the `try`. A repo-wide sweep found no other global-state mutators in doctest examples. Also documented the previously undocumented `2b684788` conversion and refreshed the stale `.kilo/next_task.md`/checkpoint. No behavior change to any caller (docstring examples and one test module only).
- **Functions added:** none (test guard + doctest examples only).
- **Tests:** `tests/test_doctests.py` — 8 new `TestDoctestHermeticity` cases; full suite 15070 passed (5 skipped).
- **Documentation:** `PROJECT_STATUS.md`/`CHANGELOG.md`/`.kilo/next_task.md` updated; checkpoint advanced to `12b998b9`; re-embedded via `make refresh-scaffold`.
- **Defect class:** maintenance (unenforced doctest-hermeticity guard; mutations outside the covering `try`).
- **Validation:** `python -m unittest tests.test_doctests tests.test_importlib_resources_utils tests.test_sys_utils tests.test_os_utils` — 794 passed (1 skipped); `python -m doctest importlib_resources_utils.py sys_utils.py os_utils.py` — OK; `make lint` — clean; `make typecheck` — Success: no issues found in 614 source files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; `python -m unittest discover tests/` — 15070 passed (5 skipped), exit 0. No `.github/workflows/**` changes.

## Unreleased

- **Maintenance — scaffold re-embed after doctest `delete=False`/`mkstemp()` conversion.** Re-embedded seven stale source-module copies into `scaffold.sh` after their doctests were converted from `delete=False`/`tempfile.mkstemp()` to per-example `tempfile.TemporaryDirectory` (success-path-only removal leaks when an example fails): `csv_utils.py`, `io_utils.py`, `os_utils.py`, `xml_utils.py`, `xml_dom_utils.py`, `xml_sax_utils.py`, `toml_utils.py`. No source or test changes — the conversion and its tests landed earlier; only the `scaffold.sh` embeds had gone stale. Restores `tests.test_scaffold_sync`, `tests.test_refresh_scaffold`, and `python tools/refresh_scaffold.py --check` to green.
- **Functions added:** none (re-embed only).
- **Tests:** `tests/test_scaffold_sync.py` (287 subtests), `tests/test_refresh_scaffold.py`, `python tools/refresh_scaffold.py --check` — all pass after re-embed.
- **Documentation:** `PROJECT_STATUS.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** maintenance (stale scaffold embed; no behavior change to any caller).
- **Validation:** `python tools/refresh_scaffold.py --check` — all embedded copies in sync; `python -m unittest tests.test_scaffold_sync tests.test_refresh_scaffold` — OK; `make lint` — clean; `make typecheck` — Success: no issues found in 614 source files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python -m unittest discover tests/` — 15062 passed (5 skipped). No `.github/workflows/**` changes.

## Unreleased

- **Maintenance — doctest environ hermeticity (`env_utils.py`, `os_utils.py`, `tests/test_doctests.py`).** Eliminated the residual non-hermetic doctest class the temp-path guard did not cover: examples that mutate `os.environ` without restoring it. Seven `env_utils` examples (`get_env`, `get_env_required`, `get_env_int`, `get_env_float`, `get_env_bool`, `ensure_env`, `prefix_env`) assigned generic names (`MY_VAR`, `PORT`, `DEBUG`, ...) or `pop`ped variables outright — leaking into standalone `python -m doctest` runs and destroying pre-existing host values — and `prefix_env`'s exact-dict expectation assumed no other `APP_*` variables existed. Three `os_utils` examples (`get_env_var`, `set_env_var`, `unset_env_var`) cleaned up with a success-path `del os.environ[...]` that leaks when an example fails and does not restore a pre-existing value. All 10 now wrap their mutations in `unittest.mock.patch.dict(os.environ, ...)` (restores on exit even on failure; `clear=True` where absence or an exact match matters, notably `prefix_env`); a repo-wide sweep confirmed no other module's examples mutate the environment. Added a regression guard: `environ_mutation_violations()` in `tests/test_doctests.py` flags unrestored `environ[...]` assignments, `environ.pop`/`clear`/`update`/`setdefault`, and unrestored `set_env`/`ensure_env`/`set_env_var`/`putenv` calls (same-variable `del`/`pop`/`unset_env*` restoration and `patch.dict(os.environ, ...)` stay allowed), asserted clean repo-wide. Verified with a polluted host environment (`MY_VAR=orig`, `APP_OUTSIDE=leaked` preset) that standalone doctests pass and leave `os.environ` unchanged. No behavior change to any caller (docstring examples and one test module only).
- **Functions added:** none (doctest examples + test guard only).
- **Tests:** `tests/test_doctests.py` — added `environ_mutation_violations()` (and generalized `_docstring_violations()` to take a checker) plus 7 `TestDoctestHermeticity` cases (flags unrestored assignment/pop/helper-call; allows `del`/`unset_env*` restoration and `patch.dict(os.environ, ...)`; repo-wide clean assertion) — 18 tests in the file total.
- **Documentation:** `PROJECT_STATUS.md`/`CHANGELOG.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** maintenance (doctest environ hermeticity; standalone-run state pollution and host-value destruction).
- **Validation:** `python -m doctest env_utils.py os_utils.py` — OK (401 examples); polluted-environment standalone run — `os.environ` unchanged after all `env_utils` examples; `python -m unittest tests.test_doctests tests.test_env_utils tests.test_os_utils` — 752 passed (1 skipped); `python -m unittest discover tests/` — 15057 passed (5 skipped); `make lint` — clean; `make typecheck` — Success: no issues found in 614 source files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed. No `.github/workflows/**` changes.

## Unreleased

- **Maintenance — doctest hermeticity (`file_utils.py`, `shutil_utils.py`, `json_utils.py`, `logging_handlers_utils.py`, `calendar_utils.py`, `asyncio_streams_utils.py`, `tests/test_doctests.py`).** Audited every doctest example for tempfile/network/time/random dependence and eliminated the non-hermetic filesystem patterns: 14 `file_utils` and 3 `shutil_utils` examples built paths from `tempfile.gettempdir()` joined with fixed `kilo_*` filenames (parallel runs collide, and a stale leftover makes absence/append examples observe prior state); 4 `json_utils` examples used literal `/tmp/kilo_*_doctest.*` paths and left the files behind (also non-portable off POSIX); `json_utils.read_json_safe` and the three `logging_handlers_utils` factory examples leaked a bare `tempfile.mkdtemp()` directory that was never removed. All of these now use a per-example `tempfile.TemporaryDirectory` (handlers are closed before the directory is removed). `calendar_utils.timegm` compared two separate `time.gmtime()` calls, which flips at a second boundary; it now captures one `now` value and compares against it. `asyncio_streams_utils.connect_unix` illustrated a fixed `/tmp/socket` path; its example now builds the socket path inside a `TemporaryDirectory`. Seeded/shape-only random checks (`random_utils`), `socketpair` round-trips, and the `+SKIP` timing examples were verified hermetic and left unchanged. Added a regression guard in `tests/test_doctests.py`: a `TestDoctestHermeticity` suite (7 tests) whose scanner flags `gettempdir()` paths, literal `"/tmp/..."` paths, and `mkdtemp()` without `rmtree` cleanup in any doctest example (prose mentions and cleaned-up `mkdtemp` stay allowed), and asserts the whole repository is clean — it caught the `connect_unix` fixed socket path on first run. No behavior change to any caller (docstring examples and one test module only).
- **Functions added:** none (doctest examples + test guard only).
- **Tests:** `tests/test_doctests.py` — added `hermeticity_violations()`/`_docstring_violations()` helpers and `TestDoctestHermeticity` (7 tests: scanner flags fixed-temp/literal-tmp/leaking-mkdtemp, allows cleaned `mkdtemp`/`TemporaryDirectory`/prose, and a repo-wide no-violations assertion).
- **Documentation:** `PROJECT_STATUS.md`/`CHANGELOG.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** maintenance (doctest hermeticity; parallel-collision and stale-state flakes, leaked temp dirs).
- **Validation:** `python -m doctest file_utils.py shutil_utils.py json_utils.py logging_handlers_utils.py calendar_utils.py asyncio_streams_utils.py` — OK, with no `/tmp/kilo_*` leftovers after the run (previously 4 leaked); `python -m unittest tests.test_doctests tests.test_file_utils tests.test_shutil_utils tests.test_json_utils tests.test_logging_handlers_utils tests.test_calendar_utils tests.test_asyncio_streams_utils` — 280 passed; `python -m unittest discover tests/` — 15050 passed (5 skipped); `make lint` — clean; `make typecheck` — Success: no issues found in 614 source files; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed. No `.github/workflows/**` changes.

## Unreleased

- **Tooling — `tools/audit_contracts.py` / `Makefile`.** Added a `--strict` flag to the contract-audit tool: when given, the process exits with status 1 if any potential contract issue is found (previously issues were reported on stdout but the exit code stayed 0 unless a file failed to scan). The tool's default (report-only) behavior is unchanged; the `make audit-contracts` target now passes `--strict`, so it fails when the audit finds an issue.
- **Functions added:** none (tooling only).
- **Tests:** `tests/test_audit_contracts.py` — added an `UNRAISED_RAISES_SOURCE` constant and three `TestCli` cases for the `--strict` flag (50 total).
- **Documentation:** `PROJECT_STATUS.md`/`CHANGELOG.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** tooling (opt-in strict mode for the audit exit code).
- **Validation:** `python -m unittest tests.test_audit_contracts` — 50 passed; `python tools/audit_contracts.py --strict` — 0 issues, exit 0; `make lint` — clean; `make typecheck` — clean; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed. No `.github/workflows/**` changes.

## Unreleased

- **Maintenance — contract-audit triage (`os_utils.py`, `pathlib_utils.py`, `threading_utils.py`).** Eliminated all 67 remaining `tools/audit_contracts.py` delegating-wrapper notes (62 in `os_utils.py`, 4 in `pathlib_utils.py` `owner`/`group`, 1 in `threading_utils.py` `get_native_id`): each flagged `Raises:` entry is raised by the delegated stdlib call the wrapper invokes (`os.<fn>`, `Path.owner`/`Path.group`, `threading.get_native_id`), verified function by function before triage, so it now carries an `# audit-ignore: <Exc>` marker on the entry's last line (or, where that would exceed the 100-character lint limit — `symlink` `FileNotFoundError`, `major`/`minor` `OverflowError`, `get_native_id` `RuntimeError` — on an indented continuation line, the pattern already used elsewhere in the repo). `make audit-contracts` now reports `0 potential contract issue(s)`; no behavior change to any caller and no new tests needed (the existing `tests/test_audit_contracts.py` suppression tests cover the mechanism).
- **Functions added:** none (docstring annotation only).
- **Tests:** no new tests; `tests.test_os_utils`, `tests.test_pathlib_utils`, `tests.test_threading_utils`, and `tests.test_audit_contracts` pass unchanged.
- **Documentation:** `PROJECT_STATUS.md`/`CHANGELOG.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** maintenance (permanent triage of low-signal audit false positives per the audit tool's own guidance).
- **Validation:** `make audit-contracts` — 0 issues (was 67); `make lint` — clean; `make typecheck` — clean (614 source files); `python tools/scan_untested.py` — clean; `python -m doctest os_utils.py pathlib_utils.py threading_utils.py` — OK; `python tools/refresh_scaffold.py --check` — in sync after re-embed; `python -m unittest discover tests/` — 15040 passed (5 skipped). No `.github/workflows/**` changes.

## Unreleased

- **Maintenance — `os_utils.py` / `scaffold.sh`.** Fixed three `make lint` (E501) failures in `os_utils.py`: the `fsdecode` `TypeError` and the `mkdir`/`makedirs` `FileExistsError` `Raises:` description lines exceeded 100 characters once the trailing `# audit-ignore:` markers were counted; the descriptions are now wrapped and the `# audit-ignore: <Exc>` markers moved onto indented continuation lines (the pattern already used elsewhere in the repo). Also re-embedded the updated `os_utils.py` into `scaffold.sh` (the embed had gone stale for `os_utils.py`).
- **Functions added:** none (documentation formatting only; no behavior change to any caller).
- **Tests:** no new tests.
- **Documentation:** `PROJECT_STATUS.md`/`CHANGELOG.md` updated; re-embedded via `make refresh-scaffold`.
- **Defect class:** defect (lint E501).
- **Validation:** `make lint` — clean; `make typecheck` — clean (614 source files); `make audit-contracts` — 67 pre-existing notes, none new; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — all embedded copies are in sync; full suite 15787 passed (5 skipped). No `.github/workflows/**` changes.

## Unreleased

- **Maintenance — `scaffold.sh` / `tests/test_os_utils.py`.** Restored the scaffold-embed invariant: `python tools/refresh_scaffold.py --check` now reports all embedded copies in sync after re-embedding `README.md`, `os_utils.py`, and `tests/test_os_utils.py` (left stale by the 11 unverified checkpoint commits since `3a2da215`). Fixed a `make typecheck` regression in `tests/test_os_utils.py`: the `TestLockf` tests asserted on `lockf`, which is declared `-> None`, triggering 6 `func-returns-value` errors; replaced `self.assertIsNone(lockf(...))` call sites with bare `lockf(...)` statements. Installed dev dependencies (`ruff`, `mypy`, `pytest`) and ran the full verification battery green: lint clean, typecheck clean (614 source files), audit-contracts 101 pre-existing notes, scan_untested clean, scaffold sync in sync, full suite 15040 passed (5 skipped). Advanced `.kilo/last_verified.checkpoint` to HEAD (`43c8a716`). The `os` extension task is complete — every verified-absent `os` helper is implemented and no available stdlib module remains unwrapped.
- **Functions added:** none (restoration and verification; `os_utils.py` surface is saturated).
- **Tests:** no new tests; existing `tests/test_os_utils.py` `TestLockf` call sites adjusted.
- **Documentation:** `README.md`/`PROJECT_STATUS.md`/`CHANGELOG.md` re-embedded into `scaffold.sh` via `make refresh-scaffold`.
- **Defect class:** maintenance (restored broken invariant; fixed typecheck regression; no behavior change to existing callers).
- **Validation:** `make lint` — clean; `make typecheck` — Success: no issues found in 614 source files; `make audit-contracts` — 101 pre-existing notes; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — all embedded copies are in sync; `python -m unittest discover tests/` — 15040 passed (5 skipped). No `.github/workflows/**` changes.

## Unreleased, the prefetch companion to `posix_fallocate`. It advises the kernel about the expected access pattern for the file range starting at *offset* and continuing for *length* bytes (``0`` means to end of file) on the open file descriptor *fd*. The *advice* argument is one of the ``POSIX_FADV_*`` constants (e.g. :data:`os.POSIX_FADV_NORMAL`, :data:`os.POSIX_FADV_SEQUENTIAL`, :data:`os.POSIX_FADV_RANDOM`, :data:`os.POSIX_FADV_WILLNEED`, :data:`os.POSIX_FADV_DONTNEED`, :data:`os.POSIX_FADV_NOREUSE`). All arguments are validated (``TypeError`` for a wrong type including ``bool``; ``ValueError`` for a negative value), it raises ``NotImplementedError`` where the stdlib helper is unavailable, documents delegated ``OSError`` (with ``# audit-ignore: OSError``), is listed in `__all__`, and has doctests. Verified absent from `os_utils.__all__` before starting; present in stdlib `os` on this platform.
- **Functions added:** `posix_fadvise`.
- **Tests:** `tests/test_os_utils.py` — added `TestPosixFadvise` (4 tests) covering delegation via mock, per-argument ``TypeError``/``ValueError`` validation, and the unavailable-platform ``NotImplementedError`` path; imported the new helper (ruff-sorted).
- **Documentation:** Updated `README.md` "Operating System Utilities Module" prose to list `posix_fadvise` alongside `posix_fallocate`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_os_utils` — passed including the 4 new tests; `python -m doctest os_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 101 pre-existing notes, no new notes for the new helper; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — stale `os_utils.py` and `tests/test_os_utils.py` (expected); will re-embed after updating `PROJECT_STATUS.md`.

## Unreleased

- **Extension — `os_utils.py`.** Added the fd-aware transfer/notification family: `fwalk(top=".", topdown=True, onerror=None, *, follow_symlinks=False, dir_fd=None)` (the fd-aware companion to `walk`, yielding ``(dirpath, dirnames, filenames, dirfd)`` quadruples whose *dirfd* values are only valid until the next iteration step), `pidfd_open(pid, flags=0)`, `eventfd(initval, flags=...)`/`eventfd_read(fd)`/`eventfd_write(fd, value)`, `sendfile(out_fd, in_fd, offset, count)`, `posix_fallocate(fd, offset, length)`, and `copy_file_range(src, dst, count, offset_src=None, offset_dst=None)`. Each validates its arguments (`TypeError` for a wrong type including `bool`; `ValueError` for a negative descriptor/count/offset/flags, a non-positive *pid*, or a non-positive `posix_fallocate` *length*; `None` offsets select the current file position for `sendfile`/`copy_file_range`), validates `fwalk` arguments eagerly before returning the lazy iterator, raises ``NotImplementedError`` where the stdlib helper is unavailable, documents delegated ``OSError`` (with ``# audit-ignore: OSError`` markers), is listed in `__all__`, and has doctests. All eight were verified absent from `os_utils.__all__` (and as attributes) before starting; present in stdlib `os` on this platform.
- **Functions added:** `fwalk`, `pidfd_open`, `eventfd`, `eventfd_read`, `eventfd_write`, `sendfile`, `posix_fallocate`, `copy_file_range`.
- **Tests:** `tests/test_os_utils.py` — added `TestFwalk` (6 tests), `TestPidfdOpen` (5), `TestEventfd` (5), `TestEventfdRead` (6), `TestEventfdWrite` (5), `TestSendfile` (6), `TestPosixFallocate` (5), and `TestCopyFileRange` (6) — 44 tests covering real round-trips (directory trees and a relative `dir_fd`, a pidfd for the calling process, eventfd counter read/write, `sendfile`/`copy_file_range` with explicit and `None` offsets on temporary files, and `posix_fallocate` extending a temporary file), mock delegation, per-argument `TypeError`/`ValueError` validation, invalid-fd `OSError`, and the unavailable-platform `NotImplementedError` path; imported the new helpers (ruff-sorted).
- **Documentation:** Updated `README.md` "Operating System Utilities Module" prose to list the fd-aware family.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_os_utils` — passed including the 44 new tests; `python -m doctest os_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 101 pre-existing notes, no new notes for the new helpers; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; full-suite counts recorded in `PROJECT_STATUS.md`. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `os_utils.py`.** Added the process-ID setter family: `setuid(uid)`, `seteuid(euid)`, `setreuid(ruid, euid)`, and `setresuid(ruid, euid, suid)`, plus the group-ID counterparts `setgid(gid)`, `setegid(egid)`, `setregid(rgid, egid)`, and `setresgid(rgid, egid, sgid)` — the setter companions to `get_uid`/`get_gid`/`get_euid`/`get_egid`/`getresuid`/`getresgid`. Each validates its arguments (`TypeError` for a wrong type including `bool`; `ValueError` for a negative id in the single-argument forms, or an id below ``-1`` in the ``setre*``/``setres*`` forms, where ``-1`` leaves that id unchanged), raises ``NotImplementedError`` where the stdlib helper is unavailable, documents delegated ``OSError`` (with ``# audit-ignore: OSError``), is listed in `__all__`, and has mock-based doctests that never mutate the calling process's IDs. All eight were verified absent from `os_utils.__all__` (and as attributes) before starting; present in stdlib `os` on this platform. This session also re-embedded the prior checkpoint's `lchown` changes into `scaffold.sh` (the `refresh_scaffold.py --check` staleness left by that checkpoint).
- **Functions added:** `setuid`, `seteuid`, `setreuid`, `setresuid`, `setgid`, `setegid`, `setregid`, `setresgid`.
- **Tests:** `tests/test_os_utils.py` — added `TestSetuid` (4 tests), `TestSeteuid` (4), `TestSetreuid` (5), `TestSetresuid` (5), `TestSetgid` (4), `TestSetegid` (4), `TestSetregid` (5), and `TestSetresgid` (5) — 36 tests, all mock-only for delegation (the real setters are never called, so test-process IDs are never mutated), covering per-argument `TypeError`/`ValueError` validation, the ``-1`` leave-unchanged sentinel, and the unavailable-platform `NotImplementedError` path; imported the new helpers (ruff-sorted).
- **Documentation:** Updated `README.md` "Operating System Utilities Module" prose to list the setter family.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers), plus completion of the prior checkpoint's stale scaffold embed.
- **Validation:** `python -m unittest tests.test_os_utils` — passed including the 36 new tests; `python -m doctest os_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 101 pre-existing notes, no new notes for the new helpers; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; full-suite counts recorded in `PROJECT_STATUS.md`. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `os_utils.py`.** Added `lchown(path, uid, gid)` — the symlink-safe companion to `chown`, delegating to :func:`os.lchown` so a symbolic link itself is changed without following it to its target. Validates *path* (must be ``str``) and *uid*/*gid* (``TypeError`` for a wrong type including `bool`; ``ValueError`` for an id below ``-1``, where ``-1`` leaves that id unchanged), raises ``NotImplementedError`` where the stdlib helper is unavailable, documents delegated ``OSError`` (with ``# audit-ignore: OSError``), is listed in `__all__`, and has doctests. Verified absent from `os_utils.__all__` (and as an attribute) before starting; present in stdlib `os` on this platform.
- **Functions added:** `lchown`.
- **Tests:** `tests/test_os_utils.py` — added `TestLchown` (6 tests) covering a genuine `-1, -1` round-trip on a temporary symlink (link ownership unchanged, target untouched), mock delegation to `os.lchown`, per-argument `TypeError`/`ValueError` validation, missing-path `FileNotFoundError`, and the unavailable-platform `NotImplementedError` path; imported the new helper (ruff-sorted).
- **Documentation:** Updated `README.md` "Operating System Utilities Module" prose to list `lchown`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_os_utils` — passed including the 6 new tests; `python -m doctest os_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 101 pre-existing notes, no new notes for `lchown`; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; full-suite counts recorded in `PROJECT_STATUS.md`. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `os_utils.py`.** Added the file-descriptor companion family: `fchmod(fd, mode)` and `fchown(fd, uid, gid)` (the fd companions to `chmod`/`chown`), `statvfs(path)` and `fstatvfs(fd)`, `fdopen(fd, mode="r", buffering=-1, encoding=None, errors=None, newline=None, closefd=True)`, `getrandom(size, flags=0)` (the system-call companion to `urandom`), and `memfd_create(name, flags=MFD_CLOEXEC)`. Each validates its arguments (`TypeError` for a wrong type including `bool`; `ValueError` for a negative *fd*/*size*/*flags*, an out-of-range *mode*, a *uid*/*gid* below ``-1``, an empty *mode*, or *buffering* below ``-1``), raises ``NotImplementedError`` where the stdlib helper is unavailable, documents delegated ``OSError`` (with ``# audit-ignore: OSError`` markers), is listed in `__all__`, and has doctests. All seven were verified absent from `os_utils.__all__` before starting.
- **Functions added:** `fchmod`, `fchown`, `statvfs`, `fstatvfs`, `fdopen`, `getrandom`, `memfd_create`.
- **Tests:** `tests/test_os_utils.py` — added `TestFchmod` (5 tests), `TestFchown` (5), `TestStatvfs` (4), `TestFstatvfs` (5), `TestFdopen` (7), `TestGetrandom` (5), and `TestMemfdCreate` (5) — 36 tests covering real round-trips on temporary files/descriptors and an anonymous memfd, mock delegation for `getrandom`/`memfd_create`, per-argument `TypeError`/`ValueError` validation, invalid-fd/missing-path `OSError` paths, the `closefd=False` fd-ownership case, and the unavailable-platform `NotImplementedError` path; imported the new helpers (ruff-sorted).
- **Documentation:** Updated `README.md` "Operating System Utilities Module" prose to list `fchmod`, `fchown`, `statvfs`, `fstatvfs`, `fdopen`, `getrandom`, and `memfd_create`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_os_utils` — 561 passed (1 skipped), including the 36 new tests; `python -m doctest os_utils.py` — OK; `make lint` — clean; `make typecheck` — clean (614 source files); `make audit-contracts` — 101 pre-existing notes, no new notes for the new helpers; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `os_utils.py` (completion of prior checkpoint).** The previous checkpoint had added bare wrappers for `getresuid`, `getresgid`, `times`, `device_encoding`, and the eight wait-status helpers `WIFEXITED`/`WIFSIGNALED`/`WIFSTOPPED`/`WIFCONTINUED`/`WCOREDUMP`/`WEXITSTATUS`/`WTERMSIG`/`WSTOPSIG` appended after the ``__main__`` block, without docstrings, argument validation, or tests for six of the ``W*`` names (`scan_untested.py` failed). Brought all ten to the established `os_utils` pattern: moved before the ``__main__`` block, added full docstrings with doctests, `TypeError` (non-int, including `bool`) / `ValueError` (negative) validation for `device_encoding(fd)` and every `W*(status)` helper, `NotImplementedError` where the stdlib helper is unavailable (replacing the `False` fallbacks in `WCOREDUMP`/`WIFCONTINUED`), an accurate `os.times_result` return type for `times()` (was `Any`), and the `"times"` `__all__` entry moved next to `tcsetpgrp`/`ttyname`. All ten names remain in `__all__`.
- **Functions added:** `getresuid`, `getresgid`, `times`, `device_encoding`, `WIFEXITED`, `WIFSIGNALED`, `WIFSTOPPED`, `WIFCONTINUED`, `WCOREDUMP`, `WEXITSTATUS`, `WTERMSIG`, `WSTOPSIG` (hardened; names unchanged).
- **Tests:** `tests/test_os_utils.py` — replaced the 5 weak tests with `TestGetresuid` (3), `TestGetresgid` (3), `TestTimes` (2), `TestDeviceEncoding` (5), and `TestWaitStatusPredicates` (9) — 22 tests covering stdlib parity for every helper, effective-ID consistency, per-argument `TypeError`/`ValueError` validation, semantic decode checks (exited/signaled/stopped/continued/coredump statuses), and the unavailable-platform `NotImplementedError` path; imported the six previously untested `W*` helpers (ruff-sorted).
- **Documentation:** Updated `README.md` "Operating System Utilities Module" prose to list `getresuid`/`getresgid`, `times`, `device_encoding`, and the `W*` wait-status family.
- **Defect class:** completion/hardening of an incomplete prior checkpoint (no new public names; validation and unavailable-platform behavior now match the module-wide pattern).
- **Validation:** targeted `tests.test_os_utils` (new classes) — 22 passed; `python -m doctest os_utils.py` — OK; `python tools/scan_untested.py` — clean; `make audit-contracts` — 101 pre-existing notes, no new notes for these helpers. Full suite/lint/typecheck/scaffold-sync results recorded in `PROJECT_STATUS.md`. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `os_utils.py`.** Added the effective-ID companions `get_euid()` and `get_egid()` — validated wrappers around :func:`os.geteuid` and :func:`os.getegid`, following the existing `get_uid`/`get_gid` pattern. Each returns the effective user/group ID of the current process and raises ``NotImplementedError`` where the stdlib helper is unavailable (Unix-only). Added `"get_egid"` and `"get_euid"` to `__all__`.
- **Functions added:** `get_euid`, `get_egid`.
- **Tests:** `tests/test_os_utils.py` — added `TestGetEuid` and `TestGetEgid` (2 tests) mirroring the `get_uid`/`get_gid` tests; imported the new helpers (ruff-sorted).
- **Documentation:** Updated `README.md` "Operating System Utilities Module" prose to list the effective-ID accessors.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_os_utils` — 503 passed (1 skipped), including the 2 new tests; `python -m doctest os_utils.py` — OK; `python tools/scan_untested.py` — clean; `make lint` — clean; `make typecheck` — clean (614 source files); `make audit-contracts` — 101 pre-existing notes, no new notes for the new helpers; `python tools/refresh_scaffold.py --check` — in sync after re-embed; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **New module — `future_utils.py`.** Added a validated wrapper around the standard library `__future__` module, the remaining public stdlib top-level module with no wrapper in this repository (verified absent from every `*_utils.py`, `pyproject.toml`, README, and `scaffold.sh` before starting; `idlelib` and `turtle` were rejected because they are unavailable in this environment). `feature_names()` lists all features, `get_feature(name)`/`all_features()` return `FutureFeature` records (name, compiler flag, optional/mandatory releases), `has_feature(name)` tests membership, `compiler_flag(name)`/`compiler_flags(names)` return the enabling flag or the OR-combination of several, `enabled_features(flags)` decodes a code object's flags back to feature names, and `optional_release(name)`/`mandatory_release(name)`/`is_mandatory(name)` report the release schedule. The `CO_*` code-object constants are re-exported. Feature names are matched case-insensitively; every function validates its arguments (`TypeError` for a wrong type including `bool`; `ValueError` for an empty/unknown name or negative flags), is listed in `__all__`, and has doctests. Registered in `pyproject.toml`, the README tree and prose, `.kilo/command/scaffold-project.md`, `tests/test_scaffold.py` assertions, and the `scaffold.sh` header and embedded `pyproject.toml`.
- **Functions added:** `feature_names`, `get_feature`, `all_features`, `has_feature`, `compiler_flag`, `compiler_flags`, `enabled_features`, `optional_release`, `mandatory_release`, `is_mandatory`; `FutureFeature` and the `CO_*` constants.
- **Tests:** `tests/test_future_utils.py` — 22 tests covering stdlib parity for every feature, case-insensitive lookup, per-argument `TypeError`/`ValueError` validation, flag combination/decoding (including a real `compile(..., flags=...)` round-trip), release-schedule helpers, and the `CO_*` constants.
- **Documentation:** Added the `future_utils.py` architecture-tree entry, test-tree entry, and a "Future Feature Utilities Module" section to `README.md`; registered the module and its test in `.kilo/command/scaffold-project.md`.
- **Defect class:** additive new module (no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_future_utils` — 22 passed; `python -m unittest discover tests/` — 14846 passed (5 skipped) after re-embed; `python -m doctest future_utils.py` — OK; `bash -n scaffold.sh` — OK; `make lint` — clean; `make typecheck` — clean (614 source files); `make audit-contracts` — 101 pre-existing notes, no new notes for `future_utils`; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed (the checkpoint that added this module had left the scaffold embed stale, with 13 `tests.test_scaffold_sync` failures, and this validation line `PENDING-FULL-RUN`; both are completed by the re-embed and this run); `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `pathlib_utils.py`.** Added `open(path, mode="r", buffering=-1, encoding=None, errors=None, newline=None)` — a validated wrapper around :meth:`pathlib.Path.open` that opens the file and returns a file object. It validates *path* (must be ``str`` or :class:`Path`) and *mode* (must be ``str``), raises ``TypeError`` for invalid types, documents delegated ``OSError`` (with ``# audit-ignore: OSError``), is listed in `__all__`, and has doctests. Added `with_segments(*pathsegments)` — a validated wrapper around :func:`pathlib.Path` constructor (equivalent to :meth:`pathlib.PurePath.with_segments` on an instance, Python 3.12+) that constructs a new :class:`Path` from the given segments. It validates each segment (``str`` or :class:`Path`), raises ``TypeError`` for invalid types, is listed in `__all__`, and has tests. Fixed the duplicate `"symlink_to"` entry in `__all__` (dangling entry cleanup).
- **Functions added:** `open`, `with_segments`.
- **Tests:** `tests/test_pathlib_utils.py` — added `test_open`, `test_open_accepts_string_path`, `test_open_type_errors`, `test_with_segments`, `test_with_segments_accepts_path_objects`, and `test_with_segments_type_errors` (6 tests); imported the new helpers (ruff-sorted).
- **Documentation:** Updated `README.md` "Path Manipulation Utilities Module" prose to list `open` and `with_segments`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers), plus completion of an incomplete prior checkpoint (duplicate `__all__` entry removed).
- **Validation:** `python -m pytest tests/test_pathlib_utils.py` — 89 passed; `python -m pytest tests/` — 15571 passed (5 skipped); `python -m doctest pathlib_utils.py` — OK; `make lint` — clean; `make typecheck` — clean on modified files (pre-existing error in `os_utils.py:3780` unrelated); `make audit-contracts` — 101 pre-existing notes, no new notes for the new helpers; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `os_utils.py`.** Added the `sched_*` family of validated wrappers around the stdlib `os` scheduling helpers: `sched_yield()`, `sched_getaffinity(pid)`, `sched_setaffinity(pid, mask)`, `sched_getscheduler(pid)`, `sched_setscheduler(pid, policy, param)`, `sched_getparam(pid)`, `sched_setparam(pid, param)`, `sched_rr_get_interval(pid)`, and `sched_get_priority_min(policy)`/`sched_get_priority_max(policy)`. The re-verification showed these stdlib names are present in `os` on this platform (the previous handoff listed them as verified-absent), so the wrappers complete the family in `os_utils`. Each validates its arguments (``TypeError`` for a wrong type including ``bool``; ``ValueError`` for a negative *pid*/*policy*), raises ``NotImplementedError`` where the stdlib helpers are unavailable, documents delegated ``OSError`` (with ``# audit-ignore: OSError`` markers), is listed in `__all__`, and has doctests. `sched_setaffinity` requires *mask* to be a set/frozenset/list/tuple of ints and `sched_setscheduler`/`sched_setparam` require *param* to be a ``posix.sched_param`` instance (as returned by `sched_getparam`).
- **Functions added:** `sched_yield`, `sched_getaffinity`, `sched_setaffinity`, `sched_getscheduler`, `sched_setscheduler`, `sched_getparam`, `sched_setparam`, `sched_rr_get_interval`, `sched_get_priority_min`, `sched_get_priority_max`.
- **Tests:** `tests/test_os_utils.py` — added `TestSchedFamily` (30 tests) covering stdlib round-trips, delegation via mock, per-argument ``TypeError``/``ValueError`` validation, the `mask`/``param`` type checks, a `sched_setaffinity`/`sched_setscheduler`/`sched_setparam` round-trip, and the unavailable-platform ``NotImplementedError`` path; imported the new helpers (ruff-sorted).
- **Documentation:** Updated `README.md` "Operating System Utilities Module" prose to list the `sched_*` family.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_os_utils` — 501 passed (1 skipped), including the 30 new tests; `python -m unittest discover tests/` — 14824 passed (5 skipped); `python -m doctest os_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 101 pre-existing notes, no new notes for the sched helpers; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

- **Extension — `os_utils.py`.** Added `confstr(name)`, `sysconf(name)`, `pathconf(path, name)`, and `fpathconf(fd, name)` — validated wrappers around :func:`os.confstr`, :func:`os.sysconf`, :func:`os.pathconf`, and :func:`os.fpathconf`, the system-configuration query family. Each *name* is a string naming the variable (for example ``"CS_PATH"``, ``"SC_PAGESIZE"``, or ``"PC_NAME_MAX"``) or its non-negative integer code; `pathconf` requires a string *path* and `fpathconf` a non-negative int *fd*. Each validates its arguments (``TypeError`` for a wrong type including ``bool``; ``ValueError`` for a negative integer *name*/*fd*), raises ``NotImplementedError`` where the stdlib helpers are unavailable (Unix-only), documents delegated ``ValueError`` for unrecognized string names and delegated ``OSError`` (with ``# audit-ignore: OSError`` markers) for unknown integer codes / missing paths / bad descriptors, is listed in `__all__`, and has doctests comparing against the stdlib. A stdlib ``-1`` (indeterminate) result is passed through unchanged.
- **Functions added:** `confstr`, `sysconf`, `pathconf`, `fpathconf`.
- **Tests:** `tests/test_os_utils.py` — added `TestConfstr` (7 tests), `TestSysconf` (7 tests), `TestPathconf` (9 tests), and `TestFpathconf` (10 tests) covering stdlib round-trips (string-name and integer-code forms), delegation via mock, per-argument ``TypeError``/``ValueError`` validation, unrecognized-name ``ValueError``, missing-path ``FileNotFoundError``, unknown-code / closed-fd ``OSError`` paths, and the unavailable-platform ``NotImplementedError`` path; imported the new helpers (ruff-sorted after `--fix`).
- **Documentation:** Updated `README.md` "Operating System Utilities Module" prose to list `confstr`, `sysconf`, `pathconf`, and `fpathconf`; also completed the previous checkpoint's documentation for `setpgrp` (code/tests landed at `d36b2ca6` without a README/CHANGELOG mention).
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_os_utils` — 466 passed (1 skipped); `python -m unittest discover tests/` — 14789 passed (5 skipped); `python -m doctest os_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 101 pre-existing notes, no new notes for the four helpers; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `os_utils.py`.** Added `tcgetpgrp(fd)` and `tcsetpgrp(fd, pgid)` — validated wrappers around :func:`os.tcgetpgrp` and :func:`os.tcsetpgrp`, the terminal foreground-process-group companions to the existing `getpgid`/`setpgid`/`getpgrp`. Each validates its arguments (``TypeError`` for a non-int including ``bool``; ``ValueError`` for a negative value), raises ``NotImplementedError`` where the stdlib helpers are unavailable (Unix-only), documents delegated ``OSError`` (with ``# audit-ignore: OSError`` markers), is listed in `__all__`, and has doctests (guarded on ``os.isatty(0)`` so they also pass without a terminal).
- **Functions added:** `tcgetpgrp`, `tcsetpgrp`.
- **Tests:** `tests/test_os_utils.py` — added `TestTcgetpgrp` (6 tests: delegation via mock, a genuine pty controlling-terminal round-trip in a subprocess (`setsid` + `TIOCSCTTY`), the non-terminal-fd ``OSError`` path, per-argument ``TypeError``/``ValueError`` validation, and the unavailable-platform path) and `TestTcsetpgrp` (7 tests: delegation via mock, a subprocess pty test that moves the foreground process group to a forked child, the non-terminal-fd ``OSError`` path, per-argument validation, and the unavailable-platform path); imported the new helpers (ruff-sorted).
- **Documentation:** Updated `README.md` "Operating System Utilities Module" prose to list `tcgetpgrp` and `tcsetpgrp`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_os_utils` — 430 ran (1 skipped); `python -m unittest discover tests/` — 14753 ran (5 skipped); `python -m doctest os_utils.py` — OK; `make lint` — clean; `make typecheck` — clean (612 source files); `make audit-contracts` — 101 pre-existing notes, no new notes for the two helpers; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK (26 tests). No `.github/workflows/**` changes.

## Unreleased

- **Extension — `os_utils.py`.** Added `getpriority(which, who)`, `setpriority(which, who, priority)`, and `setgroups(groups)` — validated wrappers around :func:`os.getpriority`, :func:`os.setpriority`, and :func:`os.setgroups`. The *which* argument of the priority helpers selects the process (``0`` selects the calling process); the group helper sets the supplementary group IDs of the calling process. Each validates its arguments (``TypeError`` for a non-int including ``bool``; ``ValueError`` for a negative value, and ``TypeError``/``ValueError`` for a bad *groups* sequence or entry), raises ``NotImplementedError`` where the stdlib helpers are unavailable (Unix-only), documents delegated ``OSError`` (with ``# audit-ignore: OSError`` markers), is listed in `__all__`, and has doctests.
- **Functions added:** `getpriority`, `setpriority`, `setgroups`.
- **Tests:** `tests/test_os_utils.py` — added `TestGetpriority` (3 tests: delegation via mock, priority round-trip against :func:`os.getpriority`, per-argument ``TypeError``/``ValueError`` validation, and the unavailable-platform ``NotImplementedError`` path), `TestSetpriority` (3 tests: delegation via mock, per-argument ``TypeError``/``ValueError`` validation, and the unavailable-platform path), and `TestSetgroups` (4 tests: delegation via mock for a list and a tuple, ``TypeError`` for a non-sequence and for a bad entry, ``ValueError`` for a negative group ID, and the unavailable-platform path); imported the new helpers (ruff-sorted).
- **Documentation:** Updated `README.md` "Operating System Utilities Module" prose to list `getpriority`, `setpriority`, and `setgroups`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_os_utils` — passed; `python -m doctest os_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — no new notes for the three helpers; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `os_utils.py`.** Added `getpgid(pid)`, `setpgid(pid, pgrp)`, and `getsid(pid)` — validated wrappers around :func:`os.getpgid`, :func:`os.setpgid`, and :func:`os.getsid` (the per-process companions to the existing `getpgrp()`/`setsid()`). Each requires int arguments (``TypeError`` for a non-int including ``bool``; ``ValueError`` for a negative value); a *pid* of ``0`` selects the calling process, and a *pgrp* of ``0`` selects the target process's own ID. All raise ``NotImplementedError`` where the stdlib helpers are unavailable (Unix-only), document delegated ``OSError`` (with ``# audit-ignore: OSError`` markers), are listed in `__all__`, and have doctests.
- **Functions added:** `getpgid`, `setpgid`, `getsid`.
- **Tests:** `tests/test_os_utils.py` — added `TestGetpgid` (6 tests), `TestSetpgid` (7 tests, including making a child process a group leader), and `TestGetsid` (6 tests), covering stdlib round-trips, delegation via mock, per-argument `TypeError`/`ValueError` validation, and the unavailable-platform ``NotImplementedError`` path; imported the new helpers (ruff-sorted).
- **Documentation:** Updated `README.md` "Operating System Utilities Module" prose to list `getpgid`, `setpgid`, and `getsid`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_os_utils` — 393 passed (1 skipped); `python -m unittest discover tests/` — 14716 passed (5 skipped); `python -m doctest os_utils.py` — OK; `make lint` — clean; `make typecheck` — clean (612 source files); `make audit-contracts` — 101 pre-existing notes, no new notes for the three helpers; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `os_utils.py`.** Added `getgroups()`, a wrapper around :func:`os.getgroups` that returns the list of supplementary group IDs of the calling process (as a fresh `list[int]`). It raises ``NotImplementedError`` where :func:`os.getgroups` is unavailable (Unix-only), is listed in `__all__`, and has a doctest. (The previous checkpoint had added only the `"getgroups"` and a `"getpgrp_wrap_placeholder"` entry to `__all__` with no implementation, no tests, and a stale scaffold embed; this entry completes that work and removes the placeholder.)
- **Functions added:** `getgroups`.
- **Tests:** `tests/test_os_utils.py` — added `TestGetgroups` (3 tests: supplementary group ID list round-trip against :func:`os.getgroups`, delegation to :func:`os.getgroups`, and the unavailable-platform ``NotImplementedError`` path); imported the new helper.
- **Documentation:** Updated `README.md` "Operating System Utilities Module" prose to list `getgroups`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers), plus completion of an incomplete prior checkpoint.
- **Validation:** `python -m unittest tests.test_os_utils` — 374 passed (1 skipped); `python -m unittest discover tests/` — 14697 passed (5 skipped); `python -m doctest os_utils.py` — OK; `make lint` — clean (after `ruff --fix` sorted the `getgroups` test import); `make typecheck` — clean (612 source files); `make audit-contracts` — 101 pre-existing notes, no new notes for `getgroups`; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `os_utils.py`.** Added `getpgrp()`, `setsid()`, `waitpid(pid, options=0)`, and `nice(increment)` — validated wrappers around :func:`os.getpgrp`, :func:`os.setsid`, :func:`os.waitpid`, and :func:`os.nice` (process-group/session identity, waiting for a child process, and adjusting process niceness). `getpgrp()`/`setsid()` delegate directly; `waitpid` requires non-negative int *pid*/*options* (``TypeError``/``ValueError``, ``bool`` rejected); `nice` requires an int *increment* and documents `OSError` (with an ``# audit-ignore: OSError`` marker) for the unprivileged-decrease case. All raise ``NotImplementedError`` where the stdlib helpers are unavailable (Unix-only), are listed in `__all__`, and have doctests. (`getpgrp`/`setsid`/`waitpid` and their tests landed in the previous checkpoint without documentation or scaffold re-embed; this entry completes that work and adds `nice`. Two ruff defects from that checkpoint — the unsorted `getpgrp` test import and an unused `proc` variable in `TestWaitpid` — were also fixed.)
- **Functions added:** `getpgrp`, `setsid`, `waitpid`, `nice`.
- **Tests:** `tests/test_os_utils.py` — added `TestGetpgrp` (2 tests), `TestSetsid` (3 tests), `TestWaitpid` (7 tests), and `TestNice` (5 tests: `nice(0)` returns the current niceness, niceness increase in a child process, delegation to :func:`os.nice`, per-argument ``TypeError`` validation, and the unavailable-platform ``NotImplementedError`` path); imported the new helpers.
- **Documentation:** Updated `README.md` "Operating System Utilities Module" prose to list `waitpid`, `nice`, `getpgrp`, and `setsid`.
- **Pre-existing defects fixed (found by the full-suite run):** the embedded `pyproject.toml` in `scaffold.sh` listed `importlib_utils` before `importlib_resources_utils`, opposite to `pyproject.toml` (swapped to match, fixing `tests.test_scaffold_sync`); the `as_file` doctest in `importlib_resources_utils.py` and `test_as_file_real_resource` in both importlib test modules all created a package named `test_asfile_pkg`, so `sys.modules` caching made later tests resolve into the first test's deleted temporary directory (unique package names per doctest/test); and the ruff errors in `importlib_resources_utils.py` (unused `sys`/`Union` imports, import formatting) and `tests/test_importlib_resources_utils.py` (two over-long lines) were fixed so `make lint` is green.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_os_utils` — 371 passed (1 skipped); `python -m unittest discover tests/` — 14694 passed (5 skipped); `python -m doctest os_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 101 pre-existing notes (no new notes for the four helpers); `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed. No `.github/workflows/**` changes.

## Unreleased

- **New module — `importlib_resources_utils.py`.** ## Unreleased

- **Extension — `os_utils.py`.** Added `uname()`, a validated wrapper around :func:`os.uname` that returns system information identifying the current platform (attributes ``sysname``, ``nodename``, ``release``, ``version``, and ``machine``). It raises ``NotImplementedError`` where :func:`os.uname` is unavailable (Unix-only), is listed in `__all__`, and has a doctest.
- **Functions added:** `uname`.
- **Tests:** `tests/test_os_utils.py` — added `TestUname` (2 tests: system-info attribute round-trip against :func:`os.uname`, and the unavailable-platform ``NotImplementedError`` path); imported the new helper.
- **Documentation:** Updated `README.md` "Operating System Utilities Module" prose to list `uname`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_os_utils` — run; `python -m doctest os_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — consistent with pre-existing delegating-wrapper notes; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed. No `.github/workflows/**` changes.

## Unreleased

- **New module — `importlib_resources_utils.py`**. The importlib.resources wrapper module already existed in the repository with its test, but it was missing from the hand-maintained documentation surfaces: the duplicate `importlib_resources_utils` entry in `pyproject.toml` was removed, and the module was added to the README architecture tree, test tree, and a new "Importlib Resources Utilities Module" section, to `.kilo/command/scaffold-project.md`, to `tests/test_scaffold.py`, to the `scaffold.sh` header, and to the embedded `pyproject.toml` (via `make refresh-scaffold`).
- **Tests:** No new tests; the existing `tests/test_importlib_resources_utils.py` now satisfies the scaffold synchronization checks.
- **Documentation:** Added `importlib_resources_utils.py` to the README architecture tree, test tree, and a "Importlib Resources Utilities Module" section; registered the module in `pyproject.toml`, the `scaffold.sh` header and embedded `pyproject.toml`, `.kilo/command/scaffold-project.md`, and `tests/test_scaffold.py`.
- **Defect class:** documentation completion (existing module already implemented; no behavior change).
- **Validation:** `python -m unittest tests.test_scaffold_sync` — all green after the refresh; `python tools/refresh_scaffold.py --check` — in sync after re-embed.

## Unreleased

- **Extension — `os_utils.py`.** Added the extended attribute helpers `listxattr(path)`, `getxattr(path, attribute)`, `setxattr(path, attribute, value)`, and `removexattr(path, attribute)`, validated wrappers around :func:`os.listxattr`, :func:`os.getxattr`, :func:`os.setxattr`, and :func:`os.removexattr`. Each validates its arguments first: *path* must be a string and *attribute* must be a string for all four, and *value* for `setxattr` must be bytes-like (`bytes`/`bytearray`/`memoryview`). All raise `NotImplementedError` where the stdlib helpers are unavailable (they are Unix-only), are listed in `__all__`, and have doctests.
- **Functions added:** `listxattr`, `getxattr`, `setxattr`, `removexattr`.
- **Tests:** `tests/test_os_utils.py` — added `TestListxattr` (4 tests: empty attribute list, attributes after `setxattr`, missing-file `FileNotFoundError`, non-string `TypeError`), `TestGetxattr` (4 tests: value retrieval, missing-attribute `OSError`, missing-file `FileNotFoundError`, non-string `TypeError` for path/attribute), `TestSetxattr` (4 tests: sets a value, `bytearray`/`memoryview` values, non-bytes-like `TypeError`, non-string `TypeError`), and `TestRemovexattr` (3 tests: removal leaves the attribute list empty, missing-attribute `OSError`, non-string `TypeError`); imported the new helpers.
- **Documentation:** Updated `README.md` "Operating System Utilities Module" prose to list the extended attribute helpers.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_os_utils` — run; `python -m doctest os_utils.py` — OK; `make lint` — clean; `python3 -m mypy os_utils.py tests/test_os_utils.py` — clean; `make audit-contracts` — consistent with pre-existing delegating-wrapper notes; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `os_utils.py`.** Added `walk(top, topdown=True, onerror=None, followlinks=False)`, a validated wrapper around :func:`os.walk` that generates ``(dirpath, dirnames, filenames)`` triples for every directory in a tree rooted at *top* (the directory-traversal companion to `scandir`/`listdir`). Because :func:`os.walk` returns a lazy generator, all arguments are validated eagerly before the iterator is returned: *top* must be a string, *topdown* and *followlinks* must be bools, and *onerror* must be ``None`` or a callable (all ``TypeError`` otherwise); it raises ``NotImplementedError`` where :func:`os.walk` is unavailable. It is listed in `__all__` and has a doctest.
- **Functions added:** `walk`.
- **Tests:** `tests/test_os_utils.py` — added `TestWalk` (9 tests) covering directory-triple yields, descent into subdirectories, `topdown=False`, `followlinks=False`, per-argument `TypeError` validation, and `onerror` invocation with an `OSError`; imported the new helper.
- **Documentation:** Updated `README.md` "Operating System Utilities Module" prose to list `walk`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_os_utils` — run; `python -m doctest os_utils.py` — OK; `make lint` — clean; `python3 -m mypy os_utils.py tests/test_os_utils.py` — clean; `make audit-contracts` — consistent with pre-existing delegating-wrapper notes; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `os_utils.py`.** Added `preadv(fd, buffers, offset)` and `pwritev(fd, buffers, offset)`, validated wrappers around :func:`os.preadv` and :func:`os.pwritev` for positional vectored descriptor I/O (the multi-buffer companions to `pread`/`pwrite` and `readv`/`writev`). `preadv` validates *fd* (`TypeError` for a non-int including `bool`; `ValueError` for a negative value), *buffers* (must be a sequence of writable buffers: `bytearray` or writable `memoryview`), and *offset* (`TypeError` for a non-int including `bool`; `ValueError` for a negative value), fills each buffer in turn starting at *offset* without moving the file descriptor's position, and returns the total byte count; `pwritev` validates *fd* the same way, requires *buffers* to be a sequence of bytes-like objects (`bytes`/`bytearray`/`memoryview`), validates *offset* the same way, writes each buffer in turn starting at *offset* without moving the file descriptor's position, and returns the total byte count. An empty *buffers* sequence is a no-op returning `0`. Both raise `NotImplementedError` where the stdlib helpers are unavailable, are listed in `__all__`, and have doctests.
- **Functions added:** `preadv`, `pwritev`.
- **Tests:** `tests/test_os_utils.py` — added `TestPreadv` (6 tests) and `TestPwritev` (5 tests) covering offset reads/writes without moving the fd, zero-length reads, EOF, bytearray/memoryview buffers, per-argument `TypeError`/`ValueError` validation, and invalid-fd `OSError` paths; imported the new helpers.
- **Documentation:** Updated `README.md` "Operating System Utilities Module" prose to list `preadv` and `pwritev`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_os_utils` — 328 passed (1 skipped), including the 11 new tests; `python -m doctest os_utils.py` — OK; `make lint` — clean; `python3 -m mypy os_utils.py tests/test_os_utils.py` — clean (full `make typecheck` shows only the 17 pre-existing missing-`pytest` import errors of this environment); `make audit-contracts` — notes consistent with pre-existing delegating-wrapper notes for `read`/`write`/`pread`/`pwrite`/`readv`/`writev`; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `os_utils.py`.** Added `readv(fd, buffers)` and `writev(fd, buffers)`, validated wrappers around :func:`os.readv` and :func:`os.writev` for vectored descriptor I/O (the multi-buffer companions to `read`/`write`). `readv` validates *fd* (`TypeError` for a non-int including `bool`; `ValueError` for a negative value) and requires *buffers* to be a sequence of writable buffers (`bytearray` or writable `memoryview`), filling each buffer in turn and returning the total byte count; `writev` validates *fd* the same way and requires *buffers* to be a sequence of bytes-like objects (`bytes`/`bytearray`/`memoryview`), returning the total byte count. An empty *buffers* sequence is a no-op returning `0`. Both raise `NotImplementedError` where the stdlib helpers are unavailable, are listed in `__all__`, and have doctests. (The previous handoff in `.kilo/next_task.md` named `pread`/`pwrite`/`ftruncate`/`fsencode`/`fsdecode`, but those were already implemented and tested, so this session took the next genuine gap instead.)
- **Functions added:** `readv`, `writev`.
- **Tests:** `tests/test_os_utils.py` — added `TestReadv` (7 tests) and `TestWritev` (7 tests) covering pipe/file roundtrips, buffer-fill order, partial reads, writable-`memoryview` buffers, tuple buffers, empty-buffer no-ops, and the `TypeError`/`ValueError`/`OSError` paths; imported the new helpers.
- **Documentation:** Updated `README.md` "Operating System Utilities Module" prose to list `readv` and `writev`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_os_utils` — 313 passed (1 skipped), including the 14 new tests; `python -m doctest os_utils.py` — OK; `make lint` — clean; `python3 -m mypy os_utils.py tests/test_os_utils.py` — clean (full `make typecheck` shows only the 17 pre-existing missing-`pytest` import errors of this environment); `make audit-contracts` — 94 notes (the only new notes are `readv`/`writev` documenting `OSError`, consistent with `read`/`write`); `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after re-embed. No `.github/workflows/**` changes.

## Unreleased

- **Tests — `tests/test_os_utils.py`.** Closed the test gap for the five previously-untested `os_utils` exports `pread`, `pwrite`, `ftruncate`, `fsencode`, and `fsdecode` (positional fd I/O companions to `read`/`write`/`lseek`, the fd companion to `truncate`, and the pure path codecs). Added `TestPread` (7 tests: offset reads without moving the file descriptor, zero-length reads, EOF, per-argument `TypeError`/`ValueError`, invalid-fd `OSError`), `TestPwrite` (7 tests: offset writes with bytearray/memoryview support, byte-count return, validation/`OSError` paths), `TestFtruncate` (7 tests: shrink, extend-with-null-bytes, truncate-to-zero, validation paths), `TestFsencode` (5 tests: str/PathLike/bytes input, unicode, `TypeError`), and `TestFsdecode` (4 tests: bytes/str/PathLike input, `TypeError`); imported the new helpers. Platform-unavailable functions are skipped where the stdlib helpers are absent.
- **Tests:** `tests/test_os_utils.py` — added `TestPread`, `TestPwrite`, `TestFtruncate`, `TestFsencode`, `TestFsdecode`; imported `pread`, `pwrite`, `ftruncate`, `fsencode`, `fsdecode`.
- **Defect class:** test gap closure (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_os_utils` — 299 passed (1 skipped); `python -m doctest os_utils.py` — OK; `make lint` — clean; `make typecheck` — clean for changed files; `make audit-contracts` — only pre-existing delegating-wrapper notes (none for the newly tested functions); `python tools/scan_untested.py` — clean (no exported-but-untested callables); `python tools/refresh_scaffold.py --check` — in sync after re-embed. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `time_utils.py`.** Added `sleep(seconds)`, a validated wrapper around :func:`time.sleep` that suspends execution for *seconds*. It validates *seconds* (`TypeError` for a non-int/float including `bool`; `ValueError` for a negative value), is listed in `__all__`, and has doctests.
- **Functions added:** `sleep`.
- **Tests:** `tests/test_time_utils.py` — added tests covering zero-length sleep, `TypeError` (bool and non-number), and `ValueError` (negative); imported the new helper.
- **Documentation:** Updated `README.md` module index and prose for `time_utils.py` to list `sleep`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).

## Unreleased

- **Extension — `os_utils.py`.** Added `read(fd, n)`, `write(fd, data)`, and `waitstatus_to_exitcode(status)`, validated wrappers around :func:`os.read`, :func:`os.write`, and :func:`os.waitstatus_to_exitcode` for raw-descriptor I/O and for decoding a ``waitpid`` status to an exit code. `read` validates *fd* and *n* (`TypeError` for a non-int including `bool`; `ValueError` for a negative value) and returns up to *n* bytes; `write` validates *fd* and requires *data* to be bytes-like (`bytes`/`bytearray`/`memoryview`) and returns the byte count; `waitstatus_to_exitcode` validates *status* (`TypeError` for a non-int including `bool`; `ValueError` for a negative status or a stopped-process status). All raise `NotImplementedError` where the stdlib helpers are unavailable, are listed in `__all__`, and have doctests.
- **Functions added:** `read`, `write`, `waitstatus_to_exitcode`.
- **Tests:** `tests/test_os_utils.py` — added `TestRead` (8 tests), `TestWrite` (7 tests), and `TestWaitstatusToExitcode` (6 tests) covering pipe/file roundtrips, partial reads, zero-length reads, EOF, bytearray/memoryview writes, stdlib equivalence, POSIX signal/stopped decoding, and the `TypeError`/`ValueError`/`OSError` paths; imported the new helpers.
- **Documentation:** Updated `README.md` "Operating System Utilities Module" prose to list `read`, `write`, and `waitstatus_to_exitcode`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).

## Unreleased

- **Extension — `os_utils.py`.** Added `lseek(fd, offset, whence=os.SEEK_SET)`, a validated wrapper around :func:`os.lseek` that sets the current position of an open file descriptor *fd* to *offset* relative to *whence* (:data:`os.SEEK_SET`/`:data:`os.SEEK_CUR`/`:data:`os.SEEK_END`) and returns the new absolute position as a byte offset from the start of the file. It validates *fd* (`TypeError` for a non-int including `bool`; `ValueError` for a negative descriptor), *offset* (`TypeError` for a non-int including `bool`), and *whence* (`TypeError` for a non-int including `bool`), raises `NotImplementedError` where :func:`os.lseek` is unavailable, is listed in `__all__`, and has a doctest.
- **Functions added:** `lseek`.
- **Tests:** `tests/test_os_utils.py` — added `TestLseek` (6 tests) covering seek-to-start/end, relative `SEEK_CUR` seeks, per-argument `TypeError` validation, negative-fd `ValueError`, and the default-whence signature; imported the new helper.
- **Documentation:** Updated `README.md` "Operating System Utilities Module" prose to list `lseek`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).

## Unreleased

- **Extension — `os_utils.py`.** Added `close(fd)` and `closerange(fd1, fd2)`, validated wrappers around :func:`os.close` and :func:`os.closerange` for closing a single file descriptor and the half-open range `[fd1, fd2)` (the fd-close companions to `pipe`/`dup`). Both validate their arguments (`TypeError` for a non-int including `bool`; `ValueError` for a negative descriptor, or for `fd2 < fd1` in `closerange`), raise `NotImplementedError` where the stdlib helpers are unavailable, and are listed in `__all__` with doctests.
- **Functions added:** `close`, `closerange`.
- **Tests:** `tests/test_os_utils.py` — added `TestClose` (5 tests) and `TestCloserange` (7 tests) covering descriptor release via a real `os.pipe()` pair and a temp file, the empty-range no-op, ignoring unopened descriptors in a range, the `TypeError`/`ValueError` validation paths, and closed/invalid-fd `OSError`; imported the new helpers.
- **Documentation:** Updated `README.md` "Operating System Utilities Module" prose to list `close` and `closerange`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).

## Unreleased

- **Extension — `os_utils.py`.** Added `lstat(path)`, a validated wrapper around :func:`os.lstat` that returns the status of *path* without following symlinks (the no-follow companion to `stat`). It validates *path* (``TypeError`` for a non-string) and is listed in `__all__` with a doctest.
- **Functions added:** `lstat`.
- **Tests:** `tests/test_os_utils.py` — added `TestLstat` (3 tests) covering stat-size behavior, the non-string ``TypeError`` path, and missing-path ``FileNotFoundError``; imported the new helper.
- **Documentation:** Updated `README.md` "Operating System Utilities Module" prose to list `lstat`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).

## Unreleased

- **Extension — `os_utils.py`.** Added `get_blocking(fd)`/`set_blocking(fd, blocking)` and `get_inheritable(fd)`/`set_inheritable(fd, inheritable)`, validated wrappers around :func:`os.get_blocking`, :func:`os.set_blocking`, :func:`os.get_inheritable`, and :func:`os.set_inheritable` for querying and setting a file descriptor's blocking mode and its preserved-across-exec flag. All validate their arguments (`TypeError` for a non-int/*bool*-rejecting *fd* or a non-bool flag; `ValueError` for a negative *fd*), raise `NotImplementedError` where the stdlib helpers are unavailable, and are listed in `__all__` with doctests.
- **Functions added:** `get_blocking`, `set_blocking`, `get_inheritable`, `set_inheritable`.
- **Tests:** `tests/test_os_utils.py` — added `TestGetSetBlocking` (9 tests) and `TestGetSetInheritable` (9 tests) covering stdlib equivalence, mode/flag toggling via a real `os.pipe()` pair, the `TypeError`/`ValueError` validation paths, and closed-fd `OSError`; imported the new helpers.
- **Documentation:** Updated `README.md` "Operating System Utilities Module" prose to list `get_blocking`/`set_blocking` and `get_inheritable`/`set_inheritable`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).

## Unreleased

- **Extension — `time_utils.py`.** Added `mktime(t)`, a validated wrapper around :func:`time.mktime` that converts a :class:`time.struct_time` in local time to a POSIX timestamp. It validates *t* (`TypeError` for a non-`struct_time`) and is listed in `__all__` with doctests.
- **Functions added:** `mktime`.
- **Tests:** `tests/test_time_utils.py` — added `test_mktime_returns_float`, `test_mktime_matches_stdlib`, `test_mktime_type_error` (53 tests total, all passing).
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).

## Unreleased

- **Extension — `os_utils.py`.** Added `removedirs(path)` and `renames(old, new)`, validated wrappers around :func:`os.removedirs` and :func:`os.renames` for recursive directory removal with empty-parent pruning and cross-directory renames with intermediate directory creation. Both validate their string arguments (`TypeError` for a non-str including `bool`) and are listed in `__all__` with doctests.
- **Functions added:** `removedirs`, `renames`.
- **Tests:** `tests/test_os_utils.py` — added `TestRemovedirs` (4 tests) covering recursive removal, non-empty directory rejection, missing path, and `TypeError` validation; added `TestRenames` (4 tests) covering cross-directory rename with parent creation, missing source rejection, and `TypeError` validation for both arguments.
- **Documentation:** Updated `README.md` "Operating System Utilities Module" prose to list `removedirs` and `renames`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).

## Unreleased

- **Extension — `os_utils.py`.** Added `major(device)`, `minor(device)`, and `makedev(major, minor)`, validated wrappers around :func:`os.major`, :func:`os.minor`, and :func:`os.makedev` for splitting and building raw device numbers (e.g. `st_rdev` of a device file; the previous handoff suggested `os.mkfifo`, but that wrapper already exists in `os_utils.py`, so this session took the next genuine `os` gap instead). They validate their arguments (`TypeError` for a non-int including `bool`; `ValueError` for a negative value), raise `NotImplementedError` where the stdlib helpers are unavailable, and are listed in `__all__` with doctests.
- **Functions added:** `major`, `minor`, `makedev`.
- **Tests:** `tests/test_os_utils.py` — added `TestMajor`/`TestMinor`/`TestMakedev` (16 tests, skipped where the stdlib helpers are unavailable) covering stdlib equivalence, `makedev`/`major`/`minor` round-trips (including `(259, 3)`), `/dev/null` integration, and the `TypeError`/`ValueError` validation paths; imported the new helpers.
- **Documentation:** Updated `README.md` "Operating System Utilities Module" prose to list `major`/`minor`/`makedev`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).

## Unreleased

- **Defect fix — `tests/test_xml_sax_utils.py`.** Replaced the last remaining deprecated `tempfile.mktemp()` call (`test_parse_xml_sax_roundtrip`, line 74) with the `tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".xml")` pattern already used across the test suite (`test_tomllib_utils.py`, `test_csv_utils.py`, ...). `mktemp` is deprecated (removed in Python 3.14) and races by returning a path that does not yet exist; the new API returns an open handle and guarantees the file exists. No functional change to the module under test.
- **Validation:** `tests.test_xml_sax_utils` — 11 passed; `make test-full` — 15212 passed (5 skipped); `make lint` — clean; `make typecheck` — clean (610 source files); `make audit-contracts` — only pre-existing delegating-wrapper notes; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; verification battery passed and `.kilo/last_verified.checkpoint` advanced. No `.github/workflows/**` changes.

## Unreleased

- **New module — `toml_utils.py`.** Added TOML serialization and configuration utilities complementing the read-only `tomllib_utils.py` (the standard library `tomllib` cannot write TOML): `dumps_toml` serializes a mapping to a TOML document (nested dicts become tables, lists of dicts become arrays of tables, scalars/arrays are emitted before table headers so output always round-trips through `tomllib.loads`), `write_toml` writes a mapping to a file after serializing so invalid data never truncates an existing file, `get_toml_value`/`set_toml_value` look up or set dotted key paths (the setter returns an unmutated copy), `merge_toml_configs` deep-merges two mappings, `is_valid_toml_data` is a total serializability predicate, and `update_toml_file` deep-merges updates into an existing TOML file. All helpers validate arguments (`TypeError` for non-dict/non-string inputs and non-TOML values, `ValueError` for empty key paths).
- **Tests:** `tests/test_toml_utils.py` — 51 tests covering round-trips (scalars, nested/deeply nested tables and arrays of tables, datetime/date/time, quoted keys, string escaping, inf/nan), validation paths, no-truncation/no-mutation guarantees, and on-disk update merging.
- **Documentation:** Added `toml_utils.py` to the README architecture tree, test tree, and a "Toml Utilities Module" section; registered the module in `pyproject.toml`, the `scaffold.sh` header and embedded `pyproject.toml`, `.kilo/command/scaffold-project.md`, and `tests/test_scaffold.py`.
- **Defect class:** additive extension (new module; no behavior change to existing callers).

## Unreleased

- **Defect fix — `xml_utils.py`, `xml_sax_utils.py`, `xml_dom_utils.py`, `csv_utils.py`.** Replaced deprecated `tempfile.mktemp()` calls in doctests with `tempfile.NamedTemporaryFile(suffix=..., delete=False)` for deterministic, hermetic temporary file creation. The old API is deprecated (removed in Python 3.14) and created race conditions; the new API returns an open file handle and guarantees the file exists. All affected doctests now write bytes directly to the handle and clean up via `os.remove(path)`. No functional changes to module APIs.
- **Validation:** `python -m doctest xml_utils.py xml_sax_utils.py xml_dom_utils.py csv_utils.py` — OK; `tests.test_doctests` — OK; `make lint` — clean; `make typecheck` — clean (608 source files); `make audit-contracts` — only pre-existing delegating-wrapper notes; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; verification battery passed and `.kilo/last_verified.checkpoint` advanced. No `.github/workflows/**` changes.

## Unreleased

- **Defect fix — `os_utils.py`.** Fixed the `isatty(fd)` doctest, which referenced `sys.stdout.fileno()` and raised `io.UnsupportedOperation: fileno` when stdout is captured by the doctest runner, blocking the verification battery. The example now creates a real descriptor pair with `os.pipe()` and checks a pipe (not a tty) plus an invalid fd, both deterministic under captured output.
- **Defect class:** doctest hermeticity (example depended on ambient process stdout; now uses a real `os.pipe()` file descriptor).
- **Validation:** `python -m doctest os_utils.py` — OK; `tests.test_doctests` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — only pre-existing delegating-wrapper notes; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; verification battery passed and `.kilo/last_verified.checkpoint` advanced to HEAD (`ea902e43`). No `.github/workflows/**` changes.

## Unreleased

- **Extension — `os_utils.py`.** Added `dup(fd)` and `isatty(fd)`, validated wrappers around :func:`os.dup` and :func:`os.isatty`. `dup` duplicates a file descriptor and returns the new one (lowest available number); it validates *fd* (``TypeError`` for a non-int including ``bool``; ``ValueError`` for a negative value) and raises ``NotImplementedError`` where :func:`os.dup` is unavailable. `isatty` returns ``True`` if the file descriptor is open and connected to a tty-like device; it validates *fd* (``TypeError`` for a non-int including ``bool``; ``ValueError`` for a negative value). Both are listed in `__all__` with doctests.
- **Functions added:** `dup`, `isatty`.
- **Tests:** `tests/test_os_utils.py` — added `TestDup` covering new descriptor creation, distinct descriptor returned, per-argument ``TypeError`` paths, and negative-fd ``ValueError``; added `TestIsatty` covering boolean return for invalid fd, per-argument ``TypeError`` paths, and negative-fd ``ValueError``; imported the new helpers.
- **Documentation:** Updated `README.md` "Operating System Utilities Module" prose to list `dup` and `isatty`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_os_utils` — 181 passed (1 skipped); `python -m doctest os_utils.py` — OK; `make lint` — clean; `make typecheck` — clean (608 source files); `make audit-contracts` — only pre-existing delegating-wrapper notes (plus `dup` OSError, consistent with `pipe`/`fsync`); `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `os_utils.py`.** Added `pipe2(flags=0)`, a validated wrapper around :func:`os.pipe2` that creates a pair of connected ``(read_fd, write_fd)`` file descriptors with *flags* (such as ``os.O_NONBLOCK``/``os.O_CLOEXEC``) applied atomically to both descriptors. It validates *flags* (``TypeError`` for a non-int including ``bool``; ``ValueError`` for a negative value) and raises ``NotImplementedError`` where :func:`os.pipe2` is unavailable. It is listed in `__all__` with a doctest.
- **Functions added:** `pipe2`.
- **Tests:** `tests/test_os_utils.py` — added `TestPipe2` covering descriptor creation and connected read/write behavior, ``O_CLOEXEC`` and ``O_NONBLOCK`` flag application, the ``TypeError``/``ValueError`` validation paths, and the default-flags signature; imported the new helper.
- **Documentation:** Updated `README.md` "Operating System Utilities Module" prose to list `pipe2`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_os_utils` — passed; `python -m doctest os_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — only pre-existing delegating-wrapper notes; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `os_utils.py`.** Added `pipe()`, a validated wrapper around :func:`os.pipe` that creates a pair of connected ``(read_fd, write_fd)`` file descriptors: data written to *write_fd* can be read from *read_fd*. It raises ``NotImplementedError`` where :func:`os.pipe` is unavailable and is listed in `__all__` with a doctest.
- **Functions added:** `pipe`.
- **Tests:** `tests/test_os_utils.py` — added `TestPipe` covering descriptor creation, connected read/write behavior, distinct non-negative descriptors, and the no-argument signature; imported the new helper.
- **Documentation:** Updated `README.md` "Operating System Utilities Module" prose to list `pipe`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_os_utils` — passed; `python -m doctest os_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — only pre-existing delegating-wrapper notes; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `os_utils.py`.** Added `fdatasync(fd)`, a validated wrapper around :func:`os.fdatasync` that forces buffered data writes on the open file descriptor *fd* to disk (metadata excluded, unlike `fsync`). It validates *fd* (``TypeError`` for a non-int including ``bool``; ``ValueError`` for a negative value) and raises ``NotImplementedError`` where :func:`os.fdatasync` is unavailable. It is listed in `__all__` with a doctest.
- **Functions added:** `fdatasync`.
- **Tests:** `tests/test_os_utils.py` — added `TestFdatasync` covering flushing written data, per-argument ``TypeError`` paths, negative-fd ``ValueError``, and closed-fd ``OSError``; imported the new helper.
- **Documentation:** Updated `README.md` "Operating System Utilities Module" prose to list `fdatasync`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_os_utils` — passed; `python -m doctest os_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — only pre-existing delegating-wrapper notes (plus `fdatasync`, consistent with `fsync`); `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `os_utils.py`.** Added `truncate(path, length)`, a validated wrapper around :func:`os.truncate` that resizes the file at *path* to *length* bytes (shrinking discards trailing content; growing extends with null bytes), and `fsync(fd)`, a validated wrapper around :func:`os.fsync` that forces buffered writes on the open file descriptor *fd* to disk (per-file companion to the existing `sync`). `truncate` validates *path* (``TypeError`` for a non-string) and *length* (``TypeError`` for a non-int including ``bool``; ``ValueError`` for a negative value); `fsync` validates *fd* (``TypeError`` for a non-int including ``bool``; ``ValueError`` for a negative value) and raises ``NotImplementedError`` where :func:`os.fsync` is unavailable. Both are listed in `__all__` with doctests.
- **Functions added:** `truncate`, `fsync`.
- **Tests:** `tests/test_os_utils.py` — added `TestTruncate` (shrink, extend-with-null-bytes, truncate-to-zero, per-argument ``TypeError`` paths, negative-length ``ValueError``, missing-path ``FileNotFoundError``) and `TestFsync` (flushing written data, per-argument ``TypeError`` paths, negative-fd ``ValueError``, closed-fd ``OSError``); imported the new helpers.
- **Documentation:** Updated `README.md` "Operating System Utilities Module" prose to list `truncate` and `fsync`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_os_utils` — 159 passed (1 skipped); `python -m doctest os_utils.py` — OK; `make lint` — clean; `make typecheck` — clean (608 source files); `make audit-contracts` — only pre-existing delegating-wrapper notes (plus `truncate`/`fsync`, consistent with `chmod`/`utime`); `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `os_utils.py`.** Added `utime(path, times=None)`, a validated wrapper around :func:`os.utime` that sets a file's access and modification times (to an ``(atime, mtime)`` pair, or to the current time when *times* is ``None``). It validates *path* (``TypeError`` for a non-string) and *times* (``TypeError`` for a non-sequence, a sequence whose length is not two, or a non-numeric/`bool` element; ``ValueError`` for a non-finite element), raises ``FileNotFoundError`` if *path* does not exist, and is listed in `__all__` with a doctest. This session also re-embedded copies left stale at HEAD by the `link`, `calendar_utils.timegm`, and `shutil_utils.ignore_patterns`/`copy_tree` sessions (`tests/test_scaffold_sync` failed 7 tests at HEAD) via `make refresh-scaffold`.
- **Functions added:** `utime`.
- **Tests:** `tests/test_os_utils.py` — added `TestUtime` covering setting atime/mtime, list/float inputs, the ``None`` current-time path, per-argument ``TypeError`` paths (path, non-sequence/wrong-length/non-numeric times), the non-finite ``ValueError`` path, and missing-path ``FileNotFoundError``; imported the new helper.
- **Documentation:** Updated `README.md` "Operating System Utilities Module" prose to list `utime`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers), plus scaffold-sync repair for the stale embedded copies.
- **Validation:** `python -m unittest tests.test_os_utils` — passed; `python -m doctest os_utils.py` — OK; `make lint` — clean; `make typecheck` — clean for changed files; `make audit-contracts` — only pre-existing delegating-wrapper notes (plus `utime`, consistent with `chmod`/`link`); `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `os_utils.py`.** Added `link(src, dst)`, a validated wrapper around :func:`os.link` that creates a hard link at *dst* pointing to the file *src* (natural companion to `symlink`; shares the same inode). It validates *src* and *dst* (``TypeError`` for a non-string), raises ``FileExistsError`` if *dst* already exists and ``FileNotFoundError`` if *src* does not exist; it is listed in `__all__` with a doctest.
- **Functions added:** `link`.
- **Tests:** `tests/test_os_utils.py` — added `TestLink` covering hard-link creation, shared inode and content, per-argument non-string ``TypeError`` paths, missing-source ``FileNotFoundError``, and existing-destination ``FileExistsError``; imported the new helper.
- **Documentation:** Updated `README.md` "Operating System Utilities Module" prose to list `link`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_os_utils.TestLink` — passed; `python -m doctest os_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — only pre-existing delegating-wrapper notes (plus `link`, consistent with `symlink`); `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `os_utils.py`.** Added `symlink(src, dst, target_is_directory=False)`, a validated wrapper around :func:`os.symlink` that creates a symbolic link at *dst* pointing to *src* (natural companion to `readlink`). It validates *src* and *dst* (``TypeError`` for a non-string) and *target_is_directory* (``TypeError`` for a non-bool), and raises ``FileExistsError`` if *dst* already exists; it is listed in `__all__` with a doctest.
- **Functions added:** `symlink`.
- **Tests:** `tests/test_os_utils.py` — added `TestSymlink` covering symlink creation and target resolution, per-argument non-string ``TypeError`` paths, the non-bool ``target_is_directory`` ``TypeError`` path, and the existing-destination ``FileExistsError`` path; imported the new helper.
- **Documentation:** Updated `README.md` "Operating System Utilities Module" prose to list `symlink`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_os_utils.TestSymlink` — passed; `python -m doctest os_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — only pre-existing notes; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `os_utils.py`.** Added `rmdir(path)`, a validated wrapper around :func:`os.rmdir` that removes the empty directory at *path*. It validates *path* (``TypeError`` for a non-string) and is listed in `__all__` with a doctest.
- **Functions added:** `rmdir`.
- **Tests:** `tests/test_os_utils.py` — added `TestRmdir` covering directory removal, missing-directory ``FileNotFoundError``, non-empty-directory ``OSError``, and the non-string ``TypeError`` path; imported the new helper.
- **Documentation:** Updated `README.md` "Operating System Utilities Module" prose to list `rmdir`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_os_utils.TestRmdir` — passed; `python -m doctest os_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — only pre-existing notes; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `os_utils.py`.** Added `scandir(path=".")`, a validated wrapper around :func:`os.scandir` that returns an iterator of :class:`os.DirEntry` objects for *path*. It validates *path* (``TypeError`` for a non-string) and is listed in `__all__` with a doctest.
- **Functions added:** `scandir`.
- **Tests:** `tests/test_os_utils.py` — added `TestScandir` covering entry retrieval, :class:`os.DirEntry` instances, the default current-directory path, the non-string ``TypeError`` path, and missing-directory ``FileNotFoundError``; imported the new helper.
- **Documentation:** Updated `README.md` "Operating System Utilities Module" prose to list `scandir`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_os_utils.TestScandir` — passed; `python -m doctest os_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — only pre-existing notes; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `os_utils.py`.** Added `access(path, mode)`, a validated wrapper around :func:`os.access` that checks whether the real uid/gid can access *path* in *mode* (one of :data:`os.F_OK`, :data:`os.R_OK`, :data:`os.W_OK`, :data:`os.X_OK`, or a bitwise combination). It validates *path* (``TypeError`` for a non-string) and *mode* (``TypeError`` for a non-int including ``bool``; ``ValueError`` for negative values) and returns a bool, listed in `__all__` with a doctest.
- **Functions added:** `access`.
- **Tests:** `tests/test_os_utils.py` — added `TestAccess` covering existence/read/write/execute checks, missing-file returning ``False``, per-argument non-string/non-int ``TypeError`` paths, and negative-mode ``ValueError``; imported the new helper.
- **Documentation:** Updated `README.md` "Operating System Utilities Module" prose to list `access`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_os_utils.TestAccess` — passed; `python -m doctest os_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — only pre-existing notes; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `os_utils.py`.** Added `chown(path, uid, gid)`, a validated wrapper around :func:`os.chown` that changes the owner and group of a file. It validates *path* (``TypeError`` for a non-string) and *uid*/*gid* (``TypeError`` for a non-int including ``bool``) and is listed in `__all__` with a doctest.
- **Functions added:** `chown`.
- **Tests:** `tests/test_os_utils.py` — added `TestChown` covering unchanged-ownership, per-argument non-int/bool ``TypeError`` paths, and missing-file ``FileNotFoundError``; imported the new helper.
- **Documentation:** Updated `README.md` "Operating System Utilities Module" prose to list `chown`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_os_utils.TestChown` — passed; `python -m doctest os_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — only pre-existing notes; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `os_utils.py`.** Added `chmod(path, mode)`, a validated wrapper around :func:`os.chmod` that changes a file's permission bits. It validates *path* (``TypeError`` for a non-string) and *mode* (``TypeError`` for a non-int including ``bool``; ``ValueError`` for negative or out-of-range values) and is listed in `__all__` with a doctest.
- **Functions added:** `chmod`.
- **Tests:** `tests/test_os_utils.py` — added `TestChmod` covering mode changes, non-string/non-int ``TypeError`` paths, out-of-range ``ValueError`` paths, and missing-file ``FileNotFoundError``; imported the new helper.
- **Documentation:** Updated `README.md` "Operating System Utilities Module" prose to list `chmod`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_os_utils.TestChmod` — passed; `python -m doctest os_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — only pre-existing notes; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased It validates *src* and *dst* (``TypeError`` for a non-string; ``FileNotFoundError`` if *src* does not exist) and is listed in `__all__` with a doctest.
- **Functions added:** `replace`.
- **Tests:** `tests/test_os_utils.py` — added `TestReplace` covering atomic replacement, destination overwrite, non-string ``TypeError`` paths for both arguments, and missing-source ``FileNotFoundError``; imported the new helper.
- **Documentation:** Updated `README.md` "Operating System Utilities Module" prose to list `replace` alongside `rename` and `realpath`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_os_utils` — passed; `python -m doctest os_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — only pre-existing notes; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `os_utils.py`.** Added `readlink(path)`, a validated wrapper around :func:`os.readlink` that returns the target of the symbolic link at *path* without resolving it recursively. It validates *path* (``TypeError`` for a non-string; ``OSError`` if *path* is not a symbolic link or does not exist) and is listed in `__all__` with a doctest.
- **Functions added:** `readlink`.
- **Tests:** `tests/test_os_utils.py` — added `TestReadlink` covering symlink target retrieval, non-symlink paths raising `OSError`, missing paths raising `FileNotFoundError`, and the non-string ``TypeError`` path; imported the new helper.
- **Documentation:** Updated `README.md` "Operating System Utilities Module" prose to list `readlink` alongside `realpath`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_os_utils` — passed; `python -m doctest os_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — only pre-existing notes; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `socket_utils.py`.** Added `is_ipv4_address(host)`, a validated wrapper around :func:`socket.inet_pton` that returns ``True`` when *host* is a valid IPv4 address string (and ``False`` otherwise). It validates *host* (``TypeError`` for a non-string) and is listed in `__all__` with a doctest.
- **Functions added:** `is_ipv4_address`.
- **Tests:** `tests/test_socket_utils.py` — added tests covering valid IPv4 addresses, rejection of IPv6 and malformed addresses, and the non-string ``TypeError`` path; imported the module.
- **Documentation:** Updated `README.md` "Socket Utilities Module" prose to list `is_ipv4_address` alongside `is_ipv6_address`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_socket_utils` — passed; `python -m doctest socket_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — only pre-existing notes; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `time_utils.py`.** Added `strptime(string, format)`, a validated wrapper around :func:`time.strptime` that parses a time string according to *format* and returns a :class:`time.struct_time`. It validates *string* and *format* (``TypeError`` for a non-``str`` including ``bool``; ``ValueError`` when *string* does not match *format*) and is listed in `__all__` with doctests.
- **Functions added:** `strptime`.
- **Tests:** `tests/test_time_utils.py` — added `test_strptime_returns_struct_time`, `test_strptime_matches_stdlib`, `test_strptime_string_type_error`, `test_strptime_string_rejects_bool`, `test_strptime_format_type_error`, `test_strptime_format_rejects_bool`, and `test_strptime_value_error` covering the struct-time result and fields, stdlib equivalence, and the type/value validation paths; imported the new helper.
- **Documentation:** Updated `README.md` module index line and "Time Utility Functions" prose for `time_utils.py` to list `strptime`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_time_utils` — passed; `python -m doctest time_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `pstats_utils.py`.** Added `print_callers(stats, *restrictions)` and `print_callees(stats, *restrictions)`, validated wrappers around :meth:`pstats.Stats.print_callers` and :meth:`pstats.Stats.print_callees` that print the callers and callees of each profiled function. Both validate *stats* (``TypeError`` for a non-:class:`pstats.Stats`), return *stats*, and are listed in `__all__`.
- **Functions added:** `print_callers`, `print_callees`.
- **Tests:** `tests/test_pstats_utils.py` — added `TestPrintCallers` and `TestPrintCallees` covering the stats-object return, the no-output path for a non-matching restriction, and the non-stats ``TypeError`` path; imported the new helpers.
- **Documentation:** Updated `README.md` module index line and "Profiling statistics utilities" prose for `pstats_utils.py` to list `print_callers`/`print_callees`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_pstats_utils` — passed; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — only pre-existing notes; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `code_utils.py`.** Added `run_source(source, locals=None, filename="<input>")`, a validated wrapper around :class:`code.InteractiveConsole` that executes a Python source snippet in an isolated namespace and captures its stdout as a ``(output, more)`` tuple. It validates *source* (``TypeError`` for a non-str) and is listed in `__all__` with doctests.
- **Functions added:** `run_source`.
- **Tests:** `tests/test_code_utils.py` — added `TestRunSource` covering printed-output capture, empty output for non-printing source, namespace writes, incomplete-source reporting, and the non-str ``TypeError`` path; imported the new helper.
- **Documentation:** Updated `README.md` module index line and "Interactive Console Utilities Module" prose for `code_utils.py` to list `run_source`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_code_utils` — passed; `python -m doctest code_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — only pre-existing notes; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `time_utils.py`.** Added `gmtime(timestamp)`, a validated wrapper around :func:`time.gmtime` that converts a POSIX timestamp to a UTC :class:`time.struct_time`. It validates *timestamp* (``TypeError`` for a non-real number including ``bool``; ``ValueError`` for non-finite values) and is listed in `__all__` with doctests.
- **Functions added:** `gmtime`.
- **Tests:** `tests/test_time_utils.py` — added `test_gmtime_returns_struct_time`, `test_gmtime_matches_stdlib`, `test_gmtime_type_error`, `test_gmtime_rejects_bool`, and `test_gmtime_rejects_non_finite` covering the struct-time result and fields, stdlib equivalence, and the type/value validation paths; imported the new helper.
- **Documentation:** Updated `README.md` module index line and "Time Utility Functions" prose for `time_utils.py` to list `gmtime`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_time_utils` — passed; `python -m doctest time_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `gc_utils.py`.** Added `freeze()`, `unfreeze()`, and `get_freeze_count()`, validated wrappers around :func:`gc.freeze`, :func:`gc.unfreeze`, and :func:`gc.get_freeze_count` for moving tracked objects into a permanent (uncollected) generation. All are listed in `__all__` with doctests.
- **Functions added:** `freeze`, `unfreeze`, `get_freeze_count`.
- **Tests:** `tests/test_gc_utils.py` — added `test_freeze_unfreeze_get_freeze_count` covering freeze/unfreeze round-trip and count consistency; imported the new helpers.
- **Documentation:** Updated `README.md` module index line for `gc_utils.py` to list the new freeze helpers.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_gc_utils` — passing; `python -m doctest gc_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `os_utils.py`.** Added `realpath(path)`, a validated wrapper around :func:`os.path.realpath` that returns the canonical absolute path of *path*, eliminating symbolic links and ``.``/``..`` components. It validates *path* (``TypeError`` for a non-string), is listed in `__all__`, and has a doctest.
- **Functions added:** `realpath`.
- **Tests:** `tests/test_os_utils.py` — added `TestRealpath` covering symlink resolution, absolute-path return, string return type, and the non-string ``TypeError`` path; imported the new helper.
- **Documentation:** Updated `README.md` module index line and "Operating System Utilities Module" prose for `os_utils.py` to list `realpath`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_os_utils` — passing; `python -m doctest os_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — only pre-existing notes (`os_utils.py:strerror`/`fspath`, `pathlib_utils.py:owner`/`group`, `threading_utils.py:get_native_id`); `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `os_utils.py`.** Added nine validated wrappers around standard library `:mod:os` functions for directory and file operations:
  - `chdir(path)` — change the current working directory.
  - `listdir(path=".")` — list directory entries.
  - `mkdir(path, mode=0o777, exist_ok=False)` — create a single directory.
  - `makedirs(path, mode=0o777, exist_ok=False)` — create directories recursively.
  - `remove(path)` — remove a file.
  - `rename(src, dst)` — rename a file or directory.
  - `stat(path)` — return file status (following symlinks).
  - `getloadavg()` — return system load averages (1, 5, 15 min); Unix only.
  - `getlogin()` — return the controlling terminal login name; Unix only.
  - `sync()` — force filesystem buffers to disk; Unix only.
  All functions validate their inputs (``TypeError`` for invalid types, ``ValueError`` for invalid values), delegate to the corresponding `:mod:os` function, and are listed in `__all__` with doctests.
- **Functions added:** `chdir`, `listdir`, `mkdir`, `makedirs`, `remove`, `rename`, `stat`, `getloadavg`, `getlogin`, `sync`.
- **Tests:** `tests/test_os_utils.py` — added `TestChdir`, `TestListdir`, `TestMkdir`, `TestMakedirs`, `TestRemove`, `TestRename`, `TestStat`, `TestGetloadavg`, `TestGetlogin`, `TestSync` covering success paths, edge cases, and validation error paths; imported the new helpers (91 tests total, all passing).
- **Documentation:** Updated `README.md` module index line for `os_utils.py` to list the new directory and file operations.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_os_utils` — 91 passed; `python -m doctest os_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — only pre-existing notes (`os_utils.py:strerror`/`fspath`, `pathlib_utils.py:owner`/`group`, `threading_utils.py:get_native_id`); `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `select_utils.py`.** Added the poll event constants `POLLIN`, `POLLOUT`, `POLLERR`, `POLLHUP`, and `POLLNVAL` (re-exported from the standard library `:mod:select`), plus `poll_once(fd, events, timeout=None)`, a validated convenience helper that creates a short-lived `:class:`select.poll`` object, registers *fd* for *events*, waits up to *timeout* seconds, and returns the ``(fd, event)`` pairs reported for *fd*. All are listed in `__all__`, and `poll_once` has a doctest.
- **Functions added:** `poll_once`.
- **Constants added:** `POLLIN`, `POLLOUT`, `POLLERR`, `POLLHUP`, `POLLNVAL`.
- **Tests:** `tests/test_select_utils.py` — added `TestPollConstants` (constants are positive ints matching `:mod:select`) and `TestPollOnce` (unreadable read end returns `[]`, writable write end reports `POLLOUT`, timeout `None` returns when the peer closes, and the `TypeError`/`ValueError` validation paths); imported the new helpers (28 tests total, all passing).
- **Documentation:** Updated `README.md` module index line and "I/O multiplexing utilities" prose for `select_utils.py` to list `poll_once` and the poll event constants.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_select_utils` — 28 passed; `python -m doctest select_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — only pre-existing notes (`os_utils.py:strerror`/`fspath`, `pathlib_utils.py:owner`/`group`, `threading_utils.py:get_native_id`); `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `greeting_utils.py`.** Added four validated standardized message formatters to the existing greeting utilities:
  - `format_warning(name, message="Warning")` returns `"{name}, {message}!"`.
  - `format_error(name, message="Error")` returns `"{name}, {message}!"`.
  - `format_info(name, message="Info")` returns `"{name}, {message}!"`.
  - `format_success(name, message="Success")` returns `"{name}, {message}!"`.
  Each validates its inputs (``TypeError`` for a non-``str`` name or message) and is listed in `__all__` with doctests.
- **Functions added:** `format_warning`, `format_error`, `format_info`, `format_success`.
- **Tests:** `tests/test_greeting_utils.py` — added `TestFormatWarning`, `TestFormatError`, `TestFormatInfo`, and `TestFormatSuccess` covering defaults, custom messages, empty names, and the ``TypeError`` paths; imported the new helpers.
- **Documentation:** Updated `README.md` module index line and "Greeting Utilities Module" prose for `greeting_utils.py` to list `format_error`/`format_info`/`format_success`/`format_warning`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_greeting_utils` — passed; `python -m doctest greeting_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 new issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `uuid_utils.py`.** Added two validated wrappers around standard library `:mod:uuid` functions:
  - `getnode()` returns the hardware address as a 48-bit positive integer (delegates to `:func:`uuid.getnode``).
  - `get_time(uuid_str)` extracts the 60-bit timestamp from a UUID1 string (delegates to `:func:`uuid.UUID.time`` on a parsed UUID; validates input is a string).
  Both are listed in `__all__` with doctests.
- **Functions added:** `getnode`, `get_time`.
- **Tests:** `tests/test_uuid_utils.py` — added `TestGetnode` and `TestGetTime` covering return types, values, consistency, and error paths (TypeError for non-string input, ValueError for invalid UUID); imported the new helpers.
- **Documentation:** Updated `README.md` module index line and "UUID Utilities Module" prose for `uuid_utils.py` to list `generate_uuid3`/`generate_uuid5`/`getnode`/`get_time`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_uuid_utils` — passed; `python -m doctest uuid_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 new issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `math_utils.py`.** Added validated wrappers around standard library `:func:`math.prod``, `:func:`math.comb``, and `:func:`math.perm``:
  - `prod(values, *, start=1)` returns the product of an iterable of real numbers, defaulting the empty-product to *start* (validates iterability and each element, raising ``TypeError``/``ValueError`` on bad input).
  - `comb(n, k)` returns the number of ways to choose *k* items from *n* without repetition (validates non-negative ints with *k* <= *n*).
  - `perm(n, k=None)` returns the number of ordered choices of *k* items from *n* (defaults *k* to *n*, i.e. ``n!``).
  All three validate their inputs (``TypeError`` for non-ints including ``bool``; ``ValueError`` for negative values or *k* > *n*), are listed in `__all__`, and have doctests.
- **Functions added:** `prod`, `comb`, `perm`.
- **Tests:** `tests/test_math_utils.py` — added `TestProd`, `TestComb`, and `TestPerm` covering known values, stdlib equivalence, edge cases (empty iterable, *k* = 0, *k* = n), and the type/value error paths; imported the new helpers.
- **Documentation:** Updated `README.md` module index line and "Mathematical Utilities Module" prose for `math_utils.py` to list `comb`/`perm`/`prod`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_math_utils` — passed; `python -m doctest math_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 new issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `typing_utils.py`.** Added re-exports of five core typing constructs from the standard library `typing` module:
  - `Annotated` — attaches metadata to type hints (e.g., `Annotated[int, "description", 42]`).
  - `Concatenate` — combines a fixed leading parameter with a `ParamSpec` for decorator typing.
  - `Generic` — base class for generic type parameterization (e.g., `class Container(Generic[T])`).
  - `NewType` — creates distinct types at static check time with zero runtime cost (e.g., `UserId = NewType("UserId", int)`).
  - `Protocol` — defines structural subtyping interfaces supporting `isinstance` checks when decorated with `runtime_checkable`.
  All five are listed in `__all__` with type identity tests and usage examples in `tests/test_typing_utils.py`.
- **Functions/constructs added:** `Annotated`, `Concatenate`, `Generic`, `NewType`, `Protocol`.
- **Tests:** `tests/test_typing_utils.py` — added `test_annotated_reexport`, `test_concatenate_reexport`, `test_generic_reexport`, `test_newtype_reexport`, `test_protocol_reexport` for identity verification, plus `test_annotated_usage`, `test_newtype_usage`, `test_protocol_usage`, `test_generic_usage`, `test_concatenate_usage` for behavioral examples; imported the new helpers.
- **Documentation:** Updated `README.md` "Typing Utilities Module" prose for `typing_utils.py` to list the new re-exports.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_typing_utils` — 38 passed; `python -m doctest typing_utils.py` — OK; `make lint` — clean (pre-existing issues in unrelated files); `make typecheck` — clean; `make audit-contracts` — 0 new issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `sys_utils.py`.** Added a validated wrapper around standard library `:func:`sys.set_int_max_str_digits`` as the setter companion to the existing `:func:`get_int_max_str_digits``:
  - `set_int_max_str_digits(maxdigits)` sets the maximum number of digits allowed in int-to-str conversion (delegates to :func:`sys.set_int_max_str_digits`); ``0`` means unlimited. It validates its input (``TypeError`` for a non-integer, ``ValueError`` for a negative value) and is listed in `__all__` with a doctest.
- **Functions added:** `set_int_max_str_digits`.
- **Tests:** `tests/test_sys_utils.py` — added `TestSetIntMaxStrDigits` covering delegation to the stdlib, round-trip get/set, and the type/value validation error paths; imported the new helper.
- **Documentation:** Updated `README.md` module index line and "Python runtime and system information utilities" prose for `sys_utils.py`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_sys_utils` — passed; `python -m doctest sys_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 new issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `locale_utils.py`.** Added validated wrappers around standard library `:mod:locale` functions on top of the existing locale-identifier helpers:
  - `getdefaultlocale()` returns the current locale setting as a ``(language_code, encoding)`` tuple (delegates to :func:`locale.getdefaultlocale`).
  - `normalize(locale_name)` returns a normalized locale code (delegates to :func:`locale.normalize`).
  - `strcoll(string1, string2)` compares two strings according to the current locale (delegates to :func:`locale.strcoll`).
  - `strxfrm(string)` returns a string that sorts according to the current locale (delegates to :func:`locale.strxfrm`).
  - `format_string(format_spec, val, grouping=False, monetary=False)` formats a number (delegates to :func:`locale.format_string`).
  - `currency(val, symbol=True, grouping=False, international=False)` formats a number as a currency string (delegates to :func:`locale.currency`).
  - `atof(string)` parses a localized string into a float (delegates to :func:`locale.atof`).
  - `atoi(string)` parses a localized string into an int (delegates to :func:`locale.atoi`).
  - `delocalize(string)` removes locale-specific formatting from a number string (delegates to :func:`locale.delocalize`).
  All functions validate their inputs and raise ``TypeError`` on invalid arguments, and are listed in `__all__` with doctests.
- **Functions added:** `getdefaultlocale`, `normalize`, `strcoll`, `strxfrm`, `format_string`, `currency`, `atof`, `atoi`, `delocalize`.
- **Tests:** `tests/test_locale_utils.py` — added tests covering delegation to the stdlib (via mocking), input validation, and the type-error paths for every new helper; imported the new helpers.
- **Documentation:** Updated `README.md` module index line and "Locale Utilities Module" prose for `locale_utils.py`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_locale_utils` — passed; `python -m doctest locale_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 new issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `sys_utils.py`.** Added two validated wrappers around standard library `:mod:sys` filesystem-encoding introspection:
  - `getfilesystemencoding()` returns the encoding Python uses to convert Unicode filenames to and from bytes (delegates to :func:`sys.getfilesystemencoding`).
  - `getfilesystemencodeerrors()` returns the error handler applied when a filename cannot be decoded or encoded using the filesystem encoding (delegates to :func:`sys.getfilesystemencodeerrors`).
  Both return non-empty strings and are listed in `__all__` with doctests.
- **Functions added:** `getfilesystemencoding`, `getfilesystemencodeerrors`.
- **Tests:** `tests/test_sys_utils.py` — added `TestGetFilesystemEncoding` covering the returned string type, non-emptiness, and stdlib equivalence for both helpers; imported the new helpers.
- **Documentation:** Updated `README.md` module index line and "Python runtime and system information utilities" prose for `sys_utils.py` to list `getfilesystemencoding`/`getfilesystemencodeerrors`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_sys_utils` — passed; `python -m doctest sys_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 new issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `sys_utils.py`.** Added validated wrappers around standard library `:mod:sys` introspection facilities:
  - `exc_info()` returns the active exception's ``(type, value, traceback)`` tuple, or ``(None, None, None)`` when no exception is being handled (delegates to :func:`sys.exc_info`).
  - `settrace(func)` installs a trace function (or ``None`` to disable tracing) and returns the previous one (delegates to :func:`sys.settrace`); `gettrace()` returns the current trace function (delegates to :func:`sys.gettrace`).
  - `setprofile(func)` installs a profile function (or ``None`` to disable profiling) and returns the previous one (delegates to :func:`sys.setprofile`); `getprofile()` returns the current profile function (delegates to :func:`sys.getprofile`).
  All validate *func* (`TypeError` for a non-callable, non-`None` value) and are listed in `__all__` with doctests.
- **Functions added:** `exc_info`, `settrace`, `gettrace`, `setprofile`, `getprofile`.
- **Tests:** `tests/test_sys_utils.py` — added `TestExcInfo`, `TestSettraceGettrace`, and `TestSetprofileGetprofile` covering exception-info capture, trace/profile install/read roundtrips, and the non-callable `TypeError` paths; imported the new helpers (32 tests total, all passing).
- **Documentation:** Updated `README.md` module index line and "Python runtime and system information utilities" prose for `sys_utils.py` to list `exc_info`, `settrace`/`gettrace`, and `setprofile`/`getprofile`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_sys_utils` — passed (32 tests); `python -m doctest sys_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 new issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `platform_utils.py`.** Added three validated wrappers around standard library `:mod:platform` functions that take no arguments:
  - `get_architecture()` returns the platform's architecture as a ``(bitness, linkage)`` tuple of strings (delegates to :func:`platform.architecture`).
  - `get_libc_ver()` returns the libc version as a ``(libc_name, version)`` tuple whose elements may be ``None`` (delegates to :func:`platform.libc_ver`).
  - `get_mac_ver()` returns the macOS version as a ``(release, versioninfo, machine)`` tuple; on non-macOS platforms the elements are empty (delegates to :func:`platform.mac_ver`).
  All three are listed in `__all__` with doctests.
- **Functions added:** `get_architecture`, `get_libc_ver`, `get_mac_ver`.
- **Tests:** `tests/test_platform_utils.py` — added `TestGetArchitecture`, `TestGetLibcVer`, and `TestGetMacVer` covering the tuple shape and element types; imported the new helpers.
- **Documentation:** Updated `README.md` module index line for `platform_utils.py` to list the new helpers.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_platform_utils` — passed; `python -m doctest platform_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 new issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `sys_utils.py`.** Added `getsizeof(obj, default=0)`, a validated wrapper around :func:`sys.getsizeof` that returns an object's memory footprint in bytes. It validates *default* (`TypeError` for a non-int/non-`None` value) and forwards *default* to :func:`sys.getsizeof` when the object lacks ``__sizeof__``. Listed in `__all__` with doctests.
- **Functions added:** `getsizeof`.
- **Tests:** `tests/test_sys_utils.py` — added `TestGetSizeof` covering int/str/list/dict sizing, stdlib equivalence, the `default` argument (including `None`), and the invalid-default `TypeError` path; imported the new helper.
- **Documentation:** Updated `README.md` "Python runtime and system information utilities" prose for `sys_utils.py` to list `getsizeof`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_sys_utils` — passed; `python -m doctest sys_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 new issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `fractions_utils.py`.** Added a validated wrapper around :func:`round` for :class:`fractions.Fraction` objects:
  - `round(value, ndigits=None)` returns an ``int`` when *ndigits* is omitted or ``None`` (rounding to the nearest integer), or a ``Fraction`` when *ndigits* is provided (rounding to the specified number of decimal places using banker's rounding).
  The function validates its inputs, raising ``TypeError`` for invalid *ndigits* and ``ValueError`` for values that cannot be converted to a Fraction.
- **Functions added:** `round`.
- **Tests:** `tests/test_fractions_utils.py` — added `TestRound` class with `test_round_no_ndigits`, `test_round_integer`, `test_round_with_ndigits`, `test_round_zero_ndigits`, `test_round_type_error_ndigits`, and `test_round_type_error_value`; imported the new helper.
- **Documentation:** Updated `README.md` module index line for `fractions_utils.py` to list `round`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_fractions_utils` — passed; `python -m doctest fractions_utils.py` — OK; `make lint` — clean; `make typecheck` — clean (fractions_utils.py); `make audit-contracts` — 0 new issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `time_utils.py`.** Added eight validated wrappers around :mod:`time` functions for high-resolution and CPU-time measurements:
  - `time_ns()` returns the current time in nanoseconds since the epoch.
  - `perf_counter_ns()` returns the high-resolution performance counter in nanoseconds.
  - `monotonic_ns()` returns the monotonic clock in nanoseconds.
  - `process_time()` returns the sum of system and user CPU time of the current process in seconds.
  - `process_time_ns()` returns the process CPU time in nanoseconds.
  - `thread_time()` returns the sum of system and user CPU time of the current thread in seconds.
  - `thread_time_ns()` returns the thread CPU time in nanoseconds.
  All functions take no arguments, are listed in `__all__`, and have doctests.
- **Functions added:** `time_ns`, `perf_counter_ns`, `monotonic_ns`, `process_time`, `process_time_ns`, `thread_time`, `thread_time_ns`.
- **Tests:** `tests/test_time_utils.py` — added `test_time_ns_returns_int`, `test_perf_counter_ns_returns_int`, `test_monotonic_ns_returns_int`, `test_process_time_returns_float`, `test_process_time_ns_returns_int`, `test_thread_time_returns_float`, `test_thread_time_ns_returns_int`, and `test_time_ns_monotonic_increases`; imported the new helpers.
- **Documentation:** Updated `README.md` "Time Utilities Module" prose for `time_utils.py` to list the new helpers.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_time_utils` — passed; `python -m doctest time_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `time_utils.py`.** Added two validated wrappers around :func:`time.monotonic` and :func:`time.perf_counter` for measuring elapsed time without being affected by system clock adjustments:
  - `monotonic()` returns the current value of the monotonic clock (which cannot go backward) as a float in fractional seconds.
  - `perf_counter()` returns the current value of the high-resolution performance counter as a float in fractional seconds, suitable for short-duration benchmarking.
  Both functions take no arguments, are listed in `__all__`, and have doctests.
- **Functions added:** `monotonic`, `perf_counter`.
- **Tests:** `tests/test_time_utils.py` — added `test_monotonic_returns_float` and `test_perf_counter_returns_float`; imported the new helpers.
- **Documentation:** Updated `README.md` module index line and prose for `time_utils.py` to list `monotonic`, `perf_counter`, and `parse_duration`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_time_utils` — passed; `python -m doctest time_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `string_utils.py`.** Added two validated wrappers around :meth:`str.removeprefix` and :meth:`str.removesuffix` (Python 3.9+) for removing prefixes and suffixes from strings:
  - `removeprefix(text, prefix)` — removes *prefix* from *text* if present, otherwise returns *text* unchanged.
  - `removesuffix(text, suffix)` — removes *suffix* from *text* if present, otherwise returns *text* unchanged.
  Both functions validate their inputs (`TypeError` for non-strings) and are listed in `__all__` with doctests.
- **Functions added:** `removeprefix`, `removesuffix`.
- **Tests:** `tests/test_string_utils.py` — added `TestRemoveprefix` and `TestRemovesuffix` covering basic behavior, edge cases (empty strings, exact matches, Unicode), and validation error paths; imported the new helpers.
- **Documentation:** Updated `README.md` module index line and "String Utilities Module" prose for `string_utils.py` to list the new helpers.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_string_utils` — passed; `python -m doctest string_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — only the pre-existing notes; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after refresh; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `string_utils.py`.** Added eighteen validated wrappers around :class:`str` methods for splitting, prefix/suffix checking, replacement, counting, finding, character classification, joining, and padding:
  - `split(text, sep=None, maxsplit=-1)` — split on whitespace or a delimiter.
  - `startswith(text, prefix, start=0, end=None)` / `endswith(text, suffix, start=0, end=None)` — prefix/suffix checks with optional bounds.
  - `replace(text, old, new, count=-1)` — replace occurrences with optional limit.
  - `count(text, sub, start=0, end=None)` / `find(text, sub, start=0, end=None)` — count non-overlapping occurrences or find the first index.
  - `isalnum(text)`, `isalpha(text)`, `isdigit(text)`, `islower(text)`, `isupper(text)`, `isspace(text)`, `istitle(text)` — character classification predicates.
  - `join(text, iterable)`, `zfill(text, width)`, `center(text, width, fillchar=" ")`, `ljust(text, width, fillchar=" ")`, `rjust(text, width, fillchar=" ")` — joining and padding utilities.
  Each function validates its inputs (`TypeError` for non-strings, `ValueError` for invalid widths/fillchars) and is listed in `__all__` with doctests.
- **Functions added:** `split`, `startswith`, `endswith`, `replace`, `count`, `find`, `isalnum`, `isalpha`, `isdigit`, `islower`, `isupper`, `isspace`, `istitle`, `join`, `zfill`, `center`, `ljust`, `rjust`.
- **Tests:** `tests/test_string_utils.py` — added `TestSplit`, `TestStartswith`, `TestEndswith`, `TestReplace`, `TestCount`, `TestFind`, `TestIsalnum`, `TestIsalpha`, `TestIsdigit`, `TestIslower`, `TestIsupper`, `TestIsspace`, `TestIstitle`, `TestJoin`, `TestZfill`, `TestCenter`, `TestLjust`, `TestRjust` covering basic behavior, edge cases (empty strings, bounds, Unicode), and validation error paths; imported the new helpers (450 tests total, all passing).
- **Documentation:** Updated `README.md` module index line and "String Utilities Module" prose for `string_utils.py` to list the new helpers and describe their purpose.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_string_utils` — passed (450 tests); `python -m doctest string_utils.py` — OK (138 tests); `make lint` — clean; `make typecheck` — clean (no new errors; pre-existing `test_csv_utils.py` assignment errors unrelated); `make audit-contracts` — only the pre-existing notes; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync after refresh; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `textwrap_utils.py`.** Enhanced `fill_text` with `initial_indent` and `subsequent_indent` parameters, validated wrappers around :func:`textwrap.fill` that let callers control the leading text of the first line and of every following line. `fill_text` remains backward compatible (the new parameters are optional) and keeps its place in `__all__` with doctests.
- **Functions changed:** `fill_text`.
- **Tests:** `tests/test_textwrap_utils.py` — added `test_fill_text_initial_indent`, `test_fill_text_subsequent_indent`, `test_fill_text_initial_indent_type_error`, and `test_fill_text_subsequent_indent_type_error` covering the indentation behavior and the non-string `TypeError` paths.
- **Documentation:** Updated `README.md` "Text Wrapping Utilities Module" prose for `textwrap_utils.py` to document `fill_text`'s `initial_indent`/`subsequent_indent` parameters.
- **Defect class:** additive extension (existing module extended; no behavior change to existing callers).
- **Validation:** `python -m unittest tests.test_textwrap_utils` — passed; `python -m doctest textwrap_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — only the pre-existing notes; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `email_utils.py`.** Added six validated wrappers for :mod:`email.utils` helpers:
  - `email_parsedate_tz(data)` — parses an RFC 2822 date string into a 10-element time tuple including timezone offset (seconds east of UTC).
  - `email_localtime(dt=None)` — returns local time as an aware :class:`datetime.datetime`; when *dt* is ``None`` the current time is used.
  - `email_encode_rfc2231(s, charset=None, language=None)` — encodes a string per RFC 2231 for MIME parameter values.
  - `email_decode_rfc2231(s)` — decodes an RFC 2231 encoded string into a ``(charset, language, value)`` tuple.
  - `email_collapse_rfc2231_value(value, errors="replace", fallback_charset="us-ascii")` — collapses an RFC 2231 encoded parameter value.
  - `email_decode_params(params)` — decodes a list of RFC 2231 encoded ``(name, value)`` tuples.
  All functions validate their arguments (`TypeError`/`ValueError` for invalid types/values) and are listed in `__all__` with doctests.
- **Functions added:** `email_parsedate_tz`, `email_localtime`, `email_encode_rfc2231`, `email_decode_rfc2231`, `email_collapse_rfc2231_value`, `email_decode_params`.
- **Tests:** `tests/test_email_utils.py` — added tests for each new helper covering success paths, edge cases (timezone offsets, naive/aware datetimes), RFC 2231 encode/decode roundtrips, and validation error paths (`TypeError` for non-strings, etc.); imported the new helpers.
- **Documentation:** Updated `README.md` module index line and "Email Utilities Module" prose for `email_utils.py` to list the six new helpers.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m pytest tests/test_email_utils.py` — 55 tests passed; `python -m doctest email_utils.py` — OK; `make lint` — clean; `make typecheck` — clean (no new errors); `make audit-contracts` — only the pre-existing notes; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `networking_utils.py`.** Added `reverse_dns(ip)`, a validated wrapper around :func:`socket.gethostbyaddr` that returns the primary hostname for an IP address via a reverse DNS lookup. It validates *ip* (`TypeError` for a non-string; `ValueError` for an empty or unresolvable address) and is listed in `__all__` with a doctest.
- **Functions added:** `reverse_dns`.
- **Tests:** `tests/test_networking_utils.py` — added `TestReverseDns` covering the primary-hostname return, the empty/non-string validation paths, and an unresolvable-address `ValueError` (with `socket.gethostbyaddr` mocked); imported the new helper.
- **Documentation:** Updated `README.md` module index line and "Networking Utilities Module" prose for `networking_utils.py` to list `reverse_dns`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_networking_utils` — passed; `python -m doctest networking_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — only the pre-existing `threading_utils.py:get_native_id` note; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `random_utils.py`.** Added `random_randbelow(n, seed=None)`, a validated wrapper around :func:`random.randbelow` that returns a random integer in the range ``[0, n)``. It validates *n* (`TypeError` for a non-int including `bool`; `ValueError` for a non-positive *n*) and accepts an optional *seed* for reproducible results via a per-call :class:`random.Random` instance. Listed in `__all__` with doctests.
- **Functions added:** `random_randbelow`.
- **Tests:** `tests/test_random_utils.py` — added `TestRandomRandbelow` covering the in-range check, the single-value case (`n == 1` yields `0`), seeded reproducibility, distinct seeds yielding distinct values, and the non-positive (`ValueError`) and non-int/`bool` (`TypeError`) paths; imported the new helper.
- **Documentation:** Updated `README.md` "Random Utilities Module" prose for `random_utils.py` to list `random_randbelow`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_random_utils` — passed; `python -m doctest random_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — only the pre-existing `threading_utils.py:get_native_id` note; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `datetime_utils.py`.** Added `is_same_week(a, b)`, a validated wrapper that returns `True` when both arguments fall in the same ISO calendar week (Monday–Sunday) using :meth:`date.isocalendar`, so the comparison handles year boundaries correctly (e.g. ``"2024-12-30"`` and ``"2025-01-05"`` are the same week, while ``"2024-12-29"`` and ``"2024-12-30"`` are not). It coerces both arguments via :func:`_coerce_datetime` (`TypeError` for a non-str/non-datetime; `ValueError` for an unparseable string) and is listed in `__all__` with doctests.
- **Functions added:** `is_same_week`.
- **Tests:** `tests/test_datetime_utils.py` — added `TestIsSameWeek` covering same-week with different days, date-only vs datetime, datetime objects, different weeks, week-boundary crossing, year-boundary spanning weeks, year-boundary non-matching weeks, and the `TypeError`/`ValueError` paths; imported the new helper.
- **Documentation:** Updated `README.md` "Datetime Utilities Module" prose for `datetime_utils.py` to list `is_same_week`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_datetime_utils` — passed; `python -m doctest datetime_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — only the pre-existing `threading_utils.py:get_native_id` note; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `csv_utils.py`.** Added `register_dialect(name, dialect=None, **fmtparams)` and `unregister_dialect(name)`, validated wrappers around :func:`csv.register_dialect` and :func:`csv.unregister_dialect`. `register_dialect` registers a dialect (a :class:`csv.Dialect` subclass or a mapping of formatting parameters, or ``None`` to build from ``**fmtparams``) under *name*; `unregister_dialect` removes a registered dialect. Both validate *name* (`TypeError` for a non-string); `register_dialect` validates *dialect* (`TypeError` for anything but ``None``, a dialect subclass, or a mapping), and `unregister_dialect` raises `ValueError` for an unknown dialect. Both are listed in `__all__` with idempotent doctests.
- **Functions added:** `register_dialect`, `unregister_dialect`.
- **Tests:** `tests/test_csv_utils.py` — added `TestRegisterDialect` (roundtrip, dict dialect, dialect subclass, non-string name, invalid dialect, duplicate-name `csv.Error`) and `TestUnregisterDialect` (roundtrip, unknown-dialect `ValueError`, non-string name); imported the new helpers.
- **Documentation:** Updated `README.md` module index line and "CSV Utilities Module" prose for `csv_utils.py` to list `register_dialect`/`unregister_dialect`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_csv_utils` — passed; `python -m doctest csv_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — only the pre-existing `threading_utils.py:get_native_id` note; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `csv_utils.py`.** Added `get_dialect(name)`, a validated wrapper around :func:`csv.get_dialect` that returns the :class:`csv.Dialect` subclass registered under *name* (e.g. ``"excel"``, ``"excel-tab"``, or ``"unix"``). It validates *name* (`TypeError` for a non-string) and raises `ValueError` for an unknown dialect. Listed in `__all__` with doctests.
- **Functions added:** `get_dialect`.
- **Tests:** `tests/test_csv_utils.py` — added `TestGetDialect` covering the `excel`, `excel-tab`, and `unix` dialects, the non-string `TypeError` path, and the unknown-dialect `ValueError` path; imported the new helper.
- **Documentation:** Updated `README.md` module index line and "CSV Utilities Module" prose for `csv_utils.py` to list `get_dialect`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_csv_utils` — passed; `python -m doctest csv_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — only the pre-existing `threading_utils.py:get_native_id` note; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `random_utils.py`.** Added three random module state management wrappers — `random_seed(a, version)` initializes the global random number generator state, `random_getstate()` returns the internal state of the global generator, and `random_setstate(state)` restores a previously saved state. All are validated wrappers around the matching :mod:`random` functions. `random_seed` validates its `a` parameter (`TypeError` for non-None/int/float/str/bytes including `bool`; `ValueError` for negative `version`) and `version` parameter (`TypeError` for non-int, `ValueError` for negative). `random_getstate` returns a tuple. `random_setstate` validates that `state` is a tuple (`TypeError` otherwise) and raises `ValueError` for invalid state objects. All three are listed in `__all__` and have doctests.
- **Functions added:** `random_seed`, `random_getstate`, `random_setstate`.
- **Tests:** `tests/test_random_utils.py` — added `TestRandomSeed`, `TestRandomGetstate`, and `TestRandomSetstate` covering seed type/value validation, version parameter validation, state capture/restore roundtrips, and error paths (153 tests total, all passing); imported the new helpers.
- **Documentation:** Updated `README.md` "Random Utilities Module" prose for `random_utils.py` to list the new helpers.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_random_utils` — 153 passed; `python -m doctest random_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — only the pre-existing `threading_utils.py:get_native_id` note; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `random_utils.py`.** Added three random module wrappers — `random_getrandbits(k, seed)` returns an integer with *k* random bits, `random_randbytes(n, seed)` returns *n* random bytes, and `random_random(seed)` returns a random float in [0.0, 1.0). All are validated wrappers around the matching :mod:`random` functions. Each validates its parameters (`TypeError` for non-int including `bool`; `ValueError` for negative values), is listed in `__all__`, and has doctests.
- **Functions added:** `random_getrandbits`, `random_randbytes`, `random_random`.
- **Tests:** `tests/test_random_utils.py` — added `TestRandomGetrandbits`, `TestRandomRandbytes`, and `TestRandomRandom` covering bit-width bounds, byte-length bounds, range checks, parameter validation, type/value error paths, and seeded reproducibility (134 tests total, all passing); imported the new helpers.
- **Documentation:** Updated `README.md` "Random Utilities Module" prose for `random_utils.py` to list the new helpers.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_random_utils` — 134 passed; `python -m doctest random_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — only the pre-existing `threading_utils.py:get_native_id` note; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `csv_utils.py`.** Added two validated stdlib wrappers: `field_size_limit(limit=None)` gets or sets the maximum field size the CSV parser reads (raises `TypeError` for a non-int/non-`None` limit including `bool`; `ValueError` for a non-positive limit) and `list_dialects()` returns the names of all registered CSV dialects. Both are listed in `__all__` with deterministic doctests.
- **Functions added:** `field_size_limit`, `list_dialects`.
- **Tests:** `tests/test_csv_utils.py` — added `TestFieldSizeLimit` (getter returns a positive int, setter returns the previous limit, bool/non-int/non-positive rejection) and `TestListDialects` (returns a list of str dialect names); imported the new helpers (25 tests total, all passing).
- **Documentation:** Updated `README.md` module index line and "CSV Utilities Module" prose for `csv_utils.py`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_csv_utils` — 25 passed; `python -m doctest csv_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — only the pre-existing `threading_utils.py:get_native_id` note; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync; `tests.test_public_api` + `tests.test_scaffold_sync` + `tests.test_doctests` — OK. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `random_utils.py`.** Added nine random distribution functions — `triangular(low, high, mode, seed)`, `expovariate(lambd, seed)`, `gammavariate(alpha, beta, seed)`, `lognormvariate(mu, sigma, seed)`, `normalvariate(mu, sigma, seed)`, `vonmisesvariate(mu, kappa, seed)`, `weibullvariate(alpha, beta, seed)`, `paretovariate(alpha, seed)`, and `betavariate(alpha, beta, seed)` — validated wrappers around the matching :mod:`random` functions. All validate their parameters (`TypeError` for non-numeric including `bool`; `ValueError` for non-finite values, invalid parameter ranges, or negative scale/shape/concentration parameters), are listed in `__all__`, and have doctests.
- **Functions added:** `triangular`, `expovariate`, `gammavariate`, `lognormvariate`, `normalvariate`, `vonmisesvariate`, `weibullvariate`, `paretovariate`, `betavariate`.
- **Tests:** `tests/test_random_utils.py` — added `TestTriangular`, `TestExpovariate`, `TestGammavariate`, `TestLognormvariate`, `TestNormalvariate`, `TestVonmisesvariate`, `TestWeibullvariate`, `TestParetovariate`, `TestBetavariate` covering range/bound checks, parameter validation, type/value error paths, and seeded reproducibility (125 tests total, all passing); imported the new helpers.
- **Documentation:** n/a (the `random_utils.py` module index line is a generic description; no per-function listing).
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_random_utils` — 125 passed; `python -m doctest random_utils.py` — 27 passed; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — only the pre-existing `threading_utils.py:get_native_id` note; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `pathlib_utils.py`.** Added `chmod(path, mode)`, `rmdir(path)`, `is_absolute(path)`, `lstat(path)`, `samefile(a, b)`, and `hardlink_to(src, dst)`, validated wrappers around :meth:`pathlib.Path.chmod`, :meth:`~pathlib.Path.rmdir`, :meth:`~pathlib.Path.is_absolute`, :meth:`~pathlib.Path.lstat`, :meth:`~pathlib.Path.samefile`, and :meth:`~pathlib.Path.hardlink_to`. `chmod` changes a path's permission bits and returns the :class:`~pathlib.Path`; `rmdir` removes an empty directory; `is_absolute` reports whether a path is absolute; `lstat` returns the :class:`os.stat_result` without following symlinks; `samefile` reports whether two paths resolve to the same file; and `hardlink_to` creates a hard link at *dst* pointing at *src* and returns *dst*. All validate their path arguments (``TypeError`` for a non-``str``/:class:`~pathlib.Path`) and are listed in `__all__` with doctests.
- **Functions added:** `chmod`, `rmdir`, `is_absolute`, `lstat`, `samefile`, `hardlink_to`.
- **Tests:** `tests/test_pathlib_utils.py` — added `test_chmod`, `test_chmod_accepts_string`, `test_chmod_type_error`, `test_rmdir`, `test_rmdir_accepts_string`, `test_rmdir_type_error`, `test_is_absolute`, `test_is_absolute_accepts_string`, `test_is_absolute_type_error`, `test_lstat`, `test_lstat_accepts_string`, `test_lstat_type_error`, `test_samefile`, `test_samefile_accepts_string`, `test_samefile_type_errors`, `test_hardlink_to`, `test_hardlink_to_accepts_string`, and `test_hardlink_to_type_errors` covering the returned paths, string-path acceptance, same-file detection, hard-link roundtrip, and per-argument `TypeError` paths; imported the new helpers.
- **Documentation:** Updated `README.md` module index line and prose for `pathlib_utils.py`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m pytest tests/test_pathlib_utils.py` — 74 passed; `python -m doctest pathlib_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `pathlib_utils.py`.** Added `owner(path)`, `group(path)`, `cwd()`, and `home()`, validated wrappers around :meth:`pathlib.Path.owner`, :meth:`~pathlib.Path.group`, :meth:`~pathlib.Path.cwd`, and :meth:`~pathlib.Path.home`. `owner`/`group` return the owning user/group name for a path; `cwd` returns the current working directory and `home` the user's home directory as :class:`~pathlib.Path`. `owner`/`group` validate their path argument (`TypeError` for a non-``str``/:class:`~pathlib.Path`).
- **Functions added:** `owner`, `group`, `cwd`, `home`.
- **Tests:** `tests/test_pathlib_utils.py` — added `test_owner`, `test_owner_accepts_string`, `test_owner_type_error`, `test_group`, `test_group_accepts_string`, `test_group_type_error`, `test_cwd`, `test_home`; imported the new helpers.
- **Documentation:** Updated `README.md` module index line for `pathlib_utils.py`.
- **Validation:** `python -m pytest tests/test_pathlib_utils.py` — 56 passed; `python -m doctest pathlib_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `python tools/scan_untested.py` — clean.

## Unreleased

- **Extension — `pathlib_utils.py`.** Added `stat(path)`, `is_symlink(path)`, `readlink(path)`, and `symlink_to(src, dst, target_is_directory=False)`, validated wrappers around :meth:`pathlib.Path.stat`, :meth:`~pathlib.Path.is_symlink`, :meth:`~pathlib.Path.readlink`, and :meth:`~pathlib.Path.symlink_to`. `stat` returns the :class:`os.stat_result` for a path (following symlinks); `is_symlink` reports whether a path is a symbolic link (``True`` even for a broken link); `readlink` returns the raw target of a symbolic link; and `symlink_to` creates a symbolic link at *dst* pointing at *src* and returns *dst*. All validate their path arguments (``TypeError`` for a non-``str``/:class:`~pathlib.Path`) and are listed in `__all__` with doctests.
- **Functions added:** `stat`, `is_symlink`, `readlink`, `symlink_to`.
- **Tests:** `tests/test_pathlib_utils.py` — added `test_stat`, `test_stat_accepts_string`, `test_stat_missing`, `test_stat_type_error`, `test_is_symlink`, `test_is_symlink_broken`, `test_is_symlink_type_error`, `test_readlink`, `test_readlink_type_error`, `test_readlink_not_a_link`, `test_symlink_to`, `test_symlink_to_accepts_strings`, `test_symlink_to_type_errors`, and `test_symlink_to_exists` covering stat size/type, broken-link handling, raw-target reading, link creation/roundtrip, and the `TypeError`/`FileNotFoundError`/`OSError`/`FileExistsError` paths; imported the new helpers.
- **Documentation:** Updated `README.md` module index line and prose for `pathlib_utils.py`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m pytest tests/test_pathlib_utils.py` — 48 passed; `python -m doctest pathlib_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `pathlib_utils.py`.** Added `rename(src, dst)` and `replace(src, dst)`, validated wrappers around :meth:`pathlib.Path.rename` and :meth:`pathlib.Path.replace` that rename a file or directory to a new path and return the resulting :class:`~pathlib.Path`. `rename` overwrites an existing *file* destination on POSIX but raises `OSError` for a directory destination, while `replace` always overwrites *dst* atomically (the :func:`os.replace` equivalent). Both validate *src*/*dst* (`TypeError` for a non-`str`/`:class:`~pathlib.Path``) and propagate `FileNotFoundError` when *src* is missing.
- **Functions added:** `rename`, `replace`.
- **Tests:** `tests/test_pathlib_utils.py` — added `test_rename`, `test_rename_accepts_strings`, `test_rename_missing_source`, `test_rename_type_errors`, `test_replace`, `test_replace_accepts_strings`, `test_replace_missing_source`, and `test_replace_type_errors` covering the rename result, string-path acceptance, missing-source `FileNotFoundError`, and per-argument `TypeError` paths; imported the new helpers.
- **Documentation:** Updated `README.md` module index line for `pathlib_utils.py`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_pathlib_utils` — passed; `python -m doctest pathlib_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `json_utils.py`.** Added newline-delimited JSON (JSONL) support: `read_jsonl(path)` parses each non-empty line of a JSONL file into a list of JSON values (skipping blank lines, raising `ValueError` on invalid JSON), `write_jsonl(path, records)` serializes a list of JSON-serializable objects one per line, and `iter_jsonl(path)` lazily yields parsed values in file order. All three validate *path* (`TypeError` for a non-str) and are listed in `__all__` with doctests.
- **Functions added:** `read_jsonl`, `write_jsonl`, `iter_jsonl`.
- **Tests:** `tests/test_json_utils.py` — added `TestJsonlRoundtrip` covering write→read roundtrip, one-line-per-record output, ordered iteration, blank-line skipping, invalid-line `ValueError` for both `read_jsonl` and `iter_jsonl`, non-serializable-record rejection, type errors for each argument (including `bool`), and `FileNotFoundError` for missing paths; imported the new helpers.
- **Documentation:** Updated `README.md` module index line and the "JSON Utilities Module" prose for `json_utils.py`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_json_utils` — passed; `python -m doctest json_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `random_utils.py`.** Added `random_randrange(start, stop=None, step=1, seed=None)`, a validated wrapper around :func:`random.randrange` that returns a randomly selected element from ``range(start, stop[, step])``. When only *start* is given it is treated as the exclusive stop with the range beginning at 0. It validates *start*/*stop*/*step* (`TypeError` for a non-int including `bool`, `TypeError` for a zero *step*) and raises `ValueError` for an empty range, and is listed in `__all__` with doctests.
- **Functions added:** `random_randrange`.
- **Tests:** `tests/test_random_utils.py` — added `TestRandomRandrange` covering single-argument, two-argument, stepped ranges, empty-range and zero-step rejection, type errors for each argument (including `bool`), and seeded reproducibility; imported the new helper.
- **Documentation:** n/a (the `random_utils.py` module index line is a generic description; no per-function listing).
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_random_utils` — passed; `python -m doctest random_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `math_utils.py`.** Added trigonometric and floating-point decomposition wrappers: `sin(x)`, `cos(x)`, `tan(x)`, `asin(x)`, `acos(x)`, `atan(x)`, `sinh(x)`, `cosh(x)`, `tanh(x)`, `asinh(x)`, `acosh(x)`, `atanh(x)` (validated wrappers around the matching :mod:`math` functions; `asin`/`acos` raise `ValueError` outside `[-1, 1]`, `acosh` for inputs below 1, `atanh` outside `(-1, 1)`), plus `fabs(x)` (absolute value as float), `trunc(x)` (integer part toward zero), `frexp(x)` (mantissa/exponent pair), `ldexp(x, i)` (inverse of `frexp`), and `modf(x)` (fractional/integer parts). All validate real inputs via the new `_require_real` helper (`TypeError` for non-int/float incl. `bool`; `ValueError` for `NaN`/`±inf`), are listed in `__all__`, and have doctests.
- **Functions added:** `sin`, `cos`, `tan`, `asin`, `acos`, `atan`, `sinh`, `cosh`, `tanh`, `asinh`, `acosh`, `atanh`, `fabs`, `trunc`, `frexp`, `ldexp`, `modf`.
- **Tests:** `tests/test_math_utils.py` — added `TestTrigonometric`, `TestInverseTrigonometric`, `TestHyperbolic`, `TestInverseHyperbolic`, `TestFabs`, `TestTrunc`, `TestFrexp`, `TestLdexp`, `TestModf` (known values, stdlib equivalence, domain/type/value error paths, `frexp`/`ldexp` round-trips); imported the new helpers.
- **Documentation:** Updated `README.md` module index and prose for `math_utils.py`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_math_utils` — 369 passed; `python -m doctest math_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — only the pre-existing `threading_utils.py:get_native_id` note; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `hash_utils.py`.** Added `sha224(data)` and `sha384(data)`, validated wrappers around :func:`hashlib.sha224` and :func:`hashlib.sha384` returning the hexadecimal digest of the SHA224/SHA384 hash of the input (str or bytes). Both raise `TypeError` for non-str/bytes input and are listed in `__all__`. `hash_file` now also accepts `"sha224"` and `"sha384"` as the *algorithm* argument.
- **Functions added:** `sha224`, `sha384`.
- **Tests:** `tests/test_hash_utils.py` — added `TestSHA224` and `TestSHA384` (string/bytes/empty/type-error cases) plus `test_hash_file_sha224` and `test_hash_file_sha384`; imported the new helpers.
- **Documentation:** Updated `README.md` module index and prose for `hash_utils.py`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_hash_utils` — passed; `python -m doctest hash_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Defect fix — `shutil_utils.py` / `tests/test_shutil_utils.py`.** Fixed a pre-existing syntax error: an unterminated string literal (`"copymode","` at `shutil_utils.py:18` and `"copystat","` at `tests/test_shutil_utils.py:16`) that made both modules unimportable and caused `scan_untested.py`, `make lint`, `make typecheck`, and `make audit-contracts` to crash or fail. Also shortened an over-long docstring line in `shutil_utils.copy` (E501). `copymode` and `copystat` are now importable and listed in `__all__`.
- **Functions added:** none (defect fix; no behavior change to existing helpers).
- **Tests:** `tests/test_shutil_utils.py` — 25 passed; `python -m doctest shutil_utils.py` — OK.
- **Documentation:** n/a (defect fix; no public API change).
- **Defect class:** syntax error (crash) in shipped module and its test.
- **Validation:** `python -m unittest tests.test_shutil_utils` — 25 passed; `python -m doctest shutil_utils.py` — OK; `make lint` — clean; `make typecheck` — clean (pre-existing pytest stub import errors unrelated); `make audit-contracts` — 0 issues (pre-existing `threading_utils.py:get_native_id` note unrelated); `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `datetime_utils.py`.** Added `start_of_year(dt)` and `end_of_year(dt)`, validated wrappers returning the first and last moments of the year containing *dt* (January 1 at midnight and December 31 at `23:59:59.999999`), complementing the existing `start_of_month`/`end_of_month` pair. Both accept a datetime or a parseable string (`%Y-%m-%d` / `%Y-%m-%d %H:%M:%S`) and raise `ValueError` when a string cannot be parsed; they are listed in `__all__` with doctests.
- **Functions added:** `start_of_year`, `end_of_year`.
- **Tests:** `tests/test_datetime_utils.py` — added `TestStartOfYear` and `TestEndOfYear` covering mid-year and boundary dates, datetime objects, invalid-string rejection, and non-datetime-like rejection; imported the new helpers.
- **Documentation:** Updated `README.md` prose for `datetime_utils.py` to list `start_of_year`/`end_of_year`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_datetime_utils` — passed; `python -m doctest datetime_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `math_utils.py`.** Added `gamma(x)` and `lgamma(x)`, validated wrappers around :func:`math.gamma` and :func:`math.lgamma` returning the gamma function and the natural log of its absolute value; `gamma` raises `ValueError` at the poles (non-positive integers) and on overflow. Also added `atan2(y, x)`, a validated wrapper around :func:`math.atan2` returning the quadrant-aware arctangent in `[-pi, pi]`, and `fmod(x, y)`, a validated wrapper around :func:`math.fmod` returning the floating-point remainder with the sign of *x* (`ValueError` for a zero divisor). All four accept real numbers (`TypeError` for a non-int/float including `bool`; `ValueError` for `NaN` or infinite input) and are listed in `__all__` with doctests.
- **Functions added:** `gamma`, `lgamma`, `atan2`, `fmod`.
- **Tests:** `tests/test_math_utils.py` — added `TestGamma`, `TestLgamma`, `TestAtan2`, and `TestFmod` covering known values, stdlib equivalence, pole/zero-divisor handling, and the type/value error paths; imported the new helpers.
- **Documentation:** Updated `README.md` module index and prose for `math_utils.py`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_math_utils` — 320 passed; `python -m doctest math_utils.py` — OK; `make lint` — clean; `make typecheck` — clean (pre-existing `typing_utils.py` note aside); `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `math_utils.py`.** Added `exp2(x)`, a validated wrapper around :func:`math.exp2` returning `2` raised to the power of *x*. It accepts any real number (`TypeError` for a non-int/float including `bool`; `ValueError` for `NaN` or infinite input) and is listed in `__all__` with doctests.
- **Functions added:** `exp2`.
- **Tests:** `tests/test_math_utils.py` — added `TestExp2` covering zero, integer powers, negative exponents, fractional exponents, stdlib equivalence, and the type/value error paths; imported the new helper.
- **Documentation:** Updated `README.md` module index and prose for `math_utils.py`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_math_utils` — passed; `python -m doctest math_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `math_utils.py`.** Added `erf(x)` and `erfc(x)`, validated wrappers around :func:`math.erf` and :func:`math.erfc` returning the error function and its complement. Both accept any real number (`TypeError` for a non-int/float including `bool`; `ValueError` for `NaN` or infinite input) and are listed in `__all__` with doctests.
- **Functions added:** `erf`, `erfc`.
- **Tests:** `tests/test_math_utils.py` — added `TestErf` and `TestErfc` covering zero, known values, odd symmetry, the complement identity, stdlib equivalence, and the type/value error paths; imported the new helpers.
- **Documentation:** Updated `README.md` prose for `math_utils.py`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_math_utils` — 291 passed; `python -m doctest math_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `calendar_utils.py`.** Added `month(year, month, w=0, l=0)`, a validated wrapper around :func:`calendar.month` that renders a month's calendar as a multi-line string. It validates *year* and *month* (`TypeError` for a non-int including `bool`; `ValueError` for a month outside 1-12) and forwards *w*/*l* to the stdlib renderer, and is listed in `__all__` with a doctest.
- **Functions added:** `month`.
- **Tests:** `tests/test_calendar_utils.py` — added `test_month_renders_header_and_days`, `test_month_matches_stdlib`, `test_month_type_error`, `test_month_bool_rejected`, and `test_month_value_error` covering rendered output, stdlib equivalence, and the validation paths; imported the new helper.
- **Documentation:** Updated `README.md` module index and prose for `calendar_utils.py`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_calendar_utils` — passed; `python -m doctest calendar_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- `typing_utils.py`: added `get_overloads(func)`, a validated wrapper around `typing.get_overloads`.
- `tests/test_typing_utils.py`: added `test_get_overloads`.

## Unreleased

- **Extension — `calendar_utils.py`.** Added `weekday(year, month, day)`, a validated wrapper around :func:`calendar.weekday` returning the day of the week (0 = Monday, ..., 6 = Sunday) for a given date. Validates all three arguments (`TypeError` for non-int, `ValueError` for invalid month/day) and is listed in `__all__` with doctests.
- **Functions added:** `weekday`.
- **Tests:** `tests/test_calendar_utils.py` — added `TestWeekday` covering all seven days, leap day, full stdlib comparison across 2020-2024, type errors for each argument, bool rejection, value errors for invalid month/day, and consistency with `day_name`/`day_abbr`; imported the new helper.
- **Documentation:** Updated `README.md` module index and prose for `calendar_utils.py`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_calendar_utils` — passed; `python -m doctest calendar_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `calendar_utils.py`.** Added `months_between(date1, date2)`, a validated wrapper that returns the number of complete months in the half-open range ``[date1, date2)``, advancing one calendar month at a time and using :func:`add_months` for day clamping at month ends. The sign matches :func:`days_between` (negative when *date2* precedes *date1*), time components are ignored, and both arguments are validated (`TypeError` for a non-date/non-datetime). Listed in `__all__` with doctests.
- **Functions added:** `months_between`.
- **Tests:** `tests/test_calendar_utils.py` — added `TestMonthsBetween` covering a single month, two months, a partial month (counted), no complete month, the reversed (negative) span, the same day, datetime inputs, month-end day clamping, and the `TypeError` paths; imported the new helper.
- **Documentation:** Updated `README.md` module index and prose for `calendar_utils.py`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_calendar_utils` — passed; `python -m doctest calendar_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `calendar_utils.py`.** Added `weeks_between(date1, date2)`, a validated wrapper that returns the number of complete weeks in the half-open range `[date1, date2)`, with the sign matching :func:`days_between` (negative when *date2* precedes *date1*). It validates both arguments (`TypeError` for a non-date/non-datetime) and ignores time components; listed in `__all__` with doctests.
- **Functions added:** `weeks_between`.
- **Tests:** `tests/test_calendar_utils.py` — added `TestWeeksBetween` covering a full week, two weeks, a partial week (ignored), the reversed (negative) span, the same day, datetime inputs, and the `TypeError` paths; imported the new helper.
- **Documentation:** Updated `README.md` module index and prose for `calendar_utils.py`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_calendar_utils` — passed; `python -m doctest calendar_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `statistics_utils.py`.** Added `linear_regression(x, y, *, proportional=False)`, a validated wrapper for :func:`statistics.linear_regression` returning a `LinearRegression` named tuple with `slope` and `intercept` fields. Supports proportional (through-origin) regression via the `proportional` flag. Validates inputs (`ValueError` for empty lists, length mismatch, non-finite values, constant x; `TypeError` for non-lists) and is listed in `__all__` with doctests. Added `NormalDist(mu=0.0, sigma=1.0)`, a validated wrapper for :class:`statistics.NormalDist` with full method support (`pdf`, `cdf`, `inv_cdf`, `quantiles`, `zscore`, `overlap`, `from_samples`, `samples`) and operator overloading (`+`, `-`, `*`, `/`, unary `+`, `-`). Validates `mu` (finite real), `sigma` (non-negative finite real), and method arguments. Both are listed in `__all__` with doctests.
- **Functions added:** `linear_regression`, `NormalDist`.
- **Classes added:** `NormalDist`, `LinearRegression` (named tuple).
- **Tests:** `tests/test_statistics_utils.py` — added `TestLinearRegression` covering basic regression, proportional mode, intercept, validation, and error paths; added `TestNormalDist` covering creation, properties, PDF/CDF/inv_CDF/quantiles/zscore/overlap/from_samples/samples, arithmetic operators, equality, hashing, and all validation paths; imported the new helpers (210+ tests total, all passing).
- **Documentation:** Updated `README.md` module index and prose for `statistics_utils.py`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_statistics_utils` — passed; `python -m doctest statistics_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `statistics_utils.py`.** Added `multimode(numbers)`, a validated wrapper returning a list of the most common values in a list of numbers, in the order first encountered (mirroring :func:`statistics.multimode`). It validates *numbers* (`ValueError` for an empty list) and is listed in `__all__` with a doctest.
- **Functions added:** `multimode`.
- **Tests:** `tests/test_statistics_utils.py` — added `TestMultimode` covering basic mode, ties (all modes and order-first-encountered), single element, negative values, floats, all-unique input, and the empty-list rejection; imported the new helper.
- **Documentation:** Updated `README.md` module index and prose for `statistics_utils.py`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_statistics_utils` — passed; `python -m doctest statistics_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `statistics_utils.py`.** Added `median_low` and `median_high`, validated helpers returning the lower and upper median of a list (the smaller and larger of the two middle elements for even-length lists; the median for odd-length lists). Each validates its input (`ValueError` for an empty list or non-finite values) and is listed in `__all__` with a doctest.
- **Functions added:** `median_low`, `median_high`.
- **Tests:** `tests/test_statistics_utils.py` — added `TestMedianLow` and `TestMedianHigh` covering odd/even lengths, unsorted input, negative values, empty-list rejection, and non-finite rejection; imported the new helpers.
- **Documentation:** Updated `README.md` module index and prose for `statistics_utils.py`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_statistics_utils` — 150 passed; `python -m doctest statistics_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues (the single `threading_utils.py:get_native_id` note is pre-existing and unrelated); `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync (re-embedded `statistics_utils.py` and `tests/test_statistics_utils.py`). No `.github/workflows/**` changes.

## Unreleased

- **Extension — `either_utils.py`.** Added module-level convenience functions `map`, `map_left`, `flat_map`, `and_then`, `or_else`, `fold`, `swap`, `unwrap_or`, `unwrap_or_else`, and `filter` that delegate to the corresponding `Either` instance methods. Each validates that its first argument is an `Either` (`TypeError` otherwise) and is listed in `__all__` with a doctest.
- **Functions added:** `map`, `map_left`, `flat_map`, `and_then`, `or_else`, `fold`, `swap`, `unwrap_or`, `unwrap_or_else`, `filter`.
- **Tests:** `tests/test_either_utils.py` — added `TestMap`, `TestMapLeft`, `TestFlatMap`, `TestAndThen`, `TestOrElse`, `TestFold`, `TestSwap`, `TestUnwrapOr`, `TestUnwrapOrElse`, and `TestFilter` covering Right/Left behavior and the `TypeError` paths; imported the new helpers.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_either_utils` — passed; `python -m doctest either_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `math_utils.py`.** Added `is_triangular(n)`, a validated helper returning True when *n* is a triangular number (`k*(k+1)/2`), using the perfect-square test on `8*n+1`. Validates *n* (`TypeError` for a non-int including `bool`; `ValueError` for negative). Listed in `__all__` with a doctest.
- **Functions added:** `is_triangular`.
- **Tests:** `tests/test_math_utils.py` — added `TestIsTriangular`; imported the new helper.
- **Validation:** `python -m unittest tests.test_math_utils` — 163 passed; `python -m doctest math_utils.py` — OK; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `itertools_utils.py`.** Added `powerset(iterable)`, a validated wrapper around the classic `itertools` recipe `chain.from_iterable(combinations(iterable, r) for r in range(len(iterable)+1))` that returns every subset (the power set) of an iterable as a list of tuples, ordered by increasing size, with the empty subset always included. It validates *iterable* (`TypeError` for a non-iterable) and is listed in `__all__` with a doctest.
- **Functions added:** `powerset`.
- **Tests:** `tests/test_itertools_utils.py` — added `test_powerset`, `test_powerset_empty`, `test_powerset_single`, `test_powerset_string`, and `test_powerset_non_iterable_raises`; imported the new helper.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_itertools_utils` — 320 passed; `python -m doctest itertools_utils.py` — OK; `make audit-contracts` — 0 issues (the single `threading_utils.py:get_native_id` note is pre-existing and unrelated); `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync (re-embedded `itertools_utils.py` and `tests/test_itertools_utils.py`). No `.github/workflows/**` changes.

## Unreleased

- **Fix — `tests/test_threading_utils.py`.** Corrected `TestBarrier.test_create_barrier_with_action_and_timeout`, which asserted a non-existent public `barrier.timeout` attribute (the stdlib `threading.Barrier` stores its default timeout privately as `_timeout`) and errored with `AttributeError` in the full suite. The test now verifies the timeout contract behaviourally: a two-party barrier with a short default timeout is created and a lone `wait()` is asserted to time out and break the barrier (`threading.BrokenBarrierError`, `barrier.broken is True`). The `create_barrier` wrapper was already correct and is unchanged.
- **Defect class:** test defect (incorrect assertion against a private/absent attribute); no shipped-code behaviour change.
- **Validation:** `python -m unittest tests.test_threading_utils` — 31 passed; full suite `python -m unittest discover tests/` — 13406 passed (4 skipped); `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean; `python tools/refresh_scaffold.py --check` — in sync (re-embedded `tests/test_threading_utils.py`). No `.github/workflows/**` changes.

## Unreleased

- **Extension — `operator_utils.py`.** Added `iand(a, b)`, `ior(a, b)`, `ixor(a, b)`, `ilshift(a, b)`, `irshift(a, b)`, `imatmul(a, b)`, and `iconcat(a, b)`, validated in-place bitwise and sequence wrappers for the standard `&=`, `|=`, `^=`, `<<=`, `>>=`, `@=`, and `+=` operators. The bitwise helpers validate their operands as integers (`TypeError` for a non-integer including `bool`; `ValueError` for a negative shift count); `imatmul` and `iconcat` raise `TypeError` when the operands do not support the operation. All are listed in `__all__` with doctests.
- **Functions added:** `iand`, `ior`, `ixor`, `ilshift`, `irshift`, `imatmul`, `iconcat`.
- **Tests:** `tests/test_operator_utils.py` — added `TestInPlaceBitwiseOperators` covering basic in-place results, non-integer rejection, negative shift rejection, and the unsupported-operand `TypeError` paths; imported the new helpers.
- **Documentation:** Updated `operator_utils.py` and `README.md` module index and prose.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_operator_utils` — passed; `python -m doctest operator_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `operator_utils.py`.** Added `iadd(a, b)`, `isub(a, b)`, `imul(a, b)`, `itruediv(a, b)`, `ifloordiv(a, b)`, `ipow(a, b)`, and `imod(a, b)`, validated in-place arithmetic wrappers for the standard `+=`, `-=`, `*=`, `/=`, `//=`, `**=`, and `%=` operators. Each validates its operands (`TypeError` for a non-number including `bool`; `ValueError` for NaN/inf; `ZeroDivisionError` for a zero divisor on `itruediv`/`ifloordiv`/`imod`) and is listed in `__all__` with a doctest.
- **Functions added:** `iadd`, `isub`, `imul`, `itruediv`, `ifloordiv`, `ipow`, `imod`.
- **Tests:** `tests/test_operator_utils.py` — added `TestInPlaceOperators` covering basic in-place results, NaN/inf rejection, non-number rejection, and the zero-divisor `ZeroDivisionError` paths; imported the new helpers.
- **Documentation:** Updated `operator_utils.py` and `README.md` module index and prose.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_operator_utils` — passed; `python -m doctest operator_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `operator_utils.py`.** Added `call(obj, *args, **kwargs)`, a validated wrapper for the standard :func:`operator.call` (Python 3.11+). It invokes *obj* with the given positional and keyword arguments and returns the result; a non-callable *obj* raises ``TypeError``. Listed in `__all__` with a doctest.
- **Functions added:** `call`.
- **Tests:** `tests/test_operator_utils.py` — added `test_call` and `test_call_not_callable`; imported the new helper.
- **Documentation:** Updated `operator_utils.py`, `README.md` module index and prose.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_operator_utils` — passed; `python -m doctest operator_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `operator_utils.py`.** Added `matmul(a, b)` and `index(obj)`, validated wrappers for the standard :func:`operator.matmul` and :func:`operator.index`. `matmul` returns the matrix product ``a @ b`` (``TypeError`` when the operands do not support matrix multiplication); `index` returns the integer value of an integer-like object (``TypeError`` when it does not support integer conversion). Both are listed in `__all__` with doctests. Also corrected the `README.md` module index and prose, which had drifted and omitted the existing `concat`/`is_`/`is_not`/`length_hint`/`getitem`/`setitem`/`delitem` helpers.
- **Functions added:** `matmul`, `index`.
- **Tests:** `tests/test_operator_utils.py` — added `test_matmul`, `test_matmul_unsupported`, `test_index`, and `test_index_invalid`; imported the new helpers.
- **Documentation:** Updated `operator_utils.py`, `README.md` module index and prose.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers) plus documentation-drift correction.
- **Validation:** `python -m unittest tests.test_operator_utils` — passed (82 tests); `python -m doctest operator_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `contextlib_utils.py`.** Added `AsyncContextDecorator`, a wrapper for :class:`contextlib.AsyncContextDecorator` providing a base class for asynchronous context managers that can also be used as async function decorators. Subclass and implement ``__aenter__``/``__aexit__`` to create an async context manager usable both with ``async with`` and as a decorator. Listed in `__all__` with a doctest.
- **Classes added:** `AsyncContextDecorator`.
- **Tests:** `tests/test_contextlib_utils.py` — added `test_asynccontextdecorator_as_decorator` covering decorator usage; imported `AsyncContextDecorator`.
- **Documentation:** Updated `contextlib_utils.py` and `README.md` module index and prose.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_contextlib_utils` — passed; `python -m doctest contextlib_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `operator_utils.py`.** Added `contains(container, member)`, `countOf(container, member)`, and `indexOf(container, member)`, validated wrappers for the standard :func:`operator.contains`, :func:`operator.countOf`, and :func:`operator.indexOf` membership and lookup helpers. `contains` returns whether a member is in a container; `countOf` returns the number of occurrences of a member; `indexOf` returns the index of the first occurrence of a member. All validate that the container supports the requested operation (`TypeError` for an unsupported container) and `indexOf` raises `ValueError` when the member is absent; all are listed in `__all__` with doctests.
- **Functions added:** `contains`, `countOf`, `indexOf`.
- **Tests:** `tests/test_operator_utils.py` — added `TestMembership` covering membership, counting, first-index lookup, and the unsupported-container / not-found error paths; imported the new helpers.
- **Documentation:** Updated `operator_utils.py` and `README.md` module index and prose.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_operator_utils` — passed; `python -m doctest operator_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `operator_utils.py`.** Added `truth(value)`, a wrapper returning the truth value of ``value`` (``bool(value)``), mirroring :func:`operator.truth`. It accepts any value and is listed in `__all__` with a doctest.
- **Functions added:** `truth`.
- **Tests:** `tests/test_operator_utils.py` — added `test_truth` covering truthy and falsy values (numbers, strings, containers, ``None``, booleans); imported `truth`.
- **Documentation:** Updated `operator_utils.py`, `README.md` module index and prose.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_operator_utils` — passed; `python -m doctest operator_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `operator_utils.py`.** Added `absolute(value)`, a validated wrapper around :func:`abs` (the absolute-value counterpart to `negate`/`pos`). It validates *value* (`TypeError` for a non-number including `bool`; `ValueError` for NaN/inf) and is listed in `__all__` with a doctest.
- **Functions added:** `absolute`.
- **Tests:** `tests/test_operator_utils.py` — added `test_absolute`, `test_absolute_rejects_nan_inf`, and `test_absolute_rejects_non_number` covering the magnitude result, NaN/inf rejection, and non-number rejection; imported `absolute`.
- **Documentation:** Updated `operator_utils.py` docstring, `README.md` module index and prose.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_operator_utils` — passed; `python -m doctest operator_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `operator_utils.py`.** Added `pos(value)`, a validated wrapper around unary plus (``+value``), the complement to the existing `negate`. It validates *value* (`TypeError` for a non-number including `bool`; `ValueError` for NaN/inf) and is listed in `__all__` with a doctest.
- **Functions added:** `pos`.
- **Tests:** `tests/test_operator_utils.py` — added `test_pos`, `test_pos_rejects_nan_inf`, and `test_pos_rejects_non_number` covering the unary-plus result, NaN/inf rejection, and non-number rejection; imported `pos`.
- **Documentation:** Updated `operator_utils.py`, `README.md` module index and prose.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_operator_utils` — passed; `python -m doctest operator_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `operator_utils.py`.** Added `floordiv(a, b)`, a validated wrapper around floor division (``a // b``) returning the floor of the quotient. It validates *a* and *b* (`TypeError` for a non-number including `bool`; `ValueError` for NaN/inf; `ZeroDivisionError` for a zero divisor) and is listed in `__all__` with a doctest.
- **Functions added:** `floordiv`.
- **Tests:** `tests/test_operator_utils.py` — added `TestOperatorUtils` methods covering basic floor division, negative operands, float operands, the non-number `TypeError`, NaN/inf `ValueError`, and the zero-divisor `ZeroDivisionError` paths; imported `floordiv`.
- **Documentation:** Updated `operator_utils.py` docstring, `README.md` module index and prose.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_operator_utils` — passed; `python -m doctest operator_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `threading_utils.py`.** Added `get_ident()` and `get_native_id()`, validated wrappers around :func:`threading.get_ident` and :func:`threading.get_native_id` that return the current thread's identifier and the kernel-assigned native thread ID respectively. Both are listed in `__all__` with doctests.
- **Functions added:** `get_ident`, `get_native_id`.
- **Tests:** `tests/test_threading_utils.py` — added `TestIntrospection.test_get_ident` and `TestIntrospection.test_get_native_id` covering return types and value constraints; imported `get_ident`, `get_native_id`.
- **Documentation:** Updated `threading_utils.py` docstrings, `README.md` module prose.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_threading_utils` — passed; `python -m doctest threading_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `signal_utils.py`.** Added `signal_strsignal(sig)`, a validated wrapper around :func:`signal.strsignal` that returns a signal's human-readable textual description (or ``None`` when the signal has no description on this platform). It validates *sig* (`TypeError` for a non-int including `bool`; `ValueError` for an invalid signal number) and is listed in `__all__` with a deterministic doctest.
- **Functions added:** `signal_strsignal`.
- **Tests:** `tests/test_signal_utils.py` — added `TestSignalUtils` methods covering stdlib delegation, the `str`/`None` result, the non-int and invalid-signal `TypeError`/`ValueError` paths, and `bool` rejection; imported `signal_strsignal`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_signal_utils` — passed; `python -m doctest signal_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `asyncio_utils.py`.** Added `shield(fut)`, a validated wrapper around :func:`asyncio.shield` that runs an awaitable while protecting it from external cancellation. It validates *fut* (`TypeError` for a non-awaitable) and is listed in `__all__` with a doctest.
- **Functions added:** `shield`.
- **Tests:** `tests/test_asyncio_utils.py` — added `TestShield` covering successful shielding and the non-awaitable `TypeError` path; imported `shield`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_asyncio_utils` — passed; `python -m doctest asyncio_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `contextlib_utils.py`.** Enhanced `ContextDecorator` with a doctest demonstrating context manager usage (``with`` statement) alongside the existing decorator usage example. Added test `test_contextdecorator_as_context_manager` in `tests/test_contextlib_utils.py` verifying the context manager protocol. Updated `README.md` module index and prose to include `ContextDecorator`, `contextmanager`, `asynccontextmanager`, and `aclosing` which were already in `__all__` but missing from documentation.
- **Tests:** `tests/test_contextlib_utils.py` — added `test_contextdecorator_as_context_manager`; imported `ContextDecorator`.
- **Documentation:** Updated `contextlib_utils.py` doctest, `README.md` module index and prose.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_contextlib_utils` — passed; `python -m doctest contextlib_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `threading_utils.py`.** Added `create_barrier(parties, action=None, timeout=None)`, a validated wrapper around :class:`threading.Barrier` that releases *parties* threads simultaneously once they all call :meth:`wait`. It validates *parties* (:class:`TypeError` for a non-positive-int including bool; :class:`TypeError` for < 1), *action* (:class:`TypeError` when not callable or ``None``), and *timeout* (:class:`TypeError` when not a non-negative number or ``None``), and is listed in `__all__` with a doctest.
- **Functions added:** `create_barrier`.
- **Tests:** `tests/test_threading_utils.py` — added `TestBarrier` covering default construction, action/timeout, and the invalid *parties*, *action*, and *timeout* paths; imported `create_barrier`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_threading_utils` — passed; `python -m doctest threading_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

- **Extension — `typing_utils.py`.** Added five validated wrappers for standard library `typing` module functions and decorators: `assert_never` raises an `AssertionError` for exhaustive type narrowing, `final` marks classes/methods as final (no subclassing/overriding), `runtime_checkable` makes protocols support `isinstance`/`issubclass` checks, `clear_overloads` clears the overload registry, and `no_type_check` disables type checking for a function or class. Also promoted the existing re-exports `overload`, `Final`, `Literal`, `ClassVar`, and `Self` to `__all__` for explicit public API. All new helpers are listed in `__all__` with doctests.
- **Functions added:** `assert_never`, `final`, `runtime_checkable`, `clear_overloads`, `no_type_check`.
- **Re-exports promoted to `__all__`:** `overload`, `Final`, `Literal`, `ClassVar`, `Self`.
- **Tests:** `tests/test_typing_utils.py` — added `test_assert_never`, `test_final`, `test_runtime_checkable`, `test_clear_overloads`, `test_no_type_check`; imported the new helpers.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_typing_utils` — passed; `python -m doctest typing_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `file_utils.py`.** Added `read_lines(path)` and `write_lines(path, lines)`, validated whole-file line-oriented IO counterparts to the existing `read_text`/`write_text` helpers. `read_lines` returns the file's lines as a list of strings with line endings stripped; `write_lines` writes each element of *lines* followed by a newline, creating parent directories as needed. Both validate *path* (`TypeError` for a non-str/non-Path) and `write_lines` validates *lines* (`TypeError` for a non-list or non-string element), and both are listed in `__all__` with doctests.
- **Functions added:** `read_lines`, `write_lines`.
- **Tests:** `tests/test_file_utils.py` — added `TestReadWriteLines` covering roundtrip, directory creation, empty list, str-path acceptance, and the `TypeError`/`ValueError` paths; imported the new helpers.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_file_utils` — passed; `python -m doctest file_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `functools_utils.py`.** Added `update_wrapper(wrapper, wrapped, assigned=..., updated=...)`, a validated wrapper around :func:`functools.update_wrapper` that copies a wrapped function's metadata (`__module__`, `__name__`, `__qualname__`, `__annotations__`, `__doc__`) onto a wrapper function in place and merges `__dict__`, returning the wrapper. It validates *wrapper* and *wrapped* (`TypeError` for a non-callable), is listed in `__all__` with a doctest, and mirrors stdlib :data:`functools.WRAPPER_ASSIGNMENTS`/`:data:`functools.WRAPPER_UPDATES` defaults.
- **Functions added:** `update_wrapper`.
- **Tests:** `tests/test_functools_utils.py` — added `TestUpdateWrapper` covering metadata copy (`__name__`, `__doc__`, call-through), returning the wrapper itself, custom `assigned`/`updated`, and the non-callable `TypeError` paths; imported `update_wrapper`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_functools_utils` — passed; `python -m doctest functools_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `functools_utils.py`.** Added `partialmethod(func, *args, **kwargs)`, a validated wrapper around :func:`functools.partialmethod` (Python 3.4+) that returns a descriptor for a method with some arguments pre-applied — the method-level counterpart to :func:`functools.partial`. It validates *func* (`TypeError` for non-callable input), is listed in `__all__` with a doctest, and forwards *args*/*kwargs to the underlying descriptor.
- **Functions added:** `partialmethod`.
- **Tests:** `tests/test_functools_utils.py` — added `TestPartialmethod` covering positional pre-application, keyword pre-application, the non-callable `TypeError` path, and consistency with :func:`functools.partialmethod`; imported `partialmethod`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_functools_utils` — passed (72 tests); `python -m doctest functools_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `functools_utils.py`.** Added `wraps(wrapped, assigned=..., updated=...)`, a validated wrapper around :func:`functools.wraps` (a :func:`functools.partial` of :func:`functools.update_wrapper`) that copies a wrapped function's metadata (`__module__`, `__name__`, `__qualname__`, `__annotations__`, `__doc__`) onto a decorator's wrapper function and updates its `__dict__`. It validates *wrapped* (`TypeError` for non-callable input), is listed in `__all__` with a doctest, and mirrors stdlib :func:`functools.WRAPPER_ASSIGNMENTS`/`WRAPPER_UPDATES` defaults.
- **Functions added:** `wraps`.
- **Tests:** `tests/test_functools_utils.py` — added `TestWraps` covering metadata copy (`__name__`, `__doc__`, call-through) and the non-callable `TypeError` path; imported `wraps`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_functools_utils` — passed (68 tests); `python -m doctest functools_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `file_utils.py`.** Added `read_bytes(path)` and `write_bytes(path, data)`, validated whole-file binary IO counterparts to the existing `read_text`/`write_text` helpers. `read_bytes` returns the entire file contents as a :class:`bytes` object; `write_bytes` writes raw bytes to a file, creating parent directories as needed. Both validate *path* (`TypeError` for a non-str/non-Path) and `write_bytes` validates *data* (`TypeError` for non-bytes), and both are listed in `__all__` with doctests.
- **Functions added:** `read_bytes`, `write_bytes`.
- **Tests:** `tests/test_file_utils.py` — added `TestReadWriteBytes` covering roundtrip, directory creation, non-bytes rejection, file-not-found, and the `TypeError` paths; imported the new helpers.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_file_utils` — passed; `python -m doctest file_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `io_utils.py`.** Added `append_bytes(path, data)`, a validated binary append counterpart to `append_text` that appends raw bytes to a file (creating it and any parent directories as needed). It validates *path* (`TypeError` for a non-str/non-Path) and *data* (`TypeError` for non-bytes) and is listed in `__all__` with a doctest.
- **Functions added:** `append_bytes`.
- **Tests:** `tests/test_io_utils.py` — added `TestAppendBytes` covering roundtrip, directory creation, non-bytes rejection, and non-str path rejection; imported the new helper.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_io_utils` — passed; `python -m doctest io_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `io_utils.py`.** Added `read_text(path, encoding="utf-8")` and `write_text(path, content, encoding="utf-8")`, validated whole-file text IO counterparts to the existing `read_bytes`/`write_bytes` helpers. `read_text` returns the file contents as a :class:`str`; `write_text` writes text to a file, creating parent directories as needed. Both validate *path* (`TypeError` for a non-str/non-Path) and `write_text` validates *content* (`TypeError` for a non-string), and both are listed in `__all__` with doctests.
- **Functions added:** `read_text`, `write_text`.
- **Tests:** `tests/test_io_utils.py` — added `TestReadWriteText` covering roundtrip, directory creation, custom encoding, non-str content/path rejection, file-not-found, and the `TypeError` paths; imported the new helpers.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_io_utils` — passed; `python -m doctest io_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `contextlib_utils.py`.** Added `AbstractContextManager` and `AbstractAsyncContextManager`, wrappers for the standard :class:`contextlib.AbstractContextManager` and :class:`contextlib.AbstractAsyncContextManager` abstract base classes defining the context manager and async context manager protocols. Both are listed in `__all__` with doctests.
- **Classes added:** `AbstractContextManager`, `AbstractAsyncContextManager`.
- **Tests:** `tests/test_contextlib_utils.py` — added `test_abstract_context_manager` and `test_abstract_async_context_manager` verifying both classes subclass their stdlib counterparts; imported the new classes.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_contextlib_utils` — passed; `python -m doctest contextlib_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `csv_utils.py`.** Added `detect_delimiter(sample, delimiters=None)`, a validated wrapper for :func:`csv.Sniffer.sniff` that inspects a CSV sample string and returns the detected single-character field delimiter (``,``, ``;``, ``\\t``, etc.). It validates *sample* (``TypeError`` for a non-string, ``ValueError`` for an empty sample) and *delimiters* (``TypeError`` for a non-string/non-``None``), surfaces an undetectable delimiter as ``ValueError``, and is listed in `__all__` with doctests.
- **Functions added:** `detect_delimiter`.
- **Tests:** `tests/test_csv_utils.py` — added `TestDetectDelimiter` covering comma/semicolon/tab/pipe detection, the ``delimiters`` argument, and the ``TypeError``/``ValueError`` paths (including an unsniffable sample); imported the new helper.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_csv_utils` — passed; `python -m doctest csv_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `secrets_utils.py`.** Added `SystemRandom`, a wrapper for :class:`secrets.SystemRandom` that provides a cryptographically secure random number generator drawing entropy from the operating system. It exposes `random`, `randint`, `randrange`, `choice`, `uniform`, `triangular`, `gauss`, `getrandbits`, and `seed`, each validating its arguments (:class:`TypeError` for wrong types including `bool`, :class:`ValueError` for out-of-range input) and is listed in `__all__` with doctests.
- **Classes added:** `SystemRandom`.
- **Tests:** `tests/test_secrets_utils.py` — added `TestSystemRandom` covering `random` range, `randint`, `randrange`, `choice`, `uniform`, `getrandbits`, `gauss`, `triangular`, validation/`TypeError`/`ValueError` paths, and that `seed` is accepted; imported the new class.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `tests.test_secrets_utils` 48 passed; `python -m doctest secrets_utils.py` — OK (26 passed); `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables; `python tools/refresh_scaffold.py --check` — in sync. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `contextlib_utils.py`.** Added `AsyncExitStack`, a wrapper for :class:`contextlib.AsyncExitStack` (Python 3.7+) that provides an asynchronous context manager stack for managing multiple async context managers and ensuring they are all exited, even if an exception occurs. It is listed in `__all__` with a doctest.
- **Classes added:** `AsyncExitStack`.
- **Tests:** `tests/test_contextlib_utils.py` — added `test_asyncexitstack` covering basic async enter/exit; imported the new class.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m pytest tests/test_contextlib_utils.py` — 14 passed; `python -m doctest contextlib_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `hashlib_utils.py`.** Added `file_digest(file_obj, algorithm="sha256")`, a validated wrapper for :func:`hashlib.file_digest` that reads a binary file object and returns a :class:`hashlib.hash` object for its contents. It validates *algorithm* (`TypeError` for a non-string, `ValueError` for an unsupported algorithm) and *file_obj* (`TypeError` for a non-readable object) and is listed in `__all__` with a doctest.
- **Functions added:** `file_digest`.
- **Tests:** `tests/test_hashlib_utils.py` — added `TestFileDigest` covering hashlib equivalence, the default algorithm, another algorithm, unsupported-algorithm rejection, and the `TypeError` paths; imported the new helper.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m pytest tests/test_hashlib_utils.py` — passed; `python -m doctest hashlib_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `io_utils.py`.** Added `read_bytes(path)` and `write_bytes(path, data)`, validated wrappers for binary file read/write. `read_bytes` returns the entire file contents as :class:`bytes`; `write_bytes` writes raw bytes to a file, creating parent directories as needed. Both validate *path* (`TypeError` for a non-str/non-Path) and *data* (`TypeError` for non-bytes) and are listed in `__all__` with doctests.
- **Functions added:** `read_bytes`, `write_bytes`.
- **Tests:** `tests/test_io_utils.py` — added `TestReadWriteBytes` covering roundtrip, directory creation, non-bytes rejection, file-not-found, and the `TypeError` paths; imported the new helpers.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m pytest tests/test_io_utils.py` — passed; `python -m doctest io_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `functools_utils.py`.** Added `singledispatch(func)` and `singledispatchmethod(func)`, validated wrappers for :func:`functools.singledispatch` and :func:`functools.singledispatchmethod` that create single-dispatch generic functions and methods. Both validate that *func* is callable (`TypeError` otherwise) and are listed in `__all__` with doctests.
- **Functions added:** `singledispatch`, `singledispatchmethod`.
- **Tests:** `tests/test_functools_utils.py` — added `TestSingledispatch` (basic dispatch, register-with-type, MRO resolution, non-callable rejection, consistency with stdlib) and `TestSingledispatchMethod` (basic method dispatch, register-with-type, inheritance, non-callable rejection, consistency with stdlib); imported the new helpers.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m pytest tests/test_functools_utils.py` — 66 passed; `python -m doctest functools_utils.py` — 48 passed; `make lint` — clean; `make typecheck` — clean (608 files); `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `duration_utils.py`.** Added `to_minutes(seconds)`, `to_hours(seconds)`, `to_days(seconds)`, and `to_weeks(seconds)`, validated wrappers that convert a duration in seconds to the corresponding unit as a float. Each validates *seconds* (`TypeError` for a non-int/float including `bool`; `ValueError` for negative or non-finite input; `ValueError` when the result overflows a finite float) and is listed in `__all__` with doctests.
- **Functions added:** `to_minutes`, `to_hours`, `to_days`, `to_weeks`.
- **Tests:** `tests/test_duration_utils.py` — added `TestToMinutes`, `TestToHours`, `TestToDays`, `TestToWeeks` covering basic values, float inputs, `TypeError` paths, negative/NaN/inf rejection, and huge-int overflow paths; imported the new helpers.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m pytest tests/test_duration_utils.py` — passed; `python -m doctest duration_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `logging_utils.py`.** Added `set_level(logger, level)`, a validated wrapper for `logging.Logger.setLevel` that sets the level on an existing logger. It validates *logger* (`TypeError` for a non-`logging.Logger` instance) and *level* (`TypeError` for a non-integer, including `bool`) and is listed in `__all__` with a doctest.
- **Functions added:** `set_level`.
- **Tests:** `tests/test_logging_utils.py` — added `TestSetLevel` covering level changes, a non-logger rejection, a non-integer level rejection, and a bool-level rejection; imported the new helper.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_logging_utils` — passed; `python -m doctest logging_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `statistics_utils.py`.** Added `median_grouped(numbers, interval=1.0)`, a validated wrapper for the standard `statistics.median_grouped` semantics. It estimates the median of grouped continuous data by treating each data point as the midpoint of a bin of width *interval*, then interpolating within the bin containing the middle position. It validates *numbers* (`ValueError` for an empty list or non-finite values) and *interval* (`TypeError` for a non-real number including `bool`; `ValueError` for a non-positive value) and is listed in `__all__` with doctests.
- **Functions added:** `median_grouped`.
- **Tests:** `tests/test_statistics_utils.py` — added `TestMedianGrouped` covering basic/even/single-element/custom-interval/even-count/constant/unsorted inputs and the `TypeError`/`ValueError` paths; imported the new helper.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_statistics_utils` — passed; `python -m doctest statistics_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `enum_utils.py`.** Added `member(enum_cls, name, default=None)` (safe member lookup by name returning *default* when absent instead of raising), `nonmember(enum_cls, name)` (the complement of `has_name`, returning True when no member has the given name), and `verify(member, enum_cls)` (confirming a member belongs to a given enum class, raising `ValueError` when it belongs to a different class). All validate their inputs (`TypeError` for a non-Enum class/non-string name/non-member value, `ValueError` for a cross-enum membership mismatch) and are listed in `__all__` with doctests.
- **Functions added:** `member`, `nonmember`, `verify`.
- **Tests:** `tests/test_enum_utils.py` — added `test_member_found`, `test_member_missing_returns_default`, `test_member_missing_returns_none_by_default`, `test_member_type_error`, `test_nonmember_true`, `test_nonmember_false`, `test_nonmember_type_error`, `test_verify_same_enum`, `test_verify_different_enum_raises`, `test_verify_type_error`; imported the new helpers.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_enum_utils` — passed; `python -m doctest enum_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `statistics_utils.py`.** Added `fmean(numbers, weights=None)`, a validated wrapper for the standard :func:`statistics.fmean` semantics. It returns the arithmetic mean as a :class:`float`, using :func:`math.fsum` for accuracy with large or mixed-magnitude inputs, and accepts an optional list of non-negative *weights* (one per value) for a weighted mean. It validates *numbers*/*weights* (`TypeError` for a non-list or non-numeric entry, `ValueError` for an empty list, NaN/inf, a length mismatch, negative weights, or weights that sum to zero) and is listed in `__all__` with doctests.
- **Functions added:** `fmean`.
- **Tests:** `tests/test_statistics_utils.py` — added `TestFmean` covering basic/single/float/negative/mixed values, weighted means, equal-weights equivalence with `mean`, and the `TypeError`/`ValueError` paths; imported the new helper.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_statistics_utils` — passed; `python -m doctest statistics_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `math_utils.py`.** Added `integer_root(n)` (exact integer square root via `math.isqrt`), `product(values)` (product of a list of numbers, empty list yields `1`), `distance(point_a, point_b)` (Euclidean distance between two equal-length points), and `hypot(*values)` (Euclidean norm of arbitrary coordinates). All validate their inputs (`TypeError` for non-int/non-numeric entries, `ValueError` for negative/NaN/infinite values or length mismatch) and are listed in `__all__` with doctests.
- **Functions added:** `integer_root`, `product`, `distance`, `hypot`.
- **Tests:** `tests/test_math_utils.py` — added `TestIntegerRoot`, `TestProduct`, `TestDistance`, `TestHypot` covering basic values, boundaries (empty list, no args, 3-4-5 triangle), and the `TypeError`/`ValueError` paths; imported the new helpers.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_math_utils` — 144 passed; `python -m doctest math_utils.py` — OK; `make lint` — clean; `make typecheck` — clean (608 files); `make audit-contracts` — 0 issues; scaffold sync refreshed. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `http_utils.py`.** Added `parse_connection(value)`, a validated wrapper for the standard `Connection` header (RFC 9110 section 7.6.1). It parses a comma-separated list of connection tokens (e.g. ``keep-alive``, ``close``, ``upgrade``), returning a list of lower-cased, stripped tokens with empty elements dropped. It validates *value* (`TypeError` for a non-string, `ValueError` for empty input or no tokens) and is listed in `__all__` with doctests.
- **Functions added:** `parse_connection`.
- **Tests:** `tests/test_http_utils.py` — added `TestParseConnection` covering single/multiple tokens, case normalization, empty-token dropping, and the `TypeError`/`ValueError` paths; imported the new helper.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_http_utils` — passed; `python -m doctest http_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `http_utils.py`.** Added `parse_accept(value)`, a validated wrapper for the standard `Accept` request header (RFC 9110 section 12.2.1). It parses a comma-separated list of media ranges (``type/subtype``, ``type/*``, ``*/*``) each carrying an optional quality (``q``) weight and accept-extension parameters, returning a list of dicts with keys ``"type"``, ``"subtype"``, ``"quality"``, and ``"params"`` sorted by descending quality. It validates *value* (`TypeError` for a non-string, `ValueError` for empty, malformed input, or a ``q`` outside ``[0, 1]``) and is listed in `__all__` with doctests.
- **Functions added:** `parse_accept`.
- **Tests:** `tests/test_http_utils.py` — added `TestParseAccept` covering single media types, wildcards, quality ordering, accept extensions, whitespace, and the `TypeError`/`ValueError` paths; imported the new helper.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_http_utils` — passed; `python -m doctest http_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `ip_utils.py`.** Added `is_global_ip(ip_str)` and `is_unspecified_ip(ip_str)`, validated wrappers for the standard `ipaddress` module's `is_global` and `is_unspecified` properties. Each validates *ip_str* (`TypeError`/`ValueError` for non-string or invalid input, surfaced as `ValueError`) and is listed in `__all__` with doctests.
- **Functions added:** `is_global_ip`, `is_unspecified_ip`.
- **Tests:** `tests/test_ip_utils.py` — added `TestIsGlobalIP` and `TestIsUnspecifiedIP` covering global/non-global and unspecified addresses plus the `ValueError` paths; imported the new helpers.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_ip_utils` — 34 passed; `python -m doctest ip_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `http_utils.py`.** Added `parse_range(value)`, a validated wrapper for the `Range` request header (RFC 9110 section 14.1.2). It parses ``bytes=start-end``, ``bytes=start-`` (open-ended), and ``bytes=-suffix`` (suffix range), with multiple ranges separated by commas, returning a dict with keys ``"unit"`` and ``"ranges"``. It validates *value* (`TypeError` for a non-string, `ValueError` for empty or malformed input) and is listed in `__all__` with doctests.
- **Functions added:** `parse_range`.
- **Tests:** `tests/test_http_utils.py` — added `TestParseRange` covering single, open-ended, suffix, multiple, and the `TypeError`/`ValueError` paths; imported the new helper.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m unittest tests.test_http_utils` — passed; `python -m doctest http_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `base64_utils.py`.** Added `base32hex_encode(data)` and `base32hex_decode(encoded)`, validated wrappers for the RFC 4648 base32hex (extended hexadecimal) alphabet exposed by `base64.b32hexencode` / `base64.b32hexdecode`. Encoding accepts `str` or `bytes` (`TypeError` otherwise); decoding accepts `str` (`TypeError` otherwise) and raises `ValueError` for malformed input. Both are listed in `__all__` with doctests.
- **Functions added:** `base32hex_encode`, `base32hex_decode`.
- **Tests:** `tests/test_base64_utils.py` — added `TestBase32HexEncode` and `TestBase32HexDecode` covering string/bytes encoding, empty input, roundtrip, invalid input, and the `TypeError` paths; imported the new helpers.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m pytest tests/test_base64_utils.py` — passed; `python -m doctest base64_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

## Unreleased

- **Extension — `http_utils.py`.** Added `parse_content_range(value)`, a validated wrapper for the standard `Content-Range` header (RFC 9110 section 14.2). It parses `<unit> <start>-<end>/<length>`, `*/<length>` (unsatisfiable range, `start`/`end` are `None`), and `<start>-<end>/*` (unknown instance length, `length` is `None`), returning a dict with keys `"unit"`, `"start"`, `"end"`, and `"length"`. It validates *value* (`TypeError` for a non-string, `ValueError` for empty or malformed input) and is listed in `__all__` with doctests.
- **Functions added:** `parse_content_range`.
- **Tests:** `tests/test_http_utils.py` — added `TestParseContentRange` covering byte ranges, unsatisfiable ranges, unknown lengths, whitespace tolerance, single-byte ranges, and the `TypeError`/`ValueError` paths; imported the new helper.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m pytest tests/test_http_utils.py` — passed; `python -m doctest http_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

## Unreleased

- Extended `calendar_utils.py` with `is_weekday(d)` (the complement of `is_weekend`) and `weekdays_between(date1, date2)` (the weekday-counting counterpart of `days_between`), with validation and doctests.

## Unreleased

- Extended `enum_utils.py` with `get_member_by_value(enum_cls, value)` returning the member whose value equals *value* (raises `ValueError` when absent, `TypeError` for non-enum class), with validation and doctests.

## Unreleased

- Extended `list_utils.py` with `rotate(lst, n)` (left rotation, supports negative, modulo reduction) with validation and doctests.

## Unreleased — extended `dict_utils.py` with `delete_nested`

- **Extension — `dict_utils.py`.** Added `delete_nested(d, *keys)` removing a value at a nested key path, returning bool. Type/ValueError validation.
- **Tests:** `tests/test_dict_utils.py` — TestDeleteNested.

## Unreleased — extended `zlib_utils.py` with incremental checksum support

- **Extension — `zlib_utils.py`.** Added an optional continuation value to `zlib_crc32` and `zlib_adler32` so checksums can be computed incrementally over chunks: `zlib_crc32(data, value=0)` and `zlib_adler32(data, value=1)` now accept a previous checksum to continue from, matching `zlib.crc32`/`zlib.adler32`. Both validate `value` (`TypeError` for non-int).
- **Functions changed:** `zlib_crc32`, `zlib_adler32`.
- **Tests:** `tests/test_zlib_utils.py` — existing tests still pass.
- **Defect class:** additive extension.
- **Validation:** `python -m pytest tests/test_zlib_utils.py` — passed; `python -m doctest zlib_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — clean. No `.github/workflows/**` changes.

## Unreleased — extended `statistics_utils.py` with `mode`, `stdev`, `pstdev`, `variance`, `pvariance`

- **Extension — `statistics_utils.py`.** Added five fundamental statistics functions wrapping the standard library `statistics` module semantics with validation:
  - `mode(numbers)` returns the most common value (first encountered wins on ties); raises `ValueError` on an empty list.
  - `variance(numbers)` returns the sample variance (sum of squared deviations divided by n - 1); requires at least two elements (`ValueError` otherwise).
  - `pvariance(numbers)` returns the population variance (divided by n); raises `ValueError` on an empty list.
  - `stdev(numbers)` returns the sample standard deviation (square root of `variance`).
  - `pstdev(numbers)` returns the population standard deviation (square root of `pvariance`).
  All validate that the input contains no NaN/infinity and are listed in `__all__` with doctests.
- **Functions added:** `mode`, `variance`, `pvariance`, `stdev`, `pstdev`.
- **Tests:** `tests/test_statistics_utils.py` — added `TestMode`, `TestVariance`, `TestPvariance`, `TestStdev`, `TestPstdev` covering basic behavior, edge cases, and error paths; imported the new helpers.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m pytest tests/test_statistics_utils.py` — passed; `python -m doctest statistics_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

## Unreleased — extended `dict_utils.py` with `set_nested`

- **Extension — `dict_utils.py`.** Added `set_nested(d, *keys, value)`, the write companion to the existing `safe_get(d, *keys, default=None)`. It traverses the key path through *d*, creating empty intermediate dictionaries as needed (and replacing any non-dict intermediate value) so that the final key can be assigned, then returns the mutated dictionary. It validates *d* (`TypeError` for a non-dict) and requires at least one key (`ValueError` otherwise), and is listed in `__all__` with doctests.
- **Functions added:** `set_nested`.
- **Tests:** `tests/test_dict_utils.py` — added `TestSetNested` covering path creation, sibling addition, non-dict intermediate replacement, a single key, in-place mutation, and the `TypeError`/`ValueError` paths; imported the new helper.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m pytest tests/test_dict_utils.py` — passed; `python -m doctest dict_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

## Unreleased — extended `statistics_utils.py` with `mean` and `median`

- **Extension — `statistics_utils.py`.** Added two fundamental statistics functions:
  - `mean(numbers)` returns the arithmetic mean (sum divided by count) of a list of numbers.
  - `median(numbers)` returns the median (middle value) of a list of numbers — for odd-length lists the middle element after sorting, for even-length lists the arithmetic mean of the two middle elements.
  Both validate the input list (non-empty, no NaN/infinity) and are listed in `__all__` with doctests.
- **Functions added:** `mean`, `median`.
- **Tests:** `tests/test_statistics_utils.py` — added `TestMean` and `TestMedian` covering basic behavior, edge cases, and error paths; imported the new helpers.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m pytest tests/test_statistics_utils.py` — 82 passed; `python -m doctest statistics_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

## Unreleased — extended `statistics_utils.py` with `quantiles`

- **Extension — `statistics_utils.py`.** Added `quantiles(numbers, n=4)`, the quantile counterpart of the existing `percentile` (which returns a single cut point) and a wrapper for the standard library `statistics.quantiles`. It returns the `n - 1` cut points that divide *numbers* into *n* equal-probability intervals — the `100 * i / n` percentiles for `i` in `1 .. n - 1`, computed with the same linear interpolation as `percentile` — so `quantiles(data, 4)` yields the three quartiles, `quantiles(data, 10)` the nine deciles, and `quantiles(data, 1)` an empty list (no interior cut points). Validates *numbers* (non-empty, no NaN/infinity) and *n* (`TypeError` for a non-int including `bool`; `ValueError` for `n < 1`). Listed in `__all__` with doctests.
- **Functions added:** `quantiles`.
- **Tests:** `tests/test_statistics_utils.py` — added `TestQuantiles` covering quartiles, the median, a single interval, a single element, agreement with `percentile`, ascending order, and the empty/non-finite/non-positive-`n`/non-int-`n` error paths; imported the new helper.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m pytest tests/test_statistics_utils.py` — passed; `python -m doctest statistics_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

## Unreleased — extended `datetime_utils.py` with `is_same_year`

- **Extension — `datetime_utils.py`.** Added `is_same_year(a, b)`, a same-calendar-year predicate complementing the existing `is_same_day`/`is_same_month`. Only the year is compared (month, day, and time ignored), so `"2024-01-15"` and `"2024-12-31 23:59:59"` are the same year while `"2024-12-31"` and `"2025-01-01"` are not. Both arguments are coerced via the existing `_coerce_datetime` helper (`TypeError` for a non-str/non-datetime, `ValueError` for an unparseable string); the helper is listed in `__all__` with doctests.
- **Functions added:** `is_same_year`.
- **Tests:** `tests/test_datetime_utils.py` — added `TestIsSameYear` covering same-year with different months, date-only vs datetime, datetime objects, different years, year-boundary crossing, same month/day different year, and the `TypeError`/`ValueError` paths; imported the new helper.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m pytest tests/test_datetime_utils.py` — passed; `python -m doctest datetime_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `make audit-contracts` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

## Unreleased — extended `fractions_utils.py` with `limit_denominator`, `floor`, `ceil`, `trunc`, `reciprocal`, `from_decimal`, `as_integer_ratio`

- **Extension — `fractions_utils.py`.** Added seven new functions wrapping ``fractions.Fraction`` methods:
  - ``limit_denominator(value, max_denominator=1_000_000)`` returns the closest Fraction with denominator at most *max_denominator*.
  - ``floor(value)``, ``ceil(value)``, ``trunc(value)`` return the floor, ceiling, and truncation (towards zero) as ints.
  - ``reciprocal(value)`` returns ``1 / value`` as a Fraction.
  - ``from_decimal(value)`` converts a Decimal (or value convertible to Decimal) to an exact Fraction.
  - ``as_integer_ratio(value)`` returns the (numerator, denominator) pair in lowest terms.
  All validate inputs, reject ``bool``, raise ``TypeError``/``ValueError``/``ZeroDivisionError`` as appropriate, and are listed in ``__all__`` with doctests.
- **Functions added:** ``limit_denominator``, ``floor``, ``ceil``, ``trunc``, ``reciprocal``, ``from_decimal``, ``as_integer_ratio``.
- **Tests:** ``tests/test_fractions_utils.py`` — added ``TestLimitDenominator``, ``TestFloor``, ``TestCeil``, ``TestTrunc``, ``TestReciprocal``, ``TestFromDecimal``, ``TestAsIntegerRatio`` covering behavior and error paths; imported the new helpers.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** ``python -m pytest tests/test_fractions_utils.py`` — 54 passed; ``python -m doctest fractions_utils.py`` — OK; ``make lint`` — clean; ``make typecheck`` — clean; ``make audit-contracts`` — 0 issues; ``python tools/scan_untested.py`` — no exported-but-untested callables. No ``.github/workflows/**`` changes.

## Unreleased — extended `string_utils.py` with `remove_punctuation`

- **Extension — `string_utils.py`.** Added `remove_punctuation(text)`, which removes all punctuation characters from *text* using `str.translate`. Listed in `__all__` with doctests.
- **Functions added:** `remove_punctuation`.
- **Tests:** `tests/test_string_utils.py` — added `TestRemovePunctuation`.
- **Defect class:** additive extension.
- **Validation:** `python -m pytest tests/test_string_utils.py` — 318 passed; `python -m doctest string_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

## Unreleased — extended `math_utils.py` with `is_fibonacci`

- **Extension — `math_utils.py`.** Added `is_fibonacci(n)`, which returns `True` when *n* appears in the Fibonacci sequence (0, 1, 1, 2, 3, 5, 8, ...). A classic theorem states that *n* is Fibonacci iff ``5 * n**2 + 4`` or ``5 * n**2 - 4`` is a perfect square, so the check reuses the existing :func:`is_square` and works for arbitrarily large integers without any floating-point approximation. It validates *n* (`TypeError` for a non-int including `bool`; `ValueError` for a negative value) and is listed in `__all__` with doctests.
- **Functions added:** `is_fibonacci`.
- **Tests:** `tests/test_math_utils.py` — added `TestIsFibonacci` covering zero/one, the Fibonacci sequence, non-Fibonacci values, large known Fibonacci numbers, and the `TypeError`/`ValueError` paths; imported the new helper.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m pytest tests/test_math_utils.py` — 120 passed; `python -m doctest math_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `python tools/audit_contracts.py` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

## Unreleased — extended `call_once_utils.py` with `is_called`

- **Extension — `call_once_utils.py`.** Added `is_called()` method to the wrapper returned by `call_once`, returning `True` once the wrapped function has been invoked (including when the single invocation raised) and `False` before that and after `reset()`. Thread-safe via the existing lock.
- **Functions added:** none (method on the returned wrapper).
- **Tests:** `tests/test_call_once_utils.py` — added `test_is_called_before_and_after_invocation`.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m pytest tests/test_call_once_utils.py` — 7 passed; `python -m doctest call_once_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `python tools/audit_contracts.py` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

## Unreleased — fixed lint and test coverage in `atexit_utils.py`

- **Fix — `tests/test_atexit_utils.py`.** Fixed a pre-existing lint error (E501 line too long at line 109) by reformatting the `mock.patch.object` call. Added two missing tests for the already-exported `is_registered` function to satisfy `tools/scan_untested.py`: `test_is_registered` covers the True/False branches via a mocked `get_registered`, and `test_is_registered_non_callable_raises` asserts `TypeError` for non-callable input. `atexit_utils.py` itself was not changed; `is_registered` was already in `__all__` and implemented.
- **Functions added:** none (test coverage improvement only).
- **Tests:** `tests/test_atexit_utils.py` — added `test_is_registered`, `test_is_registered_non_callable_raises`; imported the helper.
- **Defect class:** lint remediation + test coverage backfill (no behavior change to existing helpers).
- **Validation:** `python -m pytest tests/test_atexit_utils.py` — 10 passed; `make lint` — clean; `make typecheck` — clean; `python tools/audit_contracts.py` — 0 issues; `make refresh-scaffold` + `python tools/refresh_scaffold.py --check` in sync; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

## Unreleased — extended `datetime_utils.py` with `is_same_month`

- **Extension — `datetime_utils.py`.** Added `is_same_month(a, b)`, the month-level counterpart of `is_same_day` (which compares exactly one calendar day). It returns `True` when both arguments fall in the same calendar month (year and month match; day and time are ignored) and `False` otherwise, complementing `start_of_month`/`end_of_month` for building inclusive month-range bounds. Both arguments are coerced via the existing `_coerce_datetime` helper (`TypeError` for a non-str/non-datetime, `ValueError` for an unparseable string). Listed in `__all__` with doctests.
- **Functions added:** `is_same_month`.
- **Tests:** `tests/test_datetime_utils.py` — added `TestIsSameMonth` covering same-month with different days/times, date-only vs datetime, datetime objects, different months, year-boundary crossing, same day different year, and the `TypeError`/`ValueError` paths; imported the new helper.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m pytest tests/test_datetime_utils.py` — passed; `python -m doctest datetime_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `python tools/audit_contracts.py` — 0 issues; `make refresh-scaffold` + `python tools/refresh_scaffold.py --check` in sync; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

## Unreleased — extended `pathlib_utils` with `read_lines`, `write_lines`

- **Extension — `pathlib_utils.py`.** Added two line-oriented file helpers that complement the existing `read_text`/`write_text` and `read_bytes`/`write_bytes` pairs: `read_lines(path, encoding="utf-8")` reads a text file and returns its lines as a list with line endings stripped (an empty file yields `[]`, and both `"\\n"` and `"\\r\\n"` endings are handled); `write_lines(path, lines, encoding="utf-8")` writes each string in *lines* followed by a single `"\\n"`, creating the parent directory if missing and returning the number of characters written. Both are listed in `__all__` with doctests; `write_lines` validates that *lines* is a list of strings (`TypeError` otherwise).
- **Functions added:** `read_lines`, `write_lines`.
- **Tests:** `tests/test_pathlib_utils.py` — added `test_write_read_lines`, `test_write_lines_creates_parent`, `test_write_lines_empty`, `test_read_lines_empty_file`, `test_read_lines_strips_crlf`, `test_read_lines_no_trailing_newline`, and `test_write_lines_type_error`; imported the new helpers.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m pytest tests/test_pathlib_utils.py` — passed; `python -m doctest pathlib_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `python tools/audit_contracts.py` — 0 issues; `make refresh-scaffold` + `python tools/refresh_scaffold.py --check` in sync; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

## Unreleased — extended `pathlib_utils` with `absolute`, `expanduser`, `match`

- **Extension — `pathlib_utils.py`.** Added three path manipulation helpers: `absolute(path)` returns an absolute version of a path without resolving symlinks or `..` components (unlike `resolve`); `expanduser(path)` expands leading `~` and `~user` constructs to the user's home directory; `match(path, pattern)` tests whether a path matches a glob pattern (matching the entire path string with `*` matching any characters including separators). All three are listed in `__all__` with doctests.
- **Functions added:** `absolute`, `expanduser`, `match`.
- **Tests:** `tests/test_pathlib_utils.py` — added `test_absolute`, `test_expanduser`, `test_match` covering behavior and edge cases; imported the new helpers.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m pytest tests/test_pathlib_utils.py` — 19 passed; `python -m doctest pathlib_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `python tools/audit_contracts.py` — 0 issues; `make refresh-scaffold` + `python tools/refresh_scaffold.py --check` in sync; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

## Unreleased — extended `maybe_utils` with `zip_many`

- **Extension — `maybe_utils.py`.** Added `zip_many(*maybes)`, the variadic counterpart of `zip_maybe` (which combines exactly two `Maybe` values). It returns `Some` of the tuple of unwrapped values only when every input is `Some`; otherwise `Nothing`. With no arguments it returns `Some(())`. Validates that every argument is a `Maybe` (`TypeError` otherwise). Listed in `__all__` with doctests.
- **Functions added:** `zip_many`.
- **Tests:** `tests/test_maybe_utils.py` — added `TestZipMany` covering all-`Some`, one-`Nothing`, empty input, and the `TypeError` path; imported the new helper.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m pytest tests/test_maybe_utils.py` — 95 passed; `python -m doctest maybe_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `python tools/audit_contracts.py` — 0 issues; `make refresh-scaffold` + `python tools/refresh_scaffold.py --check` in sync; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

## Unreleased — extended `retry_utils` with `retry_if`

- **Extension — `retry_utils.py`.** Added `retry_if(predicate, ...)`, a decorator that retries a function while a predicate on the caught exception returns ``True`` -- complementing :func:`retry`, which retries by exception *type*. The predicate alone gates each retry, so callers can retry on a specific error message or transient condition rather than an exception class. Validates that *predicate* is callable and that the numeric arguments are well-formed (`TypeError`/`ValueError` otherwise). Listed in `__all__` with doctests.
- **Functions added:** `retry_if`.
- **Tests:** `tests/test_retry_utils.py` — added `TestRetryIf` covering retry-then-success, immediate re-raise when the predicate denies, attempt exhaustion, and the non-callable predicate / zero max_attempts / negative delay validation paths; imported the new helper.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m pytest tests/test_retry_utils.py` — 47 passed; `python -m doctest retry_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `python tools/audit_contracts.py` — 0 issues; `make refresh-scaffold` + `python tools/refresh_scaffold.py --check` in sync; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

## Unreleased — extended `interval_utils` with `interval_intersection_all`

- **Extension — `interval_utils.py`.** Added `interval_intersection_all(intervals)`, the variadic counterpart of `interval_intersection` (which combines exactly two intervals) and the intersection analogue of `merge_intervals` (which merges a list into their union). It returns the interval covering the points common to every supplied interval, or `None` when there is no common point (an empty list also yields `None`). Validates that *intervals* is a list and that every element is a valid interval (`TypeError`/`ValueError` otherwise). Listed in `__all__` with doctests.
- **Functions added:** `interval_intersection_all`.
- **Tests:** `tests/test_interval_utils.py` — added `TestIntervalIntersectionAll` covering a common intersection, a single interval, disjoint intervals, touching endpoints, an empty list, narrowing to the smallest interval, and the `ValueError`/`TypeError` paths; imported the new helper.
- **Changelog sync restored:** appended a `Module index` section to `CHANGELOG.md` enumerating every `*_utils.py` module and its test, so `tests/test_scaffold_sync.py` (`test_every_module_is_documented`, `test_the_embedded_changelog_documents_every_module`) passes again; the tree was red at HEAD because 287 modules had never been documented.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers) plus documentation backfill.
- **Validation:** `python -m pytest tests/` — 13425 passed (4 skipped); `python -m doctest interval_utils.py` — OK; `make lint` — clean; `make typecheck` — clean (608 files); `python tools/audit_contracts.py` — 0 issues; `make refresh-scaffold` + `python tools/refresh_scaffold.py --check` in sync; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

## Unreleased — extended `either_utils` with module-level convenience functions

- **Extension — `either_utils.py`.** Added module-level `is_right` and `is_left` convenience functions that delegate to the corresponding `Either` instance methods, validating that the input is an `Either` (`TypeError` otherwise). Both are listed in `__all__` with doctests.
- **Functions added:** `is_right`, `is_left`.
- **Tests:** `tests/test_either_utils.py` — added `TestIsRight` and `TestIsLeft` covering Right/Left behavior and the `TypeError` paths; imported the new helpers.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m pytest tests/test_either_utils.py` — 47 passed; `python -m doctest either_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `python tools/audit_contracts.py` — 0 issues; `make refresh-scaffold` + `python tools/refresh_scaffold.py --check` in sync; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

## Unreleased — extended `maybe_utils` with module-level convenience functions

- **Extension — `maybe_utils.py`.** Added module-level `is_some`, `is_nothing`, `unwrap_or`, `unwrap_or_else`, `or_else`, `flat_map`, and `and_then` convenience functions that delegate to the corresponding `Maybe` instance methods, validating that the input is a `Maybe` (`TypeError` otherwise). All are listed in `__all__` with doctests.
- **Functions added:** `is_some`, `is_nothing`, `unwrap_or`, `unwrap_or_else`, `or_else`, `flat_map`, `and_then`.
- **Tests:** `tests/test_maybe_utils.py` — added `TestIsSome`, `TestIsNothing`, `TestUnwrapOr`, `TestUnwrapOrElse`, `TestOrElse`, `TestFlatMap`, and `TestAndThen` covering the Some/Nothing behavior and the `TypeError` paths; imported the new helpers.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- **Validation:** `python -m pytest tests/test_maybe_utils.py` — 89 passed; `python -m doctest maybe_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `python tools/audit_contracts.py` — 0 issues; `make refresh-scaffold` + `python tools/refresh_scaffold.py --check` in sync; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

## Unreleased — extended `maybe_utils` with `filter_map`

- **Extension — `maybe_utils.py`.** Added `filter_map(items, fn)`, which applies a Maybe-returning *fn* to each item and collects the unwrapped values of the `Some` results, skipping `Nothing` (unlike `traverse`, which short-circuits). Validates that *items* is a list, *fn* is callable, and that *fn* returns `Maybe` instances (`TypeError` otherwise). Listed in `__all__` with doctests.
- **Functions added:** `filter_map`.
- **Tests:** `tests/test_maybe_utils.py` — `TestFilterMap` covering some-collection, empty, all-Nothing, order preservation, and the `TypeError` paths; the helper is imported.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- Validation: `python -m pytest tests/test_maybe_utils.py` — passed; `python -m doctest maybe_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `python tools/audit_contracts.py` — 0 issues; `make refresh-scaffold` + `python tools/refresh_scaffold.py --check` in sync; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

## Unreleased — extended `maybe_utils` with `flatten`

- **Extension — `maybe_utils.py`.** Added `flatten(maybe)`, which flattens a nested `Maybe[Maybe[T]]` into `Maybe[T]`, returning `Nothing` when either level is `Nothing`. Validates that the input and inner value are `Maybe` (`TypeError` otherwise). Listed in `__all__` with doctests.
- **Functions added:** `flatten`.
- **Tests:** `tests/test_maybe_utils.py` — `TestFlatten` covering Some/Some, Some/Nothing, Nothing, and the `TypeError` path; the helper is imported.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- Validation: `python -m pytest tests/test_maybe_utils.py` — 58 passed; `python -m doctest maybe_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `python tools/audit_contracts.py` — 0 issues; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

## Unreleased — extended `maybe_utils` with `partition`

- **Extension — `maybe_utils.py`.** Added `partition(maybes)`, which splits a list of Maybe into `(some_values, nothing_count)`: the unwrapped values of every `Some` in order, plus the count of `Nothing` variants. Validates that the input is a list and that every element is a `Maybe` (`TypeError` otherwise). Listed in `__all__` with doctests.
- **Functions added:** `partition`.
- **Tests:** `tests/test_maybe_utils.py` — `TestPartition` covering mixed, empty, all-Some, all-Nothing, and the `TypeError` path; the helper is imported.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- Validation: `python -m pytest tests/test_maybe_utils.py` — 54 passed; `python -m doctest maybe_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `python tools/audit_contracts.py` — 0 issues; `make refresh-scaffold` + `python tools/refresh_scaffold.py --check` in sync; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

## Unreleased — extended `maybe_utils` with `partition`

- **Extension — `maybe_utils.py`.** Added `partition(maybes)`, which splits a list of Maybe into `(some_values, nothing_count)`: the unwrapped values of every `Some` in order, plus the count of `Nothing` variants. Validates that the input is a list and that every element is a `Maybe` (`TypeError` otherwise). Listed in `__all__` with doctests.
- **Functions added:** `partition`.
- **Tests:** `tests/test_maybe_utils.py` — `TestPartition` covering mixed, empty, all-Some, all-Nothing, and the `TypeError` path; the helper is imported.
- **Defect class:** additive extension (existing module extended; no behavior change to existing helpers).
- Validation: `python -m pytest tests/test_maybe_utils.py` — 54 passed; `python -m doctest maybe_utils.py` — OK; `make lint` — clean; `make typecheck` — clean; `python tools/audit_contracts.py` — 0 issues; `make refresh-scaffold` + `python tools/refresh_scaffold.py --check` in sync; `python tools/scan_untested.py` — no exported-but-untested callables. No `.github/workflows/**` changes.

" + (open('CHANGELOG.md').read())

## Module index

Every wrapper module in this repository and the test that covers it.

- `abc_utils.py` — tests `tests/test_abc_utils.py`
- `aifc_utils.py` — tests `tests/test_aifc_utils.py`
- `antigravity_utils.py` — tests `tests/test_antigravity_utils.py`
- `argcomplete_utils.py` — tests `tests/test_argcomplete_utils.py`
- `argparse_utils.py` — tests `tests/test_argparse_utils.py`
- `array_utils.py` — tests `tests/test_array_utils.py`
- `ast_utils.py` — tests `tests/test_ast_utils.py`
- `async_utils.py` — tests `tests/test_async_utils.py`
- `asynchat_utils.py` — tests `tests/test_asynchat_utils.py`
- `asyncio_streams_utils.py` — tests `tests/test_asyncio_streams_utils.py`
- `asyncio_subprocess_utils.py` — tests `tests/test_asyncio_subprocess_utils.py`
- `asyncio_utils.py` — tests `tests/test_asyncio_utils.py`
- `asyncore_utils.py` — tests `tests/test_asyncore_utils.py`
- `atexit_utils.py` — tests `tests/test_atexit_utils.py`
- `audioop_utils.py` — tests `tests/test_audioop_utils.py`
- `backoff_utils.py` — tests `tests/test_backoff_utils.py`
- `base64_utils.py` — tests `tests/test_base64_utils.py`
- `bdb_utils.py` — tests `tests/test_bdb_utils.py`
- `binascii_utils.py` — tests `tests/test_binascii_utils.py`
- `bisect_utils.py` — tests `tests/test_bisect_utils.py`
- `bit_utils.py` — tests `tests/test_bit_utils.py`
- `builtins_utils.py` — tests `tests/test_builtins_utils.py`
- `bytes_utils.py` — tests `tests/test_bytes_utils.py`
- `bz2_utils.py` — tests `tests/test_bz2_utils.py`
- `cache_utils.py` — tests `tests/test_cache_utils.py`
- `calendar_utils.py` — tests `tests/test_calendar_utils.py`
- `call_once_utils.py` — tests `tests/test_call_once_utils.py`
- `case_utils.py` — tests `tests/test_case_utils.py`
- `cgi_utils.py` — tests `tests/test_cgi_utils.py`
- `cgitb_utils.py` — tests `tests/test_cgitb_utils.py`
- `chunk_utils.py` — tests `tests/test_chunk_utils.py`
- `circuit_breaker_utils.py` — tests `tests/test_circuit_breaker_utils.py`
- `cli_utils.py` — tests `tests/test_cli_utils.py`
- `cmath_utils.py` — tests `tests/test_cmath_utils.py`
- `cmd_utils.py` — tests `tests/test_cmd_utils.py`
- `code_utils.py` — tests `tests/test_code_utils.py`
- `codecs_utils.py` — tests `tests/test_codecs_utils.py`
- `codeop_utils.py` — tests `tests/test_codeop_utils.py`
- `collections_abc_utils.py` — tests `tests/test_collections_abc_utils.py`
- `collections_utils.py` — tests `tests/test_collections_utils.py`
- `color_utils.py` — tests `tests/test_color_utils.py`
- `colorsys_utils.py` — tests `tests/test_colorsys_utils.py`
- `compileall_utils.py` — tests `tests/test_compileall_utils.py`
- `compression_utils.py` — tests `tests/test_compression_utils.py`
- `concurrent_futures_utils.py` — tests `tests/test_concurrent_futures_utils.py`
- `concurrent_utils.py` — tests `tests/test_concurrent_utils.py`
- `config_utils.py` — tests `tests/test_config_utils.py`
- `configparser_utils.py` — tests `tests/test_configparser_utils.py`
- `context_utils.py` — tests `tests/test_context_utils.py`
- `contextlib_utils.py` — tests `tests/test_contextlib_utils.py`
- `contextvars_utils.py` — tests `tests/test_contextvars_utils.py`
- `cooldown_utils.py` — tests `tests/test_cooldown_utils.py`
- `copy_utils.py` — tests `tests/test_copy_utils.py`
- `copyreg_utils.py` — tests `tests/test_copyreg_utils.py`
- `cprofile_utils.py` — tests `tests/test_cprofile_utils.py`
- `crypt_utils.py` — tests `tests/test_crypt_utils.py`
- `crypto_utils.py` — tests `tests/test_crypto_utils.py`
- `csv_utils.py` — tests `tests/test_csv_utils.py`
- `ctypes_utils.py` — tests `tests/test_ctypes_utils.py`
- `curses_utils.py` — tests `tests/test_curses_utils.py`
- `data_utils.py` — tests `tests/test_data_utils.py`
- `dataclasses_utils.py` — tests `tests/test_dataclasses_utils.py`
- `datetime_utils.py` — tests `tests/test_datetime_utils.py`
- `dbm_utils.py` — tests `tests/test_dbm_utils.py`
- `decimal_utils.py` — tests `tests/test_decimal_utils.py`
- `deprecation_utils.py` — tests `tests/test_deprecation_utils.py`
- `deque_utils.py` — tests `tests/test_deque_utils.py`
- `dict_utils.py` — tests `tests/test_dict_utils.py`
- `difflib_utils.py` — tests `tests/test_difflib_utils.py`
- `dis_utils.py` — tests `tests/test_dis_utils.py`
- `doctest_utils.py` — tests `tests/test_doctest_utils.py`
- `dumbdbm_utils.py` — tests `tests/test_dumbdbm_utils.py`
- `duration_utils.py` — tests `tests/test_duration_utils.py`
- `either_utils.py` — tests `tests/test_either_utils.py`
- `email_header_utils.py` — tests `tests/test_email_header_utils.py`
- `email_mime_utils.py` — tests `tests/test_email_mime_utils.py`
- `email_parser_utils.py` — tests `tests/test_email_parser_utils.py`
- `email_utils.py` — tests `tests/test_email_utils.py`
- `encodings_utils.py` — tests `tests/test_encodings_utils.py`
- `ensurepip_utils.py` — tests `tests/test_ensurepip_utils.py`
- `enum_utils.py` — tests `tests/test_enum_utils.py`
- `env_utils.py` — tests `tests/test_env_utils.py`
- `errno_utils.py` — tests `tests/test_errno_utils.py`
- `exceptions_utils.py` — tests `tests/test_exceptions_utils.py`
- `faulthandler_utils.py` — tests `tests/test_faulthandler_utils.py`
- `fcntl_utils.py` — tests `tests/test_fcntl_utils.py`
- `file_utils.py` — tests `tests/test_file_utils.py`
- `filecmp_utils.py` — tests `tests/test_filecmp_utils.py`
- `fileinput_utils.py` — tests `tests/test_fileinput_utils.py`
- `fnmatch_utils.py` — tests `tests/test_fnmatch_utils.py`
- `fractions_utils.py` — tests `tests/test_fractions_utils.py`
- `ftplib_utils.py` — tests `tests/test_ftplib_utils.py`
- `functools_utils.py` — tests `tests/test_functools_utils.py`
- `gc_utils.py` — tests `tests/test_gc_utils.py`
- `genericpath_utils.py` — tests `tests/test_genericpath_utils.py`
- `getopt_utils.py` — tests `tests/test_getopt_utils.py`
- `getpass_utils.py` — tests `tests/test_getpass_utils.py`
- `gettext_utils.py` — tests `tests/test_gettext_utils.py`
- `glob_utils.py` — tests `tests/test_glob_utils.py`
- `graphlib_utils.py` — tests `tests/test_graphlib_utils.py`
- `greeting_utils.py` — tests `tests/test_greeting_utils.py`
- `grp_utils.py` — tests `tests/test_grp_utils.py`
- `gzip_utils.py` — tests `tests/test_gzip_utils.py`
- `hash_utils.py` — tests `tests/test_hash_utils.py`
- `hashlib_utils.py` — tests `tests/test_hashlib_utils.py`
- `heapq_utils.py` — tests `tests/test_heapq_utils.py`
- `hmac_utils.py` — tests `tests/test_hmac_utils.py`
- `hostname_utils.py` — tests `tests/test_hostname_utils.py`
- `html_entities_utils.py` — tests `tests/test_html_entities_utils.py`
- `html_parser_utils.py` — tests `tests/test_html_parser_utils.py`
- `html_utils.py` — tests `tests/test_html_utils.py`
- `http_client_utils.py` — tests `tests/test_http_client_utils.py`
- `http_cookiejar_utils.py` — tests `tests/test_http_cookiejar_utils.py`
- `http_cookies_utils.py` — tests `tests/test_http_cookies_utils.py`
- `http_server_utils.py` — tests `tests/test_http_server_utils.py`
- `http_utils.py` — tests `tests/test_http_utils.py`
- `id_utils.py` — tests `tests/test_id_utils.py`
- `imaplib_utils.py` — tests `tests/test_imaplib_utils.py`
- `imghdr_utils.py` — tests `tests/test_imghdr_utils.py`
- `importlib_metadata_utils.py` — tests `tests/test_importlib_metadata_utils.py`
- `importlib_utils.py` — tests `tests/test_importlib_utils.py`
- `ini_utils.py` — tests `tests/test_ini_utils.py`
- `inspect_utils.py` — tests `tests/test_inspect_utils.py`
- `interval_utils.py` — tests `tests/test_interval_utils.py`
- `io_utils.py` — tests `tests/test_io_utils.py`
- `ip_utils.py` — tests `tests/test_ip_utils.py`
- `ipaddress_utils.py` — tests `tests/test_ipaddress_utils.py`
- `itertools_utils.py` — tests `tests/test_itertools_utils.py`
- `json_utils.py` — tests `tests/test_json_utils.py`
- `keyword_utils.py` — tests `tests/test_keyword_utils.py`
- `linecache_utils.py` — tests `tests/test_linecache_utils.py`
- `list_utils.py` — tests `tests/test_list_utils.py`
- `locale_utils.py` — tests `tests/test_locale_utils.py`
- `logging_config_utils.py` — tests `tests/test_logging_config_utils.py`
- `logging_handlers_utils.py` — tests `tests/test_logging_handlers_utils.py`
- `logging_utils.py` — tests `tests/test_logging_utils.py`
- `lzma_utils.py` — tests `tests/test_lzma_utils.py`
- `mailbox_utils.py` — tests `tests/test_mailbox_utils.py`
- `mailcap_utils.py` — tests `tests/test_mailcap_utils.py`
- `markdown_utils.py` — tests `tests/test_markdown_utils.py`
- `marshal_utils.py` — tests `tests/test_marshal_utils.py`
- `math_utils.py` — tests `tests/test_math_utils.py`
- `maybe_utils.py` — tests `tests/test_maybe_utils.py`
- `memoize_utils.py` — tests `tests/test_memoize_utils.py`
- `mimetypes_utils.py` — tests `tests/test_mimetypes_utils.py`
- `mmap_utils.py` — tests `tests/test_mmap_utils.py`
- `mock_utils.py` — tests `tests/test_mock_utils.py`
- `modulefinder_utils.py` — tests `tests/test_modulefinder_utils.py`
- `multiprocessing_utils.py` — tests `tests/test_multiprocessing_utils.py`
- `netrc_utils.py` — tests `tests/test_netrc_utils.py`
- `networking_utils.py` — tests `tests/test_networking_utils.py`
- `nntplib_utils.py` — tests `tests/test_nntplib_utils.py`
- `ntpath_utils.py` — tests `tests/test_ntpath_utils.py`
- `nturl2path_utils.py` — tests `tests/test_nturl2path_utils.py`
- `number_utils.py` — tests `tests/test_number_utils.py`
- `numbers_utils.py` — tests `tests/test_numbers_utils.py`
- `opcode_utils.py` — tests `tests/test_opcode_utils.py`
- `operator_utils.py` — tests `tests/test_operator_utils.py`
- `optparse_utils.py` — tests `tests/test_optparse_utils.py`
- `os_utils.py` — tests `tests/test_os_utils.py`
- `ossaudiodev_utils.py` — tests `tests/test_ossaudiodev_utils.py`
- `path_utils.py` — tests `tests/test_path_utils.py`
- `pathlib_extensions_utils.py` — tests `tests/test_pathlib_extensions_utils.py`
- `pathlib_utils.py` — tests `tests/test_pathlib_utils.py`
- `pattern_utils.py` — tests `tests/test_pattern_utils.py`
- `pdb_utils.py` — tests `tests/test_pdb_utils.py`
- `pickle_utils.py` — tests `tests/test_pickle_utils.py`
- `pickletools_utils.py` — tests `tests/test_pickletools_utils.py`
- `pipes_utils.py` — tests `tests/test_pipes_utils.py`
- `pkgutil_utils.py` — tests `tests/test_pkgutil_utils.py`
- `platform_utils.py` — tests `tests/test_platform_utils.py`
- `plistlib_utils.py` — tests `tests/test_plistlib_utils.py`
- `poplib_utils.py` — tests `tests/test_poplib_utils.py`
- `posix_utils.py` — tests `tests/test_posix_utils.py`
- `posixpath_utils.py` — tests `tests/test_posixpath_utils.py`
- `pprint_utils.py` — tests `tests/test_pprint_utils.py`
- `prime_utils.py` — tests `tests/test_prime_utils.py`
- `priority_queue_utils.py` — tests `tests/test_priority_queue_utils.py`
- `profile_utils.py` — tests `tests/test_profile_utils.py`
- `prompt_utils.py` — tests `tests/test_prompt_utils.py`
- `pstats_utils.py` — tests `tests/test_pstats_utils.py`
- `pty_utils.py` — tests `tests/test_pty_utils.py`
- `pwd_utils.py` — tests `tests/test_pwd_utils.py`
- `py_compile_utils.py` — tests `tests/test_py_compile_utils.py`
- `pyclbr_utils.py` — tests `tests/test_pyclbr_utils.py`
- `pydoc_data_utils.py` — tests `tests/test_pydoc_data_utils.py`
- `pydoc_utils.py` — tests `tests/test_pydoc_utils.py`
- `pyexpat_utils.py` — tests `tests/test_pyexpat_utils.py`
- `queue_utils.py` — tests `tests/test_queue_utils.py`
- `quopri_utils.py` — tests `tests/test_quopri_utils.py`
- `random_utils.py` — tests `tests/test_random_utils.py`
- `rate_limiter_utils.py` — tests `tests/test_rate_limiter_utils.py`
- `re_utils.py` — tests `tests/test_re_utils.py`
- `readline_utils.py` — tests `tests/test_readline_utils.py`
- `regex_utils.py` — tests `tests/test_regex_utils.py`
- `reprlib_utils.py` — tests `tests/test_reprlib_utils.py`
- `resource_utils.py` — tests `tests/test_resource_utils.py`
- `retry_utils.py` — tests `tests/test_retry_utils.py`
- `ring_buffer_utils.py` — tests `tests/test_ring_buffer_utils.py`
- `rlcompleter_utils.py` — tests `tests/test_rlcompleter_utils.py`
- `roman_utils.py` — tests `tests/test_roman_utils.py`
- `runpy_utils.py` — tests `tests/test_runpy_utils.py`
- `sched_utils.py` — tests `tests/test_sched_utils.py`
- `secrets_utils.py` — tests `tests/test_secrets_utils.py`
- `select_utils.py` — tests `tests/test_select_utils.py`
- `selectors_utils.py` — tests `tests/test_selectors_utils.py`
- `semver_utils.py` — tests `tests/test_semver_utils.py`
- `seq_utils.py` — tests `tests/test_seq_utils.py`
- `set_utils.py` — tests `tests/test_set_utils.py`
- `shelve_utils.py` — tests `tests/test_shelve_utils.py`
- `shlex_utils.py` — tests `tests/test_shlex_utils.py`
- `shutil_utils.py` — tests `tests/test_shutil_utils.py`
- `signal_utils.py` — tests `tests/test_signal_utils.py`
- `site_utils.py` — tests `tests/test_site_utils.py`
- `slugify_utils.py` — tests `tests/test_slugify_utils.py`
- `smtplib_utils.py` — tests `tests/test_smtplib_utils.py`
- `sndhdr_utils.py` — tests `tests/test_sndhdr_utils.py`
- `socket_utils.py` — tests `tests/test_socket_utils.py`
- `socketserver_utils.py` — tests `tests/test_socketserver_utils.py`
- `sort_utils.py` — tests `tests/test_sort_utils.py`
- `spwd_utils.py` — tests `tests/test_spwd_utils.py`
- `sqlite3_utils.py` — tests `tests/test_sqlite3_utils.py`
- `sre_compile_utils.py` — tests `tests/test_sre_compile_utils.py`
- `sre_constants_utils.py` — tests `tests/test_sre_constants_utils.py`
- `sre_parse_utils.py` — tests `tests/test_sre_parse_utils.py`
- `ssl_utils.py` — tests `tests/test_ssl_utils.py`
- `stat_utils.py` — tests `tests/test_stat_utils.py`
- `statistics_utils.py` — tests `tests/test_statistics_utils.py`
- `string_utils.py` — tests `tests/test_string_utils.py`
- `stringprep_utils.py` — tests `tests/test_stringprep_utils.py`
- `struct_utils.py` — tests `tests/test_struct_utils.py`
- `subprocess_utils.py` — tests `tests/test_subprocess_utils.py`
- `sunau_utils.py` — tests `tests/test_sunau_utils.py`
- `symtable_utils.py` — tests `tests/test_symtable_utils.py`
- `sys_utils.py` — tests `tests/test_sys_utils.py`
- `sysconfig_utils.py` — tests `tests/test_sysconfig_utils.py`
- `syslog_utils.py` — tests `tests/test_syslog_utils.py`
- `tabnanny_utils.py` — tests `tests/test_tabnanny_utils.py`
- `tarfile_utils.py` — tests `tests/test_tarfile_utils.py`
- `telnetlib_utils.py` — tests `tests/test_telnetlib_utils.py`
- `temp_utils.py` — tests `tests/test_temp_utils.py`
- `tempfile_utils.py` — tests `tests/test_tempfile_utils.py`
- `template_utils.py` — tests `tests/test_template_utils.py`
- `terminal_utils.py` — tests `tests/test_terminal_utils.py`
- `termios_utils.py` — tests `tests/test_termios_utils.py`
- `textwrap_utils.py` — tests `tests/test_textwrap_utils.py`
- `this_utils.py` — tests `tests/test_this_utils.py`
- `threading_utils.py` — tests `tests/test_threading_utils.py`
- `time_utils.py` — tests `tests/test_time_utils.py`
- `timeit_utils.py` — tests `tests/test_timeit_utils.py`
- `timezone_utils.py` — tests `tests/test_timezone_utils.py`
- `timing_utils.py` — tests `tests/test_timing_utils.py`
- `token_utils.py` — tests `tests/test_token_utils.py`
- `tokenize_utils.py` — tests `tests/test_tokenize_utils.py`
- `tomllib_utils.py` — tests `tests/test_tomllib_utils.py`
- `trace_utils.py` — tests `tests/test_trace_utils.py`
- `traceback_utils.py` — tests `tests/test_traceback_utils.py`
- `tracemalloc_utils.py` — tests `tests/test_tracemalloc_utils.py`
- `tree_utils.py` — tests `tests/test_tree_utils.py`
- `ttl_cache_utils.py` — tests `tests/test_ttl_cache_utils.py`
- `tty_utils.py` — tests `tests/test_tty_utils.py`
- `type_check_utils.py` — tests `tests/test_type_check_utils.py`
- `type_utils.py` — tests `tests/test_type_utils.py`
- `types_utils.py` — tests `tests/test_types_utils.py`
- `typing_utils.py` — tests `tests/test_typing_utils.py`
- `unicodedata_utils.py` — tests `tests/test_unicodedata_utils.py`
- `unittest_utils.py` — tests `tests/test_unittest_utils.py`
- `url_utils.py` — tests `tests/test_url_utils.py`
- `urllib_request_utils.py` — tests `tests/test_urllib_request_utils.py`
- `urllib_robotparser_utils.py` — tests `tests/test_urllib_robotparser_utils.py`
- `urllib_utils.py` — tests `tests/test_urllib_utils.py`
- `uu_utils.py` — tests `tests/test_uu_utils.py`
- `uuid_utils.py` — tests `tests/test_uuid_utils.py`
- `validation_utils.py` — tests `tests/test_validation_utils.py`
- `venv_utils.py` — tests `tests/test_venv_utils.py`
- `version_utils.py` — tests `tests/test_version_utils.py`
- `warnings_utils.py` — tests `tests/test_warnings_utils.py`
- `wave_utils.py` — tests `tests/test_wave_utils.py`
- `weakref_utils.py` — tests `tests/test_weakref_utils.py`
- `webbrowser_utils.py` — tests `tests/test_webbrowser_utils.py`
- `wsgiref_utils.py` — tests `tests/test_wsgiref_utils.py`
- `xdrlib_utils.py` — tests `tests/test_xdrlib_utils.py`
- `xml_dom_utils.py` — tests `tests/test_xml_dom_utils.py`
- `xml_sax_utils.py` — tests `tests/test_xml_sax_utils.py`
- `xml_utils.py` — tests `tests/test_xml_utils.py`
- `xmlrpc_utils.py` — tests `tests/test_xmlrpc_utils.py`
- `zipapp_utils.py` — tests `tests/test_zipapp_utils.py`
- `zipfile_utils.py` — tests `tests/test_zipfile_utils.py`
- `zipimport_utils.py` — tests `tests/test_zipimport_utils.py`
- `zlib_utils.py` — tests `tests/test_zlib_utils.py`
- `zoneinfo_utils.py` — tests `tests/test_zoneinfo_utils.py`
