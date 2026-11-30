"""Tests for http_client_utils."""

from http.server import BaseHTTPRequestHandler

import pytest

from http_client_utils import (
    BadStatusLine,
    CannotSendRequest,
    HTTPConnection,
    HTTPException,
    HTTPResponse,
    HTTPSConnection,
    IncompleteRead,
    ResponseNotReady,
    create_connection,
    get,
    post,
    put,
    delete,
    head,
    options,
    patch,
    request,
)
from http_server_utils import create_server, serve_in_background, stop_server


class _OkHandler(BaseHTTPRequestHandler):
    """Minimal handler that answers every GET with ``200 ok``."""

    def do_GET(self) -> None:  # noqa: N802 - stdlib callback name
        body = b"ok"
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args: object) -> None:
        pass


def test_reexport_identity():
    import http_client_utils as mod

    assert mod.HTTPConnection is HTTPConnection
    assert mod.HTTPSConnection is HTTPSConnection
    assert mod.HTTPResponse is HTTPResponse
    assert mod.HTTPException is HTTPException
    assert mod.BadStatusLine is BadStatusLine
    assert mod.CannotSendRequest is CannotSendRequest
    assert mod.IncompleteRead is IncompleteRead
    assert mod.ResponseNotReady is ResponseNotReady


def test_create_connection_returns_connection():
    conn = create_connection("127.0.0.1", 0)
    try:
        assert isinstance(conn, HTTPConnection)
    finally:
        conn.close()


def test_create_connection_rejects_bad_host():
    with pytest.raises(TypeError):
        create_connection(123, 80)  # type: ignore[arg-type]


def test_create_connection_rejects_bad_port():
    with pytest.raises(TypeError):
        create_connection("127.0.0.1", True)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        create_connection("127.0.0.1", 70000)


def test_create_connection_rejects_bad_timeout():
    with pytest.raises(TypeError):
        create_connection("127.0.0.1", 80, timeout="slow")  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        create_connection("127.0.0.1", 80, timeout=-1)


def test_get_roundtrip():
    server = create_server("127.0.0.1", 0, _OkHandler)
    host, port = server.server_address[:2]
    thread = serve_in_background(server)
    try:
        status, reason, body = get(host, port, "/")
        assert status == 200
        assert reason == "OK"
        assert body == b"ok"
    finally:
        stop_server(server)
    thread.join(timeout=5)
    assert not thread.is_alive()


def test_get_rejects_bad_inputs():
    with pytest.raises(TypeError):
        get(123, 80)  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        get("127.0.0.1", True)  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        get("127.0.0.1", 80, path=123)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        get("127.0.0.1", 70000)
