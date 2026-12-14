"""Line-oriented and atomic input/output utility functions."""

import os
import tempfile
from pathlib import Path
from typing import Iterator, List, Union


def read_lines(path: Union[str, Path]) -> List[str]:
    """Read a file and return its lines without trailing newlines.

    Args:
        path: Path to the file to read.

    Returns:
        A list of strings, one per line, with trailing newlines removed.

    Raises:
        FileNotFoundError: If the file does not exist.  # audit-ignore: FileNotFoundError
    """
    with open(path, "r", encoding="utf-8") as f:
        return [line.rstrip("\n") for line in f]


def write_lines(path: Union[str, Path], lines: List[str], encoding: str = "utf-8") -> None:
    """Write a list of strings to a file, one line per entry.

    Args:
        path: Path to the file to write.
        lines: The lines to write.
        encoding: Text encoding to use (default: "utf-8").

    Raises:
        TypeError: If lines is not a list of strings.
        OSError: If there is an issue writing to the file.  # audit-ignore: OSError
    """
    if not isinstance(lines, list) or not all(isinstance(line, str) for line in lines):
        raise TypeError("lines must be a list of strings")

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding=encoding) as f:
        for line in lines:
            f.write(line)
            f.write("\n")


def append_text(path: Union[str, Path], text: str, encoding: str = "utf-8") -> None:
    """Append text to the end of a file, creating it if needed.

    Args:
        path: Path to the file to append to.
        text: The text to append.
        encoding: Text encoding to use (default: "utf-8").

    Raises:
        TypeError: If text is not a string.
        OSError: If there is an issue writing to the file.  # audit-ignore: OSError
    """
    if not isinstance(text, str):
        raise TypeError("text must be a string")

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding=encoding) as f:
        f.write(text)


def append_bytes(path: Union[str, Path], data: bytes) -> None:
    """Append raw bytes to the end of a file, creating it if needed.

    This is the binary counterpart of :func:`append_text`: the given *data* is
    appended to the file in binary mode, and parent directories are created as
    needed. The file is created if it does not already exist.

    Args:
        path: Path to the file to append to.
        data: The bytes to append.

    Raises:
        TypeError: If *path* is not a string or path-like object, or *data*
            is not bytes.
        OSError: If there is an issue writing to the file.  # audit-ignore: OSError

    Examples:
        >>> import tempfile, os
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     p = os.path.join(tmp, "data.bin")
        ...     with open(p, "wb") as f:
        ...         _ = f.write(b"first\\n")
        ...     append_bytes(p, b"second\\n")
        ...     read_bytes(p)
        b'first\\nsecond\\n'
    """
    if not isinstance(path, (str, Path)):
        raise TypeError("path must be a string or path-like object")
    if not isinstance(data, (bytes, bytearray)):
        raise TypeError("data must be bytes")

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "ab") as f:
        f.write(data)


def atomic_write_text(path: Union[str, Path], content: str, encoding: str = "utf-8") -> None:
    """Write text to a file atomically via a temp file and os.replace.

    The content is first written to a temporary file in the same directory,
    then atomically moved into place so readers never see a partial write.

    Args:
        path: Path to the file to write.
        content: The text content to write.
        encoding: Text encoding to use (default: "utf-8").

    Raises:
        TypeError: If content is not a string.
        OSError: If there is an issue writing or replacing the file.  # audit-ignore: OSError
    """
    if not isinstance(content, str):
        raise TypeError("content must be a string")

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=str(path.parent), prefix=path.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding=encoding) as f:
            f.write(content)
        os.replace(tmp_name, path)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def stream_copy(src: Union[str, Path], dst: Union[str, Path], chunk_size: int = 65536) -> int:
    """Copy the contents of src to dst in chunks, returning bytes copied.

    Args:
        src: Path to the source file.
        dst: Path to the destination file.
        chunk_size: Number of bytes to read per chunk (default: 65536). Must be
            a positive integer; a non-positive value would make the read loop
            exit immediately and copy nothing.

    Returns:
        The total number of bytes copied.

    Raises:
        TypeError: If *chunk_size* is not an int.
        ValueError: If *chunk_size* is not positive.
        FileNotFoundError: If the source file does not exist.  # audit-ignore: FileNotFoundError
        OSError: If there is an issue reading or writing the files.  # audit-ignore: OSError
    """
    if isinstance(chunk_size, bool) or not isinstance(chunk_size, int):
        raise TypeError("chunk_size must be an int")
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")
    src = Path(src)
    dst = Path(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    total = 0
    with open(src, "rb") as fin, open(dst, "wb") as fout:
        while True:
            chunk = fin.read(chunk_size)
            if not chunk:
                break
            fout.write(chunk)
            total += len(chunk)
    return total


def count_lines(path: Union[str, Path]) -> int:
    """Return the number of lines in a file.

    Args:
        path: Path to the file to count.

    Returns:
        The number of lines in the file.

    Raises:
        FileNotFoundError: If the file does not exist.  # audit-ignore: FileNotFoundError
    """
    with open(path, "r", encoding="utf-8") as f:
        return sum(1 for _ in f)


def iter_lines(path: Union[str, Path]) -> Iterator[str]:
    """Yield lines from a file one at a time without loading it into memory.

    Args:
        path: Path to the file to iterate over.

    Yields:
        Each line of the file with its trailing newline removed.

    Raises:
        FileNotFoundError: If the file does not exist.  # audit-ignore: FileNotFoundError
    """
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            yield line.rstrip("\n")


def has_lines(path: Union[str, Path]) -> bool:
    """Return ``True`` when a file contains at least one line.

    This is the boolean companion to :func:`count_lines`; it returns ``True``
    when the file has one or more lines and ``False`` for an empty file,
    reusing :func:`count_lines` for consistency.

    Args:
        path: Path to the file to inspect.

    Returns:
        ``True`` when the file contains at least one line, ``False`` when it
        is empty.

    Raises:
        TypeError: If *path* is not a string or path-like object.
        FileNotFoundError: If the file does not exist.  # audit-ignore: FileNotFoundError

    Examples:
        >>> import tempfile, os
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     p = os.path.join(tmp, "lines.txt")
        ...     e = os.path.join(tmp, "empty.txt")
        ...     with open(p, "w") as f:
        ...         _ = f.write("hello\\nworld\\n")
        ...     with open(e, "w") as f:
        ...         _ = f.write("")
        ...     nonempty = has_lines(p)
        ...     empty = has_lines(e)
        >>> nonempty
        True
        >>> empty
        False
    """
    if not isinstance(path, (str, Path)):
        raise TypeError("path must be a string or path-like object")
    return count_lines(path) > 0


def read_bytes(path: Union[str, Path]) -> bytes:
    """Read the entire contents of a file as raw bytes.

    Args:
        path: Path to the file to read.

    Returns:
        The file contents as a :class:`bytes` object.

    Raises:
        TypeError: If *path* is not a string or path-like object.
        FileNotFoundError: If the file does not exist.  # audit-ignore: FileNotFoundError
        OSError: If there is an issue reading the file.  # audit-ignore: OSError

    Examples:
        >>> import tempfile, os
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     p = os.path.join(tmp, "data.bin")
        ...     with open(p, "wb") as f:
        ...         _ = f.write(b"binary data")
        ...     read_bytes(p)
        b'binary data'
    """
    if not isinstance(path, (str, Path)):
        raise TypeError("path must be a string or path-like object")
    with open(path, "rb") as f:
        return f.read()


def read_text(path: Union[str, Path], encoding: str = "utf-8") -> str:
    """Read the entire contents of a file as text.

    Args:
        path: Path to the file to read.
        encoding: Text encoding to use (default: "utf-8").

    Returns:
        The file contents as a :class:`str`.

    Raises:
        TypeError: If *path* is not a string or path-like object.
        FileNotFoundError: If the file does not exist.  # audit-ignore: FileNotFoundError
        OSError: If there is an issue reading the file.  # audit-ignore: OSError

    Examples:
        >>> import tempfile, os
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     p = os.path.join(tmp, "data.txt")
        ...     with open(p, "w") as f:
        ...         _ = f.write("text data")
        ...     read_text(p)
        'text data'
    """
    if not isinstance(path, (str, Path)):
        raise TypeError("path must be a string or path-like object")
    with open(path, "r", encoding=encoding) as f:
        return f.read()


def write_bytes(path: Union[str, Path], data: bytes) -> None:
    """Write raw bytes to a file, creating parent directories as needed.

    Args:
        path: Path to the file to write.
        data: The bytes to write.

    Raises:
        TypeError: If *path* is not a string or path-like object, or *data*
            is not bytes.
        OSError: If there is an issue writing to the file.  # audit-ignore: OSError

    Examples:
        >>> import tempfile, os
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     p = os.path.join(tmp, "data.bin")
        ...     write_bytes(p, b"binary data")
        ...     read_bytes(p)
        b'binary data'
    """
    if not isinstance(path, (str, Path)):
        raise TypeError("path must be a string or path-like object")
    if not isinstance(data, (bytes, bytearray)):
        raise TypeError("data must be bytes")

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)


def write_text(path: Union[str, Path], content: str, encoding: str = "utf-8") -> None:
    """Write text to a file, creating parent directories as needed.

    Args:
        path: Path to the file to write.
        content: The text content to write.
        encoding: Text encoding to use (default: "utf-8").

    Raises:
        TypeError: If *path* is not a string or path-like object, or *content*
            is not a string.
        OSError: If there is an issue writing to the file.  # audit-ignore: OSError

    Examples:
        >>> import tempfile, os
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     p = os.path.join(tmp, "data.txt")
        ...     write_text(p, "text data")
        ...     read_text(p)
        'text data'
    """
    if not isinstance(path, (str, Path)):
        raise TypeError("path must be a string or path-like object")
    if not isinstance(content, str):
        raise TypeError("content must be a string")

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding=encoding) as f:
        f.write(content)


__all__ = [
    "read_lines",
    "write_lines",
    "append_text",
    "append_bytes",
    "atomic_write_text",
    "stream_copy",
    "count_lines",
    "has_lines",
    "iter_lines",
    "read_bytes",
    "read_text",
    "write_bytes",
    "write_text",
]
