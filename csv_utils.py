"""CSV utility functions."""

import csv
from typing import Any, Dict, List, Optional

__all__ = [
    "append_csv_row",
    "detect_delimiter",
    "field_size_limit",
    "get_dialect",
    "list_dialects",
    "read_csv",
    "read_csv_as_lists",
    "register_dialect",
    "unregister_dialect",
    "write_csv",
    "write_csv_from_lists",
]


def read_csv(
    path: str,
    delimiter: str = ",",
    fieldnames: Optional[List[str]] = None,
) -> List[Dict[str, str]]:
    """Read CSV file and return list of dictionaries.

    Raises:
        FileNotFoundError: If *path* does not exist.
            # audit-ignore: FileNotFoundError
    """
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f, fieldnames=fieldnames, delimiter=delimiter)
        return [dict(row) for row in reader]


def read_csv_as_lists(path: str, delimiter: str = ",") -> List[List[str]]:
    """Read CSV file and return list of lists.

    Raises:
        FileNotFoundError: If *path* does not exist.
            # audit-ignore: FileNotFoundError
    """
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.reader(f, delimiter=delimiter)
        return list(reader)


def write_csv(
    path: str,
    rows: List[Dict[str, Any]],
    fieldnames: Optional[List[str]] = None,
    delimiter: str = ",",
) -> None:
    """Write list of dictionaries to CSV file.

    When ``rows`` is empty, a header row is written only if ``fieldnames`` is
    provided; otherwise the function returns without creating a file.

    Raises:
        FileNotFoundError: If the parent directory of *path* does not exist.
            # audit-ignore: FileNotFoundError
    """
    if fieldnames is None:
        if not rows:
            return
        fieldnames = list(rows[0].keys())
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter=delimiter)
        writer.writeheader()
        writer.writerows(rows)


def write_csv_from_lists(path: str, rows: List[List[Any]], delimiter: str = ",") -> None:
    """Write list of lists to CSV file.

    Raises:
        FileNotFoundError: If the parent directory of *path* does not exist.
            # audit-ignore: FileNotFoundError
    """
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter=delimiter)
        writer.writerows(rows)


def append_csv_row(
    path: str,
    row: Dict[str, Any],
    fieldnames: Optional[List[str]] = None,
    delimiter: str = ",",
) -> None:
    """Append a single row to a CSV file.

    Args:
        path: Path to the CSV file.
        row: Mapping of column names to values for the row.
        fieldnames: Column order. Defaults to ``list(row.keys())``.
        delimiter: Field delimiter to use when writing.

    Raises:
        FileNotFoundError: If the parent directory of *path* does not exist.
            # audit-ignore: FileNotFoundError
    """
    if fieldnames is None:
        fieldnames = list(row.keys())
    import os

    file_exists = os.path.exists(path) and os.path.getsize(path) > 0
    with open(path, "a", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter=delimiter)
        if not file_exists:
            writer.writeheader()
        writer.writerow(row)


def detect_delimiter(sample: str, delimiters: Optional[str] = None) -> str:
    """Detect the field delimiter of a CSV *sample* using :mod:`csv` sniffing.

    Inspects a sample of CSV-formatted text and returns the detected single
    character field delimiter (``,``, ``;``, ``\\t``, etc.). Useful when the
    delimiter of an incoming CSV file is unknown.

    Args:
        sample: A non-empty string containing enough CSV rows to infer the
            delimiter from.
        delimiters: Optional string of candidate delimiter characters to
            consider. When ``None``, the sniffer's default candidate set is
            used.

    Returns:
        The detected single-character delimiter.

    Raises:
        TypeError: If *sample* is not a string, or *delimiters* is not a
            string or ``None``.
        ValueError: If *sample* is empty, or the delimiter cannot be
            determined from the sample.

    Examples:
        >>> detect_delimiter("name,age\\nAlice,30\\n")
        ','
        >>> detect_delimiter("name;age\\nAlice;30\\n")
        ';'
        >>> detect_delimiter("name,age\\nAlice,30\\n", delimiters=",;")
        ','
    """
    if not isinstance(sample, str):
        raise TypeError("sample must be a string")
    if not sample:
        raise ValueError("sample must be a non-empty string")
    if delimiters is not None and not isinstance(delimiters, str):
        raise TypeError("delimiters must be a string or None")
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters=delimiters)
    except csv.Error as exc:
        raise ValueError("could not determine delimiter from sample") from exc
    return dialect.delimiter


def field_size_limit(limit: Optional[int] = None) -> int:
    """Get or set the maximum field size the CSV parser will read.

    Wraps :func:`csv.field_size_limit`. With no argument, returns the current
    maximum field size. With an integer *limit*, sets the maximum field size
    and returns the previous value.

    Args:
        limit: Optional positive integer maximum field size. When ``None``,
            the current limit is returned unchanged.

    Returns:
        The current (or previous, when setting) maximum field size as an int.

    Raises:
        TypeError: If *limit* is not an int or ``None`` (including ``bool``).
        ValueError: If *limit* is not positive.

    Examples:
        >>> isinstance(field_size_limit(), int)
        True
        >>> field_size_limit() > 0
        True
    """
    if limit is not None:
        if isinstance(limit, bool) or not isinstance(limit, int):
            raise TypeError("limit must be an int or None")
        if limit < 1:
            raise ValueError("limit must be a positive int")
        return csv.field_size_limit(limit)
    return csv.field_size_limit()


def list_dialects() -> List[str]:
    """Return the names of all registered CSV dialects.

    Wraps :func:`csv.list_dialects`.

    Example:
        >>> isinstance(list_dialects(), list)
        True
    """
    return csv.list_dialects()


def get_dialect(name: str):
    """Return the registered CSV dialect *name*.

    Wraps :func:`csv.get_dialect`. Returns the :class:`csv.Dialect` subclass
    registered under *name* (for example ``"excel"``, ``"excel-tab"``, or
    ``"unix"``).

    Args:
        name: The name of a registered CSV dialect.

    Returns:
        The :class:`csv.Dialect` subclass registered under *name*.

    Raises:
        TypeError: If *name* is not a string.
        ValueError: If no dialect is registered under *name*.

    Examples:
        >>> dialect = get_dialect("excel")
        >>> dialect.delimiter
        ','
        >>> get_dialect("excel-tab").delimiter == chr(9)
        True
    """
    if not isinstance(name, str):
        raise TypeError(f"name must be a string, got {type(name).__name__}")
    try:
        return csv.get_dialect(name)
    except csv.Error as exc:
        raise ValueError(f"unknown dialect: {name!r}") from exc


def register_dialect(name: str, dialect: Any = None, **fmtparams) -> None:
    """Register a CSV dialect under *name*.

    Wraps :func:`csv.register_dialect`. *dialect* may be a
    :class:`csv.Dialect` subclass or a mapping of formatting parameters; when
    ``None`` the dialect is built from ``**fmtparams`` (for example
    ``delimiter`` or ``quotechar``). Returns ``None``.

    Args:
        name: The name under which to register the dialect.
        dialect: A :class:`csv.Dialect` subclass or a mapping of formatting
            parameters. When ``None``, the dialect is built from ``**fmtparams``.
        **fmtparams: Formatting parameters merged into the dialect.

    Raises:
        TypeError: If *name* is not a string, or *dialect* is not ``None``,
            a :class:`csv.Dialect` subclass, or a mapping.

    Examples:
        >>> try:
        ...     unregister_dialect("csv_utils_pipe")
        ... except ValueError:
        ...     pass
        >>> register_dialect("csv_utils_pipe", delimiter="|")
        >>> get_dialect("csv_utils_pipe").delimiter == "|"
        True
        >>> unregister_dialect("csv_utils_pipe")
    """
    if not isinstance(name, str):
        raise TypeError(f"name must be a string, got {type(name).__name__}")
    if dialect is not None:
        is_subclass = isinstance(dialect, type) and issubclass(dialect, csv.Dialect)
        if not (is_subclass or isinstance(dialect, dict)):
            raise TypeError(
                "dialect must be a csv.Dialect subclass, a mapping of formatting "
                "parameters, or None"
            )
    csv.register_dialect(name, dialect=dialect, **fmtparams)


def unregister_dialect(name: str) -> None:
    """Remove the CSV dialect registered under *name*.

    Wraps :func:`csv.unregister_dialect`. Raises ``ValueError`` when no dialect
    is registered under *name*, mirroring :func:`get_dialect`.

    Args:
        name: The name of a registered CSV dialect.

    Raises:
        TypeError: If *name* is not a string.
        ValueError: If no dialect is registered under *name*.

    Examples:
        >>> try:
        ...     unregister_dialect("csv_utils_pipe_temp")
        ... except ValueError:
        ...     pass
        >>> register_dialect("csv_utils_pipe_temp", delimiter=",")
        >>> unregister_dialect("csv_utils_pipe_temp")
    """
    if not isinstance(name, str):
        raise TypeError(f"name must be a string, got {type(name).__name__}")
    try:
        csv.unregister_dialect(name)
    except csv.Error as exc:
        raise ValueError(f"unknown dialect: {name!r}") from exc
