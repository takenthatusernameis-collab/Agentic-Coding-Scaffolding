"""Utilities for pathname pattern expansion (wrapping :mod:`glob`)."""

import glob as _glob
import os
from typing import Iterator, Optional, Sequence, Union

__all__ = [
    "escape",
    "glob_many",
    "glob_pattern",
    "has_magic",
    "iglob",
    "iglob_many",
]


def _validate_pattern(pattern: object) -> str:
    if not isinstance(pattern, str):
        raise TypeError("pattern must be a str")
    return pattern


def glob_pattern(
    pattern: str,
    *,
    root_dir: Optional[Union[str, "os.PathLike[str]"]] = None,
    dir_fd: Optional[int] = None,
    recursive: bool = False,
) -> list[str]:
    """Return a list of paths matching *pattern* (wrapping :func:`glob.glob`).

    Args:
        pattern: A shell-style pathname pattern.
        root_dir: Optional directory used as the root for relative patterns.
        dir_fd: Optional file descriptor used for relative patterns.
        recursive: When true, ``**`` matches any number of path segments.

    Returns:
        A list of matching path strings.

    Raises:
        TypeError: If ``pattern`` is not a string.

    Examples:
        >>> glob_pattern("glob_utils.py")
        ['glob_utils.py']
    """
    return _glob.glob(
        _validate_pattern(pattern),
        root_dir=root_dir,
        dir_fd=dir_fd,
        recursive=recursive,
    )


def iglob(
    pattern: str,
    *,
    root_dir: Optional[Union[str, "os.PathLike[str]"]] = None,
    dir_fd: Optional[int] = None,
    recursive: bool = False,
) -> Iterator[str]:
    """Yield paths matching *pattern* lazily (wrapping :func:`glob.iglob`).

    Args:
        pattern: A shell-style pathname pattern.
        root_dir: Optional directory used as the root for relative patterns.
        dir_fd: Optional file descriptor used for relative patterns.
        recursive: When true, ``**`` matches any number of path segments.

    Yields:
        Matching path strings.

    Raises:
        TypeError: If ``pattern`` is not a string.

    Examples:
        >>> sorted(iglob("glob_utils.py"))
        ['glob_utils.py']
    """
    return _glob.iglob(
        _validate_pattern(pattern),
        root_dir=root_dir,
        dir_fd=dir_fd,
        recursive=recursive,
    )


def glob_many(
    patterns: Sequence[str],
    *,
    root_dir: Optional[Union[str, "os.PathLike[str]"]] = None,
    dir_fd: Optional[int] = None,
    recursive: bool = False,
) -> list[str]:
    """Return paths matching any pattern in *patterns*.

    Each pattern is expanded with :func:`glob_pattern` and the results are
    concatenated in order. Duplicate paths are preserved so callers can decide
    whether to de-duplicate.

    Args:
        patterns: A sequence of shell-style pathname patterns.
        root_dir: Optional directory used as the root for relative patterns.
        dir_fd: Optional file descriptor used for relative patterns.
        recursive: When true, ``**`` matches any number of path segments.

    Returns:
        A list of matching path strings across all patterns.

    Raises:
        TypeError: If ``patterns`` is not a list or tuple, or if any element
            is not a string.

    Examples:
        >>> sorted(glob_many(["glob_utils.py", "fnmatch_utils.py"]))
        ['fnmatch_utils.py', 'glob_utils.py']
    """
    if not isinstance(patterns, (list, tuple)):
        raise TypeError("patterns must be a list or tuple")
    results: list[str] = []
    for pattern in patterns:
        results.extend(
            glob_pattern(
                pattern, root_dir=root_dir, dir_fd=dir_fd, recursive=recursive
            )
        )
    return results


def iglob_many(
    patterns: Sequence[str],
    *,
    root_dir: Optional[Union[str, "os.PathLike[str]"]] = None,
    dir_fd: Optional[int] = None,
    recursive: bool = False,
) -> Iterator[str]:
    """Yield paths matching any pattern in *patterns* lazily.

    Each pattern is expanded with :func:`iglob` and the iterators are chained
    in order.

    Args:
        patterns: A sequence of shell-style pathname patterns.
        root_dir: Optional directory used as the root for relative patterns.
        dir_fd: Optional file descriptor used for relative patterns.
        recursive: When true, ``**`` matches any number of path segments.

    Yields:
        Matching path strings across all patterns.

    Raises:
        TypeError: If ``patterns`` is not a list or tuple, or if any element
            is not a string.

    Examples:
        >>> sorted(iglob_many(["glob_utils.py", "fnmatch_utils.py"]))
        ['fnmatch_utils.py', 'glob_utils.py']
    """
    if not isinstance(patterns, (list, tuple)):
        raise TypeError("patterns must be a list or tuple")
    for pattern in patterns:
        _validate_pattern(pattern)
    return _iglob_many_iter(patterns, root_dir, dir_fd, recursive)


def _iglob_many_iter(
    patterns: Sequence[str],
    root_dir: Optional[Union[str, "os.PathLike[str]"]],
    dir_fd: Optional[int],
    recursive: bool,
) -> Iterator[str]:
    for pattern in patterns:
        yield from iglob(
            pattern, root_dir=root_dir, dir_fd=dir_fd, recursive=recursive
        )


def escape(pathname: str) -> str:
    """Escape special characters in *pathname* (wrapping :func:`glob.escape`).

    Args:
        pathname: A pathname that may contain glob metacharacters.

    Returns:
        The pathname with special characters escaped.

    Raises:
        TypeError: If ``pathname`` is not a string.

    Examples:
        >>> escape("a*b.txt")
        'a[*]b.txt'
    """
    return _glob.escape(_validate_pattern(pathname))


def has_magic(pathname: str) -> bool:
    """Return True if *pathname* contains glob metacharacters.

    Args:
        pathname: A pathname to inspect.

    Returns:
        True when *pathname* contains any of ``*?[``.

    Raises:
        TypeError: If ``pathname`` is not a string.

    Examples:
        >>> has_magic("*.txt")
        True
        >>> has_magic("foo.txt")
        False
    """
    return _glob.has_magic(_validate_pattern(pathname))
