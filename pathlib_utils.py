"""Path manipulation utilities wrapping the :mod:`pathlib` standard library module."""

from __future__ import annotations

from pathlib import Path
from typing import List, Union

__all__ = [
    "ensure_dir",
    "join",
    "exists",
    "is_file",
    "is_dir",
    "read_text",
    "write_text",
    "read_bytes",
    "write_bytes",
    "read_lines",
    "write_lines",
    "glob",
    "rglob",
    "suffix",
    "stem",
    "parent",
    "mkdir",
    "touch",
    "unlink",
    "rename",
    "replace",
    "resolve",
    "absolute",
    "expanduser",
    "match",
    "iterdir",
    "with_name",
    "with_suffix",
    "with_stem",
    "relative_to",
    "is_relative_to",
]


def ensure_dir(path: Union[str, Path]) -> Path:
    """Create the directory (and parents) if missing and return it."""
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p


def join(base: Union[str, Path], *parts: Union[str, Path]) -> Path:
    """Join path parts and return a :class:`Path`."""
    p = Path(base)
    for part in parts:
        p = p / part
    return p


def exists(path: Union[str, Path]) -> bool:
    return Path(path).exists()


def is_file(path: Union[str, Path]) -> bool:
    return Path(path).is_file()


def is_dir(path: Union[str, Path]) -> bool:
    return Path(path).is_dir()


def read_text(path: Union[str, Path], encoding: str = "utf-8") -> str:
    return Path(path).read_text(encoding=encoding)


def write_text(path: Union[str, Path], content: str, encoding: str = "utf-8") -> int:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    return p.write_text(content, encoding=encoding)


def read_bytes(path: Union[str, Path]) -> bytes:
    return Path(path).read_bytes()


def write_bytes(path: Union[str, Path], content: bytes) -> int:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    return p.write_bytes(content)


def read_lines(path: Union[str, Path], encoding: str = "utf-8") -> List[str]:
    """Read a text file and return its contents as a list of lines.

    Line endings are stripped from each line (both ``"\\n"`` and ``"\\r\\n"``
    are handled); an empty file yields an empty list. This is the
    line-oriented counterpart of :func:`read_text`, which returns the whole
    file as a single string.

    Args:
        path: File path to read.
        encoding: Text encoding to use (default ``"utf-8"``).

    Returns:
        A list of the file's lines, without trailing line endings.

    Examples:
        >>> from pathlib import Path
        >>> import tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     p = Path(tmp) / "lines.txt"
        ...     _ = p.write_text("alpha\\nbeta\\n", encoding="utf-8")
        ...     read_lines(p)
        ['alpha', 'beta']
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     p = Path(tmp) / "empty.txt"
        ...     _ = p.write_text("", encoding="utf-8")
        ...     read_lines(p)
        []
    """
    return Path(path).read_text(encoding=encoding).splitlines()


def write_lines(
    path: Union[str, Path], lines: List[str], encoding: str = "utf-8"
) -> int:
    """Write *lines* to a text file, appending a newline after each one.

    The parent directory is created if it does not exist. Each element of
    *lines* is written verbatim followed by a single ``"\\n"``, so the result
    always ends with a trailing newline (an empty *lines* writes an empty
    file). This is the line-oriented counterpart of :func:`write_text`.

    Args:
        path: File path to write.
        lines: The lines to write; each must be a string.
        encoding: Text encoding to use (default ``"utf-8"``).

    Returns:
        The number of characters written.

    Raises:
        TypeError: If *lines* is not a list of strings.

    Examples:
        >>> from pathlib import Path
        >>> import tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     p = Path(tmp) / "out.txt"
        ...     _ = write_lines(p, ["alpha", "beta"])
        ...     p.read_text(encoding="utf-8")
        'alpha\\nbeta\\n'
    """
    if not isinstance(lines, list) or not all(isinstance(line, str) for line in lines):
        raise TypeError("lines must be a list of strings")
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    return p.write_text("".join(line + "\n" for line in lines), encoding=encoding)


def glob(path: Union[str, Path], pattern: str) -> list[Path]:
    return sorted(Path(path).glob(pattern))


def rglob(path: Union[str, Path], pattern: str) -> list[Path]:
    return sorted(Path(path).rglob(pattern))


def suffix(path: Union[str, Path]) -> str:
    return Path(path).suffix


def stem(path: Union[str, Path]) -> str:
    return Path(path).stem


def parent(path: Union[str, Path]) -> Path:
    return Path(path).parent


def mkdir(path: Union[str, Path], parents: bool = True, exist_ok: bool = True) -> Path:
    """Create a directory and return it.

    Args:
        path: Directory path to create.
        parents: Create parent directories as needed (default True).
        exist_ok: Do not raise if directory already exists (default True).

    Returns:
        The created directory as a :class:`Path`.

    Examples:
        >>> from pathlib import Path
        >>> p = mkdir(Path("foo") / "bar")
        >>> p.is_dir()
        True
    """
    p = Path(path)
    p.mkdir(parents=parents, exist_ok=exist_ok)
    return p


def touch(path: Union[str, Path], exist_ok: bool = True) -> Path:
    """Create an empty file (or update its mtime) and return it.

    Args:
        path: File path to create.
        exist_ok: Do not raise if file already exists (default True).

    Returns:
        The created file as a :class:`Path`.

    Examples:
        >>> from pathlib import Path
        >>> import tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     p = touch(Path(tmp) / "newfile.txt")
        ...     p.is_file()
        True
    """
    p = Path(path)
    p.touch(exist_ok=exist_ok)
    return p


def unlink(path: Union[str, Path], missing_ok: bool = True) -> None:
    """Delete a file.

    Args:
        path: File path to delete.
        missing_ok: Do not raise if file does not exist (default True).

    Examples:
        >>> from pathlib import Path
        >>> import tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     p = touch(Path(tmp) / "to_delete.txt")
        ...     unlink(p)
        ...     p.exists()
        False
    """
    p = Path(path)
    p.unlink(missing_ok=missing_ok)


def rename(src: Union[str, Path], dst: Union[str, Path]) -> Path:
    """Rename the file or directory *src* to *dst* and return the new path.

    A thin, validated wrapper around :meth:`pathlib.Path.rename`. The rename is
    atomic when *src* and *dst* are on the same filesystem. On POSIX, if *dst*
    is an existing file it is silently replaced; if *dst* is a directory an
    :class:`OSError` is raised.

    Args:
        src: Path of the file or directory to rename.
        dst: New path.

    Returns:
        A new :class:`Path` pointing at *dst*.

    Raises:
        TypeError: If *src* or *dst* is not a ``str`` or :class:`Path`.
        FileNotFoundError: If *src* does not exist.
            # audit-ignore: FileNotFoundError
        OSError: If the rename fails (e.g. *dst* is a non-empty directory).
            # audit-ignore: OSError

    Examples:
        >>> from pathlib import Path
        >>> import tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     src = Path(tmp) / "old.txt"
        ...     _ = src.write_text("data")
        ...     dst = rename(src, Path(tmp) / "new.txt")
        ...     dst.read_text()
        'data'
    """
    if not isinstance(src, (str, Path)):
        raise TypeError("src must be a str or Path")
    if not isinstance(dst, (str, Path)):
        raise TypeError("dst must be a str or Path")
    return Path(src).rename(dst)


def replace(src: Union[str, Path], dst: Union[str, Path]) -> Path:
    """Replace *dst* with *src*, returning the new path.

    A thin, validated wrapper around :meth:`pathlib.Path.replace` (the
    :func:`os.replace` equivalent). Unlike :func:`rename`, *dst* is overwritten
    if it already exists, and the replacement is atomic on the same filesystem.

    Args:
        src: Path of the file to move into place.
        dst: Path to overwrite with *src*.

    Returns:
        A new :class:`Path` pointing at *dst*.

    Raises:
        TypeError: If *src* or *dst* is not a ``str`` or :class:`Path`.
        FileNotFoundError: If *src* does not exist.
            # audit-ignore: FileNotFoundError
        OSError: If the replacement fails.
            # audit-ignore: OSError

    Examples:
        >>> from pathlib import Path
        >>> import tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     src = Path(tmp) / "new.txt"
        ...     dst = Path(tmp) / "old.txt"
        ...     _ = src.write_text("new")
        ...     _ = dst.write_text("old")
        ...     replaced = replace(src, dst)
        ...     replaced.read_text()
        'new'
    """
    if not isinstance(src, (str, Path)):
        raise TypeError("src must be a str or Path")
    if not isinstance(dst, (str, Path)):
        raise TypeError("dst must be a str or Path")
    return Path(src).replace(dst)


def resolve(path: Union[str, Path]) -> Path:
    """Resolve a path to its absolute form, eliminating symlinks and '..' components.

    Args:
        path: Path to resolve.

    Returns:
        The resolved absolute :class:`Path`.

    Examples:
        >>> from pathlib import Path
        >>> p = resolve(Path("."))
        >>> p.is_absolute()
        True
    """
    return Path(path).resolve()


def absolute(path: Union[str, Path]) -> Path:
    """Return an absolute version of *path* without resolving symlinks.

    Unlike :func:`resolve`, this does not eliminate ``..`` components or follow
    symlinks; it simply prepends the current working directory if the path is
    relative.

    Args:
        path: Path to make absolute.

    Returns:
        An absolute :class:`Path` (may still contain ``..`` or symlinks).

    Examples:
        >>> from pathlib import Path
        >>> p = absolute(Path("."))
        >>> p.is_absolute()
        True
    """
    return Path(path).absolute()


def expanduser(path: Union[str, Path]) -> Path:
    """Expand ``~`` and ``~user`` constructs in *path*.

    Args:
        path: Path potentially containing a leading tilde.

    Returns:
        A new :class:`Path` with the tilde expanded to the user's home directory.

    Examples:
        >>> from pathlib import Path
        >>> p = expanduser(Path("~/Documents"))
        >>> str(p).startswith("/home/") or str(p).startswith("/Users/")
        True
    """
    return Path(path).expanduser()


def match(path: Union[str, Path], pattern: str) -> bool:
    """Return True if *path* matches the given glob *pattern*.

    The pattern uses the same syntax as :meth:`Path.glob` (e.g. ``*.txt``,
    ``**/*.py``).

    Args:
        path: The path to test.
        pattern: A glob pattern.

    Returns:
        True if the path matches the pattern, False otherwise.

    Examples:
        >>> from pathlib import Path
        >>> match(Path("docs/readme.txt"), "*.txt")
        True
        >>> match(Path("docs/readme.txt"), "docs/*.txt")
        True
        >>> match(Path("src/module.py"), "**/*.py")
        True
    """
    return Path(path).match(pattern)


def iterdir(path: Union[str, Path]) -> List[Path]:
    """Return a sorted list of directory entries.

    Args:
        path: Directory path to list.

    Returns:
        Sorted list of :class:`Path` objects for each entry.

    Raises:
        NotADirectoryError: If *path* is not a directory.
            # audit-ignore: NotADirectoryError

    Examples:
        >>> from pathlib import Path
        >>> import tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     d = Path(tmp)
        ...     _ = (d / "a.txt").write_text("x")
        ...     _ = (d / "b.txt").write_text("y")
        ...     entries = [p.name for p in iterdir(d)]
        ...     entries.sort()
        ...     print(entries)
        ['a.txt', 'b.txt']
    """
    return sorted(Path(path).iterdir())


def with_name(path: Union[str, Path], name: str) -> Path:
    """Return a new path with the file name changed.

    Args:
        path: The original path.
        name: The new file name.

    Returns:
        A new :class:`Path` with the same parent directory but the given name.

    Examples:
        >>> from pathlib import Path
        >>> p = with_name(Path("/home/user/file.txt"), "newfile.txt")
        >>> str(p)
        '/home/user/newfile.txt'
    """
    return Path(path).with_name(name)


def with_suffix(path: Union[str, Path], suffix: str) -> Path:
    """Return a new path with the file suffix changed.

    If *suffix* is an empty string, the original suffix is removed. If it does
    not start with a dot, one is added.

    Args:
        path: The original path.
        suffix: The new file suffix (e.g. ``.txt``, ``.json``).

    Returns:
        A new :class:`Path` with the same parent directory and stem but the
        given suffix.

    Examples:
        >>> from pathlib import Path
        >>> p = with_suffix(Path("/home/user/file.txt"), ".json")
        >>> str(p)
        '/home/user/file.json'
        >>> p = with_suffix(Path("/home/user/file.txt"), "")
        >>> str(p)
        '/home/user/file'
    """
    return Path(path).with_suffix(suffix)


def with_stem(path: Union[str, Path], stem: str) -> Path:
    """Return a new path with the file stem changed.

    The stem is the final path component without its suffix.

    Args:
        path: The original path.
        stem: The new file stem.

    Returns:
        A new :class:`Path` with the same parent directory and suffix but the
        given stem.

    Examples:
        >>> from pathlib import Path
        >>> p = with_stem(Path("/home/user/file.txt"), "renamed")
        >>> str(p)
        '/home/user/renamed.txt'
    """
    return Path(path).with_stem(stem)


def relative_to(path: Union[str, Path], *other: Union[str, Path]) -> Path:
    """Return a new path with the prefix *other* removed.

    Args:
        path: The target path.
        *other: One or more base paths to make relative to.

    Returns:
        A new :class:`Path` relative to the first matching base path.

    Raises:
        TypeError: If *path* or any *other* is not a str or Path.
        ValueError: If *path* is not relative to any of the *other* paths.

    Examples:
        >>> from pathlib import Path
        >>> p = relative_to(Path("/home/user/docs/file.txt"), "/home/user")
        >>> str(p)
        'docs/file.txt'
        >>> p = relative_to(Path("/home/user/docs/file.txt"), "/home", "/home/user")
        >>> str(p)
        'user/docs/file.txt'
    """
    p = Path(path)
    bases = [Path(o) for o in other]
    if not bases:
        raise TypeError("at least one base path must be provided")
    for base in bases:
        try:
            return p.relative_to(base)
        except ValueError:
            continue
    raise ValueError(f"{p!r} is not relative to any of the provided base paths")


def is_relative_to(path: Union[str, Path], *other: Union[str, Path]) -> bool:
    """Return ``True`` if *path* is relative to any of the *other* paths.

    This is a non-raising alternative to :func:`relative_to` that returns a
    boolean instead of raising :class:`ValueError`.

    Args:
        path: The target path.
        *other: One or more base paths to check against.

    Returns:
        ``True`` if *path* is relative to any of the *other* paths, ``False`` otherwise.

    Raises:
        TypeError: If *path* or any *other* is not a str or Path.

    Examples:
        >>> from pathlib import Path
        >>> is_relative_to(Path("/home/user/docs/file.txt"), "/home/user")
        True
        >>> is_relative_to(Path("/home/user/docs/file.txt"), "/etc")
        False
        >>> is_relative_to(Path("/home/user/docs/file.txt"), "/home", "/etc")
        True
    """
    p = Path(path)
    bases = [Path(o) for o in other]
    if not bases:
        raise TypeError("at least one base path must be provided")
    return any(p.is_relative_to(base) for base in bases)
