"""Tests for http_cookies_utils."""

import pytest

from http_cookies_utils import (
    BaseCookie,
    CookieError,
    Morsel,
    SimpleCookie,
    cookie_header,
    get_cookie,
    make_simple_cookie,
    parse_cookie,
    set_cookie,
)


def test_reexport_identity():
    import http.cookies as stdlib
    import http_cookies_utils as mod

    assert mod.BaseCookie is stdlib.BaseCookie
    assert mod.CookieError is stdlib.CookieError
    assert mod.Morsel is stdlib.Morsel
    assert mod.SimpleCookie is stdlib.SimpleCookie


def test_make_simple_cookie_is_empty():
    cookie = make_simple_cookie()
    assert isinstance(cookie, SimpleCookie)
    assert dict(cookie) == {}


def test_parse_cookie_reads_values():
    jar = parse_cookie("session=abc123; theme=dark")
    assert jar["session"].value == "abc123"
    assert jar["theme"].value == "dark"


def test_parse_cookie_rejects_non_string():
    with pytest.raises(TypeError):
        parse_cookie(123)  # type: ignore[arg-type]


def test_cookie_header_default_name():
    jar = make_simple_cookie()
    set_cookie(jar, "session", "abc123", path="/")
    assert cookie_header(jar) == "Cookie: session=abc123; Path=/"


def test_cookie_header_custom_name():
    jar = make_simple_cookie()
    set_cookie(jar, "session", "abc123", path="/")
    assert cookie_header(jar, header="Set-Cookie: ") == "Set-Cookie:  session=abc123; Path=/"


def test_cookie_header_rejects_non_cookie():
    with pytest.raises(TypeError):
        cookie_header("not a cookie")  # type: ignore[arg-type]


def test_cookie_header_rejects_non_string_header():
    jar = make_simple_cookie()
    with pytest.raises(TypeError):
        cookie_header(jar, header=1)  # type: ignore[arg-type]


def test_set_cookie_sets_all_attributes():
    jar = make_simple_cookie()
    morsel = set_cookie(
        jar,
        "session",
        "abc123",
        path="/",
        domain="example.com",
        max_age=3600,
        expires=0.0,
        secure=True,
        http_only=True,
        same_site="Lax",
        comment="a comment",
        version=1,
    )
    assert isinstance(morsel, Morsel)
    assert morsel.key == "session"
    assert morsel.value == "abc123"
    assert morsel["path"] == "/"
    assert morsel["domain"] == "example.com"
    assert morsel["max-age"] == 3600
    assert morsel["expires"] == 0.0
    assert morsel["secure"] is True
    assert morsel["httponly"] is True
    assert morsel["samesite"] == "Lax"
    assert morsel["comment"] == "a comment"
    assert morsel["version"] == 1


def test_set_cookie_only_sets_given_attributes():
    jar = make_simple_cookie()
    morsel = set_cookie(jar, "k", "v")
    assert morsel["path"] == ""
    assert morsel["domain"] == ""
    assert morsel["max-age"] == ""


def test_set_cookie_rejects_non_cookie():
    with pytest.raises(TypeError):
        set_cookie("not a cookie", "k", "v")  # type: ignore[arg-type]


def test_set_cookie_rejects_empty_key():
    jar = make_simple_cookie()
    with pytest.raises(ValueError):
        set_cookie(jar, "", "v")


def test_set_cookie_rejects_non_string_key():
    jar = make_simple_cookie()
    with pytest.raises(TypeError):
        set_cookie(jar, 1, "v")  # type: ignore[arg-type]


def test_set_cookie_rejects_non_string_value():
    jar = make_simple_cookie()
    with pytest.raises(TypeError):
        set_cookie(jar, "k", 1)  # type: ignore[arg-type]


def test_set_cookie_rejects_bad_max_age():
    jar = make_simple_cookie()
    with pytest.raises(TypeError):
        set_cookie(jar, "k", "v", max_age="slow")  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        set_cookie(jar, "k", "v", max_age=-1)


def test_set_cookie_rejects_bad_expires():
    jar = make_simple_cookie()
    with pytest.raises(TypeError):
        set_cookie(jar, "k", "v", expires="soon")  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        set_cookie(jar, "k", "v", expires=float("inf"))


def test_set_cookie_rejects_bad_secure():
    jar = make_simple_cookie()
    with pytest.raises(TypeError):
        set_cookie(jar, "k", "v", secure="yes")  # type: ignore[arg-type]


def test_set_cookie_rejects_bad_http_only():
    jar = make_simple_cookie()
    with pytest.raises(TypeError):
        set_cookie(jar, "k", "v", http_only="yes")  # type: ignore[arg-type]


def test_set_cookie_rejects_bad_same_site():
    jar = make_simple_cookie()
    with pytest.raises(ValueError):
        set_cookie(jar, "k", "v", same_site="weird")
    with pytest.raises(TypeError):
        set_cookie(jar, "k", "v", same_site=1)  # type: ignore[arg-type]


def test_set_cookie_rejects_bad_version():
    jar = make_simple_cookie()
    with pytest.raises(TypeError):
        set_cookie(jar, "k", "v", version="one")  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        set_cookie(jar, "k", "v", version=-1)


def test_get_cookie_returns_morsel():
    jar = parse_cookie("session=abc123")
    morsel = get_cookie(jar, "session")
    assert morsel is not None
    assert morsel.value == "abc123"


def test_get_cookie_returns_none_when_absent():
    jar = parse_cookie("session=abc123")
    assert get_cookie(jar, "missing") is None


def test_get_cookie_rejects_non_cookie():
    with pytest.raises(TypeError):
        get_cookie("not a cookie", "k")  # type: ignore[arg-type]


def test_get_cookie_rejects_empty_key():
    jar = make_simple_cookie()
    with pytest.raises(ValueError):
        get_cookie(jar, "")