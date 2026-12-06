"""Operator utility functions for common functional operations.

This module provides helpers wrapping standard operators and predicates
for transforming, combining, and comparing values.
All functions validate their inputs and raise ``TypeError`` or ``ValueError``
on invalid arguments.
"""

from __future__ import annotations

import math
from typing import Any, Callable

__all__: list[str] = [
    "identity",
    "negate",
    "pos",
    "absolute",
    "add",
    "subtract",
    "multiply",
    "divide",
    "floordiv",
    "power",
    "modulo",
    "iadd",
    "isub",
    "imul",
    "itruediv",
    "ifloordiv",
    "ipow",
    "imod",
    "iand",
    "ior",
    "ixor",
    "ilshift",
    "irshift",
    "imatmul",
    "iconcat",
    "clamp",
    "between",
    "eq",
    "ne",
    "lt",
    "le",
    "gt",
    "ge",
    "and_",
    "or_",
    "not_",
    "truth",
    "invert",
    "lshift",
    "rshift",
    "xor",
    "attrgetter",
    "itemgetter",
    "methodcaller",
    "contains",
    "countOf",
    "indexOf",
    "concat",
    "is_",
    "is_not",
    "length_hint",
    "getitem",
    "setitem",
    "delitem",
    "matmul",
    "index",
    "call",
]


def _validate_number(value: Any, name: str) -> None:
    """Validate that *value* is a real number (int or float, not bool) and finite."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be a number, got {type(value).__name__}")
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError(f"{name} must be finite")


def identity(value: Any) -> Any:
    """Return ``value`` unchanged."""
    return value


def negate(value: Any) -> Any:
    """Return the negation of ``value`` (``-value``).

    Args:
        value: The number to negate.

    Returns:
        The negated value.

    Raises:
        TypeError: If *value* is not a number.
        ValueError: If *value* is NaN or infinite.
    """
    _validate_number(value, "value")
    return -value


def pos(value: Any) -> Any:
    """Return ``+value`` (unary plus).

    Args:
        value: The number to apply unary plus to.

    Returns:
        The value unchanged (the unary-plus result).

    Raises:
        TypeError: If *value* is not a number.
        ValueError: If *value* is NaN or infinite.

    Examples:
        >>> pos(5)
        5
        >>> pos(-3)
        -3
        >>> pos(0.0)
        0.0
    """
    _validate_number(value, "value")
    return +value


def absolute(value: Any) -> Any:
    """Return the absolute value of ``value`` (``abs(value)``).

    Args:
        value: The number whose absolute value to compute.

    Returns:
        The non-negative magnitude of *value*.

    Raises:
        TypeError: If *value* is not a number.
        ValueError: If *value* is NaN or infinite.

    Examples:
        >>> absolute(5)
        5
        >>> absolute(-3)
        3
        >>> absolute(-2.5)
        2.5
    """
    _validate_number(value, "value")
    return abs(value)


def add(a: Any, b: Any) -> Any:
    """Return ``a + b``.

    Args:
        a: The first operand.
        b: The second operand.

    Returns:
        The sum ``a + b``.

    Raises:
        TypeError: If either operand is not a number.
        ValueError: If either operand is NaN or infinite.
    """
    _validate_number(a, "a")
    _validate_number(b, "b")
    return a + b


def subtract(a: Any, b: Any) -> Any:
    """Return ``a - b``.

    Args:
        a: The first operand.
        b: The second operand.

    Returns:
        The difference ``a - b``.

    Raises:
        TypeError: If either operand is not a number.
        ValueError: If either operand is NaN or infinite.
    """
    _validate_number(a, "a")
    _validate_number(b, "b")
    return a - b


def multiply(a: Any, b: Any) -> Any:
    """Return ``a * b``.

    Args:
        a: The first operand.
        b: The second operand.

    Returns:
        The product ``a * b``.

    Raises:
        TypeError: If either operand is not a number.
        ValueError: If either operand is NaN or infinite.
    """
    _validate_number(a, "a")
    _validate_number(b, "b")
    return a * b


def divide(a: Any, b: Any) -> Any:
    """Return ``a / b``.

    Args:
        a: The dividend.
        b: The divisor.

    Returns:
        The quotient ``a / b``.

    Raises:
        TypeError: If either operand is not a number.
        ValueError: If either operand is NaN or infinite.
        ZeroDivisionError: If *b* is zero.  # audit-ignore: ZeroDivisionError
    """
    _validate_number(a, "a")
    _validate_number(b, "b")
    return a / b


def floordiv(a: Any, b: Any) -> Any:
    """Return ``a // b`` (floor division).

    Args:
        a: The dividend.
        b: The divisor.

    Returns:
        The floor of ``a / b``.

    Raises:
        TypeError: If either operand is not a number.
        ValueError: If either operand is NaN or infinite.
        ZeroDivisionError: If *b* is zero.  # audit-ignore: ZeroDivisionError

    Examples:
        >>> floordiv(10, 3)
        3
        >>> floordiv(-10, 3)
        -4
        >>> floordiv(10.5, 3)
        3.0
    """
    _validate_number(a, "a")
    _validate_number(b, "b")
    return a // b


def power(base: Any, exponent: Any) -> Any:
    """Return ``base ** exponent``.

    Args:
        base: The base value.
        exponent: The exponent value.

    Returns:
        ``base`` raised to the power of ``exponent``.

    Raises:
        TypeError: If either operand is not a number.
        ValueError: If either operand is NaN or infinite.
    """
    _validate_number(base, "base")
    _validate_number(exponent, "exponent")
    return base**exponent


def modulo(a: Any, b: Any) -> Any:
    """Return ``a % b``.

    Args:
        a: The dividend.
        b: The divisor.

    Returns:
        The remainder ``a % b``.

    Raises:
        TypeError: If either operand is not a number.
        ValueError: If either operand is NaN or infinite.
        ZeroDivisionError: If *b* is zero.  # audit-ignore: ZeroDivisionError
    """
    _validate_number(a, "a")
    _validate_number(b, "b")
    return a % b


def iadd(a: Any, b: Any) -> Any:
    """Return ``a + b`` after updating *a* in place (``a += b``).

    Args:
        a: The left operand, updated in place.
        b: The right operand.

    Returns:
        The result of ``a += b``.

    Raises:
        TypeError: If either operand is not a number.
        ValueError: If either operand is NaN or infinite.

    Examples:
        >>> iadd(2, 3)
        5
        >>> iadd(1.5, 2.5)
        4.0
    """
    _validate_number(a, "a")
    _validate_number(b, "b")
    a += b
    return a


def isub(a: Any, b: Any) -> Any:
    """Return ``a - b`` after updating *a* in place (``a -= b``).

    Args:
        a: The left operand, updated in place.
        b: The right operand.

    Returns:
        The result of ``a -= b``.

    Raises:
        TypeError: If either operand is not a number.
        ValueError: If either operand is NaN or infinite.

    Examples:
        >>> isub(5, 2)
        3
        >>> isub(4.5, 1.5)
        3.0
    """
    _validate_number(a, "a")
    _validate_number(b, "b")
    a -= b
    return a


def imul(a: Any, b: Any) -> Any:
    """Return ``a * b`` after updating *a* in place (``a *= b``).

    Args:
        a: The left operand, updated in place.
        b: The right operand.

    Returns:
        The result of ``a *= b``.

    Raises:
        TypeError: If either operand is not a number.
        ValueError: If either operand is NaN or infinite.

    Examples:
        >>> imul(2, 3)
        6
        >>> imul(1.5, 2)
        3.0
    """
    _validate_number(a, "a")
    _validate_number(b, "b")
    a *= b
    return a


def itruediv(a: Any, b: Any) -> Any:
    """Return ``a / b`` after updating *a* in place (``a /= b``).

    Args:
        a: The left operand, updated in place.
        b: The divisor.

    Returns:
        The result of ``a /= b``.

    Raises:
        TypeError: If either operand is not a number.
        ValueError: If either operand is NaN or infinite.
        ZeroDivisionError: If *b* is zero.  # audit-ignore: ZeroDivisionError
    """
    _validate_number(a, "a")
    _validate_number(b, "b")
    a /= b
    return a


def ifloordiv(a: Any, b: Any) -> Any:
    """Return ``a // b`` after updating *a* in place (``a //= b``).

    Args:
        a: The left operand, updated in place.
        b: The divisor.

    Returns:
        The floor of ``a / b``.

    Raises:
        TypeError: If either operand is not a number.
        ValueError: If either operand is NaN or infinite.
        ZeroDivisionError: If *b* is zero.  # audit-ignore: ZeroDivisionError
    """
    _validate_number(a, "a")
    _validate_number(b, "b")
    a //= b
    return a


def ipow(a: Any, b: Any) -> Any:
    """Return ``a ** b`` after updating *a* in place (``a **= b``).

    Args:
        a: The base, updated in place.
        b: The exponent.

    Returns:
        ``a`` raised to the power of ``b``.

    Raises:
        TypeError: If either operand is not a number.
        ValueError: If either operand is NaN or infinite.

    Examples:
        >>> ipow(2, 3)
        8
        >>> ipow(4, 0.5)
        2.0
    """
    _validate_number(a, "a")
    _validate_number(b, "b")
    a **= b
    return a


def imod(a: Any, b: Any) -> Any:
    """Return ``a % b`` after updating *a* in place (``a %= b``).

    Args:
        a: The left operand, updated in place.
        b: The divisor.

    Returns:
        The remainder ``a % b``.

    Raises:
        TypeError: If either operand is not a number.
        ValueError: If either operand is NaN or infinite.
        ZeroDivisionError: If *b* is zero.  # audit-ignore: ZeroDivisionError
    """
    _validate_number(a, "a")
    _validate_number(b, "b")
    a %= b
    return a


def iand(a: Any, b: Any) -> Any:
    """Return ``a & b`` after updating *a* in place (``a &= b``).

    Args:
        a: The left integer operand, updated in place.
        b: The right integer operand.

    Returns:
        The result of ``a &= b``.

    Raises:
        TypeError: If either operand is not an integer.

    Examples:
        >>> iand(6, 3)
        2
        >>> iand(0xFF, 0x0F)
        15
    """
    _validate_integral(a, "a")
    _validate_integral(b, "b")
    a &= b
    return a


def ior(a: Any, b: Any) -> Any:
    """Return ``a | b`` after updating *a* in place (``a |= b``).

    Args:
        a: The left integer operand, updated in place.
        b: The right integer operand.

    Returns:
        The result of ``a |= b``.

    Raises:
        TypeError: If either operand is not an integer.

    Examples:
        >>> ior(6, 3)
        7
        >>> ior(0xF0, 0x0F)
        255
    """
    _validate_integral(a, "a")
    _validate_integral(b, "b")
    a |= b
    return a


def ixor(a: Any, b: Any) -> Any:
    """Return ``a ^ b`` after updating *a* in place (``a ^= b``).

    Args:
        a: The left integer operand, updated in place.
        b: The right integer operand.

    Returns:
        The result of ``a ^= b``.

    Raises:
        TypeError: If either operand is not an integer.

    Examples:
        >>> ixor(6, 3)
        5
        >>> ixor(0xFF, 0x0F)
        240
    """
    _validate_integral(a, "a")
    _validate_integral(b, "b")
    a ^= b
    return a


def ilshift(a: Any, b: Any) -> Any:
    """Return ``a << b`` after updating *a* in place (``a <<= b``).

    Args:
        a: The integer to shift, updated in place.
        b: The number of bits to shift (must be non-negative).

    Returns:
        The result of left-shifting a by b bits.

    Raises:
        TypeError: If a or b is not an integer.
        ValueError: If b is negative.

    Examples:
        >>> ilshift(1, 1)
        2
        >>> ilshift(3, 2)
        12
    """
    _validate_integral(a, "a")
    _validate_integral(b, "b")
    if b < 0:
        raise ValueError("shift count must be non-negative")
    a <<= b
    return a


def irshift(a: Any, b: Any) -> Any:
    """Return ``a >> b`` after updating *a* in place (``a >>= b``).

    Args:
        a: The integer to shift, updated in place.
        b: The number of bits to shift (must be non-negative).

    Returns:
        The result of right-shifting a by b bits.

    Raises:
        TypeError: If a or b is not an integer.
        ValueError: If b is negative.

    Examples:
        >>> irshift(4, 1)
        2
        >>> irshift(12, 2)
        3
    """
    _validate_integral(a, "a")
    _validate_integral(b, "b")
    if b < 0:
        raise ValueError("shift count must be non-negative")
    a >>= b
    return a


def imatmul(a: Any, b: Any) -> Any:
    """Return ``a @ b`` after updating *a* in place (``a @= b``).

    Args:
        a: The left operand, updated in place.
        b: The right operand.

    Returns:
        The result of ``a @= b``.

    Raises:
        TypeError: If *a* and *b* do not support matrix multiplication.

    Examples:
        >>> class M:
        ...     def __init__(self, v):
        ...         self.v = v
        ...     def __imatmul__(self, other):
        ...         return M(self.v * other.v)
        >>> imatmul(M(3), M(4)).v
        12
    """
    try:
        a @= b
    except TypeError as exc:
        raise TypeError(
            f"operands of type {type(a).__name__} and {type(b).__name__} "
            "do not support matrix multiplication"
        ) from exc
    return a


def iconcat(a: Any, b: Any) -> Any:
    """Return ``a + b`` after updating *a* in place (``a += b``) for sequences.

    Args:
        a: The left operand, updated in place.
        b: The right operand.

    Returns:
        The result of ``a += b``.

    Raises:
        TypeError: If *a* and *b* cannot be concatenated.

    Examples:
        >>> iconcat([1, 2], [3, 4])
        [1, 2, 3, 4]
        >>> iconcat("ab", "cd")
        'abcd'
    """
    try:
        a += b
    except TypeError as exc:
        raise TypeError(
            f"operands of type {type(a).__name__} and {type(b).__name__} cannot be concatenated"
        ) from exc
    return a


def clamp(value: Any, low: Any, high: Any) -> Any:
    """Clamp ``value`` to the inclusive range ``[low, high]``.

    Args:
        value: The value to clamp.
        low: The lower bound of the range.
        high: The upper bound of the range.

    Returns:
        *value* constrained to [low, high].

    Raises:
        TypeError: If any argument is not a number.
        ValueError: If any argument is NaN or infinite, or if *low* exceeds *high*.
    """
    for arg, name in ((value, "value"), (low, "low"), (high, "high")):
        _validate_number(arg, name)
    if low > high:
        raise ValueError("low must not exceed high")
    if value < low:
        return low
    if value > high:
        return high
    return value


def between(value: Any, low: Any, high: Any, *, inclusive: bool = True) -> bool:
    """Return whether ``value`` lies between ``low`` and ``high``.

    Args:
        value: The value to test.
        low: The lower bound.
        high: The upper bound.
        inclusive: If True (default), bounds are inclusive.

    Returns:
        True if value is between low and high.

    Raises:
        TypeError: If any argument is not a number.
        ValueError: If any argument is NaN or infinite, or if low > high.
    """
    _validate_number(value, "value")
    _validate_number(low, "low")
    _validate_number(high, "high")
    if low > high:
        raise ValueError("low must not exceed high")
    if inclusive:
        return bool(low <= value <= high)
    return bool(low < value < high)


def _validate_comparable(value: Any, name: str) -> None:
    """Validate that *value* is comparable (supports rich comparison)."""
    try:
        value < value  # type: ignore[comparison-overlap]
    except TypeError:
        raise TypeError(f"{name} must be comparable, got {type(value).__name__}")


def _validate_integral(value: Any, name: str) -> None:
    """Validate that *value* is an int (not bool)."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be an integer, got {type(value).__name__}")


def eq(a: Any, b: Any) -> bool:
    """Return ``a == b``.

    Args:
        a: The first operand.
        b: The second operand.

    Returns:
        True if a equals b, False otherwise.

    Raises:
        TypeError: If operands are not comparable.

    Examples:
        >>> eq(5, 5)
        True
        >>> eq(5, 3)
        False
        >>> eq("a", "a")
        True
    """
    _validate_comparable(a, "a")
    _validate_comparable(b, "b")
    return bool(a == b)


def ne(a: Any, b: Any) -> bool:
    """Return ``a != b``.

    Args:
        a: The first operand.
        b: The second operand.

    Returns:
        True if a does not equal b, False otherwise.

    Raises:
        TypeError: If operands are not comparable.

    Examples:
        >>> ne(5, 3)
        True
        >>> ne(5, 5)
        False
        >>> ne("a", "b")
        True
    """
    _validate_comparable(a, "a")
    _validate_comparable(b, "b")
    return bool(a != b)


def lt(a: Any, b: Any) -> bool:
    """Return ``a < b``.

    Args:
        a: The first operand.
        b: The second operand.

    Returns:
        True if a is less than b, False otherwise.

    Raises:
        TypeError: If operands are not comparable.

    Examples:
        >>> lt(3, 5)
        True
        >>> lt(5, 3)
        False
        >>> lt("a", "b")
        True
    """
    _validate_comparable(a, "a")
    _validate_comparable(b, "b")
    return bool(a < b)


def le(a: Any, b: Any) -> bool:
    """Return ``a <= b``.

    Args:
        a: The first operand.
        b: The second operand.

    Returns:
        True if a is less than or equal to b, False otherwise.

    Raises:
        TypeError: If operands are not comparable.

    Examples:
        >>> le(3, 5)
        True
        >>> le(5, 5)
        True
        >>> le("a", "b")
        True
    """
    _validate_comparable(a, "a")
    _validate_comparable(b, "b")
    return bool(a <= b)


def gt(a: Any, b: Any) -> bool:
    """Return ``a > b``.

    Args:
        a: The first operand.
        b: The second operand.

    Returns:
        True if a is greater than b, False otherwise.

    Raises:
        TypeError: If operands are not comparable.

    Examples:
        >>> gt(5, 3)
        True
        >>> gt(3, 5)
        False
        >>> gt("b", "a")
        True
    """
    _validate_comparable(a, "a")
    _validate_comparable(b, "b")
    return bool(a > b)


def ge(a: Any, b: Any) -> bool:
    """Return ``a >= b``.

    Args:
        a: The first operand.
        b: The second operand.

    Returns:
        True if a is greater than or equal to b, False otherwise.

    Raises:
        TypeError: If operands are not comparable.

    Examples:
        >>> ge(5, 3)
        True
        >>> ge(5, 5)
        True
        >>> ge("b", "a")
        True
    """
    _validate_comparable(a, "a")
    _validate_comparable(b, "b")
    return bool(a >= b)


def and_(a: Any, b: Any) -> Any:
    """Return ``a and b`` (logical AND).

    Args:
        a: The first operand.
        b: The second operand.

    Returns:
        The logical AND of a and b.

    Examples:
        >>> and_(True, True)
        True
        >>> and_(True, False)
        False
        >>> and_(1, 2)
        2
    """
    return a and b


def or_(a: Any, b: Any) -> Any:
    """Return ``a or b`` (logical OR).

    Args:
        a: The first operand.
        b: The second operand.

    Returns:
        The logical OR of a and b.

    Examples:
        >>> or_(True, True)
        True
        >>> or_(True, False)
        True
        >>> or_(0, 2)
        2
    """
    return a or b


def not_(value: Any) -> bool:
    """Return ``not value`` (logical NOT).

    Args:
        value: The operand.

    Returns:
        The logical NOT of value.

    Examples:
        >>> not_(False)
        True
        >>> not_(True)
        False
        >>> not_(0)
        True
    """
    return not value


def truth(value: Any) -> bool:
    """Return the truth value of ``value`` (``bool(value)``).

    Args:
        value: The object whose truth value to test.

    Returns:
        True if *value* is truthy, False otherwise.

    Examples:
        >>> truth(1)
        True
        >>> truth(0)
        False
        >>> truth([])
        False
        >>> truth("hello")
        True
    """
    return bool(value)


def invert(value: Any) -> Any:
    """Return ``~value`` (bitwise NOT/invert).

    Args:
        value: An integer value.

    Returns:
        The bitwise inversion of value.

    Raises:
        TypeError: If value is not an integer.

    Examples:
        >>> invert(0)
        -1
        >>> invert(1)
        -2
        >>> invert(-1)
        0
    """
    _validate_integral(value, "value")
    return ~value


def lshift(a: Any, b: Any) -> Any:
    """Return ``a << b`` (left shift).

    Args:
        a: The integer to shift.
        b: The number of bits to shift (must be non-negative).

    Returns:
        The result of left-shifting a by b bits.

    Raises:
        TypeError: If a or b is not an integer.
        ValueError: If b is negative.

    Examples:
        >>> lshift(1, 1)
        2
        >>> lshift(3, 2)
        12
        >>> lshift(1, 0)
        1
    """
    _validate_integral(a, "a")
    _validate_integral(b, "b")
    if b < 0:
        raise ValueError("shift count must be non-negative")
    return a << b


def rshift(a: Any, b: Any) -> Any:
    """Return ``a >> b`` (right shift).

    Args:
        a: The integer to shift.
        b: The number of bits to shift (must be non-negative).

    Returns:
        The result of right-shifting a by b bits.

    Raises:
        TypeError: If a or b is not an integer.
        ValueError: If b is negative.

    Examples:
        >>> rshift(4, 1)
        2
        >>> rshift(12, 2)
        3
        >>> rshift(1, 0)
        1
    """
    _validate_integral(a, "a")
    _validate_integral(b, "b")
    if b < 0:
        raise ValueError("shift count must be non-negative")
    return a >> b


def xor(a: Any, b: Any) -> Any:
    """Return ``a ^ b`` (bitwise XOR).

    Args:
        a: The first integer operand.
        b: The second integer operand.

    Returns:
        The bitwise XOR of a and b.

    Raises:
        TypeError: If either operand is not an integer.

    Examples:
        >>> xor(1, 2)
        3
        >>> xor(5, 3)
        6
        >>> xor(0, 0)
        0
    """
    _validate_integral(a, "a")
    _validate_integral(b, "b")
    return a ^ b


def attrgetter(*attrs: str) -> Callable[[Any], Any]:
    """Return a callable that fetches the given attribute(s) from its operand.

    Args:
        *attrs: One or more attribute names to retrieve.

    Returns:
        A function that extracts the attribute(s) from an object. When a single
        attribute is given, the value is returned directly; when multiple are
        given, a tuple of values is returned.

    Raises:
        TypeError: If any attribute name is not a string.

    Examples:
        >>> class Point:
        ...     def __init__(self, x, y):
        ...         self.x = x
        ...         self.y = y
        >>> getter = attrgetter("x")
        >>> getter(Point(1, 2))
        1
        >>> getter = attrgetter("x", "y")
        >>> getter(Point(1, 2))
        (1, 2)
    """
    for attr in attrs:
        if not isinstance(attr, str):
            raise TypeError(f"attribute names must be strings, got {type(attr).__name__}")
    if len(attrs) == 1:
        attr = attrs[0]
        def _single_attr_getter(obj: Any) -> Any:
            return getattr(obj, attr)
        return _single_attr_getter
    def _multi_attr_getter(obj: Any) -> tuple:
        return tuple(getattr(obj, attr) for attr in attrs)
    return _multi_attr_getter


def itemgetter(*items: Any) -> Callable[[Any], Any]:
    """Return a callable that fetches the given item(s) from its operand.

    Args:
        *items: One or more indices, keys, or slices to retrieve.

    Returns:
        A function that extracts the item(s) from a sequence or mapping. When a
        single item is given, the value is returned directly; when multiple are
        given, a tuple of values is returned.

    Examples:
        >>> getter = itemgetter(1)
        >>> getter([10, 20, 30])
        20
        >>> getter = itemgetter(1, 3)
        >>> getter([10, 20, 30, 40])
        (20, 40)
        >>> getter = itemgetter("name")
        >>> getter({"name": "Alice", "age": 30})
        'Alice'
    """
    if len(items) == 1:
        item = items[0]
        def _single_item_getter(obj: Any) -> Any:
            return obj[item]
        return _single_item_getter
    def _multi_item_getter(obj: Any) -> tuple:
        return tuple(obj[item] for item in items)
    return _multi_item_getter


def methodcaller(name: str, *args: Any, **kwargs: Any) -> Callable[[Any], Any]:
    """Return a callable that calls the named method on its operand.

    Args:
        name: The name of the method to call.
        *args: Positional arguments to pass to the method.
        **kwargs: Keyword arguments to pass to the method.

    Returns:
        A function that calls ``obj.name(*args, **kwargs)``.

    Raises:
        TypeError: If *name* is not a string.

    Examples:
        >>> caller = methodcaller("upper")
        >>> caller("hello")
        'HELLO'
        >>> caller = methodcaller("split", ",")
        >>> caller("a,b,c")
        ['a', 'b', 'c']
    """
    if not isinstance(name, str):
        raise TypeError(f"method name must be a string, got {type(name).__name__}")
    def caller(obj: Any) -> Any:
        return getattr(obj, name)(*args, **kwargs)
    return caller


def contains(container: Any, member: Any) -> bool:
    """Return whether *member* is in *container* (``member in container``).

    Args:
        container: The container to search.
        member: The member to look for.

    Returns:
        True if *member* is in *container*, False otherwise.

    Raises:
        TypeError: If *container* does not support membership tests.

    Examples:
        >>> contains([1, 2, 3], 2)
        True
        >>> contains([1, 2, 3], 5)
        False
        >>> contains("banana", "a")
        True
    """
    try:
        return member in container
    except TypeError as exc:
        raise TypeError(
            f"container of type {type(container).__name__} does not support membership tests"
        ) from exc


def countOf(container: Any, member: Any) -> int:
    """Return the number of times *member* appears in *container*.

    Args:
        container: The container to search.
        member: The member to count.

    Returns:
        The number of occurrences of *member* in *container*.

    Raises:
        TypeError: If *container* does not support counting.

    Examples:
        >>> countOf([1, 2, 2, 3], 2)
        2
        >>> countOf("banana", "a")
        3
        >>> countOf((1, 2, 3), 4)
        0
    """
    try:
        return int(container.count(member))
    except AttributeError as exc:
        raise TypeError(
            f"container of type {type(container).__name__} does not support counting"
        ) from exc


def indexOf(container: Any, member: Any) -> int:
    """Return the index of the first occurrence of *member* in *container*.

    Args:
        container: The container to search.
        member: The member to locate.

    Returns:
        The index of the first occurrence of *member* in *container*.

        Raises:
            TypeError: If *container* does not support indexing.
            ValueError: If *member* is not present in *container*.  # audit-ignore: ValueError

    Examples:
        >>> indexOf([1, 2, 3, 2], 2)
        1
        >>> indexOf("banana", "a")
        1
        >>> indexOf((1, 2, 3), 3)
        2
    """
    try:
        return int(container.index(member))
    except AttributeError as exc:
        raise TypeError(
            f"container of type {type(container).__name__} does not support indexing"
        ) from exc


def concat(a: Any, b: Any) -> Any:
    """Return ``a + b`` (concatenation) for sequences.

    Args:
        a: The left operand.
        b: The right operand.

    Returns:
        The concatenation of *a* and *b*.

    Raises:
        TypeError: If *a* and *b* cannot be concatenated.

    Examples:
        >>> concat([1, 2], [3, 4])
        [1, 2, 3, 4]
        >>> concat("ab", "cd")
        'abcd'
    """
    try:
        return a + b
    except TypeError as exc:
        raise TypeError(
            f"operands of type {type(a).__name__} and {type(b).__name__} cannot be concatenated"
        ) from exc


def is_(a: Any, b: Any) -> bool:
    """Return ``True`` if *a* and *b* are the same object.

    Args:
        a: The first object.
        b: The second object.

    Returns:
        True if *a* is *b*, False otherwise.

    Examples:
        >>> is_(None, None)
        True
        >>> x = [1, 2]
        >>> is_(x, x)
        True
        >>> is_([1, 2], [1, 2])
        False
    """
    return a is b


def is_not(a: Any, b: Any) -> bool:
    """Return ``True`` if *a* and *b* are not the same object.

    Args:
        a: The first object.
        b: The second object.

    Returns:
        True if *a* is not *b*, False otherwise.

    Examples:
        >>> is_not(None, 0)
        True
        >>> x = [1, 2]
        >>> is_not(x, x)
        False
    """
    return a is not b


def length_hint(obj: Any, default: int = 0) -> int:
    """Return an estimated length for *obj*, or *default* if unknown.

    Args:
        obj: The object to inspect.
        default: The value to return when no hint is available.

    Returns:
        The estimated length of *obj*.

    Examples:
        >>> length_hint([1, 2, 3])
        3
        >>> length_hint("abc")
        3
    """
    import operator as _operator

    return int(_operator.length_hint(obj, default))


def getitem(obj: Any, key: Any) -> Any:
    """Return ``obj[key]``.

    Args:
        obj: The object to index.
        key: The key or index to retrieve.

    Returns:
        The value stored at *key* in *obj*.

    Raises:
        TypeError: If *obj* does not support indexing.
        KeyError: If *key* is not present.  # audit-ignore: KeyError
        IndexError: If *key* is out of range.  # audit-ignore: IndexError

    Examples:
        >>> getitem([10, 20, 30], 1)
        20
        >>> getitem({"a": 1}, "a")
        1
    """
    try:
        return obj[key]
    except TypeError as exc:
        raise TypeError(
            f"object of type {type(obj).__name__} does not support indexing"
        ) from exc


def setitem(obj: Any, key: Any, value: Any) -> None:
    """Set ``obj[key] = value``.

    Args:
        obj: The object to index.
        key: The key or index to set.
        value: The value to store.

    Returns:
        ``None``.

    Raises:
        TypeError: If *obj* does not support item assignment.
        KeyError: If *key* is not present.  # audit-ignore: KeyError
        IndexError: If *key* is out of range.  # audit-ignore: IndexError

    Examples:
        >>> d = {"a": 1}
        >>> setitem(d, "a", 2)
        >>> d
        {'a': 2}
        >>> lst = [1, 2, 3]
        >>> setitem(lst, 1, 9)
        >>> lst
        [1, 9, 3]
    """
    try:
        obj[key] = value
    except TypeError as exc:
        raise TypeError(
            f"object of type {type(obj).__name__} does not support item assignment"
        ) from exc


def delitem(obj: Any, key: Any) -> None:
    """Delete ``obj[key]``.

    Args:
        obj: The object to index.
        key: The key or index to delete.

    Returns:
        ``None``.

    Raises:
        TypeError: If *obj* does not support item deletion.
        KeyError: If *key* is not present.  # audit-ignore: KeyError
        IndexError: If *key* is out of range.  # audit-ignore: IndexError

    Examples:
        >>> d = {"a": 1, "b": 2}
        >>> delitem(d, "a")
        >>> d
        {'b': 2}
        >>> lst = [1, 2, 3]
        >>> delitem(lst, 1)
        >>> lst
        [1, 3]
    """
    try:
        del obj[key]
    except TypeError as exc:
        raise TypeError(
            f"object of type {type(obj).__name__} does not support item deletion"
        ) from exc


def matmul(a: Any, b: Any) -> Any:
    """Return ``a @ b`` (matrix multiplication).

    Args:
        a: The left operand.
        b: The right operand.

    Returns:
        The matrix product ``a @ b``.

    Raises:
        TypeError: If *a* and *b* do not support matrix multiplication.

    Examples:
        >>> class M:
        ...     def __init__(self, v):
        ...         self.v = v
        ...     def __matmul__(self, other):
        ...         return M(self.v * other.v)
        >>> matmul(M(3), M(4)).v
        12
    """
    try:
        return a @ b
    except TypeError as exc:
        raise TypeError(
            f"operands of type {type(a).__name__} and {type(b).__name__} "
            "do not support matrix multiplication"
        ) from exc


def index(obj: Any) -> int:
    """Return the integer value of *obj* (``operator.index(obj)``).

    Args:
        obj: An object supporting ``__index__`` (an integer-like value).

    Returns:
        The integer represented by *obj*.

    Raises:
        TypeError: If *obj* does not support integer conversion.

    Examples:
        >>> index(5)
        5
        >>> index(True)
        1
    """
    import operator as _operator

    try:
        return int(_operator.index(obj))
    except TypeError as exc:
        raise TypeError(
            f"object of type {type(obj).__name__} does not support integer conversion"
        ) from exc


def call(obj: Any, *args: Any, **kwargs: Any) -> Any:
    """Call *obj* with the given arguments (``operator.call``).

    Args:
        obj: The callable to invoke.
        *args: Positional arguments to pass to *obj*.
        **kwargs: Keyword arguments to pass to *obj*.

    Returns:
        The result of ``obj(*args, **kwargs)``.

    Raises:
        TypeError: If *obj* is not callable.

    Examples:
        >>> call(pow, 2, 3)
        8
        >>> call(sorted, [3, 1, 2])
        [1, 2, 3]
        >>> call(dict, a=1, b=2)
        {'a': 1, 'b': 2}
    """
    if not callable(obj):
        raise TypeError(f"object of type {type(obj).__name__} is not callable")
    import operator as _operator

    return _operator.call(obj, *args, **kwargs)
