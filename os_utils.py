"""Operating system utility functions.

This module provides helpers for inspecting the operating system and
environment using only the Python standard library.
"""

from __future__ import annotations

import os
import platform
import shutil
from typing import Any, Dict, Optional

__all__: list[str] = [
    "expand_path",
    "find_executable",
    "get_cpu_count",
    "get_cwd",
    "get_disk_usage",
    "get_env_var",
    "get_gid",
    "get_pid",
    "get_platform_info",
    "get_ppid",
    "get_terminal_size",
    "get_uid",
    "get_user_home",
    "get_username",
    "get_umask",
    "fspath",
    "is_executable",
    "is_linux",
    "is_macos",
    "is_windows",
    "set_env_var",
    "set_umask",
    "strerror",
    "unset_env_var",
    "urandom",
]


def get_platform_info() -> Dict[str, Any]:
    """Return a dictionary describing the current platform.

    Returns:
        Dictionary with keys ``system``, ``release``, ``version``,
        ``machine``, ``processor``, ``python_version``, and
        ``python_implementation``.
    """
    return {
        "system": platform.system(),
        "release": platform.release(),
        "version": platform.version(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "python_version": platform.python_version(),
        "python_implementation": platform.python_implementation(),
    }


def get_cpu_count() -> int:
    """Return the number of CPUs available on the system.

    Returns:
        The number of CPUs, or ``1`` if it cannot be determined.
    """
    count = os.cpu_count()
    return count if count is not None else 1


def get_disk_usage(path: str = "/") -> Dict[str, int]:
    """Return disk usage statistics for ``path``.

    Args:
        path: Filesystem path to query (default: ``"/"``).

    Returns:
        Dictionary with keys ``total``, ``used``, ``free``, and ``percent``.

    Raises:
        TypeError: If ``path`` is not a string.
        FileNotFoundError: If ``path`` does not exist.
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    if not os.path.exists(path):
        raise FileNotFoundError(f"Path does not exist: {path}")
    usage = shutil.disk_usage(path)
    total = usage.total
    used = usage.used
    free = usage.free
    percent = int(round((used / total) * 100)) if total else 0
    return {
        "total": total,
        "used": used,
        "free": free,
        "percent": percent,
    }


def get_terminal_size(fallback: Optional[tuple[int, int]] = None) -> Dict[str, int]:
    """Return the terminal size as a ``{"columns", "lines"}`` dictionary.

    Args:
        fallback: A ``(columns, lines)`` pair used when the terminal size
            cannot be determined. Defaults to ``(80, 24)``.

    Returns:
        Dictionary with integer keys ``columns`` and ``lines``, both positive.

    Raises:
        TypeError: If ``fallback`` is not a ``(int, int)`` pair.

    Examples:
        >>> size = get_terminal_size()
        >>> isinstance(size["columns"], int) and isinstance(size["lines"], int)
        True
        >>> size["columns"] > 0 and size["lines"] > 0
        True
        >>> get_terminal_size((100, 40))["columns"]
        100
    """
    if fallback is None:
        fallback = (80, 24)
    if (not isinstance(fallback, tuple) or len(fallback) != 2
            or not isinstance(fallback[0], int) or isinstance(fallback[0], bool)
            or not isinstance(fallback[1], int) or isinstance(fallback[1], bool)):
        raise TypeError("fallback must be an (int, int) pair")
    size = shutil.get_terminal_size(fallback=fallback)
    return {"columns": int(size.columns), "lines": int(size.lines)}


def get_user_home() -> str:
    """Return the current user's home directory."""
    return os.path.expanduser("~")


def get_username() -> str:
    """Return the current user's login name."""
    try:
        return os.getlogin()
    except OSError:
        return os.environ.get("USER", os.environ.get("USERNAME", ""))


def find_executable(name: str) -> Optional[str]:
    """Return the full path to an executable named ``name`` on ``PATH``.

    Args:
        name: Name of the executable to locate.

    Returns:
        The full path to the executable, or ``None`` if not found.

    Raises:
        TypeError: If ``name`` is not a string.
    """
    if not isinstance(name, str):
        raise TypeError("name must be a string")
    return shutil.which(name)


def expand_path(path: str) -> str:
    """Expand ``~`` and environment variables in ``path`` and make it absolute.

    Args:
        path: Path to expand.

    Returns:
        The expanded, absolute path.

    Raises:
        TypeError: If ``path`` is not a string.
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    expanded = os.path.expanduser(path)
    expanded = os.path.expandvars(expanded)
    return os.path.abspath(expanded)


def is_executable(path: str) -> bool:
    """Return ``True`` if ``path`` exists and is executable.

    Args:
        path: Path to check.

    Returns:
        ``True`` if the path exists and is executable, ``False`` otherwise.

    Raises:
        TypeError: If ``path`` is not a string.
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    return os.path.isfile(path) and os.access(path, os.X_OK)


def is_windows() -> bool:
    """Return ``True`` if the operating system is Windows.

    Returns:
        ``True`` on Windows, ``False`` otherwise.

    Examples:
        >>> isinstance(is_windows(), bool)
        True
    """
    return os.name == "nt"


def is_linux() -> bool:
    """Return ``True`` if the operating system is Linux.

    Returns:
        ``True`` on Linux, ``False`` otherwise.

    Examples:
        >>> isinstance(is_linux(), bool)
        True
    """
    return platform.system() == "Linux"


def is_macos() -> bool:
    """Return ``True`` if the operating system is macOS.

    Returns:
        ``True`` on macOS, ``False`` otherwise.

    Examples:
        >>> isinstance(is_macos(), bool)
        True
    """
    return platform.system() == "Darwin"


def get_cwd() -> str:
    """Return the current working directory as an absolute path.

    Returns:
        The absolute path of the current working directory.

    Examples:
        >>> import os
        >>> get_cwd() == os.path.abspath(os.getcwd())
        True
    """
    return os.path.abspath(os.getcwd())


def get_pid() -> int:
    """Return the current process ID.

    Returns:
        The process ID of the calling process.

    Examples:
        >>> import os
        >>> get_pid() == os.getpid()
        True
    """
    return os.getpid()


def get_ppid() -> int:
    """Return the parent process ID.

    Returns:
        The process ID of the parent process.

    Examples:
        >>> import os
        >>> get_ppid() == os.getppid()
        True
    """
    return os.getppid()


def get_uid() -> int:
    """Return the effective user ID of the current process.

    On Unix this corresponds to :func:`os.geteuid`; on Windows the concept
    of a user ID does not exist and this function raises
    :class:`NotImplementedError`.

    Returns:
        The effective user ID.

    Raises:
        NotImplementedError: If the platform does not support user IDs.

    Examples:
        >>> import os
        >>> import sys
        >>> if sys.platform != "win32":
        ...     get_uid() == os.geteuid()
        True
    """
    if not hasattr(os, "geteuid"):
        raise NotImplementedError("get_uid is not available on this platform")
    return os.geteuid()


def get_gid() -> int:
    """Return the effective group ID of the current process.

    On Unix this corresponds to :func:`os.getegid`; on Windows the concept
    of a group ID does not exist and this function raises
    :class:`NotImplementedError`.

    Returns:
        The effective group ID.

    Raises:
        NotImplementedError: If the platform does not support group IDs.

    Examples:
        >>> import os
        >>> import sys
        >>> if sys.platform != "win32":
        ...     get_gid() == os.getegid()
        True
    """
    if not hasattr(os, "getegid"):
        raise NotImplementedError("get_gid is not available on this platform")
    return os.getegid()


def get_env_var(name: str, default: Optional[str] = None) -> Optional[str]:
    """Return the value of an environment variable, or a default.

    Args:
        name: Name of the environment variable.
        default: Value to return if the variable is not set (default: ``None``).

    Returns:
        The environment variable's value, or ``default`` if not set.

    Raises:
        TypeError: If ``name`` is not a string.

    Examples:
        >>> import os
        >>> os.environ["TEST_OS_UTILS_VAR"] = "hello"
        >>> get_env_var("TEST_OS_UTILS_VAR")
        'hello'
        >>> get_env_var("NONEXISTENT_OS_UTILS_VAR", "default")
        'default'
        >>> del os.environ["TEST_OS_UTILS_VAR"]
    """
    if not isinstance(name, str):
        raise TypeError("name must be a string")
    return os.environ.get(name, default)


def set_env_var(name: str, value: str) -> None:
    """Set an environment variable.

    Args:
        name: Name of the environment variable.
        value: Value to set.

    Raises:
        TypeError: If ``name`` or ``value`` is not a string.

    Examples:
        >>> set_env_var("TEST_OS_UTILS_SET", "value")
        >>> get_env_var("TEST_OS_UTILS_SET")
        'value'
        >>> del os.environ["TEST_OS_UTILS_SET"]
    """
    if not isinstance(name, str):
        raise TypeError("name must be a string")
    if not isinstance(value, str):
        raise TypeError("value must be a string")
    os.environ[name] = value


def unset_env_var(name: str) -> None:
    """Unset an environment variable if it exists.

    Args:
        name: Name of the environment variable to unset.

    Raises:
        TypeError: If ``name`` is not a string.

    Examples:
        >>> os.environ["TEST_OS_UTILS_UNSET"] = "value"
        >>> unset_env_var("TEST_OS_UTILS_UNSET")
        >>> get_env_var("TEST_OS_UTILS_UNSET") is None
        True
    """
    if not isinstance(name, str):
        raise TypeError("name must be a string")
    os.environ.pop(name, None)


def get_umask() -> int:
    """Return the current file creation mask (umask).

    Delegates to :func:`os.umask` with ``0`` to read the current mask without
    changing it, then restores it.

    Returns:
        The current umask as an integer (e.g. ``0o022``).

    Examples:
        >>> mask = get_umask()
        >>> isinstance(mask, int)
        True
        >>> 0 <= mask <= 0o777
        True
    """
    current = os.umask(0)
    os.umask(current)
    return current


def set_umask(mask: int) -> int:
    """Set the file creation mask (umask) and return the previous value.

    Args:
        mask: The new umask value. Must be an integer between 0 and 0o777.

    Returns:
        The previous umask value.

    Raises:
        TypeError: If ``mask`` is not an integer.
        ValueError: If ``mask`` is negative or greater than 0o777.

    Examples:
        >>> previous = set_umask(0o022)
        >>> isinstance(previous, int)
        True
        >>> set_umask(previous)  # restore
        18
    """
    if not isinstance(mask, int) or isinstance(mask, bool):
        raise TypeError("mask must be an integer")
    if mask < 0 or mask > 0o777:
        raise ValueError("mask must be between 0 and 0o777")
    return os.umask(mask)


def urandom(n: int) -> bytes:
    """Return *n* random bytes suitable for cryptographic use.

    Delegates to :func:`os.urandom`.

    Args:
        n: Number of bytes to generate. Must be a non-negative integer.

    Returns:
        A bytes object of length *n* containing random bytes.

    Raises:
        TypeError: If ``n`` is not an integer.
        ValueError: If ``n`` is negative.

    Examples:
        >>> data = urandom(16)
        >>> isinstance(data, bytes)
        True
        >>> len(data)
        16
        >>> urandom(0)
        b''
    """
    if not isinstance(n, int) or isinstance(n, bool):
        raise TypeError("n must be an integer")
    if n < 0:
        raise ValueError("n must be non-negative")
    return os.urandom(n)


def strerror(errno: int) -> str:
    """Return the error message corresponding to *errno*.

    Delegates to :func:`os.strerror`.

    Args:
        errno: An errno value (e.g. ``2`` for ENOENT).

    Returns:
        The corresponding error message string.

    Raises:
        TypeError: If ``errno`` is not an integer.
        ValueError: If ``errno`` is not a known error number.

    Examples:
        >>> msg = strerror(2)
        >>> isinstance(msg, str)
        True
        >>> "No such file" in msg or "no such file" in msg.lower()
        True
    """
    if not isinstance(errno, int) or isinstance(errno, bool):
        raise TypeError("errno must be an integer")
    return os.strerror(errno)


def fspath(path: str | os.PathLike[str]) -> str:
    """Return the filesystem representation of *path*.

    Delegates to :func:`os.fspath`. Accepts a string or an object implementing
    the ``__fspath__`` protocol (e.g. :class:`pathlib.Path`) and returns a
    string suitable for use with filesystem APIs.

    Args:
        path: A path-like object (str or os.PathLike).

    Returns:
        The filesystem path as a string.

    Raises:
        TypeError: If ``path`` is not a string or path-like object.

    Examples:
        >>> from pathlib import Path
        >>> fspath("/tmp")
        '/tmp'
        >>> fspath(Path("/tmp"))
        '/tmp'
    """
    return os.fspath(path)


if __name__ == "__main__":
    import json

    print(json.dumps(get_platform_info(), indent=2))
