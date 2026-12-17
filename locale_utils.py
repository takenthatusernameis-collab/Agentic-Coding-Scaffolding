"""Locale utility functions for working with locale identifiers and language tags.

This module wraps the standard library :mod:`locale` module and complements it
with helpers for working with locale identifiers and language tags.
"""

from __future__ import annotations

import locale
from typing import Optional

__all__ = [
    "normalize_locale",
    "language_code",
    "region_code",
    "is_valid_locale",
    "getdefaultlocale",
    "normalize",
    "strcoll",
    "strxfrm",
    "format_string",
    "currency",
    "atof",
    "atoi",
    "delocalize",
    "localeconv",
    "nl_langinfo",
    "setlocale",
]


def normalize_locale(value: str) -> str:
    """Normalize a locale string to ``language_REGION`` form."""
    if not isinstance(value, str):
        raise TypeError("value must be a str")
    parts = [p for p in value.replace("-", "_").split("_") if p]
    language = parts[0].lower() if parts else ""
    region = parts[1].upper() if len(parts) > 1 else ""
    return f"{language}_{region}" if region else language


def language_code(value: str) -> str:
    """Extract the language code from a locale string."""
    if not isinstance(value, str):
        raise TypeError("value must be a str")
    return value.replace("-", "_").split("_")[0].lower()


def region_code(value: str) -> str:
    """Extract the region code from a locale string."""
    if not isinstance(value, str):
        raise TypeError("value must be a str")
    parts = value.replace("-", "_").split("_")
    return parts[1].upper() if len(parts) > 1 else ""


def is_valid_locale(value: str) -> bool:
    """Return True if value looks like a valid locale identifier."""
    if not isinstance(value, str):
        return False
    raw_parts = value.replace("-", "_").split("_")
    # Reject empty parts (from double separators like en--US or en__US)
    if any(p == "" for p in raw_parts):
        return False
    # Only allow up to 2 parts (language and optional region)
    if len(raw_parts) > 2:
        return False
    if not raw_parts[0].isalpha() or len(raw_parts[0]) not in (2, 3):
        return False
    if len(raw_parts) > 1 and (not raw_parts[1].isalpha() or len(raw_parts[1]) not in (2, 3)):
        return False
    return True


def getdefaultlocale() -> Optional[tuple[str, Optional[str]]]:
    """Return the current locale setting as a ``(language_code, encoding)`` tuple.

    Delegates to :func:`locale.getdefaultlocale`. Returns ``(None, None)`` when
    the locale cannot be determined.

    Returns:
        A tuple of the language code and the encoding, or ``(None, None)``.

    Examples:
        >>> result = getdefaultlocale()
        >>> isinstance(result, tuple) and len(result) == 2
        True
    """
    return locale.getdefaultlocale()  # type: ignore[return-value]


def normalize(locale_name: str) -> str:
    """Return a normalized locale code for *locale_name*.

    Delegates to :func:`locale.normalize`. The result is formatted for use with
    :func:`locale.setlocale` and is returned unchanged when normalization fails.

    Args:
        locale_name: The locale name to normalize. Must be a string.

    Returns:
        The normalized locale code.

    Raises:
        TypeError: If ``locale_name`` is not a string.

    Examples:
        >>> isinstance(normalize("en_US"), str)
        True
    """
    if not isinstance(locale_name, str):
        raise TypeError("locale_name must be a str")
    return locale.normalize(locale_name)


def strcoll(string1: str, string2: str) -> int:
    """Compare two strings according to the current locale.

    Delegates to :func:`locale.strcoll`. Returns a negative value when
    ``string1`` sorts before ``string2``, zero when they are equal, and a
    positive value otherwise.

    Args:
        string1: The first string to compare.
        string2: The second string to compare.

    Returns:
        An integer indicating the collation order.

    Raises:
        TypeError: If either argument is not a string.

    Examples:
        >>> isinstance(strcoll("abc", "abd"), int)
        True
    """
    if not isinstance(string1, str) or not isinstance(string2, str):
        raise TypeError("string1 and string2 must be strings")
    return locale.strcoll(string1, string2)


def strxfrm(string: str) -> str:
    """Return a string that sorts according to the current locale.

    Delegates to :func:`locale.strxfrm`. The transformed string can be used for
    locale-aware comparisons with ordinary string comparison.

    Args:
        string: The string to transform. Must be a string.

    Returns:
        The locale-transformed string.

    Raises:
        TypeError: If ``string`` is not a string.

    Examples:
        >>> isinstance(strxfrm("abc"), str)
        True
    """
    if not isinstance(string, str):
        raise TypeError("string must be a str")
    return locale.strxfrm(string)


def format_string(format_spec: str, val, grouping: bool = False, monetary: bool = False) -> str:
    """Format a number according to the current locale.

    Delegates to :func:`locale.format_string`. See :func:`locale.format_string`
    for the meaning of *format_spec*, *val*, *grouping*, and *monetary*.

    Args:
        format_spec: The format specification.
        val: The value to format.
        grouping: Whether to use grouping (thousands separators).
        monetary: Whether to use monetary formatting.

    Returns:
        The formatted string.

    Raises:
        TypeError: If ``format_spec`` is not a string.

    Examples:
        >>> isinstance(format_string("%d", 42), str)
        True
    """
    if not isinstance(format_spec, str):
        raise TypeError("format_spec must be a str")
    return locale.format_string(format_spec, val, grouping=grouping, monetary=monetary)


def currency(val, symbol: bool = True, grouping: bool = False, international: bool = False) -> str:
    """Format a number as a currency string according to the current locale.

    Delegates to :func:`locale.currency`.

    Args:
        val: The numeric value to format.
        symbol: Whether to include the currency symbol.
        grouping: Whether to use grouping (thousands separators).
        international: Whether to use the international currency symbol.

    Returns:
        The formatted currency string.

    Raises:
        TypeError: If ``symbol``, ``grouping``, or ``international`` is not a bool.

    Examples:
        >>> callable(currency)
        True
        >>> try:
        ...     currency(1.0, symbol="yes")
        ... except TypeError:
        ...     pass
    """
    for name, value in (
        ("symbol", symbol),
        ("grouping", grouping),
        ("international", international),
    ):
        if not isinstance(value, bool):
            raise TypeError(f"{name} must be a bool")
    return locale.currency(val, symbol=symbol, grouping=grouping, international=international)


def atof(string: str) -> float:
    """Parse a localized string into a floating-point number.

    Delegates to :func:`locale.atof`.

    Args:
        string: The localized number string to parse. Must be a string.

    Returns:
        The parsed floating-point number.

    Raises:
        TypeError: If ``string`` is not a string.
        ValueError: If ``string`` cannot be parsed as a number.  # audit-ignore: ValueError

    Examples:
        >>> isinstance(atof("1234.56"), float)
        True
    """
    if not isinstance(string, str):
        raise TypeError("string must be a str")
    return locale.atof(string)


def atoi(string: str) -> int:
    """Parse a localized string into an integer.

    Delegates to :func:`locale.atoi`.

    Args:
        string: The localized integer string to parse. Must be a string.

    Returns:
        The parsed integer.

    Raises:
        TypeError: If ``string`` is not a string.
        ValueError: If ``string`` cannot be parsed as an integer.  # audit-ignore: ValueError

    Examples:
        >>> isinstance(atoi("1234"), int)
        True
    """
    if not isinstance(string, str):
        raise TypeError("string must be a str")
    return locale.atoi(string)


def delocalize(string: str) -> str:
    """Remove locale-specific formatting from a number string.

    Delegates to :func:`locale.delocalize`. This reverses the effect of
    :func:`format_string` by stripping grouping separators and converting the
    decimal point to a period.

    Args:
        string: The localized number string. Must be a string.

    Returns:
        The delocalized string.

    Raises:
        TypeError: If ``string`` is not a string.

    Examples:
        >>> isinstance(delocalize("1,234.56"), str)
        True
    """
    if not isinstance(string, str):
        raise TypeError("string must be a str")
    return locale.delocalize(string)


def localeconv() -> dict[str, object]:
    """Return the locale conventions as a dictionary.

    Delegates to :func:`locale.localeconv`. Returns a dictionary of locale
    conventions (such as ``decimal_point`` and ``thousands_sep``) for the
    current locale.

    Returns:
        A dictionary of locale conventions.

    Examples:
        >>> isinstance(localeconv(), dict)
        True
    """
    return locale.localeconv()  # type: ignore[return-value]


def nl_langinfo(key: int) -> str:
    """Return locale-specific information for *key*.

    Delegates to :func:`locale.nl_langinfo`. *key* must be a platform
    ``nl_langinfo`` constant (for example ``CODESET`` or ``D_T_FMT``).

    Args:
        key: A locale information constant.

    Returns:
        The locale-specific information as a string.

    Raises:
        TypeError: If *key* is not a plain ``int`` (including ``bool``).
        ValueError: If *key* is not a valid ``nl_langinfo`` key.  # audit-ignore: ValueError
        locale.Error: If *key* is not supported on this platform.  # audit-ignore: Error

    Examples:
        >>> isinstance(nl_langinfo(locale.CODESET), str)
        True
    """
    if isinstance(key, bool) or not isinstance(key, int):
        raise TypeError("key must be an int")
    return locale.nl_langinfo(key)


def setlocale(category: int, locale_name: str | tuple[str, ...] | None = None) -> str:
    """Set or query the locale for *category*.

    Delegates to :func:`locale.setlocale`. Sets the locale for *category* to
    *locale_name* and returns the new locale setting as a string. When
    *locale_name* is ``None``, returns the current setting without changing it.

    Args:
        category: A locale category constant (one of ``LC_CTYPE``, ``LC_COLLATE``,
            ``LC_TIME``, ``LC_MONETARY``, ``LC_MESSAGES``, ``LC_NUMERIC``,
            ``LC_ALL``).
        locale_name: The locale name to set, a ``(language, encoding)`` tuple, or
            ``None`` to query the current setting.

    Returns:
        The new locale setting as a string.

    Raises:
        TypeError: If *category* is not a plain ``int`` (including ``bool``) or
            *locale_name* is not a ``str``, a tuple of ``str``, or ``None``.
        locale.Error: If *locale_name* is not supported on this platform.  # audit-ignore: Error

    Examples:
        >>> isinstance(setlocale(locale.LC_CTYPE), str)
        True
    """
    if isinstance(category, bool) or not isinstance(category, int):
        raise TypeError("category must be an int")
    if locale_name is not None:
        if isinstance(locale_name, str):
            pass
        elif isinstance(locale_name, tuple):
            if not all(isinstance(part, str) for part in locale_name):
                raise TypeError("locale_name must be a str, a tuple of str, or None")
        else:
            raise TypeError("locale_name must be a str, a tuple of str, or None")
    return locale.setlocale(category, locale_name)
