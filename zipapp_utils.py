"""Zipapp utility functions.

This module wraps :mod:`zipapp` with argument validation so callers receive
clear ``TypeError`` or ``ValueError`` exceptions instead of opaque failures.
"""

from __future__ import annotations

import zipapp
import zipfile
from pathlib import Path
from typing import Callable, Optional, Union

__all__ = [
    "ZipAppError",
    "create_archive",
    "get_interpreter",
    "create_zipapp",
    "get_zipapp_interpreter",
    "is_zipapp_archive",
]


# Re-export exception
ZipAppError = zipapp.ZipAppError

PathLikeOrStr = Union[str, Path]


def _validate_path_like(value, param_name: str) -> None:
    if not isinstance(value, (str, Path)):
        raise TypeError(
            f"{param_name} must be a path-like object, got {type(value).__name__}"
        )


def _validate_optional_str(value, param_name: str) -> None:
    if value is not None and not isinstance(value, str):
        raise TypeError(
            f"{param_name} must be a string or None, got {type(value).__name__}"
        )


def _validate_optional_callable(value, param_name: str) -> None:
    if value is not None and not callable(value):
        raise TypeError(
            f"{param_name} must be callable or None, got {type(value).__name__}"
        )


def _validate_bool(value, param_name: str) -> None:
    if not isinstance(value, bool):
        raise TypeError(
            f"{param_name} must be a bool, got {type(value).__name__}"
        )


def create_archive(
    source: Union[str, Path],
    target: Optional[Union[str, Path]] = None,
    interpreter: Optional[str] = None,
    main: Optional[str] = None,
    filter: Optional[Callable[[Path], bool]] = None,
    compressed: bool = False,
) -> None:
    """Create an application archive from source.

    Args:
        source: Path to the source directory or file.
        target: Optional path for the output archive.
        interpreter: Optional interpreter shebang line.
        main: Optional entry point in ``module:function`` format.
        filter: Optional callable to filter which files to include.
        compressed: Whether to compress the archive.

    Raises:
        TypeError: If an argument has an invalid type.
        ZipAppError: If the archive cannot be created.  # audit-ignore: ZipAppError
    """
    _validate_path_like(source, "source")
    if target is not None:
        _validate_path_like(target, "target")
    _validate_optional_str(interpreter, "interpreter")
    _validate_optional_str(main, "main")
    _validate_optional_callable(filter, "filter")
    _validate_bool(compressed, "compressed")
    return zipapp.create_archive(
        source=source,
        target=target,
        interpreter=interpreter,
        main=main,
        filter=filter,
        compressed=compressed,
    )


# Aliases for convenience
create_zipapp = create_archive


def get_interpreter(archive: Union[str, Path]) -> Optional[str]:
    """Get the interpreter from an application archive."""
    return zipapp.get_interpreter(archive)


get_zipapp_interpreter = get_interpreter


def is_zipapp_archive(path: str) -> bool:
    """Check if a file is a zipapp archive.

    A zipapp is a ZIP archive, optionally prefixed with a ``#!`` interpreter
    line so the file can be executed directly. A file qualifies when its
    content is a ZIP archive, whether the archive starts at the first byte or
    after a leading shebang line. A plain script or text file that merely
    starts with ``#!`` is not a zipapp and is reported as ``False``.
    """
    try:
        return zipfile.is_zipfile(path)
    except (OSError, ValueError):
        return False
