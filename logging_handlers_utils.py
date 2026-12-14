"""Utilities wrapping the standard library :mod:`logging.handlers` module.

:mod:`logging.handlers` builds on :mod:`logging` with the handlers that real
applications need: rotating files, timed rotation, watched files, in-memory
buffering, and the network/syslog/smtp handlers. This module re-exports those
handler classes and adds a small set of validated factory helpers so the common
"build a handler with sane arguments" idioms fail fast with a clear
:class:`TypeError` or :class:`ValueError` instead of an opaque error from deep
inside the standard library.
"""

from __future__ import annotations

import logging
from logging.handlers import (
    BaseRotatingHandler,
    BufferingHandler,
    DatagramHandler,
    HTTPHandler,
    MemoryHandler,
    QueueHandler,
    QueueListener,
    RotatingFileHandler,
    SMTPHandler,
    SocketHandler,
    SysLogHandler,
    TimedRotatingFileHandler,
    WatchedFileHandler,
)
from typing import Any, Optional

__all__ = [
    "BaseRotatingHandler",
    "BufferingHandler",
    "DatagramHandler",
    "HTTPHandler",
    "MemoryHandler",
    "QueueHandler",
    "QueueListener",
    "RotatingFileHandler",
    "SMTPHandler",
    "SocketHandler",
    "SysLogHandler",
    "TimedRotatingFileHandler",
    "WatchedFileHandler",
    "make_memory_handler",
    "make_queue_handler",
    "make_rotating_file_handler",
    "make_timed_rotating_handler",
    "make_watched_file_handler",
    "set_handler_level",
]

#: The ``when`` values :class:`TimedRotatingFileHandler` understands.
_VALID_WHEN = frozenset(
    {"S", "M", "H", "D", "MIDNIGHT", "W0", "W1", "W2", "W3", "W4", "W5", "W6"}
)


def _require_int(name: str, value: object, minimum: Optional[int] = None) -> int:
    """Return *value* as an ``int``, rejecting ``bool`` and out-of-range values.

    Args:
        name: The argument name used in the error message.
        value: The candidate value.
        minimum: When given, the smallest accepted value (inclusive).

    Returns:
        int: The validated value.

    Raises:
        TypeError: If *value* is not an integer (a ``bool`` is rejected).
        ValueError: If *value* is below *minimum*.
    """
    if not isinstance(value, int) or isinstance(value, bool):
        raise TypeError(f"{name} must be an integer")
    if minimum is not None and value < minimum:
        raise ValueError(f"{name} must be >= {minimum}")
    return value


def _require_str(name: str, value: object) -> str:
    """Return *value* as a ``str`` or raise :class:`TypeError`."""
    if not isinstance(value, str):
        raise TypeError(f"{name} must be a string")
    return value


def make_rotating_file_handler(
    filename: str,
    *,
    max_bytes: int = 0,
    backup_count: int = 0,
    encoding: Optional[str] = None,
    delay: bool = False,
) -> RotatingFileHandler:
    """Create a :class:`RotatingFileHandler` with validated arguments.

    Args:
        filename: The path of the log file.
        max_bytes: The size at which the file rolls over. ``0`` disables
            size-based rollover.
        backup_count: The number of backup files to keep.
        encoding: Optional text encoding.
        delay: When ``True``, the file is opened lazily on first emit.

    Returns:
        RotatingFileHandler: The configured handler.

    Raises:
        TypeError: If *filename* is not a string, *max_bytes* / *backup_count*
            are not integers, or *delay* is not a bool.
        ValueError: If *max_bytes* or *backup_count* is negative.

    Examples:
        >>> import tempfile, os
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     path = os.path.join(tmp, "rot.log")
        ...     handler = make_rotating_file_handler(path, max_bytes=1024, backup_count=3)
        ...     handler.close()
        ...     (handler.maxBytes, handler.backupCount)
        (1024, 3)
        >>> make_rotating_file_handler("rot.log", max_bytes=-1)
        Traceback (most recent call last):
            ...
        ValueError: max_bytes must be >= 0
    """
    _require_str("filename", filename)
    _require_int("max_bytes", max_bytes, minimum=0)
    _require_int("backup_count", backup_count, minimum=0)
    if not isinstance(delay, bool):
        raise TypeError("delay must be a bool")
    return RotatingFileHandler(
        filename,
        maxBytes=max_bytes,
        backupCount=backup_count,
        encoding=encoding,
        delay=delay,
    )


def make_timed_rotating_handler(
    filename: str,
    *,
    when: str = "h",
    interval: int = 1,
    backup_count: int = 0,
    encoding: Optional[str] = None,
    delay: bool = False,
) -> TimedRotatingFileHandler:
    """Create a :class:`TimedRotatingFileHandler` with validated arguments.

    Args:
        filename: The path of the log file.
        when: The rollover unit; one of ``S``/``M``/``H``/``D``/``MIDNIGHT`` or
            ``W0``..``W6``.
        interval: How many *when* units between rollovers.
        backup_count: The number of backup files to keep.
        encoding: Optional text encoding.
        delay: When ``True``, the file is opened lazily on first emit.

    Returns:
        TimedRotatingFileHandler: The configured handler.

    Raises:
        TypeError: If the string arguments are not strings, the integer
            arguments are not integers, or *delay* is not a bool.
        ValueError: If *when* is not a known unit, or *interval* /
            *backup_count* is negative.

    Examples:
        >>> import tempfile, os
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     path = os.path.join(tmp, "timed.log")
        ...     handler = make_timed_rotating_handler(path, when="D", interval=2)
        ...     handler.close()
        ...     (handler.when, handler.interval)
        ('D', 172800)
        >>> try:
        ...     make_timed_rotating_handler("timed.log", when="fortnight")
        ... except ValueError:
        ...     print("raised")
        raised
    """
    _require_str("filename", filename)
    _require_str("when", when)
    _require_int("interval", interval, minimum=0)
    _require_int("backup_count", backup_count, minimum=0)
    if not isinstance(delay, bool):
        raise TypeError("delay must be a bool")
    if when not in _VALID_WHEN:
        raise ValueError(f"when must be one of {sorted(_VALID_WHEN)}")
    return TimedRotatingFileHandler(
        filename,
        when=when,
        interval=interval,
        backupCount=backup_count,
        encoding=encoding,
        delay=delay,
    )


def make_watched_file_handler(
    filename: str,
    *,
    encoding: Optional[str] = None,
    delay: bool = False,
) -> WatchedFileHandler:
    """Create a :class:`WatchedFileHandler` with validated arguments.

    Args:
        filename: The path of the log file.
        encoding: Optional text encoding.
        delay: When ``True``, the file is opened lazily on first emit.

    Returns:
        WatchedFileHandler: The configured handler.

    Raises:
        TypeError: If *filename* is not a string or *delay* is not a bool.

    Examples:
        >>> import tempfile, os
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     path = os.path.join(tmp, "watched.log")
        ...     handler = make_watched_file_handler(path)
        ...     ok = isinstance(handler, WatchedFileHandler)
        ...     handler.close()
        ...     ok
        True
    """
    _require_str("filename", filename)
    if not isinstance(delay, bool):
        raise TypeError("delay must be a bool")
    return WatchedFileHandler(filename, encoding=encoding, delay=delay)


def make_memory_handler(
    capacity: int,
    *,
    flush_level: int = logging.ERROR,
    target: Optional[logging.Handler] = None,
) -> MemoryHandler:
    """Create a :class:`MemoryHandler` with validated arguments.

    Args:
        capacity: The number of records to buffer before flushing.
        flush_level: The level at which the buffer is flushed immediately.
        target: The handler records are forwarded to on flush. ``None`` means
            the records are discarded on flush.

    Returns:
        MemoryHandler: The configured handler.

    Raises:
        TypeError: If *capacity* or *flush_level* is not an integer, or *target*
            is neither a handler nor ``None``.
        ValueError: If *capacity* is not positive.

    Examples:
        >>> handler = make_memory_handler(10)
        >>> handler.capacity
        10
        >>> handler = make_memory_handler(5, target=make_memory_handler(1))
        >>> isinstance(handler.target, MemoryHandler)
        True
        >>> make_memory_handler(0)
        Traceback (most recent call last):
            ...
        ValueError: capacity must be >= 1
    """
    _require_int("capacity", capacity, minimum=1)
    _require_int("flush_level", flush_level)
    if target is not None and not isinstance(target, logging.Handler):
        raise TypeError("target must be a logging.Handler or None")
    return MemoryHandler(capacity, flushLevel=flush_level, target=target)


def make_queue_handler(queue: Any) -> QueueHandler:
    """Create a :class:`QueueHandler` that enqueues records onto *queue*.

    Args:
        queue: A queue-like object with a ``put_nowait`` method (for example a
            :class:`queue.Queue`).

    Returns:
        QueueHandler: The configured handler.

    Raises:
        TypeError: If *queue* has no callable ``put_nowait`` method.

    Examples:
        >>> import queue
        >>> handler = make_queue_handler(queue.Queue())
        >>> isinstance(handler, QueueHandler)
        True
        >>> make_queue_handler(object())
        Traceback (most recent call last):
            ...
        TypeError: queue must have a callable put_nowait method
    """
    put_nowait = getattr(queue, "put_nowait", None)
    if not callable(put_nowait):
        raise TypeError("queue must have a callable put_nowait method")
    return QueueHandler(queue)


def set_handler_level(handler: logging.Handler, level: int) -> logging.Handler:
    """Set *handler*'s level and return it, validating both arguments.

    Args:
        handler: The handler to configure.
        level: The numeric logging level (for example ``logging.INFO``).

    Returns:
        logging.Handler: The same *handler*, for convenient chaining.

    Raises:
        TypeError: If *handler* is not a :class:`logging.Handler` or *level* is
            not an integer.

    Examples:
        >>> import logging
        >>> handler = make_memory_handler(10)
        >>> set_handler_level(handler, logging.WARNING) is handler
        True
        >>> handler.level
        30
    """
    if not isinstance(handler, logging.Handler):
        raise TypeError("handler must be a logging.Handler")
    _require_int("level", level)
    handler.setLevel(level)
    return handler
