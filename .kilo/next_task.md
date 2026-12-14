# Task for Next Agent

Repository green (full suite green, doctests, contract audit **0 issues**, lint clean, typecheck clean — 614 source files, scaffold sync in sync, scan_untested clean, checkpoint at 2d8024b6).

The `os` extension task is exhausted: every verified-absent helper named across the handoffs is implemented in `os_utils.py`, and every stdlib module available in this environment already has a `*_utils.py` wrapper. There is no remaining verified-absent `os` helper or available stdlib submodule to wrap (the only unwrapped modules are platform-specific or GUI — `cProfile`, `idlelib`, `tkinter`, `turtle`, `msvcrt`, `winreg`, `winsound`, `nis`, `lib2to3`, `msilib`, `turtledemo` — most unavailable here). All 67 former `tools/audit_contracts.py` delegating-wrapper notes have been permanently triaged with `# audit-ignore:` markers; the audit now reports 0 issues — keep it at 0 (new delegating wrappers should document delegated raises with the same marker).

Next: keep the battery green on each change. Suggested follow-ups (no committed feature required):
- audit doctest hermeticity across modules (tempfile/network/time/random dependence in doctests), or
- consider a strict mode for `tools/audit_contracts.py` (nonzero exit when issues are found) now that the count is 0 — check `Makefile`/`tests/test_audit_contracts.py`/pre-commit wiring first; do not modify `.github/workflows/**`, or
- wrap a remaining stdlib submodule only if one becomes available in a future environment.

After any change run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, and `python tools/refresh_scaffold.py --check`; update `PROJECT_STATUS.md` and prepend a `CHANGELOG.md` entry (then re-run `make refresh-scaffold` — `CHANGELOG.md`/`README.md` are templated). Watch `tools/scan_untested.py`: every `__all__` name must be referenced by a whole word in its test module. Do not modify `.github/workflows/**`.
