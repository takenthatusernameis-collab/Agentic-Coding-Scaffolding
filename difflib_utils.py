"""Difflib utility functions for sequence comparison and diffing."""

from __future__ import annotations

import difflib
from collections.abc import Iterable, Sequence
from typing import Any

__all__: list[str] = [
    "get_close_matches",
    "ratio",
    "restore",
    "unified_diff",
    "context_diff",
    "ndiff",
]


def get_close_matches(
    word: str,
    possibilities: Any,
    n: int = 3,
    cutoff: float = 0.6,
) -> list[str]:
    return difflib.get_close_matches(word, possibilities, n=n, cutoff=cutoff)


def ratio(a: str, b: str) -> float:
    return difflib.SequenceMatcher(None, a, b).ratio()


def unified_diff(
    a: Sequence[str],
    b: Sequence[str],
    fromfile: str = "",
    tofile: str = "",
    lineterm: str = "\n",
) -> list[str]:
    return list(difflib.unified_diff(a, b, fromfile=fromfile, tofile=tofile, lineterm=lineterm))


def context_diff(
    a: Sequence[str],
    b: Sequence[str],
    fromfile: str = "",
    tofile: str = "",
    lineterm: str = "\n",
) -> list[str]:
    return list(difflib.context_diff(a, b, fromfile=fromfile, tofile=tofile, lineterm=lineterm))


def ndiff(a: Sequence[str], b: Sequence[str]) -> list[str]:
    return list(difflib.ndiff(a, b))


def restore(delta: Iterable[str], which: int) -> list[str]:
    """Extract the lines originating from one side of a diff delta.

    ``delta`` is the output of :func:`ndiff` (or :func:`difflib.Differ.compare`),
    and ``which`` selects the source side: ``1`` returns the lines originating
    from the first sequence, ``2`` the lines from the second. Line prefixes are
    stripped and the returned text preserves line endings. Any other value for
    ``which`` raises ``ValueError``, matching the standard library.

    Args:
        delta: Lines produced by :func:`ndiff` (or ``Differ.compare``).
        which: ``1`` for the first sequence, ``2`` for the second.

    Returns:
        The lines from the selected side, without diff prefixes.

    Raises:
        ValueError: If *which* is not ``1`` or ``2``.

    Examples:
        >>> diff = ndiff("one\\ntwo\\nthree\\n".splitlines(keepends=True),
        ...              "ore\\ntree\\nemu\\n".splitlines(keepends=True))
        >>> "".join(restore(diff, 1))
        'one\\ntwo\\nthree\\n'
        >>> "".join(restore(diff, 2))
        'ore\\ntree\\nemu\\n'
    """
    if which not in (1, 2):
        raise ValueError(f"which must be 1 or 2, got {which!r}")
    return list(difflib.restore(delta, which))
