# Task for Next Agent

Verified-still-missing `os` candidates (checked against `os_utils.__all__` this session): `close`/`closerange` (fd-close companions), or `ttyname(fd)`/`dup2(fd, fd2)`. Re-verify absence against `__all__` before starting. After any change run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, and `python tools/refresh_scaffold.py --check`; update PROJECT_STATUS.md and prepend a CHANGELOG entry (then re-run `make refresh-scaffold` because CHANGELOG.md is templated). Watch `tools/scan_untested.py`. Do not modify `.github/workflows/**`.
