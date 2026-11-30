"""Utilities wrapping the standard library :mod:`http.client` module.

:mod:`http.client` provides the client-side half of the HTTP protocol: the
:class:`~http.client.HTTPConnection` and :class:`~http.client.HTTPSConnection`
connection classes, the :class:`~http.client.HTTPResponse` response object, and
the :class:`~http.client.HTTPException` family of protocol errors. This module
re-exports those objects and adds validated helpers for the common "open a
connection" and "issue a GET" idioms, so mistakes fail fast with a clear
:class:`TypeError` or :class:`ValueError` instead of an opaque error from deep
inside the standard library.
"""

from __future__ import annotations

import math
from http.client import (
    BadStatusLine,
    CannotSendRequest,
    HTTPConnection,
    HTTPException,
    HTTPResponse,
    HTTPSConnection,
    IncompleteRead,
    ResponseNotReady,
)

__all__ = [
    "BadStatusLine",
    "CannotSendRequest",
    "HTTPConnection",
    "HTTPException",
    "HTTPResponse",
    "HTTPSConnection",
    "IncompleteRead",
    "ResponseNotReady",
    "create_connection",
    "get",
    "post",
    "put",
    "delete",
    "head",
    "options",
    "patch",
    "request",
]


def _require_str(name: str, value: object) -> str:
    """Return *value* as a ``str`` or raise :class:`TypeError`."""
    if not isinstance(value, str):
        raise TypeError(f"{name} must be a string")
    return value


def _require_int(name: str, value: object) -> int:
    """Return *value* as an ``int`` or raise :class:`TypeError`.

    ``bool`` is rejected even though it is an ``int`` subclass, so a flag is
    never silently accepted where a port is expected.
    """
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be an integer")
    return value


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


def create_connection(
    host: str,
    port: int,
    *,
    timeout: float | None = None,
) -> HTTPConnection:
    """Open an :class:`HTTPConnection` to *host*:*port*.

    *port* must be in ``[0, 65535]``. *timeout*, when given, must be a finite,
    non-negative number and is passed through to the connection.

    >>> create_connection(123, 80)
    Traceback (most recent call last):
    ...
    TypeError: host must be a string
    >>> create_connection("localhost", True)
    Traceback (most recent call last):
    ...
    TypeError: port must be an integer
    >>> create_connection("localhost", 70000)
    Traceback (most recent call last):
    ...
    ValueError: port out of range: 70000
    >>> create_connection("localhost", 80, timeout=-1)
    Traceback (most recent call last):
    ...
    ValueError: timeout must be non-negative
    """
    _require_str("host", host)
    _require_int("port", port)
    if not 0 <= port <= 65535:
        raise ValueError(f"port out of range: {port!r}")
    resolved_timeout = _require_optional_timeout("timeout", timeout)
    return HTTPConnection(host, port, timeout=resolved_timeout)


def get(
    host: str,
    port: int,
    path: str = "/",
    *,
    timeout: float | None = None,
) -> tuple[int, str, bytes]:
    """Issue a ``GET`` *path* request to *host*:*port* and return the response.

    Returns a ``(status, reason, body)`` tuple. The connection is always closed
    before returning, even when the request or the read fails.

    >>> get(123, 80)
    Traceback (most recent call last):
    ...
    TypeError: host must be a string
    >>> get("localhost", 80, path=123)
    Traceback (most recent call last):
    ...
    TypeError: path must be a string
    """
    _require_str("host", host)
    _require_int("port", port)
    if not 0 <= port <= 65535:
        raise ValueError(f"port out of range: {port!r}")
    _require_str("path", path)
    resolved_timeout = _require_optional_timeout("timeout", timeout)
    connection = HTTPConnection(host, port, timeout=resolved_timeout)
    try:
        connection.request("GET", path)
        response = connection.getresponse()
        body = response.read()
        return response.status, response.reason, body
    finally:
        connection.close()


def _require_method(name: str, value: object) -> str:
    """Return *value* as a valid HTTP method string or raise :class:`TypeError`."""
    validated = _require_str(name, value)
    upper = validated.upper()
    if upper not in {
        "GET",
        "POST",
        "PUT",
        "DELETE",
        "HEAD",
        "OPTIONS",
        "PATCH",
        "TRACE",
        "CONNECT",
    }:
        raise ValueError(f"{name} must be a valid HTTP method")
    return upper


def request(
    method: str,
    host: str,
    port: int,
    path: str = "/",
    *,
    body: bytes | None = None,
    headers: dict[str, str] | None = None,
    timeout: float | None = None,
) -> tuple[int, str, bytes]:
    """Issue an HTTP *method* request to *host*:*port* and return the response.

    Returns a ``(status, reason, body)`` tuple. The connection is always closed
    before returning, even when the request or the read fails.

    >>> request(123, "localhost", 80)
    Traceback (most recent call last):
    ...
    TypeError: method must be a string
    >>> request("GET", 123, 80)
    Traceback (most recent call last):
    ...
    TypeError: host must be a string
    >>> request("GET", "localhost", True)
    Traceback (most recent call last):
    ...
    TypeError: port must be an integer
    >>> request("GET", "localhost", 80, path=123)
    Traceback (most recent call last):
    ...
    TypeError: path must be a string
    >>> request("INVALID", "localhost", 80)
    Traceback (most recent call last):
    ...
    ValueError: method must be a valid HTTP method
    """
    resolved_method = _require_method("method", method)
    _require_str("host", host)
    _require_int("port", port)
    if not 0 <= port <= 65535:
        raise ValueError(f"port out of range: {port!r}")
    _require_str("path", path)
    if body is not None and not isinstance(body, bytes):
        raise TypeError("body must be bytes or None")
    if headers is not None:
        if not isinstance(headers, dict):
            raise TypeError("headers must be a dict of string to string or None")
        for k, v in headers.items():
            if not isinstance(k, str) or not isinstance(v, str):
                raise TypeError("headers must be a dict of string to string")
    resolved_timeout = _require_optional_timeout("timeout", timeout)
    connection = HTTPConnection(host, port, timeout=resolved_timeout)
    try:
        connection.request(resolved_method, path, body=body, headers=headers or {})
        response = connection.getresponse()
        resp_body = response.read()
        return response.status, response.reason, resp_body
    finally:
        connection.close()


def post(
    host: str,
    port: int,
    path: str = "/",
    *,
    body: bytes | None = None,
    headers: dict[str, str] | None = None,
    timeout: float | None = None,
) -> tuple[int, str, bytes]:
    """Issue a ``POST`` request to *host*:*port* and return the response.

    >>> post(123, 80)
    Traceback (most recent call last):
    ...
    TypeError: host must be a string
    """
    return request("POST", host, port, path, body=body, headers=headers, timeout=timeout)


def put(
    host: str,
    port: int,
    path: str = "/",
    *,
    body: bytes | None = None,
    headers: dict[str, str] | None = None,
    timeout: float | None = None,
) -> tuple[int, str, bytes]:
    """Issue a ``PUT`` request to *host*:*port* and return the response."""
    return request("PUT", host, port, path, body=body, headers=headers, timeout=timeout)


def delete(
    host: str,
    port: int,
    path: str = "/",
    *,
    body: bytes | None = None,
    headers: dict[str, str] | None = None,
    timeout: float | None = None,
) -> tuple[int, str, bytes]:
    """Issue a ``DELETE`` request to *host*:*port* and return the response."""
    return request("DELETE", host, port, path, body=body, headers=headers, timeout=timeout)


def head(
    host: str,
    port: int,
    path: str = "/",
    *,
    headers: dict[str, str] | None = None,
    timeout: float | None = None,
) -> tuple[int, str, bytes]:
    """Issue a ``HEAD`` request to *host*:*port* and return the response."""
    return request("HEAD", host, port, path, body=None, headers=headers, timeout=timeout)


def options(
    host: str,
    port: int,
    path: str = "/",
    *,
    headers: dict[str, str] | None = None,
    timeout: float | None = None,
) -> tuple[int, str, bytes]:
    """Issue an ``OPTIONS`` request to *host*:*port* and return the response."""
    return request("OPTIONS", host, port, path, body=None, headers=headers, timeout=timeout)


def patch(
    host: str,
    port: int,
    path: str = "/",
    *,
    body: bytes | None = None,
    headers: dict[str, str] | None = None,
    timeout: float | None = None,
) -> tuple[int, str, bytes]:
    """Issue a ``PATCH`` request to *host*:*port* and return the response."""
    return request("PATCH", host, port, path, body=body, headers=headers, timeout=timeout)
