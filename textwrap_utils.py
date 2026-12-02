"""Text wrapping utility functions."""

import textwrap
from typing import List

__all__ = [
    "dedent_text",
    "fill_text",
    "indent_text",
    "shorten_text",
    "wrap_preserving_breaks",
    "wrap_text",
]


def wrap_text(text: str, width: int = 70) -> List[str]:
    """Wrap *text* into a list of lines no longer than *width*."""
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    if isinstance(width, bool) or not isinstance(width, int):
        raise TypeError("width must be an integer")
    if width < 1:
        raise ValueError("width must be at least 1")
    return textwrap.wrap(text, width=width)


def shorten_text(text: str, width: int, placeholder: str = "...") -> str:
    """Shorten *text* to fit within *width*, appending *placeholder* if trimmed."""
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    if isinstance(width, bool) or not isinstance(width, int):
        raise TypeError("width must be an integer")
    if width < 1:
        raise ValueError("width must be at least 1")
    if not isinstance(placeholder, str):
        raise TypeError("placeholder must be a string")
    return textwrap.shorten(text, width=width, placeholder=placeholder)


def dedent_text(text: str) -> str:
    """Remove common leading whitespace from every line of *text*."""
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    return textwrap.dedent(text)


def indent_text(text: str, prefix: str) -> str:
    """Indent every line of *text* with *prefix*."""
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    if not isinstance(prefix, str):
        raise TypeError("prefix must be a string")
    return textwrap.indent(text, prefix)


def fill_text(text: str, width: int = 70) -> str:
    """Fill *text* so each line is no longer than *width*."""
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    if isinstance(width, bool) or not isinstance(width, int):
        raise TypeError("width must be an integer")
    if width < 1:
        raise ValueError("width must be at least 1")
    return textwrap.fill(text, width=width)


def wrap_preserving_breaks(text: str, width: int = 70) -> str:
    """Wrap *text* to *width* while preserving existing line breaks.

    Each existing line of *text* is wrapped independently (as if by
    :func:`textwrap.wrap`) and the pieces are rejoined with newlines, so
    blank lines and explicit line breaks are preserved instead of being
    collapsed. This differs from :func:`fill_text`, which treats the whole
    input as a single paragraph and collapses all whitespace. Lines that
    contain only whitespace are kept verbatim.

    Args:
        text: The string to wrap.
        width: Maximum line width (default: 70).

    Returns:
        The wrapped string with the original line structure preserved.

    Raises:
        TypeError: If *text* is not a string or *width* is not an integer.
        ValueError: If *width* is less than 1.

    Examples:
        >>> wrap_preserving_breaks("hello world", 5)
        'hello\\nworld'
        >>> wrap_preserving_breaks("one two three", 7)
        'one two\\nthree'
        >>> wrap_preserving_breaks("a\\n\\nb", 5)
        'a\\n\\nb'
        >>> wrap_preserving_breaks("  \\nx", 5)
        '  \\nx'
    """
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    if isinstance(width, bool) or not isinstance(width, int):
        raise TypeError("width must be an integer")
    if width < 1:
        raise ValueError("width must be at least 1")
    wrapped: List[str] = []
    for line in text.split("\n"):
        pieces = textwrap.wrap(line, width=width)
        if pieces:
            wrapped.extend(pieces)
        else:
            wrapped.append(line)
    return "\n".join(wrapped)
