"""Utilities for working with type hints (wrapping :mod:`typing`)."""

import typing as _typing
from typing import Any, Callable

__all__ = [
    "Self",
    "assert_type",
    "assert_never",
    "clear_overloads",
    "dataclass_transform",
    "final",
    "get_overloads",
    "get_args",
    "get_origin",
    "get_type_hints",
    "is_literal",
    "is_typeddict",
    "no_type_check",
    "no_type_check_decorator",
    "overload",
    "override",
    "reveal_type",
    "runtime_checkable",
    "Annotated",
    "Concatenate",
    "Final",
    "Generic",
    "Literal",
    "LiteralString",
    "Never",
    "NewType",
    "NotRequired",
    "ParamSpec",
    "ParamSpecArgs",
    "ParamSpecKwargs",
    "Protocol",
    "Required",
    "TypeAlias",
    "TypeAliasType",
    "TypeGuard",
    "TypeVar",
    "TypeVarTuple",
    "Unpack",
    "cast",
    "ClassVar",
]


def get_type_hints(obj, globalns=None, localns=None, include_extras=False):
    """Return a dictionary containing type hints for a function, method, or module.

    See :func:`typing.get_type_hints`.
    """
    return _typing.get_type_hints(
        obj, globalns=globalns, localns=localns, include_extras=include_extras
    )


def get_overloads(func):
    """Return a list of overload implementations registered for ``func``.

    See :func:`typing.get_overloads`.
    """
    return _typing.get_overloads(func)


def get_origin(tp):
    """Return the unsubscripted generic type of ``tp``, or ``None`` if unsupported.

    See :func:`typing.get_origin`.
    """
    return _typing.get_origin(tp)


def get_args(tp):
    """Return the type arguments of ``tp`` as a tuple, or an empty tuple if unsupported.

    See :func:`typing.get_args`.
    """
    return _typing.get_args(tp)


def is_typeddict(tp):
    """Return ``True`` if ``tp`` is a :class:`typing.TypedDict` meta-class or instance.

    See :func:`typing.is_typeddict`.
    """
    return _typing.is_typeddict(tp)


def is_literal(tp):
    """Return ``True`` if ``tp`` is a :class:`typing.Literal` type."""
    try:
        from typing import Literal, get_origin

        origin = get_origin(tp)
        if origin is Literal:
            return True
    except Exception:
        pass
    # Python 3.8+
    try:
        import typing

        origin = getattr(tp, "__origin__", None)
        if origin is getattr(typing, "Literal", None):
            return True
    except Exception:
        pass
    # Python 3.9+ uses typing._LiteralGenericAlias
    try:
        from typing import _LiteralGenericAlias

        if isinstance(tp, _LiteralGenericAlias):
            return True
    except Exception:
        pass
    # Python 3.8 uses typing.LiteralMeta
    try:
        if isinstance(tp, type) and tp.__name__ == "Literal" and tp.__module__ == "typing":
            # This is the Literal class itself in some forms
            pass
    except Exception:
        pass
    return False


def assert_type(val: object, typ: object, /) -> object:
    """Assert that ``val`` has type ``typ`` at runtime-checkable boundaries.

    Wraps :func:`typing.assert_type` (no-op at runtime).
    """
    return val  # typing.assert_type is a static check only


def assert_never(val: _typing.Never, /) -> _typing.NoReturn:
    """Raise an :class:`AssertionError` for exhaustive type narrowing.

    Wraps :func:`typing.assert_never`. At runtime this function always raises
    an :class:`AssertionError` with a message indicating the unexpected value.
    It is intended for use in ``match``/``if`` branches that should be
    unreachable after exhaustive type narrowing.

    Example:
        >>> from typing import Union
        >>> def handle(x: Union[int, str]) -> None:
        ...     if isinstance(x, int):
        ...         print("int")
        ...     elif isinstance(x, str):
        ...         print("str")
        ...     else:
        ...         assert_never(x)  # type checker confirms exhaustiveness
    """
    _typing.assert_never(val)


def final(cls_or_func):
    """Mark a class or method as final (cannot be subclassed/overridden).

    Wraps :func:`typing.final`. This is a no-op at runtime but signals to
    static type checkers that the decorated class should not be subclassed
    or the decorated method should not be overridden.

    Example:
        >>> @final
        ... class Base:
        ...     pass
        >>> @final
        ... def method(self) -> None:
        ...     pass
    """
    return _typing.final(cls_or_func)


def runtime_checkable(cls):
    """Mark a protocol class as runtime-checkable.

    Wraps :func:`typing.runtime_checkable`. This decorator makes a
    :class:`typing.Protocol` class support ``isinstance`` and ``issubclass``
    checks at runtime.

    Example:
        >>> from typing import Protocol
        >>> @runtime_checkable
        ... class MyProto(Protocol):
        ...     def method(self) -> int: ...
        >>> isinstance(object(), MyProto)
        False
    """
    return _typing.runtime_checkable(cls)


def clear_overloads():
    """Clear the overload registry for all functions.

    Wraps :func:`typing.clear_overloads`. This function removes all
    registered overloads, which can be useful in test isolation or
    REPL environments.

    Example:
        >>> from typing import overload
        >>> @overload
        ... def func(x: int) -> int: ...
        >>> @overload
        ... def func(x: str) -> str: ...
        >>> clear_overloads()
    """
    return _typing.clear_overloads()


def no_type_check(func_or_class):
    """Disable type checking for a function or class.

    Wraps :func:`typing.no_type_check`. This decorator suppresses
    type checking errors within the decorated function or class body
    at static analysis time. At runtime it is a no-op.

    Example:
        >>> @no_type_check
        ... def untyped_func(x):
        ...     return x.unknown_attribute
    """
    return _typing.no_type_check(func_or_class)


Self = _typing.Self
overload = _typing.overload
Final = _typing.Final
Literal = _typing.Literal
ClassVar = _typing.ClassVar
TypeAlias = _typing.TypeAlias


def cast(typ, val):
    """Cast a value to a type without changing it at runtime.

    Wraps :func:`typing.cast`. At runtime this returns ``val`` unchanged;
    static type checkers treat the result as having type ``typ``.

    Example:
        >>> cast(int, "42")
        '42'
    """
    return _typing.cast(typ, val)


def reveal_type(obj):
    """Reveal the inferred type of *obj*.

    Wraps :func:`typing.reveal_type`. At runtime this prints a message
    containing the type of *obj* and returns *obj* unchanged.

    Example:
        >>> reveal_type(42)
        42
    """
    return _typing.reveal_type(obj)


def no_type_check_decorator(func_or_class):
    """Decorator form of :func:`no_type_check` for use without arguments.

    Wraps :func:`typing.no_type_check_decorator`. At runtime this is a no-op;
    static type checkers suppress errors within the decorated function or class.

    Example:
        >>> @no_type_check_decorator
        ... def untyped_func(x):
        ...     return x.unknown_attribute
    """
    return _typing.no_type_check_decorator(func_or_class)


def dataclass_transform(
    *,
    eq_default: bool = True,
    order_default: bool = False,
    kw_only_default: bool = False,
    field_specifiers: tuple[type[Any] | Callable[..., Any], ...] = (),
    **kwargs: bool,
):
    """Decorator to mark a class or function as providing dataclass-like behavior.

    Wraps :func:`typing.dataclass_transform` (Python 3.11+). This is a no-op at
    runtime but signals to static type checkers that the decorated object
    behaves like a dataclass factory.

    Example:
        >>> @dataclass_transform()
        ... def create_model(**fields):
        ...     pass
    """
    return _typing.dataclass_transform(
        eq_default=eq_default,
        order_default=order_default,
        kw_only_default=kw_only_default,
        field_specifiers=field_specifiers,
        **kwargs,
    )


# Re-exports of newer typing constructs
Never = _typing.Never
TypeGuard = _typing.TypeGuard
ParamSpec = _typing.ParamSpec
ParamSpecArgs = _typing.ParamSpecArgs
ParamSpecKwargs = _typing.ParamSpecKwargs
TypeVar = _typing.TypeVar
TypeVarTuple = _typing.TypeVarTuple
LiteralString = _typing.LiteralString
Required = _typing.Required
NotRequired = _typing.NotRequired
Unpack = _typing.Unpack
TypeAliasType = _typing.TypeAliasType  # type: ignore[attr-defined]
override = _typing.override  # type: ignore[attr-defined]

# Additional core typing constructs
Annotated = _typing.Annotated
Concatenate = _typing.Concatenate
Generic = _typing.Generic
NewType = _typing.NewType
Protocol = _typing.Protocol
