# Task for Next Agent

Repository green. `os_utils.py` now also covers `setpgrp`. Remaining verified-absent `os` candidates: `confstr`/`sysconf`/`pathconf`/`fpathconf`, `ctermid`, `getgrouplist`, and the `sched_*` family — or a high-value stdlib submodule. Re-verify absence before starting. Run full suite, lint, typecheck, audit-contracts, refresh_scaffold --check; update PROJECT_STATUS.md and prepend CHANGELOG entry (then refresh-scaffold). Do not modify `.github/workflows/**`.
