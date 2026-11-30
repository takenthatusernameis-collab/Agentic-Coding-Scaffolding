"""Utilities wrapping the standard library :mod:`email.parser` module.

:mod:`email.parser` provides the :class:`~email.parser.Parser` and
:class:`~email.parser.BytesParser` classes used to parse email messages from
text or bytes. This module re-exports those building blocks and adds validated
helpers for the common "parse a message from a string/bytes" idioms, so
mistakes fail fast with a clear :class:`TypeError` instead of an opaque error
from deep inside the standard library.
"""

from __future__ import annotations

from email import message as _message
from email.parser import (  # type: ignore[attr-defined]
    BytesHeaderParser,
    BytesParser,
    HeaderParser,
    Parser,
)

__all__ = [
    "BytesHeaderParser",
    "BytesParser",
    "HeaderParser",
    "Parser",
    "parse_email",
    "parse_email_bytes",
]


def _require_str(name: str, value: object) -> str:
    if not isinstance(value, str):
        raise TypeError(f"{name} must be a string")
    return value


def _require_bytes(name: str, value: object) -> bytes:
    if not isinstance(value, (bytes, bytearray)):
        raise TypeError(f"{name} must be bytes")
    return bytes(value)


def parse_email(text: str) -> _message.Message:
    """Parse an RFC 2822 message from *text*.

    *text* must be a :class:`str`. Returns an
    :class:`email.message.Message` instance.

    >>> parse_email(123)
    Traceback (most recent call last):
    ...
    TypeError: text must be a string
    """
    _require_str("text", text)
    return Parser().parsestr(text)


def parse_email_bytes(data: bytes) -> _message.Message:
    """Parse an RFC 2822 message from *data* (bytes).

    *data* must be :class:`bytes` or :class:`bytearray`. Returns an
    :class:`email.message.Message` instance.

    >>> parse_email_bytes("not bytes")
    Traceback (most recent call last):
    ...
    TypeError: data must be bytes
    """
    _require_bytes("data", data)
    return BytesParser().parsebytes(data)
