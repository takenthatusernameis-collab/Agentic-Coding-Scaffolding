"""Type introspection utilities."""

from __future__ import annotations

import sys
import typing
from typing import Any, Callable, Dict, List, Literal, Tuple, Union, get_args, get_origin

__all__: List[str] = [
    "is_optional",
    "is_union",
    "is_literal",
    "is_generic",
    "get_type_args",
    "type_name",
    "is_subclass_safe",
    "is_type_var",
    "is_class_var",
    "is_none_type",
    "is_any",
    "unwrap_optional",
    "is_callable",
    "is_tuple",
    "is_list_type",
    "is_dict_type",
    "get_origin_name",
]


def _is_optional_type(tp: Any) -> bool:
    origin = get_origin(tp)
    args = get_args(tp)
    if origin is Union:
        return type(None) in args
    if sys.version_info >= (3, 10):
        from types import UnionType

        if isinstance(tp, UnionType):
            return type(None) in args
    return False


def is_optional(tp: Any) -> bool:
    """Return True if the type is Optional[T] (Union[T, None])."""
    if tp is type(None):
        return True
    return _is_optional_type(tp)


def is_union(tp: Any) -> bool:
    """Return True if the type is a Union."""
    origin = get_origin(tp)
    if origin is Union:
        return True
    if sys.version_info >= (3, 10):
        from types import UnionType

        if isinstance(tp, UnionType):
            return True
    return False


def is_literal(tp: Any) -> bool:
    """Return True if the type is a Literal."""
    origin = get_origin(tp)
    if origin is Literal:
        return True
    if sys.version_info >= (3, 8):
        try:
            # In Python 3.8+, Literal is from typing
            if getattr(tp, "__origin__", None) is Literal:
                return True
        except Exception:
            pass
    # Fallback for some Python versions
    try:
        _LiteralGenericAlias = getattr(typing, "_LiteralGenericAlias", None)
        if _LiteralGenericAlias is not None and isinstance(tp, _LiteralGenericAlias):
            return True
    except Exception:
        pass
    return False


def is_generic(tp: Any) -> bool:
    """Return True if the type is a generic alias (e.g., List[int])."""
    origin = get_origin(tp)
    if origin is None:
        if hasattr(tp, "__origin__") and getattr(tp, "__origin__") is not None:
            origin = getattr(tp, "__origin__")
        else:
            return False
    # Exclude Union, Optional, Literal - these are not generic aliases
    if origin is Union or origin is Literal:
        return False
    if sys.version_info >= (3, 10):
        from types import UnionType

        if origin is UnionType:
            return False
    return True


def get_type_args(tp: Any) -> tuple[Any, ...]:
    """Return the type arguments of a generic type, if any."""
    return get_args(tp)


def type_name(tp: Any) -> str:
    """Return a human-readable name for a type."""
    if tp is None:
        return "None"
    origin = get_origin(tp)
    if origin is not None:
        # Handle special origins for better readability
        if sys.version_info >= (3, 10):
            from types import UnionType

            if origin is UnionType:
                origin_name = "Union"
            elif origin is Callable:
                origin_name = "Callable"
            elif origin is Union:
                origin_name = "Union"
            elif origin is Literal:
                origin_name = "Literal"
            else:
                origin_name = getattr(origin, "__name__", str(origin))
        else:
            if origin is Union:
                origin_name = "Union"
            elif origin is Literal:
                origin_name = "Literal"
            elif origin is Callable:
                origin_name = "Callable"
            else:
                origin_name = getattr(origin, "__name__", str(origin))

        args = get_args(tp)
        # Special handling for Callable: args is ([arg_types], return_type)
        if origin_name == "Callable" and len(args) == 2:
            arg_types, return_type = args
            arg_strs = [type_name(a) for a in arg_types]
            args_str = f"[{', '.join(arg_strs)}], {type_name(return_type)}"
        else:
            args_list: List[str] = []
            for a in args:
                args_list.append(type_name(a))
            args_str = ", ".join(args_list)

        # Special case: Optional[T] -> Union[T, None] should show as Optional[T]
        if origin_name == "Union" and args_str.endswith(", NoneType"):
            # Check if it's a simple Optional (only two args, one being NoneType)
            non_none = [a for a in args if a is not type(None)]
            if len(non_none) == 1:
                return f"Optional[{type_name(non_none[0])}]"
        if args_str:
            return f"{origin_name}[{args_str}]"
        return str(origin_name)
    if hasattr(tp, "__name__"):
        name = getattr(tp, "__name__")
        return str(name)
    return str(tp)


def is_subclass_safe(cls: Any, base: Any) -> bool:
    """Safely check subclass relationship without raising TypeError."""
    try:
        return issubclass(cls, base)
    except Exception:
        return False


def is_type_var(tp: Any) -> bool:
    """Return True if *tp* is a typing.TypeVar."""
    return isinstance(tp, typing.TypeVar)


def is_class_var(tp: Any) -> bool:
    """Return True if *tp* is a typing.ClassVar."""
    origin = get_origin(tp)
    if origin is typing.ClassVar:
        return True
    return tp is typing.ClassVar


def is_none_type(tp: Any) -> bool:
    """Return True if *tp* is NoneType."""
    return tp is type(None) or tp is None


def is_any(tp: Any) -> bool:
    """Return True if *tp* is typing.Any."""
    return tp is Any


def unwrap_optional(tp: Any) -> Any:
    """Return the inner type of Optional[...], else return tp unchanged."""
    if not is_optional(tp):
        return tp
    args = get_args(tp)
    # Filter out None
    non_none = [a for a in args if a is not type(None)]
    if len(non_none) == 1:
        return non_none[0]
    # If multiple non-None (shouldn't happen for Optional), return Union of them
    if len(non_none) > 1:
        return Union[tuple(non_none)]  # type: ignore[misc]
    return tp


def is_callable(tp: Any) -> bool:
    """Return True if *tp* is a Callable type.

    Detects both the bare ``typing.Callable`` alias and parameterized forms
    such as ``Callable[[int], str]``. On Python 3.9+, ``get_origin`` of a
    parameterized ``Callable`` returns ``collections.abc.Callable``, so the
    check is performed against that ABC as well as ``typing.Callable``.

    Args:
        tp: The type to inspect.

    Returns:
        ``True`` if *tp* is a ``Callable`` type alias, ``False`` otherwise.

    Examples:
        >>> is_callable(Callable)
        True
        >>> is_callable(Callable[[int], str])
        True
        >>> is_callable(int)
        False
    """
    origin = get_origin(tp)
    if origin is Callable:
        return True
    if tp is Callable:
        return True
    try:
        import collections.abc as _abc

        if origin is _abc.Callable:
            return True
        if tp is _abc.Callable:
            return True
    except Exception:
        pass
    return False


def is_tuple(tp: Any) -> bool:
    """Return True if *tp* is a Tuple type."""
    origin = get_origin(tp)
    if origin is tuple or origin is Tuple:
        return True
    if tp is tuple or tp is Tuple:
        return True
    return False


def is_list_type(tp: Any) -> bool:
    """Return True if *tp* is a List type."""
    origin = get_origin(tp)
    if origin is list or origin is List:
        return True
    if tp is list or tp is List:
        return True
    return False


def is_dict_type(tp: Any) -> bool:
    """Return True if *tp* is a Dict type."""
    origin = get_origin(tp)
    if origin is dict or origin is Dict:
        return True
    if tp is dict or tp is Dict:
        return True
    return False


def get_origin_name(tp: Any) -> str:
    """Return the name of the origin of a generic type."""
    origin = get_origin(tp)
    if origin is None:
        if hasattr(tp, "__name__"):
            return str(getattr(tp, "__name__"))
        return str(tp)
    # Handle special origins for better readability
    if sys.version_info >= (3, 10):
        from types import UnionType

        if origin is UnionType:
            return "Union"
    if origin is Union:
        return "Union"
    if origin is Literal:
        return "Literal"
    if origin is Callable:
        return "Callable"
    if hasattr(origin, "__name__"):
        return str(getattr(origin, "__name__"))
    return str(origin)
