"""Tests for email_header_utils."""

import pytest

from email_header_utils import (
    Header,
    HeaderParseError,
    decode_email_header,
    decode_header,
    encode_header,
    is_encoded_header,
    make_header,
)


def test_reexport_identity():
    import email_header_utils as mod

    assert mod.Header is Header
    assert mod.HeaderParseError is HeaderParseError
    assert mod.decode_header is decode_header
    assert mod.make_header is make_header


def test_decode_email_header_plain_text():
    assert decode_email_header("Hello world") == "Hello world"


def test_decode_email_header_encoded_words():
    assert decode_email_header("=?utf-8?q?Hello=20world?=") == "Hello world"


def test_decode_email_header_multiple_parts():
    assert decode_email_header("Hello =?utf-8?q?world?=") == "Hello world"


def test_decode_email_header_rejects_non_string():
    with pytest.raises(TypeError):
        decode_email_header(123)  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        decode_email_header(b"bytes")  # type: ignore[arg-type]


def test_encode_header_ascii():
    assert encode_header("Hello world") == "Hello world"


def test_encode_header_non_ascii():
    encoded = encode_header("Café")
    assert encoded.startswith("=?")
    assert encoded.endswith("?=")
    assert decode_email_header(encoded) == "Café"


def test_encode_header_rejects_bad_inputs():
    with pytest.raises(TypeError):
        encode_header(123)  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        encode_header("text", charset=123)  # type: ignore[arg-type]


def test_is_encoded_header_false():
    assert is_encoded_header("Hello world") is False
    assert is_encoded_header("") is False


def test_is_encoded_header_true():
    assert is_encoded_header("=?utf-8?q?Hello=20world?=") is True
    assert is_encoded_header("=?ISO-8859-1?q?=A0?=") is True


def test_is_encoded_header_rejects_non_string():
    with pytest.raises(TypeError):
        is_encoded_header(123)  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        is_encoded_header(None)  # type: ignore[arg-type]
