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
    "glob",
    "rglob",
    "suffix",
    "stem",
    "parent",
    "mkdir",
    "touch",
    "unlink",
    "resolve",
    "iterdir",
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
