"""Utilities wrapping the standard library :mod:`logging.config` module.

:mod:`logging.config` provides the :func:`~logging.config.dictConfig` and
:func:`~logging.config.fileConfig` functions that build a logging setup from a
mapping or an INI file, together with the :func:`~logging.config.listen` /
:func:`~logging.config.stopListening` socket-listener pair and the
:class:`~logging.config.DictConfigurator` / :class:`~logging.config.BaseConfigurator`
machinery. This module re-exports those building blocks and adds validated
helpers for the common "configure from a dict" and "configure from a file"
idioms, so mistakes fail fast with a clear :class:`TypeError` or
:class:`ValueError` instead of an opaque error from deep inside the standard
library.
"""

from __future__ import annotations

import os
from collections.abc import Mapping
from logging.config import (  # type: ignore[attr-defined]
    DEFAULT_LOGGING_CONFIG_PORT,
    BaseConfigurator,
    ConvertingDict,
    ConvertingList,
    ConvertingMixin,
    ConvertingTuple,
    DictConfigurator,
    dictConfig,
    fileConfig,
    listen,
    stopListening,
    valid_ident,
)
from typing import Any

__all__ = [
    "DEFAULT_LOGGING_CONFIG_PORT",
    "BaseConfigurator",
    "ConvertingDict",
    "ConvertingList",
    "ConvertingMixin",
    "ConvertingTuple",
    "DictConfigurator",
    "dictConfig",
    "fileConfig",
    "listen",
    "stopListening",
    "valid_ident",
    "configure_from_dict",
    "configure_from_file",
    "is_valid_identifier",
    "stop_config_listener",
]


def _require_mapping(name: str, value: object) -> Mapping[str, Any]:
    """Return *value* as a mapping or raise :class:`TypeError`."""
    if not isinstance(value, Mapping):
        raise TypeError(f"{name} must be a mapping")
    return value


def _require_optional_mapping(name: str, value: object) -> Mapping[str, Any] | None:
    """Return *value* as a mapping or ``None`` or raise :class:`TypeError`."""
    if value is None:
        return None
    return _require_mapping(name, value)


def _require_bool(name: str, value: object) -> bool:
    """Return *value* as a ``bool`` or raise :class:`TypeError`."""
    if not isinstance(value, bool):
        raise TypeError(f"{name} must be a bool")
    return value


def _require_path(name: str, value: object) -> str | os.PathLike[str]:
    """Return *value* as a path-like object or raise :class:`TypeError`."""
    if isinstance(value, (str, os.PathLike)):
        return value
    raise TypeError(f"{name} must be a string or path-like object")


def configure_from_dict(config: Mapping[str, Any]) -> None:
    """Configure logging from a :func:`~logging.config.dictConfig` mapping.

    *config* must be a mapping; a non-mapping raises :class:`TypeError` before
    the standard library is reached. The mapping is applied with
    :func:`~logging.config.dictConfig` unchanged.

    >>> configure_from_dict(123)
    Traceback (most recent call last):
    ...
    TypeError: config must be a mapping
    >>> import logging
    >>> configure_from_dict(
    ...     {"version": 1, "disable_existing_loggers": False,
    ...      "loggers": {"demo_logging_config": {"level": "DEBUG"}}})
    >>> logging.getLogger("demo_logging_config").level == logging.DEBUG
    True
    """
    _require_mapping("config", config)
    dictConfig(dict(config))


def configure_from_file(
    path: str | os.PathLike[str],
    defaults: Mapping[str, str] | None = None,
    disable_existing_loggers: bool = True,
) -> None:
    """Configure logging from an INI file with :func:`~logging.config.fileConfig`.

    *path* must be a string or path-like object, *defaults* a mapping or
    ``None``, and *disable_existing_loggers* a :class:`bool`; invalid arguments
    raise :class:`TypeError` before the standard library is reached.

    >>> configure_from_file(123)
    Traceback (most recent call last):
    ...
    TypeError: path must be a string or path-like object
    >>> configure_from_file("logging.ini", disable_existing_loggers="yes")
    Traceback (most recent call last):
    ...
    TypeError: disable_existing_loggers must be a bool
    """
    _require_path("path", path)
    _require_optional_mapping("defaults", defaults)
    _require_bool("disable_existing_loggers", disable_existing_loggers)
    fileConfig(
        path,
        defaults=dict(defaults) if defaults is not None else None,
        disable_existing_loggers=disable_existing_loggers,
    )


def is_valid_identifier(name: str) -> bool:
    """Return ``True`` when *name* is a valid logging identifier.

    *name* must be a :class:`str`; non-strings raise :class:`TypeError`. A
    valid identifier is a single Python identifier, the form
    :func:`~logging.config.valid_ident` accepts.

    >>> is_valid_identifier(123)
    Traceback (most recent call last):
    ...
    TypeError: name must be a string
    >>> is_valid_identifier("my_logger")
    True
    >>> is_valid_identifier("not valid")
    False
    """
    if not isinstance(name, str):
        raise TypeError("name must be a string")
    try:
        valid_ident(name)
    except ValueError:
        return False
    return True


def stop_config_listener() -> None:
    """Stop the configuration listener started by :func:`listen`.

    The call is a no-op when no listener is running, so it is safe to call
    unconditionally during shutdown.

    >>> stop_config_listener()
    """
    stopListening()
