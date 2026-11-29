"""Utilities wrapping the standard library :mod:`email.mime` module.

:mod:`email.mime` provides the concrete :class:`~email.message.EmailMessage`
subclasses used to build the parts of a MIME email: plain text, HTML, rich
text, images, audio, and arbitrary binary attachments. This module re-exports
those classes and adds a small set of validated factory helpers so the common
"build a message part with sane arguments" idioms fail fast with a clear
:class:`TypeError` or :class:`ValueError` instead of an opaque error from deep
inside the standard library.
"""

from __future__ import annotations

from email.mime.application import MIMEApplication
from email.mime.audio import MIMEAudio
from email.mime.base import MIMEBase
from email.mime.image import MIMEImage
from email.mime.message import MIMEMessage
from email.mime.multipart import MIMEMultipart
from email.mime.nonmultipart import MIMENonMultipart
from email.mime.text import MIMEText
from typing import Any, Optional

__all__ = [
    "MIMEApplication",
    "MIMEAudio",
    "MIMEBase",
    "MIMEImage",
    "MIMEMessage",
    "MIMEMultipart",
    "MIMENonMultipart",
    "MIMEText",
    "make_text_part",
    "make_html_part",
    "make_multipart",
    "make_attachment",
    "set_content_disposition",
]

#: The content types :class:`MIMEText` accepts as its ``_subtype``.
_VALID_TEXT_SUBTYPES = frozenset({"plain", "html", "rich", "calendar", "x-amp"})

#: The disposition values :func:`set_content_disposition` accepts.
_VALID_DISPOSITIONS = frozenset({"inline", "attachment"})


def _require_str(name: str, value: object) -> str:
    """Return *value* as a ``str`` or raise :class:`TypeError`."""
    if not isinstance(value, str):
        raise TypeError(f"{name} must be a string")
    return value


def _require_optional_str(name: str, value: object) -> Optional[str]:
    """Return *value* as a ``str`` or ``None``, rejecting other types."""
    if value is not None and not isinstance(value, str):
        raise TypeError(f"{name} must be a string or None")
    return value


def _require_charset(value: object) -> Optional[str]:
    """Return *value* as a charset name (``str``/``None``) or raise."""
    if value is not None and not isinstance(value, str):
        raise TypeError("charset must be a string or None")
    return value


def make_text_part(
    text: str,
    *,
    subtype: str = "plain",
    charset: Optional[str] = "utf-8",
) -> MIMEText:
    """Create a :class:`MIMEText` part with validated arguments.

    Args:
        text: The textual content of the part.
        subtype: The MIME subtype; one of ``plain``, ``html``, ``rich``,
            ``calendar``, or ``x-amp``.
        charset: The character set name, or ``None`` to omit it.

    Returns:
        MIMEText: The configured text part.

    Raises:
        TypeError: If *text* or *subtype* is not a string, or *charset* is
            neither a string nor ``None``.
        ValueError: If *subtype* is not a known text subtype.

    Examples:
        >>> part = make_text_part("hello")
        >>> part.get_content_type()
        'text/plain'
        >>> part.get_payload(decode=True)
        b'hello'
        >>> make_text_part("hi", subtype="bogus")
        Traceback (most recent call last):
            ...
        ValueError: subtype must be one of ['calendar', 'html', 'plain', 'rich', 'x-amp']
    """
    _require_str("text", text)
    _require_str("subtype", subtype)
    _require_charset(charset)
    if subtype not in _VALID_TEXT_SUBTYPES:
        raise ValueError(
            f"subtype must be one of {sorted(_VALID_TEXT_SUBTYPES)}"
        )
    return MIMEText(text, _subtype=subtype, _charset=charset)


def make_html_part(
    html: str,
    *,
    charset: Optional[str] = "utf-8",
) -> MIMEText:
    """Create an HTML :class:`MIMEText` part with validated arguments.

    Args:
        html: The HTML content of the part.
        charset: The character set name, or ``None`` to omit it.

    Returns:
        MIMEText: The configured ``text/html`` part.

    Raises:
        TypeError: If *html* is not a string or *charset* is neither a string
            nor ``None``.

    Examples:
        >>> part = make_html_part("<b>hi</b>")
        >>> part.get_content_type()
        'text/html'
        >>> make_html_part(123)
        Traceback (most recent call last):
            ...
        TypeError: html must be a string
    """
    _require_str("html", html)
    _require_charset(charset)
    return MIMEText(html, _subtype="html", _charset=charset)


def make_multipart(
    *parts: Any,
    subtype: str = "mixed",
) -> MIMEMultipart:
    """Create a :class:`MIMEMultipart` container of *parts*.

    Args:
        *parts: The message parts to attach, in order.
        subtype: The multipart subtype (for example ``mixed``, ``alternative``,
            ``related``, or ``signed``).

    Returns:
        MIMEMultipart: The configured multipart container.

    Raises:
        TypeError: If *subtype* is not a string.
        ValueError: If *subtype* is empty.

    Examples:
        >>> container = make_multipart(make_text_part("body"), subtype="alternative")
        >>> container.get_content_type()
        'multipart/alternative'
        >>> len(container.get_payload())
        1
        >>> make_multipart(subtype="")
        Traceback (most recent call last):
            ...
        ValueError: subtype must be a non-empty string
    """
    _require_str("subtype", subtype)
    if not subtype:
        raise ValueError("subtype must be a non-empty string")
    container = MIMEMultipart(_subtype=subtype)
    for part in parts:
        container.attach(part)
    return container


def make_attachment(
    data: bytes | bytearray | memoryview,
    *,
    filename: Optional[str] = None,
    content_type: str = "application/octet-stream",
) -> MIMEBase:
    """Create a base MIME part carrying binary *data* as an attachment.

    Args:
        data: The raw attachment bytes.
        filename: An optional filename to record in the
            ``Content-Disposition`` header.
        content_type: The MIME content type of the attachment.

    Returns:
        MIMEBase: The configured attachment part.

    Raises:
        TypeError: If *data* is not bytes-like, *filename* is neither a string
            nor ``None``, or *content_type* is not a string.
        ValueError: If *content_type* is empty or has no ``/``.

    Examples:
        >>> part = make_attachment(b"\\x00\\x01", filename="data.bin")
        >>> part.get_content_type()
        'application/octet-stream'
        >>> part.get_filename()
        'data.bin'
        >>> make_attachment("not bytes")
        Traceback (most recent call last):
            ...
        TypeError: data must be bytes-like
    """
    if not isinstance(data, (bytes, bytearray, memoryview)):
        raise TypeError("data must be bytes-like")
    _require_optional_str("filename", filename)
    _require_str("content_type", content_type)
    if not content_type or "/" not in content_type:
        raise ValueError("content_type must be a non-empty 'type/subtype' string")
    maintype, subtype = content_type.split("/", 1)
    part = MIMEBase(maintype, subtype)
    part.set_payload(bytes(data))
    if filename is not None:
        set_content_disposition(part, "attachment", filename=filename)
    return part


def set_content_disposition(
    part: MIMEBase,
    disposition: str,
    *,
    filename: Optional[str] = None,
) -> MIMEBase:
    """Set *part*'s ``Content-Disposition`` header and return it.

    Args:
        part: The message part to configure.
        disposition: Either ``inline`` or ``attachment``.
        filename: An optional filename parameter for the header.

    Returns:
        MIMEBase: The same *part*, for convenient chaining.

    Raises:
        TypeError: If *part* is not a :class:`MIMEBase`, *disposition* is not a
            string, or *filename* is neither a string nor ``None``.
        ValueError: If *disposition* is not ``inline`` or ``attachment``.

    Examples:
        >>> part = make_text_part("body")
        >>> set_content_disposition(part, "inline") is part
        True
        >>> part.get_content_disposition()
        'inline'
        >>> set_content_disposition(part, "bogus")
        Traceback (most recent call last):
            ...
        ValueError: disposition must be one of ['attachment', 'inline']
    """
    if not isinstance(part, MIMEBase):
        raise TypeError("part must be a MIMEBase instance")
    _require_str("disposition", disposition)
    _require_optional_str("filename", filename)
    if disposition not in _VALID_DISPOSITIONS:
        raise ValueError(
            f"disposition must be one of {sorted(_VALID_DISPOSITIONS)}"
        )
    if filename is not None:
        part.add_header("Content-Disposition", disposition, filename=filename)
    else:
        part.add_header("Content-Disposition", disposition)
    return part
