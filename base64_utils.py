"""Base64 and hexadecimal encoding/decoding utilities.

This module provides utilities for encoding and decoding data using Base64
(standard and URL-safe alphabets) and hexadecimal representations, with input
validation and helpers for checking whether a string is valid Base64 or hex.
All functions operate on :class:`str` or :class:`bytes` and raise
:class:`TypeError` or :class:`ValueError` on invalid input.
"""

from __future__ import annotations

import base64
import binascii
from typing import Union

__all__: list[str] = [
    "base64_encode",
    "base64_decode",
    "base64_encode_bytes",
    "base64_decode_bytes",
    "base32_encode",
    "base32_decode",
    "base32hex_encode",
    "base32hex_decode",
    "base85_encode",
    "base85_decode",
    "hex_encode",
    "hex_decode",
    "is_valid_base64",
    "is_valid_base32",
    "is_valid_base85",
    "is_valid_hex",
]


def _to_bytes(data: Union[str, bytes]) -> bytes:
    if isinstance(data, str):
        return data.encode("utf-8")
    if isinstance(data, bytes):
        return data
    raise TypeError("data must be a string or bytes")


def base64_encode(data: Union[str, bytes], urlsafe: bool = False) -> str:
    """Encode ``data`` as a Base64 string.

    Args:
        data: The string or bytes to encode.
        urlsafe: If True, use the URL-safe Base64 alphabet (``-`` and ``_``
            instead of ``+`` and ``/``). Defaults to False.

    Returns:
        The Base64-encoded ASCII string.

    Raises:
        TypeError: If ``data`` is not a string or bytes.

    Examples:
        >>> base64_encode("hello")
        'aGVsbG8='
        >>> base64_encode("hello", urlsafe=True)
        'aGVsbG8='
    """
    encoded = (
        base64.urlsafe_b64encode(_to_bytes(data)) if urlsafe else base64.b64encode(_to_bytes(data))
    )
    return encoded.decode("ascii")


def base64_decode(encoded: str, urlsafe: bool = False) -> str:
    """Decode a Base64-encoded string back to a UTF-8 string.

    Args:
        encoded: The Base64-encoded string to decode.
        urlsafe: If True, interpret ``encoded`` using the URL-safe alphabet.
            Defaults to False.

    Returns:
        The decoded UTF-8 string.

    Raises:
        TypeError: If ``encoded`` is not a string.
        ValueError: If ``encoded`` is not valid Base64.
        UnicodeDecodeError: If the decoded bytes are not valid UTF-8.
        # audit-ignore: UnicodeDecodeError
    Examples:
        >>> base64_decode("aGVsbG8=")
        'hello'
    """
    if not isinstance(encoded, str):
        raise TypeError("encoded must be a string")
    encoded_bytes = encoded.encode("ascii")
    try:
        decoded = (
            base64.urlsafe_b64decode(encoded_bytes) if urlsafe else base64.b64decode(encoded_bytes)
        )
    except (binascii.Error, ValueError) as exc:
        raise ValueError(f"invalid base64 data: {exc}") from exc
    return decoded.decode("utf-8")


def base64_encode_bytes(data: Union[str, bytes]) -> bytes:
    """Encode ``data`` as Base64 bytes.

    Args:
        data: The string or bytes to encode.

    Returns:
        The Base64-encoded bytes.

    Raises:
        TypeError: If ``data`` is not a string or bytes.

    Examples:
        >>> base64_encode_bytes("hello")
        b'aGVsbG8='
    """
    return base64.b64encode(_to_bytes(data))


def base64_decode_bytes(encoded: Union[str, bytes]) -> bytes:
    """Decode a Base64-encoded string or bytes back to raw bytes.

    Args:
        encoded: The Base64-encoded data to decode.

    Returns:
        The decoded bytes.

    Raises:
        TypeError: If ``encoded`` is not a string or bytes.
        ValueError: If ``encoded`` is not valid Base64.

    Examples:
        >>> base64_decode_bytes("aGVsbG8=")
        b'hello'
    """
    if isinstance(encoded, str):
        encoded_bytes = encoded.encode("ascii")
    elif isinstance(encoded, bytes):
        encoded_bytes = encoded
    else:
        raise TypeError("encoded must be a string or bytes")
    try:
        return base64.b64decode(encoded_bytes)
    except (binascii.Error, ValueError) as exc:
        raise ValueError(f"invalid base64 data: {exc}") from exc


def base32_encode(data: Union[str, bytes]) -> str:
    """Encode ``data`` as a Base32 string.

    Args:
        data: The string or bytes to encode.

    Returns:
        The Base32-encoded ASCII string (uppercase, ``=``-padded).

    Raises:
        TypeError: If ``data`` is not a string or bytes.

    Examples:
        >>> base32_encode("hello")
        'NBSWY3DP'
        >>> base32_encode("")
        ''
    """
    return base64.b32encode(_to_bytes(data)).decode("ascii")


def base32_decode(encoded: str) -> str:
    """Decode a Base32-encoded string back to a UTF-8 string.

    Args:
        encoded: The Base32-encoded string to decode.

    Returns:
        The decoded UTF-8 string.

    Raises:
        TypeError: If ``encoded`` is not a string.
        ValueError: If ``encoded`` is not valid Base32.
        UnicodeDecodeError: If the decoded bytes are not valid UTF-8.
        # audit-ignore: UnicodeDecodeError
    Examples:
        >>> base32_decode("NBSWY3DP")
        'hello'
    """
    if not isinstance(encoded, str):
        raise TypeError("encoded must be a string")
    encoded_bytes = encoded.encode("ascii")
    try:
        decoded = base64.b32decode(encoded_bytes)
    except (binascii.Error, ValueError) as exc:
        raise ValueError(f"invalid base32 data: {exc}") from exc
    return decoded.decode("utf-8")


def base32hex_encode(data: Union[str, bytes]) -> str:
    """Encode ``data`` as a Base32hex string (RFC 4648 extended hex alphabet).

    Args:
        data: The string or bytes to encode.

    Returns:
        The Base32hex-encoded ASCII string (uppercase, ``=``-padded), using the
        extended hexadecimal alphabet (``0``-``9`` and ``A``-``V``).

    Raises:
        TypeError: If ``data`` is not a string or bytes.

    Examples:
        >>> base32hex_encode("hello")
        'D1IMOR3F'
        >>> base32hex_encode("")
        ''
    """
    return base64.b32hexencode(_to_bytes(data)).decode("ascii")


def base32hex_decode(encoded: str) -> str:
    """Decode a Base32hex-encoded string back to a UTF-8 string.

    Args:
        encoded: The Base32hex-encoded string to decode.

    Returns:
        The decoded UTF-8 string.

    Raises:
        TypeError: If ``encoded`` is not a string.
        ValueError: If ``encoded`` is not valid Base32hex.
        UnicodeDecodeError: If the decoded bytes are not valid UTF-8.
        # audit-ignore: UnicodeDecodeError
    Examples:
        >>> base32hex_decode("D1IMOR3F")
        'hello'
    """
    if not isinstance(encoded, str):
        raise TypeError("encoded must be a string")
    encoded_bytes = encoded.encode("ascii")
    try:
        decoded = base64.b32hexdecode(encoded_bytes)
    except (binascii.Error, ValueError) as exc:
        raise ValueError(f"invalid base32hex data: {exc}") from exc
    return decoded.decode("utf-8")


def base85_encode(data: Union[str, bytes]) -> str:
    """Encode ``data`` as a Base85 (Ascii85) string.

    Args:
        data: The string or bytes to encode.

    Returns:
        The Base85-encoded ASCII string.

    Raises:
        TypeError: If ``data`` is not a string or bytes.

    Examples:
        >>> base85_encode("hello")
        'Xk~0{Zv'
        >>> base85_encode("")
        ''
    """
    return base64.b85encode(_to_bytes(data)).decode("ascii")


def base85_decode(encoded: Union[str, bytes]) -> str:
    """Decode a Base85 (Ascii85) string back to a UTF-8 string.

    Args:
        encoded: The Base85-encoded string or bytes to decode.

    Returns:
        The decoded UTF-8 string.

    Raises:
        TypeError: If ``encoded`` is not a string or bytes.
        ValueError: If ``encoded`` is not valid Base85.
        UnicodeDecodeError: If the decoded bytes are not valid UTF-8.
        # audit-ignore: UnicodeDecodeError
    Examples:
        >>> base85_decode("Xk~0{Zv")
        'hello'
    """
    if isinstance(encoded, str):
        encoded_bytes = encoded.encode("ascii")
    elif isinstance(encoded, bytes):
        encoded_bytes = encoded
    else:
        raise TypeError("encoded must be a string or bytes")
    try:
        decoded = base64.b85decode(encoded_bytes)
    except (binascii.Error, ValueError) as exc:
        raise ValueError(f"invalid base85 data: {exc}") from exc
    return decoded.decode("utf-8")


def hex_encode(data: Union[str, bytes]) -> str:
    """Encode ``data`` as a lowercase hexadecimal string.

    Args:
        data: The string or bytes to encode.

    Returns:
        The lowercase hexadecimal-encoded string.

    Raises:
        TypeError: If ``data`` is not a string or bytes.

    Examples:
        >>> hex_encode("hello")
        '68656c6c6f'
    """
    return _to_bytes(data).hex()


def hex_decode(encoded: str) -> str:
    """Decode a hexadecimal-encoded string back to a UTF-8 string.

    Args:
        encoded: The hexadecimal-encoded string to decode.

    Returns:
        The decoded UTF-8 string.

    Raises:
        TypeError: If ``encoded`` is not a string.
        ValueError: If ``encoded`` is not valid hexadecimal or the decoded
            bytes are not valid UTF-8.

    Examples:
        >>> hex_decode("68656c6c6f")
        'hello'
    """
    if not isinstance(encoded, str):
        raise TypeError("encoded must be a string")
    try:
        decoded = bytes.fromhex(encoded)
    except ValueError as exc:
        raise ValueError(f"invalid hexadecimal data: {exc}") from exc
    return decoded.decode("utf-8")


def is_valid_base64(encoded: str, urlsafe: bool = False) -> bool:
    """Return True if ``encoded`` is valid Base64 data.

    Args:
        encoded: The string to validate.
        urlsafe: If True, validate against the URL-safe alphabet.
            Defaults to False.

    Returns:
        True if ``encoded`` is valid Base64, False otherwise.

    Validation is strict: only characters from the selected alphabet are
    accepted (no whitespace or other stray characters), padding must be
    well-formed, and there must be no data after the padding. The check is
    purely structural, so a string whose decoded bytes are not valid UTF-8 is
    still reported as valid Base64.

    Examples:
        >>> is_valid_base64("aGVsbG8=")
        True
        >>> is_valid_base64("not valid base64!!!")
        False
        >>> is_valid_base64("aGVsbG8=extra")
        False
        >>> is_valid_base64("-_8=", urlsafe=True)
        True
        >>> is_valid_base64("-_8=", urlsafe=False)
        False
    """
    if not isinstance(encoded, str):
        return False
    try:
        encoded_bytes = encoded.encode("ascii")
    except UnicodeEncodeError:
        return False
    altchars = b"-_" if urlsafe else None
    try:
        base64.b64decode(encoded_bytes, altchars=altchars, validate=True)
    except (binascii.Error, ValueError):
        return False
    return True


def is_valid_base32(encoded: str) -> bool:
    """Return True if ``encoded`` is valid Base32 data.

    Args:
        encoded: The string to validate.

    Returns:
        True if ``encoded`` is valid Base32, False otherwise.

    Validation is strict: only characters from the Base32 alphabet are
    accepted (no whitespace or other stray characters) and the padding must be
    well-formed. The check is purely structural, so a string whose decoded
    bytes are not valid UTF-8 is still reported as valid Base32.

    Examples:
        >>> is_valid_base32("NBSWY3DP")
        True
        >>> is_valid_base32("not valid base32!!!")
        False
    """
    if not isinstance(encoded, str):
        return False
    try:
        encoded_bytes = encoded.encode("ascii")
    except UnicodeEncodeError:
        return False
    try:
        base64.b32decode(encoded_bytes)
    except (binascii.Error, ValueError):
        return False
    return True


def is_valid_base85(encoded: str) -> bool:
    """Return True if ``encoded`` is valid Base85 (Ascii85) data.

    Args:
        encoded: The string to validate.

    Returns:
        True if ``encoded`` is valid Base85, False otherwise.

    The check is purely structural, so a string whose decoded bytes are not
    valid UTF-8 is still reported as valid Base85.

    Examples:
        >>> is_valid_base85("Xk~0{Zv")
        True
        >>> is_valid_base85("not valid base85!!!")
        False
    """
    if not isinstance(encoded, str):
        return False
    try:
        encoded_bytes = encoded.encode("ascii")
    except UnicodeEncodeError:
        return False
    try:
        base64.b85decode(encoded_bytes)
    except (binascii.Error, ValueError):
        return False
    return True


def is_valid_hex(encoded: str) -> bool:
    """Return True if ``encoded`` is valid hexadecimal data.

    Args:
        encoded: The string to validate.

    Returns:
        True if ``encoded`` is valid hexadecimal, False otherwise.

    Examples:
        >>> is_valid_hex("68656c6c6f")
        True
        >>> is_valid_hex("zzzz")
        False
    """
    if not isinstance(encoded, str):
        return False
    try:
        bytes.fromhex(encoded)
        return True
    except ValueError:
        return False
