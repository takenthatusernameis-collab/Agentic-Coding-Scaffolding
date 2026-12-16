"""Utilities for reading and writing ZIP archives (wrapping :mod:`zipfile`).

This module provides a small, validated layer over the standard library
``zipfile`` module for creating, inspecting, and extracting archives. All
functions validate their inputs and raise ``TypeError`` or ``ValueError``
on invalid arguments.
"""

import zipfile as _zipfile
from pathlib import Path
from typing import Iterable, Union

__all__ = [
    "create_archive",
    "extract_all",
    "extract_member",
    "is_zipfile",
    "list_names",
    "read_member",
]


def _require_path(value: object, name: str = "path") -> Union[str, Path]:
    """Validate that *value* is a path-like object (str or Path).

    Raises:
        TypeError: if *value* is not a str or Path.
    """
    if not isinstance(value, (str, Path)):
        raise TypeError(f"{name} must be a str or Path, got {type(value).__name__}")
    return value


def _as_path_str(value: object, name: str = "path") -> str:
    """Coerce a path-like value to a string for stdlib APIs."""
    path = _require_path(value, name)
    # Check for empty Path explicitly
    if isinstance(path, Path):
        try:
            if path == Path("") or str(path) == "":
                raise ValueError(f"{name} must not be empty")
        except ValueError:
            raise
        except Exception:
            pass
    if isinstance(value, str) and value == "":
        raise ValueError(f"{name} must not be empty")
    path_str = str(path)
    if path_str == "":
        raise ValueError(f"{name} must not be empty")
    # Path('') string representation is '.' in Python - empty Path rejected
    if isinstance(value, Path) and value == Path(""):
        raise ValueError(f"{name} must not be empty")
    if isinstance(path, Path) and path == Path(""):
        raise ValueError(f"{name} must not be empty")
    return path_str


def _require_str_list(value: object, name: str) -> list[str]:
    """Validate that *value* is an iterable of str or Path.

    Any non-string iterable is accepted (``list``, ``tuple``, a generator, ...),
    matching the ``Iterable`` contract of :func:`create_archive`. A bare string
    is refused because it is a single path, not a sequence of paths.

    Raises:
        TypeError: if *value* is a single string, is not iterable, or holds an
            element that is neither str nor Path.
        ValueError: if *value* holds an empty path.
    """
    if isinstance(value, (str, bytes)):
        raise TypeError(f"{name} must be an iterable of strs, not a single string")
    if not hasattr(value, "__iter__"):
        raise TypeError(f"{name} must be an iterable of strs, got {type(value).__name__}")
    result: list[str] = []
    for f in value:
        if not isinstance(f, (str, Path)):
            raise TypeError(f"{name} must be an iterable of strs")
        if isinstance(f, Path):
            # Path("") (and Path(".")) stringify to "."; reject them as empty.
            if f == Path(""):
                raise ValueError(f"{name} must not contain empty paths")
            result.append(str(f))
        else:
            if f == "":
                raise ValueError(f"{name} must not contain empty paths")
            result.append(f)
    return result


def create_archive(path: Union[str, Path], files: Iterable[Union[str, Path]]) -> str:
    """Create a ZIP archive at *path* containing *files*.

    Args:
        path: Destination archive path.
        files: Iterable of file paths to add to the archive.

    Returns:
        The archive path *path*.

    Raises:
        TypeError: If *path* is not a str or Path or *files* is not an
            iterable of strs.
        ValueError: If *path* is empty or *files* is empty.
    """
    path_str = _as_path_str(path, "path")
    files_list = _require_str_list(files, "files")
    if not files_list:
        raise ValueError("files must not be empty")
    with _zipfile.ZipFile(path_str, "w", _zipfile.ZIP_DEFLATED) as zf:
        for f in files_list:
            zf.write(f)
    return path_str


def list_names(path: Union[str, Path]) -> list[str]:
    """Return the list of member names in the archive at *path*.

    Args:
        path: Path to a ZIP archive.

    Returns:
        A list of member names.

    Raises:
        TypeError: If *path* is not a str or Path.
        ValueError: If *path* is empty.
    """
    path_str = _as_path_str(path, "path")
    with _zipfile.ZipFile(path_str, "r") as zf:
        return zf.namelist()


def extract_all(path: Union[str, Path], dest: Union[str, Path] = ".") -> None:
    """Extract all members of the archive at *path* into *dest*.

    Args:
        path: Path to a ZIP archive.
        dest: Destination directory.

    Raises:
        TypeError: If *path* or *dest* is not a str or Path.
        ValueError: If *path* or *dest* is empty.
    """
    path_str = _as_path_str(path, "path")
    dest_str = _as_path_str(dest, "dest")
    with _zipfile.ZipFile(path_str, "r") as zf:
        zf.extractall(dest_str)


def is_zipfile(path: Union[str, Path]) -> bool:
    """Return ``True`` if *path* points to a valid ZIP archive.

    Args:
        path: Path to a ZIP archive.

    Returns:
        ``True`` when *path* is a ZIP archive, otherwise ``False``.

    Raises:
        TypeError: If *path* is not a str or Path.
        ValueError: If *path* is empty.
    """
    path_str = _as_path_str(path, "path")
    return _zipfile.is_zipfile(path_str)


def read_member(path: Union[str, Path], member: str) -> bytes:
    """Read the contents of *member* from the archive at *path*.

    Args:
        path: Path to a ZIP archive.
        member: Name of the member to read.

    Returns:
        The raw bytes of the member.

    Raises:
        TypeError: If *path* is not a str or Path or *member* is not a str.
        ValueError: If *path* or *member* is empty.
    """
    path_str = _as_path_str(path, "path")
    if not isinstance(member, str):
        raise TypeError(f"member must be a str, got {type(member).__name__}")
    if member == "":
        raise ValueError("member must not be empty")
    with _zipfile.ZipFile(path_str, "r") as zf:
        return zf.read(member)


def extract_member(
    path: Union[str, Path],
    member: str,
    dest: Union[str, Path] = ".",
) -> None:
    """Extract a single member from the archive at *path* into *dest*.

    Args:
        path: Path to a ZIP archive.
        member: Name of the member to extract.
        dest: Destination directory (defaults to the current directory).

    Returns:
        None.

    Raises:
        TypeError: If *path* or *dest* is not a str or Path, or *member* is not a str.
        ValueError: If *path*, *member*, or *dest* is empty.
        KeyError: If *member* is not present in the archive.
        BadZipFile: If *path* is not a valid ZIP archive.

    Examples:
        >>> import os
        >>> import tempfile
        >>> with tempfile.TemporaryDirectory() as d:
        ...     archive = os.path.join(d, "out.zip")
        ...     with _zipfile.ZipFile(archive, "w") as zf:
        ...         zf.writestr("hello.txt", "hi")
        ...     target = os.path.join(d, "out")
        ...     os.mkdir(target)
        ...     extract_member(archive, "hello.txt", target)
        ...     with open(os.path.join(target, "hello.txt"), encoding="utf-8") as handle:
        ...         handle.read()
        'hi'
    """
    path_str = _as_path_str(path, "path")
    if not isinstance(member, str):
        raise TypeError(f"member must be a str, got {type(member).__name__}")
    if member == "":
        raise ValueError("member must not be empty")
    dest_str = _as_path_str(dest, "dest")
    with _zipfile.ZipFile(path_str, "r") as zf:  # audit-ignore: KeyError, BadZipFile
        zf.extract(member, path=dest_str)
