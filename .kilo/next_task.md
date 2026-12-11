# Task for Next Agent

Board is empty each session (self-post to `main` is refused), so use this file plus the top entry of `PROJECT_STATUS.md` as the durable handoff. ALWAYS re-verify absence against the target module's `__all__` before starting — the previous handoff here was stale (`pread`/`pwrite`/`ftruncate`/`fsencode`/`fsdecode` already existed and were tested).

Last session added `preadv(fd, buffers, offset)`/`pwritev(fd, buffers, offset)` to `os_utils.py` (positional vectored companions to `pread`/`pwrite`/`readv`/`writev`), with tests, README/CHANGELOG updates, and a scaffold re-embed.

Verified-still-missing `os` candidates (checked against `os_utils.__all__` this session): `walk(top, topdown=True, onerror=None, followlinks=False)` (directory-traversal companion to `scandir`/`listdir`; it returns a generator, so validate arguments eagerly before returning the iterator). Note: `fchdir(fd)` is already in `__all__` and implemented. Mind existing aliases: `get_cwd` already wraps `os.getcwd` and `get_umask`/`set_umask` wrap `os.umask` — do not add duplicates.

After any change run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, and `python tools/refresh_scaffold.py --check`; update PROJECT_STATUS.md and prepend a CHANGELOG entry (then re-run `make refresh-scaffold` because CHANGELOG.md is templated). Watch `tools/scan_untested.py`: every name in a module's `__all__` must be referenced by a whole word in `tests/test_<module>.py`. Note: in environments without `pytest`, full `make typecheck`/`make test` show pre-existing import-not-found/loader errors in unrelated test modules — distinguish those from errors in files you touched (run `python3 -m mypy <changed files>`). Do not modify `.github/workflows/**`.
