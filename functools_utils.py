"""Functional programming utilities for composing and transforming functions."""

import functools as _functools
import inspect
from collections.abc import Iterable
from typing import Any, Callable, TypeVar, cast

T = TypeVar("T")
R = TypeVar("R")

#: Sentinel used to distinguish "no initializer supplied" from an explicit
#: ``None`` initializer in :func:`reduce`.
_MISSING: Any = object()


__all__ = [
    "R",
    "T",
    "apply",
    "cache",
    "cached_property",
    "cmp_to_key",
    "compose",
    "const",
    "curry",
    "flip",
    "lru_cache",
    "partial",
    "partialmethod",
    "pipe",
    "reduce",
    "singledispatch",
    "singledispatchmethod",
    "total_ordering",
    "update_wrapper",
    "wraps",
    "recursive_repr",
]


def compose(*functions: Callable[[Any], Any]) -> Callable[[Any], Any]:
    """Compose multiple functions from right to left.

    Args:
        *functions: Functions to compose. The rightmost function is applied
            first, and its result is passed to the function to its left.

    Returns:
        A composed function.

    Raises:
        ValueError: If no functions are provided.

    Examples:
        >>> def add_one(x: int) -> int:
        ...     return x + 1
        >>> def multiply_by_two(x: int) -> int:
        ...     return x * 2
        >>> composed = compose(multiply_by_two, add_one)
        >>> composed(3)
        8
    """

    if not functions:
        raise ValueError("At least one function must be provided")

    def composed(arg: Any) -> Any:
        result = arg
        for func in reversed(functions):
            result = func(result)
        return result

    return composed


def pipe(arg: Any, *functions: Callable[[Any], Any]) -> Any:
    """Apply a value through a pipeline of functions from left to right.

    Args:
        arg: The initial value to pass through the pipeline.
        *functions: Functions to apply in order.

    Returns:
        The final result after applying all functions.

    Examples:
        >>> def add_one(x: int) -> int:
        ...     return x + 1
        >>> def multiply_by_two(x: int) -> int:
        ...     return x * 2
        >>> pipe(3, add_one, multiply_by_two)
        8
    """
    result = arg
    for func in functions:
        result = func(result)
    return result


def curry(func: Callable[..., R]) -> Callable[..., Any]:
    """Curry a function to allow partial application.

    Args:
        func: The function to curry.

    Returns:
        A curried version of the function.

    Raises:
        TypeError: If ``func`` is not callable.

    Examples:
        >>> def add(x: int, y: int) -> int:
        ...     return x + y
        >>> curried = curry(add)
        >>> curried(1)(2)
        3
        >>> def add_with_default(x: int, y: int, z: int = 10) -> int:
        ...     return x + y + z
        >>> curry(add_with_default)(1)(2)
        13
    """
    if not callable(func):
        raise TypeError("func must be callable")

    try:
        signature = inspect.signature(func)
    except (TypeError, ValueError):
        signature = None

    def _can_call(*args: Any, **kwargs: Any) -> bool:
        """Return True if the accumulated arguments satisfy the signature.

        A signature is satisfied when every required parameter (those without
        a default, excluding ``*args``/``**kwargs``) has been supplied.  This
        lets currying stop at the right point for functions with defaults,
        keyword-only parameters, and variadic parameters.
        """
        if signature is None:
            return True
        try:
            bound = signature.bind(*args, **kwargs)
        except TypeError:
            return False
        for param in signature.parameters.values():
            if param.kind in (
                inspect.Parameter.POSITIONAL_ONLY,
                inspect.Parameter.POSITIONAL_OR_KEYWORD,
                inspect.Parameter.KEYWORD_ONLY,
            ):
                if param.default is inspect.Parameter.empty and param.name not in bound.arguments:
                    return False
        # Variadic parameters (*args/**kwargs) are never required, so a call
        # is allowed as soon as all required named parameters are supplied.
        return True

    def curried(*args: Any, **kwargs: Any) -> Any:
        if _can_call(*args, **kwargs):
            return func(*args, **kwargs)
        return lambda *more_args, **more_kwargs: curried(*args, *more_args, **kwargs, **more_kwargs)

    return curried


def apply(func: Callable[[T], R], value: T) -> R:
    """Apply a function to a value.

    Args:
        func: The function to apply.
        value: The value to apply the function to.

    Returns:
        The result of applying the function.

    Raises:
        TypeError: If ``func`` is not callable.

    Examples:
        >>> apply(lambda x: x * 2, 5)
        10
    """
    if not callable(func):
        raise TypeError("func must be callable")
    return func(value)


def flip(func: Callable[..., R]) -> Callable[..., R]:
    """Return a function that calls *func* with its first two arguments swapped.

    The returned function accepts the same arguments as *func* but forwards the
    first two positional arguments in reverse order. Any remaining positional
    and keyword arguments are passed through unchanged.

    Args:
        func: The function whose first two positional arguments are swapped.

    Returns:
        A new function with the first two positional arguments flipped.

    Raises:
        TypeError: If ``func`` is not callable.

    Examples:
        >>> def subtract(a: int, b: int) -> int:
        ...     return a - b
        >>> flip(subtract)(3, 10)
        7
    """
    if not callable(func):
        raise TypeError("func must be callable")

    def flipped(a: Any, b: Any, *args: Any, **kwargs: Any) -> R:
        return func(b, a, *args, **kwargs)

    return flipped


def const(value: R) -> Callable[..., R]:
    """Return a function that always returns *value*, ignoring its arguments.

    The returned function accepts any positional and keyword arguments and
    yields *value* unchanged. This is the classic "constant" combinator, useful
    for building callbacks with a fixed result.

    Args:
        value: The value the returned function always yields.

    Returns:
        A function that ignores its arguments and returns *value*.

    Examples:
        >>> answer = const(42)
        >>> answer()
        42
        >>> answer(1, 2, key="ignored")
        42
    """

    def constant(*args: Any, **kwargs: Any) -> R:
        return value

    return constant


def partial(func: Callable[..., R], *args: Any, **kwargs: Any) -> Callable[..., R]:
    """Return a new function with *func* partially applied to *args*/*kwargs*.

    A thin wrapper around :func:`functools.partial` that fixes some of *func*'s
    arguments ahead of time, producing a callable that accepts the remaining
    arguments.

    Args:
        func: The function to partially apply.
        *args: Positional arguments fixed ahead of time.
        **kwargs: Keyword arguments fixed ahead of time.

    Returns:
        A new callable with the supplied arguments already bound.

    Raises:
        TypeError: If ``func`` is not callable.

    Examples:
        >>> def multiply(a: int, b: int, c: int) -> int:
        ...     return a * b * c
        >>> triple = partial(multiply, 3)
        >>> triple(2, 4)
        24
    """
    if not callable(func):
        raise TypeError("func must be callable")
    return _functools.partial(func, *args, **kwargs)


def partialmethod(func: Callable[..., R], *args: Any, **kwargs: Any) -> Any:
    """Return a descriptor for a method with some arguments pre-applied.

    A thin wrapper around :func:`functools.partialmethod` (Python 3.4+), the
    method-level counterpart to :func:`partial`. The returned descriptor, when
    accessed on an instance, calls *func* with the instance as the first
    positional argument followed by the pre-supplied *args*/*kwargs. This is
    useful for defining several related methods on a class from a single more
    general implementation.

    Args:
        func: The underlying method to partially apply.
        *args: Positional arguments fixed ahead of time (after ``self``).
        **kwargs: Keyword arguments fixed ahead of time.

    Returns:
        A descriptor that produces the partially applied method on access.

    Raises:
        TypeError: If ``func`` is not callable.

    Examples:
        >>> class Greeter:
        ...     def __init__(self, greeting: str) -> None:
        ...         self.greeting = greeting
        ...     def greet(self, punct: str = "!") -> str:
        ...         return f"{self.greeting}{punct}"
        ...     excited = partialmethod(greet, punct="!!")
        >>> g = Greeter("Hello")
        >>> g.greet()
        'Hello!'
        >>> g.excited()
        'Hello!!'
    """
    if not callable(func):
        raise TypeError("func must be callable")
    return _functools.partialmethod(func, *args, **kwargs)


def reduce(
    function: Callable[..., R], iterable: Iterable[Any], initializer: Any = _MISSING
) -> R:
    """Reduce *iterable* by repeatedly applying *function* to a running value.

    A thin wrapper around :func:`functools.reduce`. When *initializer* is not
    supplied the first element of *iterable* seeds the accumulation; otherwise
    *initializer* is used as the starting value. Supplying ``None`` explicitly
    as the initializer is supported and distinct from omitting it.

    Args:
        function: A callable taking the accumulated value and the next item.
        iterable: The items to reduce.
        initializer: An optional starting value. When omitted, the first item
            of *iterable* is used as the seed.

    Returns:
        The accumulated result.

    Examples:
        >>> reduce(lambda acc, x: acc + x, [1, 2, 3, 4])
        10
        >>> reduce(lambda acc, x: acc + x, [1, 2, 3], 10)
        16
    """
    if initializer is _MISSING:
        return cast(R, _functools.reduce(function, iterable))
    return cast(R, _functools.reduce(function, iterable, initializer))


def lru_cache(
    maxsize: int | None = 128, typed: bool = False
) -> Callable[[Callable[..., R]], Callable[..., R]]:
    """Return a decorator that caches function calls using LRU eviction.

    A thin wrapper around :func:`functools.lru_cache` with input validation.

    Args:
        maxsize: Maximum number of cached calls. ``None`` disables eviction.
        typed: If ``True``, arguments of different types are cached separately.

    Returns:
        A decorator that wraps a function with an LRU cache.

    Raises:
        TypeError: If ``maxsize`` is not an int or ``None``, or if ``typed``
            is not a bool.
        ValueError: If ``maxsize`` is negative.

    Examples:
        >>> @lru_cache(maxsize=32)
        ... def fib(n: int) -> int:
        ...     if n < 2:
        ...         return n
        ...     return fib(n - 1) + fib(n - 2)
        >>> fib(10)
        55
        >>> fib.cache_info()
        CacheInfo(hits=8, misses=11, maxsize=32, currsize=11)
    """
    if maxsize is not None and (isinstance(maxsize, bool) or not isinstance(maxsize, int)):
        raise TypeError(f"maxsize must be an int or None, got {type(maxsize).__name__}")
    if maxsize is not None and maxsize < 0:
        raise ValueError("maxsize must be non-negative")
    if isinstance(typed, bool) is False:
        raise TypeError(f"typed must be a bool, got {type(typed).__name__}")
    return _functools.lru_cache(maxsize=maxsize, typed=typed)


def cache(func: Callable[..., R]) -> Callable[..., R]:
    """Return a decorator that caches function calls with no size limit.

    A thin wrapper around :func:`functools.cache` (Python 3.9+), which is
    equivalent to ``lru_cache(maxsize=None)``.

    Args:
        func: The function to cache.

    Returns:
        The cached function.

    Raises:
        TypeError: If ``func`` is not callable.

    Examples:
        >>> @cache
        ... def expensive_computation(x: int) -> int:
        ...     return x ** 2
        >>> expensive_computation(5)
        25
        >>> expensive_computation(5)  # cached
        25
    """
    if not callable(func):
        raise TypeError("func must be callable")
    return _functools.cache(func)


def cached_property(func: Callable[..., R]) -> Any:
    """Transform a method into a cached property.

    A thin wrapper around :func:`functools.cached_property`. The result is
    stored on the instance after the first call, so subsequent accesses return
    the cached value without re-computation.

    Args:
        func: The method to convert into a cached property.

    Returns:
        A property object that caches the method's return value.

    Raises:
        TypeError: If ``func`` is not callable.

    Examples:
        >>> class Data:
        ...     def __init__(self, value: int):
        ...         self.value = value
        ...
        ...     @cached_property
        ...     def squared(self) -> int:
        ...         return self.value ** 2
        >>> d = Data(5)
        >>> d.squared
        25
        >>> d.squared  # cached
        25
    """
    if not callable(func):
        raise TypeError("func must be callable")
    return _functools.cached_property(func)


def cmp_to_key(func: Callable[[Any, Any], int]) -> Callable[[Any], Any]:
    """Convert a comparison function to a key function for sorting.

    A thin wrapper around :func:`functools.cmp_to_key`. The returned key
    function can be used with :func:`sorted`, :func:`list.sort`, or
    :func:`min`/:func:`max` to sort or compare elements using the old-style
    comparison function that returns negative, zero, or positive.

    Args:
        func: A comparison function taking two arguments and returning a
            negative value if the first is less than the second, zero if equal,
            or a positive value if greater.

    Returns:
        A key function that wraps the comparison logic.

    Raises:
        TypeError: If ``func`` is not callable.

    Examples:
        >>> def compare(a: int, b: int) -> int:
        ...     return a - b
        >>> sorted([3, 1, 2], key=cmp_to_key(compare))
        [1, 2, 3]
    """
    if not callable(func):
        raise TypeError("func must be callable")
    return _functools.cmp_to_key(func)


def total_ordering(cls: type) -> type:
    """Class decorator that fills in missing ordering methods.

    A thin wrapper around :func:`functools.total_ordering`. Given a class that
    defines at least one of ``__lt__``, ``__le__``, ``__gt__``, ``__ge__``,
    and ``__eq__``, this decorator supplies the rest so that all rich
    comparisons are supported.

    Args:
        cls: The class to decorate. Must define ``__eq__`` and at least one
            ordering method.

    Returns:
        The same class with the missing ordering methods added.

    Raises:
        TypeError: If ``cls`` is not a class, or if it does not define
            ``__eq__`` and at least one ordering method.

    Examples:
        >>> @total_ordering
        ... class Point:
        ...     def __init__(self, x: int, y: int):
        ...         self.x = x
        ...         self.y = y
        ...     def __eq__(self, other: object) -> bool:
        ...         return isinstance(other, Point) and self.x == other.x and self.y == other.y
        ...     def __lt__(self, other: "Point") -> bool:
        ...         return (self.x, self.y) < (other.x, other.y)
        >>> Point(1, 2) < Point(3, 4)
        True
        >>> Point(1, 2) >= Point(1, 2)
        True
    """
    if not isinstance(cls, type):
        raise TypeError("cls must be a class")
    return _functools.total_ordering(cls)


def singledispatch(func: Callable[..., R]) -> Any:
    """Create a single-dispatch generic function.

    A thin wrapper around :func:`functools.singledispatch` that transforms a
    function into a generic function, which can have different behaviours
    depending on the type of its first argument. The decorated function acts
    as the default implementation. Additional implementations are registered
    using the ``.register()`` method on the returned generic function.

    Args:
        func: The default implementation to wrap.

    Returns:
        A generic function with a ``register`` method for adding type-specific
        implementations.

    Raises:
        TypeError: If ``func`` is not callable.

    Examples:
        >>> @singledispatch
        ... def fun(arg):
        ...     return f"default: {arg!r}"
        >>> @fun.register
        ... def _(arg: int):
        ...     return f"int: {arg}"
        >>> @fun.register
        ... def _(arg: str):
        ...     return f"str: {arg}"
        >>> fun(1)
        'int: 1'
        >>> fun("hello")
        'str: hello'
        >>> fun(1.5)
        'default: 1.5'
    """
    if not callable(func):
        raise TypeError("func must be callable")
    return _functools.singledispatch(func)


def singledispatchmethod(func: Callable[..., R]) -> Any:
    """Create a single-dispatch generic method.

    A thin wrapper around :func:`functools.singledispatchmethod` (Python 3.8+).
    Similar to :func:`singledispatch` but designed for methods. The type of the
    *first non-self/cls argument* determines which implementation is called.

    Args:
        func: The default implementation to wrap.

    Returns:
        A generic method with a ``register`` method for adding type-specific
        implementations.

    Raises:
        TypeError: If ``func`` is not callable.

    Examples:
        >>> class Negator:
        ...     @singledispatchmethod
        ...     def neg(self, arg):
        ...         raise NotImplementedError(f"Cannot negate {type(arg)}")
        ...     @neg.register
        ...     def _(self, arg: int):
        ...         return -arg
        ...     @neg.register
        ...     def _(self, arg: bool):
        ...         return not arg
        >>> n = Negator()
        >>> n.neg(5)
        -5
        >>> n.neg(True)
        False
    """
    if not callable(func):
        raise TypeError("func must be callable")
    return _functools.singledispatchmethod(func)


def wraps(
    wrapped: Callable[..., Any],
    assigned: Iterable[str] = _functools.WRAPPER_ASSIGNMENTS,
    updated: Iterable[str] = _functools.WRAPPER_UPDATES,
) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Return a decorator that copies *wrapped*'s metadata onto the wrapper.

    A thin wrapper around :func:`functools.wraps` (itself :func:`functools.partial`
    of :func:`functools.update_wrapper`). When applied to a wrapper function, it
    copies ``__module__``, ``__name__``, ``__qualname__``, ``__annotations__``,
    ``__doc__`` (by default) and updates ``__dict__`` so the wrapper appears to be
    the wrapped function for introspection purposes.

    Args:
        wrapped: The function whose metadata will be copied onto the wrapper.
        assigned: Tuple of attribute names assigned directly from *wrapped* to the
            wrapper. Defaults to :data:`functools.WRAPPER_ASSIGNMENTS`.
        updated: Tuple of attribute names merged from *wrapped* into the wrapper's
            ``__dict__``. Defaults to :data:`functools.WRAPPER_UPDATES`.

    Returns:
        A decorator that, when applied to a wrapper function, updates the wrapper
        in place and returns it.

    Raises:
        TypeError: If ``wrapped`` is not callable.

    Examples:
        >>> def my_decorator(func):
        ...     @wraps(func)
        ...     def wrapper(*args, **kwargs):
        ...         \"\"\"Wrapper docstring.\"\"\"
        ...         return func(*args, **kwargs)
        ...     return wrapper
        >>> @my_decorator
        ... def original(x: int) -> int:
        ...     \"\"\"Original docstring.\"\"\"
        ...     return x * 2
        >>> original.__name__
        'original'
        >>> original.__doc__
        'Original docstring.'
        >>> original(5)
        10
    """
    if not callable(wrapped):
        raise TypeError("wrapped must be callable")
    return _functools.partial(
        _functools.update_wrapper,
        wrapped=wrapped,
        assigned=assigned,
        updated=updated,
    )


def update_wrapper(
    wrapper: Callable[..., Any],
    wrapped: Callable[..., Any],
    assigned: Iterable[str] = _functools.WRAPPER_ASSIGNMENTS,
    updated: Iterable[str] = _functools.WRAPPER_UPDATES,
) -> Callable[..., Any]:
    """Update *wrapper* in place to look like *wrapped* and return it.

    A thin wrapper around :func:`functools.update_wrapper`. It copies the
    attributes named in *assigned* directly from *wrapped* onto *wrapper* and
    merges the attributes named in *updated* from *wrapped* into *wrapper*'s
    ``__dict__``. Returns *wrapper* so it can be used as a decorator itself.

    Args:
        wrapper: The wrapper function to update in place.
        wrapped: The function whose metadata will be copied onto *wrapper*.
        assigned: Tuple of attribute names assigned directly from *wrapped* to
            *wrapper*. Defaults to :data:`functools.WRAPPER_ASSIGNMENTS`.
        updated: Tuple of attribute names merged from *wrapped* into
            *wrapper*'s ``__dict__``. Defaults to :data:`functools.WRAPPER_UPDATES`.

    Returns:
        The updated *wrapper*.

    Raises:
        TypeError: If *wrapper* or *wrapped* is not callable.

    Examples:
        >>> def my_decorator(func):
        ...     def wrapper(*args, **kwargs):
        ...         \"\"\"Wrapper docstring.\"\"\"
        ...         return func(*args, **kwargs)
        ...     return update_wrapper(wrapper, func)
        >>> @my_decorator
        ... def original(x: int) -> int:
        ...     \"\"\"Original docstring.\"\"\"
        ...     return x * 2
        >>> original.__name__
        'original'
        >>> original.__doc__
        'Original docstring.'
        >>> original(5)
        10
    """
    if not callable(wrapper):
        raise TypeError("wrapper must be callable")
    if not callable(wrapped):
        raise TypeError("wrapped must be callable")
    return _functools.update_wrapper(
        wrapper, wrapped, assigned=assigned, updated=updated
    )


def recursive_repr(fillvalue: str = "...") -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Wrap :func:`functools.recursive_repr`.

    Args:
        fillvalue: The string used in place of a recursive repr.

    Returns:
        A decorator that detects recursive calls to ``__repr__``.
    """
    result = _functools.recursive_repr(fillvalue)  # type: ignore[attr-defined]
    return cast(Callable[[Callable[..., Any]], Callable[..., Any]], result)
