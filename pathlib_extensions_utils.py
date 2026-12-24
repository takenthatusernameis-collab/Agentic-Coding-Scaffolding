"""Higher-level path helpers extending :mod:`pathlib` with file-content operations.

This module builds on :mod:`pathlib` to provide convenience helpers for common
file-content tasks (read/write/append text and JSON, directory listings, copies,
moves, and TOML parsing) that are not part of :mod:`pathlib` itself.
"""

from __future__ import annotations

import json
import os
import shutil
import tomllib
from pathlib import Path
from typing import Any, Dict, List, Union

__all__ = [
    "append_text",
    "clear_file",
    "copy",
    "ensure_file",
    "file_size",
    "list_dirs",
    "list_files",
    "move",
    "prepend_text",
    "read_json",
    "read_toml",
    "replace_text",
    "walk_files",
    "write_json",
]


def _require_path(path: Union[str, Path], name: str = "path") -> Path:
    """Validate *path* is a ``str`` or :class:`Path` and return it as a :class:`Path`."""
    if not isinstance(path, (str, Path)):
        raise TypeError(f"{name} must be a str or Path")
    return Path(path)


def ensure_file(
    path: Union[str, Path], content: str = "", encoding: str = "utf-8"
) -> Path:
    """Ensure *path* exists as a file, creating parent directories as needed.

    If the file does not exist it is created (empty unless *content* is
    supplied). Existing files are left untouched.

    Args:
        path: File path to ensure.
        content: Content to write when creating a new file (default ``""``).
        encoding: Text encoding (default ``"utf-8"``).

    Returns:
        A :class:`Path` pointing at the ensured file.

    Raises:
        TypeError: If *path* is not a ``str`` or :class:`Path`.
        OSError: If the file or its parent directories cannot be created.
            # audit-ignore: OSError

    Examples:
        >>> from pathlib import Path
        >>> import tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     _ = ensure_file(Path(tmp) / "nested" / "new.txt", "hello")
        ...     p = Path(tmp) / "nested" / "new.txt"
        ...     _ = p.is_file()
        ...     p.read_text(encoding="utf-8")
        'hello'
    """
    p = _require_path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    if not p.exists():
        p.write_text(content, encoding=encoding)
    return p


def append_text(
    path: Union[str, Path], text: str, encoding: str = "utf-8"
) -> int:
    """Append *text* to the file at *path*, creating it (and parents) if needed.

    Args:
        path: File path to append to.
        text: Text to append.
        encoding: Text encoding (default ``"utf-8"``).

    Returns:
        The number of characters written.

    Raises:
        TypeError: If *path* is not a ``str`` or :class:`Path`, or if *text*
            is not a ``str``.
        OSError: If the file cannot be opened or written.
            # audit-ignore: OSError

    Examples:
        >>> from pathlib import Path
        >>> import tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     p = Path(tmp) / "log.txt"
        ...     _ = p.write_text("first line\\n", encoding="utf-8")
        ...     _ = append_text(p, "second line\\n")
        ...     p.read_text(encoding="utf-8")
        'first line\\nsecond line\\n'
    """
    p = _require_path(path)
    if not isinstance(text, str):
        raise TypeError("text must be a str")
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding=encoding) as handle:
        return handle.write(text)


def prepend_text(
    path: Union[str, Path], text: str, encoding: str = "utf-8"
) -> int:
    """Insert *text* at the front of the file at *path*.

    Args:
        path: File path to prepend to.
        text: Text to prepend.
        encoding: Text encoding (default ``"utf-8"``).

    Returns:
        The number of characters written.

    Raises:
        TypeError: If *path* is not a ``str`` or :class:`Path`, or if *text*
            is not a ``str``.
        FileNotFoundError: If *path* does not exist.
            # audit-ignore: FileNotFoundError
        OSError: If the file cannot be read or written.
            # audit-ignore: OSError

    Examples:
        >>> from pathlib import Path
        >>> import tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     p = Path(tmp) / "note.txt"
        ...     _ = p.write_text("world\\n", encoding="utf-8")
        ...     _ = prepend_text(p, "hello ")
        ...     p.read_text(encoding="utf-8")
        'hello world\\n'
    """
    p = _require_path(path)
    if not isinstance(text, str):
        raise TypeError("text must be a str")
    existing = p.read_text(encoding=encoding)
    return p.write_text(text + existing, encoding=encoding)


def replace_text(
    path: Union[str, Path], old: str, new: str, encoding: str = "utf-8"
) -> int:
    """Replace every occurrence of *old* with *new* in the file at *path*.

    Args:
        path: File path to edit.
        old: Substring to replace.
        new: Replacement substring.
        encoding: Text encoding (default ``"utf-8"``).

    Returns:
        The number of replacements performed.

    Raises:
        TypeError: If *path*, *old*, or *new* is not a ``str``.
        FileNotFoundError: If *path* does not exist.
            # audit-ignore: FileNotFoundError
        OSError: If the file cannot be read or written.
            # audit-ignore: OSError

    Examples:
        >>> from pathlib import Path
        >>> import tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     p = Path(tmp) / "edit.txt"
        ...     _ = p.write_text("foo bar foo", encoding="utf-8")
        ...     _ = replace_text(p, "foo", "baz")
        ...     p.read_text(encoding="utf-8")
        'baz bar baz'
    """
    p = _require_path(path)
    if not isinstance(old, str):
        raise TypeError("old must be a str")
    if not isinstance(new, str):
        raise TypeError("new must be a str")
    current = p.read_text(encoding=encoding)
    count = current.count(old)
    p.write_text(current.replace(old, new), encoding=encoding)
    return count


def clear_file(path: Union[str, Path]) -> None:
    """Truncate the file at *path* to zero length, creating it if needed.

    Args:
        path: File path to clear.

    Raises:
        TypeError: If *path* is not a ``str`` or :class:`Path`.
        OSError: If the file cannot be created or truncated.
            # audit-ignore: OSError

    Examples:
        >>> from pathlib import Path
        >>> import tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     p = Path(tmp) / "junk.txt"
        ...     _ = p.write_text("stale data", encoding="utf-8")
        ...     clear_file(p)
        ...     p.read_text(encoding="utf-8")
        ''
    """
    p = _require_path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("", encoding="utf-8")


def file_size(path: Union[str, Path]) -> int:
    """Return the size of the file at *path* in bytes.

    Args:
        path: File path to inspect.

    Returns:
        The file size in bytes.

    Raises:
        TypeError: If *path* is not a ``str`` or :class:`Path`.
        FileNotFoundError: If *path* does not exist.
            # audit-ignore: FileNotFoundError
        OSError: If the file cannot be stat-ed.
            # audit-ignore: OSError

    Examples:
        >>> from pathlib import Path
        >>> import tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     p = Path(tmp) / "size.txt"
        ...     _ = p.write_text("12345", encoding="utf-8")
        ...     file_size(p)
        5
    """
    p = _require_path(path)
    return p.stat().st_size


def list_files(path: Union[str, Path]) -> List[Path]:
    """Return a sorted list of the files (not directories) directly in *path*.

    Args:
        path: Directory path to list.

    Returns:
        Sorted list of :class:`Path` objects for each file entry.

    Raises:
        TypeError: If *path* is not a ``str`` or :class:`Path`.
        NotADirectoryError: If *path* is not a directory.
            # audit-ignore: NotADirectoryError
        OSError: If the directory cannot be read.
            # audit-ignore: OSError

    Examples:
        >>> from pathlib import Path
        >>> import tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     _ = (Path(tmp) / "a.txt").write_text("x", encoding="utf-8")
        ...     _ = (Path(tmp) / "sub").mkdir()
        ...     [p.name for p in list_files(Path(tmp))]
        ['a.txt']
    """
    p = _require_path(path)
    return sorted(entry for entry in p.iterdir() if entry.is_file())


def list_dirs(path: Union[str, Path]) -> List[Path]:
    """Return a sorted list of the subdirectories directly in *path*.

    Args:
        path: Directory path to list.

    Returns:
        Sorted list of :class:`Path` objects for each subdirectory entry.

    Raises:
        TypeError: If *path* is not a ``str`` or :class:`Path`.
        NotADirectoryError: If *path* is not a directory.
            # audit-ignore: NotADirectoryError
        OSError: If the directory cannot be read.
            # audit-ignore: OSError

    Examples:
        >>> from pathlib import Path
        >>> import tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     _ = (Path(tmp) / "a.txt").write_text("x", encoding="utf-8")
        ...     _ = (Path(tmp) / "sub").mkdir()
        ...     [p.name for p in list_dirs(Path(tmp))]
        ['sub']
    """
    p = _require_path(path)
    return sorted(entry for entry in p.iterdir() if entry.is_dir())


def walk_files(path: Union[str, Path]) -> List[Path]:
    """Return a sorted list of every file under *path*, recursively.

    Args:
        path: Directory path to walk.

    Returns:
        Sorted list of :class:`Path` objects for every file beneath *path*.

    Raises:
        TypeError: If *path* is not a ``str`` or :class:`Path`.
        NotADirectoryError: If *path* is not a directory.
            # audit-ignore: NotADirectoryError
        OSError: If the directory tree cannot be walked.
            # audit-ignore: OSError

    Examples:
        >>> from pathlib import Path
        >>> import tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     _ = (Path(tmp) / "a.txt").write_text("x", encoding="utf-8")
        ...     _ = (Path(tmp) / "sub").mkdir()
        ...     _ = (Path(tmp) / "sub" / "b.txt").write_text("y", encoding="utf-8")
        ...     sorted(p.name for p in walk_files(Path(tmp)))
        ['a.txt', 'b.txt']
    """
    p = _require_path(path)
    result: List[Path] = []
    for root, _dirs, files in os.walk(p):
        for name in files:
            result.append(Path(root) / name)
    return sorted(result)


def copy(src: Union[str, Path], dst: Union[str, Path]) -> Path:
    """Copy the file at *src* to *dst*, creating parent directories as needed.

    Args:
        src: Source file path.
        dst: Destination file path.

    Returns:
        A :class:`Path` pointing at *dst*.

    Raises:
        TypeError: If *src* or *dst* is not a ``str`` or :class:`Path`.
        FileNotFoundError: If *src* does not exist.
            # audit-ignore: FileNotFoundError
        OSError: If the copy cannot be performed.
            # audit-ignore: OSError

    Examples:
        >>> from pathlib import Path
        >>> import tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     src = Path(tmp) / "src.txt"
        ...     _ = src.write_text("data", encoding="utf-8")
        ...     dst = copy(src, Path(tmp) / "nested" / "dst.txt")
        ...     dst.read_text(encoding="utf-8")
        'data'
    """
    s = _require_path(src)
    d = _require_path(dst)
    d.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(s, d)
    return d


def move(src: Union[str, Path], dst: Union[str, Path]) -> Path:
    """Move the file or directory at *src* to *dst*.

    Args:
        src: Source path.
        dst: Destination path.

    Returns:
        A :class:`Path` pointing at *dst*.

    Raises:
        TypeError: If *src* or *dst* is not a ``str`` or :class:`Path`.
        FileNotFoundError: If *src* does not exist.
            # audit-ignore: FileNotFoundError
        OSError: If the move cannot be performed.
            # audit-ignore: OSError

    Examples:
        >>> from pathlib import Path
        >>> import tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     src = Path(tmp) / "src.txt"
        ...     _ = src.write_text("data", encoding="utf-8")
        ...     _ = move(src, Path(tmp) / "nested" / "dst.txt")
        ...     p = Path(tmp) / "nested" / "dst.txt"
        ...     p.read_text(encoding="utf-8")
        'data'
    """
    s = _require_path(src)
    d = _require_path(dst)
    d.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(s), str(d))
    return d


def read_json(path: Union[str, Path], encoding: str = "utf-8") -> Any:
    """Read and parse a JSON file, returning the decoded object.

    Args:
        path: JSON file path to read.
        encoding: Text encoding (default ``"utf-8"``).

    Returns:
        The decoded JSON object.

    Raises:
        TypeError: If *path* is not a ``str`` or :class:`Path`.
        FileNotFoundError: If *path* does not exist.
            # audit-ignore: FileNotFoundError
        OSError: If the file cannot be read.
            # audit-ignore: OSError
        json.JSONDecodeError: If the file is not valid JSON.
            # audit-ignore: json.JSONDecodeError

    Examples:
        >>> from pathlib import Path
        >>> import tempfile, json
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     p = Path(tmp) / "data.json"
        ...     _ = p.write_text(json.dumps({"a": 1}), encoding="utf-8")
        ...     read_json(p)
        {'a': 1}
    """
    p = _require_path(path)
    with p.open(encoding=encoding) as handle:
        return json.load(handle)


def write_json(
    path: Union[str, Path],
    data: Any,
    encoding: str = "utf-8",
    indent: int | None = None,
) -> int:
    """Serialize *data* to JSON and write it to the file at *path*.

    Args:
        path: JSON file path to write.
        data: JSON-serializable object to write.
        encoding: Text encoding (default ``"utf-8"``).
        indent: Pretty-print indentation level (default compact).

    Returns:
        The number of characters written.

    Raises:
        TypeError: If *path* is not a ``str`` or :class:`Path`, or if *data*
            is not JSON-serializable.
            # audit-ignore: TypeError
        OSError: If the file cannot be written.
            # audit-ignore: OSError

    Examples:
        >>> from pathlib import Path
        >>> import tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     p = Path(tmp) / "out.json"
        ...     _ = write_json(p, {"a": 1, "b": [1, 2]})
        ...     import json
        ...     json.loads(p.read_text(encoding="utf-8"))
        {'a': 1, 'b': [1, 2]}
    """
    p = _require_path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(data, indent=indent)
    return p.write_text(text, encoding=encoding)


def read_toml(path: Union[str, Path], encoding: str = "utf-8") -> Dict[str, Any]:
    """Read and parse a TOML file, returning the decoded table.

    Requires Python 3.11+ (provides :mod:`tomllib`).

    Args:
        path: TOML file path to read.
        encoding: Text encoding (default ``"utf-8"``).

    Returns:
        The decoded TOML table.

    Raises:
        TypeError: If *path* is not a ``str`` or :class:`Path`.
        FileNotFoundError: If *path* does not exist.
            # audit-ignore: FileNotFoundError
        OSError: If the file cannot be read.
            # audit-ignore: OSError
        tomllib.TOMLDecodeError: If the file is not valid TOML.
            # audit-ignore: tomllib.TOMLDecodeError

    Examples:
        >>> from pathlib import Path
        >>> import tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     p = Path(tmp) / "config.toml"
        ...     _ = p.write_text('title = "example"', encoding="utf-8")
        ...     read_toml(p)
        {'title': 'example'}
    """
    p = _require_path(path)
    with p.open("rb") as handle:
        return tomllib.load(handle)
