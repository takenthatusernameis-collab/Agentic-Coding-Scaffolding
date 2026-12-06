"""Either/Result type utilities for functional programming patterns."""

from typing import Any, Callable, Generic, Optional, TypeVar, cast

L = TypeVar("L")
R = TypeVar("R")
T = TypeVar("T")
U = TypeVar("U")
E = TypeVar("E")


class Either(Generic[L, R]):
    """Represents a value of one of two possible types (Left or Right)."""

    __slots__ = ("_value", "_is_right")

    def __init__(self, value: Any, is_right: bool = True) -> None:
        """Initialize an Either instance."""
        self._is_right = bool(is_right)
        self._value = value

    @classmethod
    def right(cls, value: R) -> "Either[Any, R]":
        """Create a Right variant (success/value case)."""
        return cls(value, is_right=True)

    @classmethod
    def left(cls, value: L) -> "Either[L, Any]":
        """Create a Left variant (error/failure case)."""
        return cls(value, is_right=False)

    @staticmethod
    def ok(value: R) -> "Either[Any, R]":
        """Alias for right."""
        return Either.right(value)

    @staticmethod
    def err(value: L) -> "Either[L, Any]":
        """Alias for left."""
        return Either.left(value)

    @staticmethod
    def from_optional(value: Optional[R], left_value: L) -> "Either[L, R]":
        """Create Either from optional value."""
        if value is None:
            return Either.left(left_value)
        return Either.right(value)

    def is_right(self) -> bool:
        """Check if this is a Right variant."""
        return self._is_right

    def is_left(self) -> bool:
        """Check if this is a Left variant."""
        return not self._is_right

    def is_ok(self) -> bool:
        """Alias for is_right."""
        return self.is_right()

    def is_err(self) -> bool:
        """Alias for is_left."""
        return self.is_left()

    def unwrap(self) -> R:
        """Get the right value, raising an error if Left."""
        if not self._is_right:
            raise ValueError(f"Called unwrap on Left: {self._value!r}")
        return cast(R, self._value)

    def unwrap_left(self) -> L:
        """Get the left value, raising an error if Right."""
        if self._is_right:
            raise ValueError(f"Called unwrap_left on Right: {self._value!r}")
        return cast(L, self._value)

    def unwrap_or(self, default: R) -> R:
        """Get the right value or return a default if Left."""
        if self._is_right:
            return cast(R, self._value)
        return default

    def unwrap_or_else(self, fn: Callable[[L], R]) -> R:
        """Get the right value or compute from left if Left."""
        if self._is_right:
            return cast(R, self._value)
        return fn(self._value)

    def map(self, fn: Callable[[R], U]) -> "Either[L, U]":
        """Apply a function if Right, otherwise return Left unchanged."""
        if not self._is_right:
            return Either(self._value, is_right=False)
        try:
            result = fn(self._value)
            return Either.right(result)
        except Exception as e:
            return Either.left(cast(L, e))

    def map_left(self, fn: Callable[[L], T]) -> "Either[T, R]":
        """Apply a function if Left, otherwise return Right unchanged.

        If *fn* raises an exception, it is caught and returned as a Left
        value to keep the operation safe.
        """
        if self._is_right:
            return Either(self._value, is_right=True)
        try:
            result = fn(self._value)
            return Either.left(result)
        except Exception as e:
            return Either.left(cast(T, e))

    def flat_map(self, fn: Callable[[R], "Either[L, U]"]) -> "Either[L, U]":
        """Apply a function returning Either if Right, otherwise return Left."""
        if not self._is_right:
            return Either(self._value, is_right=False)
        try:
            result = fn(self._value)
            if isinstance(result, Either):
                return result
            return Either.right(result)
        except Exception as e:
            return Either.left(cast(L, e))

    def and_then(self, fn: Callable[[R], "Either[L, U]"]) -> "Either[L, U]":
        """Alias for flat_map."""
        return self.flat_map(fn)

    def filter(self, predicate: Callable[[R], bool]) -> "Either[L, R]":
        """Keep the Right value if it matches the predicate, otherwise turn it into a Left.

        A Left is returned unchanged, and an exception raised by the predicate is
        captured into a Left so the operation stays safe.
        """
        if not self._is_right:
            return Either(self._value, is_right=False)
        try:
            if predicate(self._value):
                return self
            return Either(self._value, is_right=False)
        except Exception as e:
            return Either(cast(L, e), is_right=False)

    def or_else(self, other: "Either[L, R]") -> "Either[L, R]":
        """Return self if Right, otherwise other."""
        if self._is_right:
            return self
        return other

    def fold(self, left_fn: Callable[[L], T], right_fn: Callable[[R], T]) -> T:
        """Apply one of two functions depending on variant."""
        if self._is_right:
            return right_fn(self._value)
        return left_fn(self._value)

    def swap(self) -> "Either[R, L]":
        """Swap Left and Right."""
        return Either(self._value, is_right=not self._is_right)

    def __repr__(self) -> str:
        """String representation."""
        if self._is_right:
            return f"Right({self._value!r})"
        return f"Left({self._value!r})"

    def __bool__(self) -> bool:
        """Boolean conversion - Right is truthy."""
        return self._is_right

    def __eq__(self, other: object) -> bool:
        """Equality comparison."""
        if not isinstance(other, Either):
            return NotImplemented
        if self._is_right != other._is_right:
            return False
        return cast(bool, self._value == other._value)




def sequence(eithers: list["Either[L, R]"]) -> "Either[L, list[R]]":
    """Convert a list of Either into an Either of a list.

    Returns ``Right`` containing the unwrapped values when every input is
    ``Right``; otherwise returns the first ``Left`` encountered.

    >>> sequence([Either.right(1), Either.right(2), Either.right(3)])
    Right([1, 2, 3])
    >>> sequence([Either.right(1), Either.left("err"), Either.right(3)])
    Left('err')
    >>> sequence([])
    Right([])
    """
    if not isinstance(eithers, list):
        raise TypeError("eithers must be a list")
    values: list[R] = []
    for either in eithers:
        if not isinstance(either, Either):
            raise TypeError("eithers must contain Either instances")
        if either.is_left():
            return Either.left(either._value)
        values.append(either._value)
    return Either.right(values)


def traverse(items: list[Any], fn: Callable[[Any], "Either[L, R]"]) -> "Either[L, list[R]]":
    """Apply *fn* to each item, collecting results into an Either of a list.

    Returns the first ``Left`` if any application yields ``Left``.

    >>> traverse([1, 2, 3], lambda x: Either.right(x * 2))
    Right([2, 4, 6])
    >>> traverse([1, 2, 3], lambda x: Either.left("bad") if x == 2 else Either.right(x))
    Left('bad')
    """
    if not isinstance(items, list):
        raise TypeError("items must be a list")
    if not callable(fn):
        raise TypeError("fn must be callable")
    return sequence([fn(item) for item in items])

__all__ = [
    "E",
    "Either",
    "L",
    "R",
    "T",
    "U",
    "and_then",
    "filter",
    "flat_map",
    "fold",
    "map",
    "map_left",
    "or_else",
    "partition",
    "sequence",
    "swap",
    "traverse",
    "unwrap_or",
    "unwrap_or_else",
    "is_right",
    "is_left",
]


def partition(eithers: list["Either[L, R]"]) -> tuple[list[L], list[R]]:
    """Split a list of Either into a pair of (lefts, rights).

    >>> partition([Either.right(1), Either.left("e"), Either.right(2)])
    (['e'], [1, 2])
    >>> partition([])
    ([], [])
    """
    if not isinstance(eithers, list):
        raise TypeError("eithers must be a list")
    lefts: list[L] = []
    rights: list[R] = []
    for either in eithers:
        if not isinstance(either, Either):
            raise TypeError("eithers must contain Either instances")
        if either.is_left():
            lefts.append(either._value)
        else:
            rights.append(either._value)
    return (lefts, rights)


def is_right(either: "Either[L, R]") -> bool:
    """Return ``True`` when *either* is a ``Right`` variant.

    >>> is_right(Either.right(5))
    True
    >>> is_right(Either.left("e"))
    False
    """
    if not isinstance(either, Either):
        raise TypeError("either must be an Either")
    return either.is_right()


def is_left(either: "Either[L, R]") -> bool:
    """Return ``True`` when *either* is a ``Left`` variant.

    >>> is_left(Either.left("e"))
    True
    >>> is_left(Either.right(5))
    False
    """
    if not isinstance(either, Either):
        raise TypeError("either must be an Either")
    return either.is_left()


def map(either: "Either[L, R]", fn: Callable[[R], U]) -> "Either[L, U]":
    """Apply *fn* to the contained value if Right, otherwise return Left unchanged.

    >>> map(Either.right(5), lambda x: x * 2)
    Right(10)
    >>> map(Either.left("err"), lambda x: x * 2)
    Left('err')
    """
    if not isinstance(either, Either):
        raise TypeError("either must be an Either")
    return either.map(fn)


def map_left(either: "Either[L, R]", fn: Callable[[L], T]) -> "Either[T, R]":
    """Apply *fn* to the left value if Left, otherwise return Right unchanged.

    >>> map_left(Either.left("err"), lambda e: e.upper())
    Left('ERR')
    >>> map_left(Either.right(5), lambda e: e.upper())
    Right(5)
    """
    if not isinstance(either, Either):
        raise TypeError("either must be an Either")
    return either.map_left(fn)


def flat_map(either: "Either[L, R]", fn: Callable[[R], "Either[L, U]"]) -> "Either[L, U]":
    """Apply an Either-returning function if Right, otherwise return Left unchanged.

    >>> flat_map(Either.right(5), lambda x: Either.right(x + 1))
    Right(6)
    >>> flat_map(Either.left("err"), lambda x: Either.right(x))
    Left('err')
    """
    if not isinstance(either, Either):
        raise TypeError("either must be an Either")
    return either.flat_map(fn)


def and_then(either: "Either[L, R]", fn: Callable[[R], "Either[L, U]"]) -> "Either[L, U]":
    """Alias for :func:`flat_map`.

    >>> and_then(Either.right(5), lambda x: Either.right(x + 1))
    Right(6)
    >>> and_then(Either.left("err"), lambda x: Either.right(x))
    Left('err')
    """
    return flat_map(either, fn)


def or_else(either: "Either[L, R]", other: "Either[L, R]") -> "Either[L, R]":
    """Return *either* if Right, otherwise *other*.

    >>> or_else(Either.right(1), Either.right(2)).unwrap()
    1
    >>> or_else(Either.left("a"), Either.right(2)).unwrap()
    2
    """
    if not isinstance(either, Either):
        raise TypeError("either must be an Either")
    return either.or_else(other)


def fold(either: "Either[L, R]", left_fn: Callable[[L], T], right_fn: Callable[[R], T]) -> T:
    """Apply one of two functions depending on variant.

    >>> fold(Either.right(5), lambda e: -1, lambda x: x * 2)
    10
    >>> fold(Either.left("err"), lambda e: len(e), lambda x: x)
    3
    """
    if not isinstance(either, Either):
        raise TypeError("either must be an Either")
    return either.fold(left_fn, right_fn)


def swap(either: "Either[L, R]") -> "Either[R, L]":
    """Swap Left and Right.

    >>> swap(Either.right(5)).unwrap_left()
    5
    >>> swap(Either.left("err")).unwrap()
    'err'
    """
    if not isinstance(either, Either):
        raise TypeError("either must be an Either")
    return either.swap()


def unwrap_or(either: "Either[L, R]", default: R) -> R:
    """Return the contained value if Right, otherwise *default*.

    >>> unwrap_or(Either.right(10), 0)
    10
    >>> unwrap_or(Either.left("err"), 0)
    0
    """
    if not isinstance(either, Either):
        raise TypeError("either must be an Either")
    return either.unwrap_or(default)


def unwrap_or_else(either: "Either[L, R]", fn: Callable[[L], R]) -> R:
    """Return the contained value if Right, otherwise compute from the Left via *fn*.

    >>> unwrap_or_else(Either.right(10), lambda e: 0)
    10
    >>> unwrap_or_else(Either.left("err"), lambda e: len(e))
    3
    """
    if not isinstance(either, Either):
        raise TypeError("either must be an Either")
    return either.unwrap_or_else(fn)


def filter(either: "Either[L, R]", predicate: Callable[[R], bool]) -> "Either[L, R]":
    """Keep the Right value if it matches the predicate, otherwise turn it into a Left.

    >>> filter(Either.right(10), lambda x: x > 5)
    Right(10)
    >>> filter(Either.right(3), lambda x: x > 5)
    Left(3)
    >>> filter(Either.left("err"), lambda x: x > 5)
    Left('err')
    """
    if not isinstance(either, Either):
        raise TypeError("either must be an Either")
    return either.filter(predicate)
