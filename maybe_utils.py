"""Maybe/Option type utilities for functional programming patterns."""

from typing import Any, Callable, Generic, Optional, TypeVar

T = TypeVar("T")
U = TypeVar("U")
E = TypeVar("E")
V = TypeVar("V")


class Maybe(Generic[T]):
    """Represents an optional value that may or may not exist."""

    __slots__ = ("_value", "_is_some")

    def __init__(self, value: Optional[T] = None, is_some: bool = True) -> None:
        """Initialize a Maybe instance."""
        if value is None and is_some:
            self._is_some = False
            self._value = None
        else:
            self._is_some = is_some and value is not None
            self._value = value if self._is_some else None

    @classmethod
    def some(cls, value: V) -> "Maybe[V]":
        """Create a Some variant with a value."""
        if value is None:
            raise TypeError("Some cannot contain None")
        return cls(value, is_some=True)  # type: ignore[arg-type,return-value]

    @staticmethod
    def nothing() -> "Maybe[Any]":
        """Create a Nothing variant."""
        return Maybe(None, is_some=False)

    @staticmethod
    def from_optional(value: Optional[V]) -> "Maybe[V]":
        """Create Maybe from a Python optional value."""
        if value is None:
            return Maybe.nothing()
        return Maybe.some(value)

    def is_some(self) -> bool:
        """Check if this is a Some variant."""
        return self._is_some

    def is_nothing(self) -> bool:
        """Check if this is a Nothing variant."""
        return not self._is_some

    def unwrap(self) -> T:
        """Get the value, raising an error if Nothing."""
        if not self._is_some:
            raise ValueError("Called unwrap on Nothing")
        assert self._value is not None
        return self._value

    def map_or(self, default: U, fn: Callable[[T], U]) -> U:
        """Apply a function to the contained value if Some, otherwise return default.

        >>> Maybe.some(2).map_or(0, lambda x: x * 3)
        6
        >>> Maybe.nothing().map_or(0, lambda x: x * 3)
        0
        """
        if not self._is_some or self._value is None:
            return default
        try:
            result = fn(self._value)
            return default if result is None else result
        except Exception:
            return default

    def map_or_else(self, default_fn: Callable[[], U], fn: Callable[[T], U]) -> U:
        """Apply a function to the contained value if Some, otherwise compute default.

        >>> Maybe.some(2).map_or_else(lambda: 0, lambda x: x * 3)
        6
        >>> Maybe.nothing().map_or_else(lambda: 0, lambda x: x * 3)
        0
        """
        if not self._is_some or self._value is None:
            try:
                return default_fn()
            except Exception:
                raise
        try:
            result = fn(self._value)
            if result is None:
                return default_fn()
            return result
        except Exception:
            try:
                return default_fn()
            except Exception:
                raise

    def unwrap_or(self, default: T) -> T:
        """Get the value or return a default if Nothing."""
        if self._is_some and self._value is not None:
            return self._value
        return default

    def unwrap_or_else(self, fn: Callable[[], T]) -> T:
        """Get the value or compute a default if Nothing."""
        if self._is_some and self._value is not None:
            return self._value
        return fn()

    def map(self, fn: Callable[[T], U]) -> "Maybe[U]":
        """Apply a function if Some, otherwise return Nothing."""
        if not self._is_some or self._value is None:
            return Maybe.nothing()
        try:
            result = fn(self._value)
            if result is None:
                return Maybe.nothing()
            return Maybe.some(result)
        except Exception:
            return Maybe.nothing()

    def flat_map(self, fn: Callable[[T], "Maybe[U]"]) -> "Maybe[U]":
        """Chain a function returning Maybe."""
        if not self._is_some or self._value is None:
            return Maybe.nothing()
        try:
            return fn(self._value)
        except Exception:
            return Maybe.nothing()

    def filter(self, predicate: Callable[[T], bool]) -> "Maybe[T]":
        """Filter the value if it matches the predicate."""
        if not self._is_some or self._value is None:
            return Maybe.nothing()
        try:
            if predicate(self._value):
                return Maybe.some(self._value)
            return Maybe.nothing()
        except Exception:
            return Maybe.nothing()

    def and_then(self, fn: Callable[[T], "Maybe[U]"]) -> "Maybe[U]":
        """Alias for flat_map."""
        return self.flat_map(fn)

    def or_else(self, other: "Maybe[T]") -> "Maybe[T]":
        """Return self if Some, otherwise other."""
        if self._is_some:
            return self
        return other

    def __repr__(self) -> str:
        """String representation."""
        if self._is_some and self._value is not None:
            return f"Some({self._value!r})"
        return "Nothing"

    def __bool__(self) -> bool:
        """Boolean conversion."""
        return self._is_some

    def __eq__(self, other: object) -> bool:
        """Equality comparison."""
        if not isinstance(other, Maybe):
            return NotImplemented
        if self._is_some != other._is_some:
            return False
        if not self._is_some:
            return True
        return self._value == other._value


def sequence(maybes: list["Maybe[T]"]) -> "Maybe[list[T]]":
    """Convert a list of Maybe into a Maybe of a list.

    Returns ``Some`` containing the unwrapped values when every input is
    ``Some``; otherwise returns ``Nothing``.

    >>> sequence([Maybe.some(1), Maybe.some(2), Maybe.some(3)])
    Some([1, 2, 3])
    >>> sequence([Maybe.some(1), Maybe.nothing(), Maybe.some(3)])
    Nothing
    >>> sequence([])
    Some([])
    """
    if not isinstance(maybes, list):
        raise TypeError("maybes must be a list")
    values: list[T] = []
    for maybe in maybes:
        if not isinstance(maybe, Maybe) or maybe.is_nothing():
            return Maybe.nothing()
        values.append(maybe.unwrap())
    return Maybe.some(values)


def traverse(items: list[Any], fn: Callable[[Any], "Maybe[U]"]) -> "Maybe[list[U]]":
    """Apply *fn* to each item, collecting results into a Maybe of a list.

    Returns ``Nothing`` if any application yields ``Nothing``.

    >>> traverse([1, 2, 3], lambda x: Maybe.some(x * 2))
    Some([2, 4, 6])
    >>> traverse([1, 2, 3], lambda x: Maybe.nothing() if x == 2 else Maybe.some(x))
    Nothing
    """
    if not isinstance(items, list):
        raise TypeError("items must be a list")
    if not callable(fn):
        raise TypeError("fn must be callable")
    return sequence([fn(item) for item in items])


def flatten(maybe: "Maybe[Maybe[T]]") -> "Maybe[T]":
    """Flatten a nested Maybe into a single Maybe.

    Returns ``Nothing`` when the outer or inner value is ``Nothing``.

    >>> flatten(Maybe.some(Maybe.some(5)))
    Some(5)
    >>> flatten(Maybe.some(Maybe.nothing()))
    Nothing
    >>> flatten(Maybe.nothing())
    Nothing
    """
    if not isinstance(maybe, Maybe):
        raise TypeError("maybe must be a Maybe")
    if maybe.is_nothing():
        return Maybe.nothing()
    inner = maybe.unwrap()
    if not isinstance(inner, Maybe):
        raise TypeError("maybe must contain a Maybe")
    return inner


__all__ = [
    "E",
    "Maybe",
    "T",
    "U",
    "V",
    "and_then",
    "filter",
    "filter_map",
    "flat_map",
    "flatten",
    "is_nothing",
    "is_some",
    "map",
    "map_or",
    "map_or_else",
    "or_else",
    "partition",
    "sequence",
    "traverse",
    "unwrap_or",
    "unwrap_or_else",
    "zip_many",
    "zip_maybe",
]


def partition(maybes: list["Maybe[T]"]) -> tuple[list[T], int]:
    """Split a list of Maybe into (some_values, nothing_count).

    >>> partition([Maybe.some(1), Maybe.nothing(), Maybe.some(2)])
    ([1, 2], 1)
    >>> partition([])
    ([], 0)
    """
    if not isinstance(maybes, list):
        raise TypeError("maybes must be a list")
    values: list[T] = []
    nothing_count = 0
    for maybe in maybes:
        if not isinstance(maybe, Maybe):
            raise TypeError("maybes must contain Maybe instances")
        if maybe.is_nothing():
            nothing_count += 1
        else:
            values.append(maybe.unwrap())
    return (values, nothing_count)


def filter_map(items: list[Any], fn: Callable[[Any], "Maybe[U]"]) -> list[U]:
    """Apply *fn* to each item and collect the values of the ``Some`` results.

    Unlike :func:`traverse`, a ``Nothing`` result is skipped rather than
    short-circuiting the whole computation, so the order of the surviving
    values is preserved.

    >>> filter_map([1, 2, 3, 4], lambda x: Maybe.some(x * 10) if x % 2 == 0 else Maybe.nothing())
    [20, 40]
    >>> filter_map([], lambda x: Maybe.some(x))
    []
    """
    if not isinstance(items, list):
        raise TypeError("items must be a list")
    if not callable(fn):
        raise TypeError("fn must be callable")
    result: list[U] = []
    for item in items:
        maybe = fn(item)
        if not isinstance(maybe, Maybe):
            raise TypeError("fn must return Maybe instances")
        if maybe.is_some():
            result.append(maybe.unwrap())
    return result


def zip_many(*maybes: "Maybe[Any]") -> "Maybe[tuple[Any, ...]]":
    """Combine any number of ``Maybe`` values into a ``Maybe`` of a tuple.

    Returns ``Some`` of the tuple of unwrapped values only when every input
    is ``Some``; otherwise returns ``Nothing``. With no arguments returns
    ``Some(())``.

    >>> zip_many(Maybe.some(1), Maybe.some("x"), Maybe.some(True))
    Some((1, 'x', True))
    >>> zip_many(Maybe.some(1), Maybe.nothing())
    Nothing
    >>> zip_many()
    Some(())
    """
    for maybe in maybes:
        if not isinstance(maybe, Maybe):
            raise TypeError("arguments must be Maybe instances")
    if any(m.is_nothing() for m in maybes):
        return Maybe.nothing()
    return Maybe.some(tuple(m.unwrap() for m in maybes))


def zip_maybe(a: "Maybe[T]", b: "Maybe[U]") -> "Maybe[tuple[T, U]]":
    """Combine two ``Maybe`` values into a ``Maybe`` of a tuple.

    Returns ``Some((a, b))`` only when both inputs are ``Some``; otherwise
    returns ``Nothing``.

    >>> zip_maybe(Maybe.some(1), Maybe.some("x"))
    Some((1, 'x'))
    >>> zip_maybe(Maybe.some(1), Maybe.nothing())
    Nothing
    >>> zip_maybe(Maybe.nothing(), Maybe.some("x"))
    Nothing
    """
    if not isinstance(a, Maybe) or not isinstance(b, Maybe):
        raise TypeError("arguments must be Maybe instances")
    if a.is_nothing() or b.is_nothing():
        return Maybe.nothing()
    return Maybe.some((a.unwrap(), b.unwrap()))



def is_some(maybe: "Maybe[T]") -> bool:
    """Return ``True`` when *maybe* is a ``Some`` variant.

    >>> is_some(Maybe.some(5))
    True
    >>> is_some(Maybe.nothing())
    False
    """
    if not isinstance(maybe, Maybe):
        raise TypeError("maybe must be a Maybe")
    return maybe.is_some()


def is_nothing(maybe: "Maybe[T]") -> bool:
    """Return ``True`` when *maybe* is a ``Nothing`` variant.

    >>> is_nothing(Maybe.nothing())
    True
    >>> is_nothing(Maybe.some(5))
    False
    """
    if not isinstance(maybe, Maybe):
        raise TypeError("maybe must be a Maybe")
    return maybe.is_nothing()


def unwrap_or(maybe: "Maybe[T]", default: T) -> T:
    """Return the contained value if Some, otherwise *default*.

    >>> unwrap_or(Maybe.some(10), 0)
    10
    >>> unwrap_or(Maybe.nothing(), 0)
    0
    """
    if not isinstance(maybe, Maybe):
        raise TypeError("maybe must be a Maybe")
    return maybe.unwrap_or(default)


def unwrap_or_else(maybe: "Maybe[T]", fn: Callable[[], T]) -> T:
    """Return the contained value if Some, otherwise compute *fn*.

    >>> unwrap_or_else(Maybe.some(10), lambda: 0)
    10
    >>> unwrap_or_else(Maybe.nothing(), lambda: 5)
    5
    """
    if not isinstance(maybe, Maybe):
        raise TypeError("maybe must be a Maybe")
    return maybe.unwrap_or_else(fn)


def or_else(maybe: "Maybe[T]", other: "Maybe[T]") -> "Maybe[T]":
    """Return *maybe* if Some, otherwise *other*.

    >>> or_else(Maybe.some(1), Maybe.some(2))
    Some(1)
    >>> or_else(Maybe.nothing(), Maybe.some(2))
    Some(2)
    """
    if not isinstance(maybe, Maybe):
        raise TypeError("maybe must be a Maybe")
    return maybe.or_else(other)


def flat_map(maybe: "Maybe[T]", fn: Callable[[T], "Maybe[U]"]) -> "Maybe[U]":
    """Chain a Maybe-returning function *fn* over the contained value.

    >>> flat_map(Maybe.some(5), lambda x: Maybe.some(x + 1))
    Some(6)
    >>> flat_map(Maybe.nothing(), lambda x: Maybe.some(x))
    Nothing
    """
    if not isinstance(maybe, Maybe):
        raise TypeError("maybe must be a Maybe")
    return maybe.flat_map(fn)


def and_then(maybe: "Maybe[T]", fn: Callable[[T], "Maybe[U]"]) -> "Maybe[U]":
    """Alias for :func:`flat_map`.

    >>> and_then(Maybe.some(5), lambda x: Maybe.some(x * 2))
    Some(10)
    >>> and_then(Maybe.nothing(), lambda x: Maybe.some(x))
    Nothing
    """
    return flat_map(maybe, fn)


def map(maybe: "Maybe[T]", fn: Callable[[T], U]) -> "Maybe[U]":
    """Apply *fn* to the contained value if Some, otherwise Nothing.

    >>> map(Maybe.some(2), lambda x: x * 3)
    Some(6)
    >>> map(Maybe.nothing(), lambda x: x * 3)
    Nothing
    """
    if not isinstance(maybe, Maybe):
        raise TypeError("maybe must be a Maybe")
    return maybe.map(fn)


def filter(maybe: "Maybe[T]", predicate: Callable[[T], bool]) -> "Maybe[T]":
    """Keep the contained value if *predicate* holds, otherwise Nothing.

    >>> filter(Maybe.some(4), lambda x: x % 2 == 0)
    Some(4)
    >>> filter(Maybe.some(3), lambda x: x % 2 == 0)
    Nothing
    """
    if not isinstance(maybe, Maybe):
        raise TypeError("maybe must be a Maybe")
    return maybe.filter(predicate)


def map_or(maybe: "Maybe[T]", default: U, fn: Callable[[T], U]) -> U:
    """Apply *fn* to the contained value if Some, otherwise return *default*.

    >>> map_or(Maybe.some(2), 0, lambda x: x * 3)
    6
    >>> map_or(Maybe.nothing(), 0, lambda x: x * 3)
    0
    """
    if not isinstance(maybe, Maybe):
        raise TypeError("maybe must be a Maybe")
    return maybe.map_or(default, fn)


def map_or_else(maybe: "Maybe[T]", default_fn: Callable[[], U], fn: Callable[[T], U]) -> U:
    """Apply *fn* to the contained value if Some, otherwise call *default_fn*.

    >>> map_or_else(Maybe.some(2), lambda: 0, lambda x: x * 3)
    6
    >>> map_or_else(Maybe.nothing(), lambda: 0, lambda x: x * 3)
    0
    """
    if not isinstance(maybe, Maybe):
        raise TypeError("maybe must be a Maybe")
    return maybe.map_or_else(default_fn, fn)
