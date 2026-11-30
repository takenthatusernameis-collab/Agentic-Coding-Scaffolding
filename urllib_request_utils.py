"""Utilities wrapping the standard library :mod:`urllib.request` module.

:mod:`urllib.request` is the high-level, batteries-included interface for
fetching URLs: the :class:`~urllib.request.Request` object, the
:func:`~urllib.request.urlopen` function, the opener/handler machinery
(:func:`~urllib.request.build_opener`, :class:`~urllib.request.OpenerDirector`
and the ``HTTPHandler``/``HTTPSHandler``/``ProxyHandler`` family), and the
:class:`~urllib.request.URLError` / :class:`~urllib.request.HTTPError`
exceptions. This module re-exports those objects and adds validated helpers for
the common "build a request" and "fetch a URL" idioms, plus thin wrappers over
the pure helpers (:func:`~urllib.request.getproxies`,
:func:`~urllib.request.pathname2url`, :func:`~urllib.request.url2pathname`,
:func:`~urllib.request.parse_http_list`, :func:`~urllib.request.parse_keqv_list`),
so mistakes fail fast with a clear :class:`TypeError` or :class:`ValueError`
instead of an opaque error from deep inside the standard library.
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from urllib.error import ContentTooShortError, URLError
from urllib.request import (
    DataHandler,
    FileHandler,
    HTTPBasicAuthHandler,
    HTTPCookieProcessor,
    HTTPDigestAuthHandler,
    HTTPError,
    HTTPHandler,
    HTTPPasswordMgr,
    HTTPPasswordMgrWithDefaultRealm,
    HTTPRedirectHandler,
    HTTPSHandler,
    OpenerDirector,
    ProxyHandler,
    Request,
    build_opener,
    getproxies,
    pathname2url,
    url2pathname,
    urlopen,
)
from urllib.request import (
    parse_http_list as _parse_http_list,
)
from urllib.request import (
    parse_keqv_list as _parse_keqv_list,
)

__all__ = [
    "ContentTooShortError",
    "DataHandler",
    "FileHandler",
    "HTTPBasicAuthHandler",
    "HTTPCookieProcessor",
    "HTTPDigestAuthHandler",
    "HTTPError",
    "HTTPHandler",
    "HTTPPasswordMgr",
    "HTTPPasswordMgrWithDefaultRealm",
    "HTTPRedirectHandler",
    "HTTPSHandler",
    "OpenerDirector",
    "ProxyHandler",
    "Request",
    "URLError",
    "build_opener",
    "build_request",
    "fetch",
    "getproxies",
    "parse_http_list",
    "parse_keqv_list",
    "path_to_url",
    "pathname2url",
    "request_header",
    "url2pathname",
    "url_to_path",
    "urlopen",
]


def _require_str(name: str, value: object) -> str:
    """Return *value* as a ``str`` or raise :class:`TypeError`."""
    if not isinstance(value, str):
        raise TypeError(f"{name} must be a string")
    return value


def _require_optional_str(name: str, value: object) -> str | None:
    """Return *value* as a ``str`` or ``None``, raising :class:`TypeError`."""
    if value is None:
        return None
    return _require_str(name, value)


def _require_optional_timeout(name: str, value: object) -> float | None:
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


def _require_headers(name: str, value: object) -> dict[str, str] | None:
    """Return *value* as a fresh ``dict`` of string headers or ``None``."""
    if value is None:
        return None
    if isinstance(value, (str, bytes)) or not isinstance(value, Mapping):
        raise TypeError(f"{name} must be a mapping of string headers or None")
    headers: dict[str, str] = {}
    for key, item in value.items():
        if not isinstance(key, str):
            raise TypeError(f"{name} keys must be strings")
        if not isinstance(item, str):
            raise TypeError(f"{name} values must be strings")
        headers[key] = item
    return headers


def build_request(
    url: str,
    *,
    data: bytes | None = None,
    headers: Mapping[str, str] | None = None,
    method: str | None = None,
    origin_req_host: str | None = None,
    unverifiable: bool = False,
) -> Request:
    """Build a :class:`Request` for *url* after validating the arguments.

    *data* must be ``bytes`` or ``None``; *headers* must be a mapping of string
    keys to string values (or ``None``); *method* and *origin_req_host* must be
    strings or ``None``; *unverifiable* must be a ``bool``.

    >>> build_request(123)
    Traceback (most recent call last):
    ...
    TypeError: url must be a string
    >>> build_request("http://example.com", data="not-bytes")
    Traceback (most recent call last):
    ...
    TypeError: data must be bytes or None
    >>> build_request("http://example.com", method=123)
    Traceback (most recent call last):
    ...
    TypeError: method must be a string
    """
    _require_str("url", url)
    if data is not None and not isinstance(data, bytes):
        raise TypeError("data must be bytes or None")
    resolved_headers = _require_headers("headers", headers)
    resolved_method = _require_optional_str("method", method)
    resolved_origin = _require_optional_str("origin_req_host", origin_req_host)
    if not isinstance(unverifiable, bool):
        raise TypeError("unverifiable must be a bool")
    return Request(
        url,
        data=data,
        headers=resolved_headers or {},
        origin_req_host=resolved_origin,
        unverifiable=unverifiable,
        method=resolved_method,
    )


def request_header(request: Request, name: str) -> str | None:
    """Return the value of the *name* header of *request*, or ``None``.

    >>> request_header(123, "User-Agent")
    Traceback (most recent call last):
    ...
    TypeError: request must be a Request
    >>> request_header(build_request("http://example.com"), 123)
    Traceback (most recent call last):
    ...
    TypeError: name must be a string
    """
    if not isinstance(request, Request):
        raise TypeError("request must be a Request")
    _require_str("name", name)
    value = request.get_header(name)
    return value if value is not None else None


def fetch(
    url: str,
    *,
    timeout: float | None = None,
    headers: Mapping[str, str] | None = None,
    method: str | None = None,
) -> tuple[int, dict[str, str], bytes]:
    """Fetch *url* and return ``(status, headers, body)``.

    The response is always closed before returning, even when the read fails.
    *timeout*, when given, must be a finite, non-negative number; *headers* must
    be a mapping of string headers or ``None``; *method* must be a string or
    ``None``.

    >>> fetch(123)
    Traceback (most recent call last):
    ...
    TypeError: url must be a string
    >>> fetch("http://example.com", timeout=-1)
    Traceback (most recent call last):
    ...
    ValueError: timeout must be non-negative
    >>> fetch("http://example.com", headers="nope")
    Traceback (most recent call last):
    ...
    TypeError: headers must be a mapping of string headers or None
    """
    _require_str("url", url)
    resolved_timeout = _require_optional_timeout("timeout", timeout)
    resolved_headers = _require_headers("headers", headers)
    resolved_method = _require_optional_str("method", method)
    request = Request(url, headers=resolved_headers or {}, method=resolved_method)
    response = urlopen(request, timeout=resolved_timeout)
    try:
        status = response.getcode()
        response_headers = dict(response.headers.items())
        body = response.read()
        return status, response_headers, body
    finally:
        response.close()


def parse_http_list(text: str) -> list[str]:
    """Parse a comma-separated header value into a list of items.

    >>> parse_http_list(123)
    Traceback (most recent call last):
    ...
    TypeError: text must be a string
    """
    _require_str("text", text)
    return _parse_http_list(text)


def parse_keqv_list(items: list[str]) -> dict[str, str]:
    """Parse a list of ``key=value`` strings into a mapping.

    >>> parse_keqv_list(123)
    Traceback (most recent call last):
    ...
    TypeError: items must be a list of strings
    >>> parse_keqv_list('a="1"')
    Traceback (most recent call last):
    ...
    TypeError: items must be a list of strings
    """
    if isinstance(items, (str, bytes)) or not isinstance(items, list):
        raise TypeError("items must be a list of strings")
    for item in items:
        if not isinstance(item, str):
            raise TypeError("items must be a list of strings")
    return _parse_keqv_list(items)


def path_to_url(path: str) -> str:
    """Convert a filesystem path into a ``file:`` URL.

    >>> path_to_url(123)
    Traceback (most recent call last):
    ...
    TypeError: path must be a string
    """
    _require_str("path", path)
    return pathname2url(path)


def url_to_path(url: str) -> str:
    """Convert a ``file:`` URL back into a filesystem path.

    >>> url_to_path(123)
    Traceback (most recent call last):
    ...
    TypeError: url must be a string
    """
    _require_str("url", url)
    return url2pathname(url)
