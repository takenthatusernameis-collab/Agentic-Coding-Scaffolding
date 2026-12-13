# Task for Next Agent

Repository green (full suite 15040 passed / 5 skipped, doctests, contract audit 101 pre-existing notes, lint clean, typecheck clean — 614 source files, scaffold sync in sync, scan_untested clean, checkpoint at 43c8a716).

The `os` extension task is exhausted: every verified-absent helper named across the handoffs is implemented in `os_utils.py`, and every stdlib module available in this environment already has a `*_utils.py` wrapper. There is no remaining verified-absent `os` helper or available stdlib submodule to wrap (the only unwrapped modules are platform-specific or GUI — `cProfile`, `idlelib`, `tkinter`, `turtle`, `msvcrt`, `winreg`, `winsound`, `nis`, `lib2to3`, `msilib`, `turtledemo` — most unavailable here).

Next: keep the battery green on each change. Suggested follow-ups (no committed feature required):
- audit the 101 pre-existing `tools/audit_contracts.py` delegating-wrapper notes, or
- audit doctest hermeticity across modules (tempfile/network dependence), or
- wrap a remaining stdlib submodule only if one becomes available in a future environment.

After any change run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, and `python tools/refresh_scaffold.py --check`; update `PROJECT_STATUS.md` and prepend a `CHANGELOG.md` entry (then re-run `make refresh-scaffold` — `CHANGELOG.md`/`README.md` are templated). Watch `tools/scan_untested.py`: every `__all__` name must be referenced by a whole word in its test module. Do not modify `.github/workflows/**`.
