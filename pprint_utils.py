"""Utilities for pretty-printing (wrapping :mod:`pprint`)."""

import pprint as _pprint

__all__ = [
    "isreadable",
    "isrecursive",
    "pformat",
    "pp",
    "pprint",
    "saferepr",
]


def pformat(obj, indent=1, width=80, depth=None, compact=False, sort_dicts=True):
    return _pprint.pformat(
        obj, indent=indent, width=width, depth=depth, compact=compact, sort_dicts=sort_dicts
    )


def pprint(obj, stream=None, indent=1, width=80, depth=None, compact=False, sort_dicts=True):
    return _pprint.pprint(
        obj,
        stream=stream,
        indent=indent,
        width=width,
        depth=depth,
        compact=compact,
        sort_dicts=sort_dicts,
    )


def pp(obj, *args, sort_dicts=False, **kwargs):
    """Pretty-print *obj* to a stream using a compact default representation.

    A thin wrapper around :func:`pprint.pp` that mirrors the standard
    library's "pretty print" shortcut. Unlike :func:`pprint`, dictionaries
    are not sorted by default and the output is written to ``sys.stdout``
    unless a ``stream`` keyword argument is supplied.

    Args:
        obj: The object to pretty-print.
        *args: Additional positional arguments forwarded to
            :func:`pprint.pformat` (for example ``indent`` or ``width``).
        sort_dicts: When ``True``, dictionary keys are sorted in the output.
            Defaults to ``False`` to match :func:`pprint.pp`.
        **kwargs: Additional keyword arguments forwarded to
            :func:`pprint.pformat` (for example ``stream``).

    Returns:
        ``None``. The formatted representation is written to the target
        stream as a side effect.

    Example:
        >>> import io
        >>> buf = io.StringIO()
        >>> _ = pp({"b": 1, "a": 2}, stream=buf)
        >>> buf.getvalue()
        "{'b': 1, 'a': 2}\\n"
    """
    return _pprint.pp(obj, *args, sort_dicts=sort_dicts, **kwargs)


def isreadable(obj):
    return _pprint.isreadable(obj)


def isrecursive(obj):
    return _pprint.isrecursive(obj)


def saferepr(obj):
    return _pprint.saferepr(obj)
