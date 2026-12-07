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


def wrap_text(
    text: str,
    width: int = 70,
    break_long_words: bool = True,
    break_on_hyphens: bool = True,
) -> List[str]:
    """Wrap *text* into a list of lines no longer than *width*.

    *break_long_words* controls whether words longer than *width* may be
    broken, and *break_on_hyphens* whether hyphenated words may be broken
    at hyphens, mirroring :func:`textwrap.wrap`.

    Args:
        text: The string to wrap.
        width: Maximum line width (default: 70).
        break_long_words: Allow breaking long words (default: True).
        break_on_hyphens: Allow breaking at hyphens (default: True).

    Returns:
        The wrapped lines.

    Raises:
        TypeError: If *text* is not a string, *width* is not an int, or a
            boolean flag is not a bool.
        ValueError: If *width* is less than 1.

    Examples:
        >>> wrap_text("hello world", width=5)
        ['hello', 'world']
        >>> wrap_text("superlongword", width=5, break_long_words=False)
        ['superlongword']
    """
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    if isinstance(width, bool) or not isinstance(width, int):
        raise TypeError("width must be an integer")
    if width < 1:
        raise ValueError("width must be at least 1")
    if not isinstance(break_long_words, bool):
        raise TypeError("break_long_words must be a bool")
    if not isinstance(break_on_hyphens, bool):
        raise TypeError("break_on_hyphens must be a bool")
    return textwrap.wrap(
        text,
        width=width,
        break_long_words=break_long_words,
        break_on_hyphens=break_on_hyphens,
    )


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


def fill_text(
    text: str,
    width: int = 70,
    initial_indent: str = "",
    subsequent_indent: str = "",
) -> str:
    """Fill *text* so each line is no longer than *width*.

    *initial_indent* is prepended to the first line of output and
    *subsequent_indent* to every following line, mirroring
    :func:`textwrap.fill`.

    Args:
        text: The string to fill.
        width: Maximum line width (default: 70).
        initial_indent: String prepended to the first line (default: "").
        subsequent_indent: String prepended to every line after the first
            (default: "").

    Returns:
        The filled string.

    Raises:
        TypeError: If *text* is not a string, *width* is not an int, or an
            indent argument is not a string.
        ValueError: If *width* is less than 1.

    Examples:
        >>> fill_text("hello world", width=5)
        'hello\\nworld'
        >>> fill_text("one two three four", width=7, initial_indent="->")
        '->one\\ntwo\\nthree\\nfour'
        >>> fill_text("one two three four", width=7, subsequent_indent="..")
        'one two\\n..three\\n..four'
    """
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    if isinstance(width, bool) or not isinstance(width, int):
        raise TypeError("width must be an integer")
    if width < 1:
        raise ValueError("width must be at least 1")
    if not isinstance(initial_indent, str):
        raise TypeError("initial_indent must be a string")
    if not isinstance(subsequent_indent, str):
        raise TypeError("subsequent_indent must be a string")
    return textwrap.fill(
        text,
        width=width,
        initial_indent=initial_indent,
        subsequent_indent=subsequent_indent,
    )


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
