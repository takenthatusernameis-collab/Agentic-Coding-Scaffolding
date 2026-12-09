"""Utilities for simple lexical analysis (wrapping :mod:`shlex`)."""

import shlex as _shlex

__all__ = [
    "Shlex",
    "join",
    "quote",
    "split",
]


def split(s, comments=False, posix=True):
    """Split *s* into a list of tokens (wrapping ``shlex.split``).

    >>> split("foo bar 'baz qux'")
    ['foo', 'bar', 'baz qux']
    """
    if not isinstance(s, str):
        raise TypeError("s must be a str")
    return _shlex.split(s, comments=comments, posix=posix)


def quote(s):
    """Quote *s* for safe shell use (wrapping ``shlex.quote``).

    >>> quote("foo bar")
    "'foo bar'"
    """
    if not isinstance(s, str):
        raise TypeError("s must be a str")
    return _shlex.quote(s)


Shlex = _shlex.shlex


def join(split_command):
    if not isinstance(split_command, (list, tuple)):
        raise TypeError("split_command must be a list or tuple")
    if not all(isinstance(item, str) for item in split_command):
        raise TypeError("split_command items must be str")
    return _shlex.join(split_command)
