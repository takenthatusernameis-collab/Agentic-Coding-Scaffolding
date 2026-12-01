"""High-level file and directory operation utilities.

This module wraps the :mod:`shutil` standard library module to provide
convenient helpers for copying, moving, removing, and archiving files and
directory trees.
"""

from __future__ import annotations

import os
import shutil
import stat
from pathlib import Path
from typing import Any, Optional, Union

__all__: list[str] = [
    "copy_file",
    "copystat",
    "copy_tree",
    "move",
    "remove_tree",
    "disk_usage",
    "make_archive",
    "unpack_archive",
    "which",
    "samefile",
    "get_archive_formats",
    "get_unpack_formats",
]


def copy_file(src: Union[str, Path], dst: Union[str, Path]) -> str:
    """Copy a file from ``src`` to ``dst`` and return the destination path."""
    src = Path(src)
    dst = Path(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    return str(shutil.copy2(src, dst))


def copystat(src: Union[str, Path], dst: Union[str, Path]) -> None:
    """Copy file status (permission bits, access/modification times, flags) from ``src`` to ``dst``.

    Unlike :func:`copy_file`, only the metadata is copied — the file contents
    are left untouched. This mirrors :func:`shutil.copystat`.

    Args:
        src: Source path whose status is copied.
        dst: Destination path whose status is updated.

    Raises:
        TypeError: If *src* or *dst* is not a str or Path.
        FileNotFoundError: If *src* does not exist.  # audit-ignore: FileNotFoundError
        OSError: on other I/O errors.  # audit-ignore: OSError

    Examples:
        >>> import tempfile, os, stat
        >>> src = os.path.join(tempfile.gettempdir(), "kilo_copystat_src.txt")
        >>> dst = os.path.join(tempfile.gettempdir(), "kilo_copystat_dst.txt")
        >>> _ = open(src, "w").write("x")
        >>> _ = open(dst, "w").write("y")
        >>> copystat(src, dst)
        >>> stat.S_IMODE(os.stat(src).st_mode) == stat.S_IMODE(os.stat(dst).st_mode)
        True
        >>> os.remove(src); os.remove(dst)
    """
    if not isinstance(src, (str, Path)):
        raise TypeError("src must be a str or Path")
    if not isinstance(dst, (str, Path)):
        raise TypeError("dst must be a str or Path")
    src = Path(src)
    dst = Path(dst)
    if not src.exists():
        raise FileNotFoundError(f"Source path not found: {src}")
    shutil.copystat(src, dst)


def copy_tree(src: Union[str, Path], dst: Union[str, Path]) -> str:
    """Recursively copy an entire directory tree from ``src`` to ``dst``."""
    return str(shutil.copytree(src, dst, dirs_exist_ok=True))


def move(src: Union[str, Path], dst: Union[str, Path]) -> str:
    """Move a file or directory from ``src`` to ``dst``."""
    dst = Path(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    return str(shutil.move(src, dst))


def remove_tree(path: Union[str, Path]) -> None:
    """Recursively delete a directory tree at ``path``."""
    shutil.rmtree(path)


def disk_usage(path: Union[str, Path]) -> Any:
    """Return disk usage statistics for the filesystem containing ``path``."""
    return shutil.disk_usage(path)


def make_archive(base_name: Union[str, Path], format: str, root_dir: Union[str, Path]) -> str:
    """Create an archive of ``root_dir`` and return its path."""
    return shutil.make_archive(str(base_name), format, root_dir=str(root_dir))


def unpack_archive(
    filename: Union[str, Path], extract_dir: Optional[Union[str, Path]] = None
) -> None:
    """Unpack an archive at ``filename`` into ``extract_dir``."""
    shutil.unpack_archive(filename, extract_dir=extract_dir)


def which(cmd: str) -> Optional[str]:
    """Return the path to an executable, or ``None`` if not found."""
    return shutil.which(cmd)


def samefile(path1: Union[str, Path], path2: Union[str, Path]) -> bool:
    """Return ``True`` if both paths refer to the same file.

    Symlinks and relative components are resolved before comparison, so two
    different paths that point at the same underlying file compare equal.

    Args:
        path1: First path.
        path2: Second path.

    Returns:
        ``True`` when both paths refer to the same file.

    Raises:
        TypeError: If either argument is not a ``str`` or :class:`Path`.
        FileNotFoundError: if either path does not exist.  # audit-ignore: FileNotFoundError

    Examples:
        >>> import tempfile
        >>> from pathlib import Path
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     f = Path(tmp) / "a.txt"
        ...     _ = f.write_text("x")
        ...     samefile(f, Path(tmp) / "a.txt")
        True
    """
    if not isinstance(path1, (str, Path)):
        raise TypeError("path1 must be a str or Path")
    if not isinstance(path2, (str, Path)):
        raise TypeError("path2 must be a str or Path")
    return os.path.samefile(path1, path2)


def get_archive_formats() -> list[tuple[str, str]]:
    """Return the archive formats supported by :func:`make_archive`.

    Returns:
        A list of ``(name, description)`` tuples describing each registered
        archive format.

    Examples:
        >>> formats = get_archive_formats()
        >>> any(name == "zip" for name, _ in formats)
        True
    """
    return shutil.get_archive_formats()


def get_unpack_formats() -> list[tuple[str, list[str], str]]:
    """Return the archive formats supported by :func:`unpack_archive`.

    Returns:
        A list of ``(name, extensions, description)`` tuples describing each
        registered unpack format.

    Examples:
        >>> formats = get_unpack_formats()
        >>> any(name == "zip" for name, _, _ in formats)
        True
    """
    return shutil.get_unpack_formats()
