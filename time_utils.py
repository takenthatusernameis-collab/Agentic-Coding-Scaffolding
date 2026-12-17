"""Time utility functions for working with timestamps and durations."""

from __future__ import annotations

import math
import time
from datetime import datetime, timezone
from typing import Any, Literal, Optional, cast

__all__ = [
    "now_epoch",
    "now_iso",
    "epoch_to_iso",
    "iso_to_epoch",
    "gmtime",
    "localtime",
    "asctime",
    "ctime",
    "strftime",
    "strptime",
    "format_duration",
    "parse_duration",
    "monotonic",
    "perf_counter",
    "time_ns",
    "perf_counter_ns",
    "monotonic_ns",
    "process_time",
    "process_time_ns",
    "thread_time",
    "thread_time_ns",
    "clock_gettime",
    "clock_gettime_ns",
    "clock_getres",
    "get_clock_info",
    "tzset",
    "mktime",
    "sleep",
]


_CLOCK_NAMES = Literal[
    "monotonic",
    "perf_counter",
    "process_time",
    "time",
    "thread_time",
]


def now_epoch() -> int:
    """Return the current Unix timestamp in seconds."""
    return int(time.time())


def now_iso() -> str:
    """Return the current UTC time as an ISO 8601 string."""
    return datetime.now(timezone.utc).isoformat()


def epoch_to_iso(timestamp: int) -> str:
    """Convert a Unix timestamp to an ISO 8601 UTC string."""
    return datetime.fromtimestamp(timestamp, tz=timezone.utc).isoformat()


def iso_to_epoch(value: str) -> Optional[int]:
    """Parse an ISO 8601 string into a Unix timestamp."""
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return int(dt.timestamp())


def gmtime(timestamp: float) -> time.struct_time:
    """Convert a POSIX timestamp to a UTC ``struct_time``.

    This mirrors :func:`time.gmtime`. The result is a :class:`time.struct_time`
    whose fields (``tm_year``, ``tm_mon``, ``tm_mday``, ...) represent the
    corresponding UTC calendar date and time.

    Args:
        timestamp: POSIX timestamp in seconds.

    Returns:
        The UTC time as a :class:`time.struct_time`.

    Raises:
        TypeError: If *timestamp* is not a real number.
        ValueError: If *timestamp* is not finite (NaN or infinite).

    Examples:
        >>> gmtime(0).tm_year
        1970
        >>> gmtime(0).tm_mon
        1
        >>> gmtime(0).tm_mday
        1
    """
    if isinstance(timestamp, bool) or not isinstance(timestamp, (int, float)):
        raise TypeError("timestamp must be a real number")
    if not math.isfinite(timestamp):
        raise ValueError("timestamp must be finite")
    return time.gmtime(timestamp)


def localtime(timestamp: float) -> time.struct_time:
    """Convert a POSIX timestamp to a local ``struct_time``.

    This mirrors :func:`time.localtime`. The result is a :class:`time.struct_time`
    whose fields (``tm_year``, ``tm_mon``, ``tm_mday``, ...) represent the
    corresponding local calendar date and time.

    Args:
        timestamp: POSIX timestamp in seconds.

    Returns:
        The local time as a :class:`time.struct_time`.

    Raises:
        TypeError: If *timestamp* is not a real number.
        ValueError: If *timestamp* is not finite (NaN or infinite).

    Examples:
        >>> localtime(0).tm_year in (1969, 1970)
        True
    """
    if isinstance(timestamp, bool) or not isinstance(timestamp, (int, float)):
        raise TypeError("timestamp must be a real number")
    if not math.isfinite(timestamp):
        raise ValueError("timestamp must be finite")
    return time.localtime(timestamp)


def asctime(t: Optional[time.struct_time] = None) -> str:
    """Convert a time tuple to a readable string.

    This mirrors :func:`time.asctime`.

    Args:
        t: Optional :class:`time.struct_time`. When omitted the current
            local time is used.

    Returns:
        A human-readable time string.

    Raises:
        TypeError: If *t* is not a :class:`time.struct_time` or ``None``.

    Examples:
        >>> asctime(time.struct_time((2020, 1, 1, 0, 0, 0, 2, 1, -1)))
        'Wed Jan  1 00:00:00 2020'
    """
    if t is None:
        return time.asctime()
    if not isinstance(t, time.struct_time):
        raise TypeError("t must be a struct_time or None")
    return time.asctime(t)


def ctime(seconds: Optional[float] = None) -> str:
    """Convert a POSIX timestamp to a readable string.

    This mirrors :func:`time.ctime`.

    Args:
        seconds: Optional POSIX timestamp. When omitted the current time
            is used.

    Returns:
        A human-readable time string.

    Raises:
        TypeError: If *seconds* is not a number or ``None``.

    Examples:
        >>> ctime(0)
        'Thu Jan  1 00:00:00 1970'
    """
    if seconds is None:
        return time.ctime()
    if isinstance(seconds, bool) or not isinstance(seconds, (int, float)):
        raise TypeError("seconds must be a number or None")
    return time.ctime(seconds)


def strftime(format: str, t: Optional[time.struct_time] = None) -> str:
    """Format a time value according to *format*.

    This mirrors :func:`time.strftime`.

    Args:
        format: A format string accepted by :func:`time.strftime`.
        t: Optional :class:`time.struct_time`. When omitted the current
            local time is used.

    Returns:
        The formatted time string.

    Raises:
        TypeError: If *format* is not a ``str``.

    Examples:
        >>> strftime("%Y", time.struct_time((2020, 1, 1, 0, 0, 0, 0, 0, 0)))
        '2020'
    """
    if not isinstance(format, str):
        raise TypeError("format must be a str")
    if t is None:
        return time.strftime(format)
    return time.strftime(format, t)


def strptime(string: str, format: str) -> time.struct_time:
    """Parse a string representing a time according to *format*.

    This mirrors :func:`time.strptime`. The result is a :class:`time.struct_time`
    whose fields (``tm_year``, ``tm_mon``, ``tm_mday``, ...) represent the parsed
    calendar date and time.

    Args:
        string: The time string to parse.
        format: A format string accepted by :func:`time.strptime`.

    Returns:
        The parsed time as a :class:`time.struct_time`.

    Raises:
        TypeError: If *string* or *format* is not a ``str``.
        ValueError: If *string* does not match *format*.  # audit-ignore: ValueError

    Examples:
        >>> strptime("2020-01-01", "%Y-%m-%d").tm_year
        2020
        >>> strptime("2020-01-01", "%Y-%m-%d").tm_mon
        1
        >>> strptime("2020-01-01", "%Y-%m-%d").tm_mday
        1
    """
    if isinstance(string, bool) or not isinstance(string, str):
        raise TypeError("string must be a str")
    if isinstance(format, bool) or not isinstance(format, str):
        raise TypeError("format must be a str")
    return time.strptime(string, format)



def mktime(t: time.struct_time) -> float:
    """Convert a ``struct_time`` to a POSIX timestamp.

    This mirrors :func:`time.mktime`.

    Args:
        t: A :class:`time.struct_time` in local time.

    Returns:
        The POSIX timestamp as a ``float``.

    Raises:
        TypeError: If *t* is not a :class:`time.struct_time`.

    Examples:
        >>> mktime(time.struct_time((2020, 1, 1, 0, 0, 0, 2, 1, -1))) > 0
        True
    """
    if not isinstance(t, time.struct_time):
        raise TypeError("t must be a struct_time")
    return time.mktime(t)


def format_duration(seconds: int) -> str:
    """Format a non-negative number of seconds as ``Hh Mm Ss``.

    >>> format_duration(0)
    '0s'
    >>> format_duration(65)
    '1m 5s'
    >>> format_duration(3661)
    '1h 1m 1s'
    """
    if isinstance(seconds, bool) or not isinstance(seconds, int):
        raise TypeError("seconds must be an int")
    if seconds < 0:
        raise ValueError("seconds must be non-negative")
    hours, remainder = divmod(seconds, 3600)
    minutes, secs = divmod(remainder, 60)
    parts = []
    if hours:
        parts.append(f"{hours}h")
    if minutes:
        parts.append(f"{minutes}m")
    if secs or not parts:
        parts.append(f"{secs}s")
    return " ".join(parts)


def parse_duration(text: str) -> int:
    """Parse a duration string like ``"1h 2m 3s"`` into total seconds.

    Components may be given in any order and any subset; missing components
    default to zero. Whitespace is ignored.

    Raises:
        TypeError: If ``text`` is not a str.
        ValueError: If ``text`` is empty or contains characters that are not
            part of a ``<number><unit>`` component (for example ``"1h 30"``),
            which would otherwise be silently ignored and yield a wrong total.

    >>> parse_duration("0s")
    0
    >>> parse_duration("1m 5s")
    65
    >>> parse_duration("1h 1m 1s")
    3661
    >>> parse_duration("2h")
    7200
    """
    if isinstance(text, bool) or not isinstance(text, str):
        raise TypeError("text must be a str")
    import re

    total = 0
    found = False
    pos = 0
    for match in re.finditer(r"(\d+)\s*([hms])", text):
        if text[pos : match.start()].strip():
            raise ValueError(f"invalid duration string: {text!r}")
        found = True
        n = int(match.group(1))
        unit = match.group(2)
        if unit == "h":
            total += n * 3600
        elif unit == "m":
            total += n * 60
        else:
            total += n
        pos = match.end()
    if text[pos:].strip() or not found:
        raise ValueError(f"invalid duration string: {text!r}")
    return total


def monotonic() -> float:
    """Return the current value of the monotonic clock in fractional seconds.

    The monotonic clock cannot go backward and is not affected by system clock
    updates, making it suitable for measuring elapsed time.

    Returns:
        The current monotonic clock value as a float (seconds).

    Examples:
        >>> isinstance(monotonic(), float)
        True
    """
    return time.monotonic()


def perf_counter() -> float:
    """Return the current value of the performance counter in fractional seconds.

    The performance counter measures time with the highest available
    resolution and is suitable for short-duration benchmarking.

    Returns:
        The current performance counter value as a float (seconds).

    Examples:
        >>> isinstance(perf_counter(), float)
        True
    """
    return time.perf_counter()


def time_ns() -> int:
    """Return the current time in nanoseconds since the epoch.

    This is the nanosecond-resolution equivalent of :func:`time.time_ns`.

    Returns:
        The current time as an integer number of nanoseconds.

    Examples:
        >>> isinstance(time_ns(), int)
        True
        >>> time_ns() > 0
        True
    """
    return time.time_ns()


def perf_counter_ns() -> int:
    """Return the current value of the performance counter in nanoseconds.

    This is the nanosecond-resolution equivalent of :func:`time.perf_counter_ns`.
    Suitable for high-precision short-duration benchmarking.

    Returns:
        The current performance counter value as an integer (nanoseconds).

    Examples:
        >>> isinstance(perf_counter_ns(), int)
        True
    """
    return time.perf_counter_ns()


def monotonic_ns() -> int:
    """Return the current value of the monotonic clock in nanoseconds.

    This is the nanosecond-resolution equivalent of :func:`time.monotonic_ns`.
    The monotonic clock cannot go backward and is not affected by system clock
    updates, making it suitable for measuring elapsed time.

    Returns:
        The current monotonic clock value as an integer (nanoseconds).

    Examples:
        >>> isinstance(monotonic_ns(), int)
        True
    """
    return time.monotonic_ns()


def process_time() -> float:
    """Return the sum of the system and user CPU time of the current process.

    This mirrors :func:`time.process_time`. The result is in fractional seconds
    and does not include time elapsed during sleep.

    Returns:
        The process CPU time as a float (seconds).

    Examples:
        >>> isinstance(process_time(), float)
        True
        >>> process_time() >= 0
        True
    """
    return time.process_time()


def process_time_ns() -> int:
    """Return the process CPU time in nanoseconds.

    This is the nanosecond-resolution equivalent of :func:`time.process_time_ns`.

    Returns:
        The process CPU time as an integer (nanoseconds).

    Examples:
        >>> isinstance(process_time_ns(), int)
        True
        >>> process_time_ns() >= 0
        True
    """
    return time.process_time_ns()


def thread_time() -> float:
    """Return the sum of the system and user CPU time of the current thread.

    This mirrors :func:`time.thread_time`. The result is in fractional seconds
    and does not include time elapsed during sleep.

    Returns:
        The thread CPU time as a float (seconds).

    Examples:
        >>> isinstance(thread_time(), float)
        True
        >>> thread_time() >= 0
        True
    """
    return time.thread_time()


def thread_time_ns() -> int:
    """Return the thread CPU time in nanoseconds.

    This is the nanosecond-resolution equivalent of :func:`time.thread_time_ns`.

    Returns:
        The thread CPU time as an integer (nanoseconds).

    Examples:
        >>> isinstance(thread_time_ns(), int)
        True
        >>> thread_time_ns() >= 0
        True
    """
    return time.thread_time_ns()


def clock_gettime(clock_id: int) -> float:
    """Return the current time of the clock identified by *clock_id*.

    This mirrors :func:`time.clock_gettime`. *clock_id* must be one of the
    platform clock IDs exposed by :mod:`time` (for example ``CLOCK_REALTIME``
    or ``CLOCK_MONOTONIC``).

    Args:
        clock_id: A platform clock ID constant.

    Returns:
        The current time of *clock_id* as a float (seconds).

    Raises:
        TypeError: If *clock_id* is not a plain ``int`` (including ``bool``).
        ValueError: If *clock_id* is not a valid clock ID.  # audit-ignore: ValueError
        OSError: If the clock cannot be read.  # audit-ignore: OSError

    Examples:
        >>> isinstance(clock_gettime(time.CLOCK_REALTIME), float)
        True
        >>> clock_gettime(time.CLOCK_REALTIME) > 0
        True
    """
    if isinstance(clock_id, bool) or not isinstance(clock_id, int):
        raise TypeError("clock_id must be an int")
    return time.clock_gettime(clock_id)


def clock_gettime_ns(clock_id: int) -> int:
    """Return the current time of the clock identified by *clock_id* in nanoseconds.

    This mirrors :func:`time.clock_gettime_ns`. *clock_id* must be one of the
    platform clock IDs exposed by :mod:`time`.

    Args:
        clock_id: A platform clock ID constant.

    Returns:
        The current time of *clock_id* as an integer (nanoseconds).

    Raises:
        TypeError: If *clock_id* is not a plain ``int`` (including ``bool``).
        ValueError: If *clock_id* is not a valid clock ID.  # audit-ignore: ValueError
        OSError: If the clock cannot be read.  # audit-ignore: OSError

    Examples:
        >>> isinstance(clock_gettime_ns(time.CLOCK_REALTIME), int)
        True
        >>> clock_gettime_ns(time.CLOCK_REALTIME) > 0
        True
    """
    if isinstance(clock_id, bool) or not isinstance(clock_id, int):
        raise TypeError("clock_id must be an int")
    return time.clock_gettime_ns(clock_id)


def clock_getres(clock_id: int) -> float:
    """Return the resolution of the clock identified by *clock_id*.

    This mirrors :func:`time.clock_getres`. *clock_id* must be one of the
    platform clock IDs exposed by :mod:`time`.

    Args:
        clock_id: A platform clock ID constant.

    Returns:
        The resolution of *clock_id* as a float (seconds).

    Raises:
        TypeError: If *clock_id* is not a plain ``int`` (including ``bool``).
        ValueError: If *clock_id* is not a valid clock ID.  # audit-ignore: ValueError
        OSError: If the clock resolution cannot be read.  # audit-ignore: OSError

    Examples:
        >>> isinstance(clock_getres(time.CLOCK_MONOTONIC), float)
        True
        >>> clock_getres(time.CLOCK_MONOTONIC) > 0
        True
    """
    if isinstance(clock_id, bool) or not isinstance(clock_id, int):
        raise TypeError("clock_id must be an int")
    return time.clock_getres(clock_id)


def get_clock_info(name: str) -> Any:
    """Return information about the clock identified by *name*.

    This mirrors :func:`time.get_clock_info`. *name* must be one of the
    platform clock ID names exposed by :mod:`time` (for example ``"monotonic"``
    or ``"perf_counter"``).

    Args:
        name: The name of a platform clock.

    Returns:
        An object with attributes describing *name* (such as ``resolution`` and
        ``monotonic``).

    Raises:
        TypeError: If *name* is not a string.
        ValueError: If *name* is not a known clock name.  # audit-ignore: ValueError

    Examples:
        >>> get_clock_info("monotonic").monotonic
        True
    """
    if not isinstance(name, str):
        raise TypeError("name must be a str")
    return time.get_clock_info(cast(_CLOCK_NAMES, name))


def tzset() -> None:
    """Reset the time conversion rules used by the library routines.

    This mirrors :func:`time.tzset`. The C library's time conversion rules are
    reinitialized from the ``TZ`` environment variable (or the system default
    when ``TZ`` is unset).

    Returns:
        ``None``.

    Raises:
        OSError: If the time conversion rules cannot be set.  # audit-ignore: OSError

    Examples:
        >>> tzset() is None
        True
    """
    time.tzset()


def sleep(seconds: float) -> None:
    """Suspend execution for the given number of seconds.

    This mirrors :func:`time.sleep`. *seconds* may be a non-negative int or
    float; a negative value raises :class:`ValueError` and a non-number
    (including ``bool``) raises :class:`TypeError`.

    Args:
        seconds: Number of seconds to sleep.

    Returns:
        ``None``.

    Raises:
        TypeError: If *seconds* is not an int or float (bool counts as neither).
        ValueError: If *seconds* is negative.

    Examples:
        >>> sleep(0)
        >>> sleep(0.0)
    """
    if isinstance(seconds, bool) or not isinstance(seconds, (int, float)):
        raise TypeError("seconds must be an int or float")
    if seconds < 0:
        raise ValueError("seconds must be non-negative")
    time.sleep(seconds)
