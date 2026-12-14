"""TOML configuration utility functions.

This module complements :mod:`tomllib_utils`, which wraps the standard
library ``tomllib`` parser for reading TOML. The standard library parses TOML
but cannot write it, so this module adds validated TOML serialization
(:func:`dumps_toml`, :func:`write_toml`) plus the configuration-handling
helpers built on top of it: dotted-key lookup and update
(:func:`get_toml_value`, :func:`set_toml_value`), deep-merging of
configuration mappings (:func:`merge_toml_configs`), a total
serializability predicate (:func:`is_valid_toml_data`), and an on-disk
read-merge-write update (:func:`update_toml_file`).

Supported values are strings, integers, floats (including ``inf`` and
``nan``), booleans, :class:`datetime.datetime`, :class:`datetime.date` and
:class:`datetime.time` objects, lists/tuples, and nested dicts. Anything else
raises ``TypeError`` rather than being silently stringified, so the output
of :func:`dumps_toml` always parses back to an equal structure via
``tomllib.loads``.
"""

import copy
import json
import math
import re
import tomllib  # type: ignore[import-not-found]
from datetime import date, datetime, time
from typing import Any

__all__ = [
    "dumps_toml",
    "get_toml_value",
    "is_valid_toml_data",
    "merge_toml_configs",
    "set_toml_value",
    "update_toml_file",
    "write_toml",
]

#: A TOML bare key: letters, digits, underscores, and dashes only.
_BARE_KEY = re.compile(r"^[A-Za-z0-9_-]+$")


def _format_key(key: Any) -> str:
    """Return *key* as a TOML bare or quoted key, validating its type."""
    if not isinstance(key, str):
        raise TypeError(f"TOML keys must be strings, got {type(key).__name__}")
    if _BARE_KEY.match(key):
        return key
    return json.dumps(key, ensure_ascii=False)


def _format_inline(value: Any) -> str:
    """Return *value* formatted as a TOML value usable on a single line."""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        if math.isnan(value):
            return "nan"
        if math.isinf(value):
            return "inf" if value > 0 else "-inf"
        return repr(value)
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False)
    if isinstance(value, (datetime, date, time)):
        return value.isoformat()
    if isinstance(value, (list, tuple)):
        return "[" + ", ".join(_format_inline(item) for item in value) + "]"
    if isinstance(value, dict):
        parts = [f"{_format_key(k)} = {_format_inline(v)}" for k, v in value.items()]
        return "{" + ", ".join(parts) + "}"
    raise TypeError(f"value {value!r} is not supported by TOML")


def _is_table_array(value: Any) -> bool:
    """Return ``True`` when *value* is a non-empty list of only dicts."""
    return (
        isinstance(value, (list, tuple))
        and len(value) > 0
        and all(isinstance(item, dict) for item in value)
    )


def _emit_content(data: dict, path: list[str], lines: list[str]) -> None:
    """Append the key/value lines of table *data* (already headed) to *lines*.

    Scalar and array values are emitted first, then sub-tables, then arrays
    of tables; TOML requires a table's plain key/value pairs to precede any
    table header that would otherwise capture them. *path* is the dotted
    path of *data* itself, used to head the tables and arrays nested in it.
    """
    for key, value in data.items():
        if isinstance(value, dict) or _is_table_array(value):
            continue
        lines.append(f"{_format_key(key)} = {_format_inline(value)}")
    for key, value in data.items():
        if isinstance(value, dict):
            if lines and lines[-1] != "":
                lines.append("")
            _emit_table(value, [*path, key], lines)
    for key, value in data.items():
        if _is_table_array(value):
            for item in value:
                if lines and lines[-1] != "":
                    lines.append("")
                header = ".".join(_format_key(part) for part in [*path, key])
                lines.append(f"[[{header}]]")
                _emit_content(item, [*path, key], lines)


def _emit_table(data: dict, path: list[str], lines: list[str]) -> None:
    """Append a ``[path]`` header for *data* followed by its content lines."""
    if path:
        lines.append("[" + ".".join(_format_key(part) for part in path) + "]")
    _emit_content(data, path, lines)


def dumps_toml(data: dict) -> str:
    """Serialize the mapping *data* to a TOML document string.

    Nested dicts become tables, and a list whose elements are all dicts
    becomes an array of tables; other lists are written inline. The result
    parses back to an equal structure with ``tomllib.loads``.

    Args:
        data: The mapping to serialize. Keys must be strings and values
            must be TOML-supported (see the module docstring).

    Returns:
        The TOML document text. An empty dict serializes to ``""``.

    Raises:
        TypeError: If *data* is not a dict, a key is not a string, or a
            value (at any depth) is not TOML-supported.

    Examples:
        >>> dumps_toml({"title": "example", "count": 2, "enabled": True})
        'title = "example"\\ncount = 2\\nenabled = true\\n'
        >>> dumps_toml({"server": {"host": "localhost", "port": 8080}})
        '[server]\\nhost = "localhost"\\nport = 8080\\n'
        >>> dumps_toml({"tags": ["a", "b"]})
        'tags = ["a", "b"]\\n'
        >>> dumps_toml({})
        ''
    """
    if not isinstance(data, dict):
        raise TypeError(f"data must be a dict, got {type(data).__name__}")
    lines: list[str] = []
    _emit_table(data, [], lines)
    if not lines:
        return ""
    return "\n".join(lines) + "\n"


def write_toml(path: str, data: dict) -> None:
    """Write the mapping *data* to *path* as a TOML file.

    The data is serialized before the file is opened, so invalid *data*
    raises without creating or truncating the file at *path*.

    Args:
        path: The path to the file to create or overwrite.
        data: The mapping to serialize (see :func:`dumps_toml`).

    Raises:
        TypeError: If *path* is not a string, *data* is not a dict, a key
            is not a string, or a value is not TOML-supported.
        OSError: If the file cannot be written.
            # audit-ignore: OSError

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     path = os.path.join(tmp, "data.toml")
        ...     write_toml(path, {"title": "example", "count": 2})
        ...     from tomllib_utils import read_toml
        ...     read_toml(path)
        {'title': 'example', 'count': 2}
    """
    if not isinstance(path, str):
        raise TypeError(f"path must be a string, got {type(path).__name__}")
    text = dumps_toml(data)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)


def get_toml_value(data: dict, key_path: str, default: Any = None) -> Any:
    """Return the value at the dotted *key_path* in *data*, or *default*.

    Each ``.``-separated segment descends into a nested dict. When a segment
    is missing, or an intermediate value is not a dict, *default* is
    returned instead of raising, which keeps the lookup total for optional
    configuration keys.

    Args:
        data: The (possibly nested) configuration mapping to search.
        key_path: The dotted path to look up, e.g. ``"server.host"``.
        default: Returned when the path cannot be resolved.

    Returns:
        The value found at *key_path*, or *default*.

    Raises:
        TypeError: If *data* is not a dict or *key_path* is not a string.
        ValueError: If *key_path* is empty.

    Examples:
        >>> get_toml_value({"server": {"host": "localhost"}}, "server.host")
        'localhost'
        >>> get_toml_value({"server": {}}, "server.port", default=80)
        80
        >>> get_toml_value({"server": 1}, "server.port", default=80)
        80
    """
    if not isinstance(data, dict):
        raise TypeError(f"data must be a dict, got {type(data).__name__}")
    if not isinstance(key_path, str):
        raise TypeError(f"key_path must be a string, got {type(key_path).__name__}")
    if not key_path:
        raise ValueError("key_path must not be empty")
    current: Any = data
    for segment in key_path.split("."):
        if not isinstance(current, dict) or segment not in current:
            return default
        current = current[segment]
    return current


def set_toml_value(data: dict, key_path: str, value: Any) -> dict:
    """Return a copy of *data* with *value* set at the dotted *key_path*.

    Intermediate dicts are created as needed. The input mapping is not
    mutated, and the returned mapping shares no mutable structure with it.

    Args:
        data: The (possibly nested) configuration mapping to copy.
        key_path: The dotted path to set, e.g. ``"server.host"``. Every
            segment must be non-empty.
        value: The value to store at *key_path*.

    Returns:
        A new dict with *value* set at *key_path*.

    Raises:
        TypeError: If *data* is not a dict or *key_path* is not a string.
        ValueError: If *key_path* is empty, contains an empty segment, or
            traverses through an existing non-dict value.

    Examples:
        >>> set_toml_value({}, "server.host", "localhost")
        {'server': {'host': 'localhost'}}
        >>> set_toml_value({"a": 1}, "a", 2)
        {'a': 2}
    """
    if not isinstance(data, dict):
        raise TypeError(f"data must be a dict, got {type(data).__name__}")
    if not isinstance(key_path, str):
        raise TypeError(f"key_path must be a string, got {type(key_path).__name__}")
    if not key_path:
        raise ValueError("key_path must not be empty")
    segments = key_path.split(".")
    if any(segment == "" for segment in segments):
        raise ValueError(f"key_path segments must not be empty: {key_path!r}")
    result = copy.deepcopy(data)
    current = result
    for segment in segments[:-1]:
        if segment not in current:
            current[segment] = {}
        elif not isinstance(current[segment], dict):
            raise ValueError(
                f"cannot set {key_path!r}: {segment!r} is not a table"
            )
        current = current[segment]
    current[segments[-1]] = copy.deepcopy(value)
    return result


def merge_toml_configs(base: dict, override: dict) -> dict:
    """Deep-merge *override* onto *base* and return the merged mapping.

    Dicts are merged key-by-key recursively; every other value in
    *override* (including lists, which are replaced rather than
    concatenated) replaces the corresponding value in *base*. Neither
    input is mutated, and the result shares no mutable structure with
    either.

    Args:
        base: The configuration mapping providing defaults.
        override: The configuration mapping whose values win.

    Returns:
        A new merged dict.

    Raises:
        TypeError: If *base* or *override* is not a dict.

    Examples:
        >>> merge_toml_configs({"a": 1, "b": {"c": 2}}, {"b": {"d": 3}})
        {'a': 1, 'b': {'c': 2, 'd': 3}}
        >>> merge_toml_configs({"a": [1, 2]}, {"a": [3]})
        {'a': [3]}
    """
    if not isinstance(base, dict):
        raise TypeError(f"base must be a dict, got {type(base).__name__}")
    if not isinstance(override, dict):
        raise TypeError(f"override must be a dict, got {type(override).__name__}")
    result = copy.deepcopy(base)
    for key, value in override.items():
        if isinstance(result.get(key), dict) and isinstance(value, dict):
            result[key] = merge_toml_configs(result[key], value)
        else:
            result[key] = copy.deepcopy(value)
    return result


def is_valid_toml_data(data: Any) -> bool:
    """Check whether *data* can be serialized as a TOML document.

    Args:
        data: The value to check.

    Returns:
        ``True`` when *data* is a dict with string keys and TOML-supported
        values at every depth, ``False`` otherwise. Non-dict input is not
        valid TOML data and returns ``False`` rather than raising, so the
        predicate stays total the way ``tomllib_utils.is_valid_toml`` is.

    Examples:
        >>> is_valid_toml_data({"a": 1, "b": {"c": "x"}})
        True
        >>> is_valid_toml_data({"a": object()})
        False
        >>> is_valid_toml_data([1, 2])
        False
    """
    try:
        dumps_toml(data)
        return True
    except (TypeError, ValueError, RecursionError):
        return False


def update_toml_file(path: str, updates: dict) -> dict:
    """Deep-merge *updates* into the TOML file at *path* and rewrite it.

    The existing document is read, merged with *updates* using
    :func:`merge_toml_configs` semantics, serialized, and written back to
    *path*. Neither the file's previous contents nor *updates* are mutated
    beyond the intended rewrite, and an invalid *updates* mapping leaves
    the file untouched because serialization happens before the write.

    Args:
        path: The path to the TOML file to read, merge into, and overwrite.
        updates: Configuration values to deep-merge into the file.

    Returns:
        The merged data structure written back to the file.

    Raises:
        TypeError: If *path* is not a string or *updates* is not a dict,
            or a key/value in the merged data is not TOML-supported.
        FileNotFoundError: If *path* does not exist.
            # audit-ignore: FileNotFoundError
        ValueError: If the file does not contain valid TOML.

    Examples:
        >>> import os, tempfile
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     path = os.path.join(tmp, "data.toml")
        ...     write_toml(path, {"a": 1, "b": {"c": 2}})
        ...     update_toml_file(path, {"b": {"d": 3}})
        {'a': 1, 'b': {'c': 2, 'd': 3}}
    """
    if not isinstance(path, str):
        raise TypeError(f"path must be a string, got {type(path).__name__}")
    if not isinstance(updates, dict):
        raise TypeError(f"updates must be a dict, got {type(updates).__name__}")
    with open(path, "rb") as handle:
        try:
            data = tomllib.load(handle)
        except tomllib.TOMLDecodeError as exc:
            raise ValueError(f"file {path!r} does not contain valid TOML: {exc}") from exc
    merged = merge_toml_configs(data, updates)
    write_toml(path, merged)
    return merged
