"""Zoneinfo timezone utilities wrapping the standard library ``zoneinfo``.

The :mod:`zoneinfo` module provides IANA timezone support. This module wraps
those primitives in a small, validated layer.
"""

from __future__ import annotations

import zoneinfo as _zoneinfo
from collections.abc import Sequence
from zoneinfo import ZoneInfo, available_timezones

__all__: list[str] = [
    "zoneinfo_get",
    "zoneinfo_available_timezones",
    "zoneinfo_reset_tzpath",
]


def zoneinfo_get(key: str) -> ZoneInfo:
    """Return a ``ZoneInfo`` for the given IANA key.

    Args:
        key: IANA timezone name (e.g. ``"UTC"``).

    Returns:
        A ``ZoneInfo`` instance.

    Raises:
        TypeError: If key is not a str.
        ZoneInfoNotFoundError: If key is unknown.  # audit-ignore: ZoneInfoNotFoundError
    """
    if not isinstance(key, str):
        raise TypeError(f"key must be str, got {type(key).__name__}")
    return ZoneInfo(key)


def zoneinfo_available_timezones() -> set[str]:
    """Return the set of available IANA timezone keys."""
    return set(available_timezones())


def zoneinfo_reset_tzpath(path: Sequence[str] | None = None) -> None:
    """Reset the global IANA timezone search path.

    Equivalent to :func:`zoneinfo.reset_tzpath`. When *path* is ``None`` the
    compiled-in default search path is restored; otherwise it replaces the
    global search path used to locate timezone data. This mutates process-global
    state, so callers should pass a path they intend to keep for the duration.

    Args:
        path: Sequence of directory strings to search, or ``None`` to restore
            the default path.

    Raises:
        TypeError: If *path* is neither ``None`` nor a sequence of strings.
    """
    if path is not None:
        if isinstance(path, (str, bytes)):
            raise TypeError("path must be a sequence of strings, not a single string")
        try:
            items = list(path)
        except TypeError:
            raise TypeError("path must be a sequence of strings or None") from None
        if not all(isinstance(p, str) for p in items):
            raise TypeError("path entries must be strings")
        path = items
    _zoneinfo.reset_tzpath(path)
