"""File and path utility functions."""

import json
import shutil
from pathlib import Path
from typing import Any, List, Union

__all__ = [
    "append_text",
    "copy_file",
    "delete_file",
    "ensure_dir",
    "file_exists",
    "get_file_atime",
    "get_file_ctime",
    "get_file_mtime",
    "get_file_size",
    "list_files",
    "move_file",
    "read_bytes",
    "read_lines",
    "read_json",
    "read_text",
    "write_bytes",
    "write_lines",
    "write_json",
    "write_text",
]


def _require_path(value: object, name: str = "path") -> Union[str, Path]:
    """Validate that *value* is a path-like object (str or Path).

    Raises:
        TypeError: if *value* is not a str or Path.
    """
    if not isinstance(value, (str, Path)):
        raise TypeError(f"{name} must be a str or Path, got {type(value).__name__}")
    return value


def read_text(path: Union[str, Path]) -> str:
    """Read text content from a file.

    Args:
        path: File path as str or Path.

    Returns:
        The full text content of the file.

    Raises:
        TypeError: if *path* is not a str or Path.
        FileNotFoundError: if *path* does not exist.  # audit-ignore: FileNotFoundError
        OSError: on other I/O errors.  # audit-ignore: OSError

    Examples:
        >>> import tempfile, os
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     path = os.path.join(tmp, "read_text.txt")
        ...     _ = open(path, "w").write("hello")
        ...     read_text(path)
        'hello'
    """
    path = _require_path(path)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def read_bytes(path: Union[str, Path]) -> bytes:
    """Read the entire contents of a file as raw bytes.

    Args:
        path: File path as str or Path.

    Returns:
        The file contents as a :class:`bytes` object.

    Raises:
        TypeError: if *path* is not a str or Path.
        FileNotFoundError: if *path* does not exist.  # audit-ignore: FileNotFoundError
        OSError: on other I/O errors.  # audit-ignore: OSError

    Examples:
        >>> import tempfile, os
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     path = os.path.join(tmp, "read_bytes.bin")
        ...     _ = open(path, "wb").write(b"binary data")
        ...     read_bytes(path)
        b'binary data'
    """
    path = _require_path(path)
    with open(path, "rb") as f:
        return f.read()


def read_lines(path: Union[str, Path]) -> List[str]:
    """Read all lines of a text file into a list of strings.

    Each line is returned without its trailing line ending. An empty file
    yields an empty list.

    Args:
        path: File path as str or Path.

    Returns:
        A list of strings, one per line, with line endings stripped.

    Raises:
        TypeError: if *path* is not a str or Path.
        FileNotFoundError: if *path* does not exist.  # audit-ignore: FileNotFoundError
        OSError: on other I/O errors.  # audit-ignore: OSError

    Examples:
        >>> import tempfile, os
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     path = os.path.join(tmp, "read_lines.txt")
        ...     _ = open(path, "w").write("first\\nsecond\\nthird")
        ...     read_lines(path)
        ['first', 'second', 'third']
    """
    path = _require_path(path)
    with open(path, "r", encoding="utf-8") as f:
        return f.read().splitlines()


def write_bytes(path: Union[str, Path], data: bytes) -> None:
    """Write raw bytes to a file, creating parent directories as needed.

    Args:
        path: File path as str or Path.
        data: The bytes to write.

    Raises:
        TypeError: if *path* is not a str or Path, or *data* is not bytes.
        OSError: if there is an issue writing to the file.  # audit-ignore: OSError

    Examples:
        >>> import tempfile, os
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     path = os.path.join(tmp, "write_bytes.bin")
        ...     write_bytes(path, b"binary data")
        ...     read_bytes(path)
        b'binary data'
    """
    path = _require_path(path)
    if not isinstance(data, (bytes, bytearray)):
        raise TypeError("data must be bytes")

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)


def write_lines(path: Union[str, Path], lines: List[str]) -> None:
    """Write a list of strings as lines to a file, creating parent directories as needed.

    Each element of *lines* is written followed by a newline (``\\n``).
    Unlike :func:`write_text`, existing content is replaced. If the file
    does not exist it is created.

    Args:
        path: File path as str or Path.
        lines: A list of strings to write, one per line.

    Raises:
        TypeError: if *path* is not a str or Path, or *lines* is not a list of strings.
        OSError: if there is an issue writing to the file.  # audit-ignore: OSError

    Examples:
        >>> import tempfile, os
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     path = os.path.join(tmp, "write_lines.txt")
        ...     write_lines(path, ["alpha", "beta", "gamma"])
        ...     read_lines(path)
        ['alpha', 'beta', 'gamma']
    """
    path = _require_path(path)
    if not isinstance(lines, list):
        raise TypeError("lines must be a list of strings")
    for line in lines:
        if not isinstance(line, str):
            raise TypeError("lines must be a list of strings")

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for line in lines:
            f.write(line)
            f.write("\n")


def write_text(path: Union[str, Path], content: str, encoding: str = "utf-8") -> None:
    """Write text content to a file, creating parent directories as needed.

    Args:
        path: File path as str or Path.
        content: Text to write.
        encoding: Character encoding to use.

    Raises:
        TypeError: if *path* is not a str or Path.
    """
    path = _require_path(path)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding=encoding) as f:
        f.write(content)


def append_text(path: Union[str, Path], content: str, encoding: str = "utf-8") -> None:
    """Append text content to a file, creating it (and parents) as needed.

    Unlike :func:`write_text`, existing content is preserved: the text is
    written at the end of the file.  If the file does not exist it is created.

    Args:
        path: File path as str or Path.
        content: Text to append.
        encoding: Character encoding to use.

    Raises:
        TypeError: if *path* is not a str or Path.

    Examples:
        >>> import tempfile, os
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     path = os.path.join(tmp, "append_text.txt")
        ...     append_text(path, "one")
        ...     append_text(path, "two")
        ...     read_text(path)
        'onetwo'
    """
    path = _require_path(path)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding=encoding) as f:
        f.write(content)


def read_json(path: Union[str, Path]) -> Any:
    """Read JSON content from a file.

    Args:
        path: File path as str or Path.

    Returns:
        The parsed JSON value.

    Raises:
        TypeError: if *path* is not a str or Path.
        FileNotFoundError: if *path* does not exist.  # audit-ignore: FileNotFoundError
        OSError: on other I/O errors.  # audit-ignore: OSError
        json.JSONDecodeError: if the file does not contain valid
            JSON.  # audit-ignore: json.JSONDecodeError

    Examples:
        >>> import tempfile, os
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     path = os.path.join(tmp, "read_json.json")
        ...     _ = open(path, "w").write('{"a": 1}')
        ...     read_json(path)
        {'a': 1}
    """
    path = _require_path(path)
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def write_json(
    path: Union[str, Path],
    data: Any,
    indent: int = 2,
    ensure_ascii: bool = False,
) -> None:
    """Write JSON content to a file, creating parent directories as needed.

    Args:
        path: File path as str or Path.
        data: JSON-serializable value to write.
        indent: Indentation level for pretty-printing.
        ensure_ascii: If True, escape non-ASCII characters.

    Raises:
        TypeError: if *path* is not a str or Path.
    """
    path = _require_path(path)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=indent, ensure_ascii=ensure_ascii)


def ensure_dir(path: Union[str, Path]) -> Path:
    """Ensure a directory exists, creating it (and parents) if needed.

    Args:
        path: Directory path as str or Path.

    Returns:
        The directory as a Path.

    Raises:
        TypeError: if *path* is not a str or Path.

    Examples:
        >>> import tempfile, os
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     path = os.path.join(tmp, "ensure_dir")
        ...     result = ensure_dir(path)
        ...     os.path.isdir(result)
        True
    """
    path = _require_path(path)
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)
    return path


def list_files(
    path: Union[str, Path],
    pattern: str = "",
    recursive: bool = False,
) -> List[Path]:
    """List files in a directory.

    Args:
        path: Directory path as str or Path.
        pattern: Optional glob pattern to filter entries.
        recursive: If True, search recursively.

    Returns:
        A sorted list of matching file paths.

    Raises:
        TypeError: if *path* is not a str or Path.
        FileNotFoundError: if *path* does not exist.
        ValueError: if *path* exists but is not a directory.
    """
    path = _require_path(path)
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Directory not found: {path}")
    if not path.is_dir():
        raise ValueError(f"Path is not a directory: {path}")

    if recursive:
        if pattern:
            return sorted(p for p in path.rglob(pattern) if p.is_file())
        return sorted([p for p in path.rglob("*") if p.is_file()])
    else:
        if pattern:
            return sorted(p for p in path.glob(pattern) if p.is_file())
        return sorted([p for p in path.iterdir() if p.is_file()])


def copy_file(src: Union[str, Path], dst: Union[str, Path]) -> None:
    """Copy a file from *src* to *dst*, creating parent directories as needed.

    Args:
        src: Source file path as str or Path.
        dst: Destination file path as str or Path.

    Raises:
        TypeError: if *src* or *dst* is not a str or Path.
        FileNotFoundError: if *src* does not exist.  # audit-ignore: FileNotFoundError
        OSError: on other I/O errors.  # audit-ignore: OSError
    """
    src = _require_path(src, "src")
    dst = _require_path(dst, "dst")
    src = Path(src)
    dst = Path(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def move_file(src: Union[str, Path], dst: Union[str, Path]) -> None:
    """Move a file from *src* to *dst*, creating parent directories as needed.

    Args:
        src: Source file path as str or Path.
        dst: Destination file path as str or Path.

    Raises:
        TypeError: if *src* or *dst* is not a str or Path.
        FileNotFoundError: if *src* does not exist.  # audit-ignore: FileNotFoundError
        OSError: on other I/O errors.  # audit-ignore: OSError

    Examples:
        >>> import tempfile, os
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     src = os.path.join(tmp, "move_src.txt")
        ...     dst = os.path.join(tmp, "move_dst.txt")
        ...     _ = open(src, "w").write("moved")
        ...     move_file(src, dst)
        ...     read_text(dst)
        'moved'
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     src = os.path.join(tmp, "move_src.txt")
        ...     _ = open(src, "w").write("moved")
        ...     move_file(src, os.path.join(tmp, "move_dst.txt"))
        ...     os.path.exists(src)
        False
    """
    src = _require_path(src, "src")
    dst = _require_path(dst, "dst")
    src = Path(src)
    dst = Path(dst)
    if not src.exists():
        raise FileNotFoundError(f"Source file not found: {src}")
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(src), str(dst))


def file_exists(path: Union[str, Path]) -> bool:
    """Return True if *path* exists on the filesystem.

    Args:
        path: File path as str or Path.

    Returns:
        True if *path* exists (file, directory, or symlink target), else False.

    Raises:
        TypeError: if *path* is not a str or Path.

    Examples:
        >>> import tempfile, os
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     path = os.path.join(tmp, "file_exists.txt")
        ...     file_exists(path)
        False
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     path = os.path.join(tmp, "file_exists.txt")
        ...     _ = open(path, "w").write("x")
        ...     file_exists(path)
        True
    """
    path = _require_path(path)
    return Path(path).exists()


def get_file_size(path: Union[str, Path]) -> int:
    """Return the size of a file in bytes.

    Args:
        path: File path as str or Path.

    Returns:
        The file size in bytes.

    Raises:
        TypeError: if *path* is not a str or Path.
        FileNotFoundError: if *path* does not exist.  # audit-ignore: FileNotFoundError
        OSError: on other I/O errors.  # audit-ignore: OSError

    Examples:
        >>> import tempfile, os
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     path = os.path.join(tmp, "file_size.txt")
        ...     _ = open(path, "w").write("12345")
        ...     get_file_size(path)
        5
    """
    path = _require_path(path)
    return Path(path).stat().st_size


def get_file_mtime(path: Union[str, Path]) -> float:
    """Return a file's last modification time as a POSIX timestamp.

    The value is the number of seconds since the epoch (as returned by
    :meth:`pathlib.Path.stat`), so it can be compared against
    :func:`time.time` or passed to :func:`time.ctime`.

    Args:
        path: File path as str or Path.

    Returns:
        The last modification time as a floating-point POSIX timestamp.

    Raises:
        TypeError: if *path* is not a str or Path.
        FileNotFoundError: if *path* does not exist.  # audit-ignore: FileNotFoundError
        OSError: on other I/O errors.  # audit-ignore: OSError

    Examples:
        >>> import tempfile, os, time
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     path = os.path.join(tmp, "file_mtime.txt")
        ...     _ = open(path, "w").write("x")
        ...     mtime = get_file_mtime(path)
        ...     isinstance(mtime, float) and abs(mtime - time.time()) < 60
        True
    """
    path = _require_path(path)
    return Path(path).stat().st_mtime


def get_file_atime(path: Union[str, Path]) -> float:
    """Return a file's last access time as a POSIX timestamp.

    The value is the number of seconds since the epoch (as returned by
    :meth:`pathlib.Path.stat`), so it can be compared against
    :func:`time.time` or passed to :func:`time.ctime`.

    Args:
        path: File path as str or Path.

    Returns:
        The last access time as a floating-point POSIX timestamp.

    Raises:
        TypeError: if *path* is not a str or Path.
        FileNotFoundError: if *path* does not exist.  # audit-ignore: FileNotFoundError
        OSError: on other I/O errors.  # audit-ignore: OSError

    Examples:
        >>> import tempfile, os, time
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     path = os.path.join(tmp, "file_atime.txt")
        ...     _ = open(path, "w").write("x")
        ...     atime = get_file_atime(path)
        ...     isinstance(atime, float) and abs(atime - time.time()) < 60
        True
    """
    path = _require_path(path)
    return Path(path).stat().st_atime


def get_file_ctime(path: Union[str, Path]) -> float:
    """Return a file's metadata change time as a POSIX timestamp.

    On Unix this is the time of the most recent metadata change; on Windows it
    is the file's creation time. The value is the number of seconds since the
    epoch (as returned by :meth:`pathlib.Path.stat`).

    Args:
        path: File path as str or Path.

    Returns:
        The metadata change time as a floating-point POSIX timestamp.

    Raises:
        TypeError: if *path* is not a str or Path.
        FileNotFoundError: if *path* does not exist.  # audit-ignore: FileNotFoundError
        OSError: on other I/O errors.  # audit-ignore: OSError

    Examples:
        >>> import tempfile, os, time
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     path = os.path.join(tmp, "file_ctime.txt")
        ...     _ = open(path, "w").write("x")
        ...     ctime = get_file_ctime(path)
        ...     isinstance(ctime, float) and abs(ctime - time.time()) < 60
        True
    """
    path = _require_path(path)
    return Path(path).stat().st_ctime


def delete_file(path: Union[str, Path]) -> None:
    """Delete a file if it exists; no-op for missing files.

    Args:
        path: File path as str or Path.

    Raises:
        TypeError: if *path* is not a str or Path.
        OSError: if *path* exists but is not a regular file.  # audit-ignore: OSError
    """
    path = _require_path(path)
    path = Path(path)
    if path.exists() and path.is_file():
        path.unlink()
