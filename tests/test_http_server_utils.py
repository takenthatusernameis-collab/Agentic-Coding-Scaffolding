"""Tests for http_server_utils."""

import http.client
import threading
from http import HTTPStatus
from http.server import (
    BaseHTTPRequestHandler,
    HTTPServer,
    SimpleHTTPRequestHandler,
    ThreadingHTTPServer,
)

import pytest

from http_server_utils import (
    create_server,
    is_http_status,
    serve_in_background,
    status_category,
    status_message,
    stop_server,
)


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
    import http_server_utils as mod

    assert mod.HTTPStatus is HTTPStatus
    assert mod.BaseHTTPRequestHandler is BaseHTTPRequestHandler
    assert mod.SimpleHTTPRequestHandler is SimpleHTTPRequestHandler
    assert mod.HTTPServer is HTTPServer
    assert mod.ThreadingHTTPServer is ThreadingHTTPServer


def test_is_http_status_true():
    for code in (200, 201, 301, 404, 500, 503):
        assert is_http_status(code) is True


def test_is_http_status_false_for_unregistered():
    # 599 is in range but has no registered reason phrase.
    assert is_http_status(599) is False
    assert is_http_status(0) is False
    assert is_http_status(-1) is False
    assert is_http_status(600) is False


def test_is_http_status_rejects_non_int():
    assert is_http_status("200") is False
    assert is_http_status(200.0) is False
    assert is_http_status(True) is False
    assert is_http_status(None) is False


def test_status_message_known():
    assert status_message(200) == "OK"
    assert status_message(404) == "Not Found"
    assert status_message(500) == "Internal Server Error"


def test_status_message_unknown_raises():
    with pytest.raises(ValueError):
        status_message(599)


def test_status_message_rejects_non_int():
    with pytest.raises(TypeError):
        status_message("200")  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        status_message(True)  # type: ignore[arg-type]


def test_status_category_ranges():
    assert status_category(100) == "informational"
    assert status_category(199) == "informational"
    assert status_category(200) == "success"
    assert status_category(299) == "success"
    assert status_category(301) == "redirection"
    assert status_category(404) == "client_error"
    assert status_category(500) == "server_error"
    assert status_category(599) == "server_error"


def test_status_category_out_of_range():
    with pytest.raises(ValueError):
        status_category(99)
    with pytest.raises(ValueError):
        status_category(600)


def test_status_category_rejects_non_int():
    with pytest.raises(TypeError):
        status_category(200.0)  # type: ignore[arg-type]


def test_create_server_binds_ephemeral_port():
    server = create_server("127.0.0.1", 0)
    try:
        assert isinstance(server, HTTPServer)
        host, port = server.server_address[:2]
        assert host == "127.0.0.1"
        assert port > 0
    finally:
        server.server_close()


def test_create_server_rejects_bad_host():
    with pytest.raises(TypeError):
        create_server(123, 0)  # type: ignore[arg-type]


def test_create_server_rejects_bad_port():
    with pytest.raises(TypeError):
        create_server("127.0.0.1", True)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        create_server("127.0.0.1", 70000)


def test_create_server_rejects_bad_handler():
    with pytest.raises(TypeError):
        create_server("127.0.0.1", 0, object)  # type: ignore[arg-type]


def test_create_server_no_bind():
    server = create_server("127.0.0.1", 0, bind_and_activate=False)
    try:
        # Not bound yet: server_address is unset until server_bind runs.
        assert server.socket is not None
    finally:
        server.server_close()


def test_serve_in_background_and_stop_roundtrip():
    server = create_server("127.0.0.1", 0, _OkHandler)
    host, port = server.server_address[:2]
    thread = serve_in_background(server)
    try:
        assert isinstance(thread, threading.Thread)
        conn = http.client.HTTPConnection(host, port, timeout=5)
        try:
            conn.request("GET", "/")
            resp = conn.getresponse()
            assert resp.status == 200
            assert resp.read() == b"ok"
        finally:
            conn.close()
    finally:
        stop_server(server)
    thread.join(timeout=5)
    assert not thread.is_alive()


def test_serve_in_background_rejects_non_server():
    with pytest.raises(TypeError):
        serve_in_background(object())  # type: ignore[arg-type]


def test_stop_server_rejects_non_server():
    with pytest.raises(TypeError):
        stop_server(object())  # type: ignore[arg-type]
