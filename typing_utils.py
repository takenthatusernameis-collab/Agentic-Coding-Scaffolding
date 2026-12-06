"""Utilities for working with type hints (wrapping :mod:`typing`)."""

import typing as _typing

__all__ = [
    "Self",
    "assert_type",
    "assert_never",
    "clear_overloads",
    "get_overloads",
    "final",
    "get_args",
    "get_origin",
    "get_type_hints",
    "is_literal",
    "is_typeddict",
    "no_type_check",
    "overload",
    "reveal_type",
    "runtime_checkable",
    "Final",
    "Literal",
    "cast",
    "ClassVar",
    "TypeAlias",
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
