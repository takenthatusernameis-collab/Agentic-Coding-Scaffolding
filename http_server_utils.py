"""Utilities wrapping the standard library :mod:`http.server` module.

:mod:`http.server` provides the building blocks for implementing HTTP servers:
the :class:`~http.server.BaseHTTPRequestHandler` request handler, the
:class:`~http.server.SimpleHTTPRequestHandler` static-file handler, the
:class:`~http.server.HTTPServer` and :class:`~http.server.ThreadingHTTPServer`
socket servers, and the :class:`~http.server.HTTPStatus` enumeration of HTTP
status codes. This module re-exports those objects and adds a small set of
validated helpers for the common "classify a status code" and "stand up a
server" idioms, so mistakes fail fast with a clear :class:`TypeError` or
:class:`ValueError` instead of an opaque error from deep inside the standard
library.
"""

from __future__ import annotations

import threading
from http import HTTPStatus
from http.server import (
    BaseHTTPRequestHandler,
    HTTPServer,
    SimpleHTTPRequestHandler,
    ThreadingHTTPServer,
)

__all__ = [
    "BaseHTTPRequestHandler",
    "HTTPServer",
    "HTTPStatus",
    "SimpleHTTPRequestHandler",
    "ThreadingHTTPServer",
    "create_server",
    "is_http_status",
    "serve_in_background",
    "status_category",
    "status_message",
    "stop_server",
]


def _require_int(name: str, value: object) -> int:
    """Return *value* as an ``int`` or raise :class:`TypeError`.

    ``bool`` is rejected even though it is an ``int`` subclass, so a flag is
    never silently accepted where a status code or port is expected.
    """
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be an integer")
    return value


def is_http_status(value: object) -> bool:
    """Return ``True`` if *value* is a defined :class:`HTTPStatus` code.

    Only codes the standard library enumerates (for example ``200`` or ``404``)
    are accepted; a bare integer in the ``100``-``599`` range that has no
    registered reason phrase (for example ``599``) is not a status.

    >>> is_http_status(200)
    True
    >>> is_http_status(599)
    False
    """
    if isinstance(value, bool) or not isinstance(value, int):
        return False
    try:
        HTTPStatus(value)
    except ValueError:
        return False
    return True


def status_message(code: int) -> str:
    """Return the reason phrase for the HTTP status *code*.

    >>> status_message(200)
    'OK'
    >>> status_message(404)
    'Not Found'
    """
    _require_int("code", code)
    try:
        return HTTPStatus(code).phrase
    except ValueError:
        raise ValueError(f"unknown HTTP status code: {code!r}") from None


def status_category(code: int) -> str:
    """Return the response category for the HTTP status *code*.

    The category is derived from the leading digit of the code: ``1xx`` is
    ``"informational"``, ``2xx`` ``"success"``, ``3xx`` ``"redirection"``,
    ``4xx`` ``"client_error"``, and ``5xx`` ``"server_error"``.

    >>> status_category(200)
    'success'
    >>> status_category(404)
    'client_error'
    """
    _require_int("code", code)
    if 100 <= code <= 199:
        return "informational"
    if 200 <= code <= 299:
        return "success"
    if 300 <= code <= 399:
        return "redirection"
    if 400 <= code <= 499:
        return "client_error"
    if 500 <= code <= 599:
        return "server_error"
    raise ValueError(f"HTTP status code out of range: {code!r}")


def create_server(
    host: str,
    port: int,
    handler_class: type[BaseHTTPRequestHandler] = SimpleHTTPRequestHandler,
    *,
    bind_and_activate: bool = True,
) -> HTTPServer:
    """Create an :class:`HTTPServer` bound to *host*:*port*.

    *port* ``0`` requests an ephemeral port (read the bound port back from
    ``server.server_address``). *handler_class* must be a
    :class:`BaseHTTPRequestHandler` subclass. When *bind_and_activate* is
    ``False`` the returned server is not yet bound; call ``server_bind`` /
    ``server_activate`` (or pass ``True``) before serving.
    """
    if not isinstance(host, str):
        raise TypeError("host must be a string")
    _require_int("port", port)
    if not 0 <= port <= 65535:
        raise ValueError(f"port out of range: {port!r}")
    if not isinstance(handler_class, type) or not issubclass(
        handler_class, BaseHTTPRequestHandler
    ):
        raise TypeError("handler_class must be a BaseHTTPRequestHandler subclass")
    return HTTPServer((host, port), handler_class, bind_and_activate=bind_and_activate)


def serve_in_background(server: HTTPServer) -> threading.Thread:
    """Serve *server* forever on a daemon thread and return that thread.

    The thread is a daemon, so it does not keep the interpreter alive; call
    :func:`stop_server` to shut the server down and join the thread.
    """
    if not isinstance(server, HTTPServer):
        raise TypeError("server must be an HTTPServer instance")
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return thread


def stop_server(server: HTTPServer) -> None:
    """Shut down a running *server* and close its listening socket.

    ``shutdown`` blocks until the ``serve_forever`` loop started by
    :func:`serve_in_background` has stopped, so it must be called from a
    different thread than the one serving.
    """
    if not isinstance(server, HTTPServer):
        raise TypeError("server must be an HTTPServer instance")
    server.shutdown()
    server.server_close()
