"""UUID utility functions for generating and validating UUIDs."""

from __future__ import annotations

import uuid
from typing import List, Optional

__all__: List[str] = [
    "generate_uuid",
    "generate_uuid1",
    "generate_uuid3",
    "generate_uuid4",
    "generate_uuid5",
    "is_valid_uuid",
    "parse_uuid",
]


def _coerce_namespace(namespace: "str | uuid.UUID") -> uuid.UUID:
    """Return *namespace* as a :class:`uuid.UUID`, validating its type.

    Args:
        namespace: A :class:`uuid.UUID` or a string parseable as one.

    Returns:
        The namespace as a :class:`uuid.UUID`.

    Raises:
        TypeError: If ``namespace`` is neither a ``UUID`` nor a ``str``.
        ValueError: If ``namespace`` is a string that is not a valid UUID.
    """
    if isinstance(namespace, uuid.UUID):
        return namespace
    if isinstance(namespace, str):
        try:
            return uuid.UUID(namespace)
        except ValueError:
            raise ValueError(
                f"namespace is not a valid UUID string: {namespace!r}"
            ) from None
    raise TypeError(
        f"namespace must be a UUID or str, got {type(namespace).__name__}"
    )


def generate_uuid3(namespace: "str | uuid.UUID", name: str) -> str:
    """Generate a version-3 (MD5, name-based) UUID string.

    Args:
        namespace: The namespace UUID (or its string form) the name is hashed in.
        name: The name to hash within the namespace.

    Returns:
        A UUID string in standard format.

    Raises:
        TypeError: If ``namespace`` is not a ``UUID`` or ``str``, or ``name`` is
            not a ``str``.
        ValueError: If ``namespace`` is a string that is not a valid UUID.

    Examples:
        >>> is_valid_uuid(generate_uuid3(uuid.NAMESPACE_DNS, "example.com"), version=3)
        True
        >>> generate_uuid3(uuid.NAMESPACE_DNS, "example.com") == generate_uuid3(
        ...     uuid.NAMESPACE_DNS, "example.com"
        ... )
        True
    """
    if not isinstance(name, str):
        raise TypeError(f"name must be a str, got {type(name).__name__}")
    return str(uuid.uuid3(_coerce_namespace(namespace), name))


def generate_uuid5(namespace: "str | uuid.UUID", name: str) -> str:
    """Generate a version-5 (SHA-1, name-based) UUID string.

    Args:
        namespace: The namespace UUID (or its string form) the name is hashed in.
        name: The name to hash within the namespace.

    Returns:
        A UUID string in standard format.

    Raises:
        TypeError: If ``namespace`` is not a ``UUID`` or ``str``, or ``name`` is
            not a ``str``.
        ValueError: If ``namespace`` is a string that is not a valid UUID.

    Examples:
        >>> is_valid_uuid(generate_uuid5(uuid.NAMESPACE_DNS, "example.com"), version=5)
        True
        >>> generate_uuid5(uuid.NAMESPACE_URL, "https://example.com") != generate_uuid5(
        ...     uuid.NAMESPACE_DNS, "https://example.com"
        ... )
        True
    """
    if not isinstance(name, str):
        raise TypeError(f"name must be a str, got {type(name).__name__}")
    return str(uuid.uuid5(_coerce_namespace(namespace), name))


def generate_uuid(version: int = 4) -> str:
    """Generate a UUID string.

    Args:
        version: The UUID version to generate (1 or 4). Defaults to 4.

    Returns:
        A UUID string in standard format.

    Raises:
        ValueError: If version is not 1 or 4.

    Examples:
        >>> import re
        >>> pat = r'^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$'
        >>> bool(re.match(pat, generate_uuid()))
        True
        >>> bool(re.match(pat, generate_uuid(version=4)))
        True
    """
    if isinstance(version, bool) or version not in (1, 4):
        raise ValueError("UUID version must be 1 or 4")
    if version == 4:
        return str(uuid.uuid4())
    return str(uuid.uuid1())


def generate_uuid4() -> str:
    """Generate a UUID4 string.

    Returns:
        A UUID4 string.

    Examples:
        >>> import re
        >>> pat = r'^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$'
        >>> bool(re.match(pat, generate_uuid4()))
        True
    """
    return str(uuid.uuid4())


def generate_uuid1() -> str:
    """Generate a UUID1 string.

    Returns:
        A UUID1 string.

    Examples:
        >>> import re
        >>> pat = r'^[0-9a-f]{8}-[0-9a-f]{4}-1[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$'
        >>> bool(re.match(pat, generate_uuid1()))
        True
    """
    return str(uuid.uuid1())


def is_valid_uuid(uuid_str: str, version: Optional[int] = None) -> bool:
    """Check if a string is a valid UUID.

    Args:
        uuid_str: The string to validate.
        version: Optional UUID version to check against.

    Returns:
        True if valid UUID, False otherwise.

    Examples:
        >>> is_valid_uuid("f47ac10b-58cc-4372-a567-0e02b2c3d479")
        True
        >>> is_valid_uuid("not-a-uuid")
        False
        >>> is_valid_uuid("f47ac10b-58cc-4372-a567-0e02b2c3d479", version=4)
        True
    """
    if version is not None and (isinstance(version, bool) or not isinstance(version, int)):
        raise TypeError("version must be an int or None")
    try:
        parsed = uuid.UUID(uuid_str)
        if version is not None:
            return parsed.version == version
        return True
    except (ValueError, AttributeError, TypeError):
        return False


def parse_uuid(uuid_str: str) -> uuid.UUID:
    """Parse a UUID string into a UUID object.

    Args:
        uuid_str: The UUID string to parse.

    Returns:
        A UUID object.

    Raises:
        ValueError: If the string is not a valid UUID.  # audit-ignore: ValueError

    Examples:
        >>> u = parse_uuid("f47ac10b-58cc-4372-a567-0e02b2c3d479")
        >>> u.version
        4
    """
    return uuid.UUID(uuid_str)
