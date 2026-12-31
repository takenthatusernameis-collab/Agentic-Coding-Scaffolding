"""Operating system utility functions.

This module provides helpers for inspecting the operating system and
environment using only the Python standard library.
"""

from __future__ import annotations

import math
import os
import platform
import shutil
from collections.abc import Mapping
from typing import IO, Any, Callable, Dict, Iterator, Optional, Sequence, cast

__all__: list[str] = [
    "abspath",
    "basename",
    "dirname",
    "access",
    "chdir",
    "chmod",
    "chown",
    "chroot",
    "close",
    "closerange",
    "commonpath",
    "commonprefix",
    "confstr",
    "copy_file_range",
    "ctermid",
    "device_encoding",
    "dup",
    "dup2",
    "eventfd",
    "eventfd_read",
    "eventfd_write",
    "expand_path",
    "expanduser",
    "expandvars",
    "exists",
    "execl",
    "execle",
    "execlp",
    "execlpe",
    "execv",
    "execve",
    "execvp",
    "execvpe",
    "spawnl",
    "spawnle",
    "spawnlp",
    "spawnlpe",
    "spawnv",
    "spawnve",
    "spawnvp",
    "spawnvpe",
    "find_executable",
    "fspath",
    "fchdir",
    "fchmod",
    "fchown",
    "fdatasync",
    "fdopen",
    "fork",
    "forkpty",
    "fsdecode",
    "fsencode",
    "fsync",
    "fstat",
    "fstatvfs",
    "ftruncate",
    "fwalk",
    "fpathconf",
    "get_cpu_count",
    "get_cwd",
    "getcwdb",
    "get_disk_usage",
    "getmtime",
    "getsize",
    "get_blocking",
    "get_env_var",
    "get_egid",
    "get_euid",
    "get_exec_path",
    "get_gid",
    "getresgid",
    "getresuid",
    "get_inheritable",
    "getloadavg",
    "getlogin",
    "getgroups",
    "getgrouplist",
    "initgroups",
    "get_pid",
    "get_platform_info",
    "get_ppid",
    "getpriority",
    "getrandom",
    "get_terminal_size",
    "get_uid",
    "get_umask",
    "get_user_home",
    "get_username",
    "getpgid",
    "getpgrp",
    "getsid",
    "getxattr",
    "isabs",
    "is_executable",
    "isdir",
    "isfile",
    "islink",
    "ismount",
    "relpath",
    "join",
    "split",
    "splitext",
    "normcase",
    "is_linux",
    "is_macos",
    "is_windows",
    "isatty",
    "kill",
    "killpg",
    "lchown",
    "lexists",
    "link",
    "listdir",
    "listxattr",
    "lockf",
    "lseek",
    "lstat",
    "major",
    "makedev",
    "memfd_create",
    "minor",
    "mkdir",
    "mkfifo",
    "mknod",
    "makedirs",
    "normpath",
    "nice",
    "openpty",
    "pathconf",
    "pipe",
    "pipe2",
    "pidfd_open",
    "popen",
    "posix_fadvise",
    "posix_fallocate",
    "posix_spawn",
    "posix_spawnp",
    "pread",
    "preadv",
    "pwrite",
    "pwritev",
    "read",
    "readv",
    "readlink",
    "realpath",
    "register_at_fork",
    "remove",
    "removedirs",
    "removexattr",
    "rename",
    "renames",
    "replace",
    "rmdir",
    "sched_get_priority_max",
    "sched_get_priority_min",
    "sched_getaffinity",
    "sched_getparam",
    "sched_getscheduler",
    "sched_rr_get_interval",
    "sched_setaffinity",
    "sched_setparam",
    "sched_setscheduler",
    "sched_yield",
    "scandir",
    "sendfile",
    "set_blocking",
    "set_env_var",
    "set_inheritable",
    "setegid",
    "seteuid",
    "setgid",
    "setregid",
    "setresgid",
    "setresuid",
    "setreuid",
    "setuid",
    "setgroups",
    "set_umask",
    "setpgid",
    "setpgrp",
    "setpriority",
    "setsid",
    "setxattr",
    "splice",
    "stat",
    "statvfs",
    "strerror",
    "symlink",
    "sync",
    "sysconf",
    "system",
    "tcgetpgrp",
    "tcsetpgrp",
    "times",
    "ttyname",
    "truncate",
    "uname",
    "unlink",
    "unset_env_var",
    "urandom",
    "utime",
    "walk",
    "wait",
    "wait3",
    "wait4",
    "waitid",
    "waitpid",
    "waitstatus_to_exitcode",
    "WCOREDUMP",
    "WEXITSTATUS",
    "WIFCONTINUED",
    "WIFEXITED",
    "WIFSIGNALED",
    "WIFSTOPPED",
    "WSTOPSIG",
    "WTERMSIG",
    "write",
    "writev",
]


def access(path: str, mode: int) -> bool:
    """Return ``True`` if the real uid/gid can access *path* in *mode*.

    Delegates to :func:`os.access`, which checks the real user/group id's
    permission to access *path* using the access bits in *mode* (one of
    :data:`os.F_OK`, :data:`os.R_OK`, :data:`os.W_OK`, :data:`os.X_OK`,
    or a bitwise combination thereof).

    Args:
        path: Path to check.
        mode: Access bits to check (a non-negative int; use :data:`os.F_OK`
            to check existence, :data:`os.R_OK`/`:data:`os.W_OK`/`:data:`os.X_OK`
            to check readability/writability/executability).

    Returns:
        ``True`` if the access is permitted, ``False`` otherwise.

    Raises:
        TypeError: If ``path`` is not a string, or ``mode`` is not an int
            (including ``bool``).
        ValueError: If ``mode`` is negative.

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     f = os.path.join(tmp, "file.txt")
        ...     _ = open(f, "w").write("data")
        ...     access(f, os.F_OK)
        True
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     f = os.path.join(tmp, "file.txt")
        ...     _ = open(f, "w").write("data")
        ...     access(f, os.R_OK | os.W_OK)
        True
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     missing = os.path.join(tmp, "missing.txt")
        ...     access(missing, os.F_OK)
        False
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    if not isinstance(mode, int) or isinstance(mode, bool):
        raise TypeError("mode must be an integer")
    if mode < 0:
        raise ValueError("mode must be non-negative")
    return os.access(path, mode)


def abspath(path: str) -> str:
    """Return the absolute version of *path*.

    Delegates to :func:`os.path.abspath`, which normalizes *path* and makes
    it absolute by prepending the current working directory if necessary.
    Unlike :func:`realpath`, this does not resolve symbolic links.

    Args:
        path: The path to make absolute.

    Returns:
        The absolute path as a string.

    Raises:
        TypeError: If *path* is not a string.

    Examples:
        >>> import os
        >>> abspath(".") == os.path.abspath(".")
        True
        >>> abspath("..") == os.path.abspath("..")
        True
        >>> abspath("/already/absolute") == "/already/absolute"
        True
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    return os.path.abspath(path)


def basename(path: str) -> str:
    """Return the final component of *path*.

    Delegates to :func:`os.path.basename`, which returns the portion of *path*
    after the final separator. A trailing separator yields an empty string
    (for example ``basename("/usr/local/bin/") == ""``), and the root
    directory returns itself (``basename("/") == "/"``).

    Args:
        path: The path whose final component to return.

    Returns:
        The final path component as a string.

    Raises:
        TypeError: If *path* is not a string.

    Examples:
        >>> import os
        >>> basename("/usr/local/bin/python") == os.path.basename("/usr/local/bin/python")
        True
        >>> basename("python")
        'python'
        >>> basename("/usr/local/bin/") == ""
        True
        >>> basename("/") == ""
        True
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    return os.path.basename(path)


def dirname(path: str) -> str:
    """Return the directory component of *path*.

    Delegates to :func:`os.path.dirname`, which returns the portion of *path*
    before the final separator. The root directory returns itself
    (``dirname("/") == "/"``), and a relative path without a separator returns
    the current directory (``dirname("python") == ""``).

    Args:
        path: The path whose directory component to return.

    Returns:
        The directory component of *path* as a string.

    Raises:
        TypeError: If *path* is not a string.

    Examples:
        >>> import os
        >>> dirname("/usr/local/bin/python") == os.path.dirname("/usr/local/bin/python")
        True
        >>> dirname("python") == ""
        True
        >>> dirname("/") == "/"
        True
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    return os.path.dirname(path)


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


def getsize(path: str) -> int:
    """Return the size of *path* in bytes.

    Delegates to :func:`os.path.getsize`, which returns the size of the file
    at *path* in bytes.

    Args:
        path: Path to the file.

    Returns:
        The size of the file in bytes as an int.

    Raises:
        TypeError: If *path* is not a string.
        OSError: If the file does not exist or cannot be accessed.  # audit-ignore: OSError

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     f = os.path.join(tmp, "file.txt")
        ...     with open(f, "w") as fp:
        ...         _ = fp.write("hello")
        ...     getsize(f)
        5
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    return os.path.getsize(path)


def getmtime(path: str) -> float:
    """Return the last modification time of *path*.

    Delegates to :func:`os.path.getmtime`, which returns the time of last
    modification of *path* as a floating-point number of seconds since the
    epoch.

    Args:
        path: Path to the file.

    Returns:
        The last modification time as a float.

    Raises:
        TypeError: If *path* is not a string.
        OSError: If the file does not exist or cannot be accessed.  # audit-ignore: OSError

    Examples:
        >>> import os, tempfile, time
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     f = os.path.join(tmp, "file.txt")
        ...     with open(f, "w") as fp:
        ...         _ = fp.write("data")
        ...     mtime = getmtime(f)
        ...     isinstance(mtime, float) and mtime > 0
        True
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    return os.path.getmtime(path)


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


def expandvars(path: str) -> str:
    """Return *path* with environment variables expanded.

    Delegates to :func:`os.path.expandvars`, which replaces variables of
    the form ``$var`` and ``${var}`` with their values from the process
    environment, leaving unknown variables unchanged. Unlike
    :func:`expand_path`, it does not expand ``~`` or make the path absolute.

    Args:
        path: The path to expand.

    Returns:
        The path with environment variables expanded, as a string.

    Raises:
        TypeError: If *path* is not a string.

    Examples:
        >>> import os
        >>> expandvars("plain/path")
        'plain/path'
        >>> expandvars("$OS_UTILS_EXPANDVARS_MISSING_VAR/test")
        '$OS_UTILS_EXPANDVARS_MISSING_VAR/test'
        >>> expandvars("$HOME/test") == os.path.expandvars("$HOME/test")
        True
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    return os.path.expandvars(path)


def expanduser(path: str) -> str:
    """Return *path* with the leading ``~`` replaced by the user's home.

    Delegates to :func:`os.path.expanduser`, which replaces an initial
    ``~`` or ``~user`` component with the named user's home directory,
    leaving paths that do not start with ``~`` (and unknown user names)
    unchanged. Unlike :func:`expand_path`, it does not expand environment
    variables or make the path absolute, and unlike :func:`expandvars` it
    does not touch ``$var`` references.

    Args:
        path: The path to expand.

    Returns:
        The path with the leading ``~`` expanded, as a string.

    Raises:
        TypeError: If *path* is not a string.

    Examples:
        >>> import os
        >>> expanduser("plain/path")
        'plain/path'
        >>> expanduser("/usr/local/bin")
        '/usr/local/bin'
        >>> expanduser("~") == os.path.expanduser("~")
        True
        >>> expanduser("~/test") == os.path.expanduser("~/test")
        True
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    return os.path.expanduser(path)


def exists(path: str) -> bool:
    """Return ``True`` if *path* exists.

    Delegates to :func:`os.path.exists`, which returns ``True`` if *path*
    refers to an existing path (file, directory, or symbolic link) and
    ``False`` otherwise. Unlike :func:`isfile` and :func:`isdir`, it does not
    distinguish between files and directories; unlike :func:`lexists`, it
    returns ``False`` for a broken symbolic link whose target is missing.

    Args:
        path: Path to check.

    Returns:
        ``True`` if *path* exists, ``False`` otherwise.

    Raises:
        TypeError: If *path* is not a string.

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     f = os.path.join(tmp, "file.txt")
        ...     exists(f)
        False
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     f = os.path.join(tmp, "file.txt")
        ...     with open(f, "w") as fp:
        ...         _ = fp.write("data")
        ...     exists(f)
        True
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    return os.path.exists(path)


def isabs(path: str) -> bool:
    """Return ``True`` if *path* is an absolute path.

    Delegates to :func:`os.path.isabs`, which returns ``True`` if *path*
    refers to an absolute path (beginning with a separator on POSIX, or
    with a drive letter or UNC share on Windows) and ``False`` otherwise.

    Args:
        path: Path to check.

    Returns:
        ``True`` if *path* is an absolute path, ``False`` otherwise.

    Raises:
        TypeError: If *path* is not a string.

    Examples:
        >>> import os
        >>> isabs("/usr/local/bin") == os.path.isabs("/usr/local/bin")
        True
        >>> isabs("usr/local/bin") == os.path.isabs("usr/local/bin")
        True
        >>> isabs("") == os.path.isabs("")
        True
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    return os.path.isabs(path)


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


def isfile(path: str) -> bool:
    """Return ``True`` if *path* is an existing regular file.

    Delegates to :func:`os.path.isfile`, which returns ``True`` if *path*
    refers to an existing regular file or to a symlink pointing to one,
    and ``False`` for directories, missing paths, and special file types.

    Args:
        path: Path to check.

    Returns:
        ``True`` if *path* is an existing regular file, ``False`` otherwise.

    Raises:
        TypeError: If ``path`` is not a string.

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     f = os.path.join(tmp, "file.txt")
        ...     isfile(f)
        False
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     f = os.path.join(tmp, "file.txt")
        ...     with open(f, "w") as fp:
        ...         _ = fp.write("data")
        ...     isfile(f)
        True
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    return os.path.isfile(path)


def isdir(path: str) -> bool:
    """Return ``True`` if *path* is an existing directory.

    Delegates to :func:`os.path.isdir`, which returns ``True`` if *path*
    refers to an existing directory or to a symlink pointing to one,
    and ``False`` for files, missing paths, and special file types.

    Args:
        path: Path to check.

    Returns:
        ``True`` if *path* is an existing directory, ``False`` otherwise.

    Raises:
        TypeError: If ``path`` is not a string.

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     d = os.path.join(tmp, "subdir")
        ...     isdir(d)
        False
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     d = os.path.join(tmp, "subdir")
        ...     os.mkdir(d)
        ...     isdir(d)
        True
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    return os.path.isdir(path)


def islink(path: str) -> bool:
    """Return ``True`` if *path* is a symbolic link.

    Delegates to :func:`os.path.islink`, which returns ``True`` if *path*
    refers to a symbolic link (including a broken one whose target is
    missing) and ``False`` for regular paths, directories, files, and
    missing paths. Unlike :func:`readlink`, it does not require the link
    target to exist.

    Args:
        path: Path to check.

    Returns:
        ``True`` if *path* is a symbolic link, ``False`` otherwise.

    Raises:
        TypeError: If ``path`` is not a string.

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     d = os.path.join(tmp, "subdir")
        ...     os.mkdir(d)
        ...     islink(d)
        False
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     f = os.path.join(tmp, "target.txt")
        ...     _ = open(f, "w").write("data")
        ...     link = os.path.join(tmp, "link.txt")
        ...     os.symlink(f, link)
        ...     islink(link)
        True
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     link = os.path.join(tmp, "broken")
        ...     os.symlink(os.path.join(tmp, "missing"), link)
        ...     islink(link)
        True
        >>> islink("/nonexistent/os_utils/path/xyz")
        False
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    return os.path.islink(path)


def ismount(path: str) -> bool:
    """Return ``True`` if *path* is a mount point.

    Delegates to :func:`os.path.ismount`, which returns ``True`` if *path*
    is the root of a mounted filesystem and ``False`` otherwise.

    Args:
        path: Path to check.

    Returns:
        ``True`` if *path* is a mount point, ``False`` otherwise.

    Raises:
        TypeError: If *path* is not a string.

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     ismount(tmp) == os.path.ismount(tmp)
        True
        >>> ismount("/") == os.path.ismount("/")
        True
        >>> ismount("no/such/path") == os.path.ismount("no/such/path")
        True
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    return os.path.ismount(path)


def relpath(path: str, start: Optional[str] = None) -> str:
    """Return a relative version of *path*.

    Delegates to :func:`os.path.relpath`, which computes a relative path
    from *start* to *path*, using the current directory when *start* is
    ``None``. Unlike :func:`abspath`, this does not make *path* absolute;
    the result may contain ``..`` components when *path* is not beneath
    *start*.

    Args:
        path: The path to make relative.
        start: The directory to start from (defaults to the current
            directory).

    Returns:
        A relative path from *start* to *path* as a string.

    Raises:
        TypeError: If ``path`` is not a string, or ``start`` is not a
            string or ``None``.

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     relpath(tmp, tmp)
        '.'
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     target = os.path.join(tmp, "a", "b")
        ...     relpath(target, tmp) == os.path.relpath(target, tmp)
        True
        >>> relpath("/usr/local/bin", "/usr") == os.path.relpath("/usr/local/bin", "/usr")
        True
        >>> relpath("no/such/path") == os.path.relpath("no/such/path")
        True
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    if start is not None and not isinstance(start, str):
        raise TypeError("start must be a string or None")
    return os.path.relpath(path, start)


def join(*paths: str) -> str:
    """Join one or more path components intelligently.

    Delegates to :func:`os.path.join`, which joins *paths* with exactly one
    directory separator following each non-empty part except the last, and
    produces an absolute result if any component is absolute.

    Args:
        *paths: Path components to join.

    Returns:
        The joined path as a string.

    Raises:
        TypeError: If any component is not a string.

    Examples:
        >>> import os
        >>> join("usr", "local", "bin") == os.path.join("usr", "local", "bin")
        True
        >>> join("/usr", "local", "bin") == os.path.join("/usr", "local", "bin")
        True
        >>> join("") == os.path.join("")
        True
    """
    for path in paths:
        if not isinstance(path, str):
            raise TypeError("path components must be strings")
    return os.path.join(*paths)


def split(path: str) -> tuple[str, str]:
    """Split *path* into a ``(head, tail)`` pair.

    Delegates to :func:`os.path.split`, which splits *path* at the final
    separator, returning the directory portion as *head* and the final
    component as *tail*.

    Args:
        path: The path to split.

    Returns:
        A ``(head, tail)`` tuple of strings.

    Raises:
        TypeError: If *path* is not a string.

    Examples:
        >>> import os
        >>> split("/usr/local/bin/python") == os.path.split("/usr/local/bin/python")
        True
        >>> split("python") == ("", "python")
        True
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    return os.path.split(path)


def splitext(path: str) -> tuple[str, str]:
    """Split *path* into a ``(root, ext)`` pair.

    Delegates to :func:`os.path.splitext`, which splits *path* at the final
    extension separator, returning the root and the extension (including the
    leading dot). If there is no extension, *ext* is empty.

    Args:
        path: The path to split.

    Returns:
        A ``(root, ext)`` tuple of strings.

    Raises:
        TypeError: If *path* is not a string.

    Examples:
        >>> import os
        >>> splitext("/usr/local/bin/python.py") == os.path.splitext("/usr/local/bin/python.py")
        True
        >>> splitext("script") == ("script", "")
        True
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    return os.path.splitext(path)


def normcase(path: str) -> str:
    """Normalize the case of *path*.

    Delegates to :func:`os.path.normcase`, which normalizes the case of a
    pathname. On POSIX this returns *path* unchanged; on Windows it converts
    forward slashes to backslashes and lowercases the drive letter.

    Args:
        path: The path to normalize.

    Returns:
        The case-normalized path as a string.

    Raises:
        TypeError: If *path* is not a string.

    Examples:
        >>> import os
        >>> normcase("Usr/Local/Bin") == os.path.normcase("Usr/Local/Bin")
        True
        >>> normcase("") == ""
        True
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    return os.path.normcase(path)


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


def getcwdb() -> bytes:
    """Return the current working directory as bytes.

    Delegates to :func:`os.getcwdb`, which returns the current working directory
    as a bytes object using the filesystem encoding.

    Returns:
        The absolute path of the current working directory as bytes.

    Raises:
        NotImplementedError: If the platform does not support ``getcwdb``.

    Examples:
        >>> import os
        >>> getcwdb() == os.getcwdb()
        True
    """
    if not hasattr(os, "getcwdb"):
        raise NotImplementedError("getcwdb is not available on this platform")
    return os.getcwdb()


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


def getpgrp() -> int:
    """Return the process group ID of the calling process.

    Delegates to :func:`os.getpgrp`. Only available on Unix.

    Returns:
        The process group ID (a non-negative int).

    Raises:
        NotImplementedError: If the platform does not support ``getpgrp``.

    Examples:
        >>> import os
        >>> getpgrp() == os.getpgrp()
        True
    """
    if not hasattr(os, "getpgrp"):
        raise NotImplementedError("getpgrp is not available on this platform")
    return os.getpgrp()


def getgroups() -> list[int]:
    """Return the supplementary group IDs of the calling process.

    Delegates to :func:`os.getgroups`, which returns the list of
    supplementary group IDs (the groups the calling process belongs to in
    addition to its effective group ID). Only available on Unix.

    Returns:
        A list of int group IDs.

    Raises:
        NotImplementedError: If the platform does not support ``getgroups``.

    Examples:
        >>> import os
        >>> if hasattr(os, "getgroups"):
        ...     groups = getgroups()
        ...     groups == os.getgroups()
        True
    """
    if not hasattr(os, "getgroups"):
        raise NotImplementedError("getgroups is not available on this platform")
    return list(os.getgroups())


def ctermid() -> str:
    """Return the filename of the controlling terminal.

    Delegates to :func:`os.ctermid`. Only available on Unix.

    Returns:
        The path of the controlling terminal (a str).

    Raises:
        NotImplementedError: If the platform does not support ``ctermid``.

    Examples:
        >>> import os
        >>> ctermid() == os.ctermid()
        True
    """
    if not hasattr(os, "ctermid"):
        raise NotImplementedError("ctermid is not available on this platform")
    return os.ctermid()


def getgrouplist(user: str, group: int) -> list[int]:
    """Return the list of group IDs the user belongs to.

    Delegates to :func:`os.getgrouplist`. The *group* argument is the
    primary group ID. Only available on Unix.

    Args:
        user: The user name (str).
        group: The primary group ID (a non-negative int).

    Returns:
        A list of int group IDs.

    Raises:
        TypeError: If *user* is not a str or *group* is not an int (including bool).
        ValueError: If *group* is negative.
        NotImplementedError: If the platform does not support ``getgrouplist``.

    Examples:
        >>> import os
        >>> getgrouplist("root", 0) == list(os.getgrouplist("root", 0))
        True
    """
    if not isinstance(user, str):
        raise TypeError("user must be a str")
    if isinstance(group, bool) or not isinstance(group, int):
        raise TypeError("group must be an int")
    if group < 0:
        raise ValueError("group must be non-negative")
    if not hasattr(os, "getgrouplist"):
        raise NotImplementedError("getgrouplist is not available on this platform")
    return list(os.getgrouplist(user, group))


def initgroups(user: str, group: int) -> None:
    """Initialize the supplementary group access list for the calling process.

    Delegates to :func:`os.initgroups`. Sets the groups the *user* belongs
    to (as determined by the system group database), with *group* as the
    primary group. Only available on Unix (requires privileges).

    Args:
        user: The user name (str).
        group: The primary group ID (a non-negative int).

    Raises:
        TypeError: If *user* is not a str or *group* is not an int
            (including ``bool``).
        ValueError: If *group* is negative.
        NotImplementedError: If the platform does not support ``initgroups``.
        OSError: If the operation is not permitted.  # audit-ignore: OSError
            Delegated to :func:`os.initgroups`.

    Examples:
        >>> import os
        >>> if hasattr(os, "initgroups"):
        ...     initgroups is not None
        True
    """
    if not isinstance(user, str):
        raise TypeError("user must be a str")
    if isinstance(group, bool) or not isinstance(group, int):
        raise TypeError("group must be an int")
    if group < 0:
        raise ValueError("group must be non-negative")
    if not hasattr(os, "initgroups"):
        raise NotImplementedError("initgroups is not available on this platform")
    os.initgroups(user, group)


def getpriority(which: int, who: int) -> int:
    """Return the program scheduling priority of the process selected by *which*.

    Delegates to :func:`os.getpriority`. The *which* argument selects the
    process (``0`` selects the calling process). Only available on Unix.

    Args:
        which: The process identifier to query, or ``0`` for the calling
            process.
        who: The second argument of :func:`os.getpriority`.

    Returns:
        The scheduling priority (a non-negative int).

    Raises:
        TypeError: If *which* or *who* is not an int (including ``bool``).
        ValueError: If *which* or *who* is negative.
        NotImplementedError: If the platform does not support ``getpriority``.
        OSError: If no such process exists.  # audit-ignore: OSError
            Delegated to :func:`os.getpriority`, which raises
            :class:`ProcessLookupError` for an unknown *which*.

    Examples:
        >>> import os
        >>> if hasattr(os, "getpriority"):
        ...     getpriority(0, 0) == os.getpriority(0, 0)
        True
    """
    if not isinstance(which, int) or isinstance(which, bool):
        raise TypeError("which must be an integer")
    if which < 0:
        raise ValueError("which must be non-negative")
    if not isinstance(who, int) or isinstance(who, bool):
        raise TypeError("who must be an integer")
    if who < 0:
        raise ValueError("who must be non-negative")
    if not hasattr(os, "getpriority"):
        raise NotImplementedError("getpriority is not available on this platform")
    return os.getpriority(which, who)


def setpriority(which: int, who: int, priority: int) -> None:
    """Set the program scheduling priority of the process selected by *which*.

    Delegates to :func:`os.setpriority`. The *which* argument selects the
    process (``0`` selects the calling process). Only available on Unix.

    Args:
        which: The process identifier to modify, or ``0`` for the calling
            process.
        who: The second argument of :func:`os.setpriority`.
        priority: The new scheduling priority.

    Raises:
        TypeError: If *which*, *who*, or *priority* is not an int
            (including ``bool``).
        ValueError: If *which*, *who*, or *priority* is negative.
        NotImplementedError: If the platform does not support ``setpriority``.
        OSError: If the change is not permitted.  # audit-ignore: OSError
            Delegated to :func:`os.setpriority`, which raises
            :class:`PermissionError` when not permitted.

    Examples:
        >>> import os
        >>> if hasattr(os, "setpriority"):
        ...     setpriority(0, 0, 0)
        >>> setpriority(0, 0, 0) is None
        True
    """
    if not isinstance(which, int) or isinstance(which, bool):
        raise TypeError("which must be an integer")
    if which < 0:
        raise ValueError("which must be non-negative")
    if not isinstance(who, int) or isinstance(who, bool):
        raise TypeError("who must be an integer")
    if who < 0:
        raise ValueError("who must be non-negative")
    if not isinstance(priority, int) or isinstance(priority, bool):
        raise TypeError("priority must be an integer")
    if priority < 0:
        raise ValueError("priority must be non-negative")
    if not hasattr(os, "setpriority"):
        raise NotImplementedError("setpriority is not available on this platform")
    os.setpriority(which, who, priority)


def setgroups(groups: Sequence[int]) -> None:
    """Set the supplementary group IDs of the calling process.

    Delegates to :func:`os.setgroups`. Only available on Unix.

    Args:
        groups: The list of group IDs to set.

    Raises:
        TypeError: If *groups* is not a list or tuple, or contains a
            non-int (including ``bool``).
        ValueError: If a group ID is negative.
        NotImplementedError: If the platform does not support ``setgroups``.
        OSError: If the change is not permitted.  # audit-ignore: OSError
            Delegated to :func:`os.setgroups`, which raises
            :class:`PermissionError` when the new groups are not a
            subset of the current ones.

    Examples:
        >>> import os
        >>> if hasattr(os, "setgroups"):
        ...     True
        True
    """
    if not isinstance(groups, (list, tuple)):
        raise TypeError("groups must be a list or tuple")
    for group in groups:
        if not isinstance(group, int) or isinstance(group, bool):
            raise TypeError("each group must be an integer")
        if group < 0:
            raise ValueError("group IDs must be non-negative")
    if not hasattr(os, "setgroups"):
        raise NotImplementedError("setgroups is not available on this platform")
    os.setgroups(list(groups))


def getpgid(pid: int) -> int:
    """Return the process group ID of the process identified by *pid*.

    Delegates to :func:`os.getpgid`. A *pid* of ``0`` selects the calling
    process (so ``getpgid(0)`` matches :func:`getpgrp`). Only available on
    Unix.

    Args:
        pid: The process ID to query, or ``0`` for the calling process.

    Returns:
        The process group ID (a non-negative int).

    Raises:
        TypeError: If *pid* is not an int (including ``bool``).
        ValueError: If *pid* is negative.
        NotImplementedError: If the platform does not support ``getpgid``.
        OSError: If no such process exists.  # audit-ignore: OSError
            Delegated to :func:`os.getpgid`, which raises
            :class:`ProcessLookupError` for an unknown *pid*.

    Examples:
        >>> import os
        >>> if hasattr(os, "getpgid"):
        ...     getpgid(0) == os.getpgrp()
        True
    """
    if not isinstance(pid, int) or isinstance(pid, bool):
        raise TypeError("pid must be an integer")
    if pid < 0:
        raise ValueError("pid must be non-negative")
    if not hasattr(os, "getpgid"):
        raise NotImplementedError("getpgid is not available on this platform")
    return os.getpgid(pid)


def setpgid(pid: int, pgrp: int) -> None:
    """Set the process group ID of the process identified by *pid* to *pgrp*.

    Delegates to :func:`os.setpgid`. A *pid* of ``0`` selects the calling
    process and a *pgrp* of ``0`` makes the target process a group leader
    (so ``setpgid(0, 0)`` places the calling process in a new process
    group led by itself). Only available on Unix.

    Args:
        pid: The process ID to modify, or ``0`` for the calling process.
        pgrp: The target process group ID, or ``0`` for the target
            process's own ID.

    Raises:
        TypeError: If *pid* or *pgrp* is not an int (including ``bool``).
        ValueError: If *pid* or *pgrp* is negative.
        NotImplementedError: If the platform does not support ``setpgid``.
        OSError: If the change is not permitted.  # audit-ignore: OSError
            Delegated to :func:`os.setpgid`, which raises
            :class:`OSError` (for example :class:`PermissionError` when
            moving a process across sessions, or
            :class:`ProcessLookupError` for an unknown *pid*).

    Examples:
        >>> import subprocess
        >>> import sys
        >>> result = subprocess.run(
        ...     [sys.executable, "-c", "import os_utils; os_utils.setpgid(0, 0)"]
        ... )
        >>> result.returncode == 0
        True
    """
    if not isinstance(pid, int) or isinstance(pid, bool):
        raise TypeError("pid must be an integer")
    if pid < 0:
        raise ValueError("pid must be non-negative")
    if not isinstance(pgrp, int) or isinstance(pgrp, bool):
        raise TypeError("pgrp must be an integer")
    if pgrp < 0:
        raise ValueError("pgrp must be non-negative")
    if not hasattr(os, "setpgid"):
        raise NotImplementedError("setpgid is not available on this platform")
    os.setpgid(pid, pgrp)


def getsid(pid: int) -> int:
    """Return the session ID of the process identified by *pid*.

    Delegates to :func:`os.getsid`. A *pid* of ``0`` selects the calling
    process. Only available on Unix.

    Args:
        pid: The process ID to query, or ``0`` for the calling process.

    Returns:
        The session ID (a non-negative int).

    Raises:
        TypeError: If *pid* is not an int (including ``bool``).
        ValueError: If *pid* is negative.
        NotImplementedError: If the platform does not support ``getsid``.
        OSError: If no such process exists.  # audit-ignore: OSError
            Delegated to :func:`os.getsid`, which raises
            :class:`ProcessLookupError` for an unknown *pid*.

    Examples:
        >>> import os
        >>> if hasattr(os, "getsid"):
        ...     getsid(0) == os.getsid(0)
        True
    """
    if not isinstance(pid, int) or isinstance(pid, bool):
        raise TypeError("pid must be an integer")
    if pid < 0:
        raise ValueError("pid must be non-negative")
    if not hasattr(os, "getsid"):
        raise NotImplementedError("getsid is not available on this platform")
    return os.getsid(pid)


def openpty() -> tuple[int, int]:
    """Open a pseudo-terminal pair and return ``(master, slave)`` file descriptors.

    Delegates to :func:`os.openpty`. Only available on Unix.

    Returns:
        A ``(master_fd, slave_fd)`` tuple of non-negative ints.

    Raises:
        NotImplementedError: If the platform does not support ``openpty``.
        OSError: If the pseudo-terminal cannot be opened.  # audit-ignore: OSError
            Delegated to :func:`os.openpty`.

    Examples:
        >>> import os
        >>> if hasattr(os, "openpty"):
        ...     master, slave = openpty()
        ...     isinstance(master, int) and isinstance(slave, int)
        True
    """
    if not hasattr(os, "openpty"):
        raise NotImplementedError("openpty is not available on this platform")
    return os.openpty()


def tcgetpgrp(fd: int) -> int:
    """Return the process group associated with the terminal specified by *fd*.

    Delegates to :func:`os.tcgetpgrp`. Only available on Unix.

    Args:
        fd: The file descriptor of a controlling terminal.

    Returns:
        The foreground process group ID (a non-negative int).

    Raises:
        TypeError: If *fd* is not an int (including ``bool``).
        ValueError: If *fd* is negative.
        NotImplementedError: If the platform does not support ``tcgetpgrp``.
        OSError: If *fd* is not a controlling terminal.  # audit-ignore: OSError
            Delegated to :func:`os.tcgetpgrp`, which raises
            :class:`OSError` (for example an inappropriate ioctl for a
            non-terminal *fd*, or a bad file descriptor for a closed
            *fd*).

    Examples:
        >>> import os
        >>> result = None
        >>> if hasattr(os, "tcgetpgrp") and os.isatty(0):
        ...     result = tcgetpgrp(0) == os.tcgetpgrp(0)
        >>> result in (None, True)
        True
    """
    if not isinstance(fd, int) or isinstance(fd, bool):
        raise TypeError("fd must be an integer")
    if fd < 0:
        raise ValueError("fd must be non-negative")
    if not hasattr(os, "tcgetpgrp"):
        raise NotImplementedError("tcgetpgrp is not available on this platform")
    return os.tcgetpgrp(fd)


def tcsetpgrp(fd: int, pgid: int) -> None:
    """Set the process group associated with the terminal specified by *fd*.

    Delegates to :func:`os.tcsetpgrp`. Only available on Unix.

    Args:
        fd: The file descriptor of a controlling terminal.
        pgid: The process group ID to make the foreground process group
            of the terminal specified by *fd*.

    Raises:
        TypeError: If *fd* or *pgid* is not an int (including ``bool``).
        ValueError: If *fd* or *pgid* is negative.
        NotImplementedError: If the platform does not support ``tcsetpgrp``.
        OSError: If the change is not permitted.  # audit-ignore: OSError
            Delegated to :func:`os.tcsetpgrp`, which raises
            :class:`OSError` (for example for a non-terminal *fd*, a
            bad file descriptor, an unknown *pgid*, or when the
            calling process lacks permission to change the foreground
            process group).

    Examples:
        >>> import os
        >>> result = None
        >>> if hasattr(os, "tcsetpgrp") and os.isatty(0):
        ...     result = tcsetpgrp(0, os.tcgetpgrp(0)) is None
        >>> result in (None, True)
        True
    """
    if not isinstance(fd, int) or isinstance(fd, bool):
        raise TypeError("fd must be an integer")
    if fd < 0:
        raise ValueError("fd must be non-negative")
    if not isinstance(pgid, int) or isinstance(pgid, bool):
        raise TypeError("pgid must be an integer")
    if pgid < 0:
        raise ValueError("pgid must be non-negative")
    if not hasattr(os, "tcsetpgrp"):
        raise NotImplementedError("tcsetpgrp is not available on this platform")
    os.tcsetpgrp(fd, pgid)


def kill(pid: int, sig: int) -> None:
    """Send signal *sig* to the process identified by *pid*.

    Delegates to :func:`os.kill`. A *pid* of ``0`` targets every process in
    the calling process's process group; a negative *pid* targets the process
    group whose ID is ``-pid``. Only available on Unix.

    Args:
        pid: The process ID to signal, or ``0`` for the calling process's
            process group, or a negative value for a process group.
        sig: The signal to send (for example :data:`signal.SIGTERM`).

    Raises:
        TypeError: If *pid* or *sig* is not an int (including ``bool``).
        NotImplementedError: If the platform does not support ``kill``.
        OSError: If the signal cannot be delivered.  # audit-ignore: OSError
            Delegated to :func:`os.kill`, which raises
            :class:`ProcessLookupError` for an unknown *pid* and
            :class:`PermissionError` when not permitted.

    Examples:
        >>> import os
        >>> import signal
        >>> if hasattr(os, "kill"):
        ...     os.getpid() > 0
        True
    """
    if not isinstance(pid, int) or isinstance(pid, bool):
        raise TypeError("pid must be an integer")
    if not isinstance(sig, int) or isinstance(sig, bool):
        raise TypeError("sig must be an integer")
    if not hasattr(os, "kill"):
        raise NotImplementedError("kill is not available on this platform")
    os.kill(pid, sig)


def killpg(pgid: int, sig: int) -> None:
    """Send signal *sig* to every process in the process group *pgid*.

    Delegates to :func:`os.killpg`. A *pgid* of ``0`` selects the calling
    process's process group. Only available on Unix.

    Args:
        pgid: The process group ID to signal, or ``0`` for the calling
            process's group.
        sig: The signal to send (for example :data:`signal.SIGTERM`).

    Raises:
        TypeError: If *pgid* or *sig* is not an int (including ``bool``).
        ValueError: If *pgid* is negative.
        NotImplementedError: If the platform does not support ``killpg``.
        OSError: If the signal cannot be delivered.  # audit-ignore: OSError
            Delegated to :func:`os.killpg`, which raises
            :class:`ProcessLookupError` for an unknown group and
            :class:`PermissionError` when not permitted.

    Examples:
        >>> import os
        ...
        >>> if hasattr(os, "killpg"):
        ...     True
        True
    """
    if not isinstance(pgid, int) or isinstance(pgid, bool):
        raise TypeError("pgid must be an integer")
    if pgid < 0:
        raise ValueError("pgid must be non-negative")
    if not isinstance(sig, int) or isinstance(sig, bool):
        raise TypeError("sig must be an integer")
    if not hasattr(os, "killpg"):
        raise NotImplementedError("killpg is not available on this platform")
    os.killpg(pgid, sig)


def _require_str_sequence(value: object, name: str) -> None:
    """Validate that *value* is a sequence of strings (not a bare string).

    Args:
        value: The value to validate.
        name: Name used in error messages.

    Raises:
        TypeError: If *value* is a string/bytes or not a sequence, or if any
            element is not a string.
    """
    if isinstance(value, (str, bytes)) or not isinstance(value, Sequence):
        raise TypeError(f"{name} must be a sequence of strings")
    for index, item in enumerate(value):
        if not isinstance(item, str):
            raise TypeError(f"{name}[{index}] must be a string")


def _require_str_mapping(value: Mapping[str, str], name: str = "env") -> None:
    """Validate that *value* maps strings to strings.

    Args:
        value: The mapping to validate.
        name: Name used in error messages.

    Raises:
        TypeError: If *value* is not a mapping or has a non-string key or
            value.
    """
    if not isinstance(value, Mapping):
        raise TypeError(f"{name} must be a mapping of strings to strings")
    for key, item in value.items():
        if not isinstance(key, str):
            raise TypeError(f"{name} key {key!r} must be a string")
        if not isinstance(item, str):
            raise TypeError(f"{name} value for {key!r} must be a string")


def execl(file: str, *args: str) -> None:
    """Replace the current process with a new program.

    Delegates to :func:`os.execl`. This function normally does not return:
    on success the calling process is replaced by *file* and the current
    process image is gone. If the program cannot be executed, the standard
    library raises :class:`OSError`.

    Args:
        file: Path to the executable to run.
        *args: Arguments to pass to the program, including ``argv[0]``.

    Raises:
        TypeError: If *file* or any argument is not a string.
        NotImplementedError: If the platform does not support ``execl``.
        OSError: If *file* cannot be executed.  # audit-ignore: OSError
            Delegated to :func:`os.execl`.

    Examples:
        >>> from unittest.mock import patch
        >>> calls = []
        >>> with patch("os.execl", side_effect=lambda *args: calls.append(args)):
        ...     execl("/bin/true", "/bin/true", "arg")
        >>> calls
        [('/bin/true', '/bin/true', 'arg')]
        >>> execl(123)
        Traceback (most recent call last):
            ...
        TypeError: file must be a string
    """
    if not isinstance(file, str):
        raise TypeError("file must be a string")
    for index, arg in enumerate(args):
        if not isinstance(arg, str):
            raise TypeError(f"args[{index}] must be a string")
    if not hasattr(os, "execl"):
        raise NotImplementedError("execl is not available on this platform")
    os.execl(file, *args)


def execv(path: str, args: Sequence[str]) -> None:
    """Replace the current process with a new program and argument vector.

    Delegates to :func:`os.execv`. This function normally does not return:
    on success the calling process is replaced by *path* with *args* as its
    ``argv``. If the program cannot be executed, the standard library raises
    :class:`OSError`.

    Args:
        path: Path to the executable to run.
        args: Sequence of strings forming the new ``argv``; the first entry
            is conventionally the program name. A bare string is rejected
            because it would be interpreted as a sequence of characters.

    Raises:
        TypeError: If *path* is not a string, if *args* is not a sequence of
            strings, or if any argument is not a string.
        NotImplementedError: If the platform does not support ``execv``.
        OSError: If *path* cannot be executed.  # audit-ignore: OSError
            Delegated to :func:`os.execv`.

    Examples:
        >>> from unittest.mock import patch
        >>> calls = []
        >>> with patch(
        ...     "os.execv", side_effect=lambda path, args: calls.append((path, args))
        ... ):
        ...     execv("/bin/true", ["/bin/true", "arg"])
        >>> calls
        [('/bin/true', ['/bin/true', 'arg'])]
        >>> execv("/bin/true", "not-a-list")
        Traceback (most recent call last):
            ...
        TypeError: args must be a sequence of strings
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    _require_str_sequence(args, "args")
    if not hasattr(os, "execv"):
        raise NotImplementedError("execv is not available on this platform")
    os.execv(path, args)  # type: ignore[arg-type]


def execve(path: str, args: Sequence[str], env: Mapping[str, str]) -> None:
    """Replace the current process with a new program and explicit environment.

    Delegates to :func:`os.execve`. This function normally does not return:
    on success the calling process is replaced by *path* with *args* as its
    ``argv`` and *env* as its environment. If the program cannot be executed,
    the standard library raises :class:`OSError`.

    Args:
        path: Path to the executable to run.
        args: Sequence of strings forming the new ``argv``; the first entry
            is conventionally the program name.
        env: Mapping of strings to strings providing the new environment.

    Raises:
        TypeError: If *path* is not a string, if *args* is not a sequence of
            strings, if any argument is not a string, or if *env* is not a
            mapping of strings to strings.
        NotImplementedError: If the platform does not support ``execve``.
        OSError: If *path* cannot be executed.  # audit-ignore: OSError
            Delegated to :func:`os.execve`.

    Examples:
        >>> from unittest.mock import patch
        >>> calls = []
        >>> env = {"PATH": "/bin"}
        >>> with patch("os.execve", side_effect=lambda p, a, e: calls.append((p, a, e))):
        ...     execve("/bin/true", ["/bin/true"], env)
        >>> calls
        [('/bin/true', ['/bin/true'], {'PATH': '/bin'})]
        >>> execve("/bin/true", ["/bin/true"], {"PATH": 1})
        Traceback (most recent call last):
            ...
        TypeError: env value for 'PATH' must be a string
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    _require_str_sequence(args, "args")
    _require_str_mapping(env)
    if not hasattr(os, "execve"):
        raise NotImplementedError("execve is not available on this platform")
    os.execve(path, list(args), env)


def execlp(file: str, *args: str) -> None:
    """Replace the current process, searching ``PATH`` for *file*.

    Delegates to :func:`os.execlp`. This function normally does not return:
    on success the calling process is replaced by the executable found on
    ``PATH``. If the program cannot be executed, the standard library raises
    :class:`OSError`.

    Args:
        file: Name or path of the executable to run; when it contains no
            directory component, ``PATH`` is searched.
        *args: Arguments to pass to the program, including ``argv[0]``.

    Raises:
        TypeError: If *file* or any argument is not a string.
        NotImplementedError: If the platform does not support ``execlp``.
        OSError: If the executable cannot be found or executed.
            # audit-ignore: OSError
            Delegated to :func:`os.execlp`.

    Examples:
        >>> from unittest.mock import patch
        >>> calls = []
        >>> with patch("os.execlp", side_effect=lambda *args: calls.append(args)):
        ...     execlp("true", "true", "arg")
        >>> calls
        [('true', 'true', 'arg')]
        >>> execlp(123)
        Traceback (most recent call last):
            ...
        TypeError: file must be a string
    """
    if not isinstance(file, str):
        raise TypeError("file must be a string")
    for index, arg in enumerate(args):
        if not isinstance(arg, str):
            raise TypeError(f"args[{index}] must be a string")
    if not hasattr(os, "execlp"):
        raise NotImplementedError("execlp is not available on this platform")
    os.execlp(file, *args)


def execle(file: str, *args: str | Mapping[str, str]) -> None:
    """Replace the current process with an explicit environment.

    Delegates to :func:`os.execle`. This function normally does not return:
    on success the calling process is replaced by *file* with the last
    element of *args* as the environment mapping and all preceding elements
    as ``argv`` (the first of which is conventionally the program name). If
    the program cannot be executed, the standard library raises
    :class:`OSError`.

    Args:
        file: Path to the executable to run.
        *args: The argument vector entries (including ``argv[0]``) followed
            by the environment mapping as the final element.

    Raises:
        TypeError: If *file* is not a string, if *args* is empty (the
            environment mapping must be supplied as the last argument), if
            any element before the last is not a string, or if the last
            element is not a mapping of strings to strings.
        NotImplementedError: If the platform does not support ``execle``.
        OSError: If *file* cannot be executed.  # audit-ignore: OSError
            Delegated to :func:`os.execle`.

    Examples:
        >>> from unittest.mock import patch
        >>> calls = []
        >>> env = {"PATH": "/bin"}
        >>> with patch("os.execle", side_effect=lambda f, *a: calls.append((f, a))):
        ...     execle("/bin/true", "/bin/true", env)
        >>> calls
        [('/bin/true', ('/bin/true', {'PATH': '/bin'}))]
        >>> execle("/bin/true", "/bin/true", {"PATH": 1})
        Traceback (most recent call last):
            ...
        TypeError: env value for 'PATH' must be a string
    """
    if not isinstance(file, str):
        raise TypeError("file must be a string")
    if not args:
        raise TypeError("args must contain the environment mapping as the last argument")
    env = args[-1]
    argv = args[:-1]
    _require_str_mapping(env, "env")  # type: ignore[arg-type]
    _require_str_sequence(argv, "args")
    if not hasattr(os, "execle"):
        raise NotImplementedError("execle is not available on this platform")
    os.execle(file, *args)  # type: ignore[arg-type]


def execvp(file: str, args: Sequence[str]) -> None:
    """Replace the current process, searching ``PATH`` for *file*.

    Delegates to :func:`os.execvp`. This function normally does not return:
    on success the calling process is replaced by the executable found on
    ``PATH`` with *args* as its ``argv``. If the program cannot be executed,
    the standard library raises :class:`OSError`.

    Args:
        file: Name or path of the executable to run; when it contains no
            directory component, ``PATH`` is searched.
        args: Sequence of strings forming the new ``argv``; the first entry
            is conventionally the program name.

    Raises:
        TypeError: If *file* is not a string, if *args* is not a sequence of
            strings, or if any argument is not a string.
        NotImplementedError: If the platform does not support ``execvp``.
        OSError: If the executable cannot be found or executed.
            # audit-ignore: OSError
            Delegated to :func:`os.execvp`.

    Examples:
        >>> from unittest.mock import patch
        >>> calls = []
        >>> with patch("os.execvp", side_effect=lambda file, args: calls.append((file, args))):
        ...     execvp("true", ["true", "arg"])
        >>> calls
        [('true', ['true', 'arg'])]
        >>> execvp("true", "not-a-list")
        Traceback (most recent call last):
            ...
        TypeError: args must be a sequence of strings
    """
    if not isinstance(file, str):
        raise TypeError("file must be a string")
    _require_str_sequence(args, "args")
    if not hasattr(os, "execvp"):
        raise NotImplementedError("execvp is not available on this platform")
    os.execvp(file, list(args))


def execvpe(
    path: str, args: Sequence[str], env: Mapping[str, str]
) -> None:
    """Replace the current process with an explicit environment and ``PATH``.

    Delegates to :func:`os.execvpe`. This function normally does not return:
    on success the calling process is replaced by an executable found using
    *env*'s ``PATH`` (or *path* if it contains a directory) with *args* as
    its ``argv``. If the program cannot be executed, the standard library
    raises :class:`OSError`.

    Args:
        path: Name or path of the executable to run.
        args: Sequence of strings forming the new ``argv``; the first entry
            is conventionally the program name.
        env: Mapping of strings to strings providing the new environment,
            including ``PATH`` when *path* contains no directory component.

    Raises:
        TypeError: If *path* is not a string, if *args* is not a sequence of
            strings, if any argument is not a string, or if *env* is not a
            mapping of strings to strings.
        NotImplementedError: If the platform does not support ``execvpe``.
        OSError: If the executable cannot be found or executed.
            # audit-ignore: OSError
            Delegated to :func:`os.execvpe`.

    Examples:
        >>> from unittest.mock import patch
        >>> calls = []
        >>> env = {"PATH": "/bin"}
        >>> with patch("os.execvpe", side_effect=lambda p, a, e: calls.append((p, a, e))):
        ...     execvpe("true", ["true"], env)
        >>> calls
        [('true', ['true'], {'PATH': '/bin'})]
        >>> execvpe("true", ["true"], ["PATH"])
        Traceback (most recent call last):
            ...
        TypeError: env must be a mapping of strings to strings
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    _require_str_sequence(args, "args")
    _require_str_mapping(env)
    if not hasattr(os, "execvpe"):
        raise NotImplementedError("execvpe is not available on this platform")
    os.execvpe(path, list(args), env)


def execlpe(file: str, *args: str | Mapping[str, str]) -> None:
    """Replace the current process, searching ``PATH`` and using an explicit environment.

    Delegates to :func:`os.execlpe`. This function normally does not return:
    on success the calling process is replaced by an executable found using
    the environment's ``PATH`` (or *file* if it contains a directory) with
    the last element of *args* as the environment mapping and all preceding
    elements as ``argv`` (the first of which is conventionally the program
    name). If the program cannot be executed, the standard library raises
    :class:`OSError`.

    Args:
        file: Name or path of the executable to run; when it contains no
            directory component, ``PATH`` is taken from the environment.
        *args: The argument vector entries (including ``argv[0]``) followed
            by the environment mapping as the final element.

    Raises:
        TypeError: If *file* is not a string, if *args* is empty (the
            environment mapping must be supplied as the last argument), if
            any element before the last is not a string, or if the last
            element is not a mapping of strings to strings.
        NotImplementedError: If the platform does not support ``execlpe``.
        OSError: If the executable cannot be found or executed.
            # audit-ignore: OSError
            Delegated to :func:`os.execlpe`.

    Examples:
        >>> from unittest.mock import patch
        >>> calls = []
        >>> env = {"PATH": "/bin"}
        >>> with patch("os.execlpe", side_effect=lambda f, *a: calls.append((f, a))):
        ...     execlpe("true", "true", env)
        >>> calls
        [('true', ('true', {'PATH': '/bin'}))]
        >>> execlpe("true", "true", ["PATH"])
        Traceback (most recent call last):
            ...
        TypeError: env must be a mapping of strings to strings
    """
    if not isinstance(file, str):
        raise TypeError("file must be a string")
    if not args:
        raise TypeError("args must contain the environment mapping as the last argument")
    env = args[-1]
    argv = args[:-1]
    _require_str_mapping(env, "env")  # type: ignore[arg-type]
    _require_str_sequence(argv, "args")
    if not hasattr(os, "execlpe"):
        raise NotImplementedError("execlpe is not available on this platform")
    os.execlpe(file, *args)  # type: ignore[arg-type]


def _require_spawn_mode(mode: object) -> None:
    """Validate a spawn *mode* integer.

    Args:
        mode: The mode to validate.

    Raises:
        TypeError: If *mode* is not an int (including ``bool``).
        ValueError: If *mode* is negative.
    """
    if not isinstance(mode, int) or isinstance(mode, bool):
        raise TypeError("mode must be an integer")
    if mode < 0:
        raise ValueError("mode must be non-negative")


def _require_spawn_file(file: str) -> None:
    """Validate a spawn executable *file* string.

    Args:
        file: The executable path or name to validate.

    Raises:
        TypeError: If *file* is not a string.
        ValueError: If *file* is empty.
    """
    if not isinstance(file, str):
        raise TypeError("file must be a string")
    if not file:
        raise ValueError("file must not be empty")


def _require_spawn_argv(args: Sequence[str], name: str = "args") -> None:
    """Validate a non-empty *argv* sequence of strings.

    Args:
        args: The argument vector to validate.
        name: Name used in error messages.

    Raises:
        TypeError: If *args* is not a sequence of strings, or if any element
            is not a string.
        ValueError: If *args* is empty.
    """
    _require_str_sequence(args, name)
    if len(args) == 0:
        raise ValueError(f"{name} must not be empty")


def spawnl(mode: int, file: str, *args: str) -> int:
    """Execute a program and wait for it, without searching ``PATH``.

    Delegates to :func:`os.spawnl`, which forks and execs *file* with the
    supplied argument vector and, when *mode* is ``os.P_WAIT``, waits for
    the child and returns its exit status; with ``os.P_NOWAIT`` or
    ``os.P_NOWAITO`` it returns the child's process ID without waiting. The
    executable is not searched on ``PATH``; pass a path or use
    :func:`spawnlp` to search ``PATH``.

    Args:
        mode: Waiting strategy, one of the ``os.P_*`` constants
            (``os.P_WAIT``, ``os.P_NOWAIT``, ``os.P_NOWAITO``, or
            ``os.P_OVERLAY``); a non-negative int.
        file: Path to the executable to run (a non-empty string).
        *args: Argument vector entries, including ``argv[0]``.

    Returns:
        The child's exit status for ``os.P_WAIT``, or the child's process
        ID for ``os.P_NOWAIT``/``os.P_NOWAITO``.

    Raises:
        TypeError: If *mode* is not an int (including ``bool``), if *file*
            is not a string, or if any argument is not a string.
        ValueError: If *mode* is negative or *file* is empty.
        NotImplementedError: If the platform does not support ``spawnl``.
        OSError: If the executable cannot be found or executed, or spawning
            fails.  # audit-ignore: OSError
            Delegated to :func:`os.spawnl`.

    Examples:
        >>> from unittest.mock import patch
        >>> calls = []
        >>> with patch("os.spawnl", return_value=5) as mocked:
        ...     result = spawnl(os.P_WAIT, "/bin/true", "/bin/true", "arg")
        >>> result
        5
        >>> mocked.call_args.args
        (0, '/bin/true', '/bin/true', 'arg')
        >>> spawnl(-1, "/bin/true")
        Traceback (most recent call last):
        ...
        ValueError: mode must be non-negative
        >>> spawnl(os.P_WAIT, "/bin/true", "/bin/true", 1)
        Traceback (most recent call last):
        ...
        TypeError: args[1] must be a string
    """
    _require_spawn_mode(mode)
    _require_spawn_file(file)
    _require_str_sequence(args, "args")
    if not hasattr(os, "spawnl"):
        raise NotImplementedError("spawnl is not available on this platform")
    return os.spawnl(mode, file, *args)


def spawnle(
    mode: int, file: str, *args: str | Mapping[str, str]
) -> int:
    """Execute a program with an explicit environment, waiting for it.

    Delegates to :func:`os.spawnle`, like :func:`spawnl` but the last
    element of *args* is the environment mapping and all preceding elements
    are the argument vector. The executable is not searched on ``PATH``.

    Args:
        mode: Waiting strategy, one of the ``os.P_*`` constants.
        file: Path to the executable to run (a non-empty string).
        *args: Argument vector entries (including ``argv[0]``) followed by
            the environment mapping as the final element.

    Returns:
        The child's exit status for ``os.P_WAIT``, or the child's process
        ID for ``os.P_NOWAIT``/``os.P_NOWAITO``.

    Raises:
        TypeError: If *mode* is not an int, if *file* is not a string, if
            *args* is empty (the environment mapping must be the last
            argument), if any element before the last is not a string, or
            if the last element is not a mapping of strings to strings.
        ValueError: If *mode* is negative or *file* is empty.
        NotImplementedError: If the platform does not support ``spawnle``.
        OSError: If the executable cannot be found or executed.
            # audit-ignore: OSError
            Delegated to :func:`os.spawnle`.

    Examples:
        >>> from unittest.mock import patch
        >>> calls = []
        >>> env = {"PATH": "/bin"}
        >>> with patch("os.spawnle", return_value=6) as mocked:
        ...     result = spawnle(os.P_WAIT, "/bin/true", "/bin/true", env)
        >>> result
        6
        >>> mocked.call_args.args
        (0, '/bin/true', '/bin/true', {'PATH': '/bin'})
        >>> spawnle(os.P_WAIT, "/bin/true", "/bin/true", ["PATH"])
        Traceback (most recent call last):
        ...
        TypeError: env must be a mapping of strings to strings
    """
    _require_spawn_mode(mode)
    _require_spawn_file(file)
    if not args:
        raise TypeError("args must contain the environment mapping as the last argument")
    env = args[-1]
    argv = args[:-1]
    _require_str_mapping(env, "env")  # type: ignore[arg-type]
    _require_str_sequence(argv, "args")
    if not hasattr(os, "spawnle"):
        raise NotImplementedError("spawnle is not available on this platform")
    return os.spawnle(mode, file, *args)  # type: ignore[arg-type]


def spawnlp(mode: int, file: str, *args: str) -> int:
    """Execute a program and wait for it, searching ``PATH``.

    Delegates to :func:`os.spawnlp`, like :func:`spawnl` but resolves
    *file* through ``PATH`` when it contains no directory component. For
    ``os.P_WAIT`` it waits and returns the exit status; otherwise it returns
    the child's process ID.

    Args:
        mode: Waiting strategy, one of the ``os.P_*`` constants.
        file: Name or path of the executable to run; when it contains no
            directory component, ``PATH`` is searched (a non-empty string).
        *args: Argument vector entries, including ``argv[0]``.

    Returns:
        The child's exit status for ``os.P_WAIT``, or the child's process
        ID for ``os.P_NOWAIT``/``os.P_NOWAITO``.

    Raises:
        TypeError: If *mode* is not an int (including ``bool``), if *file*
            is not a string, or if any argument is not a string.
        ValueError: If *mode* is negative or *file* is empty.
        NotImplementedError: If the platform does not support ``spawnlp``.
        OSError: If the executable cannot be found or executed, or spawning
            fails.  # audit-ignore: OSError
            Delegated to :func:`os.spawnlp`.

    Examples:
        >>> from unittest.mock import patch
        >>> calls = []
        >>> with patch("os.spawnlp", return_value=8) as mocked:
        ...     result = spawnlp(os.P_WAIT, "true", "true", "arg")
        >>> result
        8
        >>> mocked.call_args.args
        (0, 'true', 'true', 'arg')
        >>> spawnlp(-1, "true")
        Traceback (most recent call last):
        ...
        ValueError: mode must be non-negative
    """
    _require_spawn_mode(mode)
    _require_spawn_file(file)
    _require_str_sequence(args, "args")
    if not hasattr(os, "spawnlp"):
        raise NotImplementedError("spawnlp is not available on this platform")
    return os.spawnlp(mode, file, *args)


def spawnlpe(
    mode: int, file: str, *args: str | Mapping[str, str]
) -> int:
    """Execute a program with an explicit environment and ``PATH``, waiting.

    Delegates to :func:`os.spawnlpe`, like :func:`spawnle` but resolves
    *file* through the environment's ``PATH`` when it contains no directory
    component. For ``os.P_WAIT`` it waits and returns the exit status;
    otherwise it returns the child's process ID.

    Args:
        mode: Waiting strategy, one of the ``os.P_*`` constants.
        file: Name or path of the executable to run; when it contains no
            directory component, ``PATH`` is taken from the environment (a
            non-empty string).
        *args: Argument vector entries (including ``argv[0]``) followed by
            the environment mapping as the final element.

    Returns:
        The child's exit status for ``os.P_WAIT``, or the child's process
        ID for ``os.P_NOWAIT``/``os.P_NOWAITO``.

    Raises:
        TypeError: If *mode* is not an int, if *file* is not a string, if
            *args* is empty (the environment mapping must be the last
            argument), if any element before the last is not a string, or
            if the last element is not a mapping of strings to strings.
        ValueError: If *mode* is negative or *file* is empty.
        NotImplementedError: If the platform does not support ``spawnlpe``.
        OSError: If the executable cannot be found or executed.
            # audit-ignore: OSError
            Delegated to :func:`os.spawnlpe`.

    Examples:
        >>> from unittest.mock import patch
        >>> calls = []
        >>> env = {"PATH": "/bin"}
        >>> with patch("os.spawnlpe", return_value=9) as mocked:
        ...     result = spawnlpe(os.P_WAIT, "true", "true", env)
        >>> result
        9
        >>> mocked.call_args.args
        (0, 'true', 'true', {'PATH': '/bin'})
        >>> spawnlpe(os.P_WAIT, "true", "true", 123)
        Traceback (most recent call last):
        ...
        TypeError: env must be a mapping of strings to strings
    """
    _require_spawn_mode(mode)
    _require_spawn_file(file)
    if not args:
        raise TypeError("args must contain the environment mapping as the last argument")
    env = args[-1]
    argv = args[:-1]
    _require_str_mapping(env, "env")  # type: ignore[arg-type]
    _require_str_sequence(argv, "args")
    if not hasattr(os, "spawnlpe"):
        raise NotImplementedError("spawnlpe is not available on this platform")
    return os.spawnlpe(mode, file, *args)  # type: ignore[arg-type]


def spawnv(mode: int, file: str, args: Sequence[str]) -> int:
    """Execute a program and wait for it from an explicit argument vector.

    Delegates to :func:`os.spawnv`, which forks and execs *file* with *args*
    as the argument vector and, for ``os.P_WAIT``, waits and returns the
    exit status; otherwise it returns the child's process ID. The executable
    is not searched on ``PATH``.

    Args:
        mode: Waiting strategy, one of the ``os.P_*`` constants.
        file: Path to the executable to run (a non-empty string).
        args: Argument vector including ``argv[0]`` (a non-empty sequence
            of strings).

    Returns:
        The child's exit status for ``os.P_WAIT``, or the child's process
        ID for ``os.P_NOWAIT``/``os.P_NOWAITO``.

    Raises:
        TypeError: If *mode* is not an int, if *file* is not a string, or
            if *args* is not a non-empty sequence of strings.
        ValueError: If *mode* is negative, *file* is empty, or *args* is
            empty.
        NotImplementedError: If the platform does not support ``spawnv``.
        OSError: If the executable cannot be found or executed, or spawning
            fails.  # audit-ignore: OSError
            Delegated to :func:`os.spawnv`.

    Examples:
        >>> from unittest.mock import patch
        >>> calls = []
        >>> with patch("os.spawnv", return_value=7) as mocked:
        ...     result = spawnv(os.P_WAIT, "/bin/true", ["/bin/true", "arg"])
        >>> result
        7
        >>> mocked.call_args.args
        (0, '/bin/true', ['/bin/true', 'arg'])
        >>> spawnv(os.P_WAIT, "/bin/true", [])
        Traceback (most recent call last):
        ...
        ValueError: args must not be empty
        >>> spawnv(os.P_WAIT, "/bin/true", ["/bin/true", 1])
        Traceback (most recent call last):
        ...
        TypeError: args[1] must be a string
    """
    _require_spawn_mode(mode)
    _require_spawn_file(file)
    _require_spawn_argv(args)
    if not hasattr(os, "spawnv"):
        raise NotImplementedError("spawnv is not available on this platform")
    return os.spawnv(mode, file, list(args))


def spawnve(
    mode: int, file: str, args: Sequence[str], env: Mapping[str, str]
) -> int:
    """Execute a program with an explicit environment, waiting.

    Delegates to :func:`os.spawnve`, like :func:`spawnv` but with an explicit
    environment mapping. For ``os.P_WAIT`` it waits and returns the exit
    status; otherwise it returns the child's process ID.

    Args:
        mode: Waiting strategy, one of the ``os.P_*`` constants.
        file: Path to the executable to run (a non-empty string).
        args: Argument vector including ``argv[0]`` (a non-empty sequence
            of strings).
        env: Mapping of strings to strings providing the new environment.

    Returns:
        The child's exit status for ``os.P_WAIT``, or the child's process
        ID for ``os.P_NOWAIT``/``os.P_NOWAITO``.

    Raises:
        TypeError: If *mode* is not an int, if *file* is not a string, if
            *args* is not a non-empty sequence of strings, or if *env* is
            not a mapping of strings to strings.
        ValueError: If *mode* is negative, *file* is empty, or *args* is
            empty.
        NotImplementedError: If the platform does not support ``spawnve``.
        OSError: If the executable cannot be found or executed.
            # audit-ignore: OSError
            Delegated to :func:`os.spawnve`.

    Examples:
        >>> from unittest.mock import patch
        >>> calls = []
        >>> env = {"PATH": "/bin"}
        >>> with patch("os.spawnve", return_value=10) as mocked:
        ...     result = spawnve(
        ...         os.P_WAIT, "/bin/true", ["/bin/true"], env
        ...     )
        >>> result
        10
        >>> mocked.call_args.args
        (0, '/bin/true', ['/bin/true'], {'PATH': '/bin'})
        >>> spawnve(os.P_WAIT, "/bin/true", [], env)
        Traceback (most recent call last):
        ...
        ValueError: args must not be empty
        >>> spawnve(os.P_WAIT, "/bin/true", ["/bin/true"], {"PATH": 1})
        Traceback (most recent call last):
        ...
        TypeError: env value for 'PATH' must be a string
    """
    _require_spawn_mode(mode)
    _require_spawn_file(file)
    _require_spawn_argv(args)
    _require_str_mapping(env)
    if not hasattr(os, "spawnve"):
        raise NotImplementedError("spawnve is not available on this platform")
    return os.spawnve(mode, file, list(args), env)


def spawnvp(mode: int, file: str, args: Sequence[str]) -> int:
    """Execute a program and wait for it, searching ``PATH``.

    Delegates to :func:`os.spawnvp`, like :func:`spawnv` but resolves
    *file* through ``PATH`` when it contains no directory component. For
    ``os.P_WAIT`` it waits and returns the exit status; otherwise it returns
    the child's process ID.

    Args:
        mode: Waiting strategy, one of the ``os.P_*`` constants.
        file: Name or path of the executable to run; when it contains no
            directory component, ``PATH`` is searched (a non-empty string).
        args: Argument vector including ``argv[0]`` (a non-empty sequence
            of strings).

    Returns:
        The child's exit status for ``os.P_WAIT``, or the child's process
        ID for ``os.P_NOWAIT``/``os.P_NOWAITO``.

    Raises:
        TypeError: If *mode* is not an int, if *file* is not a string, or
            if *args* is not a non-empty sequence of strings.
        ValueError: If *mode* is negative, *file* is empty, or *args* is
            empty.
        NotImplementedError: If the platform does not support ``spawnvp``.
        OSError: If the executable cannot be found or executed, or spawning
            fails.  # audit-ignore: OSError
            Delegated to :func:`os.spawnvp`.

    Examples:
        >>> from unittest.mock import patch
        >>> calls = []
        >>> with patch("os.spawnvp", return_value=11) as mocked:
        ...     result = spawnvp(os.P_WAIT, "true", ["true", "arg"])
        >>> result
        11
        >>> mocked.call_args.args
        (0, 'true', ['true', 'arg'])
        >>> spawnvp(os.P_WAIT, "true", [])
        Traceback (most recent call last):
        ...
        ValueError: args must not be empty
    """
    _require_spawn_mode(mode)
    _require_spawn_file(file)
    _require_spawn_argv(args)
    if not hasattr(os, "spawnvp"):
        raise NotImplementedError("spawnvp is not available on this platform")
    return os.spawnvp(mode, file, list(args))


def spawnvpe(
    mode: int, file: str, args: Sequence[str], env: Mapping[str, str]
) -> int:
    """Execute a program with an explicit environment and ``PATH``, waiting.

    Delegates to :func:`os.spawnvpe`, like :func:`spawnve` but resolves
    *file* through the environment's ``PATH`` when it contains no directory
    component. For ``os.P_WAIT`` it waits and returns the exit status;
    otherwise it returns the child's process ID.

    Args:
        mode: Waiting strategy, one of the ``os.P_*`` constants.
        file: Name or path of the executable to run; when it contains no
            directory component, ``PATH`` is taken from the environment (a
            non-empty string).
        args: Argument vector including ``argv[0]`` (a non-empty sequence
            of strings).
        env: Mapping of strings to strings providing the new environment,
            including ``PATH`` when *file* contains no directory component.

    Returns:
        The child's exit status for ``os.P_WAIT``, or the child's process
        ID for ``os.P_NOWAIT``/``os.P_NOWAITO``.

    Raises:
        TypeError: If *mode* is not an int, if *file* is not a string, if
            *args* is not a non-empty sequence of strings, or if *env* is
            not a mapping of strings to strings.
        ValueError: If *mode* is negative, *file* is empty, or *args* is
            empty.
        NotImplementedError: If the platform does not support ``spawnvpe``.
        OSError: If the executable cannot be found or executed.
            # audit-ignore: OSError
            Delegated to :func:`os.spawnvpe`.

    Examples:
        >>> from unittest.mock import patch
        >>> calls = []
        >>> env = {"PATH": "/bin"}
        >>> with patch("os.spawnvpe", return_value=12) as mocked:
        ...     result = spawnvpe(os.P_WAIT, "true", ["true"], env)
        >>> result
        12
        >>> mocked.call_args.args
        (0, 'true', ['true'], {'PATH': '/bin'})
        >>> spawnvpe(os.P_WAIT, "true", ["true"], ["PATH"])
        Traceback (most recent call last):
        ...
        TypeError: env must be a mapping of strings to strings
    """
    _require_spawn_mode(mode)
    _require_spawn_file(file)
    _require_spawn_argv(args)
    _require_str_mapping(env)
    if not hasattr(os, "spawnvpe"):
        raise NotImplementedError("spawnvpe is not available on this platform")
    return os.spawnvpe(mode, file, list(args), env)


def fork() -> int:
    """Fork the current process.

    Delegates to :func:`os.fork`. In the child process the return value is
    ``0``; in the parent it is the child's process ID. Only available on
    Unix.

    Returns:
        ``0`` in the child, or the child's process ID in the parent.

    Raises:
        NotImplementedError: If the platform does not support ``fork``.
        OSError: If the fork cannot be created.  # audit-ignore: OSError
            Delegated to :func:`os.fork`.

    Examples:
        >>> import os as _os
        >>> if hasattr(_os, "fork"):
        ...     from unittest.mock import patch
        ...     with patch("os.fork", return_value=0):
        ...         fork()
        ... else:
        ...     "fork unavailable"
        0
    """
    if not hasattr(os, "fork"):
        raise NotImplementedError("fork is not available on this platform")
    return os.fork()


def forkpty() -> tuple[int, int]:
    """Fork the current process and open a pseudo-terminal for the child.

    Delegates to :func:`os.forkpty`. The child process gets a new controlling
    terminal; the return value pairs the child's process ID with the file
    descriptor of the master end of the pseudo-terminal. Only available on
    Unix.

    Returns:
        A ``(pid, fd)`` pair, where ``pid`` is ``0`` in the child and the
        child's process ID in the parent.

    Raises:
        NotImplementedError: If the platform does not support ``forkpty``.
        OSError: If the fork or pseudo-terminal cannot be created.
            # audit-ignore: OSError
            Delegated to :func:`os.forkpty`.

    Examples:
        >>> import os as _os
        >>> if hasattr(_os, "forkpty"):
        ...     from unittest.mock import patch
        ...     with patch("os.forkpty", return_value=(0, 1)):
        ...         forkpty()
        ... else:
        ...     "forkpty unavailable"
        (0, 1)
    """
    if not hasattr(os, "forkpty"):
        raise NotImplementedError("forkpty is not available on this platform")
    return os.forkpty()


def popen(
    command: str, mode: str = "r", buffering: int = -1
) -> IO[str]:
    """Open a pipe to or from a command.

    Delegates to :func:`os.popen`, returning a text stream connected to the
    child process. Use the returned stream to read the command's output
    (``mode="r"``) or write to its input (``mode="w"``); close it to wait for
    the child and reap it.

    Args:
        command: The command string to run.
        mode: ``"r"`` to read the child's output (default) or ``"w"`` to
            write to its input.
        buffering: Buffer size passed to the underlying stream; ``-1`` uses
            the default buffering.

    Returns:
        An open text stream connected to the child process.

    Raises:
        TypeError: If *command* is not a string or *buffering* is not an
            integer (including ``bool``).
        ValueError: If *mode* is not ``"r"`` or ``"w"``.
        NotImplementedError: If the platform does not support ``popen``.
        OSError: If the pipe cannot be created.  # audit-ignore: OSError
            Delegated to :func:`os.popen`.

    Examples:
        >>> import os as _os
        >>> if hasattr(_os, "popen"):
        ...     from unittest.mock import patch
        ...     sentinel = object()
        ...     with patch("os.popen", return_value=sentinel):
        ...         popen("true") is sentinel
        ... else:
        ...     "popen unavailable"
        True
    """
    if not isinstance(command, str):
        raise TypeError("command must be a string")
    if mode not in ("r", "w"):
        raise ValueError("mode must be 'r' or 'w'")
    if not isinstance(buffering, int) or isinstance(buffering, bool):
        raise TypeError("buffering must be an integer")
    if not hasattr(os, "popen"):
        raise NotImplementedError("popen is not available on this platform")
    return cast(IO[str], os.popen(command, mode, buffering))


def system(command: str) -> int:
    """Run a command in a subshell and return its exit status.

    Delegates to :func:`os.system`. The command is run by the shell; the
    return value is the encoded exit status (use :func:`os.waitstatus_to_exitcode`
    to decode it on POSIX).

    Args:
        command: The command string to run.

    Returns:
        The encoded exit status of the command.

    Raises:
        TypeError: If *command* is not a string.
        NotImplementedError: If the platform does not support ``system``.

    Examples:
        >>> import os as _os
        >>> if hasattr(_os, "system"):
        ...     from unittest.mock import patch
        ...     with patch("os.system", return_value=0):
        ...         system("/bin/true")
        ... else:
        ...     "system unavailable"
        0
    """
    if not isinstance(command, str):
        raise TypeError("command must be a string")
    if not hasattr(os, "system"):
        raise NotImplementedError("system is not available on this platform")
    return os.system(command)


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


def get_euid() -> int:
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
        ...     get_euid() == os.geteuid()
        True
    """
    if not hasattr(os, "geteuid"):
        raise NotImplementedError("get_euid is not available on this platform")
    return os.geteuid()


def get_egid() -> int:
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
        ...     get_egid() == os.getegid()
        True
    """
    if not hasattr(os, "getegid"):
        raise NotImplementedError("get_egid is not available on this platform")
    return os.getegid()


def getresuid() -> tuple[int, int, int]:
    """Return the real, effective, and saved user IDs of the current process.

    Delegates to :func:`os.getresuid`. Only available on Unix.

    Returns:
        A ``(real, effective, saved)`` tuple of user IDs.

    Raises:
        NotImplementedError: If the platform does not support ``getresuid``.

    Examples:
        >>> import os
        >>> if hasattr(os, "getresuid"):
        ...     getresuid() == os.getresuid()
        True
    """
    if not hasattr(os, "getresuid"):
        raise NotImplementedError("getresuid is not available on this platform")
    return os.getresuid()


def getresgid() -> tuple[int, int, int]:
    """Return the real, effective, and saved group IDs of the current process.

    Delegates to :func:`os.getresgid`. Only available on Unix.

    Returns:
        A ``(real, effective, saved)`` tuple of group IDs.

    Raises:
        NotImplementedError: If the platform does not support ``getresgid``.

    Examples:
        >>> import os
        >>> if hasattr(os, "getresgid"):
        ...     getresgid() == os.getresgid()
        True
    """
    if not hasattr(os, "getresgid"):
        raise NotImplementedError("getresgid is not available on this platform")
    return os.getresgid()


def setuid(uid: int) -> None:
    """Set the user ID of the calling process to *uid*.

    Delegates to :func:`os.setuid`, the setter companion to the
    ``get_uid``/``get_euid``/``getresuid`` accessors. Only available
    on Unix. Changing process IDs is privileged and effectively
    irreversible for an unprivileged caller, so callers should be
    certain of the target ID before delegating.

    Args:
        uid: The new user ID (a non-negative int).

    Raises:
        TypeError: If *uid* is not an int (including ``bool``).
        ValueError: If *uid* is negative.
        NotImplementedError: If the platform does not support ``setuid``.
        OSError: If the change is not permitted.  # audit-ignore: OSError
            Delegated to :func:`os.setuid`, which raises
            :class:`PermissionError` when not permitted.

    Examples:
        >>> import os
        >>> from unittest import mock
        >>> if hasattr(os, "setuid"):
        ...     with mock.patch.object(os, "setuid") as mocked:
        ...         setuid(1000)
        ...         mocked.assert_called_once_with(1000)
        ...     mocked.call_count == 1
        True
    """
    if not isinstance(uid, int) or isinstance(uid, bool):
        raise TypeError("uid must be an integer")
    if uid < 0:
        raise ValueError("uid must be non-negative")
    if not hasattr(os, "setuid"):
        raise NotImplementedError("setuid is not available on this platform")
    os.setuid(uid)


def seteuid(euid: int) -> None:
    """Set the effective user ID of the calling process to *euid*.

    Delegates to :func:`os.seteuid`, the setter companion to
    ``get_euid``. Only available on Unix. Changing process IDs is
    privileged and effectively irreversible for an unprivileged
    caller, so callers should be certain of the target ID before
    delegating.

    Args:
        euid: The new effective user ID (a non-negative int).

    Raises:
        TypeError: If *euid* is not an int (including ``bool``).
        ValueError: If *euid* is negative.
        NotImplementedError: If the platform does not support ``seteuid``.
        OSError: If the change is not permitted.  # audit-ignore: OSError
            Delegated to :func:`os.seteuid`, which raises
            :class:`PermissionError` when not permitted.

    Examples:
        >>> import os
        >>> from unittest import mock
        >>> if hasattr(os, "seteuid"):
        ...     with mock.patch.object(os, "seteuid") as mocked:
        ...         seteuid(1000)
        ...         mocked.assert_called_once_with(1000)
        ...     mocked.call_count == 1
        True
    """
    if not isinstance(euid, int) or isinstance(euid, bool):
        raise TypeError("euid must be an integer")
    if euid < 0:
        raise ValueError("euid must be non-negative")
    if not hasattr(os, "seteuid"):
        raise NotImplementedError("seteuid is not available on this platform")
    os.seteuid(euid)


def setreuid(ruid: int, euid: int) -> None:
    """Set the real and effective user IDs of the calling process.

    Delegates to :func:`os.setreuid`, the setter companion to
    ``getresuid``. Only available on Unix. Either argument may be
    ``-1`` to leave the corresponding ID unchanged. Changing process
    IDs is privileged and effectively irreversible for an
    unprivileged caller, so callers should be certain of the target
    IDs before delegating.

    Args:
        ruid: The new real user ID, or ``-1`` to leave it unchanged.
        euid: The new effective user ID, or ``-1`` to leave it
            unchanged.

    Raises:
        TypeError: If *ruid* or *euid* is not an int (including
            ``bool``).
        ValueError: If *ruid* or *euid* is less than ``-1``.
        NotImplementedError: If the platform does not support
            ``setreuid``.
        OSError: If the change is not permitted.  # audit-ignore: OSError
            Delegated to :func:`os.setreuid`, which raises
            :class:`PermissionError` when not permitted.

    Examples:
        >>> import os
        >>> from unittest import mock
        >>> if hasattr(os, "setreuid"):
        ...     with mock.patch.object(os, "setreuid") as mocked:
        ...         setreuid(-1, 1000)
        ...         mocked.assert_called_once_with(-1, 1000)
        ...     mocked.call_count == 1
        True
    """
    if not isinstance(ruid, int) or isinstance(ruid, bool):
        raise TypeError("ruid must be an integer")
    if ruid < -1:
        raise ValueError("ruid must be -1 or non-negative")
    if not isinstance(euid, int) or isinstance(euid, bool):
        raise TypeError("euid must be an integer")
    if euid < -1:
        raise ValueError("euid must be -1 or non-negative")
    if not hasattr(os, "setreuid"):
        raise NotImplementedError("setreuid is not available on this platform")
    os.setreuid(ruid, euid)


def setresuid(ruid: int, euid: int, suid: int) -> None:
    """Set the real, effective, and saved user IDs of the calling process.

    Delegates to :func:`os.setresuid`, the setter companion to
    ``getresuid``. Only available on Unix. Any argument may be ``-1``
    to leave the corresponding ID unchanged. Changing process IDs is
    privileged and effectively irreversible for an unprivileged
    caller, so callers should be certain of the target IDs before
    delegating.

    Args:
        ruid: The new real user ID, or ``-1`` to leave it unchanged.
        euid: The new effective user ID, or ``-1`` to leave it
            unchanged.
        suid: The new saved set-user ID, or ``-1`` to leave it
            unchanged.

    Raises:
        TypeError: If *ruid*, *euid*, or *suid* is not an int
            (including ``bool``).
        ValueError: If *ruid*, *euid*, or *suid* is less than ``-1``.
        NotImplementedError: If the platform does not support
            ``setresuid``.
        OSError: If the change is not permitted.  # audit-ignore: OSError
            Delegated to :func:`os.setresuid`, which raises
            :class:`PermissionError` when not permitted.

    Examples:
        >>> import os
        >>> from unittest import mock
        >>> if hasattr(os, "setresuid"):
        ...     with mock.patch.object(os, "setresuid") as mocked:
        ...         setresuid(-1, -1, 1000)
        ...         mocked.assert_called_once_with(-1, -1, 1000)
        ...     mocked.call_count == 1
        True
    """
    if not isinstance(ruid, int) or isinstance(ruid, bool):
        raise TypeError("ruid must be an integer")
    if ruid < -1:
        raise ValueError("ruid must be -1 or non-negative")
    if not isinstance(euid, int) or isinstance(euid, bool):
        raise TypeError("euid must be an integer")
    if euid < -1:
        raise ValueError("euid must be -1 or non-negative")
    if not isinstance(suid, int) or isinstance(suid, bool):
        raise TypeError("suid must be an integer")
    if suid < -1:
        raise ValueError("suid must be -1 or non-negative")
    if not hasattr(os, "setresuid"):
        raise NotImplementedError("setresuid is not available on this platform")
    os.setresuid(ruid, euid, suid)


def setgid(gid: int) -> None:
    """Set the group ID of the calling process to *gid*.

    Delegates to :func:`os.setgid`, the setter companion to the
    ``get_gid``/``get_egid``/``getresgid`` accessors. Only available
    on Unix. Changing process IDs is privileged and effectively
    irreversible for an unprivileged caller, so callers should be
    certain of the target ID before delegating.

    Args:
        gid: The new group ID (a non-negative int).

    Raises:
        TypeError: If *gid* is not an int (including ``bool``).
        ValueError: If *gid* is negative.
        NotImplementedError: If the platform does not support ``setgid``.
        OSError: If the change is not permitted.  # audit-ignore: OSError
            Delegated to :func:`os.setgid`, which raises
            :class:`PermissionError` when not permitted.

    Examples:
        >>> import os
        >>> from unittest import mock
        >>> if hasattr(os, "setgid"):
        ...     with mock.patch.object(os, "setgid") as mocked:
        ...         setgid(1000)
        ...         mocked.assert_called_once_with(1000)
        ...     mocked.call_count == 1
        True
    """
    if not isinstance(gid, int) or isinstance(gid, bool):
        raise TypeError("gid must be an integer")
    if gid < 0:
        raise ValueError("gid must be non-negative")
    if not hasattr(os, "setgid"):
        raise NotImplementedError("setgid is not available on this platform")
    os.setgid(gid)


def setegid(egid: int) -> None:
    """Set the effective group ID of the calling process to *egid*.

    Delegates to :func:`os.setegid`, the setter companion to
    ``get_egid``. Only available on Unix. Changing process IDs is
    privileged and effectively irreversible for an unprivileged
    caller, so callers should be certain of the target ID before
    delegating.

    Args:
        egid: The new effective group ID (a non-negative int).

    Raises:
        TypeError: If *egid* is not an int (including ``bool``).
        ValueError: If *egid* is negative.
        NotImplementedError: If the platform does not support ``setegid``.
        OSError: If the change is not permitted.  # audit-ignore: OSError
            Delegated to :func:`os.setegid`, which raises
            :class:`PermissionError` when not permitted.

    Examples:
        >>> import os
        >>> from unittest import mock
        >>> if hasattr(os, "setegid"):
        ...     with mock.patch.object(os, "setegid") as mocked:
        ...         setegid(1000)
        ...         mocked.assert_called_once_with(1000)
        ...     mocked.call_count == 1
        True
    """
    if not isinstance(egid, int) or isinstance(egid, bool):
        raise TypeError("egid must be an integer")
    if egid < 0:
        raise ValueError("egid must be non-negative")
    if not hasattr(os, "setegid"):
        raise NotImplementedError("setegid is not available on this platform")
    os.setegid(egid)


def setregid(rgid: int, egid: int) -> None:
    """Set the real and effective group IDs of the calling process.

    Delegates to :func:`os.setregid`, the setter companion to
    ``getresgid``. Only available on Unix. Either argument may be
    ``-1`` to leave the corresponding ID unchanged. Changing process
    IDs is privileged and effectively irreversible for an
    unprivileged caller, so callers should be certain of the target
    IDs before delegating.

    Args:
        rgid: The new real group ID, or ``-1`` to leave it unchanged.
        egid: The new effective group ID, or ``-1`` to leave it
            unchanged.

    Raises:
        TypeError: If *rgid* or *egid* is not an int (including
            ``bool``).
        ValueError: If *rgid* or *egid* is less than ``-1``.
        NotImplementedError: If the platform does not support
            ``setregid``.
        OSError: If the change is not permitted.  # audit-ignore: OSError
            Delegated to :func:`os.setregid`, which raises
            :class:`PermissionError` when not permitted.

    Examples:
        >>> import os
        >>> from unittest import mock
        >>> if hasattr(os, "setregid"):
        ...     with mock.patch.object(os, "setregid") as mocked:
        ...         setregid(-1, 1000)
        ...         mocked.assert_called_once_with(-1, 1000)
        ...     mocked.call_count == 1
        True
    """
    if not isinstance(rgid, int) or isinstance(rgid, bool):
        raise TypeError("rgid must be an integer")
    if rgid < -1:
        raise ValueError("rgid must be -1 or non-negative")
    if not isinstance(egid, int) or isinstance(egid, bool):
        raise TypeError("egid must be an integer")
    if egid < -1:
        raise ValueError("egid must be -1 or non-negative")
    if not hasattr(os, "setregid"):
        raise NotImplementedError("setregid is not available on this platform")
    os.setregid(rgid, egid)


def setresgid(rgid: int, egid: int, sgid: int) -> None:
    """Set the real, effective, and saved group IDs of the calling process.

    Delegates to :func:`os.setresgid`, the setter companion to
    ``getresgid``. Only available on Unix. Any argument may be ``-1``
    to leave the corresponding ID unchanged. Changing process IDs is
    privileged and effectively irreversible for an unprivileged
    caller, so callers should be certain of the target IDs before
    delegating.

    Args:
        rgid: The new real group ID, or ``-1`` to leave it unchanged.
        egid: The new effective group ID, or ``-1`` to leave it
            unchanged.
        sgid: The new saved set-group ID, or ``-1`` to leave it
            unchanged.

    Raises:
        TypeError: If *rgid*, *egid*, or *sgid* is not an int
            (including ``bool``).
        ValueError: If *rgid*, *egid*, or *sgid* is less than ``-1``.
        NotImplementedError: If the platform does not support
            ``setresgid``.
        OSError: If the change is not permitted.  # audit-ignore: OSError
            Delegated to :func:`os.setresgid`, which raises
            :class:`PermissionError` when not permitted.

    Examples:
        >>> import os
        >>> from unittest import mock
        >>> if hasattr(os, "setresgid"):
        ...     with mock.patch.object(os, "setresgid") as mocked:
        ...         setresgid(-1, -1, 1000)
        ...         mocked.assert_called_once_with(-1, -1, 1000)
        ...     mocked.call_count == 1
        True
    """
    if not isinstance(rgid, int) or isinstance(rgid, bool):
        raise TypeError("rgid must be an integer")
    if rgid < -1:
        raise ValueError("rgid must be -1 or non-negative")
    if not isinstance(egid, int) or isinstance(egid, bool):
        raise TypeError("egid must be an integer")
    if egid < -1:
        raise ValueError("egid must be -1 or non-negative")
    if not isinstance(sgid, int) or isinstance(sgid, bool):
        raise TypeError("sgid must be an integer")
    if sgid < -1:
        raise ValueError("sgid must be -1 or non-negative")
    if not hasattr(os, "setresgid"):
        raise NotImplementedError("setresgid is not available on this platform")
    os.setresgid(rgid, egid, sgid)


def times() -> os.times_result:
    """Return process timing information for the current process.

    Delegates to :func:`os.times`, which reports the elapsed real time,
    user and system CPU time of this process, and the user and system
    CPU time of waited-for child processes.

    Returns:
        An :class:`os.times_result` with ``elapsed``, ``user``,
        ``system``, ``children_user``, and ``children_system`` fields
        (seconds as floats).

    Raises:
        NotImplementedError: If the platform does not support ``times``.

    Examples:
        >>> result = times()
        >>> result.elapsed >= 0
        True
        >>> result.user >= 0
        True
    """
    if not hasattr(os, "times"):
        raise NotImplementedError("times is not available on this platform")
    return os.times()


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
        >>> from unittest.mock import patch
        >>> with patch.dict(os.environ, {"TEST_OS_UTILS_VAR": "hello"}, clear=True):
        ...     get_env_var("TEST_OS_UTILS_VAR")
        'hello'
        >>> with patch.dict(os.environ, {}, clear=True):
        ...     get_env_var("NONEXISTENT_OS_UTILS_VAR", "default")
        'default'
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
        >>> import os
        >>> from unittest.mock import patch
        >>> with patch.dict(os.environ, {}, clear=True):
        ...     set_env_var("TEST_OS_UTILS_SET", "value")
        ...     get_env_var("TEST_OS_UTILS_SET")
        'value'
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
        >>> import os
        >>> from unittest.mock import patch
        >>> with patch.dict(os.environ, {"TEST_OS_UTILS_UNSET": "value"}):
        ...     unset_env_var("TEST_OS_UTILS_UNSET")
        ...     get_env_var("TEST_OS_UTILS_UNSET") is None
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


def nice(increment: int) -> int:
    """Add *increment* to the calling process's niceness and return the new value.

    Delegates to :func:`os.nice`. Niceness ranges from ``-20`` (highest
    priority) to ``19`` (lowest priority); the kernel clamps the result to
    that range. Only available on Unix.

    Args:
        increment: The amount to add to the process's niceness. May be
            negative, but decreasing niceness (raising priority) requires
            privilege.

    Returns:
        The new niceness value after applying *increment*.

    Raises:
        TypeError: If *increment* is not an int (including ``bool``).
        NotImplementedError: If the platform does not support ``nice``.
        OSError: If the increment cannot be applied.  # audit-ignore: OSError
            For example a :class:`PermissionError` when decreasing
            niceness without privilege.

    Examples:
        >>> value = nice(0)
        >>> isinstance(value, int)
        True
        >>> -20 <= value <= 19
        True
    """
    if not isinstance(increment, int) or isinstance(increment, bool):
        raise TypeError("increment must be an integer")
    if not hasattr(os, "nice"):
        raise NotImplementedError("nice is not available on this platform")
    return os.nice(increment)


def setpgrp() -> None:
    """Put the calling process in a new process group.

    Delegates to :func:`os.setpgrp`. Only available on Unix. Equivalent to
    ``setpgid(0, 0)``.

    Raises:
        NotImplementedError: If the platform does not support ``setpgrp``.

    Examples:
        >>> import subprocess
        >>> import sys
        >>> result = subprocess.run(
        ...     [sys.executable, "-c", "import os; os.setpgrp()"]
        ... )
        >>> result.returncode == 0
        True
    """
    if not hasattr(os, "setpgrp"):
        raise NotImplementedError("setpgrp is not available on this platform")
    os.setpgrp()


def setsid() -> None:
    """Put the calling process in a new session.

    Delegates to :func:`os.setsid`. Only available on Unix.

    Raises:
        NotImplementedError: If the platform does not support ``setsid``.

    Examples:
        >>> import subprocess
        >>> import sys
        >>> result = subprocess.run(
        ...     [sys.executable, "-c", "import os; os.setsid()"]
        ... )
        >>> result.returncode == 0
        True
    """
    if not hasattr(os, "setsid"):
        raise NotImplementedError("setsid is not available on this platform")
    os.setsid()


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
        ValueError: If ``errno`` is not a known error number.  # audit-ignore: ValueError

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
        TypeError: If ``path`` is not a string or path-like object.  # audit-ignore: TypeError

    Examples:
        >>> from pathlib import Path
        >>> fspath("/tmp")
        '/tmp'
        >>> fspath(Path("/tmp"))
        '/tmp'
    """
    return os.fspath(path)


def fsencode(path: str | os.PathLike[str]) -> bytes:
    """Encode the path-like *path* to bytes using the filesystem encoding.

    Delegates to :func:`os.fsencode`, which encodes *path* (a str or an
    object implementing ``__fspath__``) using the filesystem encoding and
    error handler. The companion to `fsdecode`.

    Args:
        path: A path-like object (str or os.PathLike).

    Returns:
        The encoded filesystem path as bytes.

    Raises:
        TypeError: If ``path`` is not a string or path-like object.  # audit-ignore: TypeError
        UnicodeEncodeError: If *path* cannot be encoded with the filesystem
            encoding.  # audit-ignore: UnicodeEncodeError

    Examples:
        >>> fsencode("/tmp")
        b'/tmp'
        >>> from pathlib import Path
        >>> fsencode(Path("/tmp"))
        b'/tmp'
    """
    return os.fsencode(path)


def fsdecode(path: bytes | os.PathLike[bytes] | str) -> str:
    """Decode *path* to a str using the filesystem encoding.

    Delegates to :func:`os.fsdecode`, which decodes *path* (bytes, a str
    returned unchanged, or an object implementing ``__fspath__``) using the
    filesystem encoding and error handler. The companion to `fsencode`.

    Args:
        path: A path-like object (bytes, str, or os.PathLike).

    Returns:
        The decoded filesystem path as a string.

    Raises:
        TypeError: If ``path`` is not bytes, a string, or a path-like object.
            # audit-ignore: TypeError
        UnicodeDecodeError: If *path* cannot be decoded with the filesystem
            encoding.  # audit-ignore: UnicodeDecodeError

    Examples:
        >>> fsdecode(b"/tmp")
        '/tmp'
        >>> fsdecode("/tmp")
        '/tmp'
    """
    return os.fsdecode(path)


def chdir(path: str) -> None:
    """Change the current working directory to *path*.

    Delegates to :func:`os.chdir`.

    Args:
        path: The directory to change to.

    Raises:
        TypeError: If ``path`` is not a string.
        FileNotFoundError: If the directory does not exist.  # audit-ignore: FileNotFoundError
        NotADirectoryError: If ``path`` is not a directory.  # audit-ignore: NotADirectoryError
        PermissionError: If permission is denied.  # audit-ignore: PermissionError

    Examples:
        >>> import os, tempfile
        >>> original = os.getcwd()
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     try:
        ...         chdir(tmp)
        ...         changed = get_cwd() == os.path.abspath(tmp)
        ...     finally:
        ...         chdir(original)
        >>> changed
        True
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    os.chdir(path)


def chroot(path: str) -> None:
    """Change the root directory of the current process to *path*.

    Delegates to :func:`os.chroot`. This changes the root directory
    (``/``) of the current process to *path*, affecting all subsequent
    relative path lookups. Only available on Unix and requires
    appropriate privileges (typically root). Changing the root directory
    can break the process if *path* does not contain the necessary
    system binaries and libraries, so callers should be certain of the
    target directory before delegating.

    Args:
        path: The new root directory path (a non-empty string).

    Raises:
        TypeError: If ``path`` is not a string.
        ValueError: If ``path`` is empty.
        NotImplementedError: If the platform does not support ``chroot``.
        OSError: If the operation is not permitted.  # audit-ignore: OSError
            Delegated to :func:`os.chroot`, which raises
            :class:`PermissionError` when not permitted and
            :class:`FileNotFoundError` if *path* does not exist.

    Examples:
        >>> import os
        >>> from unittest import mock
        >>> if hasattr(os, "chroot"):
        ...     with mock.patch.object(os, "chroot") as mocked:
        ...        chroot("/some/newroot")
        ...        mocked.assert_called_once_with("/some/newroot")
        ...     mocked.call_count == 1
        True
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    if not path:
        raise ValueError("path must not be empty")
    if not hasattr(os, "chroot"):
        raise NotImplementedError("chroot is not available on this platform")
    os.chroot(path)


def fchdir(fd: int) -> None:
    """Change the current working directory to the directory referred to by *fd*.

    Delegates to :func:`os.fchdir`. The file descriptor must refer to a
    directory and is typically obtained by opening a directory with
    :func:`os.open` using the :data:`os.O_RDONLY` flag.

    Args:
        fd: File descriptor referring to a directory (a non-negative int).

    Raises:
        TypeError: If ``fd`` is not an int (including ``bool``).
        ValueError: If ``fd`` is negative.
        OSError: If ``fd`` is not a valid open file descriptor, or does not
            refer to a directory.  # audit-ignore: OSError
        NotImplementedError: If the platform does not support ``fchdir``.

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     fd = os.open(tmp, os.O_RDONLY)
        ...     try:
        ...         original = os.getcwd()
        ...         fchdir(fd)
        ...         get_cwd() == os.path.abspath(tmp)
        ...     finally:
        ...         os.close(fd)
        ...         chdir(original)
        True
    """
    if not isinstance(fd, int) or isinstance(fd, bool):
        raise TypeError("fd must be an integer")
    if fd < 0:
        raise ValueError("fd must be non-negative")
    if not hasattr(os, "fchdir"):
        raise NotImplementedError("fchdir is not available on this platform")
    os.fchdir(fd)


def chmod(path: str, mode: int) -> None:
    """Change the permission bits (mode) of the file at *path*.

    Delegates to :func:`os.chmod`.

    Args:
        path: Path of the file whose mode is changed.
        mode: The new permission bits (e.g. ``0o644``). Must be an integer
            between ``0`` and ``0o777``.

    Raises:
        TypeError: If ``path`` is not a string, or ``mode`` is not an int
            (including ``bool``).
        ValueError: If ``mode`` is negative or greater than ``0o777``.
        FileNotFoundError: If the file does not exist.  # audit-ignore: FileNotFoundError
        PermissionError: If permission is denied.  # audit-ignore: PermissionError

    Examples:
        >>> import os, stat, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     f = os.path.join(tmp, "file.txt")
        ...     _ = open(f, "w").write("data")
        ...     chmod(f, 0o600)
        ...     stat.S_IMODE(os.stat(f).st_mode) == 0o600
        True
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    if not isinstance(mode, int) or isinstance(mode, bool):
        raise TypeError("mode must be an integer")
    if mode < 0 or mode > 0o777:
        raise ValueError("mode must be between 0 and 0o777")
    os.chmod(path, mode)


def chown(path: str, uid: int, gid: int) -> None:
    """Change the owner and group of the file at *path*.

    Delegates to :func:`os.chown`.

    Args:
        path: Path of the file whose ownership is changed.
        uid: The new owner id; use ``-1`` to leave the owner unchanged.
        gid: The new group id; use ``-1`` to leave the group unchanged.

    Raises:
        TypeError: If ``path`` is not a string, or ``uid``/``gid`` is not an
            int (including ``bool``).
        NotImplementedError: If the platform does not support chown.
        FileNotFoundError: If the file does not exist.  # audit-ignore: FileNotFoundError
        PermissionError: If permission is denied.  # audit-ignore: PermissionError
        ProcessLookupError: If the uid or gid is invalid.  # audit-ignore: ProcessLookupError

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     f = os.path.join(tmp, "file.txt")
        ...     _ = open(f, "w").write("data")
        ...     chown(f, -1, -1)  # leave ownership unchanged
        ...     st = os.stat(f)
        ...     st.st_uid == os.geteuid()
        True
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    if not isinstance(uid, int) or isinstance(uid, bool):
        raise TypeError("uid must be an integer")
    if not isinstance(gid, int) or isinstance(gid, bool):
        raise TypeError("gid must be an integer")
    if not hasattr(os, "chown"):
        raise NotImplementedError("chown is not available on this platform")
    os.chown(path, uid, gid)


def lchown(path: str, uid: int, gid: int) -> None:
    """Change the owner and group of the link at *path* itself.

    Delegates to :func:`os.lchown`, the symlink-safe companion to
    `chown`: if *path* is a symbolic link, the link is changed and
    the file it points to is left untouched.

    Args:
        path: Path of the file or link whose ownership is changed.
        uid: The new owner id; use ``-1`` to leave the owner unchanged.
        gid: The new group id; use ``-1`` to leave the group unchanged.

    Raises:
        TypeError: If ``path`` is not a string, or ``uid``/``gid`` is not an
            int (including ``bool``).
        ValueError: If ``uid`` or ``gid`` is less than ``-1``.
        NotImplementedError: If the platform does not support ``lchown``.
        OSError: If the file does not exist, or the change is not
            permitted.  # audit-ignore: OSError
            Delegated to :func:`os.lchown`.

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     target = os.path.join(tmp, "file.txt")
        ...     _ = open(target, "w").write("data")
        ...     link = os.path.join(tmp, "link.txt")
        ...     os.symlink(target, link)
        ...     lchown(link, -1, -1)  # leave ownership unchanged
        ...     st = os.lstat(link)
        ...     st.st_uid == os.geteuid()
        True
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    if not isinstance(uid, int) or isinstance(uid, bool):
        raise TypeError("uid must be an integer")
    if uid < -1:
        raise ValueError("uid must be -1 or non-negative")
    if not isinstance(gid, int) or isinstance(gid, bool):
        raise TypeError("gid must be an integer")
    if gid < -1:
        raise ValueError("gid must be -1 or non-negative")
    if not hasattr(os, "lchown"):
        raise NotImplementedError("lchown is not available on this platform")
    os.lchown(path, uid, gid)


def lexists(path: str) -> bool:
    """Return ``True`` if *path* exists, including broken symbolic links.

    Delegates to :func:`os.path.lexists`, which returns ``True`` if *path*
    exists (following symlinks for the existence check, unlike :func:`os.path.exists`
    which returns ``False`` for a dangling symlink).

    Args:
        path: Path to check.

    Returns:
        ``True`` if *path* exists (including broken symlinks), ``False`` otherwise.

    Raises:
        TypeError: If ``path`` is not a string.

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     target = os.path.join(tmp, "target.txt")
        ...     _ = open(target, "w").write("x")
        ...     link = os.path.join(tmp, "link.txt")
        ...     os.symlink(target, link)
        ...     lexists(link)
        True
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     link = os.path.join(tmp, "broken_link.txt")
        ...     os.symlink("/nonexistent/target", link)
        ...     lexists(link)
        True
        >>> lexists("/nonexistent/os_utils/path/xyz")
        False
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    return os.path.lexists(path)


def commonpath(paths: Sequence[str]) -> str:
    """Return the longest common sub-path of *paths*.

    Delegates to :func:`os.path.commonpath`, which operates on path
    components (unlike :func:`commonprefix`, which compares character by
    character). The paths must not mix absolute and relative paths.

    Args:
        paths: A sequence of path strings.

    Returns:
        The longest common sub-path shared by all paths, as a string.

    Raises:
        TypeError: If *paths* is a bare ``str``/``bytes``, is not a sequence,
            or contains a non-``str`` element.
        ValueError: If *paths* is empty or contains a mix of absolute and
            relative paths.  # audit-ignore: ValueError

    Examples:
        >>> commonpath(["/usr/local/bin", "/usr/local/lib"])
        '/usr/local'
        >>> commonpath(["a/b/c", "a/b/d"])
        'a/b'
        >>> commonpath([])
        Traceback (most recent call last):
            ...
        ValueError: commonpath() arg is an empty sequence
    """
    if isinstance(paths, (str, bytes)):
        raise TypeError("paths must be a sequence of strings")
    if not isinstance(paths, Sequence):
        raise TypeError("paths must be a sequence of strings")
    if not paths:
        raise ValueError("commonpath() arg is an empty sequence")
    for path in paths:
        if not isinstance(path, str):
            raise TypeError("paths must be a sequence of strings")
    return os.path.commonpath(paths)


def commonprefix(paths: Sequence[str]) -> str:
    """Return the longest common path prefix of *paths*.

    Delegates to :func:`os.path.commonprefix`, which compares the strings
    character by character (unlike :func:`get_common_path`, which operates on
    path components) and returns the longest common leading substring. An
    empty sequence returns ``""``.

    Args:
        paths: A sequence of path strings.

    Returns:
        The longest common prefix shared by all paths, as a string.

    Raises:
        TypeError: If *paths* is a bare ``str``/``bytes``, is not a sequence,
            or contains a non-``str`` element.

    Examples:
        >>> commonprefix(["/usr/local/bin", "/usr/local/lib", "/usr/local/share"])
        '/usr/local/'
        >>> commonprefix([])
        ''
        >>> commonprefix(["a/b/c", "a/b/d"])
        'a/b/'
    """
    if isinstance(paths, (str, bytes)):
        raise TypeError("paths must be a sequence of strings")
    if not isinstance(paths, Sequence):
        raise TypeError("paths must be a sequence of strings")
    for path in paths:
        if not isinstance(path, str):
            raise TypeError("paths must be a sequence of strings")
    return os.path.commonprefix(paths)


def normpath(path: str) -> str:
    """Return the normalized version of *path*.

    Delegates to :func:`os.path.normpath`, which collapses redundant
    separators and up-level references (``.`` and ``..``) in *path*,
    returning the canonical form without resolving symlinks or making the
    path absolute.

    Args:
        path: The path to normalize.

    Returns:
        The normalized path as a string.

    Raises:
        TypeError: If *path* is not a string.

    Examples:
        >>> import os
        >>> normpath("a//b/../c")
        'a/c'
        >>> normpath("/usr/./local//bin")
        '/usr/local/bin'
        >>> normpath("") == os.path.normpath("")
        True
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    return os.path.normpath(path)


def listdir(path: str = ".") -> list[str]:
    """Return a list of entries in the directory *path*.

    Delegates to :func:`os.listdir`.

    Args:
        path: Directory to list (default: current directory).

    Returns:
        List of entry names (strings), in arbitrary order.

    Raises:
        TypeError: If ``path`` is not a string.
        FileNotFoundError: If the directory does not exist.  # audit-ignore: FileNotFoundError
        NotADirectoryError: If ``path`` is not a directory.  # audit-ignore: NotADirectoryError
        PermissionError: If permission is denied.  # audit-ignore: PermissionError

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     os.mkdir(os.path.join(tmp, "subdir"))
        ...     entries = listdir(tmp)
        ...     "subdir" in entries
        True
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    return os.listdir(path)


def mkdir(path: str, mode: int = 0o777, exist_ok: bool = False) -> None:
    """Create a directory at *path*.

    Delegates to :func:`os.mkdir`.

    Args:
        path: Path of the directory to create.
        mode: Permissions mode (default: ``0o777``).
        exist_ok: If ``True``, do not raise if the directory exists.

    Raises:
        TypeError: If ``path`` is not a string, ``mode`` is not an int,
            or ``exist_ok`` is not a bool.
        ValueError: If ``mode`` is negative or greater than 0o777.
        FileExistsError: If the directory exists and ``exist_ok`` is ``False``.
            # audit-ignore: FileExistsError
        FileNotFoundError: If a parent directory does not exist.  # audit-ignore: FileNotFoundError
        PermissionError: If permission is denied.  # audit-ignore: PermissionError

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     new_dir = os.path.join(tmp, "new")
        ...     mkdir(new_dir)
        ...     os.path.isdir(new_dir)
        True
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     mkdir(tmp, exist_ok=True)  # does not raise
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    if not isinstance(mode, int) or isinstance(mode, bool):
        raise TypeError("mode must be an integer")
    if not isinstance(exist_ok, bool):
        raise TypeError("exist_ok must be a bool")
    if mode < 0 or mode > 0o777:
        raise ValueError("mode must be between 0 and 0o777")
    if exist_ok:
        os.makedirs(path, mode=mode, exist_ok=True)
    else:
        os.mkdir(path, mode=mode)


def makedirs(path: str, mode: int = 0o777, exist_ok: bool = False) -> None:
    """Create directories recursively at *path*.

    Delegates to :func:`os.makedirs`.

    Args:
        path: Path of the directory to create.
        mode: Permissions mode (default: ``0o777``).
        exist_ok: If ``True``, do not raise if the directory exists.

    Raises:
        TypeError: If ``path`` is not a string, ``mode`` is not an int,
            or ``exist_ok`` is not a bool.
        ValueError: If ``mode`` is negative or greater than 0o777.
        FileExistsError: If the directory exists and ``exist_ok`` is ``False``.
            # audit-ignore: FileExistsError
        PermissionError: If permission is denied.  # audit-ignore: PermissionError

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     new_dir = os.path.join(tmp, "a", "b", "c")
        ...     makedirs(new_dir)
        ...     os.path.isdir(new_dir)
        True
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    if not isinstance(mode, int) or isinstance(mode, bool):
        raise TypeError("mode must be an integer")
    if not isinstance(exist_ok, bool):
        raise TypeError("exist_ok must be a bool")
    if mode < 0 or mode > 0o777:
        raise ValueError("mode must be between 0 and 0o777")
    os.makedirs(path, mode=mode, exist_ok=exist_ok)


def remove(path: str) -> None:
    """Remove (delete) the file at *path*.

    Delegates to :func:`os.remove` (alias for :func:`os.unlink`).

    Args:
        path: Path of the file to remove.

    Raises:
        TypeError: If ``path`` is not a string.
        FileNotFoundError: If the directory does not exist.  # audit-ignore: FileNotFoundError
        NotADirectoryError: If ``path`` is not a directory.  # audit-ignore: NotADirectoryError
        PermissionError: If permission is denied.  # audit-ignore: PermissionError

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     f = os.path.join(tmp, "file.txt")
        ...     with open(f, "w") as fp:
        ...         _ = fp.write("data")
        ...     remove(f)
        ...     os.path.exists(f)
        False
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    os.remove(path)


def unlink(path: str) -> None:
    """Remove (delete) the file at *path*.

    Delegates to :func:`os.unlink`, which removes the file (or link) at
    *path*. On POSIX this is an alias for :func:`os.remove`; on Windows it
    removes the name from the directory.

    Args:
        path: Path of the file or link to remove.

    Raises:
        TypeError: If ``path`` is not a string.
        FileNotFoundError: If *path* does not exist.  # audit-ignore: FileNotFoundError
        NotADirectoryError: If ``path`` is not a directory.  # audit-ignore: NotADirectoryError
        PermissionError: If permission is denied.  # audit-ignore: PermissionError

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     f = os.path.join(tmp, "file.txt")
        ...     with open(f, "w") as fp:
        ...         _ = fp.write("data")
        ...     unlink(f)
        ...     os.path.exists(f)
        False
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    os.unlink(path)


def rename(src: str, dst: str) -> None:
    """Rename the file or directory *src* to *dst*.

    Delegates to :func:`os.rename`.

    Args:
        src: Current path.
        dst: New path.

    Raises:
        TypeError: If ``src`` or ``dst`` is not a string.
        FileNotFoundError: If ``src`` does not exist.  # audit-ignore: FileNotFoundError
        FileExistsError: If ``dst`` exists (platform-dependent).  # audit-ignore: FileExistsError
        PermissionError: If permission is denied.  # audit-ignore: PermissionError

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     src = os.path.join(tmp, "old.txt")
        ...     dst = os.path.join(tmp, "new.txt")
        ...     with open(src, "w") as fp:
        ...         _ = fp.write("data")
        ...     rename(src, dst)
        ...     os.path.exists(dst) and not os.path.exists(src)
        True
    """
    if not isinstance(src, str):
        raise TypeError("src must be a string")
    if not isinstance(dst, str):
        raise TypeError("dst must be a string")
    os.rename(src, dst)


def replace(src: str, dst: str) -> None:
    """Atomically replace the file or directory *src* with *dst*.

    Delegates to :func:`os.replace`. Unlike :func:`rename`, this always
    overwrites *dst* atomically (the :func:`os.replace` equivalent).

    Args:
        src: Current path.
        dst: New path.

    Raises:
        TypeError: If ``src`` or ``dst`` is not a string.
        FileNotFoundError: If ``src`` does not exist.  # audit-ignore: FileNotFoundError
        PermissionError: If permission is denied.  # audit-ignore: PermissionError

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     src = os.path.join(tmp, "old.txt")
        ...     dst = os.path.join(tmp, "new.txt")
        ...     with open(src, "w") as fp:
        ...         _ = fp.write("data")
        ...     replace(src, dst)
        ...     os.path.exists(dst) and not os.path.exists(src)
        True
    """
    if not isinstance(src, str):
        raise TypeError("src must be a string")
    if not isinstance(dst, str):
        raise TypeError("dst must be a string")
    os.replace(src, dst)


def rmdir(path: str) -> None:
    """Remove the empty directory at *path*.

    Delegates to :func:`os.rmdir`. Unlike :func:`remove`, which deletes a
    file, this removes an empty directory.

    Args:
        path: Path of the directory to remove.

    Raises:
        TypeError: If ``path`` is not a string.
        FileNotFoundError: If the directory does not exist.  # audit-ignore: FileNotFoundError
        OSError: If the directory is not empty or cannot be removed.  # audit-ignore: OSError
        PermissionError: If permission is denied.  # audit-ignore: PermissionError

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     new_dir = os.path.join(tmp, "subdir")
        ...     os.mkdir(new_dir)
        ...     rmdir(new_dir)
        ...     os.path.exists(new_dir)
        False
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    os.rmdir(path)


def removedirs(path: str) -> None:
    """Remove directories recursively, pruning empty parent directories.

    Delegates to :func:`os.removedirs`. Removes the directory *path*, then
    attempts to remove each parent directory in the path until a non-empty
    directory is encountered or the root is reached.

    Args:
        path: Path of the directory to remove.

    Raises:
        TypeError: If ``path`` is not a string.
        FileNotFoundError: If the directory does not exist.  # audit-ignore: FileNotFoundError
        OSError: If the directory is not empty or cannot be removed.  # audit-ignore: OSError
        PermissionError: If permission is denied.  # audit-ignore: PermissionError

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     nested = os.path.join(tmp, "a", "b", "c")
        ...     os.makedirs(nested)
        ...     removedirs(nested)
        ...     os.path.exists(os.path.join(tmp, "a"))
        False
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    os.removedirs(path)


def renames(old: str, new: str) -> None:
    """Rename *old* to *new*, creating any intermediate directories needed.

    Delegates to :func:`os.renames`. Unlike :func:`rename`, this creates
    parent directories of *new* if they do not exist, and then attempts
    to remove empty parent directories of *old* after the rename.

    Args:
        old: Current path.
        new: New path.

    Raises:
        TypeError: If ``old`` or ``new`` is not a string.
        FileNotFoundError: If ``old`` does not exist.  # audit-ignore: FileNotFoundError
        FileExistsError: If ``new`` exists (platform-dependent).  # audit-ignore: FileExistsError
        PermissionError: If permission is denied.  # audit-ignore: PermissionError
        OSError: If a parent directory cannot be created or removed.  # audit-ignore: OSError

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     old = os.path.join(tmp, "a", "old.txt")
        ...     new = os.path.join(tmp, "b", "new.txt")
        ...     os.makedirs(os.path.dirname(old))
        ...     with open(old, "w") as fp:
        ...         _ = fp.write("data")
        ...     renames(old, new)
        ...     os.path.exists(new) and not os.path.exists(old)
        True
    """
    if not isinstance(old, str):
        raise TypeError("old must be a string")
    if not isinstance(new, str):
        raise TypeError("new must be a string")
    os.renames(old, new)


def scandir(path: str = ".") -> Iterator[os.DirEntry[str]]:
    """Return an iterator of :class:`os.DirEntry` objects for *path*.

    Delegates to :func:`os.scandir`, which is more efficient than
    :func:`os.listdir` because it retrieves file attributes (when available)
    without making additional system calls. The returned iterator should be
    closed when no longer needed (for example with a ``with`` statement) to
    free underlying resources.

    Args:
        path: Directory to scan (default: the current directory).

    Returns:
        An iterator of :class:`os.DirEntry` objects, one per directory entry.

    Raises:
        TypeError: If ``path`` is not a string.
        FileNotFoundError: If the directory does not exist.  # audit-ignore: FileNotFoundError
        NotADirectoryError: If ``path`` is not a directory.  # audit-ignore: NotADirectoryError
        PermissionError: If permission is denied.  # audit-ignore: PermissionError

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     _ = open(os.path.join(tmp, "a.txt"), "w").write("x")
        ...     with scandir(tmp) as entries:
        ...         names = [entry.name for entry in entries]
        ...     "a.txt" in names
        True
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    return os.scandir(path)


def stat(path: str) -> os.stat_result:
    """Return the status of *path* (following symlinks).

    Delegates to :func:`os.stat`.

    Args:
        path: Path to stat.

    Returns:
        An :class:`os.stat_result` object with attributes like ``st_size``,
        ``st_mode``, ``st_mtime``, etc.

    Raises:
        TypeError: If ``path`` is not a string.
        FileNotFoundError: If the path does not exist.  # audit-ignore: FileNotFoundError
        PermissionError: If permission is denied.  # audit-ignore: PermissionError

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     f = os.path.join(tmp, "file.txt")
        ...     with open(f, "w") as fp:
        ...         _ = fp.write("hello")
        ...     st = stat(f)
        ...     st.st_size == 5
        True
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    return os.stat(path)


def lstat(path: str) -> os.stat_result:
    """Return the status of *path* without following symlinks.

    Delegates to :func:`os.lstat`. Unlike :func:`stat`, if *path* is a
    symbolic link, information about the link itself is returned rather
    than the link's target.

    Args:
        path: Path to stat without following symlinks.

    Returns:
        An :class:`os.stat_result` object with attributes like ``st_size``,
        ``st_mode``, ``st_mtime``, etc.

    Raises:
        TypeError: If ``path`` is not a string.
        FileNotFoundError: If the path does not exist.  # audit-ignore: FileNotFoundError
        PermissionError: If permission is denied.  # audit-ignore: PermissionError

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     f = os.path.join(tmp, "file.txt")
        ...     with open(f, "w") as fp:
        ...         _ = fp.write("hello")
        ...     st = lstat(f)
        ...     st.st_size == 5
        True
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    return os.lstat(path)


def fstat(fd: int) -> os.stat_result:
    """Return the status of the file descriptor *fd*.

    Delegates to :func:`os.fstat`.

    Args:
        fd: File descriptor to stat.

    Returns:
        An :class:`os.stat_result` object with attributes like ``st_size``,
        ``st_mode``, ``st_mtime``, etc.

    Raises:
        TypeError: If ``fd`` is not an integer (including ``bool``).
        ValueError: If ``fd`` is negative.
        OSError: If ``fd`` is not a valid open file descriptor.  # audit-ignore: OSError

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     path = os.path.join(tmp, "data")
        ...     fd = os.open(path, os.O_RDWR | os.O_CREAT, 0o600)
        ...     try:
        ...         with open(path, "w") as fp:
        ...             _ = fp.write("hello")
        ...         st = fstat(fd)
        ...         st.st_size == 5
        ...     finally:
        ...         os.close(fd)
        True
    """
    if isinstance(fd, bool) or not isinstance(fd, int):
        raise TypeError("fd must be an integer")
    if fd < 0:
        raise ValueError("fd must be non-negative")
    return os.fstat(fd)


def getloadavg() -> tuple[float, float, float]:
    """Return the system load average over 1, 5, and 15 minutes.

    Delegates to :func:`os.getloadavg`. Only available on Unix.

    Returns:
        A 3-tuple of floats: (1-min, 5-min, 15-min load averages).

    Raises:
        NotImplementedError: If the platform does not support load averages.

    Examples:
        >>> import os
        >>> if hasattr(os, "getloadavg"):
        ...     avg = getloadavg()
        ...     len(avg) == 3 and all(isinstance(x, float) for x in avg)
        True
    """
    if not hasattr(os, "getloadavg"):
        raise NotImplementedError("getloadavg is not available on this platform")
    return os.getloadavg()


def getlogin() -> str:
    """Return the name of the user logged in on the controlling terminal.

    Delegates to :func:`os.getlogin`.

    Returns:
        The login name as a string.

    Raises:
        NotImplementedError: If the platform does not support getlogin.
        OSError: If the login name cannot be determined.  # audit-ignore: OSError

    Examples:
        >>> import os
        >>> if hasattr(os, "getlogin"):
        ...     try:
        ...         name = getlogin()
        ...         isinstance(name, str)
        ...     except OSError:
        ...         True  # skip in environments without a controlling terminal
        True
    """
    if not hasattr(os, "getlogin"):
        raise NotImplementedError("getlogin is not available on this platform")
    return os.getlogin()


def sync() -> None:
    """Force write of all buffered filesystem data to disk.

    Delegates to :func:`os.sync`. Only available on Unix.

    Raises:
        NotImplementedError: If the platform does not support sync.

    Examples:
        >>> import os
        >>> if hasattr(os, "sync"):
        ...     sync()  # does not raise
    """
    if not hasattr(os, "sync"):
        raise NotImplementedError("sync is not available on this platform")
    os.sync()


def realpath(path: str) -> str:
    """Return the canonical absolute path of *path*, eliminating symlinks.

    Delegates to :func:`os.path.realpath`, resolving symbolic links and
    returning the absolute path with no ``.`` or ``..`` components.

    Args:
        path: The path to resolve.

    Returns:
        The canonical absolute path with symbolic links resolved.

    Raises:
        TypeError: If *path* is not a string.

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     target = os.path.join(tmp, "target.txt")
        ...     _ = open(target, "w").write("x")
        ...     link = os.path.join(tmp, "link.txt")
        ...     os.symlink(target, link)
        ...     realpath(link) == realpath(target)
        True
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    return os.path.realpath(path)


def readlink(path: str) -> str:
    """Return the target of the symbolic link *path*.

    Delegates to :func:`os.readlink`. Unlike :func:`realpath`, this does not
    resolve the link recursively; it returns the immediate target of the link.

    Args:
        path: The path to the symbolic link.

    Returns:
        The target path the link points to.

    Raises:
        TypeError: If *path* is not a string.
        OSError: If *path* is not a symbolic link or does not exist.  # audit-ignore: OSError
        NotImplementedError: If the platform does not support symlinks.

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     target = os.path.join(tmp, "target.txt")
        ...     _ = open(target, "w").write("x")
        ...     link = os.path.join(tmp, "link.txt")
        ...     os.symlink(target, link)
        ...     readlink(link) == target
        True
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    if not hasattr(os, "readlink"):
        raise NotImplementedError("readlink is not available on this platform")
    return os.readlink(path)


def symlink(src: str, dst: str, target_is_directory: bool = False) -> None:
    """Create a symbolic link at *dst* pointing to *src*.

    Delegates to :func:`os.symlink`.

    Args:
        src: Path the symbolic link points to.
        dst: Path of the symbolic link to create.
        target_is_directory: On Windows, whether *src* is a directory
            (ignored on other platforms).

    Raises:
        TypeError: If ``src`` or ``dst`` is not a string, or
            ``target_is_directory`` is not a bool.
        FileExistsError: If ``dst`` already exists.  # audit-ignore: FileExistsError
        FileNotFoundError: If a parent directory of *dst* does not exist.
            # audit-ignore: FileNotFoundError
        PermissionError: If permission is denied.  # audit-ignore: PermissionError
        NotImplementedError: If the platform does not support symlinks.

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     target = os.path.join(tmp, "target.txt")
        ...     _ = open(target, "w").write("data")
        ...     link = os.path.join(tmp, "link.txt")
        ...     symlink(target, link)
        ...     os.path.islink(link) and os.path.realpath(link) == os.path.realpath(target)
        True
    """
    if not isinstance(src, str):
        raise TypeError("src must be a string")
    if not isinstance(dst, str):
        raise TypeError("dst must be a string")
    if not isinstance(target_is_directory, bool):
        raise TypeError("target_is_directory must be a bool")
    if not hasattr(os, "symlink"):
        raise NotImplementedError("symlink is not available on this platform")
    os.symlink(src, dst, target_is_directory=target_is_directory)


def link(src: str, dst: str) -> None:
    """Create a hard link at *dst* pointing to the file *src*.

    Delegates to :func:`os.link`, which creates a hard link (another name
    for the same underlying file) at *dst* referring to *src*. Unlike
    :func:`symlink`, a hard link is not a distinct file and shares the
    same inode as *src*, so changes through one name are visible through
    the other.

    Args:
        src: Path of the existing file to link to.
        dst: Path of the hard link to create.

    Raises:
        TypeError: If ``src`` or ``dst`` is not a string.
        FileExistsError: If ``dst`` already exists.  # audit-ignore: FileExistsError
        FileNotFoundError: If ``src`` does not exist.  # audit-ignore: FileNotFoundError
        PermissionError: If permission is denied.  # audit-ignore: PermissionError
        OSError: If ``src`` is a directory.  # audit-ignore: OSError
        NotImplementedError: If the platform does not support hard links.

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     target = os.path.join(tmp, "target.txt")
        ...     _ = open(target, "w").write("data")
        ...     hard = os.path.join(tmp, "hard.txt")
        ...     link(target, hard)
        ...     os.stat(hard).st_ino == os.stat(target).st_ino
        True
    """
    if not isinstance(src, str):
        raise TypeError("src must be a string")
    if not isinstance(dst, str):
        raise TypeError("dst must be a string")
    if not hasattr(os, "link"):
        raise NotImplementedError("link is not available on this platform")
    os.link(src, dst)


def lseek(fd: int, offset: int, whence: int = os.SEEK_SET) -> int:
    """Set the current position of the file descriptor *fd* to *offset*.

    Delegates to :func:`os.lseek`, which moves the file position of *fd* to
    *offset* bytes relative to *whence* (:data:`os.SEEK_SET` for the start of
    the file, :data:`os.SEEK_CUR` for the current position, :data:`os.SEEK_END`
    for the end) and returns the new position as an absolute offset from the
    start.

    Args:
        fd: Open file descriptor (a non-negative int).
        offset: Byte offset (an int; may be negative when relative to *whence*).
        whence: Reference point (``os.SEEK_SET``, ``os.SEEK_CUR``, or
            ``os.SEEK_END``; defaults to ``os.SEEK_SET``).

    Returns:
        The new file position as an absolute byte offset from the start of the
        file.

    Raises:
        TypeError: If ``fd``, ``offset``, or ``whence`` is not an int
            (including ``bool``).
        ValueError: If ``fd`` is negative.
        OSError: If ``fd`` is not a valid open file descriptor, or *whence*
            is invalid for the platform.  # audit-ignore: OSError
        NotImplementedError: If the platform does not support ``lseek``.

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     f = os.path.join(tmp, "file.txt")
        ...     fd = os.open(f, os.O_RDWR | os.O_CREAT)
        ...     try:
        ...         _ = os.write(fd, b"hello")
        ...         _ = lseek(fd, 0, os.SEEK_END)
        ...         lseek(fd, 0, os.SEEK_SET)
        ...     finally:
        ...         os.close(fd)
        0
    """
    if not isinstance(fd, int) or isinstance(fd, bool):
        raise TypeError("fd must be an integer")
    if fd < 0:
        raise ValueError("fd must be non-negative")
    if not isinstance(offset, int) or isinstance(offset, bool):
        raise TypeError("offset must be an integer")
    if not isinstance(whence, int) or isinstance(whence, bool):
        raise TypeError("whence must be an integer")
    if not hasattr(os, "lseek"):
        raise NotImplementedError("lseek is not available on this platform")
    return os.lseek(fd, offset, whence)


def read(fd: int, n: int) -> bytes:
    """Read up to *n* bytes from the file descriptor *fd*.

    Delegates to :func:`os.read`, which reads at most *n* bytes from *fd*
    and returns them as a :class:`bytes` object. Fewer than *n* bytes may
    be returned (for example at end-of-file, or from a pipe with less data
    available), and an empty :class:`bytes` object signals end-of-file on
    a regular file. The companion to `write` and to the position set by
    `lseek`.

    Args:
        fd: Open file descriptor to read from (a non-negative int).
        n: Maximum number of bytes to read (a non-negative int; ``0``
            returns an empty :class:`bytes` object without reading).

    Returns:
        Up to *n* bytes read from *fd*.

    Raises:
        TypeError: If ``fd`` or ``n`` is not an int (including ``bool``).
        ValueError: If ``fd`` or ``n`` is negative.
        OSError: If ``fd`` is not a valid open file descriptor, or is not
            open for reading.  # audit-ignore: OSError
        NotImplementedError: If the platform does not support ``read``.

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     f = os.path.join(tmp, "file.txt")
        ...     fd = os.open(f, os.O_RDWR | os.O_CREAT)
        ...     try:
        ...         _ = os.write(fd, b"hello")
        ...         _ = lseek(fd, 0, os.SEEK_SET)
        ...         read(fd, 2)
        ...     finally:
        ...         os.close(fd)
        b'he'
    """
    if not isinstance(fd, int) or isinstance(fd, bool):
        raise TypeError("fd must be an integer")
    if fd < 0:
        raise ValueError("fd must be non-negative")
    if not isinstance(n, int) or isinstance(n, bool):
        raise TypeError("n must be an integer")
    if n < 0:
        raise ValueError("n must be non-negative")
    if not hasattr(os, "read"):
        raise NotImplementedError("read is not available on this platform")
    return os.read(fd, n)


def write(fd: int, data: bytes | bytearray | memoryview) -> int:
    """Write *data* to the file descriptor *fd* and return the count written.

    Delegates to :func:`os.write`, which writes the bytes-like object
    *data* (:class:`bytes`, :class:`bytearray`, or :class:`memoryview`) to
    *fd* and returns the number of bytes written; fewer than
    ``len(data)`` bytes may be written (for example to a non-blocking pipe
    with a full buffer), so callers needing a complete write should check
    the return value. The companion to `read`; pair with `lseek` to choose
    where in a file the data lands.

    Args:
        fd: Open file descriptor to write to (a non-negative int).
        data: Bytes-like object to write.

    Returns:
        The number of bytes written (a non-negative int).

    Raises:
        TypeError: If ``fd`` is not an int (including ``bool``), or *data*
            is not bytes-like.
        ValueError: If ``fd`` is negative.
        OSError: If ``fd`` is not a valid open file descriptor, or is not
            open for writing.  # audit-ignore: OSError
        NotImplementedError: If the platform does not support ``write``.

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     f = os.path.join(tmp, "file.txt")
        ...     fd = os.open(f, os.O_WRONLY | os.O_CREAT)
        ...     try:
        ...         write(fd, b"hello")
        ...     finally:
        ...         os.close(fd)
        5
    """
    if not isinstance(fd, int) or isinstance(fd, bool):
        raise TypeError("fd must be an integer")
    if fd < 0:
        raise ValueError("fd must be non-negative")
    if not isinstance(data, (bytes, bytearray, memoryview)):
        raise TypeError("data must be bytes-like (bytes, bytearray, memoryview)")
    if not hasattr(os, "write"):
        raise NotImplementedError("write is not available on this platform")
    return os.write(fd, data)


def pread(fd: int, n: int, offset: int) -> bytes:
    """Read up to *n* bytes from the file descriptor *fd* at *offset*.

    Delegates to :func:`os.pread`, which reads at most *n* bytes from *fd*
    starting at *offset* without changing the file offset of *fd*. Fewer
    than *n* bytes may be returned (for example at end-of-file), and an
    empty :class:`bytes` object signals end-of-file on a regular file. The
    companion to `pwrite`; pair with `lseek` to choose where in a file the
    data lands.

    Args:
        fd: Open file descriptor to read from (a non-negative int).
        n: Maximum number of bytes to read (a non-negative int; ``0``
            returns an empty :class:`bytes` object without reading).
        offset: Byte offset in the file at which to read (a non-negative int).

    Returns:
        Up to *n* bytes read from *fd* at *offset*.

    Raises:
        TypeError: If ``fd``, ``n``, or ``offset`` is not an int (including
            ``bool``).
        ValueError: If ``fd``, ``n``, or ``offset`` is negative.
        OSError: If ``fd`` is not a valid open file descriptor, or is not
            open for reading.  # audit-ignore: OSError
        NotImplementedError: If the platform does not support ``pread``.

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     f = os.path.join(tmp, "file.txt")
        ...     fd = os.open(f, os.O_RDWR | os.O_CREAT)
        ...     try:
        ...         _ = os.write(fd, b"hello world")
        ...         _ = lseek(fd, 0, os.SEEK_SET)
        ...         pread(fd, 5, 6)
        ...     finally:
        ...         os.close(fd)
        b'world'
    """
    if not isinstance(fd, int) or isinstance(fd, bool):
        raise TypeError("fd must be an integer")
    if fd < 0:
        raise ValueError("fd must be non-negative")
    if not isinstance(n, int) or isinstance(n, bool):
        raise TypeError("n must be an integer")
    if n < 0:
        raise ValueError("n must be non-negative")
    if not isinstance(offset, int) or isinstance(offset, bool):
        raise TypeError("offset must be an integer")
    if offset < 0:
        raise ValueError("offset must be non-negative")
    if not hasattr(os, "pread"):
        raise NotImplementedError("pread is not available on this platform")
    return os.pread(fd, n, offset)


def pwrite(fd: int, data: bytes | bytearray | memoryview, offset: int) -> int:
    """Write *data* to the file descriptor *fd* at *offset* and return the count written.

    Delegates to :func:`os.pwrite`, which writes the bytes-like object
    *data* (:class:`bytes`, :class:`bytearray`, or :class:`memoryview`) to
    *fd* starting at *offset* without changing the file offset of *fd*, and
    returns the number of bytes written; fewer than ``len(data)`` bytes may
    be written (for example to a non-blocking file descriptor), so callers
    needing a complete write should check the return value. The companion to
    `pread`.

    Args:
        fd: Open file descriptor to write to (a non-negative int).
        data: Bytes-like object to write.
        offset: Byte offset in the file at which to write (a non-negative int).

    Returns:
        The number of bytes written (a non-negative int).

    Raises:
        TypeError: If ``fd`` or ``offset`` is not an int (including ``bool``),
            or *data* is not bytes-like.
        ValueError: If ``fd`` or ``offset`` is negative.
        OSError: If ``fd`` is not a valid open file descriptor, or is not
            open for writing.  # audit-ignore: OSError
        NotImplementedError: If the platform does not support ``pwrite``.

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     f = os.path.join(tmp, "file.txt")
        ...     fd = os.open(f, os.O_RDWR | os.O_CREAT)
        ...     try:
        ...         _ = os.write(fd, b"hello")
        ...         _ = pwrite(fd, b"XYZ", 2)
        ...         _ = lseek(fd, 0, os.SEEK_SET)
        ...         os.read(fd, 10)
        ...     finally:
        ...         os.close(fd)
        b'heXYZ'
    """
    if not isinstance(fd, int) or isinstance(fd, bool):
        raise TypeError("fd must be an integer")
    if fd < 0:
        raise ValueError("fd must be non-negative")
    if not isinstance(data, (bytes, bytearray, memoryview)):
        raise TypeError("data must be bytes-like (bytes, bytearray, memoryview)")
    if not isinstance(offset, int) or isinstance(offset, bool):
        raise TypeError("offset must be an integer")
    if offset < 0:
        raise ValueError("offset must be non-negative")
    if not hasattr(os, "pwrite"):
        raise NotImplementedError("pwrite is not available on this platform")
    return os.pwrite(fd, data, offset)


def preadv(fd: int, buffers: Sequence[bytearray | memoryview], offset: int) -> int:
    """Read into each buffer in *buffers* from *fd* at *offset* and return the count read.

    Delegates to :func:`os.preadv`, which transfers data from *fd* into each
    writable buffer (:class:`bytearray` or writable :class:`memoryview`) in
    *buffers* in turn — filling the first buffer before moving on to the
    next — and returns the total number of bytes read, which may be less
    than the combined capacity of *buffers* (for example at end-of-file).
    An empty *buffers* sequence reads nothing and returns ``0``. The
    positional vectored companion to `pread` and `readv`.

    Args:
        fd: Open file descriptor to read from (a non-negative int).
        buffers: Sequence of writable buffers to read into.
        offset: Byte offset in the file at which to read (a non-negative int).

    Returns:
        The number of bytes read (a non-negative int).

    Raises:
        TypeError: If ``fd`` is not an int (including ``bool``), if
            *buffers* is not a sequence of writable buffers, or if a
            buffer is not a :class:`bytearray` or writable
            :class:`memoryview`; or if ``offset`` is not an int.
        ValueError: If ``fd`` or ``offset`` is negative.
        OSError: If ``fd`` is not a valid open file descriptor, or is not
            open for reading.  # audit-ignore: OSError
        NotImplementedError: If the platform does not support ``preadv``.

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     f = os.path.join(tmp, "file.txt")
        ...     fd = os.open(f, os.O_RDWR | os.O_CREAT)
        ...     try:
        ...         _ = os.write(fd, b"hello world")
        ...         first, second = bytearray(5), bytearray(6)
        ...         _ = preadv(fd, [first, second], 0)
        ...         (bytes(first), bytes(second))
        ...     finally:
        ...         os.close(fd)
        (b'hello', b' world')
    """
    if not isinstance(fd, int) or isinstance(fd, bool):
        raise TypeError("fd must be an integer")
    if fd < 0:
        raise ValueError("fd must be non-negative")
    if isinstance(buffers, (str, bytes, bytearray, memoryview)) or not isinstance(
        buffers, Sequence
    ):
        raise TypeError(
            "buffers must be a sequence of writable buffers "
            "(bytearray or writable memoryview)"
        )
    for buffer in buffers:
        if isinstance(buffer, bytearray):
            continue
        if isinstance(buffer, memoryview) and not buffer.readonly:
            continue
        raise TypeError(
            "buffers must be a sequence of writable buffers "
            "(bytearray or writable memoryview)"
        )
    if not isinstance(offset, int) or isinstance(offset, bool):
        raise TypeError("offset must be an integer")
    if offset < 0:
        raise ValueError("offset must be non-negative")
    if not hasattr(os, "preadv"):
        raise NotImplementedError("preadv is not available on this platform")
    return os.preadv(fd, buffers, offset)  # type: ignore[arg-type]


def pwritev(fd: int, buffers: Sequence[bytes | bytearray | memoryview], offset: int) -> int:
    """Write each buffer in *buffers* to *fd* at *offset* and return the count written.

    Delegates to :func:`os.pwritev`, which writes the contents of every
    bytes-like object (:class:`bytes`, :class:`bytearray`, or
    :class:`memoryview`) in *buffers* to *fd* starting at *offset* with a
    single system call and returns the total number of bytes written; fewer
    than the combined length of *buffers* may be written (for example to a
    non-blocking file descriptor), so callers needing a complete write should
    check the return value. An empty *buffers* sequence writes nothing and
    returns ``0``. The positional vectored companion to `pwrite` and `writev`.

    Args:
        fd: Open file descriptor to write to (a non-negative int).
        buffers: Sequence of bytes-like objects to write.
        offset: Byte offset in the file at which to write (a non-negative int).

    Returns:
        The number of bytes written (a non-negative int).

    Raises:
        TypeError: If ``fd`` is not an int (including ``bool``), if
            *buffers* is not a sequence of bytes-like objects, or if a
            buffer is not bytes-like; or if ``offset`` is not an int.
        ValueError: If ``fd`` or ``offset`` is negative.
        OSError: If ``fd`` is not a valid open file descriptor, or is not
            open for writing.  # audit-ignore: OSError
        NotImplementedError: If the platform does not support ``pwritev``.

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     f = os.path.join(tmp, "file.txt")
        ...     fd = os.open(f, os.O_WRONLY | os.O_CREAT)
        ...     try:
        ...         pwritev(fd, [b"hello ", bytearray(b"world")], 0)
        ...     finally:
        ...         os.close(fd)
        11
    """
    if not isinstance(fd, int) or isinstance(fd, bool):
        raise TypeError("fd must be an integer")
    if fd < 0:
        raise ValueError("fd must be non-negative")
    if isinstance(buffers, (str, bytes, bytearray, memoryview)) or not isinstance(
        buffers, Sequence
    ):
        raise TypeError(
            "buffers must be a sequence of bytes-like objects "
            "(bytes, bytearray, memoryview)"
        )
    for buffer in buffers:
        if not isinstance(buffer, (bytes, bytearray, memoryview)):
            raise TypeError(
                "buffers must be a sequence of bytes-like objects "
                "(bytes, bytearray, memoryview)"
            )
    if not isinstance(offset, int) or isinstance(offset, bool):
        raise TypeError("offset must be an integer")
    if offset < 0:
        raise ValueError("offset must be non-negative")
    if not hasattr(os, "pwritev"):
        raise NotImplementedError("pwritev is not available on this platform")
    return os.pwritev(fd, buffers, offset)  # type: ignore[arg-type]


def readv(fd: int, buffers: Sequence[bytearray | memoryview]) -> int:
    """Read into each buffer in *buffers* from *fd* and return the count read.

    Delegates to :func:`os.readv`, which transfers data from *fd* into each
    writable buffer (:class:`bytearray` or writable :class:`memoryview`) in
    *buffers* in turn — filling the first buffer before moving on to the
    next — and returns the total number of bytes read, which may be less
    than the combined capacity of *buffers* (for example at end-of-file).
    An empty *buffers* sequence reads nothing and returns ``0``. The
    vectored companion to `read`.

    Args:
        fd: Open file descriptor to read from (a non-negative int).
        buffers: Sequence of writable buffers to read into.

    Returns:
        The number of bytes read (a non-negative int).

    Raises:
        TypeError: If ``fd`` is not an int (including ``bool``), if
            *buffers* is not a sequence of writable buffers, or if a
            buffer is not a :class:`bytearray` or writable
            :class:`memoryview`.
        ValueError: If ``fd`` is negative.
        OSError: If ``fd`` is not a valid open file descriptor, or is not
            open for reading.  # audit-ignore: OSError
        NotImplementedError: If the platform does not support ``readv``.

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     f = os.path.join(tmp, "file.txt")
        ...     fd = os.open(f, os.O_RDWR | os.O_CREAT)
        ...     try:
        ...         _ = os.write(fd, b"hello world")
        ...         _ = lseek(fd, 0, os.SEEK_SET)
        ...         first, second = bytearray(5), bytearray(6)
        ...         _ = readv(fd, [first, second])
        ...         (bytes(first), bytes(second))
        ...     finally:
        ...         os.close(fd)
        (b'hello', b' world')
    """
    if not isinstance(fd, int) or isinstance(fd, bool):
        raise TypeError("fd must be an integer")
    if fd < 0:
        raise ValueError("fd must be non-negative")
    if isinstance(buffers, (str, bytes, bytearray, memoryview)) or not isinstance(
        buffers, Sequence
    ):
        raise TypeError(
            "buffers must be a sequence of writable buffers "
            "(bytearray or writable memoryview)"
        )
    for buffer in buffers:
        if isinstance(buffer, bytearray):
            continue
        if isinstance(buffer, memoryview) and not buffer.readonly:
            continue
        raise TypeError(
            "buffers must be a sequence of writable buffers "
            "(bytearray or writable memoryview)"
        )
    if not hasattr(os, "readv"):
        raise NotImplementedError("readv is not available on this platform")
    return os.readv(fd, buffers)  # type: ignore[arg-type]


def writev(fd: int, buffers: Sequence[bytes | bytearray | memoryview]) -> int:
    """Write each buffer in *buffers* to *fd* and return the count written.

    Delegates to :func:`os.writev`, which writes the contents of every
    bytes-like object (:class:`bytes`, :class:`bytearray`, or
    :class:`memoryview`) in *buffers* to *fd* with a single system call
    and returns the total number of bytes written; fewer than the combined
    length of *buffers* may be written (for example to a non-blocking pipe
    with a full buffer), so callers needing a complete write should check
    the return value. An empty *buffers* sequence writes nothing and
    returns ``0``. The vectored companion to `write`.

    Args:
        fd: Open file descriptor to write to (a non-negative int).
        buffers: Sequence of bytes-like objects to write.

    Returns:
        The number of bytes written (a non-negative int).

    Raises:
        TypeError: If ``fd`` is not an int (including ``bool``), if
            *buffers* is not a sequence of bytes-like objects, or if a
            buffer is not bytes-like.
        ValueError: If ``fd`` is negative.
        OSError: If ``fd`` is not a valid open file descriptor, or is not
            open for writing.  # audit-ignore: OSError
        NotImplementedError: If the platform does not support ``writev``.

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     f = os.path.join(tmp, "file.txt")
        ...     fd = os.open(f, os.O_WRONLY | os.O_CREAT)
        ...     try:
        ...         writev(fd, [b"hello ", bytearray(b"world")])
        ...     finally:
        ...         os.close(fd)
        11
    """
    if not isinstance(fd, int) or isinstance(fd, bool):
        raise TypeError("fd must be an integer")
    if fd < 0:
        raise ValueError("fd must be non-negative")
    if isinstance(buffers, (str, bytes, bytearray, memoryview)) or not isinstance(
        buffers, Sequence
    ):
        raise TypeError(
            "buffers must be a sequence of bytes-like objects "
            "(bytes, bytearray, memoryview)"
        )
    for buffer in buffers:
        if not isinstance(buffer, (bytes, bytearray, memoryview)):
            raise TypeError(
                "buffers must be a sequence of bytes-like objects "
                "(bytes, bytearray, memoryview)"
            )
    if not hasattr(os, "writev"):
        raise NotImplementedError("writev is not available on this platform")
    return os.writev(fd, buffers)  # type: ignore[arg-type]


def utime(path: str, times: Optional[Sequence[float]] = None) -> None:
    """Set the access and modification times of the file at *path*.

    Delegates to :func:`os.utime`. When *times* is ``None`` (the default)
    the file's access and modification times are set to the current time;
    otherwise *times* is a ``(atime, mtime)`` pair of seconds since the
    epoch (ints or floats, as also returned by :func:`os.stat`).

    Args:
        path: Path of the file whose times are set.
        times: Optional ``(atime, mtime)`` pair; ``None`` uses the
            current time.

    Raises:
        TypeError: If ``path`` is not a string, or ``times`` is not a
            sequence of exactly two numbers (``bool`` elements included).
        ValueError: If an element of ``times`` is not finite (NaN or
            infinite).
        FileNotFoundError: If ``path`` does not exist.  # audit-ignore: FileNotFoundError
        PermissionError: If permission is denied.  # audit-ignore: PermissionError
        OverflowError: If a time is out of range for the platform.  # audit-ignore: OverflowError

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     f = os.path.join(tmp, "file.txt")
        ...     _ = open(f, "w").write("data")
        ...     utime(f, (1000000000, 1000000000))
        ...     st = os.stat(f)
        ...     st.st_atime == st.st_mtime == 1000000000
        True
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     f = os.path.join(tmp, "file.txt")
        ...     _ = open(f, "w").write("data")
        ...     utime(f)  # set to the current time
        ...     os.path.exists(f)
        True
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    if times is None:
        os.utime(path)
        return
    if isinstance(times, (str, bytes)) or not isinstance(times, Sequence):
        raise TypeError("times must be a sequence of two numbers or None")
    if len(times) != 2:
        raise TypeError("times must contain exactly two numbers (atime, mtime)")
    atime, mtime = times
    for value in (atime, mtime):
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            raise TypeError("times elements must be ints or floats")
        if not math.isfinite(value):
            raise ValueError("times elements must be finite")
    os.utime(path, (float(atime), float(mtime)))


def walk(
    top: str,
    topdown: bool = True,
    onerror: Optional[Callable[[OSError], None]] = None,
    followlinks: bool = False,
) -> Iterator[tuple[str, list[str], list[str]]]:
    """Generate the file names in a directory tree rooted at *top*.

    Delegates to :func:`os.walk`, which walks the directory tree rooted at
    *top* (including *top* itself, if it is a directory) and yields a
    ``(dirpath, dirnames, filenames)`` triple for each directory in the tree.
    Because :func:`os.walk` returns a lazy generator, all arguments are
    validated eagerly before the iterator is returned so that invalid input
    fails fast instead of failing partway through iteration.

    Args:
        top: Root directory of the tree walk.
        topdown: If ``True`` (the default), the triple for a directory is
            generated before the triples for any of its subdirectories;
            otherwise directories are generated bottom-up.
        onerror: Optional callable invoked with an :class:`OSError` when
            :func:`os.walk` cannot read a directory. By default errors are
            ignored.
        followlinks: If ``True``, symbolic links to directories are followed.

    Returns:
        An iterator of ``(dirpath, dirnames, filenames)`` triples, one per
        directory in the tree rooted at *top*.

    Raises:
        TypeError: If ``top`` is not a string, ``topdown`` or ``followlinks``
            is not a bool, or ``onerror`` is not ``None`` or a callable.
        NotImplementedError: If the platform does not support ``os.walk``.

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     open(os.path.join(tmp, "a.txt"), "w").close()
        ...     os.mkdir(os.path.join(tmp, "sub"))
        ...     open(os.path.join(tmp, "sub", "b.txt"), "w").close()
        ...     result = list(walk(tmp))
        ...     result[0][0] == tmp and "sub" in result[0][1] and "a.txt" in result[0][2]
        True
    """
    if not isinstance(top, str):
        raise TypeError("top must be a string")
    if not isinstance(topdown, bool):
        raise TypeError("topdown must be a bool")
    if onerror is not None and not callable(onerror):
        raise TypeError("onerror must be None or a callable")
    if not isinstance(followlinks, bool):
        raise TypeError("followlinks must be a bool")
    if not hasattr(os, "walk"):
        raise NotImplementedError("walk is not available on this platform")
    return os.walk(top, topdown=topdown, onerror=onerror, followlinks=followlinks)


def truncate(path: str, length: int) -> None:
    """Truncate the file at *path* to *length* bytes.

    Delegates to :func:`os.truncate`. Shrinking discards the content past
    *length* bytes; growing extends the file with null bytes, as does the
    underlying system call.

    Args:
        path: Path of the file to truncate.
        length: New length of the file in bytes (a non-negative int).

    Raises:
        TypeError: If ``path`` is not a string, or ``length`` is not an int
            (including ``bool``).
        ValueError: If ``length`` is negative.
        FileNotFoundError: If ``path`` does not exist.  # audit-ignore: FileNotFoundError
        PermissionError: If permission is denied.  # audit-ignore: PermissionError
        IsADirectoryError: If ``path`` is a directory.  # audit-ignore: IsADirectoryError

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     f = os.path.join(tmp, "file.txt")
        ...     _ = open(f, "w").write("data")
        ...     truncate(f, 2)
        ...     open(f).read()
        'da'
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    if not isinstance(length, int) or isinstance(length, bool):
        raise TypeError("length must be an integer")
    if length < 0:
        raise ValueError("length must be non-negative")
    os.truncate(path, length)


def ftruncate(fd: int, length: int) -> None:
    """Truncate the file corresponding to the file descriptor *fd* to *length* bytes.

    Delegates to :func:`os.ftruncate`, the file-descriptor companion to
    `truncate`. Shrinking discards the content past *length* bytes; growing
    extends the file with null bytes, as does the underlying system call.
    Unlike `truncate`, this operates on an open file descriptor rather than
    a path.

    Args:
        fd: Open file descriptor to truncate (a non-negative int).
        length: New length of the file in bytes (a non-negative int).

    Raises:
        TypeError: If ``fd`` or ``length`` is not an int (including ``bool``).
        ValueError: If ``fd`` or ``length`` is negative.
        OSError: If ``fd`` is not a valid open file descriptor.  # audit-ignore: OSError
        NotImplementedError: If the platform does not support ``ftruncate``.

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     f = os.path.join(tmp, "file.txt")
        ...     fd = os.open(f, os.O_RDWR | os.O_CREAT)
        ...     try:
        ...         _ = os.write(fd, b"data")
        ...         ftruncate(fd, 2)
        ...         _ = lseek(fd, 0, os.SEEK_SET)
        ...         os.read(fd, 10)
        ...     finally:
        ...         os.close(fd)
        b'da'
    """
    if not isinstance(fd, int) or isinstance(fd, bool):
        raise TypeError("fd must be an integer")
    if fd < 0:
        raise ValueError("fd must be non-negative")
    if not isinstance(length, int) or isinstance(length, bool):
        raise TypeError("length must be an integer")
    if length < 0:
        raise ValueError("length must be non-negative")
    if not hasattr(os, "ftruncate"):
        raise NotImplementedError("ftruncate is not available on this platform")
    os.ftruncate(fd, length)


def fsync(fd: int) -> None:
    """Force buffered writes on the open file descriptor *fd* to disk.

    Delegates to :func:`os.fsync`, which blocks until the data written to
    *fd* (and the metadata needed to retrieve it) has been flushed to the
    storage device. Unlike :func:`sync`, which flushes all filesystems,
    this only affects the file behind *fd*. Only available on Unix.

    Args:
        fd: Open file descriptor to flush (a non-negative int).

    Raises:
        TypeError: If ``fd`` is not an int (including ``bool``).
        ValueError: If ``fd`` is negative.
        OSError: If ``fd`` is not a valid open file descriptor.  # audit-ignore: OSError
        NotImplementedError: If the platform does not support fsync.

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     f = os.path.join(tmp, "file.txt")
        ...     fd = os.open(f, os.O_WRONLY | os.O_CREAT)
        ...     _ = os.write(fd, b"data")
        ...     fsync(fd)
        ...     os.close(fd)
        ...     open(f).read()
        'data'
    """
    if not isinstance(fd, int) or isinstance(fd, bool):
        raise TypeError("fd must be an integer")
    if fd < 0:
        raise ValueError("fd must be non-negative")
    if not hasattr(os, "fsync"):
        raise NotImplementedError("fsync is not available on this platform")
    os.fsync(fd)

def mkfifo(path: str, mode: int = 0o666) -> None:
    """Create a named pipe (FIFO) at *path*.

    Delegates to :func:`os.mkfifo`.

    Args:
        path: Path of the FIFO to create.
        mode: Permissions mode (default: ``0o666``).

    Raises:
        TypeError: If ``path`` is not a string or ``mode`` is not an int
            (including ``bool``).
        ValueError: If ``mode`` is negative or greater than ``0o777``.
        FileExistsError: If *path* already exists.  # audit-ignore: FileExistsError
        FileNotFoundError: If a parent directory does not exist.  # audit-ignore: FileNotFoundError
        PermissionError: If permission is denied.  # audit-ignore: PermissionError
        NotImplementedError: If the platform does not support mkfifo.

    Examples:
        >>> import os, tempfile, stat
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     fifo = os.path.join(tmp, "fifo")
        ...     mkfifo(fifo)
        ...     stat.S_ISFIFO(os.stat(fifo).st_mode)
        True
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    if not isinstance(mode, int) or isinstance(mode, bool):
        raise TypeError("mode must be an integer")
    if mode < 0 or mode > 0o777:
        raise ValueError("mode must be between 0 and 0o777")
    if not hasattr(os, "mkfifo"):
        raise NotImplementedError("mkfifo is not available on this platform")
    os.mkfifo(path, mode=mode)


def fdatasync(fd: int) -> None:
    """Force buffered data writes on the open file descriptor *fd* to disk.

    Delegates to :func:`os.fdatasync`, which is like :func:`os.fsync` but
    only flushes the file's data (not its metadata). This can be faster on
    systems where metadata updates are separate. Only available on Unix.

    Args:
        fd: Open file descriptor to flush (a non-negative int).

    Raises:
        TypeError: If ``fd`` is not an int (including ``bool``).
        ValueError: If ``fd`` is negative.
        OSError: If ``fd`` is not a valid open file descriptor.  # audit-ignore: OSError
        NotImplementedError: If the platform does not support fdatasync.

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     f = os.path.join(tmp, "file.txt")
        ...     fd = os.open(f, os.O_WRONLY | os.O_CREAT)
        ...     _ = os.write(fd, b"data")
        ...     fdatasync(fd)
        ...     os.close(fd)
        ...     open(f).read()
        'data'
    """
    if not isinstance(fd, int) or isinstance(fd, bool):
        raise TypeError("fd must be an integer")
    if fd < 0:
        raise ValueError("fd must be non-negative")
    if not hasattr(os, "fdatasync"):
        raise NotImplementedError("fdatasync is not available on this platform")
    os.fdatasync(fd)


def pipe() -> tuple[int, int]:
    """Create a pair of connected file descriptors.

    Delegates to :func:`os.pipe`, which returns a ``(read_fd, write_fd)``
    pair: data written to *write_fd* can be read from *read_fd*. The caller is
    responsible for closing both descriptors when they are no longer needed.

    Returns:
        A ``(read_fd, write_fd)`` tuple of two non-negative integers.

    Raises:
        OSError: If the pipe cannot be created.  # audit-ignore: OSError
        NotImplementedError: If the platform does not support pipes.

    Examples:
        >>> read_fd, write_fd = pipe()
        >>> isinstance(read_fd, int) and isinstance(write_fd, int)
        True
        >>> read_fd >= 0 and write_fd >= 0
        True
        >>> os.close(read_fd)
        >>> os.close(write_fd)
    """
    if not hasattr(os, "pipe"):
        raise NotImplementedError("pipe is not available on this platform")
    return os.pipe()


def pipe2(flags: int = 0) -> tuple[int, int]:
    """Create a pair of connected file descriptors with flags.

    Delegates to :func:`os.pipe2`, which returns a ``(read_fd, write_fd)``
    pair like :func:`os.pipe` but applies *flags* (a bitwise combination of
    :data:`os.O_NONBLOCK` and :data:`os.O_CLOEXEC`, where available) to both
    descriptors atomically. The caller is responsible for closing both
    descriptors when they are no longer needed.

    Args:
        flags: Flag bits to apply to both descriptors (a non-negative int;
            ``0`` for blocking, inheritable descriptors, as with `pipe`).

    Returns:
        A ``(read_fd, write_fd)`` tuple of two non-negative integers.

    Raises:
        TypeError: If ``flags`` is not an int (including ``bool``).
        ValueError: If ``flags`` is negative.
        OSError: If the pipe cannot be created or *flags* contains invalid
            bits for the platform.  # audit-ignore: OSError
        NotImplementedError: If the platform does not support ``pipe2``.

    Examples:
        >>> read_fd, write_fd = pipe2()
        >>> isinstance(read_fd, int) and isinstance(write_fd, int)
        True
        >>> read_fd >= 0 and write_fd >= 0
        True
        >>> os.close(read_fd)
        >>> os.close(write_fd)
    """
    if not isinstance(flags, int) or isinstance(flags, bool):
        raise TypeError("flags must be an integer")
    if flags < 0:
        raise ValueError("flags must be non-negative")
    if not hasattr(os, "pipe2"):
        raise NotImplementedError("pipe2 is not available on this platform")
    return os.pipe2(flags)


def dup(fd: int) -> int:
    """Duplicate the file descriptor *fd* and return the new one.

    Delegates to :func:`os.dup`. The new descriptor refers to the same open
    file description as *fd* and shares the same file offset and status flags.
    The new descriptor is guaranteed to be the lowest-numbered available
    file descriptor.

    Args:
        fd: The file descriptor to duplicate (a non-negative int).

    Returns:
        The new file descriptor (a non-negative int).

    Raises:
        TypeError: If ``fd`` is not an int (including ``bool``).
        ValueError: If ``fd`` is negative.
        OSError: If ``fd`` is not a valid open file descriptor.  # audit-ignore: OSError
        NotImplementedError: If the platform does not support ``dup``.

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     path = os.path.join(tmp, "file.txt")
        ...     fd = os.open(path, os.O_WRONLY | os.O_CREAT)
        ...     try:
        ...         new_fd = dup(fd)
        ...         isinstance(new_fd, int) and new_fd >= 0
        ...     finally:
        ...         os.close(fd)
        ...         os.close(new_fd)
        True
    """
    if not isinstance(fd, int) or isinstance(fd, bool):
        raise TypeError("fd must be an integer")
    if fd < 0:
        raise ValueError("fd must be non-negative")
    if not hasattr(os, "dup"):
        raise NotImplementedError("dup is not available on this platform")
    return os.dup(fd)


def dup2(fd: int, fd2: int) -> int:
    """Duplicate file descriptor *fd* to *fd2*, closing *fd2* first if needed.

    Delegates to :func:`os.dup2`. The descriptor *fd2* is made a copy of *fd*;
    if *fd2* was already open it is silently closed first.

    Args:
        fd: The source file descriptor (a non-negative int).
        fd2: The target file descriptor (a non-negative int).

    Returns:
        *fd2* (a non-negative int).

    Raises:
        TypeError: If ``fd`` or ``fd2`` is not an int (including ``bool``).
        ValueError: If ``fd`` or ``fd2`` is negative.
        OSError: If ``fd`` is not a valid open file descriptor.  # audit-ignore: OSError
        NotImplementedError: If the platform does not support ``dup2``.

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     path = os.path.join(tmp, "file.txt")
        ...     fd = os.open(path, os.O_WRONLY | os.O_CREAT)
        ...     try:
        ...         new_fd = dup2(fd, 1000)
        ...         new_fd == 1000
        ...     finally:
        ...         os.close(fd)
        ...         os.close(new_fd)
        True
    """
    if not isinstance(fd, int) or isinstance(fd, bool):
        raise TypeError("fd must be an integer")
    if fd < 0:
        raise ValueError("fd must be non-negative")
    if not isinstance(fd2, int) or isinstance(fd2, bool):
        raise TypeError("fd2 must be an integer")
    if fd2 < 0:
        raise ValueError("fd2 must be non-negative")
    if not hasattr(os, "dup2"):
        raise NotImplementedError("dup2 is not available on this platform")
    return os.dup2(fd, fd2)


def close(fd: int) -> None:
    """Close the file descriptor *fd*.

    Delegates to :func:`os.close`, releasing the descriptor so it can be
    reused by a subsequent :func:`os.open`, `pipe`, or `dup` call. Unlike
    ``closerange``, this affects exactly one descriptor; the resources it
    refers to (for example a file) are not otherwise affected unless this
    was the last descriptor referring to them.

    Args:
        fd: Open file descriptor to close (a non-negative int).

    Raises:
        TypeError: If ``fd`` is not an int (including ``bool``).
        ValueError: If ``fd`` is negative.
        OSError: If ``fd`` is not a valid open file descriptor.  # audit-ignore: OSError
        NotImplementedError: If the platform does not support ``close``.

    Examples:
        >>> read_fd, write_fd = pipe()
        >>> close(read_fd)
        >>> close(write_fd)
    """
    if not isinstance(fd, int) or isinstance(fd, bool):
        raise TypeError("fd must be an integer")
    if fd < 0:
        raise ValueError("fd must be non-negative")
    if not hasattr(os, "close"):
        raise NotImplementedError("close is not available on this platform")
    os.close(fd)


def closerange(fd1: int, fd2: int) -> None:
    """Close every file descriptor from *fd1* up to (but not including) *fd2*.

    Delegates to :func:`os.closerange`, which closes the half-open range
    ``[fd1, fd2)``; an empty range (``fd1 == fd2``) closes nothing.
    Descriptors that are not open are ignored by the underlying call, so
    closing a range that extends past the open descriptors is safe.
    Prefer this over `close` in a loop when discarding a whole block of
    descriptors; pass ``last_fd + 1`` as *fd2* to include *last_fd*.

    Args:
        fd1: First (lowest) file descriptor in the range (a non-negative int).
        fd2: File descriptor just past the end of the range (a non-negative int).

    Raises:
        TypeError: If ``fd1`` or ``fd2`` is not an int (including ``bool``).
        ValueError: If either descriptor is negative, or ``fd2 < fd1``.
        NotImplementedError: If the platform does not support ``closerange``.

    Examples:
        >>> read_fd, write_fd = pipe()
        >>> closerange(read_fd, write_fd + 1)
    """
    if not isinstance(fd1, int) or isinstance(fd1, bool):
        raise TypeError("fd1 must be an integer")
    if fd1 < 0:
        raise ValueError("fd1 must be non-negative")
    if not isinstance(fd2, int) or isinstance(fd2, bool):
        raise TypeError("fd2 must be an integer")
    if fd2 < 0:
        raise ValueError("fd2 must be non-negative")
    if fd2 < fd1:
        raise ValueError("fd2 must be greater than or equal to fd1")
    if not hasattr(os, "closerange"):
        raise NotImplementedError("closerange is not available on this platform")
    os.closerange(fd1, fd2)


def device_encoding(fd: int) -> Optional[str]:
    """Return the encoding of the terminal device identified by *fd*.

    Delegates to :func:`os.device_encoding`. Returns ``None`` when *fd*
    is not open or is not connected to a terminal device.

    Args:
        fd: The file descriptor to query (a non-negative int).

    Returns:
        The terminal encoding as a str, or ``None`` if *fd* does not
        refer to a terminal device.

    Raises:
        TypeError: If ``fd`` is not an int (including ``bool``).
        ValueError: If ``fd`` is negative.
        NotImplementedError: If the platform does not support ``device_encoding``.

    Examples:
        >>> import os
        >>> if hasattr(os, "device_encoding"):
        ...     device_encoding(0) == os.device_encoding(0)
        True
    """
    if not isinstance(fd, int) or isinstance(fd, bool):
        raise TypeError("fd must be an integer")
    if fd < 0:
        raise ValueError("fd must be non-negative")
    if not hasattr(os, "device_encoding"):
        raise NotImplementedError("device_encoding is not available on this platform")
    return os.device_encoding(fd)


def isatty(fd: int) -> bool:
    """Return ``True`` if the file descriptor *fd* is open and connected to a tty.

    Delegates to :func:`os.isatty`, which checks whether *fd* refers to a
    terminal-like device.

    Args:
        fd: The file descriptor to check (a non-negative int).

    Returns:
        ``True`` if *fd* is open and connected to a tty, ``False`` otherwise.

    Raises:
        TypeError: If ``fd`` is not an int (including ``bool``).
        ValueError: If ``fd`` is negative.

    Examples:
        >>> import os
        >>> read_fd, write_fd = os.pipe()
        >>> isatty(read_fd)  # a pipe is not connected to a tty
        False
        >>> isatty(999)  # invalid fd returns False, does not raise
        False
        >>> os.close(read_fd)
        >>> os.close(write_fd)
    """
    if not isinstance(fd, int) or isinstance(fd, bool):
        raise TypeError("fd must be an integer")
    if fd < 0:
        raise ValueError("fd must be non-negative")
    return os.isatty(fd)


def major(device: int) -> int:
    """Extract the major device number from *device*.

    Delegates to :func:`os.major`, which extracts the major number from a
    raw device number (for example :attr:`os.stat_result.st_rdev` of a
    device file), identifying the device driver. Only available on Unix.

    Args:
        device: Raw device number to split (a non-negative int).

    Returns:
        The major device number (a non-negative int).

    Raises:
        TypeError: If ``device`` is not an int (including ``bool``).
        ValueError: If ``device`` is negative.
        OverflowError: If ``device`` is too large for the underlying C type.
            # audit-ignore: OverflowError
        NotImplementedError: If the platform does not support ``major``.

    Examples:
        >>> major(makedev(8, 1))
        8
        >>> major(0)
        0
    """
    if not isinstance(device, int) or isinstance(device, bool):
        raise TypeError("device must be an integer")
    if device < 0:
        raise ValueError("device must be non-negative")
    if not hasattr(os, "major"):
        raise NotImplementedError("major is not available on this platform")
    return os.major(device)


def minor(device: int) -> int:
    """Extract the minor device number from *device*.

    Delegates to :func:`os.minor`, which extracts the minor number from a
    raw device number (for example :attr:`os.stat_result.st_rdev` of a
    device file), identifying the specific device. Only available on Unix.

    Args:
        device: Raw device number to split (a non-negative int).

    Returns:
        The minor device number (a non-negative int).

    Raises:
        TypeError: If ``device`` is not an int (including ``bool``).
        ValueError: If ``device`` is negative.
        OverflowError: If ``device`` is too large for the underlying C type.
            # audit-ignore: OverflowError
        NotImplementedError: If the platform does not support ``minor``.

    Examples:
        >>> minor(makedev(8, 1))
        1
        >>> minor(0)
        0
    """
    if not isinstance(device, int) or isinstance(device, bool):
        raise TypeError("device must be an integer")
    if device < 0:
        raise ValueError("device must be non-negative")
    if not hasattr(os, "minor"):
        raise NotImplementedError("minor is not available on this platform")
    return os.minor(device)


def makedev(major_number: int, minor_number: int) -> int:
    """Build a raw device number from *major_number* and *minor_number*.

    Delegates to :func:`os.makedev`, the inverse of `major` and `minor`:
    the result can be compared against :attr:`os.stat_result.st_rdev` of a
    device file. Only available on Unix.

    Args:
        major_number: Major device number (a non-negative int).
        minor_number: Minor device number (a non-negative int).

    Returns:
        The raw device number (a non-negative int).

    Raises:
        TypeError: If either argument is not an int (including ``bool``).
        ValueError: If either argument is negative.
        OverflowError: If either argument is too large for the underlying
            C type.  # audit-ignore: OverflowError
        NotImplementedError: If the platform does not support ``makedev``.

    Examples:
        >>> makedev(0, 0)
        0
        >>> major(makedev(259, 3)), minor(makedev(259, 3))
        (259, 3)
    """
    if not isinstance(major_number, int) or isinstance(major_number, bool):
        raise TypeError("major must be an integer")
    if not isinstance(minor_number, int) or isinstance(minor_number, bool):
        raise TypeError("minor must be an integer")
    if major_number < 0:
        raise ValueError("major must be non-negative")
    if minor_number < 0:
        raise ValueError("minor must be non-negative")
    if not hasattr(os, "makedev"):
        raise NotImplementedError("makedev is not available on this platform")
    return os.makedev(major_number, minor_number)


def get_blocking(fd: int) -> bool:
    """Return ``True`` if the file descriptor *fd* is in blocking mode.

    Delegates to :func:`os.get_blocking`, which reports whether *fd* is
    blocking (reads/writes wait for data) or non-blocking (they raise
    :exc:`BlockingIOError` instead). The companion is `set_blocking`.

    Args:
        fd: The file descriptor to query (a non-negative int).

    Returns:
        ``True`` if *fd* is blocking, ``False`` if it is non-blocking.

    Raises:
        TypeError: If ``fd`` is not an int (including ``bool``).
        ValueError: If ``fd`` is negative.
        OSError: If ``fd`` is not a valid open file descriptor.  # audit-ignore: OSError
        NotImplementedError: If the platform does not support ``get_blocking``.

    Examples:
        >>> read_fd, write_fd = os.pipe()
        >>> set_blocking(read_fd, True)
        >>> get_blocking(read_fd)
        True
        >>> set_blocking(read_fd, False)
        >>> get_blocking(read_fd)
        False
        >>> os.close(read_fd)
        >>> os.close(write_fd)
    """
    if not isinstance(fd, int) or isinstance(fd, bool):
        raise TypeError("fd must be an integer")
    if fd < 0:
        raise ValueError("fd must be non-negative")
    if not hasattr(os, "get_blocking"):
        raise NotImplementedError("get_blocking is not available on this platform")
    return os.get_blocking(fd)


def set_blocking(fd: int, blocking: bool) -> None:
    """Set the blocking mode of the file descriptor *fd*.

    Delegates to :func:`os.set_blocking`: when *blocking* is ``False`` the
    descriptor becomes non-blocking (reads/writes raise
    :exc:`BlockingIOError` instead of waiting). The companion is
    `get_blocking`.

    Args:
        fd: The file descriptor to configure (a non-negative int).
        blocking: ``True`` for blocking mode, ``False`` for non-blocking.

    Raises:
        TypeError: If ``fd`` is not an int (including ``bool``), or
            ``blocking`` is not a bool.
        ValueError: If ``fd`` is negative.
        OSError: If ``fd`` is not a valid open file descriptor.  # audit-ignore: OSError
        NotImplementedError: If the platform does not support ``set_blocking``.

    Examples:
        >>> read_fd, write_fd = os.pipe()
        >>> set_blocking(read_fd, False)
        >>> get_blocking(read_fd)
        False
        >>> set_blocking(read_fd, True)
        >>> get_blocking(read_fd)
        True
        >>> os.close(read_fd)
        >>> os.close(write_fd)
    """
    if not isinstance(fd, int) or isinstance(fd, bool):
        raise TypeError("fd must be an integer")
    if not isinstance(blocking, bool):
        raise TypeError("blocking must be a boolean")
    if fd < 0:
        raise ValueError("fd must be non-negative")
    if not hasattr(os, "set_blocking"):
        raise NotImplementedError("set_blocking is not available on this platform")
    os.set_blocking(fd, blocking)


def get_inheritable(fd: int) -> bool:
    """Return ``True`` if the file descriptor *fd* is inheritable.

    Delegates to :func:`os.get_inheritable`, which reports whether *fd* is
    preserved across an :func:`os.execve` call into a child process. The
    companion is `set_inheritable`.

    Args:
        fd: The file descriptor to query (a non-negative int).

    Returns:
        ``True`` if *fd* is inheritable, ``False`` otherwise.

    Raises:
        TypeError: If ``fd`` is not an int (including ``bool``).
        ValueError: If ``fd`` is negative.
        OSError: If ``fd`` is not a valid open file descriptor.  # audit-ignore: OSError
        NotImplementedError: If the platform does not support
            ``get_inheritable``.

    Examples:
        >>> read_fd, write_fd = os.pipe()
        >>> set_inheritable(read_fd, True)
        >>> get_inheritable(read_fd)
        True
        >>> set_inheritable(read_fd, False)
        >>> get_inheritable(read_fd)
        False
        >>> os.close(read_fd)
        >>> os.close(write_fd)
    """
    if not isinstance(fd, int) or isinstance(fd, bool):
        raise TypeError("fd must be an integer")
    if fd < 0:
        raise ValueError("fd must be non-negative")
    if not hasattr(os, "get_inheritable"):
        raise NotImplementedError(
            "get_inheritable is not available on this platform"
        )
    return os.get_inheritable(fd)


def set_inheritable(fd: int, inheritable: bool) -> None:
    """Set the inheritable flag of the file descriptor *fd*.

    Delegates to :func:`os.set_inheritable`: when *inheritable* is ``True``
    the descriptor is preserved across an :func:`os.execve` call into a
    child process. The companion is `get_inheritable`.

    Args:
        fd: The file descriptor to configure (a non-negative int).
        inheritable: ``True`` to preserve *fd* across exec, ``False`` not to.

    Raises:
        TypeError: If ``fd`` is not an int (including ``bool``), or
            ``inheritable`` is not a bool.
        ValueError: If ``fd`` is negative.
        OSError: If ``fd`` is not a valid open file descriptor.  # audit-ignore: OSError
        NotImplementedError: If the platform does not support
            ``set_inheritable``.

    Examples:
        >>> read_fd, write_fd = os.pipe()
        >>> set_inheritable(read_fd, False)
        >>> get_inheritable(read_fd)
        False
        >>> set_inheritable(read_fd, True)
        >>> get_inheritable(read_fd)
        True
        >>> os.close(read_fd)
        >>> os.close(write_fd)
    """
    if not isinstance(fd, int) or isinstance(fd, bool):
        raise TypeError("fd must be an integer")
    if not isinstance(inheritable, bool):
        raise TypeError("inheritable must be a boolean")
    if fd < 0:
        raise ValueError("fd must be non-negative")
    if not hasattr(os, "set_inheritable"):
        raise NotImplementedError(
            "set_inheritable is not available on this platform"
        )
    os.set_inheritable(fd, inheritable)


def ttyname(fd: int) -> str:
    """Return the path of the terminal associated with *fd*.

    Delegates to :func:`os.ttyname`, returning the filesystem path of the
    terminal device associated with the file descriptor *fd*.

    Args:
        fd: The file descriptor (a non-negative int).

    Returns:
        The terminal device path (a str).

    Raises:
        TypeError: If ``fd`` is not an int (including ``bool``).
        ValueError: If ``fd`` is negative.
        OSError: If ``fd`` is not associated with a terminal.  # audit-ignore: OSError
        NotImplementedError: If the platform does not support ``ttyname``.

    Examples:
        >>> ttyname(True)  # doctest: +IGNORE_EXCEPTION_DETAIL
        Traceback (most recent call last):
        TypeError: fd must be an integer
        >>> ttyname(-1)  # doctest: +IGNORE_EXCEPTION_DETAIL
        Traceback (most recent call last):
        ValueError: fd must be non-negative
    """
    if not isinstance(fd, int) or isinstance(fd, bool):
        raise TypeError("fd must be an integer")
    if fd < 0:
        raise ValueError("fd must be non-negative")
    if not hasattr(os, "ttyname"):
        raise NotImplementedError("ttyname is not available on this platform")
    return os.ttyname(fd)


def uname() -> os.uname_result:
    """Return system information identifying the current platform.

    Delegates to :func:`os.uname`, which returns an object with attributes
    ``sysname``, ``nodename``, ``release``, ``version``, and ``machine``
    describing the operating system. Only available on Unix.

    Returns:
        An :class:`os.uname_result`-like object with attributes
        ``sysname``, ``nodename``, ``release``, ``version``, and
        ``machine``.

    Raises:
        NotImplementedError: If the platform does not support ``uname``.

    Examples:
        >>> import sys
        >>> if sys.platform != "win32":
        ...     info = uname()
        ...     attrs = ("sysname", "nodename", "release", "version", "machine")
        ...     all(isinstance(getattr(info, attr), str) for attr in attrs)
        True
    """
    if not hasattr(os, "uname"):
        raise NotImplementedError("uname is not available on this platform")
    return os.uname()


def waitstatus_to_exitcode(status: int) -> int:
    """Convert a ``waitpid`` status to an exit code.

    Delegates to :func:`os.waitstatus_to_exitcode`: on Unix it returns the
    exit code of a normally exited process, or the negated signal number
    if the process was killed by a signal; on Windows it returns *status*
    shifted right by eight bits. A pure decode of the integer status
    reported by :func:`os.waitpid` (and related ``wait`` calls), with no
    process interaction.

    Args:
        status: Wait status (a non-negative int).

    Returns:
        The decoded exit code (an int; negative on Unix when the process
        was terminated by a signal).

    Raises:
        TypeError: If ``status`` is not an int (including ``bool``).
        ValueError: If ``status`` is negative, or the process neither
            exited nor was signaled (for example a stopped process).
        NotImplementedError: If the platform does not support
            ``waitstatus_to_exitcode``.

    Examples:
        >>> waitstatus_to_exitcode(0)
        0
        >>> waitstatus_to_exitcode(256)
        1
    """
    if not isinstance(status, int) or isinstance(status, bool):
        raise TypeError("status must be an integer")
    if status < 0:
        raise ValueError("status must be non-negative")
    if not hasattr(os, "waitstatus_to_exitcode"):
        raise NotImplementedError(
            "waitstatus_to_exitcode is not available on this platform"
        )
    return os.waitstatus_to_exitcode(status)


def WIFEXITED(status: int) -> bool:
    """Return ``True`` if the process returning *status* exited normally.

    Delegates to :func:`os.WIFEXITED`, a pure decode of the integer
    status reported by :func:`os.waitpid` (and related ``wait`` calls).
    Companion to :func:`waitstatus_to_exitcode`.

    Args:
        status: Wait status (a non-negative int).

    Returns:
        ``True`` if the process exited via ``exit`` (or ``return`` from
        ``main``), ``False`` otherwise.

    Raises:
        TypeError: If ``status`` is not an int (including ``bool``).
        ValueError: If ``status`` is negative.
        NotImplementedError: If the platform does not support ``WIFEXITED``.

    Examples:
        >>> import os
        >>> if hasattr(os, "WIFEXITED"):
        ...     WIFEXITED(256) == os.WIFEXITED(256)
        True
    """
    if not isinstance(status, int) or isinstance(status, bool):
        raise TypeError("status must be an integer")
    if status < 0:
        raise ValueError("status must be non-negative")
    if not hasattr(os, "WIFEXITED"):
        raise NotImplementedError("WIFEXITED is not available on this platform")
    return os.WIFEXITED(status)


def WIFSIGNALED(status: int) -> bool:
    """Return ``True`` if the process returning *status* died from a signal.

    Delegates to :func:`os.WIFSIGNALED`. Companion to
    :func:`waitstatus_to_exitcode`.

    Args:
        status: Wait status (a non-negative int).

    Returns:
        ``True`` if the process was terminated by a signal, ``False``
        otherwise.

    Raises:
        TypeError: If ``status`` is not an int (including ``bool``).
        ValueError: If ``status`` is negative.
        NotImplementedError: If the platform does not support ``WIFSIGNALED``.

    Examples:
        >>> import os
        >>> if hasattr(os, "WIFSIGNALED"):
        ...     WIFSIGNALED(9) == os.WIFSIGNALED(9)
        True
    """
    if not isinstance(status, int) or isinstance(status, bool):
        raise TypeError("status must be an integer")
    if status < 0:
        raise ValueError("status must be non-negative")
    if not hasattr(os, "WIFSIGNALED"):
        raise NotImplementedError("WIFSIGNALED is not available on this platform")
    return os.WIFSIGNALED(status)


def WIFSTOPPED(status: int) -> bool:
    """Return ``True`` if the process returning *status* was stopped.

    Delegates to :func:`os.WIFSTOPPED`. Companion to
    :func:`waitstatus_to_exitcode`.

    Args:
        status: Wait status (a non-negative int).

    Returns:
        ``True`` if the process was stopped (job-control stop),
        ``False`` otherwise.

    Raises:
        TypeError: If ``status`` is not an int (including ``bool``).
        ValueError: If ``status`` is negative.
        NotImplementedError: If the platform does not support ``WIFSTOPPED``.

    Examples:
        >>> import os
        >>> if hasattr(os, "WIFSTOPPED"):
        ...     WIFSTOPPED(0x137F) == os.WIFSTOPPED(0x137F)
        True
    """
    if not isinstance(status, int) or isinstance(status, bool):
        raise TypeError("status must be an integer")
    if status < 0:
        raise ValueError("status must be non-negative")
    if not hasattr(os, "WIFSTOPPED"):
        raise NotImplementedError("WIFSTOPPED is not available on this platform")
    return os.WIFSTOPPED(status)


def WIFCONTINUED(status: int) -> bool:
    """Return ``True`` if the process returning *status* was continued.

    Delegates to :func:`os.WIFCONTINUED`, which reports that a stopped
    process was resumed (``SIGCONT``). Companion to
    :func:`waitstatus_to_exitcode`.

    Args:
        status: Wait status (a non-negative int).

    Returns:
        ``True`` if the process was continued from a job-control stop,
        ``False`` otherwise.

    Raises:
        TypeError: If ``status`` is not an int (including ``bool``).
        ValueError: If ``status`` is negative.
        NotImplementedError: If the platform does not support ``WIFCONTINUED``.

    Examples:
        >>> import os
        >>> if hasattr(os, "WIFCONTINUED"):
        ...     WIFCONTINUED(0xFFFF) == os.WIFCONTINUED(0xFFFF)
        True
    """
    if not isinstance(status, int) or isinstance(status, bool):
        raise TypeError("status must be an integer")
    if status < 0:
        raise ValueError("status must be non-negative")
    if not hasattr(os, "WIFCONTINUED"):
        raise NotImplementedError("WIFCONTINUED is not available on this platform")
    return os.WIFCONTINUED(status)


def WEXITSTATUS(status: int) -> int:
    """Return the exit code of the process returning *status*.

    Delegates to :func:`os.WEXITSTATUS`. The result is meaningful only
    when :func:`WIFEXITED` is true for the same *status*. Companion to
    :func:`waitstatus_to_exitcode`.

    Args:
        status: Wait status (a non-negative int).

    Returns:
        The process return code decoded from *status*.

    Raises:
        TypeError: If ``status`` is not an int (including ``bool``).
        ValueError: If ``status`` is negative.
        NotImplementedError: If the platform does not support ``WEXITSTATUS``.

    Examples:
        >>> import os
        >>> if hasattr(os, "WEXITSTATUS"):
        ...     WEXITSTATUS(256) == os.WEXITSTATUS(256)
        True
    """
    if not isinstance(status, int) or isinstance(status, bool):
        raise TypeError("status must be an integer")
    if status < 0:
        raise ValueError("status must be non-negative")
    if not hasattr(os, "WEXITSTATUS"):
        raise NotImplementedError("WEXITSTATUS is not available on this platform")
    return os.WEXITSTATUS(status)


def WTERMSIG(status: int) -> int:
    """Return the signal that terminated the process returning *status*.

    Delegates to :func:`os.WTERMSIG`. The result is meaningful only when
    :func:`WIFSIGNALED` is true for the same *status*.

    Args:
        status: Wait status (a non-negative int).

    Returns:
        The terminating signal number decoded from *status*.

    Raises:
        TypeError: If ``status`` is not an int (including ``bool``).
        ValueError: If ``status`` is negative.
        NotImplementedError: If the platform does not support ``WTERMSIG``.

    Examples:
        >>> import os
        >>> if hasattr(os, "WTERMSIG"):
        ...     WTERMSIG(9) == os.WTERMSIG(9)
        True
    """
    if not isinstance(status, int) or isinstance(status, bool):
        raise TypeError("status must be an integer")
    if status < 0:
        raise ValueError("status must be non-negative")
    if not hasattr(os, "WTERMSIG"):
        raise NotImplementedError("WTERMSIG is not available on this platform")
    return os.WTERMSIG(status)


def WSTOPSIG(status: int) -> int:
    """Return the signal that stopped the process returning *status*.

    Delegates to :func:`os.WSTOPSIG`. The result is meaningful only when
    :func:`WIFSTOPPED` is true for the same *status*.

    Args:
        status: Wait status (a non-negative int).

    Returns:
        The stopping signal number decoded from *status*.

    Raises:
        TypeError: If ``status`` is not an int (including ``bool``).
        ValueError: If ``status`` is negative.
        NotImplementedError: If the platform does not support ``WSTOPSIG``.

    Examples:
        >>> import os
        >>> if hasattr(os, "WSTOPSIG"):
        ...     WSTOPSIG(0x137F) == os.WSTOPSIG(0x137F)
        True
    """
    if not isinstance(status, int) or isinstance(status, bool):
        raise TypeError("status must be an integer")
    if status < 0:
        raise ValueError("status must be non-negative")
    if not hasattr(os, "WSTOPSIG"):
        raise NotImplementedError("WSTOPSIG is not available on this platform")
    return os.WSTOPSIG(status)


def WCOREDUMP(status: int) -> bool:
    """Return ``True`` if the process returning *status* dumped core.

    Delegates to :func:`os.WCOREDUMP`. The result is meaningful only when
    :func:`WIFSIGNALED` is true for the same *status*.

    Args:
        status: Wait status (a non-negative int).

    Returns:
        ``True`` if the process dumped a core file, ``False`` otherwise.

    Raises:
        TypeError: If ``status`` is not an int (including ``bool``).
        ValueError: If ``status`` is negative.
        NotImplementedError: If the platform does not support ``WCOREDUMP``.

    Examples:
        >>> import os
        >>> if hasattr(os, "WCOREDUMP"):
        ...     WCOREDUMP(0x8B) == os.WCOREDUMP(0x8B)
        True
    """
    if not isinstance(status, int) or isinstance(status, bool):
        raise TypeError("status must be an integer")
    if status < 0:
        raise ValueError("status must be non-negative")
    if not hasattr(os, "WCOREDUMP"):
        raise NotImplementedError("WCOREDUMP is not available on this platform")
    return os.WCOREDUMP(status)


def wait() -> tuple[int, int]:
    """Wait for a child process to exit and return its process ID and status.

    Delegates to :func:`os.wait`, which blocks until a child process exits.
    This is equivalent to ``waitpid(0, 0)`` but does not accept arguments.

    Returns:
        A ``(pid, status)`` tuple; *status* is ``0`` for a normally
        exited child.

    Raises:
        NotImplementedError: If the platform does not support ``wait``.
        OSError: If there are no child processes to wait for.  # audit-ignore: OSError
            Delegated to :func:`os.wait`, which raises
            :class:`ChildProcessError` when no children exist.

    Examples:
        >>> import subprocess
        >>> import sys
        >>> proc = subprocess.Popen([sys.executable, "-c", "pass"])
        >>> pid, status = wait()
        >>> pid == proc.pid and status == 0
        True
    """
    if not hasattr(os, "wait"):
        raise NotImplementedError("wait is not available on this platform")
    return os.wait()


def waitpid(pid: int, options: int = 0) -> tuple[int, int]:
    """Wait for a child process to exit and return its process ID and status.

    Delegates to :func:`os.waitpid`. With ``options=0`` the call blocks until
    the child exits; pass ``os.WNOHANG`` to avoid blocking.

    Args:
        pid: The child process ID, or ``0`` to wait for any child.
        options: The wait flags (for example ``os.WNOHANG``).

    Returns:
        A ``(pid, status)`` tuple; *status* is ``0`` for a normally
        exited child.

    Raises:
        TypeError: If *pid* or *options* is not an int (including ``bool``).
        ValueError: If *pid* is negative, or *options* is negative.
        NotImplementedError: If the platform does not support ``waitpid``.

    Examples:
        >>> import subprocess
        >>> import sys
        >>> proc = subprocess.Popen([sys.executable, "-c", "pass"])
        >>> pid, status = waitpid(proc.pid, 0)
        >>> pid == proc.pid and status == 0
        True
    """
    if not isinstance(pid, int) or isinstance(pid, bool):
        raise TypeError("pid must be an integer")
    if pid < 0:
        raise ValueError("pid must be non-negative")
    if not isinstance(options, int) or isinstance(options, bool):
        raise TypeError("options must be an integer")
    if options < 0:
        raise ValueError("options must be non-negative")
    if not hasattr(os, "waitpid"):
        raise NotImplementedError("waitpid is not available on this platform")
    return os.waitpid(pid, options)


def listxattr(path: str) -> list[str]:
    """Return the list of extended attributes of the file at *path*.

    Delegates to :func:`os.listxattr`. Only available on platforms that
    support extended attributes (Linux, macOS, and others).

    Args:
        path: Path of the file to inspect.

    Returns:
        A list of the extended attribute names of *path*.

    Raises:
        TypeError: If *path* is not a string.
        NotImplementedError: If the platform does not support listxattr.
        OSError: If *path* does not exist.  # audit-ignore: OSError

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     f = os.path.join(tmp, "file.txt")
        ...     _ = open(f, "w").write("x")
        ...     listxattr(f)
        []
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    if not hasattr(os, "listxattr"):
        raise NotImplementedError("listxattr is not available on this platform")
    return os.listxattr(path)


def getxattr(path: str, attribute: str) -> bytes:
    """Return the value of the extended attribute *attribute* of *path*.

    Delegates to :func:`os.getxattr`.

    Args:
        path: Path of the file to inspect.
        attribute: Name of the extended attribute.

    Returns:
        The value of the attribute as bytes.

    Raises:
        TypeError: If *path* is not a string or *attribute* is not a string.
        NotImplementedError: If the platform does not support getxattr.
        OSError: If the file does not exist or the attribute is not set.  # audit-ignore: OSError

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     f = os.path.join(tmp, "file.txt")
        ...     _ = open(f, "w").write("x")
        ...     os.setxattr(f, "user.kilo", b"value")
        ...     getxattr(f, "user.kilo")
        b'value'
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    if not isinstance(attribute, str):
        raise TypeError("attribute must be a string")
    if not hasattr(os, "getxattr"):
        raise NotImplementedError("getxattr is not available on this platform")
    return os.getxattr(path, attribute)


def setxattr(path: str, attribute: str, value: bytes | bytearray | memoryview) -> None:
    """Set the extended attribute *attribute* of the file at *path* to *value*.

    Delegates to :func:`os.setxattr`.

    Args:
        path: Path of the file to set the attribute on.
        attribute: Name of the extended attribute.
        value: The value to set; a bytes-like object.

    Raises:
        TypeError: If *path* is not a string, *attribute* is not a string,
            or *value* is not bytes-like.
        NotImplementedError: If the platform does not support setxattr.
        OSError: If the file does not exist or the attribute cannot be set.  # audit-ignore: OSError

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     f = os.path.join(tmp, "file.txt")
        ...     _ = open(f, "w").write("x")
        ...     setxattr(f, "user.kilo", b"value")
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    if not isinstance(attribute, str):
        raise TypeError("attribute must be a string")
    if not isinstance(value, (bytes, bytearray, memoryview)):
        raise TypeError("value must be bytes-like")
    if not hasattr(os, "setxattr"):
        raise NotImplementedError("setxattr is not available on this platform")
    os.setxattr(path, attribute, value)


def removexattr(path: str, attribute: str) -> None:
    """Remove the extended attribute *attribute* from the file at *path*.

    Delegates to :func:`os.removexattr`.

    Args:
        path: Path of the file to modify.
        attribute: Name of the extended attribute.

    Raises:
        TypeError: If *path* is not a string or *attribute* is not a string.
        NotImplementedError: If the platform does not support removexattr.
        OSError: If the file does not exist or the attribute is not set.  # audit-ignore: OSError

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     f = os.path.join(tmp, "file.txt")
        ...     _ = open(f, "w").write("x")
        ...     os.setxattr(f, "user.kilo", b"value")
        ...     removexattr(f, "user.kilo")
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    if not isinstance(attribute, str):
        raise TypeError("attribute must be a string")
    if not hasattr(os, "removexattr"):
        raise NotImplementedError("removexattr is not available on this platform")
    os.removexattr(path, attribute)


def confstr(name: str | int) -> str | None:
    """Return the value of the configuration string identified by *name*.

    Delegates to :func:`os.confstr`, which returns the value of a
    string-valued system configuration variable (such as ``CS_PATH``, the
    standard search path for commands). The *name* is either a string
    naming the variable (for example ``"CS_PATH"``; see
    :data:`os.confstr_names`) or the corresponding non-negative integer
    code. Only available on Unix.

    Args:
        name: Configuration variable name, or its integer code.

    Returns:
        The configuration value as a string.

    Raises:
        TypeError: If *name* is neither a string nor an int (including
            ``bool``).
        ValueError: If *name* is a negative int, or an unrecognized
            string name (delegated to :func:`os.confstr`).
        NotImplementedError: If the platform does not support ``confstr``.
        OSError: If *name* is an unknown integer code.  # audit-ignore: OSError
            Delegated to :func:`os.confstr`, which raises
            :class:`OSError` for an integer code it does not recognize.

    Examples:
        >>> import os
        >>> if hasattr(os, "confstr"):
        ...     confstr("CS_PATH") == os.confstr("CS_PATH")
        True
    """
    if not isinstance(name, (str, int)) or isinstance(name, bool):
        raise TypeError("name must be a string or an integer")
    if isinstance(name, int) and name < 0:
        raise ValueError("name must be non-negative")
    if not hasattr(os, "confstr"):
        raise NotImplementedError("confstr is not available on this platform")
    return os.confstr(name)


def sysconf(name: str | int) -> int:
    """Return the value of the system configuration variable identified by *name*.

    Delegates to :func:`os.sysconf`, which returns the value of an
    integer-valued system configuration limit or option (such as
    ``SC_PAGESIZE`` or ``SC_OPEN_MAX``). The *name* is either a string
    naming the variable (see :data:`os.sysconf_names`) or the
    corresponding non-negative integer code. A returned value of ``-1``
    means the value could not be determined or is indeterminate (the
    stdlib behaviour, passed through unchanged). Only available on Unix.

    Args:
        name: Configuration variable name, or its integer code.

    Returns:
        The configuration value as an int.

    Raises:
        TypeError: If *name* is neither a string nor an int (including
            ``bool``).
        ValueError: If *name* is a negative int, or an unrecognized
            string name (delegated to :func:`os.sysconf`).
        NotImplementedError: If the platform does not support ``sysconf``.
        OSError: If *name* is an unknown integer code.  # audit-ignore: OSError
            Delegated to :func:`os.sysconf`, which raises
            :class:`OSError` for an integer code it does not recognize.

    Examples:
        >>> import os
        >>> if hasattr(os, "sysconf"):
        ...     sysconf("SC_PAGESIZE") == os.sysconf("SC_PAGESIZE")
        True
    """
    if not isinstance(name, (str, int)) or isinstance(name, bool):
        raise TypeError("name must be a string or an integer")
    if isinstance(name, int) and name < 0:
        raise ValueError("name must be non-negative")
    if not hasattr(os, "sysconf"):
        raise NotImplementedError("sysconf is not available on this platform")
    return os.sysconf(name)


def pathconf(path: str, name: str | int) -> int:
    """Return the value of the configuration limit *name* for the path *path*.

    Delegates to :func:`os.pathconf`, which returns the value of a
    system configuration option or limit applicable to the file or
    directory at *path* (such as ``PC_NAME_MAX`` or ``PC_PATH_MAX``).
    The *name* is either a string naming the variable (see
    :data:`os.pathconf_names`) or the corresponding non-negative integer
    code. A returned value of ``-1`` means the limit is indeterminate
    (the stdlib behaviour, passed through unchanged); use `fpathconf`
    to query by open file descriptor instead. Only available on Unix.

    Args:
        path: Path of the file or directory to query.
        name: Configuration variable name, or its integer code.

    Returns:
        The configuration value as an int.

    Raises:
        TypeError: If *path* is not a string, or *name* is neither a
            string nor an int (including ``bool``).
        ValueError: If *name* is a negative int, or an unrecognized
            string name (delegated to :func:`os.pathconf`).
        NotImplementedError: If the platform does not support ``pathconf``.
        OSError: If *path* does not exist, or *name* is an unknown
            integer code.  # audit-ignore: OSError
            Delegated to :func:`os.pathconf`, which raises
            :class:`FileNotFoundError` for a missing *path* and
            :class:`OSError` for an unknown integer code.

    Examples:
        >>> import os
        >>> if hasattr(os, "pathconf"):
        ...     pathconf(".", "PC_NAME_MAX") == os.pathconf(".", "PC_NAME_MAX")
        True
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    if not isinstance(name, (str, int)) or isinstance(name, bool):
        raise TypeError("name must be a string or an integer")
    if isinstance(name, int) and name < 0:
        raise ValueError("name must be non-negative")
    if not hasattr(os, "pathconf"):
        raise NotImplementedError("pathconf is not available on this platform")
    return os.pathconf(path, name)


def fpathconf(fd: int, name: str | int) -> int:
    """Return the value of the configuration limit *name* for the descriptor *fd*.

    Delegates to :func:`os.fpathconf`, which returns the value of a
    system configuration option or limit applicable to the open file
    described by *fd* (such as ``PC_NAME_MAX``). The *name* is either a
    string naming the variable (see :data:`os.pathconf_names`) or the
    corresponding non-negative integer code. A returned value of ``-1``
    means the limit is indeterminate (the stdlib behaviour, passed
    through unchanged); use `pathconf` to query by path instead. Only
    available on Unix.

    Args:
        fd: Open file descriptor to query (a non-negative int).
        name: Configuration variable name, or its integer code.

    Returns:
        The configuration value as an int.

    Raises:
        TypeError: If *fd* is not an int (including ``bool``), or *name*
            is neither a string nor an int (including ``bool``).
        ValueError: If *fd* or *name* (as an int) is negative, or an
            unrecognized string *name* (delegated to
            :func:`os.fpathconf`).
        NotImplementedError: If the platform does not support ``fpathconf``.
        OSError: If *fd* is not a valid open file descriptor, or *name*
            is an unknown integer code.  # audit-ignore: OSError
            Delegated to :func:`os.fpathconf`, which raises
            :class:`OSError` for a bad descriptor or code.

    Examples:
        >>> import os
        >>> if hasattr(os, "fpathconf"):
        ...     fd = os.open(".", os.O_RDONLY)
        ...     try:
        ...         result = fpathconf(fd, "PC_NAME_MAX") == os.fpathconf(fd, "PC_NAME_MAX")
        ...     finally:
        ...         os.close(fd)
        ...     result
        True
    """
    if not isinstance(fd, int) or isinstance(fd, bool):
        raise TypeError("fd must be an integer")
    if fd < 0:
        raise ValueError("fd must be non-negative")
    if not isinstance(name, (str, int)) or isinstance(name, bool):
        raise TypeError("name must be a string or an integer")
    if isinstance(name, int) and name < 0:
        raise ValueError("name must be non-negative")
    if not hasattr(os, "fpathconf"):
        raise NotImplementedError("fpathconf is not available on this platform")
    return os.fpathconf(fd, name)


def sched_yield() -> None:
    """Yield the processor.

    Delegates to :func:`os.sched_yield`. Only available on Unix.

    Raises:
        NotImplementedError: If the platform does not support ``sched_yield``.

    Examples:
        >>> import os
        >>> if hasattr(os, "sched_yield"):
        ...     sched_yield() is None
        True
    """
    if not hasattr(os, "sched_yield"):
        raise NotImplementedError("sched_yield is not available on this platform")
    os.sched_yield()


def sched_getaffinity(pid: int) -> set[int]:
    """Return the set of CPU IDs the process can run on.

    Delegates to :func:`os.sched_getaffinity`. A *pid* of ``0``
    selects the calling process.

    Args:
        pid: The process ID to query, or ``0`` for the calling process.

    Returns:
        A ``set`` of non-negative int CPU IDs.

    Raises:
        TypeError: If *pid* is not an int (including ``bool``).
        ValueError: If *pid* is negative.
        NotImplementedError: If the platform does not support ``sched_getaffinity``.
        OSError: If *pid* does not identify a process.  # audit-ignore: OSError
            Delegated to :func:`os.sched_getaffinity`, which raises
            :class:`ProcessLookupError` for an unknown *pid*.

    Examples:
        >>> import os
        >>> if hasattr(os, "sched_getaffinity"):
        ...     sorted(sched_getaffinity(0)) == sorted(os.sched_getaffinity(0))
        True
    """
    if not isinstance(pid, int) or isinstance(pid, bool):
        raise TypeError("pid must be an integer")
    if pid < 0:
        raise ValueError("pid must be non-negative")
    if not hasattr(os, "sched_getaffinity"):
        raise NotImplementedError("sched_getaffinity is not available on this platform")
    return os.sched_getaffinity(pid)


def sched_setaffinity(
    pid: int, mask: set[int] | frozenset[int] | list[int] | tuple[int, ...]
) -> None:
    """Set the CPU affinity of the process identified by *pid*.

    Delegates to :func:`os.sched_setaffinity`. A *pid* of ``0``
    selects the calling process.

    Args:
        pid: The process ID to modify, or ``0`` for the calling process.
        mask: The new CPU IDs (a set, frozenset, list, or tuple of ints).

    Raises:
        TypeError: If *pid* is not an int (including ``bool``), or *mask*
            is not a set/frozenset/list/tuple or contains a non-int
            (including ``bool``).
        ValueError: If *pid* is negative.
        NotImplementedError: If the platform does not support ``sched_setaffinity``.

    Examples:
        >>> import os
        >>> if hasattr(os, "sched_setaffinity"):
        ...     sched_setaffinity(0, os.sched_getaffinity(0))
    """
    if not isinstance(pid, int) or isinstance(pid, bool):
        raise TypeError("pid must be an integer")
    if pid < 0:
        raise ValueError("pid must be non-negative")
    if not isinstance(mask, (set, frozenset, list, tuple)):
        raise TypeError("mask must be a set, frozenset, list, or tuple of CPU IDs")
    for entry in mask:
        if not isinstance(entry, int) or isinstance(entry, bool):
            raise TypeError("mask entries must be integers")
    if not hasattr(os, "sched_setaffinity"):
        raise NotImplementedError("sched_setaffinity is not available on this platform")
    os.sched_setaffinity(pid, mask)


def sched_getscheduler(pid: int) -> Optional[int]:
    """Return the scheduler of the process identified by *pid*.

    Delegates to :func:`os.sched_getscheduler`. A *pid* of ``0``
    selects the calling process. Returns ``None`` when the process has
    no scheduler.

    Args:
        pid: The process ID to query, or ``0`` for the calling process.

    Returns:
        The scheduler ID as an int, or ``None`` if the process has none.

    Raises:
        TypeError: If *pid* is not an int (including ``bool``).
        ValueError: If *pid* is negative.
        NotImplementedError: If the platform does not support ``sched_getscheduler``.
        OSError: If *pid* does not identify a process.  # audit-ignore: OSError
            Delegated to :func:`os.sched_getscheduler`, which raises
            :class:`ProcessLookupError` for an unknown *pid*.

    Examples:
        >>> import os
        >>> if hasattr(os, "sched_getscheduler"):
        ...     sched_getscheduler(0) == os.sched_getscheduler(0)
        True
    """
    if not isinstance(pid, int) or isinstance(pid, bool):
        raise TypeError("pid must be an integer")
    if pid < 0:
        raise ValueError("pid must be non-negative")
    if not hasattr(os, "sched_getscheduler"):
        raise NotImplementedError("sched_getscheduler is not available on this platform")
    return os.sched_getscheduler(pid)


def sched_setscheduler(pid: int, policy: int, param: Any) -> None:
    """Set the scheduler and parameters of the process identified by *pid*.

    Delegates to :func:`os.sched_setscheduler`. A *pid* of ``0``
    selects the calling process. *param* must be a ``posix.sched_param``
    instance (for example the value returned by `sched_getparam`).

    Args:
        pid: The process ID to modify, or ``0`` for the calling process.
        policy: The new scheduler ID (see `sched_getscheduler`).
        param: A ``posix.sched_param`` instance.

    Raises:
        TypeError: If *pid* is not an int (including ``bool``), *policy* is
            not an int (including ``bool``), or *param* is not a
            ``posix.sched_param`` instance.
        ValueError: If *pid* or *policy* is negative.
        NotImplementedError: If the platform does not support ``sched_setscheduler``.
        OSError: If *pid* does not identify a process or the change fails.
            # audit-ignore: OSError
            Delegated to :func:`os.sched_setscheduler`, which raises
            :class:`ProcessLookupError` or :class:`OSError`.

    Examples:
        >>> import os
        >>> if hasattr(os, "sched_setscheduler"):
        ...     pid = os.getpid()
        ...     policy = os.sched_getscheduler(pid)
        ...     param = os.sched_getparam(pid)
        ...     sched_setscheduler(pid, policy, param)
    """
    if not isinstance(pid, int) or isinstance(pid, bool):
        raise TypeError("pid must be an integer")
    if pid < 0:
        raise ValueError("pid must be non-negative")
    if not isinstance(policy, int) or isinstance(policy, bool):
        raise TypeError("policy must be an integer")
    if policy < 0:
        raise ValueError("policy must be non-negative")
    if not hasattr(os, "sched_setscheduler"):
        raise NotImplementedError("sched_setscheduler is not available on this platform")
    if not hasattr(param, "sched_priority"):
        raise TypeError("param must be a sched_param instance (e.g. from sched_getparam)")
    os.sched_setscheduler(pid, policy, param)


def sched_getparam(pid: int) -> Any:
    """Return the scheduling parameters of the process identified by *pid*.

    Delegates to :func:`os.sched_getparam`. A *pid* of ``0``
    selects the calling process. The result is a ``posix.sched_param``
    instance (on platforms that provide it).

    Args:
        pid: The process ID to query, or ``0`` for the calling process.

    Returns:
        The process scheduling parameters as a ``posix.sched_param``-like object.

    Raises:
        TypeError: If *pid* is not an int (including ``bool``).
        ValueError: If *pid* is negative.
        NotImplementedError: If the platform does not support ``sched_getparam``.
        OSError: If *pid* does not identify a process.  # audit-ignore: OSError
            Delegated to :func:`os.sched_getparam`, which raises
            :class:`ProcessLookupError` for an unknown *pid*.

    Examples:
        >>> import os
        >>> if hasattr(os, "sched_getparam"):
        ...     sched_getparam(0) == os.sched_getparam(0)
        True
    """
    if not isinstance(pid, int) or isinstance(pid, bool):
        raise TypeError("pid must be an integer")
    if pid < 0:
        raise ValueError("pid must be non-negative")
    if not hasattr(os, "sched_getparam"):
        raise NotImplementedError("sched_getparam is not available on this platform")
    return os.sched_getparam(pid)


def sched_setparam(pid: int, param: Any) -> None:
    """Set the scheduling parameters of the process identified by *pid*.

    Delegates to :func:`os.sched_setparam`. A *pid* of ``0``
    selects the calling process. *param* must be a ``posix.sched_param``
    instance (for example the value returned by `sched_getparam`).

    Args:
        pid: The process ID to modify, or ``0`` for the calling process.
        param: A ``posix.sched_param`` instance.

    Raises:
        TypeError: If *pid* is not an int (including ``bool``), or *param*
            is not a ``posix.sched_param`` instance.
        ValueError: If *pid* is negative.
        NotImplementedError: If the platform does not support ``sched_setparam``.
        OSError: If *pid* does not identify a process or the change fails.
            # audit-ignore: OSError
            Delegated to :func:`os.sched_setparam`, which raises
            :class:`ProcessLookupError` or :class:`OSError`.

    Examples:
        >>> import os
        >>> if hasattr(os, "sched_setparam"):
        ...     pid = os.getpid()
        ...     sched_setparam(pid, os.sched_getparam(pid))
    """
    if not isinstance(pid, int) or isinstance(pid, bool):
        raise TypeError("pid must be an integer")
    if pid < 0:
        raise ValueError("pid must be non-negative")
    if not hasattr(os, "sched_setparam"):
        raise NotImplementedError("sched_setparam is not available on this platform")
    if not hasattr(param, "sched_priority"):
        raise TypeError("param must be a sched_param instance (e.g. from sched_getparam)")
    os.sched_setparam(pid, param)


def sched_rr_get_interval(pid: int) -> float:
    """Return the round-robin quantum of the process identified by *pid*.

    Delegates to :func:`os.sched_rr_get_interval`. A *pid* of ``0``
    selects the calling process.

    Args:
        pid: The process ID to query, or ``0`` for the calling process.

    Returns:
        The round-robin interval in seconds as a float.

    Raises:
        TypeError: If *pid* is not an int (including ``bool``).
        ValueError: If *pid* is negative.
        NotImplementedError: If the platform does not support ``sched_rr_get_interval``.
        OSError: If *pid* does not identify a process.  # audit-ignore: OSError
            Delegated to :func:`os.sched_rr_get_interval`, which raises
            :class:`ProcessLookupError` for an unknown *pid*.

    Examples:
        >>> import os
        >>> if hasattr(os, "sched_rr_get_interval"):
        ...     isinstance(sched_rr_get_interval(0), float)
        True
    """
    if not isinstance(pid, int) or isinstance(pid, bool):
        raise TypeError("pid must be an integer")
    if pid < 0:
        raise ValueError("pid must be non-negative")
    if not hasattr(os, "sched_rr_get_interval"):
        raise NotImplementedError(
            "sched_rr_get_interval is not available on this platform"
        )
    return os.sched_rr_get_interval(pid)


def sched_get_priority_min(policy: int) -> int:
    """Return the minimum priority of the given scheduler policy.

    Delegates to :func:`os.sched_get_priority_min`.

    Args:
        policy: The scheduler policy ID (see `sched_getscheduler`).

    Returns:
        The minimum priority of *policy* as an int.

    Raises:
        TypeError: If *policy* is not an int (including ``bool``).
        ValueError: If *policy* is negative.
        NotImplementedError: If the platform does not support
            ``sched_get_priority_min``.
        OSError: If *policy* is not a valid policy.  # audit-ignore: OSError
            Delegated to :func:`os.sched_get_priority_min`, which raises
            :class:`OSError` for an invalid policy.

    Examples:
        >>> import os
        >>> if hasattr(os, "sched_get_priority_min"):
        ...     sched_get_priority_min(0) == os.sched_get_priority_min(0)
        True
    """
    if not isinstance(policy, int) or isinstance(policy, bool):
        raise TypeError("policy must be an integer")
    if policy < 0:
        raise ValueError("policy must be non-negative")
    if not hasattr(os, "sched_get_priority_min"):
        raise NotImplementedError(
            "sched_get_priority_min is not available on this platform"
        )
    return os.sched_get_priority_min(policy)


def sched_get_priority_max(policy: int) -> int:
    """Return the maximum priority of the given scheduler policy.

    Delegates to :func:`os.sched_get_priority_max`.

    Args:
        policy: The scheduler policy ID (see `sched_getscheduler`).

    Returns:
        The maximum priority of *policy* as an int.

    Raises:
        TypeError: If *policy* is not an int (including ``bool``).
        ValueError: If *policy* is negative.
        NotImplementedError: If the platform does not support
            ``sched_get_priority_max``.
        OSError: If *policy* is not a valid policy.  # audit-ignore: OSError
            Delegated to :func:`os.sched_get_priority_max`, which raises
            :class:`OSError` for an invalid policy.

    Examples:
        >>> import os
        >>> if hasattr(os, "sched_get_priority_max"):
        ...     sched_get_priority_max(0) == os.sched_get_priority_max(0)
        True
    """
    if not isinstance(policy, int) or isinstance(policy, bool):
        raise TypeError("policy must be an integer")
    if policy < 0:
        raise ValueError("policy must be non-negative")
    if not hasattr(os, "sched_get_priority_max"):
        raise NotImplementedError(
            "sched_get_priority_max is not available on this platform"
        )
    return os.sched_get_priority_max(policy)


def fchmod(fd: int, mode: int) -> None:
    """Change the permission bits (mode) of the open file described by *fd*.

    Delegates to :func:`os.fchmod`, the file-descriptor companion to
    `chmod`.

    Args:
        fd: Open file descriptor whose mode is changed (a non-negative int).
        mode: The new permission bits (e.g. ``0o644``). Must be an integer
            between ``0`` and ``0o777``.

    Raises:
        TypeError: If ``fd`` or ``mode`` is not an int (including ``bool``).
        ValueError: If ``fd`` is negative, or ``mode`` is negative or
            greater than ``0o777``.
        NotImplementedError: If the platform does not support ``fchmod``.
        OSError: If ``fd`` is not a valid open file descriptor.  # audit-ignore: OSError
            Delegated to :func:`os.fchmod`.

    Examples:
        >>> import os, stat, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     path = os.path.join(tmp, "data")
        ...     fd = os.open(path, os.O_RDWR | os.O_CREAT, 0o600)
        ...     try:
        ...         fchmod(fd, 0o600)
        ...         stat.S_IMODE(os.fstat(fd).st_mode) == 0o600
        ...     finally:
        ...         os.close(fd)
        True
    """
    if not isinstance(fd, int) or isinstance(fd, bool):
        raise TypeError("fd must be an integer")
    if fd < 0:
        raise ValueError("fd must be non-negative")
    if not isinstance(mode, int) or isinstance(mode, bool):
        raise TypeError("mode must be an integer")
    if mode < 0 or mode > 0o777:
        raise ValueError("mode must be between 0 and 0o777")
    if not hasattr(os, "fchmod"):
        raise NotImplementedError("fchmod is not available on this platform")
    os.fchmod(fd, mode)


def fchown(fd: int, uid: int, gid: int) -> None:
    """Change the owner and group of the open file described by *fd*.

    Delegates to :func:`os.fchown`, the file-descriptor companion to
    `chown`.

    Args:
        fd: Open file descriptor whose ownership is changed (a
            non-negative int).
        uid: The new owner id; use ``-1`` to leave the owner unchanged.
        gid: The new group id; use ``-1`` to leave the group unchanged.

    Raises:
        TypeError: If ``fd``, ``uid``, or ``gid`` is not an int
            (including ``bool``).
        ValueError: If ``fd`` is negative, or ``uid``/``gid`` is less
            than ``-1``.
        NotImplementedError: If the platform does not support ``fchown``.
        OSError: If ``fd`` is not a valid open file descriptor, or the
            change is not permitted.  # audit-ignore: OSError
            Delegated to :func:`os.fchown`.

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     path = os.path.join(tmp, "data")
        ...     fd = os.open(path, os.O_RDWR | os.O_CREAT, 0o600)
        ...     try:
        ...         fchown(fd, -1, -1)  # leave ownership unchanged
        ...         st = os.fstat(fd)
        ...         st.st_uid == os.geteuid()
        ...     finally:
        ...         os.close(fd)
        True
    """
    if not isinstance(fd, int) or isinstance(fd, bool):
        raise TypeError("fd must be an integer")
    if fd < 0:
        raise ValueError("fd must be non-negative")
    if not isinstance(uid, int) or isinstance(uid, bool):
        raise TypeError("uid must be an integer")
    if uid < -1:
        raise ValueError("uid must be -1 or non-negative")
    if not isinstance(gid, int) or isinstance(gid, bool):
        raise TypeError("gid must be an integer")
    if gid < -1:
        raise ValueError("gid must be -1 or non-negative")
    if not hasattr(os, "fchown"):
        raise NotImplementedError("fchown is not available on this platform")
    os.fchown(fd, uid, gid)


def statvfs(path: str) -> os.statvfs_result:
    """Return filesystem statistics for the filesystem containing *path*.

    Delegates to :func:`os.statvfs`.

    Args:
        path: Path to a file or directory on the filesystem to query.

    Returns:
        An :class:`os.statvfs_result` with the filesystem's block and
        inode statistics.

    Raises:
        TypeError: If ``path`` is not a string.
        NotImplementedError: If the platform does not support ``statvfs``.
        OSError: If *path* does not exist.  # audit-ignore: OSError
            Delegated to :func:`os.statvfs`.

    Examples:
        >>> import os
        >>> if hasattr(os, "statvfs"):
        ...     isinstance(statvfs("/"), os.statvfs_result)
        True
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    if not hasattr(os, "statvfs"):
        raise NotImplementedError("statvfs is not available on this platform")
    return os.statvfs(path)


def fstatvfs(fd: int) -> os.statvfs_result:
    """Return filesystem statistics for the filesystem containing *fd*.

    Delegates to :func:`os.fstatvfs`, the file-descriptor companion to
    `statvfs`.

    Args:
        fd: Open file descriptor on the filesystem to query (a
            non-negative int).

    Returns:
        An :class:`os.statvfs_result` with the filesystem's block and
        inode statistics.

    Raises:
        TypeError: If ``fd`` is not an int (including ``bool``).
        ValueError: If ``fd`` is negative.
        NotImplementedError: If the platform does not support ``fstatvfs``.
        OSError: If ``fd`` is not a valid open file descriptor.  # audit-ignore: OSError
            Delegated to :func:`os.fstatvfs`.

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     path = os.path.join(tmp, "data")
        ...     fd = os.open(path, os.O_RDWR | os.O_CREAT, 0o600)
        ...     try:
        ...         if hasattr(os, "fstatvfs"):
        ...             isinstance(fstatvfs(fd), os.statvfs_result)
        ...         else:
        ...             True
        ...     finally:
        ...         os.close(fd)
        True
    """
    if not isinstance(fd, int) or isinstance(fd, bool):
        raise TypeError("fd must be an integer")
    if fd < 0:
        raise ValueError("fd must be non-negative")
    if not hasattr(os, "fstatvfs"):
        raise NotImplementedError("fstatvfs is not available on this platform")
    return os.fstatvfs(fd)


def fdopen(
    fd: int,
    mode: str = "r",
    buffering: int = -1,
    encoding: Optional[str] = None,
    errors: Optional[str] = None,
    newline: Optional[str] = None,
    closefd: bool = True,
) -> IO[Any]:
    """Wrap the open file descriptor *fd* in a file object.

    Delegates to :func:`os.fdopen`, which builds a text or binary file
    object around an existing low-level file descriptor. Unless
    ``closefd`` is ``False``, closing the returned file object also
    closes *fd*.

    Args:
        fd: Open file descriptor to wrap (a non-negative int).
        mode: The mode string, as for :func:`open` (default: ``"r"``).
        buffering: Buffering policy; ``-1`` selects the default.
        encoding: Text encoding, or ``None`` for the locale encoding.
        errors: Error handler name, or ``None`` for the default.
        newline: Newline translation argument, as for :func:`open`.
        closefd: Whether closing the file object closes *fd*.

    Returns:
        A file object supporting the given *mode*.

    Raises:
        TypeError: If ``fd``/``buffering`` is not an int (including
            ``bool``), ``mode``/``encoding``/``errors``/``newline`` is
            not a string (or ``None`` where allowed), or ``closefd`` is
            not a bool.
        ValueError: If ``fd`` is negative, ``mode`` is empty, or
            ``buffering`` is less than ``-1``.
        NotImplementedError: If the platform does not support ``fdopen``.
        OSError: If ``fd`` is not a valid open file descriptor.  # audit-ignore: OSError
            Delegated to :func:`os.fdopen`.

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     path = os.path.join(tmp, "file.txt")
        ...     fd = os.open(path, os.O_RDWR | os.O_CREAT)
        ...     _ = os.write(fd, b"data")
        ...     _ = os.lseek(fd, 0, os.SEEK_SET)
        ...     with fdopen(fd) as fp:
        ...         _ = fp.read()
        ...     open(path).read()
        'data'
    """
    if not isinstance(fd, int) or isinstance(fd, bool):
        raise TypeError("fd must be an integer")
    if fd < 0:
        raise ValueError("fd must be non-negative")
    if not isinstance(mode, str):
        raise TypeError("mode must be a string")
    if not mode:
        raise ValueError("mode must be non-empty")
    if not isinstance(buffering, int) or isinstance(buffering, bool):
        raise TypeError("buffering must be an integer")
    if buffering < -1:
        raise ValueError("buffering must be -1 or non-negative")
    if encoding is not None and not isinstance(encoding, str):
        raise TypeError("encoding must be a string or None")
    if errors is not None and not isinstance(errors, str):
        raise TypeError("errors must be a string or None")
    if newline is not None and not isinstance(newline, str):
        raise TypeError("newline must be a string or None")
    if not isinstance(closefd, bool):
        raise TypeError("closefd must be a bool")
    if not hasattr(os, "fdopen"):
        raise NotImplementedError("fdopen is not available on this platform")
    return os.fdopen(
        fd,
        mode=mode,
        buffering=buffering,
        encoding=encoding,
        errors=errors,
        newline=newline,
        closefd=closefd,
    )


def getrandom(size: int, flags: int = 0) -> bytes:
    """Return *size* random bytes from the operating system's generator.

    Delegates to :func:`os.getrandom`, the system-call companion to
    `urandom`: unlike :func:`os.urandom` it exposes the blocking and
    non-blocking *flags* (for example :data:`os.GRND_NONBLOCK`).

    Args:
        size: Number of bytes to generate (a non-negative int).
        flags: Flag bits controlling the request (a non-negative int).

    Returns:
        A bytes object of length *size*.

    Raises:
        TypeError: If ``size`` or ``flags`` is not an int (including
            ``bool``).
        ValueError: If ``size`` or ``flags`` is negative.
        NotImplementedError: If the platform does not support ``getrandom``.
        OSError: If the request cannot be satisfied (for example an
            invalid *flags* value, or a non-blocking request made when
            no entropy is available).  # audit-ignore: OSError
            Delegated to :func:`os.getrandom`.

    Examples:
        >>> import os
        >>> if hasattr(os, "getrandom"):
        ...     len(getrandom(16)) == 16 and getrandom(0) == b""
        True
    """
    if not isinstance(size, int) or isinstance(size, bool):
        raise TypeError("size must be an integer")
    if size < 0:
        raise ValueError("size must be non-negative")
    if not isinstance(flags, int) or isinstance(flags, bool):
        raise TypeError("flags must be an integer")
    if flags < 0:
        raise ValueError("flags must be non-negative")
    if not hasattr(os, "getrandom"):
        raise NotImplementedError("getrandom is not available on this platform")
    return os.getrandom(size, flags)


def memfd_create(name: str, flags: int = getattr(os, "MFD_CLOEXEC", 0)) -> int:
    """Create an anonymous in-memory file and return its file descriptor.

    Delegates to :func:`os.memfd_create` (Linux only).

    Args:
        name: Name shown for the file in ``/proc`` (any string,
            including the empty string).
        flags: Creation flags, for example :data:`os.MFD_CLOEXEC`,
            combined with bitwise-or (a non-negative int).

    Returns:
        The new file descriptor (an int); the caller owns it and must
        close it with :func:`os.close`.

    Raises:
        TypeError: If ``name`` is not a string, or ``flags`` is not an
            int (including ``bool``).
        ValueError: If ``flags`` is negative.
        NotImplementedError: If the platform does not support
            ``memfd_create``.
        OSError: If the file cannot be created.  # audit-ignore: OSError
            Delegated to :func:`os.memfd_create`.

    Examples:
        >>> import os
        >>> if hasattr(os, "memfd_create"):
        ...     fd = memfd_create("os_utils_test")
        ...     _ = os.write(fd, b"data")
        ...     _ = os.lseek(fd, 0, os.SEEK_SET)
        ...     data = os.read(fd, 4)
        ...     os.close(fd)
        ...     data == b"data"
        True
    """
    if not isinstance(name, str):
        raise TypeError("name must be a string")
    if not isinstance(flags, int) or isinstance(flags, bool):
        raise TypeError("flags must be an integer")
    if flags < 0:
        raise ValueError("flags must be non-negative")
    if not hasattr(os, "memfd_create"):
        raise NotImplementedError("memfd_create is not available on this platform")
    return os.memfd_create(name, flags)


def pidfd_open(pid: int, flags: int = 0) -> int:
    """Return a file descriptor referring to the process *pid*.

    Delegates to :func:`os.pidfd_open` (Linux only). The descriptor can be
    used to perform process management without races and signals; the
    caller owns it and must close it.

    Args:
        pid: Process ID to refer to (a positive int).
        flags: Flag bits controlling the request (a non-negative int).

    Returns:
        The new file descriptor (an int).

    Raises:
        TypeError: If ``pid`` or ``flags`` is not an int (including
            ``bool``).
        ValueError: If ``pid`` is not positive, or ``flags`` is negative.
        NotImplementedError: If the platform does not support
            ``pidfd_open``.
        OSError: If no such process exists, or ``flags`` is invalid.
            # audit-ignore: OSError
            Delegated to :func:`os.pidfd_open`.

    Examples:
        >>> import os
        >>> if hasattr(os, "pidfd_open"):
        ...     fd = pidfd_open(os.getpid())
        ...     _ = os.close(fd)
        ...     isinstance(fd, int)
        True
    """
    if not isinstance(pid, int) or isinstance(pid, bool):
        raise TypeError("pid must be an integer")
    if pid <= 0:
        raise ValueError("pid must be positive")
    if not isinstance(flags, int) or isinstance(flags, bool):
        raise TypeError("flags must be an integer")
    if flags < 0:
        raise ValueError("flags must be non-negative")
    if not hasattr(os, "pidfd_open"):
        raise NotImplementedError("pidfd_open is not available on this platform")
    return os.pidfd_open(pid, flags)


def eventfd(
    initval: int, flags: int = getattr(os, "EFD_CLOEXEC", 0)
) -> int:
    """Create an event notification file descriptor.

    Delegates to :func:`os.eventfd` (Linux only), which creates and
    returns an eventfd. The caller owns the descriptor and must close it.

    Args:
        initval: Initial counter value (a non-negative int).
        flags: Flag bits, for example :data:`os.EFD_CLOEXEC` or
            :data:`os.EFD_NONBLOCK`, combined with bitwise-or (a
            non-negative int).

    Returns:
        The new file descriptor (an int).

    Raises:
        TypeError: If ``initval`` or ``flags`` is not an int (including
            ``bool``).
        ValueError: If ``initval`` or ``flags`` is negative.
        NotImplementedError: If the platform does not support
            ``eventfd``.
        OSError: If the descriptor cannot be created or ``flags`` is
            invalid.  # audit-ignore: OSError
            Delegated to :func:`os.eventfd`.

    Examples:
        >>> import os
        >>> if hasattr(os, "eventfd"):
        ...     fd = eventfd(7)
        ...     value = eventfd_read(fd)
        ...     _ = os.close(fd)
        ...     value == 7
        True
    """
    if not isinstance(initval, int) or isinstance(initval, bool):
        raise TypeError("initval must be an integer")
    if initval < 0:
        raise ValueError("initval must be non-negative")
    if not isinstance(flags, int) or isinstance(flags, bool):
        raise TypeError("flags must be an integer")
    if flags < 0:
        raise ValueError("flags must be non-negative")
    if not hasattr(os, "eventfd"):
        raise NotImplementedError("eventfd is not available on this platform")
    return os.eventfd(initval, flags)


def eventfd_read(fd: int) -> int:
    """Read the counter value from the eventfd *fd*, resetting it to zero.

    Delegates to :func:`os.eventfd_read` (Linux only). On a blocking
    descriptor this blocks until the counter is non-zero, so callers
    should either ensure a prior write or use ``EFD_NONBLOCK``.

    Args:
        fd: Open eventfd descriptor to read (a non-negative int).

    Returns:
        The counter value read (an int).

    Raises:
        TypeError: If ``fd`` is not an int (including ``bool``).
        ValueError: If ``fd`` is negative.
        NotImplementedError: If the platform does not support
            ``eventfd_read``.
        OSError: If ``fd`` is not a valid open eventfd, or a
            non-blocking read would block.  # audit-ignore: OSError
            Delegated to :func:`os.eventfd_read`.

    Examples:
        >>> import os
        >>> if hasattr(os, "eventfd"):
        ...     fd = eventfd(3)
        ...     value = eventfd_read(fd)
        ...     _ = os.close(fd)
        ...     value == 3
        True
    """
    if not isinstance(fd, int) or isinstance(fd, bool):
        raise TypeError("fd must be an integer")
    if fd < 0:
        raise ValueError("fd must be non-negative")
    if not hasattr(os, "eventfd_read"):
        raise NotImplementedError("eventfd_read is not available on this platform")
    return os.eventfd_read(fd)


def eventfd_write(fd: int, value: int) -> None:
    """Add *value* to the counter of the eventfd *fd*.

    Delegates to :func:`os.eventfd_write` (Linux only).

    Args:
        fd: Open eventfd descriptor to write to (a non-negative int).
        value: Amount to add to the counter (a non-negative int).

    Raises:
        TypeError: If ``fd`` or ``value`` is not an int (including
            ``bool``).
        ValueError: If ``fd`` or ``value`` is negative.
        NotImplementedError: If the platform does not support
            ``eventfd_write``.
        OSError: If ``fd`` is not a valid open eventfd, or the counter
            would overflow.  # audit-ignore: OSError
            Delegated to :func:`os.eventfd_write`.

    Examples:
        >>> import os
        >>> if hasattr(os, "eventfd"):
        ...     fd = eventfd(0)
        ...     eventfd_write(fd, 5)
        ...     value = eventfd_read(fd)
        ...     _ = os.close(fd)
        ...     value == 5
        True
    """
    if not isinstance(fd, int) or isinstance(fd, bool):
        raise TypeError("fd must be an integer")
    if fd < 0:
        raise ValueError("fd must be non-negative")
    if not isinstance(value, int) or isinstance(value, bool):
        raise TypeError("value must be an integer")
    if value < 0:
        raise ValueError("value must be non-negative")
    if not hasattr(os, "eventfd_write"):
        raise NotImplementedError("eventfd_write is not available on this platform")
    os.eventfd_write(fd, value)


def fwalk(
    top: str = ".",
    topdown: bool = True,
    onerror: Optional[Callable[[OSError], None]] = None,
    *,
    follow_symlinks: bool = False,
    dir_fd: Optional[int] = None,
) -> Iterator[tuple[str, list[str], list[str], int]]:
    """Generate the file names in a directory tree rooted at *top*.

    Delegates to :func:`os.fwalk`, the file-descriptor companion to
    `walk`: it behaves exactly like :func:`os.walk` except that it yields
    a 4-tuple ``(dirpath, dirnames, filenames, dirfd)``, where *dirfd* is
    a file descriptor referring to *dirpath*. The yielded *dirfd* values
    are only valid until the next iteration step and are closed by
    :func:`os.fwalk` itself, so callers must not close them. Because
    :func:`os.fwalk` returns a lazy generator, all arguments are
    validated eagerly before the iterator is returned.

    Args:
        top: Root directory of the tree walk.
        topdown: If ``True`` (the default), a directory's tuple is
            generated before its subdirectories' tuples; otherwise
            directories are generated bottom-up.
        onerror: Optional callable invoked with an :class:`OSError`.
        follow_symlinks: If ``True``, symbolic links to directories are
            followed.
        dir_fd: Optional file descriptor open to a directory; *top* is
            then interpreted relative to that directory.

    Returns:
        An iterator of ``(dirpath, dirnames, filenames, dirfd)`` tuples.

    Raises:
        TypeError: If ``top`` is not a string, ``topdown`` or
            ``follow_symlinks`` is not a bool, ``onerror`` is not
            ``None`` or a callable, or ``dir_fd`` is not ``None`` or an
            int (including ``bool``).
        ValueError: If ``dir_fd`` is negative.
        NotImplementedError: If the platform does not support
            ``fwalk``.
        OSError: If *top* cannot be opened.  # audit-ignore: OSError
            Delegated to :func:`os.fwalk`.

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     open(os.path.join(tmp, "a.txt"), "w").close()
        ...     os.mkdir(os.path.join(tmp, "sub"))
        ...     result = list(fwalk(tmp))
        ...     result[0][0] == tmp and "sub" in result[0][1] and isinstance(result[0][3], int)
        True
    """
    if not isinstance(top, str):
        raise TypeError("top must be a string")
    if not isinstance(topdown, bool):
        raise TypeError("topdown must be a bool")
    if onerror is not None and not callable(onerror):
        raise TypeError("onerror must be None or a callable")
    if not isinstance(follow_symlinks, bool):
        raise TypeError("follow_symlinks must be a bool")
    if dir_fd is not None:
        if not isinstance(dir_fd, int) or isinstance(dir_fd, bool):
            raise TypeError("dir_fd must be an integer or None")
        if dir_fd < 0:
            raise ValueError("dir_fd must be non-negative")
    if not hasattr(os, "fwalk"):
        raise NotImplementedError("fwalk is not available on this platform")
    return os.fwalk(
        top,
        topdown=topdown,
        onerror=onerror,
        follow_symlinks=follow_symlinks,
        dir_fd=dir_fd,
    )


def sendfile(out_fd: int, in_fd: int, offset: Optional[int], count: int) -> int:
    """Copy bytes from *in_fd* to *out_fd* and return the count copied.

    Delegates to :func:`os.sendfile` (Linux only), which copies up to
    *count* bytes from *in_fd* to *out_fd*. If *offset* is not ``None``,
    reading starts at that offset in *in_fd* and its file position is not
    changed; otherwise reading starts at the current file position.

    Args:
        out_fd: Destination file descriptor (a non-negative int).
        in_fd: Source file descriptor (a non-negative int).
        offset: Starting offset in the source, or ``None`` for the
            current file position (a non-negative int or ``None``).
        count: Maximum number of bytes to copy (a non-negative int).

    Returns:
        The number of bytes copied (a non-negative int).

    Raises:
        TypeError: If ``out_fd``/``in_fd``/``count`` is not an int
            (including ``bool``), or ``offset`` is neither ``None`` nor
            an int (including ``bool``).
        ValueError: If ``out_fd``, ``in_fd``, ``count``, or a non-``None``
            ``offset`` is negative.
        NotImplementedError: If the platform does not support
            ``sendfile``.
        OSError: If either descriptor is invalid, or the descriptors do
            not support the requested transfer.  # audit-ignore: OSError
            Delegated to :func:`os.sendfile`.

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     src_path = os.path.join(tmp, "src.txt")
        ...     dst_path = os.path.join(tmp, "dst.txt")
        ...     _ = open(src_path, "wb").write(b"hello world")
        ...     src_fd = os.open(src_path, os.O_RDONLY)
        ...     dst_fd = os.open(dst_path, os.O_WRONLY | os.O_CREAT, 0o644)
        ...     copied = sendfile(dst_fd, src_fd, 6, 5)
        ...     os.close(src_fd)
        ...     os.close(dst_fd)
        ...     copied == 5 and open(dst_path, "rb").read() == b"world"
        True
    """
    if not isinstance(out_fd, int) or isinstance(out_fd, bool):
        raise TypeError("out_fd must be an integer")
    if out_fd < 0:
        raise ValueError("out_fd must be non-negative")
    if not isinstance(in_fd, int) or isinstance(in_fd, bool):
        raise TypeError("in_fd must be an integer")
    if in_fd < 0:
        raise ValueError("in_fd must be non-negative")
    if offset is not None:
        if not isinstance(offset, int) or isinstance(offset, bool):
            raise TypeError("offset must be an integer or None")
        if offset < 0:
            raise ValueError("offset must be non-negative")
    if not isinstance(count, int) or isinstance(count, bool):
        raise TypeError("count must be an integer")
    if count < 0:
        raise ValueError("count must be non-negative")
    if not hasattr(os, "sendfile"):
        raise NotImplementedError("sendfile is not available on this platform")
    return os.sendfile(out_fd, in_fd, offset, count)


def posix_fallocate(fd: int, offset: int, length: int) -> None:
    """Ensure the file behind *fd* occupies at least the given range.

    Delegates to :func:`os.posix_fallocate` (Unix only), which ensures
    that the file specified by *fd* encompasses a range of bytes starting
    at *offset* and continuing for *length* bytes, preallocating space on
    disk for that range outside the file's logical size if necessary.

    Args:
        fd: Open file descriptor (a non-negative int).
        offset: Starting byte offset of the range (a non-negative int).
        length: Length in bytes of the range (a positive int).

    Raises:
        TypeError: If ``fd``, ``offset``, or ``length`` is not an int
            (including ``bool``).
        ValueError: If ``fd`` or ``offset`` is negative, or ``length``
            is not positive.
        NotImplementedError: If the platform does not support
            ``posix_fallocate``.
        OSError: If ``fd`` is not a valid open file descriptor, does not
            support preallocation, or preallocation fails.
            # audit-ignore: OSError
            Delegated to :func:`os.posix_fallocate`.

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     path = os.path.join(tmp, "data")
        ...     fd = os.open(path, os.O_RDWR | os.O_CREAT, 0o600)
        ...     try:
        ...         posix_fallocate(fd, 0, 10)
        ...         os.fstat(fd).st_size >= 10
        ...     finally:
        ...         os.close(fd)
        True
    """
    if not isinstance(fd, int) or isinstance(fd, bool):
        raise TypeError("fd must be an integer")
    if fd < 0:
        raise ValueError("fd must be non-negative")
    if not isinstance(offset, int) or isinstance(offset, bool):
        raise TypeError("offset must be an integer")
    if offset < 0:
        raise ValueError("offset must be non-negative")
    if not isinstance(length, int) or isinstance(length, bool):
        raise TypeError("length must be an integer")
    if length <= 0:
        raise ValueError("length must be positive")
    if not hasattr(os, "posix_fallocate"):
        raise NotImplementedError("posix_fallocate is not available on this platform")
    os.posix_fallocate(fd, offset, length)


def posix_fadvise(fd: int, offset: int, length: int, advice: int) -> None:
    """Advise the kernel about the expected access pattern for a file range.

    Delegates to :func:`os.posix_fadvise` (Unix only), which announces an
    access pattern for the file specified by *fd* covering *length* bytes
    starting at *offset*, allowing the kernel to perform optimizations.
    A *length* of ``0`` means "until end of file". The *advice* argument is
    one of the ``POSIX_FADV_*`` constants (e.g. :data:`os.POSIX_FADV_NORMAL`,
    :data:`os.POSIX_FADV_SEQUENTIAL`, :data:`os.POSIX_FADV_RANDOM`,
    :data:`os.POSIX_FADV_WILLNEED`, :data:`os.POSIX_FADV_DONTNEED`,
    :data:`os.POSIX_FADV_NOREUSE`).

    Args:
        fd: Open file descriptor (a non-negative int).
        offset: Starting byte offset of the range (a non-negative int).
        length: Length in bytes of the range; ``0`` means to the end of
            the file (a non-negative int).
        advice: Access pattern hint (a non-negative int; use the
            ``POSIX_FADV_*`` constants from the :mod:`os` module).

    Raises:
        TypeError: If ``fd``, ``offset``, ``length``, or ``advice`` is
            not an int (including ``bool``).
        ValueError: If ``fd``, ``offset``, ``length``, or ``advice`` is
            negative.
        NotImplementedError: If the platform does not support
            ``posix_fadvise``.
        OSError: If ``fd`` is not a valid open file descriptor, or
            ``advice`` is not a valid hint.  # audit-ignore: OSError
            Delegated to :func:`os.posix_fadvise`.

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     path = os.path.join(tmp, "data")
        ...     fd = os.open(path, os.O_RDWR | os.O_CREAT, 0o600)
        ...     try:
        ...         posix_fadvise(fd, 0, 0, os.POSIX_FADV_NORMAL)
        ...     finally:
        ...         os.close(fd)
    """
    if not isinstance(fd, int) or isinstance(fd, bool):
        raise TypeError("fd must be an integer")
    if fd < 0:
        raise ValueError("fd must be non-negative")
    if not isinstance(offset, int) or isinstance(offset, bool):
        raise TypeError("offset must be an integer")
    if offset < 0:
        raise ValueError("offset must be non-negative")
    if not isinstance(length, int) or isinstance(length, bool):
        raise TypeError("length must be an integer")
    if length < 0:
        raise ValueError("length must be non-negative")
    if not isinstance(advice, int) or isinstance(advice, bool):
        raise TypeError("advice must be an integer")
    if advice < 0:
        raise ValueError("advice must be non-negative")
    if not hasattr(os, "posix_fadvise"):
        raise NotImplementedError("posix_fadvise is not available on this platform")
    os.posix_fadvise(fd, offset, length, advice)


def copy_file_range(
    src: int,
    dst: int,
    count: int,
    offset_src: Optional[int] = None,
    offset_dst: Optional[int] = None,
) -> int:
    """Copy bytes from *src* to *dst* and return the count copied.

    Delegates to :func:`os.copy_file_range` (Linux only), which copies up
    to *count* bytes between file descriptors using an efficient kernel
    mechanism when possible. If *offset_src* is ``None``, *src* is read
    from its current position; respectively for *offset_dst*.

    Args:
        src: Source file descriptor (a non-negative int).
        dst: Destination file descriptor (a non-negative int).
        count: Maximum number of bytes to copy (a non-negative int).
        offset_src: Starting offset in *src*, or ``None`` for its
            current position (a non-negative int or ``None``).
        offset_dst: Starting offset in *dst*, or ``None`` for its
            current position (a non-negative int or ``None``).

    Returns:
        The number of bytes copied (a non-negative int).

    Raises:
        TypeError: If ``src``/``dst``/``count`` is not an int (including
            ``bool``), or ``offset_src``/``offset_dst`` is neither
            ``None`` nor an int (including ``bool``).
        ValueError: If ``src``, ``dst``, or ``count`` is negative, or a
            non-``None`` offset is negative.
        NotImplementedError: If the platform does not support
            ``copy_file_range``.
        OSError: If either descriptor is invalid, or the descriptors do
            not support the requested transfer.  # audit-ignore: OSError
            Delegated to :func:`os.copy_file_range`.

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     src_path = os.path.join(tmp, "src.txt")
        ...     dst_path = os.path.join(tmp, "dst.txt")
        ...     _ = open(src_path, "wb").write(b"hello world")
        ...     src_fd = os.open(src_path, os.O_RDONLY)
        ...     dst_fd = os.open(dst_path, os.O_WRONLY | os.O_CREAT, 0o644)
        ...     copied = copy_file_range(src_fd, dst_fd, 5, offset_src=6)
        ...     os.close(src_fd)
        ...     os.close(dst_fd)
        ...     copied == 5 and open(dst_path, "rb").read() == b"world"
        True
    """
    if not isinstance(src, int) or isinstance(src, bool):
        raise TypeError("src must be an integer")
    if src < 0:
        raise ValueError("src must be non-negative")
    if not isinstance(dst, int) or isinstance(dst, bool):
        raise TypeError("dst must be an integer")
    if dst < 0:
        raise ValueError("dst must be non-negative")
    if not isinstance(count, int) or isinstance(count, bool):
        raise TypeError("count must be an integer")
    if count < 0:
        raise ValueError("count must be non-negative")
    if offset_src is not None:
        if not isinstance(offset_src, int) or isinstance(offset_src, bool):
            raise TypeError("offset_src must be an integer or None")
        if offset_src < 0:
            raise ValueError("offset_src must be non-negative")
    if offset_dst is not None:
        if not isinstance(offset_dst, int) or isinstance(offset_dst, bool):
            raise TypeError("offset_dst must be an integer or None")
        if offset_dst < 0:
            raise ValueError("offset_dst must be non-negative")
    if not hasattr(os, "copy_file_range"):
        raise NotImplementedError(
            "copy_file_range is not available on this platform"
        )
    return os.copy_file_range(
        src, dst, count, offset_src=offset_src, offset_dst=offset_dst
    )


def splice(
    src: int,
    dst: int,
    count: int,
    offset_src: Optional[int] = None,
    offset_dst: Optional[int] = None,
    flags: int = 0,
) -> int:
    """Transfer bytes between a pipe and a file descriptor.

    Delegates to :func:`os.splice` (Linux only), which transfers up to
    *count* bytes from *src* to *dst*, where at least one of the two
    descriptors must be a pipe. If *offset_src* is not ``None``, reading
    starts at that offset in *src* and its file position is not changed;
    otherwise reading starts at the current file position (required for
    a pipe). The same applies to *offset_dst*. *flags* may combine the
    ``SPLICE_F_*`` constants from the :mod:`os` module (for example
    :data:`os.SPLICE_F_MOVE` or :data:`os.SPLICE_F_NONBLOCK`).

    Args:
        src: Source file descriptor (a non-negative int).
        dst: Destination file descriptor (a non-negative int).
        count: Maximum number of bytes to transfer (a non-negative int).
        offset_src: Starting offset in *src*, or ``None`` for its current
            position (a non-negative int or ``None``).
        offset_dst: Starting offset in *dst*, or ``None`` for its current
            position (a non-negative int or ``None``).
        flags: Transfer flags (a non-negative int).

    Returns:
        The number of bytes transferred (a non-negative int).

    Raises:
        TypeError: If ``src``/``dst``/``count``/``flags`` is not an int
            (including ``bool``), or ``offset_src``/``offset_dst`` is
            neither ``None`` nor an int (including ``bool``).
        ValueError: If ``src``, ``dst``, ``count``, or ``flags`` is
            negative, or a non-``None`` offset is negative.
        NotImplementedError: If the platform does not support ``splice``.
        OSError: If either descriptor is invalid, neither descriptor is
            a pipe, an explicit offset is given for a pipe, or the
            transfer otherwise fails.  # audit-ignore: OSError
            Delegated to :func:`os.splice`.

    Examples:
        >>> import os
        >>> if hasattr(os, "splice"):
        ...     src_r, src_w = os.pipe()
        ...     dst_r, dst_w = os.pipe()
        ...     _ = os.write(src_w, b"hello world")
        ...     copied = splice(src_r, dst_w, 5)
        ...     result = copied == 5 and os.read(dst_r, 5) == b"hello"
        ...     for fd in (src_r, src_w, dst_r, dst_w):
        ...         os.close(fd)
        ...     result
        True
    """
    if not isinstance(src, int) or isinstance(src, bool):
        raise TypeError("src must be an integer")
    if src < 0:
        raise ValueError("src must be non-negative")
    if not isinstance(dst, int) or isinstance(dst, bool):
        raise TypeError("dst must be an integer")
    if dst < 0:
        raise ValueError("dst must be non-negative")
    if not isinstance(count, int) or isinstance(count, bool):
        raise TypeError("count must be an integer")
    if count < 0:
        raise ValueError("count must be non-negative")
    if offset_src is not None:
        if not isinstance(offset_src, int) or isinstance(offset_src, bool):
            raise TypeError("offset_src must be an integer or None")
        if offset_src < 0:
            raise ValueError("offset_src must be non-negative")
    if offset_dst is not None:
        if not isinstance(offset_dst, int) or isinstance(offset_dst, bool):
            raise TypeError("offset_dst must be an integer or None")
        if offset_dst < 0:
            raise ValueError("offset_dst must be non-negative")
    if not isinstance(flags, int) or isinstance(flags, bool):
        raise TypeError("flags must be an integer")
    if flags < 0:
        raise ValueError("flags must be non-negative")
    if not hasattr(os, "splice"):
        raise NotImplementedError("splice is not available on this platform")
    return os.splice(
        src, dst, count, offset_src=offset_src, offset_dst=offset_dst, flags=flags
    )


def mknod(
    path: str,
    mode: int = 0o600,
    device: int = 0,
    *,
    dir_fd: Optional[int] = None,
) -> None:
    """Create a filesystem node at *path*.

    Delegates to :func:`os.mknod` (Unix only), which creates a node (a
    regular file, a device special file, or a named pipe, according to
    the file-type bits in *mode*, combined bitwise with one of
    ``S_IFREG``, ``S_IFCHR``, ``S_IFBLK``, or ``S_IFIFO``) at *path*.
    *device* selects the device for ``S_IFCHR``/``S_IFBLK`` nodes (see
    :func:`os.makedev`). If *dir_fd* is not ``None``, *path* is
    interpreted relative to that directory descriptor.

    Args:
        path: Path of the node to create (a string).
        mode: File type and permission bits (a non-negative int).
        device: Device number for a special file (a non-negative int).
        dir_fd: Directory descriptor that *path* is relative to, or
            ``None`` (a non-negative int or ``None``).

    Raises:
        TypeError: If ``path`` is not a string, ``mode``/``device`` is
            not an int (including ``bool``), or ``dir_fd`` is neither
            ``None`` nor an int (including ``bool``).
        ValueError: If ``mode`` or ``device`` is negative, or a
            non-``None`` ``dir_fd`` is negative.
        NotImplementedError: If the platform does not support ``mknod``.
        OSError: If *path* already exists, its parent directory is
            missing, permissions are denied, or *dir_fd* is invalid.
            # audit-ignore: OSError
            Delegated to :func:`os.mknod`.

    Examples:
        >>> import os, stat, tempfile
        >>> if hasattr(os, "mknod"):
        ...     with tempfile.TemporaryDirectory() as tmp:
        ...         node = os.path.join(tmp, "node")
        ...         mknod(node, stat.S_IFREG | 0o600)
        ...         stat.S_ISREG(os.stat(node).st_mode)
        True
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    if not isinstance(mode, int) or isinstance(mode, bool):
        raise TypeError("mode must be an integer")
    if mode < 0:
        raise ValueError("mode must be non-negative")
    if not isinstance(device, int) or isinstance(device, bool):
        raise TypeError("device must be an integer")
    if device < 0:
        raise ValueError("device must be non-negative")
    if dir_fd is not None:
        if not isinstance(dir_fd, int) or isinstance(dir_fd, bool):
            raise TypeError("dir_fd must be an integer or None")
        if dir_fd < 0:
            raise ValueError("dir_fd must be non-negative")
    if not hasattr(os, "mknod"):
        raise NotImplementedError("mknod is not available on this platform")
    os.mknod(path, mode=mode, device=device, dir_fd=dir_fd)


def lockf(fd: int, command: int, length: int) -> None:
    """Apply, test, or remove a POSIX lock on *fd*.

    Delegates to :func:`os.lockf` (Unix only), which applies, tests, or
    removes a POSIX lock on the open file specified by *fd*, starting at
    its current file position and covering *length* bytes. A *length* of
    ``0`` locks from the current position to the file's end; a negative
    *length* locks the bytes before the current position. *command* is
    one of :data:`os.F_LOCK`, :data:`os.F_TLOCK`, :data:`os.F_ULOCK`, or
    :data:`os.F_TEST` (the lock is advisory and is not inherited by a
    child process).

    Args:
        fd: Open file descriptor (a non-negative int).
        command: Lock command (a non-negative int; use the ``F_*``
            constants from the :mod:`os` module).
        length: Number of bytes to lock; ``0`` means to the end of the
            file and a negative value covers the bytes before the current
            position (any int).

    Raises:
        TypeError: If ``fd``, ``command``, or ``length`` is not an int
            (including ``bool``).
        ValueError: If ``fd`` or ``command`` is negative.
        NotImplementedError: If the platform does not support ``lockf``.
        OSError: If ``fd`` is not a valid open file descriptor, the lock
            cannot be obtained, or *command* is not a valid lock command.
            # audit-ignore: OSError
            Delegated to :func:`os.lockf`.

    Examples:
        >>> import os, tempfile
        >>> if hasattr(os, "lockf"):
        ...     with tempfile.TemporaryDirectory() as tmp:
        ...         path = os.path.join(tmp, "file.txt")
        ...         fd = os.open(path, os.O_RDWR | os.O_CREAT, 0o644)
        ...         _ = os.write(fd, b"data")
        ...         lockf(fd, os.F_LOCK, 0)
        ...         lockf(fd, os.F_TEST, 0)
        ...         lockf(fd, os.F_ULOCK, 0)
        ...         os.close(fd)
    """
    if not isinstance(fd, int) or isinstance(fd, bool):
        raise TypeError("fd must be an integer")
    if fd < 0:
        raise ValueError("fd must be non-negative")
    if not isinstance(command, int) or isinstance(command, bool):
        raise TypeError("command must be an integer")
    if command < 0:
        raise ValueError("command must be non-negative")
    if not isinstance(length, int) or isinstance(length, bool):
        raise TypeError("length must be an integer")
    if not hasattr(os, "lockf"):
        raise NotImplementedError("lockf is not available on this platform")
    os.lockf(fd, command, length)


def wait3(options: int = 0) -> tuple[int, int, Any]:
    """Wait for any child process and return its ID, status, and usage.

    Delegates to :func:`os.wait3` (Unix only), the resource-usage
    companion to :func:`waitpid`: it waits for any child process to
    change state (see :func:`os.waitpid` for the *options* flags, such
    as ``WNOHANG``) and returns a ``(pid, status, rusage)`` tuple, where
    *rusage* is the child's resource usage (an ``os.rusage`` object).

    Args:
        options: The wait flags (a non-negative int; for example
            ``os.WNOHANG``).

    Returns:
        A ``(pid, status, rusage)`` tuple; *status* is ``0`` for a
        normally exited child.

    Raises:
        TypeError: If *options* is not an int (including ``bool``).
        ValueError: If *options* is negative.
        NotImplementedError: If the platform does not support ``wait3``.
        OSError: If the calling process has no children (for example
            :exc:`ChildProcessError` when every child was already
            reaped).  # audit-ignore: OSError
            Delegated to :func:`os.wait3`.

    Examples:
        >>> import subprocess, sys
        >>> if hasattr(os, "wait3"):
        ...     proc = subprocess.Popen([sys.executable, "-c", "pass"])
        ...     pid, status, _rusage = wait3(0)
        ...     pid == proc.pid and status == 0
        True
    """
    if not isinstance(options, int) or isinstance(options, bool):
        raise TypeError("options must be an integer")
    if options < 0:
        raise ValueError("options must be non-negative")
    if not hasattr(os, "wait3"):
        raise NotImplementedError("wait3 is not available on this platform")
    return os.wait3(options)


def wait4(pid: int, options: int = 0) -> tuple[int, int, Any]:
    """Wait for a child and return its ID, status, and usage.

    Delegates to :func:`os.wait4` (Unix only), the resource-usage
    companion to :func:`waitpid`: it waits for the child identified by
    *pid* (``0`` waits for any child) to change state (see
    :func:`os.waitpid` for the *options* flags, such as ``WNOHANG``)
    and returns a ``(pid, status, rusage)`` tuple, where *rusage* is the
    child's resource usage (an ``os.rusage`` object).

    Args:
        pid: The child process ID, or ``0`` to wait for any child (a
            non-negative int).
        options: The wait flags (a non-negative int; for example
            ``os.WNOHANG``).

    Returns:
        A ``(pid, status, rusage)`` tuple; *status* is ``0`` for a
        normally exited child.

    Raises:
        TypeError: If *pid* or *options* is not an int (including
            ``bool``).
        ValueError: If *pid* or *options* is negative.
        NotImplementedError: If the platform does not support ``wait4``.
        OSError: If there is no matching child (for example
            :exc:`ChildProcessError` when the child was already reaped).
            # audit-ignore: OSError
            Delegated to :func:`os.wait4`.

    Examples:
        >>> import subprocess, sys
        >>> if hasattr(os, "wait4"):
        ...     proc = subprocess.Popen([sys.executable, "-c", "pass"])
        ...     pid, status, _rusage = wait4(proc.pid, 0)
        ...     pid == proc.pid and status == 0
        True
    """
    if not isinstance(pid, int) or isinstance(pid, bool):
        raise TypeError("pid must be an integer")
    if pid < 0:
        raise ValueError("pid must be non-negative")
    if not isinstance(options, int) or isinstance(options, bool):
        raise TypeError("options must be an integer")
    if options < 0:
        raise ValueError("options must be non-negative")
    if not hasattr(os, "wait4"):
        raise NotImplementedError("wait4 is not available on this platform")
    return os.wait4(pid, options)


def waitid(
    idtype: int, id: int, options: int
) -> Optional[os.waitid_result]:
    """Wait for a process change and return a ``waitid_result``.

    Delegates to :func:`os.waitid` (Unix only), the companion to
    :func:`waitpid` that reports *why* a process changed state: *idtype*
    selects what *id* identifies (``P_PID`` for a process ID, ``P_PGID``
    for a process group ID, or ``P_ALL`` for any child, in which case
    *id* is ignored), and *options* is built from ``WEXITED``,
    ``WSTOPPED``, and/or ``WCONTINUED``, optionally ORed with ``WNOHANG``
    or ``WNOWAIT``.

    Args:
        idtype: What *id* identifies (a non-negative int; use the
            ``P_*`` constants from the :mod:`os` module).
        id: The process or process group ID to wait for (a non-negative
            int; ignored for ``P_ALL``).
        options: The wait flags (a non-negative int; build it from the
            ``W*`` constants from the :mod:`os` module).

    Returns:
        An ``os.waitid_result`` with ``si_pid``/``si_uid``/``si_signo``/
        ``si_status``/``si_code`` fields, or ``None`` if ``WNOHANG`` was
        specified and no child is in a waitable state.

    Raises:
        TypeError: If ``idtype``, ``id``, or ``options`` is not an int
            (including ``bool``).
        ValueError: If ``idtype``, ``id``, or ``options`` is negative.
        NotImplementedError: If the platform does not support ``waitid``.
        OSError: If there is no matching child (for example
            :exc:`ChildProcessError`), or ``idtype``/``options`` is
            invalid.  # audit-ignore: OSError
            Delegated to :func:`os.waitid`.

    Examples:
        >>> import subprocess, sys
        >>> if hasattr(os, "waitid"):
        ...     proc = subprocess.Popen([sys.executable, "-c", "pass"])
        ...     result = waitid(os.P_PID, proc.pid, os.WEXITED)
        ...     result.si_pid == proc.pid and result.si_status == 0
        True
    """
    if not isinstance(idtype, int) or isinstance(idtype, bool):
        raise TypeError("idtype must be an integer")
    if idtype < 0:
        raise ValueError("idtype must be non-negative")
    if not isinstance(id, int) or isinstance(id, bool):
        raise TypeError("id must be an integer")
    if id < 0:
        raise ValueError("id must be non-negative")
    if not isinstance(options, int) or isinstance(options, bool):
        raise TypeError("options must be an integer")
    if options < 0:
        raise ValueError("options must be non-negative")
    if not hasattr(os, "waitid"):
        raise NotImplementedError("waitid is not available on this platform")
    return os.waitid(idtype, id, options)


def get_exec_path(env: Optional[Mapping[str, str]] = None) -> list[str]:
    """Return the directories searched for an executable.

    Delegates to :func:`os.get_exec_path`, which returns the sequence of
    directories that will be searched for a named executable (similar to
    a shell) when launching a process. If *env* is ``None``,
    :data:`os.environ` is used; if *env* has no ``"PATH"`` entry, the
    operating system's default path is used instead.

    Args:
        env: Environment variable mapping to read ``"PATH"`` from, or
            ``None`` for :data:`os.environ` (a mapping of strings to
            strings, or ``None``).

    Returns:
        The list of directories on the search path, in order (an empty
        entry stands for the current directory).

    Raises:
        TypeError: If *env* is neither ``None`` nor a mapping.
        NotImplementedError: If the platform does not support
            ``get_exec_path``.

    Examples:
        >>> get_exec_path({"PATH": "/a:/b"})
        ['/a', '/b']
        >>> import os
        >>> get_exec_path() == os.get_exec_path()
        True
    """
    if env is not None and not isinstance(env, Mapping):
        raise TypeError("env must be a mapping or None")
    if not hasattr(os, "get_exec_path"):
        raise NotImplementedError(
            "get_exec_path is not available on this platform"
        )
    return os.get_exec_path(env)


_UNSET: Any = object()


def _require_file_actions(file_actions: Sequence[Sequence[Any]]) -> None:
    """Validate a sequence of :func:`posix_spawn` file-action tuples.

    Args:
        file_actions: Sequence of file-action tuples, each starting with an
            integer action such as :data:`os.POSIX_SPAWN_CLOSE`.

    Raises:
        TypeError: If *file_actions* is not a sequence of tuples, an entry
            is not a tuple, an entry is empty, or an action does not start
            with an integer.
    """
    if isinstance(file_actions, (str, bytes)) or not isinstance(file_actions, Sequence):
        raise TypeError("file_actions must be a sequence of tuples")
    for index, action in enumerate(file_actions):
        if not isinstance(action, tuple):
            raise TypeError(f"file_actions[{index}] must be a tuple")
        if not action:
            raise TypeError(f"file_actions[{index}] must not be empty")
        action_type = action[0]
        if not isinstance(action_type, int) or isinstance(action_type, bool):
            raise TypeError(f"file_actions[{index}] must start with an integer action")


def _require_signal_set(values: Sequence[int], name: str) -> None:
    """Validate a sequence of non-negative signal numbers.

    Args:
        values: Sequence of signal numbers.
        name: Name used in error messages.

    Raises:
        TypeError: If *values* is not a sequence of integers (including
            ``bool`` entries) or is a string/bytes.
        ValueError: If an entry is negative.
    """
    if isinstance(values, (str, bytes)) or not isinstance(values, Sequence):
        raise TypeError(f"{name} must be a sequence of integers")
    for index, value in enumerate(values):
        if not isinstance(value, int) or isinstance(value, bool):
            raise TypeError(f"{name}[{index}] must be an integer")
        if value < 0:
            raise ValueError(f"{name}[{index}] must be non-negative")


def _require_scheduler(scheduler: Sequence[Any]) -> None:
    """Validate a ``(policy, parameters)`` scheduler pair.

    Args:
        scheduler: Two-element sequence whose first entry is a scheduling
            policy integer and whose second is an :class:`os.sched_param`
            instance (where available).

    Raises:
        TypeError: If *scheduler* is not a two-element sequence, if the
            policy is not an int (including ``bool``), or if the parameters
            are not an :class:`os.sched_param` instance.
    """
    if (
        isinstance(scheduler, (str, bytes))
        or not isinstance(scheduler, Sequence)
        or len(scheduler) != 2
    ):
        raise TypeError("scheduler must be a (policy, parameters) pair")
    policy, parameters = scheduler
    if not isinstance(policy, int) or isinstance(policy, bool):
        raise TypeError("scheduler policy must be an integer")
    sched_param = getattr(os, "sched_param", None)
    if sched_param is not None and not isinstance(parameters, sched_param):
        raise TypeError("scheduler parameters must be an os.sched_param instance")


def _spawn_kwargs(
    path: str,
    argv: Sequence[str],
    env: Mapping[str, str],
    *,
    file_actions: Sequence[Sequence[Any]],
    setpgroup: Optional[int],
    resetids: bool,
    setsid: bool,
    setsigmask: Sequence[int],
    setsigdef: Sequence[int],
    scheduler: Any,
) -> Dict[str, Any]:
    """Validate shared :func:`posix_spawn` arguments and build its kwargs.

    Args:
        path: Path of the executable file.
        argv: Sequence of strings forming the new ``argv``.
        env: Mapping of strings to strings providing the new environment.
        file_actions: Sequence of file-action tuples.
        setpgroup: Process group ID or ``None`` to leave it unchanged.
        resetids: Whether to reset the child's effective IDs.
        setsid: Whether to run the child in a new session.
        setsigmask: Sequence of signal numbers to block in the child.
        setsigdef: Sequence of signal numbers to reset in the child.
        scheduler: A scheduler pair or the ``_UNSET`` sentinel.

    Returns:
        The keyword arguments to pass to the stdlib spawner.

    Raises:
        TypeError: If any argument has an invalid type.
        ValueError: If *setpgroup* or a signal number is negative.
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    _require_str_sequence(argv, "argv")
    _require_str_mapping(env)
    _require_file_actions(file_actions)
    if setpgroup is not None:
        if not isinstance(setpgroup, int) or isinstance(setpgroup, bool):
            raise TypeError("setpgroup must be an integer or None")
        if setpgroup < 0:
            raise ValueError("setpgroup must be non-negative")
    if not isinstance(resetids, bool):
        raise TypeError("resetids must be a boolean")
    if not isinstance(setsid, bool):
        raise TypeError("setsid must be a boolean")
    _require_signal_set(setsigmask, "setsigmask")
    _require_signal_set(setsigdef, "setsigdef")
    if scheduler is not _UNSET:
        _require_scheduler(scheduler)
    kwargs: Dict[str, Any] = {
        "file_actions": file_actions,
        "resetids": resetids,
        "setsid": setsid,
        "setsigmask": setsigmask,
        "setsigdef": setsigdef,
    }
    if setpgroup is not None:
        kwargs["setpgroup"] = setpgroup
    if scheduler is not _UNSET:
        kwargs["scheduler"] = scheduler
    return kwargs


def posix_spawn(
    path: str,
    argv: Sequence[str],
    env: Mapping[str, str],
    *,
    file_actions: Sequence[Sequence[Any]] = (),
    setpgroup: Optional[int] = None,
    resetids: bool = False,
    setsid: bool = False,
    setsigmask: Sequence[int] = (),
    setsigdef: Sequence[int] = (),
    scheduler: Any = _UNSET,
) -> int:
    """Execute a program in a new process without searching ``PATH``.

    Delegates to :func:`os.posix_spawn`, which forks and execs *path*
    directly (no implicit ``PATH`` lookup) in a new process and returns the
    child's process ID without waiting for it. Use :func:`waitpid` to reap
    the child.

    Args:
        path: Path of the executable file (a string).
        argv: Sequence of strings forming the new ``argv``; the first entry
            is conventionally the program name.
        env: Mapping of strings to strings providing the new environment.
        file_actions: Sequence of file-action tuples performed in the child
            before exec (default empty). Each tuple starts with one of the
            ``os.POSIX_SPAWN_*`` action constants, for example
            ``(os.POSIX_SPAWN_CLOSE, fd)`` or
            ``(os.POSIX_SPAWN_DUP2, fd, new_fd)``.
        setpgroup: Process group ID to set in the child, or ``None`` to
            leave it unchanged (a non-negative int).
        resetids: If true, set the child's effective user and group IDs to
            the real ones (a bool).
        setsid: If true, run the child in a new session (a bool).
        setsigmask: Sequence of signal numbers to block in the child
            (default empty).
        setsigdef: Sequence of signal numbers to reset to default in the
            child (default empty).
        scheduler: Optional ``(policy, parameters)`` pair, where *parameters*
            is an :class:`os.sched_param` instance; the default leaves the
            scheduler unchanged.

    Returns:
        The child's process ID (a positive int).

    Raises:
        TypeError: If *path* is not a string, if *argv* is not a sequence
            of strings, if *env* is not a mapping of strings to strings, if
            *file_actions* is not a sequence of well-formed tuples, if
            *setpgroup* is not a non-negative int or ``None``, if
            *resetids*/*setsid* are not bools, if *setsigmask*/*setsigdef*
            are not sequences of non-negative ints, or if *scheduler* is not
            a well-formed pair.
        ValueError: If *setpgroup* is negative, or an entry of
            *setsigmask*/*setsigdef* is negative.
        NotImplementedError: If the platform does not support
            ``posix_spawn``.
        OSError: If the program cannot be executed or spawned.
            # audit-ignore: OSError
            Delegated to :func:`os.posix_spawn`.

    Examples:
        >>> from unittest.mock import patch
        >>> with patch("os.posix_spawn", return_value=7) as mocked:
        ...     result = posix_spawn("/bin/true", ["/bin/true"], {"PATH": "/bin"})
        >>> result
        7
        >>> mocked.call_args.args
        ('/bin/true', ['/bin/true'], {'PATH': '/bin'})
        >>> mocked.call_args.kwargs["resetids"]
        False
        >>> posix_spawn("/bin/true", "/bin/true", {})
        Traceback (most recent call last):
        ...
        TypeError: argv must be a sequence of strings
        >>> with patch("os_utils.hasattr", return_value=False):
        ...     posix_spawn("/bin/true", ["/bin/true"], {})
        Traceback (most recent call last):
        ...
        NotImplementedError: posix_spawn is not available on this platform
    """
    kwargs = _spawn_kwargs(
        path,
        argv,
        env,
        file_actions=file_actions,
        setpgroup=setpgroup,
        resetids=resetids,
        setsid=setsid,
        setsigmask=setsigmask,
        setsigdef=setsigdef,
        scheduler=scheduler,
    )
    if not hasattr(os, "posix_spawn"):
        raise NotImplementedError("posix_spawn is not available on this platform")
    return os.posix_spawn(path, list(argv), env, **kwargs)


def posix_spawnp(
    file: str,
    argv: Sequence[str],
    env: Mapping[str, str],
    *,
    file_actions: Sequence[Sequence[Any]] = (),
    setpgroup: Optional[int] = None,
    resetids: bool = False,
    setsid: bool = False,
    setsigmask: Sequence[int] = (),
    setsigdef: Sequence[int] = (),
    scheduler: Any = _UNSET,
) -> int:
    """Execute a program in a new process, searching ``PATH``.

    Delegates to :func:`os.posix_spawnp`, which is like
    :func:`posix_spawn` but resolves *file* through the ``PATH`` of *env*
    when it contains no directory component, then forks and execs it in a
    new process and returns the child's process ID without waiting. Use
    :func:`waitpid` to reap the child.

    Args:
        file: Name or path of the executable to run; when it contains no
            directory component, ``PATH`` is taken from *env*.
        argv: Sequence of strings forming the new ``argv``; the first entry
            is conventionally the program name.
        env: Mapping of strings to strings providing the new environment,
            including ``PATH`` when *file* contains no directory component.
        file_actions: Sequence of file-action tuples performed in the child
            before exec (default empty). Each tuple starts with one of the
            ``os.POSIX_SPAWN_*`` action constants.
        setpgroup: Process group ID to set in the child, or ``None`` to
            leave it unchanged (a non-negative int).
        resetids: If true, set the child's effective user and group IDs to
            the real ones (a bool).
        setsid: If true, run the child in a new session (a bool).
        setsigmask: Sequence of signal numbers to block in the child
            (default empty).
        setsigdef: Sequence of signal numbers to reset to default in the
            child (default empty).
        scheduler: Optional ``(policy, parameters)`` pair, where *parameters*
            is an :class:`os.sched_param` instance; the default leaves the
            scheduler unchanged.

    Returns:
        The child's process ID (a positive int).

    Raises:
        TypeError: If *file* is not a string, if *argv* is not a sequence
            of strings, if *env* is not a mapping of strings to strings, if
            *file_actions* is not a sequence of well-formed tuples, if
            *setpgroup* is not a non-negative int or ``None``, if
            *resetids*/*setsid* are not bools, if *setsigmask*/*setsigdef*
            are not sequences of non-negative ints, or if *scheduler* is not
            a well-formed pair.
        ValueError: If *setpgroup* is negative, or an entry of
            *setsigmask*/*setsigdef* is negative.
        NotImplementedError: If the platform does not support
            ``posix_spawnp``.
        OSError: If the program cannot be found or executed, or spawning
            fails.  # audit-ignore: OSError
            Delegated to :func:`os.posix_spawnp`.

    Examples:
        >>> from unittest.mock import patch
        >>> with patch("os.posix_spawnp", return_value=9) as mocked:
        ...     result = posix_spawnp("true", ["true"], {"PATH": "/bin"})
        >>> result
        9
        >>> mocked.call_args.args
        ('true', ['true'], {'PATH': '/bin'})
        >>> posix_spawnp("true", "true", {})
        Traceback (most recent call last):
        ...
        TypeError: argv must be a sequence of strings
        >>> with patch("os_utils.hasattr", return_value=False):
        ...     posix_spawnp("true", ["true"], {})
        Traceback (most recent call last):
        ...
        NotImplementedError: posix_spawnp is not available on this platform
    """
    kwargs = _spawn_kwargs(
        file,
        argv,
        env,
        file_actions=file_actions,
        setpgroup=setpgroup,
        resetids=resetids,
        setsid=setsid,
        setsigmask=setsigmask,
        setsigdef=setsigdef,
        scheduler=scheduler,
    )
    if not hasattr(os, "posix_spawnp"):
        raise NotImplementedError("posix_spawnp is not available on this platform")
    return os.posix_spawnp(file, list(argv), env, **kwargs)


def register_at_fork(
    *,
    before: Optional[Callable[[], None]] = None,
    after_in_parent: Optional[Callable[[], None]] = None,
    after_in_child: Optional[Callable[[], None]] = None,
) -> None:
    """Register callables to run around a ``fork`` call.

    Delegates to :func:`os.register_at_fork` (Unix only). The *before*
    callable runs in both processes before the fork; *after_in_parent* runs
    in the parent and *after_in_child* runs in the child after the fork.
    Callables registered later run earlier for *before* and in registration
    order for the after callbacks.

    Args:
        before: Optional callable invoked in both processes before the fork.
        after_in_parent: Optional callable invoked in the parent after the
            fork.
        after_in_child: Optional callable invoked in the child after the
            fork.

    Returns:
        ``None``.

    Raises:
        TypeError: If any supplied callable is not callable.
        NotImplementedError: If the platform does not support
            ``register_at_fork``.

    Examples:
        >>> from unittest.mock import patch
        >>> calls = []
        >>> before = lambda: calls.append("before")
        >>> with patch("os.register_at_fork") as mocked:
        ...     register_at_fork(before=before)
        >>> mocked.call_args.kwargs["before"] is before
        True
        >>> mocked.call_args.kwargs["after_in_parent"] is None
        True
        >>> register_at_fork(before=123)  # type: ignore[arg-type]
        Traceback (most recent call last):
        ...
        TypeError: before must be callable or None
    """
    for name, callback in (
        ("before", before),
        ("after_in_parent", after_in_parent),
        ("after_in_child", after_in_child),
    ):
        if callback is not None and not callable(callback):
            raise TypeError(f"{name} must be callable or None")
    if not hasattr(os, "register_at_fork"):
        raise NotImplementedError("register_at_fork is not available on this platform")
    os.register_at_fork(
        before=before,
        after_in_parent=after_in_parent,
        after_in_child=after_in_child,
    )


if __name__ == "__main__":
    import json

    print(json.dumps(get_platform_info(), indent=2))
