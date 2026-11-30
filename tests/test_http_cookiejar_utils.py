"""Tests for http_cookiejar_utils."""

import pytest

from http_cookiejar_utils import (
    Cookie,
    CookieJar,
    DefaultCookiePolicy,
    FileCookieJar,
    LWPCookieJar,
    clear_cookies,
    cookie_count,
    find_cookie,
    get_cookie,
    make_cookie,
    make_cookie_jar,
    make_file_jar,
    set_cookie,
)


def test_reexport_identity():
    import http.cookiejar as stdlib

    import http_cookiejar_utils as mod

    assert mod.Cookie is stdlib.Cookie
    assert mod.CookieJar is stdlib.CookieJar
    assert mod.CookiePolicy is stdlib.CookiePolicy
    assert mod.DefaultCookiePolicy is stdlib.DefaultCookiePolicy
    assert mod.FileCookieJar is stdlib.FileCookieJar
    assert mod.LoadError is stdlib.LoadError
    assert mod.LWPCookieJar is stdlib.LWPCookieJar
    assert mod.MozillaCookieJar is stdlib.MozillaCookieJar


def test_make_cookie_jar_is_empty():
    jar = make_cookie_jar()
    assert isinstance(jar, CookieJar)
    assert cookie_count(jar) == 0


def test_make_cookie_jar_with_policy():
    policy = DefaultCookiePolicy()
    jar = make_cookie_jar(policy=policy)
    assert isinstance(jar, CookieJar)
    assert jar._policy is policy


def test_make_cookie_jar_rejects_bad_policy():
    with pytest.raises(TypeError):
        make_cookie_jar(policy="strict")  # type: ignore[arg-type]


def test_make_file_jar_returns_lwp_jar():
    jar = make_file_jar("cookies.txt")
    assert isinstance(jar, LWPCookieJar)
    assert isinstance(jar, FileCookieJar)
    assert jar.filename == "cookies.txt"


def test_make_file_jar_rejects_empty_filename():
    with pytest.raises(ValueError):
        make_file_jar("")


def test_make_file_jar_rejects_non_string_filename():
    with pytest.raises(TypeError):
        make_file_jar(123)  # type: ignore[arg-type]


def test_make_file_jar_rejects_bad_delayload():
    with pytest.raises(TypeError):
        make_file_jar("cookies.txt", delayload="no")  # type: ignore[arg-type]


def test_make_file_jar_rejects_bad_policy():
    with pytest.raises(TypeError):
        make_file_jar("cookies.txt", policy="strict")  # type: ignore[arg-type]


def test_make_cookie_builds_value_object():
    cookie = make_cookie("session", "abc123", domain="example.com")
    assert isinstance(cookie, Cookie)
    assert cookie.name == "session"
    assert cookie.value == "abc123"
    assert cookie.domain == "example.com"
    assert cookie.path == "/"
    assert cookie.secure is False


def test_make_cookie_sets_all_attributes():
    cookie = make_cookie(
        "session",
        "abc123",
        domain=".example.com",
        path="/app",
        secure=True,
        expires=1700000000,
        discard=False,
        comment="a comment",
        comment_url="https://example.com/c",
        rest={"HttpOnly": ""},
        version=1,
    )
    assert cookie.secure is True
    assert cookie.expires == 1700000000
    assert cookie.discard is False
    assert cookie.comment == "a comment"
    assert cookie.comment_url == "https://example.com/c"
    assert cookie.get_nonstandard_attr("HttpOnly") == ""
    assert cookie.version == 1
    assert cookie.domain_initial_dot is True


def test_make_cookie_rejects_empty_name():
    with pytest.raises(ValueError):
        make_cookie("", "v")


def test_make_cookie_rejects_non_string_name():
    with pytest.raises(TypeError):
        make_cookie(1, "v")  # type: ignore[arg-type]


def test_make_cookie_rejects_non_string_value():
    with pytest.raises(TypeError):
        make_cookie("k", 1)  # type: ignore[arg-type]


def test_make_cookie_rejects_bad_secure():
    with pytest.raises(TypeError):
        make_cookie("k", "v", secure="yes")  # type: ignore[arg-type]


def test_make_cookie_rejects_bad_expires():
    with pytest.raises(TypeError):
        make_cookie("k", "v", expires="soon")  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        make_cookie("k", "v", expires=True)  # type: ignore[arg-type]


def test_make_cookie_rejects_bad_version():
    with pytest.raises(TypeError):
        make_cookie("k", "v", version="one")  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        make_cookie("k", "v", version=-1)


def test_make_cookie_rejects_bad_discard():
    with pytest.raises(TypeError):
        make_cookie("k", "v", discard="yes")  # type: ignore[arg-type]


def test_make_cookie_rejects_bad_rest():
    with pytest.raises(TypeError):
        make_cookie("k", "v", rest=["HttpOnly"])  # type: ignore[arg-type]


def test_set_cookie_stores_cookie():
    jar = make_cookie_jar()
    set_cookie(jar, make_cookie("session", "abc123"))
    assert cookie_count(jar) == 1


def test_set_cookie_rejects_non_jar():
    with pytest.raises(TypeError):
        set_cookie("not a jar", make_cookie("k", "v"))  # type: ignore[arg-type]


def test_set_cookie_rejects_non_cookie():
    jar = make_cookie_jar()
    with pytest.raises(TypeError):
        set_cookie(jar, "not a cookie")  # type: ignore[arg-type]


def test_get_cookie_returns_cookie():
    jar = make_cookie_jar()
    set_cookie(jar, make_cookie("session", "abc123"))
    cookie = get_cookie(jar, "session")
    assert cookie is not None
    assert cookie.value == "abc123"


def test_get_cookie_returns_none_when_absent():
    jar = make_cookie_jar()
    set_cookie(jar, make_cookie("session", "abc123"))
    assert get_cookie(jar, "missing") is None


def test_get_cookie_rejects_non_jar():
    with pytest.raises(TypeError):
        get_cookie("not a jar", "k")  # type: ignore[arg-type]


def test_get_cookie_rejects_empty_name():
    jar = make_cookie_jar()
    with pytest.raises(ValueError):
        get_cookie(jar, "")


def test_find_cookie_returns_first_match():
    jar = make_cookie_jar()
    set_cookie(jar, make_cookie("a", "1"))
    set_cookie(jar, make_cookie("b", "2"))
    cookie = find_cookie(jar, "b")
    assert cookie is not None
    assert cookie.value == "2"


def test_find_cookie_rejects_non_jar():
    with pytest.raises(TypeError):
        find_cookie("not a jar", "k")  # type: ignore[arg-type]


def test_cookie_count_counts_all():
    jar = make_cookie_jar()
    set_cookie(jar, make_cookie("a", "1"))
    set_cookie(jar, make_cookie("b", "2"))
    assert cookie_count(jar) == 2


def test_cookie_count_rejects_non_jar():
    with pytest.raises(TypeError):
        cookie_count("not a jar")  # type: ignore[arg-type]


def test_clear_cookies_empties_jar():
    jar = make_cookie_jar()
    set_cookie(jar, make_cookie("a", "1"))
    clear_cookies(jar)
    assert cookie_count(jar) == 0


def test_clear_cookies_rejects_non_jar():
    with pytest.raises(TypeError):
        clear_cookies("not a jar")  # type: ignore[arg-type]
