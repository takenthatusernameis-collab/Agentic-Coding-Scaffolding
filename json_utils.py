"""JSON utility functions."""

import json
from typing import Any

__all__ = [
    "compact_json",
    "deep_merge_json",
    "dump_json_string",
    "flatten_json",
    "unflatten_json",
    "is_valid_json",
    "load_json_string",
    "merge_json_file",
    "pretty_print_json",
    "read_json",
    "write_json",
]


def read_json(path: str) -> Any:
    """Read JSON data from a file."""
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def write_json(path: str, data: Any, indent: int = 4, ensure_ascii: bool = False) -> None:
    """Write JSON data to a file."""
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=indent, ensure_ascii=ensure_ascii)


def load_json_string(s: str) -> Any:
    """Parse JSON from a string."""
    return json.loads(s)


def dump_json_string(data: Any, indent: int = 4, ensure_ascii: bool = False) -> str:
    """Serialize data to JSON string."""
    return json.dumps(data, indent=indent, ensure_ascii=ensure_ascii)


def is_valid_json(s: str) -> bool:
    """Check if a string is valid JSON."""
    try:
        json.loads(s)
        return True
    except (json.JSONDecodeError, TypeError):
        return False


def pretty_print_json(data: Any, indent: int = 4) -> str:
    """Return a pretty-printed JSON string."""
    return json.dumps(data, indent=indent, ensure_ascii=False, sort_keys=False)


def compact_json(data: Any, ensure_ascii: bool = False) -> str:
    """Return a compact, single-line JSON string with no whitespace separators."""
    return json.dumps(data, separators=(",", ":"), ensure_ascii=ensure_ascii)


def flatten_json(data: Any, separator: str = ".", prefix: str = "") -> dict:
    """Flatten a nested JSON-like structure into a single-level dict.

    Nested dicts are collapsed into keys joined by *separator*; every other
    value (including lists) is treated as a leaf. The input is not mutated.

    Args:
        data: The structure to flatten. A non-dict value at the top level is
            stored under *prefix* (the empty string when *prefix* is "").
        separator: String used to join nested keys.
        prefix: Optional key prefix prepended to every flattened key.

    Returns:
        A new single-level dict mapping joined keys to leaf values.

    Raises:
        TypeError: If *separator* or *prefix* is not a string.

    Examples:
        >>> flatten_json({"a": 1, "b": {"c": 2, "d": {"e": 3}}})
        {'a': 1, 'b.c': 2, 'b.d.e': 3}
        >>> flatten_json({"a": [1, 2]})
        {'a': [1, 2]}
        >>> flatten_json({"a": 1}, prefix="root")
        {'root.a': 1}
    """
    if not isinstance(separator, str):
        raise TypeError(f"separator must be a string, got {type(separator).__name__}")
    if not isinstance(prefix, str):
        raise TypeError(f"prefix must be a string, got {type(prefix).__name__}")
    flat: dict = {}
    _flatten_into(data, separator, prefix, flat)
    return flat


def _flatten_into(data: Any, separator: str, prefix: str, out: dict) -> None:
    if isinstance(data, dict):
        for key, value in data.items():
            new_key = f"{prefix}{separator}{key}" if prefix else str(key)
            _flatten_into(value, separator, new_key, out)
    else:
        out[prefix] = data


def deep_merge_json(base: Any, override: Any) -> Any:
    """Recursively merge ``override`` into a copy of ``base`` and return the result.

    Dicts are merged key-by-key; non-dict values from ``override`` replace those
    in ``base``. Neither input is mutated.
    """
    if isinstance(base, dict) and isinstance(override, dict):
        result = dict(base)
        for key, value in override.items():
            if key in result:
                result[key] = deep_merge_json(result[key], value)
            else:
                if isinstance(value, dict):
                    result[key] = deep_merge_json({}, value)
                elif isinstance(value, list):
                    result[key] = list(value)
                else:
                    result[key] = value
        return result
    if isinstance(override, list):
        return list(override)
    return override


def merge_json_file(path: str, updates: dict, indent: int = 4, ensure_ascii: bool = False) -> Any:
    """Read a JSON file, deep-merge *updates* into its contents, and write back.

    The existing JSON document is read from *path*, merged with *updates* using
    the same semantics as :func:`deep_merge_json` (dicts are merged key-by-key;
    non-dict values from *updates* replace those already in the file), and the
    result is written back to *path* and returned. Neither the source document
    nor *updates* is mutated.

    Args:
        path: The path to the JSON file to read and overwrite.
        updates: A dict of values to deep-merge into the file's contents.
        indent: Indentation level for the rewritten file (passed to
            :func:`json.dump`).
        ensure_ascii: Whether to escape non-ASCII characters (passed to
            :func:`json.dump`).

    Returns:
        The merged data structure written back to the file.

    Raises:
        TypeError: If *path* is not a string, or *updates* is not a dict.
        FileNotFoundError: If *path* does not exist.
        ValueError: If the file does not contain valid JSON.

    Examples:
        >>> path = "/tmp/kilo_json_merge_doctest.json"
        >>> write_json(path, {"a": 1})
        >>> merge_json_file(path, {"b": 2})
        {'a': 1, 'b': 2}
        >>> read_json(path)
        {'a': 1, 'b': 2}
    """
    if not isinstance(path, str):
        raise TypeError(f"path must be a string, got {type(path).__name__}")
    if not isinstance(updates, dict):
        raise TypeError(f"updates must be a dict, got {type(updates).__name__}")
    try:
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
    except FileNotFoundError:
        raise
    except json.JSONDecodeError as exc:
        raise ValueError(f"file {path!r} does not contain valid JSON: {exc}") from exc
    merged = deep_merge_json(data, updates)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(merged, handle, indent=indent, ensure_ascii=ensure_ascii)
    return merged


def unflatten_json(flat: dict, separator: str = ".") -> dict:
    """Reconstruct a nested dict from a flat dict produced by :func:`flatten_json`.

    Keys containing *separator* are split and nested accordingly. Values that
    are not dicts remain leaves. The input is not mutated.

    Args:
        flat: A single-level dict with joined keys.
        separator: String used to split keys (must match the one used to flatten).

    Returns:
        A new nested dict.

    Raises:
        TypeError: If *flat* is not a dict or *separator* is not a string.

    Examples:
        >>> unflatten_json({"a": 1, "b.c": 2, "b.d.e": 3})
        {'a': 1, 'b': {'c': 2, 'd': {'e': 3}}}
        >>> unflatten_json({})
        {}
    """
    if not isinstance(flat, dict):
        raise TypeError(f"flat must be a dict, got {type(flat).__name__}")
    if not isinstance(separator, str):
        raise TypeError(f"separator must be a string, got {type(separator).__name__}")
    result: dict = {}
    for key, value in flat.items():
        parts = key.split(separator)
        cursor = result
        for part in parts[:-1]:
            if part not in cursor or not isinstance(cursor[part], dict):
                cursor[part] = {}
            cursor = cursor[part]
        cursor[parts[-1]] = value
    return result
