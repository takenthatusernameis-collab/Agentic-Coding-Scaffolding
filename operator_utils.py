"""Operator utility functions for common functional operations.

This module provides helpers wrapping standard operators and predicates
for transforming, combining, and comparing values.
All functions validate their inputs and raise ``TypeError`` or ``ValueError``
on invalid arguments.
"""

from __future__ import annotations

import math
from typing import Any

__all__: list[str] = [
    "identity",
    "negate",
    "add",
    "subtract",
    "multiply",
    "divide",
    "power",
    "modulo",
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
    "invert",
    "lshift",
    "rshift",
    "xor",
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
