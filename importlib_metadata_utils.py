"""Utilities wrapping the standard library :mod:`importlib.metadata` module.

:mod:`importlib.metadata` provides the PEP 396 package metadata API: reading an
installed distribution's version, requirements, and files without importing the
package itself. This module re-exports the metadata building blocks and adds a
small set of validated helpers so the common "query an installed package's
metadata" idioms fail fast with a clear :class:`TypeError` or :class:`ValueError`
instead of an opaque error from deep inside the standard library.
"""

from __future__ import annotations

from importlib.metadata import (
    Distribution,
    PackageNotFoundError,
    distribution,
    entry_points,
    requires,
    version,
)
from typing import Any, Optional

__all__ = [
    "Distribution",
    "PackageNotFoundError",
    "distribution",
    "entry_points",
    "get_distribution_files",
    "get_distribution_requires",
    "get_distribution_version",
    "is_package_installed",
    "read_distribution_text",
    "requires",
    "version",
]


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


def get_distribution_version(name: str) -> Optional[str]:
    """Return the installed version of distribution *name*, or ``None``.

    Args:
        name: The distribution name (for example ``"agentic-coding-scaffolding"``).

    Returns:
        The distribution version string, or ``None`` when the distribution is
        not installed.

    Raises:
        TypeError: If *name* is not a string.

    Examples:
        >>> get_distribution_version("agentic-coding-scaffolding")
        '0.1.1'
        >>> get_distribution_version("nonexistent-package-xyz-12345") is None
        True
    """
    _require_str("name", name)
    try:
        return version(name)
    except PackageNotFoundError:
        return None


def is_package_installed(name: str) -> bool:
    """Return ``True`` when distribution *name* is installed, else ``False``.

    Args:
        name: The distribution name.

    Returns:
        ``True`` when the distribution can be located, ``False`` otherwise.

    Raises:
        TypeError: If *name* is not a string.

    Examples:
        >>> is_package_installed("agentic-coding-scaffolding")
        True
        >>> is_package_installed("nonexistent-package-xyz-12345")
        False
    """
    _require_str("name", name)
    try:
        distribution(name)
    except PackageNotFoundError:
        return False
    return True


def get_distribution_requires(name: str) -> Optional[list[str]]:
    """Return the runtime requirements of distribution *name*, or ``None``.

    Args:
        name: The distribution name.

    Returns:
        A list of requirement specifiers (for example ``"requests>=2.0"``), or
        ``None`` when the distribution is not installed or declares none.

    Raises:
        TypeError: If *name* is not a string.

    Examples:
        >>> get_distribution_requires("nonexistent-package-xyz-12345") is None
        True
    """
    _require_str("name", name)
    try:
        return requires(name)
    except PackageNotFoundError:
        return None


def get_distribution_files(name: str) -> Optional[list[Any]]:
    """Return the recorded files of distribution *name*, or ``None``.

    Args:
        name: The distribution name.

    Returns:
        A list of :class:`~importlib.metadata.PackagePath` records, or ``None``
        when the distribution is not installed or records no files.

    Raises:
        TypeError: If *name* is not a string.

    Examples:
        >>> get_distribution_files("nonexistent-package-xyz-12345") is None
        True
    """
    _require_str("name", name)
    try:
        return distribution(name).files
    except PackageNotFoundError:
        return None


def read_distribution_text(
    name: str,
    resource: str,
) -> Optional[str]:
    """Return the text of *resource* inside distribution *name*, or ``None``.

    Args:
        name: The distribution name.
        resource: The resource path within the distribution.

    Returns:
        The resource content as a string, or ``None`` when the distribution or
        the resource is not available.

    Raises:
        TypeError: If *name* or *resource* is not a string.

    Examples:
        >>> read_distribution_text("nonexistent-package-xyz-12345", "anything") is None
        True
    """
    _require_str("name", name)
    _require_str("resource", resource)
    try:
        return distribution(name).read_text(resource)
    except PackageNotFoundError:
        return None
