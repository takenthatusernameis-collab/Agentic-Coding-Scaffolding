"""Utilities wrapping the standard library :mod:`http.cookiejar` module.

:mod:`http.cookiejar` provides client-side cookie storage: the
:class:`~http.cookiejar.CookieJar` that stores cookies and decides which to send
with a request, the :class:`~http.cookiejar.Cookie` value object, the
:class:`~http.cookiejar.DefaultCookiePolicy` that implements the RFC 2965 rules,
and the on-disk :class:`~http.cookiejar.LWPCookieJar` /
:class:`~http.cookiejar.MozillaCookieJar` jars. This module re-exports those
objects and adds validated helpers for the common "build a jar, set a cookie,
and read it back" idioms, so mistakes fail fast with a clear :class:`TypeError`
or :class:`ValueError` instead of deep inside the standard library.
"""

from __future__ import annotations

import math
from http.cookiejar import (
    Cookie,
    CookieJar,
    CookiePolicy,
    DefaultCookiePolicy,
    FileCookieJar,
    LoadError,
    LWPCookieJar,
    MozillaCookieJar,
)

__all__ = [
    "Cookie",
    "CookieJar",
    "CookiePolicy",
    "DefaultCookiePolicy",
    "FileCookieJar",
    "LoadError",
    "LWPCookieJar",
    "MozillaCookieJar",
    "clear_cookies",
    "cookie_count",
    "find_cookie",
    "get_cookie",
    "make_cookie",
    "make_cookie_jar",
    "make_file_jar",
    "set_cookie",
]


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


def _require_cookie_jar(name: str, value: object) -> CookieJar:
    """Return *value* as a :class:`~http.cookiejar.CookieJar` or raise :class:`TypeError`."""
    if not isinstance(value, CookieJar):
        raise TypeError(f"{name} must be a http.cookiejar.CookieJar")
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


def make_cookie_jar(*, policy: CookiePolicy | None = None) -> CookieJar:
    """Return an empty :class:`~http.cookiejar.CookieJar`, optionally with *policy*.

    >>> jar = make_cookie_jar()
    >>> isinstance(jar, CookieJar)
    True
    >>> cookie_count(jar)
    0
    >>> jar = make_cookie_jar(policy=DefaultCookiePolicy())
    >>> isinstance(jar, CookieJar)
    True
    """
    if policy is not None and not isinstance(policy, CookiePolicy):
        raise TypeError("policy must be a http.cookiejar.CookiePolicy or None")
    return CookieJar(policy) if policy is not None else CookieJar()


def make_file_jar(
    filename: str,
    *,
    delayload: bool = False,
    policy: CookiePolicy | None = None,
) -> FileCookieJar:
    """Return a :class:`~http.cookiejar.LWPCookieJar` backed by *filename*.

    >>> jar = make_file_jar("cookies.txt")
    >>> isinstance(jar, LWPCookieJar)
    True
    >>> jar.filename
    'cookies.txt'
    """
    filename = _require_non_empty_str("filename", filename)
    _require_bool("delayload", delayload)
    if policy is not None and not isinstance(policy, CookiePolicy):
        raise TypeError("policy must be a http.cookiejar.CookiePolicy or None")
    return LWPCookieJar(filename, delayload=delayload, policy=policy)


def make_cookie(
    name: str,
    value: str,
    *,
    domain: str = "",
    path: str = "/",
    secure: bool = False,
    expires: int | None = None,
    discard: bool = True,
    comment: str | None = None,
    comment_url: str | None = None,
    rest: dict[str, str] | None = None,
    version: int = 0,
) -> Cookie:
    """Build a validated :class:`~http.cookiejar.Cookie` value object.

    >>> cookie = make_cookie("session", "abc123", domain="example.com")
    >>> cookie.name
    'session'
    >>> cookie.value
    'abc123'
    >>> cookie.domain
    'example.com'
    >>> cookie.path
    '/'
    >>> make_cookie("", "v")
    Traceback (most recent call last):
    ...
    ValueError: name must not be empty
    >>> make_cookie("k", "v", secure="yes")
    Traceback (most recent call last):
    ...
    TypeError: secure must be a boolean
    """
    name = _require_non_empty_str("name", name)
    _require_str("value", value)
    domain = _require_str("domain", domain)
    path = _require_str("path", path)
    _require_bool("secure", secure)
    _require_non_negative_int("version", version)
    if expires is not None:
        if isinstance(expires, bool) or not isinstance(expires, int):
            raise TypeError("expires must be an integer or None")
    _require_bool("discard", discard)
    if comment is not None:
        _require_str("comment", comment)
    if comment_url is not None:
        _require_str("comment_url", comment_url)
    if rest is not None:
        if not isinstance(rest, dict):
            raise TypeError("rest must be a dict or None")
        for key, item in rest.items():
            _require_str("rest key", key)
            _require_str("rest value", item)
    port = None
    return Cookie(
        version=version,
        name=name,
        value=value,
        port=port,
        port_specified=False,
        domain=domain,
        domain_specified=bool(domain),
        domain_initial_dot=domain.startswith("."),
        path=path,
        path_specified=bool(path),
        secure=secure,
        expires=expires,
        discard=discard,
        comment=comment,
        comment_url=comment_url,
        rest=rest or {},
        rfc2109=False,
    )


def set_cookie(jar: CookieJar, cookie: Cookie) -> None:
    """Store *cookie* in *jar* without consulting the policy.

    >>> jar = make_cookie_jar()
    >>> set_cookie(jar, make_cookie("session", "abc123"))
    >>> cookie_count(jar)
    1
    """
    _require_cookie_jar("jar", jar)
    if not isinstance(cookie, Cookie):
        raise TypeError("cookie must be a http.cookiejar.Cookie")
    jar.set_cookie(cookie)


def get_cookie(jar: CookieJar, name: str) -> Cookie | None:
    """Return the :class:`~http.cookiejar.Cookie` named *name* in *jar*, or ``None``.

    >>> jar = make_cookie_jar()
    >>> set_cookie(jar, make_cookie("session", "abc123"))
    >>> cookie = get_cookie(jar, "session")
    >>> cookie is not None and cookie.value
    'abc123'
    >>> get_cookie(jar, "missing") is None
    True
    """
    return find_cookie(jar, name)


def find_cookie(jar: CookieJar, name: str) -> Cookie | None:
    """Return the first :class:`~http.cookiejar.Cookie` named *name*, or ``None``.

    >>> jar = make_cookie_jar()
    >>> set_cookie(jar, make_cookie("a", "1"))
    >>> set_cookie(jar, make_cookie("b", "2"))
    >>> find_cookie(jar, "b").value
    '2'
    """
    _require_cookie_jar("jar", jar)
    name = _require_non_empty_str("name", name)
    for cookie in jar:
        if cookie.name == name:
            return cookie
    return None


def cookie_count(jar: CookieJar) -> int:
    """Return the number of cookies stored in *jar*.

    >>> jar = make_cookie_jar()
    >>> cookie_count(jar)
    0
    >>> set_cookie(jar, make_cookie("a", "1"))
    >>> set_cookie(jar, make_cookie("b", "2"))
    >>> cookie_count(jar)
    2
    """
    _require_cookie_jar("jar", jar)
    return len(jar)


def clear_cookies(jar: CookieJar) -> None:
    """Remove every cookie from *jar*.

    >>> jar = make_cookie_jar()
    >>> set_cookie(jar, make_cookie("a", "1"))
    >>> clear_cookies(jar)
    >>> cookie_count(jar)
    0
    """
    _require_cookie_jar("jar", jar)
    jar.clear()
