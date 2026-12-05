"""Enum utilities wrapping the standard library enum module.

Provides typed helpers for working with enums, including safe lookups,
membership checks, and conversions to common representations.
"""

from __future__ import annotations

import enum
from typing import Any, Dict, List, Tuple, Type

__all__ = [
    "Enum",
    "IntEnum",
    "StrEnum",
    "Flag",
    "IntFlag",
    "auto",
    "unique",
    "is_enum",
    "is_enum_member",
    "get_member",
    "get_member_name",
    "get_member_value",
    "names",
    "values",
    "as_dict",
    "as_list",
    "has_name",
    "has_value",
    "get_member_by_value",
    "member",
    "nonmember",
    "verify",
]


Enum = enum.Enum
IntEnum = enum.IntEnum
StrEnum = getattr(enum, "StrEnum", enum.Enum)
Flag = enum.Flag
IntFlag = enum.IntFlag
auto = enum.auto
unique = enum.unique


def is_enum(obj: Any) -> bool:
    """Return True if obj is an Enum class or Enum member."""
    if isinstance(obj, enum.EnumMeta):
        return True
    return isinstance(obj, enum.Enum)


def is_enum_member(obj: Any) -> bool:
    """Return True if obj is an instance of an Enum member."""
    return isinstance(obj, enum.Enum) and not isinstance(obj, enum.EnumMeta)


def get_member(enum_cls: Type[enum.Enum], name: str) -> enum.Enum:
    """Get an enum member by name.

    Args:
        enum_cls: The enum class to look up in.
        name: The name of the member.

    Returns:
        The enum member.

    Raises:
        TypeError: If enum_cls is not an Enum class or name is not a string.
        AttributeError: If the member does not exist.
    """
    if not isinstance(enum_cls, enum.EnumMeta):
        raise TypeError("enum_cls must be an Enum class")
    if not isinstance(name, str):
        raise TypeError("name must be a string")
    members = enum_cls.__members__
    if name not in members:
        raise AttributeError(f"{enum_cls.__name__} has no member named {name!r}")
    return members[name]  # type: ignore[no-any-return]


def get_member_name(member: enum.Enum) -> str:
    """Return the name of an enum member.

    Args:
        member: The enum member.

    Returns:
        The member name.

    Raises:
        TypeError: If member is not an Enum member.
    """
    if not isinstance(member, enum.Enum) or isinstance(member, enum.EnumMeta):
        raise TypeError("member must be an Enum member")
    return member.name


def get_member_value(member: enum.Enum) -> Any:
    """Return the value of an enum member.

    Args:
        member: The enum member.

    Returns:
        The member value.

    Raises:
        TypeError: If member is not an Enum member.
    """
    if not isinstance(member, enum.Enum) or isinstance(member, enum.EnumMeta):
        raise TypeError("member must be an Enum member")
    return member.value


def names(enum_cls: Type[enum.Enum]) -> List[str]:
    """Return a list of member names for an enum class.

    Args:
        enum_cls: The enum class.

    Returns:
        List of member names.

    Raises:
        TypeError: If enum_cls is not an Enum class.
    """
    if not isinstance(enum_cls, enum.EnumMeta):
        raise TypeError("enum_cls must be an Enum class")
    return [m.name for m in enum_cls]


def values(enum_cls: Type[enum.Enum]) -> List[Any]:
    """Return a list of member values for an enum class.

    Args:
        enum_cls: The enum class.

    Returns:
        List of member values.

    Raises:
        TypeError: If enum_cls is not an Enum class.
    """
    if not isinstance(enum_cls, enum.EnumMeta):
        raise TypeError("enum_cls must be an Enum class")
    return [m.value for m in enum_cls]


def as_dict(enum_cls: Type[enum.Enum]) -> Dict[str, Any]:
    """Return a mapping of member names to values.

    Args:
        enum_cls: The enum class.

    Returns:
        Dict mapping names to values.

    Raises:
        TypeError: If enum_cls is not an Enum class.
    """
    if not isinstance(enum_cls, enum.EnumMeta):
        raise TypeError("enum_cls must be an Enum class")
    return {m.name: m.value for m in enum_cls}


def as_list(enum_cls: Type[enum.Enum]) -> List[Tuple[str, Any]]:
    """Return a list of (name, value) tuples for an enum class.

    Args:
        enum_cls: The enum class.

    Returns:
        List of (name, value) pairs.

    Raises:
        TypeError: If enum_cls is not an Enum class.
    """
    if not isinstance(enum_cls, enum.EnumMeta):
        raise TypeError("enum_cls must be an Enum class")
    return [(m.name, m.value) for m in enum_cls]


def has_name(enum_cls: Type[enum.Enum], name: str) -> bool:
    """Return True if the enum class has a member with the given name.

    Args:
        enum_cls: The enum class.
        name: The name to check.

    Returns:
        True if member exists, False otherwise.

    Raises:
        TypeError: If enum_cls is not an Enum class or name is not a string.
    """
    if not isinstance(enum_cls, enum.EnumMeta):
        raise TypeError("enum_cls must be an Enum class")
    if not isinstance(name, str):
        raise TypeError("name must be a string")
    return name in enum_cls.__members__


def has_value(enum_cls: Type[enum.Enum], value: Any) -> bool:
    """Return True if the enum class has a member with the given value.

    Args:
        enum_cls: The enum class.
        value: The value to check.

    Returns:
        True if any member has this value, False otherwise.

    Raises:
        TypeError: If enum_cls is not an Enum class.
    """
    if not isinstance(enum_cls, enum.EnumMeta):
        raise TypeError("enum_cls must be an Enum class")
    return any(m.value == value for m in enum_cls)


def get_member_by_value(enum_cls: Type[enum.Enum], value: Any) -> enum.Enum:
    """Return the enum member whose value equals *value*.

    Args:
        enum_cls: The enum class to look up in.
        value: The value to match.

    Returns:
        The matching enum member.

    Raises:
        TypeError: If enum_cls is not an Enum class.
        ValueError: If no member has the given value.
    """
    if not isinstance(enum_cls, enum.EnumMeta):
        raise TypeError("enum_cls must be an Enum class")
    for member in enum_cls:
        if member.value == value:
            return member  # type: ignore[no-any-return]
    raise ValueError(f"{enum_cls.__name__} has no member with value {value!r}")


def member(enum_cls: Type[enum.Enum], name: str, default: Any = None) -> Any:
    """Return the enum member named *name*, or *default* when absent.

    Unlike :func:`get_member`, which raises :class:`AttributeError` when the
    name does not name a member, this helper never raises for a missing name:
    it returns *default* (``None`` by default) instead.

    Args:
        enum_cls: The enum class to look up in.
        name: The name of the member.
        default: The value returned when no member matches (default None).

    Returns:
        The matching enum member, or *default* when absent.

    Raises:
        TypeError: If enum_cls is not an Enum class or name is not a string.

    Examples:
        >>> from enum import Enum
        >>> class Color(Enum):
        ...     RED = 1
        ...     GREEN = 2
        ...     BLUE = 3
        >>> member(Color, "RED") is Color.RED
        True
        >>> member(Color, "YELLOW") is None
        True
        >>> member(Color, "YELLOW", default=-1)
        -1
    """
    if not isinstance(enum_cls, enum.EnumMeta):
        raise TypeError("enum_cls must be an Enum class")
    if not isinstance(name, str):
        raise TypeError("name must be a string")
    return enum_cls.__members__.get(name, default)


def nonmember(enum_cls: Type[enum.Enum], name: str) -> bool:
    """Return True if *name* is NOT a member of *enum_cls*.

    This is the complement of :func:`has_name`: it returns ``True`` when the
    enum class has no member with the given name.

    Args:
        enum_cls: The enum class to check.
        name: The name to check.

    Returns:
        True if no member has *name*, False otherwise.

    Raises:
        TypeError: If enum_cls is not an Enum class or name is not a string.

    Examples:
        >>> from enum import Enum
        >>> class Color(Enum):
        ...     RED = 1
        ...     GREEN = 2
        >>> nonmember(Color, "RED")
        False
        >>> nonmember(Color, "YELLOW")
        True
    """
    if not isinstance(enum_cls, enum.EnumMeta):
        raise TypeError("enum_cls must be an Enum class")
    if not isinstance(name, str):
        raise TypeError("name must be a string")
    return name not in enum_cls.__members__


def verify(member: enum.Enum, enum_cls: Type[enum.Enum]) -> enum.Enum:
    """Verify that *member* belongs to *enum_cls* and return it.

    Args:
        member: The enum member to verify.
        enum_cls: The enum class the member should belong to.

    Returns:
        *member* when it is a member of *enum_cls*.

    Raises:
        TypeError: If *member* is not an Enum member or *enum_cls* is not an
            Enum class.
        ValueError: If *member* belongs to a different enum class.

    Examples:
        >>> from enum import Enum
        >>> class Color(Enum):
        ...     RED = 1
        ...     GREEN = 2
        >>> verify(Color.RED, Color) is Color.RED
        True
    """
    if not isinstance(member, enum.Enum) or isinstance(member, enum.EnumMeta):
        raise TypeError("member must be an Enum member")
    if not isinstance(enum_cls, enum.EnumMeta):
        raise TypeError("enum_cls must be an Enum class")
    if member.__class__ is not enum_cls:
        raise ValueError(f"{member} does not belong to {enum_cls.__name__}")
    return member
