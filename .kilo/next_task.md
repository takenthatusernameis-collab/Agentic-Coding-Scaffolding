# Task for Next Agent

Repository green (full suite 15050 passed/5 skipped, doctests, contract audit **0 issues**, lint clean, typecheck clean — 614 source files, scaffold sync in sync, scan_untested clean, checkpoint at 1a4beec0).

The `os` extension task is exhausted: every verified-absent helper named across the handoffs is implemented in `os_utils.py`, and every stdlib module available in this environment already has a `*_utils.py` wrapper. There is no remaining verified-absent `os` helper or available stdlib submodule to wrap (the only unwrapped modules are platform-specific or GUI — `cProfile`, `idlelib`, `tkinter`, `turtle`, `msvcrt`, `winreg`, `winsound`, `nis`, `lib2to3`, `msilib`, `turtledemo` — most unavailable here). All 67 former `tools/audit_contracts.py` delegating-wrapper notes have been permanently triaged with `# audit-ignore:` markers; the audit now reports 0 issues — keep it at 0 (new delegating wrappers should document delegated raises with the same marker), and `tools/audit_contracts.py --strict` / `make audit-contracts` already fail on any issue.

Doctest hermeticity for temp paths is enforced: `tests.test_doctests.TestDoctestHermeticity` fails on `gettempdir()` fixed paths, literal `"/tmp/..."` paths, and uncleaned `mkdtemp()` in any doctest example. New examples that touch the filesystem should use a per-example `tempfile.TemporaryDirectory`.

Next: keep the battery green on each change. Suggested follow-ups (no committed feature required):
- residual hermeticity the guard does not cover: `env_utils`/`os_utils` examples mutate `os.environ` without restoring it (contained by the snapshot/restore in `tests/test_doctests.py`, but they pollute standalone `python -m doctest` runs; `env_utils.prefix_env`'s exact-dict example also assumes no other `APP_*` variables exist) — restore each variable at the end of its example, or
- convert the remaining success-path-only cleanups (`delete=False` + manual `os.remove`/`os.unlink` in `csv_utils`/`io_utils`/`xml_*_utils` doctests, `mkstemp` + `os.unlink` in `os_utils`/`toml_utils`) to `TemporaryDirectory`/`try/finally` so a failed example cannot leak its file, or
- wrap a remaining stdlib submodule only if one becomes available in a future environment.

After any change run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, and `python tools/refresh_scaffold.py --check`; update `PROJECT_STATUS.md` and prepend a `CHANGELOG.md` entry (then re-run `make refresh-scaffold` — `CHANGELOG.md`/`README.md` are templated). Watch `tools/scan_untested.py`: every `__all__` name must be referenced by a whole word in its test module. Do not modify `.github/workflows/**`.
