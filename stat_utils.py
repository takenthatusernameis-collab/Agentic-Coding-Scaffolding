"""Utilities for file type and mode inspection (wrapping :mod:`stat` and :func:`os.stat`)."""

import os
import stat as _stat
from typing import Any

__all__ = [
    "file_mode",
    "file_type",
    "filemode",
    "is_device",
    "is_directory",
    "is_fifo",
    "is_regular_file",
    "is_socket",
    "is_symlink",
    "mode_file_mode",
    "mode_file_type",
    "mode_filemode",
    "mode_is_device",
    "mode_is_directory",
    "mode_is_fifo",
    "mode_is_regular_file",
    "mode_is_socket",
    "mode_is_symlink",
    "stat_info",
]


def file_mode(path: str | os.PathLike[str]) -> int:
    """Return the permission bits of *path* (the low 12 bits of ``st_mode``).

    Args:
        path: Filesystem path to inspect.

    Returns:
        The file permission bits (e.g. ``0o644``).
    """
    return _stat.S_IMODE(os.stat(path).st_mode)


def file_type(path: str | os.PathLike[str]) -> int:
    """Return the file type bits of *path*.

    Args:
        path: Filesystem path to inspect.

    Returns:
        The file type bits (e.g. ``stat.S_IFREG``).
    """
    return _stat.S_IFMT(os.stat(path).st_mode)


def is_directory(path: str | os.PathLike[str]) -> bool:
    """Return True if *path* is a directory."""
    return _stat.S_ISDIR(os.stat(path).st_mode)


def is_regular_file(path: str | os.PathLike[str]) -> bool:
    """Return True if *path* is a regular file."""
    return _stat.S_ISREG(os.stat(path).st_mode)


def is_symlink(path: str | os.PathLike[str]) -> bool:
    """Return True if *path* is a symbolic link."""
    return _stat.S_ISLNK(os.lstat(path).st_mode)


def is_socket(path: str | os.PathLike[str]) -> bool:
    """Return True if *path* is a socket."""
    return _stat.S_ISSOCK(os.stat(path).st_mode)


def is_fifo(path: str | os.PathLike[str]) -> bool:
    """Return True if *path* is a FIFO (named pipe)."""
    return _stat.S_ISFIFO(os.stat(path).st_mode)


def is_device(path: str | os.PathLike[str]) -> bool:
    """Return True if *path* is a character or block device."""
    st_mode = os.stat(path).st_mode
    return _stat.S_ISCHR(st_mode) or _stat.S_ISBLK(st_mode)


def filemode(path: str | os.PathLike[str]) -> str:
    """Return a string like ``-rwxr-xr-x`` describing *path*'s permissions.

    Args:
        path: Filesystem path to inspect.

    Returns:
        The symbolic file mode string.
    """
    return _stat.filemode(os.stat(path).st_mode)


def stat_info(path: str | os.PathLike[str]) -> dict[str, Any]:
    """Return a dictionary of the :func:`os.stat` result fields for *path*.

    Args:
        path: Filesystem path to inspect.

    Returns:
        A mapping of stat result field names to their values.
    """
    result = os.stat(path)
    return {
        "mode": result.st_mode,
        "ino": result.st_ino,
        "dev": result.st_dev,
        "nlink": result.st_nlink,
        "uid": result.st_uid,
        "gid": result.st_gid,
        "size": result.st_size,
        "atime": result.st_atime,
        "mtime": result.st_mtime,
        "ctime": result.st_ctime,
    }


def mode_file_mode(mode: int) -> int:
    """Return the permission bits of *mode* (the low 12 bits).

    Args:
        mode: A file mode as returned by ``os.stat`` or ``os.lstat``.

    Returns:
        The file permission bits (e.g. ``0o644``).

    Examples:
        >>> import stat, os
        >>> mode = os.stat(__file__).st_mode
        >>> mode_file_mode(mode) == stat.S_IMODE(mode)
        True
    """
    return _stat.S_IMODE(mode)


def mode_file_type(mode: int) -> int:
    """Return the file type bits of *mode*.

    Args:
        mode: A file mode as returned by ``os.stat`` or ``os.lstat``.

    Returns:
        The file type bits (e.g. ``stat.S_IFREG``).

    Examples:
        >>> import stat, os
        >>> mode = os.stat(__file__).st_mode
        >>> mode_file_type(mode) == stat.S_IFMT(mode)
        True
    """
    return _stat.S_IFMT(mode)


def mode_is_directory(mode: int) -> bool:
    """Return True if *mode* represents a directory.

    Args:
        mode: A file mode as returned by ``os.stat`` or ``os.lstat``.

    Returns:
        True if the mode indicates a directory.

    Examples:
        >>> import stat, os
        >>> mode = os.stat(__file__).st_mode
        >>> mode_is_directory(mode)
        False
        >>> import tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     dmode = os.stat(tmp).st_mode
        ...     mode_is_directory(dmode)
        True
    """
    return _stat.S_ISDIR(mode)


def mode_is_regular_file(mode: int) -> bool:
    """Return True if *mode* represents a regular file.

    Args:
        mode: A file mode as returned by ``os.stat`` or ``os.lstat``.

    Returns:
        True if the mode indicates a regular file.

    Examples:
        >>> import os
        >>> mode = os.stat(__file__).st_mode
        >>> mode_is_regular_file(mode)
        True
    """
    return _stat.S_ISREG(mode)


def mode_is_symlink(mode: int) -> bool:
    """Return True if *mode* represents a symbolic link.

    Args:
        mode: A file mode as returned by ``os.lstat``.

    Returns:
        True if the mode indicates a symbolic link.

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     src = os.path.join(tmp, "target.txt")
        ...     dst = os.path.join(tmp, "link.txt")
        ...     open(src, "w").close()
        ...     os.symlink(src, dst)
        ...     mode = os.lstat(dst).st_mode
        ...     mode_is_symlink(mode)
        True
    """
    return _stat.S_ISLNK(mode)


def mode_is_socket(mode: int) -> bool:
    """Return True if *mode* represents a socket.

    Args:
        mode: A file mode as returned by ``os.stat`` or ``os.lstat``.

    Returns:
        True if the mode indicates a socket.
    """
    return _stat.S_ISSOCK(mode)


def mode_is_fifo(mode: int) -> bool:
    """Return True if *mode* represents a FIFO (named pipe).

    Args:
        mode: A file mode as returned by ``os.stat`` or ``os.lstat``.

    Returns:
        True if the mode indicates a FIFO.
    """
    return _stat.S_ISFIFO(mode)


def mode_is_device(mode: int) -> bool:
    """Return True if *mode* represents a character or block device.

    Args:
        mode: A file mode as returned by ``os.stat`` or ``os.lstat``.

    Returns:
        True if the mode indicates a device.
    """
    return _stat.S_ISCHR(mode) or _stat.S_ISBLK(mode)


def mode_filemode(mode: int) -> str:
    """Return a string like ``-rwxr-xr-x`` describing *mode*'s permissions.

    Args:
        mode: A file mode as returned by ``os.stat`` or ``os.lstat``.

    Returns:
        The symbolic file mode string.

    Examples:
        >>> import os
        >>> mode = os.stat(__file__).st_mode
        >>> result = mode_filemode(mode)
        >>> isinstance(result, str) and len(result) == 10
        True
    """
    return _stat.filemode(mode)
