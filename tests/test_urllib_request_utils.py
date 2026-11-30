"""Tests for urllib_request_utils."""

from http.server import BaseHTTPRequestHandler

import pytest

from http_server_utils import create_server, serve_in_background, stop_server
from urllib_request_utils import (
    ContentTooShortError,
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
    URLError,
    build_opener,
    build_request,
    fetch,
    getproxies,
    parse_http_list,
    parse_keqv_list,
    path_to_url,
    pathname2url,
    request_header,
    url2pathname,
    url_to_path,
    urlopen,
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
    import urllib_request_utils as mod

    assert mod.Request is Request
    assert mod.urlopen is urlopen
    assert mod.build_opener is build_opener
    assert mod.OpenerDirector is OpenerDirector
    assert mod.HTTPHandler is HTTPHandler
    assert mod.HTTPSHandler is HTTPSHandler
    assert mod.ProxyHandler is ProxyHandler
    assert mod.HTTPRedirectHandler is HTTPRedirectHandler
    assert mod.HTTPCookieProcessor is HTTPCookieProcessor
    assert mod.FileHandler is FileHandler
    assert mod.DataHandler is DataHandler
    assert mod.HTTPBasicAuthHandler is HTTPBasicAuthHandler
    assert mod.HTTPDigestAuthHandler is HTTPDigestAuthHandler
    assert mod.HTTPPasswordMgr is HTTPPasswordMgr
    assert mod.HTTPPasswordMgrWithDefaultRealm is HTTPPasswordMgrWithDefaultRealm
    assert mod.URLError is URLError
    assert mod.HTTPError is HTTPError
    assert mod.ContentTooShortError is ContentTooShortError
    assert mod.getproxies is getproxies
    assert mod.pathname2url is pathname2url
    assert mod.url2pathname is url2pathname


def test_build_request_returns_request():
    request = build_request(
        "http://example.com/path",
        headers={"User-Agent": "test"},
        method="POST",
    )
    assert isinstance(request, Request)
    assert request.get_method() == "POST"
    assert request.get_header("User-agent") == "test"


def test_build_request_defaults_to_get():
    request = build_request("http://example.com")
    assert request.get_method() == "GET"
    assert request.data is None


def test_build_request_rejects_bad_url():
    with pytest.raises(TypeError):
        build_request(123)  # type: ignore[arg-type]


def test_build_request_rejects_bad_data():
    with pytest.raises(TypeError):
        build_request("http://example.com", data="not-bytes")  # type: ignore[arg-type]


def test_build_request_rejects_bad_headers():
    with pytest.raises(TypeError):
        build_request("http://example.com", headers="nope")  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        build_request("http://example.com", headers={1: "x"})  # type: ignore[dict-item]
    with pytest.raises(TypeError):
        build_request("http://example.com", headers={"a": 1})  # type: ignore[dict-item]


def test_build_request_rejects_bad_method():
    with pytest.raises(TypeError):
        build_request("http://example.com", method=123)  # type: ignore[arg-type]


def test_build_request_rejects_bad_unverifiable():
    with pytest.raises(TypeError):
        build_request("http://example.com", unverifiable="yes")  # type: ignore[arg-type]


def test_request_header_reads_value():
    request = build_request("http://example.com", headers={"Accept": "text/plain"})
    assert request_header(request, "Accept") == "text/plain"


def test_request_header_missing_is_none():
    request = build_request("http://example.com")
    assert request_header(request, "Accept") is None


def test_request_header_rejects_bad_inputs():
    with pytest.raises(TypeError):
        request_header(123, "Accept")  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        request_header(build_request("http://example.com"), 123)  # type: ignore[arg-type]


def test_fetch_roundtrip():
    server = create_server("127.0.0.1", 0, _OkHandler)
    host, port = server.server_address[:2]
    thread = serve_in_background(server)
    try:
        status, headers, body = fetch(f"http://{host}:{port}/")
        assert status == 200
        assert headers.get("Content-Type") == "text/plain"
        assert body == b"ok"
    finally:
        stop_server(server)
    thread.join(timeout=5)
    assert not thread.is_alive()


def test_fetch_rejects_bad_inputs():
    with pytest.raises(TypeError):
        fetch(123)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        fetch("http://example.com", timeout=-1)
    with pytest.raises(TypeError):
        fetch("http://example.com", timeout="slow")  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        fetch("http://example.com", headers="nope")  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        fetch("http://example.com", method=123)  # type: ignore[arg-type]


def test_parse_http_list():
    assert parse_http_list("a, b, c") == ["a", "b", "c"]
    with pytest.raises(TypeError):
        parse_http_list(123)  # type: ignore[arg-type]


def test_parse_keqv_list():
    assert parse_keqv_list(['a="1"', "b=2"]) == {"a": "1", "b": "2"}
    with pytest.raises(TypeError):
        parse_keqv_list(123)  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        parse_keqv_list('a="1"')  # type: ignore[arg-type]


def test_path_url_roundtrip():
    path = "/tmp/example file.txt"
    url = path_to_url(path)
    assert "%20" in url
    assert url_to_path(url) == path


def test_path_to_url_rejects_bad_input():
    with pytest.raises(TypeError):
        path_to_url(123)  # type: ignore[arg-type]


def test_url_to_path_rejects_bad_input():
    with pytest.raises(TypeError):
        url_to_path(123)  # type: ignore[arg-type]


def test_getproxies_returns_mapping():
    proxies = getproxies()
    assert isinstance(proxies, dict)
