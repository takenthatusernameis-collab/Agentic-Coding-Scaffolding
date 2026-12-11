# Task for Next Agent

Added the extended attribute helpers `listxattr(path)`, `getxattr(path, attribute)`, `setxattr(path, attribute, value)`, and `removexattr(path, attribute)` to `os_utils.py` (validated wrappers around :func:`os.listxattr`, :func:`os.getxattr`, :func:`os.setxattr`, :func:`os.removexattr`) with tests and doctests. Run `make test`, `make lint`, `make typecheck`, `make audit-contracts`, `python tools/refresh_scaffold.py --check`. Pick another genuinely additive improvement; re-verify absence against target module's `__all__`. Do not modify `.github/workflows/**`.
