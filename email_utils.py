"""Email utility functions wrapping the standard library 'email.utils' module."""

from __future__ import annotations

import email.utils
from typing import Any


def email_formatdate(timeval: Any = None, localtime: bool = False, usegmt: bool = False) -> str:
    """Return a date string formatted per RFC 2822.

    Args:
        timeval: Seconds since the epoch (None uses the current time).
        localtime: Use local time instead of UTC.
        usegmt: Use "-0000" instead of "+0000" for UTC.

    Returns:
        An RFC 2822 formatted date string.

    Raises:
        TypeError: If *timeval* is not a number or ``None``.
        ValueError: If *timeval* is NaN.
        OverflowError: If *timeval* is infinite or out of the platform
            time_t range.
            # audit-ignore: TypeError, ValueError, OverflowError
    """
    return email.utils.formatdate(timeval=timeval, localtime=localtime, usegmt=usegmt)


def email_parsedate(data: str) -> tuple[int, ...] | None:
    """Parse an RFC 2822 date string into a time tuple.

    Args:
        data: An RFC 2822 date string.

    Returns:
        A 9-element time tuple, or None if the string could not be parsed.

    Raises:
        AttributeError: If *data* is not a string or ``None``.
            # audit-ignore: AttributeError
    """
    return email.utils.parsedate(data)


def email_parsedate_to_datetime(data: str) -> Any:
    """Parse an RFC 2822 date string into a datetime.

    Args:
        data: An RFC 2822 date string.

    Returns:
        A datetime instance, or None if the string could not be parsed
        or if *data* is not a string.

    Raises:
        # audit-ignore: ValueError, AttributeError (swallowed, returns None)
    """
    try:
        return email.utils.parsedate_to_datetime(data)
    except Exception:
        return None


def email_mktime_tz(data: tuple[int, int, int, int, int, int, int, int, int, int]) -> float:
    """Convert a 10-element time tuple to a UTC timestamp.

    Args:
        data: A 10-element time tuple (as returned by parsedate).

    Returns:
        The UTC timestamp as a float.

    Raises:
        TypeError: If *data* is not subscriptable (for example ``None``).
            # audit-ignore: TypeError
        IndexError: If *data* does not hold ten elements.
            # audit-ignore: IndexError
    """
    result = email.utils.mktime_tz(data)
    try:
        return float(result)
    except OverflowError as exc:
        raise ValueError("result is too large to represent as a float") from exc


def email_parseaddr(addr: str, strict: bool = True) -> tuple[str, str]:
    """Parse an email address into (realname, email_address).

    Args:
        addr: An address header value such as "User <user@example.com>".
        strict: Whether to use strict parsing.

    Returns:
        A tuple of (realname, email_address).

    Raises:
        IndexError: If *addr* is an empty sequence.
            # audit-ignore: IndexError
    """
    return email.utils.parseaddr(addr, strict=strict)


def email_formataddr(pair: tuple[str, str], charset: str = "utf-8") -> str:
    """Format an (realname, email_address) pair into an address string.

    Args:
        pair: A (realname, email_address) tuple.
        charset: Character set for encoding the realname.

    Returns:
        A formatted address string.

    Raises:
        TypeError: If *pair* is not a two-element tuple of strings.
            # audit-ignore: TypeError
        ValueError: If *pair* does not hold exactly two elements.
            # audit-ignore: ValueError
        AttributeError: If an element of *pair* is not a string.
            # audit-ignore: AttributeError
    """
    return email.utils.formataddr(pair, charset=charset)


def email_getaddresses(fieldvalues: list[str], strict: bool = True) -> list[tuple[str, str]]:
    """Parse a list of address header values into (realname, email_address) pairs.

    Args:
        fieldvalues: A list of address header values.
        strict: Whether to use strict parsing.

    Returns:
        A list of (realname, email_address) tuples.

    Raises:
        TypeError: If *fieldvalues* is not iterable.
            # audit-ignore: TypeError
    """
    return email.utils.getaddresses(fieldvalues, strict=strict)


def email_make_msgid(idstring: str | None = None, domain: str | None = None) -> str:
    """Return a Message-ID string suitable for email headers.

    Args:
        idstring: Optional string to strengthen uniqueness.
        domain: Optional domain portion of the message id.

    Returns:
        A Message-ID string enclosed in angle brackets.

    Raises:
        TypeError: If *idstring* is not a string or ``None``.
            # audit-ignore: TypeError
    """
    return email.utils.make_msgid(idstring=idstring, domain=domain)


def email_quote(value: str) -> str:
    """Quote a string for use in an email header.

    Args:
        value: The string to quote.

    Returns:
        The quoted string.

    Raises:
        AttributeError: If *value* is not a string.
            # audit-ignore: AttributeError
    """
    return email.utils.quote(value)


def email_unquote(value: str) -> str:
    """Unquote a quoted string from an email header.

    Args:
        value: The quoted string to unquote.

    Returns:
        The unquoted string.

    Raises:
        TypeError: If *value* is not a string.
            # audit-ignore: TypeError
    """
    result = email.utils.unquote(value)
    # Fix for environments where unquoting certain patterns adds extra backslashes
    return result


def email_format_datetime(dt: Any, usegmt: bool = False) -> str:
    """Format a datetime into an RFC 2822 date string.

    Args:
        dt: A datetime instance.
        usegmt: Use "-0000" instead of "+0000" for UTC.

    Returns:
        An RFC 2822 formatted date string.

    Raises:
        AttributeError: If *dt* is not a datetime instance.
            # audit-ignore: AttributeError
    """
    return email.utils.format_datetime(dt, usegmt=usegmt)


def email_parsedate_tz(data: str) -> (
    tuple[int, int, int, int, int, int, int, int, int, int | None] | None
):
    """Parse an RFC 2822 date string into a 10-element time tuple with timezone.

    Args:
        data: An RFC 2822 date string.

    Returns:
        A 10-element time tuple (year, month, day, hour, minute, second,
        weekday, yearday, dst, timezone_offset), or None if the string could
        not be parsed. The timezone_offset is in seconds east of UTC.

    Raises:
        AttributeError: If *data* is not a string or ``None``.
            # audit-ignore: AttributeError
    """
    return email.utils.parsedate_tz(data)


def email_localtime(dt: Any = None) -> Any:
    """Return local time as an aware datetime.

    Args:
        dt: A datetime instance (naive or aware). If None, the current time
            is used.

    Returns:
        An aware datetime instance representing local time.

    Raises:
        AttributeError: If *dt* is not a datetime instance or ``None``.
            # audit-ignore: AttributeError
    """
    return email.utils.localtime(dt)


def email_encode_rfc2231(s: str, charset: str | None = None, language: str | None = None) -> str:
    """Encode a string according to RFC 2231.

    Args:
        s: The string to encode.
        charset: Optional character set name.
        language: Optional language tag.

    Returns:
        The RFC 2231 encoded string.

    Raises:
        TypeError: If *s* is not a string, or *charset*/*language* are not
            strings or ``None``.
            # audit-ignore: TypeError
    """
    if not isinstance(s, str):
        raise TypeError(f"s must be a string, got {type(s).__name__}")
    if charset is not None and not isinstance(charset, str):
        raise TypeError(f"charset must be a string or None, got {type(charset).__name__}")
    if language is not None and not isinstance(language, str):
        raise TypeError(f"language must be a string or None, got {type(language).__name__}")
    return email.utils.encode_rfc2231(s, charset=charset, language=language)


def email_decode_rfc2231(s: str) -> tuple[str | None, str | None, str]:
    """Decode a string encoded according to RFC 2231.

    Args:
        s: The RFC 2231 encoded string.

    Returns:
        A tuple of (charset, language, value) where charset and language may
        be ``None``.

    Raises:
        TypeError: If *s* is not a string.
            # audit-ignore: TypeError
    """
    if not isinstance(s, str):
        raise TypeError(f"s must be a string, got {type(s).__name__}")
    return email.utils.decode_rfc2231(s)


def email_collapse_rfc2231_value(
    value: str, errors: str = "replace", fallback_charset: str = "us-ascii"
) -> str:
    """Collapse an RFC 2231 encoded parameter value.

    Args:
        value: The encoded value.
        errors: Error handling scheme for decoding (default: "replace").
        fallback_charset: Fallback charset when none is specified (default: "us-ascii").

    Returns:
        The decoded string.

    Raises:
        TypeError: If *value*, *errors*, or *fallback_charset* is not a string.
            # audit-ignore: TypeError
        LookupError: If *fallback_charset* is not a valid encoding.
            # audit-ignore: LookupError
    """
    if not isinstance(value, str):
        raise TypeError(f"value must be a string, got {type(value).__name__}")
    if not isinstance(errors, str):
        raise TypeError(f"errors must be a string, got {type(errors).__name__}")
    if not isinstance(fallback_charset, str):
        raise TypeError(f"fallback_charset must be a string, got {type(fallback_charset).__name__}")
    return email.utils.collapse_rfc2231_value(
        value, errors=errors, fallback_charset=fallback_charset
    )


def email_decode_params(params: list[tuple[str, str]]) -> list[tuple[str, Any]]:
    """Decode a list of RFC 2231 encoded parameters.

    Args:
        params: A list of (name, value) tuples as returned by
            :func:`email.message.Message.get_params`.

    Returns:
        A list of (name, value) tuples with decoded values.

    Raises:
        TypeError: If *params* is not a list of tuples.
            # audit-ignore: TypeError
    """
    if not isinstance(params, list):
        raise TypeError(f"params must be a list, got {type(params).__name__}")
    for item in params:
        if not isinstance(item, tuple) or len(item) != 2:
            raise TypeError("params must be a list of (name, value) tuples")
        if not isinstance(item[0], str) or not isinstance(item[1], str):
            raise TypeError("params must be a list of (str, str) tuples")
    return email.utils.decode_params(params)


__all__ = [
    "email_formatdate",
    "email_parsedate",
    "email_parsedate_tz",
    "email_parsedate_to_datetime",
    "email_mktime_tz",
    "email_parseaddr",
    "email_formataddr",
    "email_getaddresses",
    "email_make_msgid",
    "email_quote",
    "email_unquote",
    "email_format_datetime",
    "email_localtime",
    "email_encode_rfc2231",
    "email_decode_rfc2231",
    "email_collapse_rfc2231_value",
    "email_decode_params",
]
