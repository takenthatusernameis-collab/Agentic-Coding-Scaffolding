import datetime

import pytest

import email_utils


def test_formatdate_default():
    result = email_utils.email_formatdate()
    assert isinstance(result, str) and result


def test_formatdate_usegmt():
    result = email_utils.email_formatdate(usegmt=True)
    assert isinstance(result, str) and result


def test_formatdate_localtime():
    result = email_utils.email_formatdate(localtime=True)
    assert isinstance(result, str) and result


def test_parsedate():
    result = email_utils.email_parsedate("Wed, 21 Oct 2015 07:28:00 GMT")
    assert result is not None
    assert result[0] == 2015


def test_parsedate_invalid():
    assert email_utils.email_parsedate("not a date") is None


def test_parsedate_to_datetime():
    result = email_utils.email_parsedate_to_datetime("Wed, 21 Oct 2015 07:28:00 GMT")
    assert result is not None
    assert result.year == 2015


def test_parsedate_to_datetime_invalid():
    assert email_utils.email_parsedate_to_datetime("not a date") is None


def test_mktime_tz():
    t = (2015, 10, 21, 7, 28, 0, 0, 0, 0, 0)
    result = email_utils.email_mktime_tz(t)
    assert isinstance(result, float)


def test_parseaddr():
    name, addr = email_utils.email_parseaddr("User <user@example.com>")
    assert name == "User"
    assert addr == "user@example.com"


def test_parseaddr_strict_false():
    name, addr = email_utils.email_parseaddr("user@example.com", strict=False)
    assert addr == "user@example.com"


def test_formataddr():
    result = email_utils.email_formataddr(("User", "user@example.com"))
    assert "user@example.com" in result


def test_formataddr_charset():
    result = email_utils.email_formataddr(("User", "user@example.com"), charset="ascii")
    assert "user@example.com" in result


def test_getaddresses():
    result = email_utils.email_getaddresses(["User <user@example.com>"])
    assert result == [("User", "user@example.com")]


def test_make_msgid():
    result = email_utils.email_make_msgid()
    assert result.startswith("<")
    assert result.endswith(">")


def test_make_msgid_domain():
    result = email_utils.email_make_msgid(domain="example.com")
    assert "example.com" in result


def test_quote_unquote():
    quoted = email_utils.email_quote('hello "world"')
    assert isinstance(quoted, str)
    unquoted = email_utils.email_unquote(quoted)
    assert unquoted == 'hello "world"' or unquoted == 'hello \\"world\\"'


def test_format_datetime():
    dt = datetime.datetime(2015, 10, 21, 7, 28, 0, tzinfo=datetime.timezone.utc)
    result = email_utils.email_format_datetime(dt)
    assert "2015" in result
    assert "Oct" in result


def test_parsedate_rejects_non_string():
    with pytest.raises(AttributeError):
        email_utils.email_parsedate(42)  # type: ignore[arg-type]


def test_mktime_tz_rejects_short_tuple():
    with pytest.raises(IndexError):
        email_utils.email_mktime_tz((2015, 10, 21))  # type: ignore[arg-type]


def test_mktime_tz_rejects_empty_tuple():
    with pytest.raises(IndexError):
        email_utils.email_mktime_tz(())  # type: ignore[arg-type]


def test_mktime_tz_rejects_none():
    with pytest.raises(TypeError):
        email_utils.email_mktime_tz(None)  # type: ignore[arg-type]


def test_formataddr_rejects_none():
    with pytest.raises(TypeError):
        email_utils.email_formataddr(None)  # type: ignore[arg-type]


def test_formataddr_rejects_wrong_length_pair():
    with pytest.raises(ValueError):
        email_utils.email_formataddr(("User",))  # type: ignore[arg-type]


def test_formataddr_rejects_non_string_element():
    with pytest.raises(AttributeError):
        email_utils.email_formataddr(("User", 42))  # type: ignore[arg-type]


def test_make_msgid_rejects_non_string_idstring():
    with pytest.raises(TypeError):
        email_utils.email_make_msgid(idstring=42)  # type: ignore[arg-type]


def test_quote_rejects_non_string():
    with pytest.raises(AttributeError):
        email_utils.email_quote(None)  # type: ignore[arg-type]


def test_unquote_rejects_non_string():
    with pytest.raises(TypeError):
        email_utils.email_unquote(None)  # type: ignore[arg-type]


def test_getaddresses_rejects_non_iterable():
    with pytest.raises(TypeError):
        email_utils.email_getaddresses(None)  # type: ignore[arg-type]


def test_format_datetime_rejects_non_datetime():
    with pytest.raises(AttributeError):
        email_utils.email_format_datetime(None)  # type: ignore[arg-type]
    with pytest.raises(AttributeError):
        email_utils.email_format_datetime("not a datetime")  # type: ignore[arg-type]
    with pytest.raises(AttributeError):
        email_utils.email_format_datetime([])  # type: ignore[arg-type]


def test_parseaddr_rejects_empty_list():
    with pytest.raises(IndexError):
        email_utils.email_parseaddr([])  # type: ignore[arg-type]


def test_parseaddr_returns_empty_for_invalid_input():
    assert email_utils.email_parseaddr(None) == ("", "")
    assert email_utils.email_parseaddr(42) == ("", "")
    assert email_utils.email_parseaddr({}) == ("", "")
    assert email_utils.email_parseaddr(1.5) == ("", "")


def test_formataddr_accepts_non_string_charset():
    result = email_utils.email_formataddr(("User", "user@example.com"), charset=42)
    assert "user@example.com" in result


def test_getaddresses_iterates_string():
    result = email_utils.email_getaddresses("test")
    assert isinstance(result, list)


def test_make_msgid_accepts_non_string_domain():
    result = email_utils.email_make_msgid(domain=42)
    assert "42" in result


def test_parsedate_to_datetime_returns_none_for_errors():
    assert email_utils.email_parsedate_to_datetime(None) is None
    assert email_utils.email_parsedate_to_datetime(42) is None
    assert email_utils.email_parsedate_to_datetime("not a date") is None


def test_parsedate_tz():
    result = email_utils.email_parsedate_tz("Wed, 21 Oct 2015 07:28:00 GMT")
    assert result is not None
    assert len(result) == 10
    assert result[0] == 2015
    assert result[9] == 0  # timezone offset in seconds (GMT = 0)


def test_parsedate_tz_with_offset():
    result = email_utils.email_parsedate_tz("Wed, 21 Oct 2015 07:28:00 -0500")
    assert result is not None
    assert len(result) == 10
    assert result[0] == 2015
    # timezone offset should be -18000 seconds (-5 hours)
    assert result[9] == -18000


def test_parsedate_tz_invalid():
    assert email_utils.email_parsedate_tz("not a date") is None


def test_localtime_none():
    result = email_utils.email_localtime()
    assert result is not None
    assert result.tzinfo is not None


def test_localtime_naive():
    dt = datetime.datetime(2015, 10, 21, 7, 28, 0)
    result = email_utils.email_localtime(dt)
    assert result is not None
    assert result.tzinfo is not None


def test_localtime_aware():
    dt = datetime.datetime(2015, 10, 21, 7, 28, 0, tzinfo=datetime.timezone.utc)
    result = email_utils.email_localtime(dt)
    assert result is not None
    assert result.tzinfo is not None


def test_localtime_rejects_non_datetime():
    with pytest.raises(AttributeError):
        email_utils.email_localtime("not a datetime")  # type: ignore[arg-type]
    with pytest.raises(AttributeError):
        email_utils.email_localtime(42)  # type: ignore[arg-type]


def test_encode_rfc2231():
    result = email_utils.email_encode_rfc2231("hello world")
    assert isinstance(result, str)
    assert result == "hello%20world"  # spaces are encoded


def test_encode_rfc2231_with_charset():
    result = email_utils.email_encode_rfc2231("café", charset="utf-8")
    assert isinstance(result, str)
    assert "utf-8" in result.lower()
    assert "caf" in result


def test_encode_rfc2231_rejects_non_string():
    with pytest.raises(TypeError):
        email_utils.email_encode_rfc2231(42)  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        email_utils.email_encode_rfc2231("test", charset=42)  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        email_utils.email_encode_rfc2231("test", language=42)  # type: ignore[arg-type]


def test_decode_rfc2231():
    result = email_utils.email_decode_rfc2231("hello world")
    assert result == (None, None, "hello world")


def test_decode_rfc2231_encoded():
    encoded = email_utils.email_encode_rfc2231("café", charset="utf-8")
    charset, language, value = email_utils.email_decode_rfc2231(encoded)
    assert charset == "utf-8"
    assert language == ""
    assert "caf" in value


def test_decode_rfc2231_rejects_non_string():
    with pytest.raises(TypeError):
        email_utils.email_decode_rfc2231(42)  # type: ignore[arg-type]


def test_collapse_rfc2231_value():
    result = email_utils.email_collapse_rfc2231_value("hello world")
    assert result == "hello world"


def test_collapse_rfc2231_value_encoded():
    # collapse_rfc2231_value doesn't decode; it returns the value as-is
    # decode_params is the function that does the actual decoding
    encoded = email_utils.email_encode_rfc2231("café", charset="utf-8")
    result = email_utils.email_collapse_rfc2231_value(encoded)
    assert result == encoded


def test_collapse_rfc2231_value_rejects_non_string():
    with pytest.raises(TypeError):
        email_utils.email_collapse_rfc2231_value(42)  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        email_utils.email_collapse_rfc2231_value("test", errors=42)  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        email_utils.email_collapse_rfc2231_value("test", fallback_charset=42)  # type: ignore[arg-type]


def test_decode_params():
    # decode_params returns a list of (name, value) tuples, not a dict
    params = [("name", "value"), ("charset", "utf-8")]
    result = email_utils.email_decode_params(params)
    assert isinstance(result, list)
    assert len(result) == 2


def test_decode_params_encoded():
    encoded = email_utils.email_encode_rfc2231("café", charset="utf-8")
    params = [("filename", encoded)]
    result = email_utils.email_decode_params(params)
    assert isinstance(result, list)
    # decode_params decodes the RFC 2231 encoded value
    assert result[0][0] == "filename"
    assert "caf" in result[0][1]


def test_decode_params_rejects_non_list():
    with pytest.raises(TypeError):
        email_utils.email_decode_params("not a list")  # type: ignore[arg-type]


def test_decode_params_rejects_invalid_tuples():
    with pytest.raises(TypeError):
        email_utils.email_decode_params([("name",)])  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        email_utils.email_decode_params([("name", 42)])  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        email_utils.email_decode_params([(42, "value")])  # type: ignore[arg-type]
