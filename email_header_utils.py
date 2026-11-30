"""Utilities wrapping the standard library :mod:`email.header` module.

:mod:`email.header` provides the :class:`~email.header.Header` class and the
:func:`~email.header.decode_header` / :func:`~email.header.make_header`
helpers for encoding and decoding RFC 2822 email headers that carry non-ASCII
or encoded-word content (``=?charset?encoding?encoded-text?=``). This module
re-exports those building blocks and adds validated helpers for the common
"decode an incoming header" and "build an outgoing header" idioms, so mistakes
fail fast with a clear :class:`TypeError` or :class:`ValueError` instead of an
opaque error from deep inside the standard library.
"""

from __future__ import annotations

from email.header import (  # type: ignore[attr-defined]
    Header,
    HeaderParseError,
    decode_header,
    make_header,
)

__all__ = [
    "Header",
    "HeaderParseError",
    "decode_header",
    "make_header",
    "decode_email_header",
    "encode_header",
    "is_encoded_header",
]


def _require_str(name: str, value: object) -> str:
    """Return *value* as a ``str`` or raise :class:`TypeError`."""
    if not isinstance(value, str):
        raise TypeError(f"{name} must be a string")
    return value


def _require_optional_str(name: str, value: object) -> str | None:
    """Return *value* as a ``str`` or ``None`` or raise :class:`TypeError`."""
    if value is None:
        return None
    if not isinstance(value, str):
        raise TypeError(f"{name} must be a string or None")
    return value


def decode_email_header(encoded: str) -> str:
    """Decode an RFC 2822 encoded header *string* into plain text.

    *encoded* must be a :class:`str`. Encoded words
    (``=?charset?encoding?text?=``) are decoded and unencoded text is returned
    as-is; the parts are joined into a single string.

    >>> decode_email_header(123)
    Traceback (most recent call last):
    ...
    TypeError: encoded must be a string
    >>> decode_email_header("Hello world")
    'Hello world'
    >>> decode_email_header("=?utf-8?q?Hello=20world?=")
    'Hello world'
    """
    _require_str("encoded", encoded)
    parts = decode_header(encoded)
    decoded_parts: list[str] = []
    for value, charset in parts:
        if isinstance(value, bytes):
            resolved_charset = charset or "utf-8"
            decoded_parts.append(value.decode(resolved_charset, errors="replace"))
        else:
            decoded_parts.append(value)
    return "".join(decoded_parts)


def encode_header(value: str, charset: str = "utf-8") -> str:
    """Encode a header *value* as an RFC 2822 encoded-word string.

    *value* must be a :class:`str` and *charset* a :class:`str` or ``None``;
    invalid types raise :class:`TypeError`. Returns the encoded header string
    produced by :class:`~email.header.Header`.

    >>> encode_header(123)
    Traceback (most recent call last):
    ...
    TypeError: value must be a string
    >>> encode_header("Hello world")
    'Hello world'
    """
    _require_str("value", value)
    _require_optional_str("charset", charset)
    header = Header(value, charset=charset)
    try:
        value.encode("ascii")
    except UnicodeEncodeError:
        return header.encode()
    return str(header)


def is_encoded_header(value: str) -> bool:
    """Return ``True`` when *value* contains an RFC 2822 encoded word.

    *value* must be a :class:`str`; non-strings raise :class:`TypeError`. An
    encoded word has the form ``=?charset?encoding?text?=``.

    >>> is_encoded_header(123)
    Traceback (most recent call last):
    ...
    TypeError: value must be a string
    >>> is_encoded_header("Hello world")
    False
    >>> is_encoded_header("=?utf-8?q?Hello=20world?=")
    True
    """
    _require_str("value", value)
    return "=?" in value and "?=" in value
