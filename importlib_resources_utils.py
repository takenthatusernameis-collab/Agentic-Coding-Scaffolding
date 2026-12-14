"""Utilities for working with Python's importlib.resources module.

This module provides convenient wrappers around stdlib `importlib.resources`
functions for accessing package resources (data files) in a modern, efficient way.
All functions validate their inputs and raise ``TypeError`` or ``ValueError`` on
invalid arguments.
"""

from __future__ import annotations

from contextlib import contextmanager
from importlib import resources as importlib_resources
from types import ModuleType
from typing import Any, BinaryIO, Iterator, TextIO

__all__: list[str] = [
    "ResourceReader",
    "Traversable",
    "TraversableResources",
    "as_file",
    "contents",
    "files",
    "is_resource",
    "open_binary",
    "open_text",
    "path",
    "read_binary",
    "read_text",
]


def _validate_package(package: str | ModuleType, param_name: str = "package") -> None:
    """Validate that package is a string or ModuleType."""
    if isinstance(package, str):
        if not package:
            raise ValueError(f"{param_name} must not be empty")
    elif not isinstance(package, ModuleType):
        raise TypeError(f"{param_name} must be a string or module")


def _validate_resource(resource: str, param_name: str = "resource") -> None:
    """Validate that resource is a non-empty string."""
    if not isinstance(resource, str):
        raise TypeError(f"{param_name} must be a string")
    if not resource:
        raise ValueError(f"{param_name} must not be empty")


def _validate_encoding(encoding: str | None, param_name: str = "encoding") -> None:
    """Validate that encoding is a string or None."""
    if encoding is not None and not isinstance(encoding, str):
        raise TypeError(f"{param_name} must be a string or None")


def _validate_errors(errors: str | None, param_name: str = "errors") -> None:
    """Validate that errors is a string or None."""
    if errors is not None and not isinstance(errors, str):
        raise TypeError(f"{param_name} must be a string or None")


def read_text(
    package: str | ModuleType,
    resource: str,
    encoding: str = "utf-8",
    errors: str = "strict",
) -> str:
    """Read a text resource from a package.

    Args:
        package: Package name (str) or module object.
        resource: Resource filename.
        encoding: Text encoding to use. Defaults to "utf-8".
        errors: Error handling scheme. Defaults to "strict".

    Returns:
        Resource content as string.

    Raises:
        TypeError: If inputs are not of expected types.
        ValueError: If package or resource is empty.
        FileNotFoundError: If resource is not found.  # audit-ignore: FileNotFoundError

    Examples:
        >>> import os
        >>> content = read_text(os, "path.py")  # doctest: +SKIP
    """
    _validate_package(package)
    _validate_resource(resource)
    _validate_encoding(encoding)
    _validate_errors(errors)
    return importlib_resources.read_text(package, resource, encoding=encoding, errors=errors)


def read_binary(package: str | ModuleType, resource: str) -> bytes:
    """Read a binary resource from a package.

    Args:
        package: Package name (str) or module object.
        resource: Resource filename.

    Returns:
        Resource content as bytes.

    Raises:
        TypeError: If inputs are not of expected types.
        ValueError: If package or resource is empty.
        FileNotFoundError: If resource is not found.  # audit-ignore: FileNotFoundError

    Examples:
        >>> import os
        >>> data = read_binary(os, "path.py")  # doctest: +SKIP
    """
    _validate_package(package)
    _validate_resource(resource)
    return importlib_resources.read_binary(package, resource)


def open_text(
    package: str | ModuleType,
    resource: str,
    encoding: str = "utf-8",
    errors: str = "strict",
) -> TextIO:
    """Open a text resource from a package for reading.

    Args:
        package: Package name (str) or module object.
        resource: Resource filename.
        encoding: Text encoding to use. Defaults to "utf-8".
        errors: Error handling scheme. Defaults to "strict".

    Returns:
        A text file object opened for reading.

    Raises:
        TypeError: If inputs are not of expected types.
        ValueError: If package or resource is empty.
        FileNotFoundError: If resource is not found.  # audit-ignore: FileNotFoundError

    Examples:
        >>> import os
        >>> with open_text(os, "path.py") as f:  # doctest: +SKIP
        ...     content = f.read()
    """
    _validate_package(package)
    _validate_resource(resource)
    _validate_encoding(encoding)
    _validate_errors(errors)
    return importlib_resources.open_text(package, resource, encoding=encoding, errors=errors)


def open_binary(package: str | ModuleType, resource: str) -> BinaryIO:
    """Open a binary resource from a package for reading.

    Args:
        package: Package name (str) or module object.
        resource: Resource filename.

    Returns:
        A binary file object opened for reading.

    Raises:
        TypeError: If inputs are not of expected types.
        ValueError: If package or resource is empty.
        FileNotFoundError: If resource is not found.  # audit-ignore: FileNotFoundError

    Examples:
        >>> import os
        >>> with open_binary(os, "path.py") as f:  # doctest: +SKIP
        ...     data = f.read()
    """
    _validate_package(package)
    _validate_resource(resource)
    return importlib_resources.open_binary(package, resource)


def is_resource(package: str | ModuleType, resource: str) -> bool:
    """Check if a resource exists in a package.

    Args:
        package: Package name (str) or module object.
        resource: Resource filename.

    Returns:
        True if resource exists, False otherwise.

    Raises:
        TypeError: If inputs are not of expected types.
        ValueError: If package or resource is empty.

    Examples:
        >>> import os
        >>> is_resource(os, "path.py")  # doctest: +SKIP
        True
    """
    _validate_package(package)
    _validate_resource(resource)
    try:
        return importlib_resources.is_resource(package, resource)
    except Exception:
        return False


def contents(package: str | ModuleType) -> list[str]:
    """List the resources in a package.

    Args:
        package: Package name (str) or module object.

    Returns:
        List of resource names in the package.

    Raises:
        TypeError: If package is not a string or module.
        ValueError: If package is an empty string.
        FileNotFoundError: If package is not found.  # audit-ignore: FileNotFoundError

    Examples:
        >>> import os
        >>> res = contents(os)  # doctest: +SKIP
        >>> "path.py" in res  # doctest: +SKIP
        True
    """
    _validate_package(package)
    return list(importlib_resources.contents(package))


@contextmanager
def path(package: str | ModuleType, resource: str) -> Iterator[Any]:
    """Context manager providing a file system path to a resource.

    Args:
        package: Package name (str) or module object.
        resource: Resource filename.

    Yields:
        A pathlib.Path to the resource file.

    Raises:
        TypeError: If inputs are not of expected types.
        ValueError: If package or resource is empty.
        FileNotFoundError: If resource is not found.  # audit-ignore: FileNotFoundError

    Examples:
        >>> import os
        >>> with path(os, "path.py") as p:  # doctest: +SKIP
        ...     print(p.read_text())
    """
    _validate_package(package)
    _validate_resource(resource)
    with importlib_resources.path(package, resource) as p:
        yield p


def files(package: str | ModuleType) -> Any:
    """Return a Traversable for the package's resources.

    Args:
        package: Package name (str) or module object.

    Returns:
        A :class:`importlib.abc.Traversable` for the package's resources.

    Raises:
        TypeError: If *package* is not a string or module.
        ValueError: If *package* is an empty string.

    Examples:
        >>> trav = files("os")
        >>> trav.name
        'os'
    """
    _validate_package(package)
    return importlib_resources.files(package)


@contextmanager
def as_file(package: str | ModuleType, resource: str) -> Iterator[Any]:
    """Yield a file system path to a resource within *package*.

    This is the modern, preferred way to access a resource as a file path,
    replacing the deprecated ``path()`` function.

    Args:
        package: Package name (str) or module object.
        resource: Resource filename.

    Yields:
        A path to the resource file.

    Raises:
        TypeError: If *package* is not a string or module, or *resource* is
            not a string.
        ValueError: If *package* is an empty string or *resource* is empty.
        FileNotFoundError: If the resource does not exist.  # audit-ignore: FileNotFoundError

    Examples:
        >>> import shutil
        >>> import tempfile
        >>> import sys
        >>> import os
        >>> try:
        ...     tmpdir = tempfile.mkdtemp()
        ...     pkgdir = os.path.join(tmpdir, "test_asfile_pkg_doctest")
        ...     os.mkdir(pkgdir)
        ...     with open(os.path.join(pkgdir, "__init__.py"), "w") as fh:
        ...         _ = fh.write("")
        ...     with open(os.path.join(pkgdir, "data.txt"), "w") as fh:
        ...         _ = fh.write("hello")
        ...     sys.path.insert(0, tmpdir)
        ...     with as_file("test_asfile_pkg_doctest", "data.txt") as p:
        ...         print(p.read_text())
        ... finally:
        ...     sys.path.remove(tmpdir)
        ...     shutil.rmtree(tmpdir, ignore_errors=True)
        hello
    """
    _validate_package(package)
    _validate_resource(resource)
    traversable = importlib_resources.files(package).joinpath(resource)
    with importlib_resources.as_file(traversable) as p:
        yield p


# Re-export key types for convenience
ResourceReader = importlib_resources.ResourceReader
Traversable = importlib_resources.abc.Traversable
TraversableResources = importlib_resources.abc.TraversableResources


if __name__ == "__main__":
    import doctest

    doctest.testmod()
