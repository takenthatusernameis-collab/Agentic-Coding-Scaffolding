"""High-level file and directory operation utilities.

This module wraps the :mod:`shutil` standard library module to provide
convenient helpers for copying, moving, removing, and archiving files and
directory trees.
"""

from __future__ import annotations

import os
import shutil
from pathlib import Path
from typing import Any, Optional, Union

__all__: list[str] = [
    "copy_file",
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
