"""High-level file and directory operation utilities.

This module wraps the :mod:`shutil` standard library module to provide
convenient helpers for copying, moving, removing, and archiving files and
directory trees.
"""

from __future__ import annotations

import os
import shutil
from pathlib import Path
from typing import Any, BinaryIO, Callable, Optional, Union

__all__: list[str] = [
    "copy_file",
    "copyfile",
    "copy",
    "copy2",
    "copymode",
    "copystat",
    "copy_tree",
    "ignore_patterns",
    "move",
    "remove_tree",
    "disk_usage",
    "make_archive",
    "unpack_archive",
    "which",
    "samefile",
    "get_archive_formats",
    "get_unpack_formats",
    "register_archive_format",
    "unregister_archive_format",
    "register_unpack_format",
    "unregister_unpack_format",
    "copyfileobj",
    "chown",
    "get_terminal_size",
]


def copy_file(src: Union[str, Path], dst: Union[str, Path]) -> str:
    """Copy a file from ``src`` to ``dst`` and return the destination path."""
    src = Path(src)
    dst = Path(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    return str(shutil.copy2(src, dst))


def copyfile(src: Union[str, Path], dst: Union[str, Path]) -> str:
    """Copy the contents of ``src`` to ``dst`` without copying metadata."""
    src = Path(src)
    dst = Path(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    return str(shutil.copyfile(src, dst))


def copy(src: Union[str, Path], dst: Union[str, Path]) -> str:
    """Copy ``src`` to ``dst`` without copying metadata; return the destination path."""
    src = Path(src)
    dst = Path(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    return str(shutil.copy(src, dst))


def copy2(src: Union[str, Path], dst: Union[str, Path]) -> str:
    """Copy ``src`` to ``dst`` including metadata and return the destination path.

    Unlike :func:`copy`, file status (permission bits, access/modification
    times) is copied along with the contents, mirroring :func:`shutil.copy2`.

    Args:
        src: Source path.
        dst: Destination path.

    Returns:
        The destination path as a string.

    Raises:
        TypeError: If *src* or *dst* is not a str or Path.
        FileNotFoundError: If *src* does not exist.  # audit-ignore: FileNotFoundError
        OSError: on other I/O errors.  # audit-ignore: OSError

    Examples:
        >>> import tempfile, os
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     src = os.path.join(tmp, "copy2_src.txt")
        ...     dst = os.path.join(tmp, "copy2_dst.txt")
        ...     _ = open(src, "w").write("x")
        ...     copy2(src, dst)  # doctest: +ELLIPSIS
        '.../copy2_dst.txt'
    """
    if not isinstance(src, (str, Path)):
        raise TypeError("src must be a str or Path")
    if not isinstance(dst, (str, Path)):
        raise TypeError("dst must be a str or Path")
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
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     src = os.path.join(tmp, "copystat_src.txt")
        ...     dst = os.path.join(tmp, "copystat_dst.txt")
        ...     _ = open(src, "w").write("x")
        ...     _ = open(dst, "w").write("y")
        ...     copystat(src, dst)
        ...     stat.S_IMODE(os.stat(src).st_mode) == stat.S_IMODE(os.stat(dst).st_mode)
        True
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


def copymode(src: Union[str, Path], dst: Union[str, Path]) -> None:
    """Copy only the permission bits (mode) from ``src`` to ``dst``.

    Unlike :func:`copystat`, which copies the permission bits, access/modification
    times, and file flags, this mirrors :func:`shutil.copymode` and copies only
    the mode. The file contents are left untouched.

    Args:
        src: Source path whose permission bits are copied.
        dst: Destination path whose permission bits are updated.

    Raises:
        TypeError: If *src* or *dst* is not a str or Path.
        FileNotFoundError: If *src* does not exist.  # audit-ignore: FileNotFoundError
        OSError: on other I/O errors.  # audit-ignore: OSError

    Examples:
        >>> import os, stat, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     src = os.path.join(tmp, "copymode_src.txt")
        ...     dst = os.path.join(tmp, "copymode_dst.txt")
        ...     _ = open(src, "w").write("x")
        ...     _ = open(dst, "w").write("y")
        ...     os.chmod(src, 0o600)
        ...     os.chmod(dst, 0o644)
        ...     copymode(src, dst)
        ...     stat.S_IMODE(os.stat(dst).st_mode) == stat.S_IMODE(os.stat(src).st_mode)
        True
    """
    if not isinstance(src, (str, Path)):
        raise TypeError("src must be a str or Path")
    if not isinstance(dst, (str, Path)):
        raise TypeError("dst must be a str or Path")
    src = Path(src)
    dst = Path(dst)
    if not src.exists():
        raise FileNotFoundError(f"Source path not found: {src}")
    shutil.copymode(src, dst)


def copy_tree(
    src: Union[str, Path], dst: Union[str, Path], ignore: Optional[Callable[..., set[str]]] = None
) -> str:
    """Recursively copy an entire directory tree from ``src`` to ``dst``.

    Args:
        src: Source directory path.
        dst: Destination directory path.
        ignore: Optional callable ``ignore(path, names) -> set[str]`` as returned
            by :func:`ignore_patterns` to filter names during copy.

    Returns:
        The destination path as a string.
    """
    return str(shutil.copytree(src, dst, dirs_exist_ok=True, ignore=ignore))


def ignore_patterns(*patterns: str) -> Callable[..., set[str]]:
    """Return a callable for use as the ``ignore`` argument to :func:`copy_tree`.

    The returned callable accepts a directory path and a list of names within
    that directory, and returns a set of names that should be ignored (i.e.
    not copied). Each *pattern* is a glob-style pattern (as understood by
    :func:`fnmatch.fnmatch`) matching names to exclude.

    Args:
        *patterns: One or more glob-style patterns (e.g. ``"*.pyc"``,
            ``"__pycache__"``, ``"*.tmp"``).

    Returns:
        A callable ``ignore(path, names) -> set[str]`` suitable for passing
        to :func:`copy_tree` as the ``ignore`` argument.

    Raises:
        TypeError: If any pattern is not a string.

    Examples:
        >>> import tempfile, os
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     src = os.path.join(tmp, "src")
        ...     dst = os.path.join(tmp, "dst")
        ...     os.makedirs(os.path.join(src, "subdir"))
        ...     _ = open(os.path.join(src, "keep.txt"), "w").write("x")
        ...     _ = open(os.path.join(src, "ignore.tmp"), "w").write("x")
        ...     _ = open(os.path.join(src, "subdir", "keep.txt"), "w").write("y")
        ...     _ = open(os.path.join(src, "subdir", "ignore.tmp"), "w").write("y")
        ...     ignore = ignore_patterns("*.tmp")
        ...     _ = copy_tree(src, dst, ignore=ignore)
        ...     os.path.exists(os.path.join(dst, "keep.txt"))
        True
        >>> os.path.exists(os.path.join(dst, "ignore.tmp"))
        False
    """
    for p in patterns:
        if not isinstance(p, str):
            raise TypeError("patterns must be strings")
    return shutil.ignore_patterns(*patterns)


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


def register_archive_format(
    name: str,
    function: Callable[..., str],
    extra_args: Optional[list[tuple[str, Any]]] = None,
    description: str = "",
) -> None:
    """Register an archive format for :func:`make_archive`.

    A thin, validated wrapper around :func:`shutil.register_archive_format`.
    *name* names the format; *function* is the callable that creates archives;
    *extra_args* (optional) is a sequence of ``(name, value)`` pairs forwarded
    to *function*; *description* is returned by :func:`get_archive_formats`.

    Args:
        name: Name of the archive format to register.
        function: Callable ``function(base_name, root_dir, **extra_args) ->
            str`` that creates the archive and returns its path.
        extra_args: Optional sequence of ``(name, value)`` pairs passed to
            *function* when an archive is created.
        description: Human-readable description of the format.

    Raises:
        TypeError: If *name* is not a str, *function* is not callable,
            *extra_args* is not a sequence of pairs or None, or *description*
            is not a str.
        ValueError: If *name* is empty.

    Examples:
        >>> def make_kilo_archive(base_name, root_dir, **kwargs):
        ...     path = base_name + ".kilo"
        ...     with open(path, "w") as f:
        ...         f.write("kilo archive")
        ...     return path
        >>> register_archive_format("kilo_test", make_kilo_archive,
        ...                         description="Kilo test archive")
        >>> any(name == "kilo_test" for name, _ in get_archive_formats())
        True
        >>> unregister_archive_format("kilo_test")
        >>> any(name == "kilo_test" for name, _ in get_archive_formats())
        False
    """
    if not isinstance(name, str):
        raise TypeError("name must be a str")
    if not name:
        raise ValueError("name must not be empty")
    if not callable(function):
        raise TypeError("function must be callable")
    if extra_args is not None:
        if not isinstance(extra_args, (list, tuple)):
            raise TypeError("extra_args must be a sequence of pairs or None")
        for item in extra_args:
            if not isinstance(item, tuple) or len(item) != 2:
                raise TypeError("extra_args must be a sequence of (name, value) pairs")
            if not isinstance(item[0], str):
                raise TypeError("extra_args names must be strings")
    if not isinstance(description, str):
        raise TypeError("description must be a str")
    shutil.register_archive_format(name, function, extra_args=extra_args, description=description)


def unregister_archive_format(name: str) -> None:
    """Unregister an archive format for :func:`make_archive`.

    A thin, validated wrapper around :func:`shutil.unregister_archive_format`.
    After this call, :func:`get_archive_formats` no longer lists *name*.

    Args:
        name: Name of the registered archive format to remove.

    Raises:
        TypeError: If *name* is not a str.
        KeyError: If *name* is not a registered archive format.  # audit-ignore: KeyError

    Examples:
        >>> def make_kilo_archive(base_name, root_dir, **kwargs):
        ...     path = base_name + ".kilo"
        ...     with open(path, "w") as f:
        ...         f.write("kilo archive")
        ...     return path
        >>> register_archive_format("kilo_test2", make_kilo_archive)
        >>> unregister_archive_format("kilo_test2")
        >>> any(name == "kilo_test2" for name, _ in get_archive_formats())
        False
    """
    if not isinstance(name, str):
        raise TypeError("name must be a str")
    shutil.unregister_archive_format(name)


def register_unpack_format(
    name: str,
    extensions: list[str],
    function: Callable[..., None],
    extra_args: Optional[list[tuple[str, Any]]] = None,
    description: str = "",
) -> None:
    """Register an unpack format for :func:`unpack_archive`.

    A thin, validated wrapper around :func:`shutil.register_unpack_format`.
    *name* names the format; *extensions* is a list of file extensions
    (e.g. ``[".kilo"]``) that :func:`unpack_archive` uses to select it;
    *function* is the callable ``function(file, extract_dir, **extra_args)``
    that performs the unpacking; *extra_args* (optional) is a sequence of
    ``(name, value)`` pairs forwarded to *function*; *description* is returned
    by :func:`get_unpack_formats`.

    Args:
        name: Name of the unpack format to register.
        extensions: List of file extensions associated with the format.
        function: Callable ``function(file, extract_dir, **extra_args) ->
            None`` that unpacks *file* into *extract_dir*.
        extra_args: Optional sequence of ``(name, value)`` pairs passed to
            *function* when an archive is unpacked.
        description: Human-readable description of the format.

    Raises:
        TypeError: If *name* is not a str, *extensions* is not a sequence of
            str, *function* is not callable, *extra_args* is not a sequence of
            pairs or None, or *description* is not a str.
        ValueError: If *name* is empty.

    Examples:
        >>> def unpack_kilo_archive(filename, extract_dir, **kwargs):
        ...     path = Path(extract_dir) / "unpacked.txt"
        ...     _ = path.write_text("kilo unpacked")
        >>> register_unpack_format("kilo_test", [".kilo"], unpack_kilo_archive,
        ...                        description="Kilo test unpack")
        >>> any(name == "kilo_test" for name, _, _ in get_unpack_formats())
        True
        >>> unregister_unpack_format("kilo_test")
        >>> any(name == "kilo_test" for name, _, _ in get_unpack_formats())
        False
    """
    if not isinstance(name, str):
        raise TypeError("name must be a str")
    if not name:
        raise ValueError("name must not be empty")
    if not isinstance(extensions, (list, tuple)):
        raise TypeError("extensions must be a sequence of strings")
    for extension in extensions:
        if not isinstance(extension, str):
            raise TypeError("extensions must be strings")
    if not callable(function):
        raise TypeError("function must be callable")
    if extra_args is not None:
        if not isinstance(extra_args, (list, tuple)):
            raise TypeError("extra_args must be a sequence of (name, value) pairs or None")
        for item in extra_args:
            if not isinstance(item, tuple) or len(item) != 2:
                raise TypeError("extra_args must be a sequence of (name, value) pairs")
            if not isinstance(item[0], str):
                raise TypeError("extra_args names must be strings")
    if not isinstance(description, str):
        raise TypeError("description must be a str")
    shutil.register_unpack_format(name, extensions, function,
                                  extra_args=extra_args, description=description)


def unregister_unpack_format(name: str) -> None:
    """Unregister an unpack format for :func:`unpack_archive`.

    A thin, validated wrapper around :func:`shutil.unregister_unpack_format`.
    After this call, :func:`get_unpack_formats` no longer lists *name*.

    Args:
        name: Name of the registered unpack format to remove.

    Raises:
        TypeError: If *name* is not a str.
        KeyError: If *name* is not a registered unpack format.  # audit-ignore: KeyError

    Examples:
        >>> def unpack_kilo_archive(filename, extract_dir, **kwargs):
        ...     path = Path(extract_dir) / "unpacked.txt"
        ...     _ = path.write_text("kilo unpacked")
        >>> register_unpack_format("kilo_test2", [".kilo"], unpack_kilo_archive)
        >>> unregister_unpack_format("kilo_test2")
        >>> any(name == "kilo_test2" for name, _, _ in get_unpack_formats())
        False
    """
    if not isinstance(name, str):
        raise TypeError("name must be a str")
    shutil.unregister_unpack_format(name)


def copyfileobj(src: BinaryIO, dst: BinaryIO, length: int = 0) -> None:
    """Copy the contents of the binary file object ``src`` into ``dst``.

    This mirrors :func:`shutil.copyfileobj`: data is read from *src* and written
    to *dst* in chunks of *length* bytes (``0`` meaning the whole buffer at
    once). Neither file object is closed by this function.

    Args:
        src: Source binary file object opened for reading.
        dst: Destination binary file object opened for writing.
        length: Maximum number of bytes to copy per chunk; ``0`` copies the
            entire buffer in a single call.

    Raises:
        TypeError: If *src* or *dst* is not a binary file object, or if
            *length* is not an ``int``.
        ValueError: If *length* is negative.

    Examples:
        >>> import io
        >>> src = io.BytesIO(b"hello world")
        >>> dst = io.BytesIO()
        >>> copyfileobj(src, dst)
        >>> dst.getvalue()
        b'hello world'
    """
    if not hasattr(src, "read") or not hasattr(dst, "write"):
        raise TypeError("src and dst must be binary file objects")
    if not isinstance(length, int) or isinstance(length, bool):
        raise TypeError("length must be an int")
    if length < 0:
        raise ValueError("length must be non-negative")
    shutil.copyfileobj(src, dst, length)


def chown(
    path: Union[str, Path],
    user: Optional[Union[str, int]] = None,
    group: Optional[Union[str, int]] = None,
) -> None:
    """Change the owner and/or group of the file at ``path``.

    A thin, validated wrapper around :func:`shutil.chown`. Either *user* or
    *group* (or both) may be supplied; ``None`` leaves that attribute
    unchanged. Both accept either a name (``str``) or a numeric id (``int``).

    Args:
        path: Path of the file whose ownership is changed.
        user: New owner name or uid; ``None`` leaves the owner unchanged.
        group: New group name or gid; ``None`` leaves the group unchanged.

    Raises:
        TypeError: If *path* is not a ``str`` or :class:`Path`, or if *user*
            or *group* is neither ``str``, ``int``, nor ``None``.
        FileNotFoundError: If *path* does not exist.  # audit-ignore: FileNotFoundError
        LookupError: If *user* or *group* does not name a known account/group.
            # audit-ignore: LookupError
        ValueError: If both *user* and *group* are ``None``.
        OSError: on other I/O errors.  # audit-ignore: OSError

    Examples:
        >>> import tempfile, os
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     f = os.path.join(tmp, "owned.txt")
        ...     _ = open(f, "w").write("x")
        ...     chown(f)  # doctest: +SKIP
    """
    if not isinstance(path, (str, Path)):
        raise TypeError("path must be a str or Path")
    if user is not None and not isinstance(user, (str, int)):
        raise TypeError("user must be a str, int, or None")
    if group is not None and not isinstance(group, (str, int)):
        raise TypeError("group must be a str, int, or None")
    if not os.path.exists(path):
        raise FileNotFoundError(f"Path not found: {path}")
    if user is None and group is None:
        raise ValueError("user and/or group must be set")
    shutil.chown(path, user=user, group=group)  # type: ignore[arg-type]


def get_terminal_size(fallback: Optional[tuple[int, int]] = None) -> os.terminal_size:
    """Return the terminal size as an :class:`os.terminal_size` named tuple.

    Args:
        fallback: A ``(columns, lines)`` pair used when the terminal size
            cannot be determined. Defaults to ``(80, 24)``.

    Returns:
        An :class:`os.terminal_size` with positive integer ``columns`` and
        ``lines`` attributes.

    Raises:
        TypeError: If ``fallback`` is not a ``(int, int)`` pair.

    Examples:
        >>> size = get_terminal_size()
        >>> isinstance(size, os.terminal_size)
        True
        >>> size.columns > 0 and size.lines > 0
        True
    """
    if fallback is None:
        fallback = (80, 24)
    if (not isinstance(fallback, tuple) or len(fallback) != 2
            or not isinstance(fallback[0], int) or isinstance(fallback[0], bool)
            or not isinstance(fallback[1], int) or isinstance(fallback[1], bool)):
        raise TypeError("fallback must be an (int, int) pair")
    return shutil.get_terminal_size(fallback=fallback)
