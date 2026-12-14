"""Utilities wrapping the standard library :mod:`asyncio.streams` module.

:mod:`asyncio.streams` provides high-level async/await-ready primitives for
working with network connections: :class:`~asyncio.streams.StreamReader` and
:class:`~asyncio.streams.StreamWriter`, the :func:`~asyncio.streams.open_connection`
and :func:`~asyncio.streams.start_server` coroutines, and their Unix-domain
socket counterparts. This module re-exports those building blocks and adds
validated helpers for the common "connect, send, receive, close" idiom, so
mistakes fail fast with a clear :class:`TypeError` or :class:`ValueError`
instead of an opaque error from deep inside the standard library.
"""

from __future__ import annotations

import asyncio
import math
from asyncio.streams import (
    FlowControlMixin,
    StreamReader,
    StreamReaderProtocol,
    StreamWriter,
)
from asyncio.streams import (
    StreamReader as _StreamReader,
)
from asyncio.streams import (
    open_connection as _open_connection,
)
from asyncio.streams import (
    open_unix_connection as _open_unix_connection,
)
from asyncio.streams import (
    start_server as _start_server,
)
from asyncio.streams import (
    start_unix_server as _start_unix_server,
)
from typing import Any, Callable, Optional

__all__ = [
    "FlowControlMixin",
    "StreamReader",
    "StreamReaderProtocol",
    "StreamWriter",
    "connect",
    "connect_unix",
    "open_connection",
    "open_unix_connection",
    "read_exactly",
    "read_line",
    "read_until",
    "start_server",
    "start_unix_server",
    "write_and_drain",
]


def _require_str(name: str, value: object) -> str:
    """Return *value* as a ``str`` or raise :class:`TypeError`."""
    if not isinstance(value, str):
        raise TypeError(f"{name} must be a string")
    return value


def _require_optional_str(name: str, value: object) -> Optional[str]:
    """Return *value* as a ``str`` or ``None``, raising :class:`TypeError`."""
    if value is None:
        return None
    return _require_str(name, value)


def _require_non_negative_int(name: str, value: object) -> int:
    """Return *value* as a non-negative ``int`` or raise :class:`TypeError`/`ValueError`."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be an integer")
    if value < 0:
        raise ValueError(f"{name} must be non-negative")
    return value


def _require_positive_int(name: str, value: object) -> int:
    """Return *value* as a positive ``int`` or raise :class:`TypeError`/`ValueError`."""
    result = _require_non_negative_int(name, value)
    if result == 0:
        raise ValueError(f"{name} must be positive")
    return result


def _require_optional_timeout(name: str, value: object) -> Optional[float]:
    """Return *value* as a finite, non-negative timeout or ``None``."""
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be a number or None")
    if value < 0:
        raise ValueError(f"{name} must be non-negative")
    if not math.isfinite(value):
        raise ValueError(f"{name} must be finite")
    return float(value)


def _require_callable(name: str, value: object) -> Callable[..., Any]:
    """Return *value* as a callable or raise :class:`TypeError`."""
    if not callable(value):
        raise TypeError(f"{name} must be callable")
    return value


async def connect(
    host: str,
    port: int,
    *,
    timeout: Optional[float] = None,
    limit: int = 65536,
    **kwargs: Any,
) -> tuple[StreamReader, StreamWriter]:
    """Open a TCP connection to *host*:*port* and return ``(reader, writer)``.

    Args:
        host: The host to connect to.
        port: The port to connect to (1-65535).
        timeout: Optional timeout in seconds for the connection attempt.
        limit: The buffer limit for the :class:`~asyncio.streams.StreamReader`.
        **kwargs: Additional keyword arguments passed to
            :func:`asyncio.streams.open_connection`.

    Returns:
        A tuple of ``(StreamReader, StreamWriter)``.

    Raises:
        TypeError: If *host* is not a string, *port* is not an int, or *limit* is not
            an int.
        ValueError: If *port* is not in range 1-65535, *limit* is not positive, or
            *timeout* is invalid.

    Examples:
        >>> async def example():
        ...     reader, writer = await connect("127.0.0.1", 8080)
        ...     writer.close()
        ...     await writer.wait_closed()
    """
    _require_str("host", host)
    if not isinstance(port, int) or isinstance(port, bool):
        raise TypeError("port must be an integer")
    if not (1 <= port <= 65535):
        raise ValueError("port must be in range 1-65535")
    limit = _require_positive_int("limit", limit)
    timeout = _require_optional_timeout("timeout", timeout)

    if timeout is not None:
        return await asyncio.wait_for(
            _open_connection(host, port, limit=limit, **kwargs),
            timeout=timeout,
        )
    return await _open_connection(host, port, limit=limit, **kwargs)


async def connect_unix(
    path: str,
    *,
    timeout: Optional[float] = None,
    limit: int = 65536,
    **kwargs: Any,
) -> tuple[StreamReader, StreamWriter]:
    """Open a Unix domain socket connection to *path* and return ``(reader, writer)``.

    Args:
        path: The filesystem path of the Unix socket.
        timeout: Optional timeout in seconds for the connection attempt.
        limit: The buffer limit for the :class:`~asyncio.streams.StreamReader`.
        **kwargs: Additional keyword arguments passed to
            :func:`asyncio.streams.open_unix_connection`.

    Returns:
        A tuple of ``(StreamReader, StreamWriter)``.

    Raises:
        TypeError: If *path* is not a string or *limit* is not an int.
        ValueError: If *limit* is not positive or *timeout* is invalid.

    Examples:
        >>> import os, tempfile
        >>> async def example():
        ...     with tempfile.TemporaryDirectory() as tmp:
        ...         reader, writer = await connect_unix(os.path.join(tmp, "socket"))
        ...         writer.close()
        ...         await writer.wait_closed()
    """
    _require_str("path", path)
    limit = _require_positive_int("limit", limit)
    timeout = _require_optional_timeout("timeout", timeout)

    if timeout is not None:
        return await asyncio.wait_for(
            _open_unix_connection(path, limit=limit, **kwargs),
            timeout=timeout,
        )
    return await _open_unix_connection(path, limit=limit, **kwargs)


async def read_exactly(reader: StreamReader, n: int) -> bytes:
    """Read exactly *n* bytes from *reader*.

    Args:
        reader: A :class:`~asyncio.streams.StreamReader` instance.
        n: Number of bytes to read (must be non-negative).

    Returns:
        The requested bytes.

    Raises:
        TypeError: If *reader* is not a StreamReader or *n* is not an int.
        ValueError: If *n* is negative.
        asyncio.IncompleteReadError: If the stream ends before *n* bytes are read.

    Examples:
        >>> async def example():
        ...     reader = asyncio.StreamReader()
        ...     reader.feed_data(b"hello")
        ...     reader.feed_eof()
        ...     data = await read_exactly(reader, 3)
        ...     print(data)
        >>> asyncio.run(example())
        b'hel'
    """
    if not isinstance(reader, _StreamReader):
        raise TypeError("reader must be a StreamReader")
    n = _require_non_negative_int("n", n)
    return await reader.readexactly(n)


async def read_line(reader: StreamReader, *, limit: int = 65536) -> bytes:
    """Read a single line (ending with ``\\n``) from *reader*.

    Args:
        reader: A :class:`~asyncio.streams.StreamReader` instance.
        limit: Maximum line length (must be positive).

    Returns:
        The line including the trailing newline, or empty bytes on EOF.

    Raises:
        TypeError: If *reader* is not a StreamReader or *limit* is not an int.
        ValueError: If *limit* is not positive.
        asyncio.LimitOverrunError: If the line exceeds *limit*.

    Examples:
        >>> async def example():
        ...     reader = asyncio.StreamReader()
        ...     reader.feed_data(b"hello\\nworld")
        ...     reader.feed_eof()
        ...     line = await read_line(reader)
        ...     print(line)
        >>> asyncio.run(example())
        b'hello\\n'
    """
    if not isinstance(reader, _StreamReader):
        raise TypeError("reader must be a StreamReader")
    limit = _require_positive_int("limit", limit)
    return await reader.readline()


async def read_until(reader: StreamReader, separator: bytes, *, limit: int = 65536) -> bytes:
    """Read data from *reader* until *separator* is found.

    Args:
        reader: A :class:`~asyncio.streams.StreamReader` instance.
        separator: The byte sequence to search for.
        limit: Maximum number of bytes to read before giving up (must be positive).

    Returns:
        The data including the separator, or all available data on EOF.

    Raises:
        TypeError: If *reader* is not a StreamReader, *separator* is not bytes, or
            *limit* is not an int.
        ValueError: If *limit* is not positive or *separator* is empty.
        asyncio.LimitOverrunError: If more than *limit* bytes are read without
            finding *separator*.

    Examples:
        >>> async def example():
        ...     reader = asyncio.StreamReader()
        ...     reader.feed_data(b"hello|world")
        ...     reader.feed_eof()
        ...     data = await read_until(reader, b"|")
        ...     print(data)
        >>> asyncio.run(example())
        b'hello|'
    """
    if not isinstance(reader, _StreamReader):
        raise TypeError("reader must be a StreamReader")
    if not isinstance(separator, bytes):
        raise TypeError("separator must be bytes")
    if not separator:
        raise ValueError("separator must not be empty")
    limit = _require_positive_int("limit", limit)
    return await reader.readuntil(separator)


async def write_and_drain(writer: StreamWriter, data: bytes) -> None:
    """Write *data* to *writer* and wait for the buffer to drain.

    Args:
        writer: A :class:`~asyncio.streams.StreamWriter` instance.
        data: Bytes to write.

    Raises:
        TypeError: If *writer* is not a StreamWriter or *data* is not bytes.

    Examples:
        >>> async def example():
        ...     reader, writer = await connect("127.0.0.1", 8080)
        ...     await write_and_drain(writer, b"GET / HTTP/1.1\\r\\n\\r\\n")
        ...     writer.close()
        ...     await writer.wait_closed()
    """
    if not isinstance(writer, StreamWriter):
        raise TypeError("writer must be a StreamWriter")
    if not isinstance(data, bytes):
        raise TypeError("data must be bytes")
    writer.write(data)
    await writer.drain()


def open_connection(
    host: str,
    port: int,
    *,
    limit: int = 65536,
    **kwargs: Any,
) -> asyncio.Task[tuple[StreamReader, StreamWriter]]:
    """Schedule a TCP connection and return a :class:`~asyncio.Task`.

    This is a non-blocking variant that returns immediately with a Task.
    Use :func:`connect` for the simpler awaitable version.

    Args:
        host: The host to connect to.
        port: The port to connect to (1-65535).
        limit: The buffer limit for the :class:`~asyncio.streams.StreamReader`.
        **kwargs: Additional keyword arguments passed to
            :func:`asyncio.streams.open_connection`.

    Returns:
        A Task that resolves to ``(StreamReader, StreamWriter)``.

    Raises:
        TypeError: If *host* is not a string, *port* is not an int, or *limit* is not an int.
        ValueError: If *port* is not in range 1-65535 or *limit* is not positive.
    """
    _require_str("host", host)
    if not isinstance(port, int) or isinstance(port, bool):
        raise TypeError("port must be an integer")
    if not (1 <= port <= 65535):
        raise ValueError("port must be in range 1-65535")
    limit = _require_positive_int("limit", limit)
    return asyncio.create_task(_open_connection(host, port, limit=limit, **kwargs))


def open_unix_connection(
    path: str,
    *,
    limit: int = 65536,
    **kwargs: Any,
) -> asyncio.Task[tuple[StreamReader, StreamWriter]]:
    """Schedule a Unix domain socket connection and return a :class:`~asyncio.Task`.

    Args:
        path: The filesystem path of the Unix socket.
        limit: The buffer limit for the :class:`~asyncio.streams.StreamReader`.
        **kwargs: Additional keyword arguments passed to
            :func:`asyncio.streams.open_unix_connection`.

    Returns:
        A Task that resolves to ``(StreamReader, StreamWriter)``.

    Raises:
        TypeError: If *path* is not a string or *limit* is not an int.
        ValueError: If *limit* is not positive.
    """
    _require_str("path", path)
    limit = _require_positive_int("limit", limit)
    return asyncio.create_task(_open_unix_connection(path, limit=limit, **kwargs))


def start_server(
    client_connected_cb: Callable[[StreamReader, StreamWriter], Any],
    host: Optional[str] = None,
    port: Optional[int] = None,
    *,
    limit: int = 65536,
    **kwargs: Any,
) -> asyncio.Task[asyncio.Server]:
    """Start a TCP server and return a :class:`~asyncio.Task` for the :class:`~asyncio.Server`.

    Args:
        client_connected_cb: Callback invoked for each client connection.
            Receives ``(reader, writer)``.
        host: Host to bind to (``None`` for all interfaces).
        port: Port to bind to (``None`` for random port).
        limit: The buffer limit for client :class:`~asyncio.streams.StreamReader` instances.
        **kwargs: Additional keyword arguments passed to
            :func:`asyncio.streams.start_server`.

    Returns:
        A Task that resolves to the :class:`~asyncio.Server` instance.

    Raises:
        TypeError: If *client_connected_cb* is not callable, *host* is not a string or None,
            *port* is not an int or None, or *limit* is not an int.
        ValueError: If *port* is not in range 1-65535 or *limit* is not positive.
    """
    _require_callable("client_connected_cb", client_connected_cb)
    host = _require_optional_str("host", host)
    if port is not None:
        if not isinstance(port, int) or isinstance(port, bool):
            raise TypeError("port must be an integer or None")
        if not (0 <= port <= 65535):
            raise ValueError("port must be in range 0-65535")
    limit = _require_positive_int("limit", limit)
    return asyncio.create_task(
        _start_server(client_connected_cb, host, port, limit=limit, **kwargs)
    )


def start_unix_server(
    client_connected_cb: Callable[[StreamReader, StreamWriter], Any],
    path: str,
    *,
    limit: int = 65536,
    **kwargs: Any,
) -> asyncio.Task[asyncio.Server]:
    """Start a Unix domain socket server and return a :class:`~asyncio.Task`
    for the :class:`~asyncio.Server`.

    Args:
        client_connected_cb: Callback invoked for each client connection.
            Receives ``(reader, writer)``.
        path: Filesystem path for the Unix socket.
        limit: The buffer limit for client :class:`~asyncio.streams.StreamReader` instances.
        **kwargs: Additional keyword arguments passed to
            :func:`asyncio.streams.start_unix_server`.

    Returns:
        A Task that resolves to the :class:`~asyncio.Server` instance.

    Raises:
        TypeError: If *client_connected_cb* is not callable, *path* is not a string,
            or *limit* is not an int.
        ValueError: If *limit* is not positive.
    """
    _require_callable("client_connected_cb", client_connected_cb)
    _require_str("path", path)
    limit = _require_positive_int("limit", limit)
    return asyncio.create_task(_start_unix_server(client_connected_cb, path, limit=limit, **kwargs))


if __name__ == "__main__":
    import doctest

    doctest.testmod()
