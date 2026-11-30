"""Utilities wrapping the standard library :mod:`http.cookies` module.

:mod:`http.cookies` provides server-side cookie handling: the
:class:`~http.cookies.SimpleCookie` jar that parses a ``Cookie`` request header
and emits ``Set-Cookie`` response headers, and the :class:`~http.cookies.Morsel`
that holds a single cookie's name, value, and attributes (path, domain,
max-age, secure, HttpOnly, SameSite, ...). This module re-exports those objects
and adds validated helpers for the common "parse a request cookie jar" and "set
a cookie attribute" idioms, so mistakes fail fast with a clear
:class:`TypeError` or :class:`ValueError` instead of deep inside the standard
library.
"""

from __future__ import annotations

import math
from http.cookies import BaseCookie, CookieError, Morsel, SimpleCookie

__all__ = [
    "BaseCookie",
    "CookieError",
    "Morsel",
    "SimpleCookie",
    "cookie_header",
    "get_cookie",
    "make_simple_cookie",
    "parse_cookie",
    "set_cookie",
]

_SAME_SITE = frozenset({"Strict", "Lax", "None"})


def _require_str(name: str, value: object) -> str:
    """Return *value* as a ``str`` or raise :class:`TypeError`."""
    if not isinstance(value, str):
        raise TypeError(f"{name} must be a string")
    return value


def _require_non_empty_str(name: str, value: object) -> str:
    """Return *value* as a non-empty ``str`` or raise :class:`TypeError`/`ValueError`."""
    result = _require_str(name, value)
    if not result:
        raise ValueError(f"{name} must not be empty")
    return result


def _require_base_cookie(name: str, value: object) -> BaseCookie:
    """Return *value* as a :class:`~http.cookies.BaseCookie` or raise :class:`TypeError`."""
    if not isinstance(value, BaseCookie):
        raise TypeError(f"{name} must be a http.cookies.BaseCookie")
    return value


def _require_optional_int(name: str, value: object) -> int | None:
    """Return *value* as an ``int`` or ``None`` or raise :class:`TypeError`."""
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be an integer or None")
    return value


def _require_non_negative_int(name: str, value: object) -> int:
    """Return *value* as a non-negative ``int`` or raise :class:`TypeError`/`ValueError`."""
    result = _require_optional_int(name, value)
    if result is None:
        raise TypeError(f"{name} must be an integer")
    if result < 0:
        raise ValueError(f"{name} must be non-negative")
    return result


def _require_bool(name: str, value: object) -> bool:
    """Return *value* as a ``bool`` or raise :class:`TypeError`."""
    if not isinstance(value, bool):
        raise TypeError(f"{name} must be a boolean")
    return value


def _require_optional_number(name: str, value: object) -> float | None:
    """Return *value* as a finite number or ``None`` or raise :class:`TypeError`/`ValueError`."""
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be a number or None")
    if not math.isfinite(value):
        raise ValueError(f"{name} must be finite")
    return float(value)


def _require_same_site(value: object) -> str:
    """Return *value* as a SameSite attribute or raise :class:`TypeError`/`ValueError`."""
    result = _require_str("same_site", value)
    if result not in _SAME_SITE:
        raise ValueError(
            f"same_site must be one of {sorted(_SAME_SITE)}, got {result!r}"
        )
    return result


def make_simple_cookie() -> SimpleCookie:
    """Return an empty :class:`~http.cookies.SimpleCookie` jar.

    >>> cookie = make_simple_cookie()
    >>> isinstance(cookie, SimpleCookie)
    True
    >>> dict(cookie)
    {}
    """
    return SimpleCookie()


def parse_cookie(header: str) -> SimpleCookie:
    """Parse a ``Cookie:`` *header* string into a :class:`SimpleCookie` jar.

    >>> jar = parse_cookie("session=abc123; theme=dark")
    >>> jar["session"].value
    'abc123'
    >>> jar["theme"].value
    'dark'
    >>> parse_cookie(123)  # doctest: +SKIP
    """
    _require_str("header", header)
    cookie = SimpleCookie()
    cookie.load(header)
    return cookie


def cookie_header(cookie: BaseCookie, *, header: str = "Cookie:") -> str:
    """Render *cookie* as a single *header* line.

    The default header name is ``Cookie:`` (suitable for a request); pass
    ``header="Set-Cookie: "`` to render response headers instead.

    >>> jar = make_simple_cookie()
    >>> _ = set_cookie(jar, "session", "abc123", path="/")
    >>> cookie_header(jar)
    'Cookie: session=abc123; Path=/'
    >>> cookie_header(jar, header="Set-Cookie: ")
    'Set-Cookie:  session=abc123; Path=/'
    """
    _require_base_cookie("cookie", cookie)
    _require_str("header", header)
    return cookie.output(header=header, sep="; ")


def set_cookie(
    cookie: BaseCookie,
    key: str,
    value: str,
    *,
    path: str | None = None,
    domain: str | None = None,
    max_age: int | None = None,
    expires: float | None = None,
    secure: bool | None = None,
    http_only: bool | None = None,
    same_site: str | None = None,
    comment: str | None = None,
    version: int | None = None,
) -> Morsel:
    """Set *key* to *value* on *cookie* as a validated :class:`Morsel`.

    Optional attributes are forwarded to the :class:`Morsel` only when given;
    unset attributes keep the :mod:`http.cookies` defaults.

    >>> jar = make_simple_cookie()
    >>> _ = set_cookie(
    ...     jar, "session", "abc123", path="/", max_age=3600,
    ...     secure=True, http_only=True, same_site="Lax")
    >>> morsel = jar["session"]
    >>> morsel.key
    'session'
    >>> morsel.value
    'abc123'
    >>> morsel["path"]
    '/'
    >>> morsel["max-age"]
    3600
    >>> morsel["secure"]
    True
    >>> morsel["httponly"]
    True
    >>> morsel["samesite"]
    'Lax'
    >>> set_cookie(jar, "", "x")
    Traceback (most recent call last):
    ...
    ValueError: key must not be empty
    >>> set_cookie(jar, "k", "v", same_site="weird")
    Traceback (most recent call last):
    ...
    ValueError: same_site must be one of ['Lax', 'None', 'Strict'], got 'weird'
    """
    _require_base_cookie("cookie", cookie)
    key = _require_non_empty_str("key", key)
    _require_str("value", value)
    cookie[key] = value
    morsel = cookie[key]
    if path is not None:
        morsel["path"] = _require_str("path", path)
    if domain is not None:
        morsel["domain"] = _require_str("domain", domain)
    if max_age is not None:
        morsel["max-age"] = _require_non_negative_int("max_age", max_age)
    if expires is not None:
        morsel["expires"] = _require_optional_number("expires", expires)
    if secure is not None:
        morsel["secure"] = _require_bool("secure", secure)
    if http_only is not None:
        morsel["httponly"] = _require_bool("http_only", http_only)
    if same_site is not None:
        morsel["samesite"] = _require_same_site(same_site)
    if comment is not None:
        morsel["comment"] = _require_str("comment", comment)
    if version is not None:
        morsel["version"] = _require_non_negative_int("version", version)
    return morsel


def get_cookie(cookie: BaseCookie, key: str) -> Morsel | None:
    """Return the :class:`Morsel` for *key* in *cookie*, or ``None`` when absent.

    >>> jar = parse_cookie("session=abc123")
    >>> morsel = get_cookie(jar, "session")
    >>> morsel is not None and morsel.value
    'abc123'
    >>> get_cookie(jar, "missing") is None
    True
    """
    _require_base_cookie("cookie", cookie)
    key = _require_non_empty_str("key", key)
    return cookie.get(key)
