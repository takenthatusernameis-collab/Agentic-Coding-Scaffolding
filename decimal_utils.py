"""Decimal arithmetic utilities for precise decimal number operations.

This module provides helpers for performing arithmetic on ``decimal.Decimal``
values with explicit precision and rounding control, avoiding the binary
floating-point pitfalls of ``float`` arithmetic.
All functions validate their inputs and raise ``TypeError`` or ``ValueError``
on invalid arguments.
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from typing import Any, Union

__all__: list[str] = [
    "to_decimal",
    "add",
    "subtract",
    "multiply",
    "divide",
    "power",
    "quantize",
    "compare",
    "abs_value",
    "negate",
    "is_positive",
    "is_negative",
    "is_zero",
    "sqrt",
    "ln",
    "log10",
    "exp",
    "to_integral_value",
    "to_integral_exact",
    "is_finite",
    "is_infinite",
    "is_nan",
]

Numeric = Union[int, float, str, Decimal]


def _to_decimal(value: Any) -> Decimal:
    """Coerce *value* to a ``Decimal`` or raise ``TypeError``/``ValueError``."""
    if isinstance(value, Decimal):
        return value
    if isinstance(value, bool):
        raise TypeError(f"value must be a number, got {type(value).__name__}")
    if isinstance(value, (int, float, str)):
        try:
            return Decimal(value)
        except (InvalidOperation, ValueError, TypeError) as exc:
            raise ValueError(f"could not convert {value!r} to Decimal: {exc}") from exc
    raise TypeError(f"value must be a number or numeric string, got {type(value).__name__}")


def to_decimal(value: Any) -> Decimal:
    """Convert *value* to a ``Decimal``.

    Args:
        value: An int, float, str, or Decimal to convert.

    Returns:
        The Decimal representation of *value*.

    Raises:
        TypeError: If *value`` is not a numeric type or numeric string.
        ValueError: If *value`` cannot be converted to a Decimal.

    Examples:
        >>> to_decimal("10.5")
        Decimal('10.5')
        >>> to_decimal(3)
        Decimal('3')
    """
    return _to_decimal(value)


def add(a: Any, b: Any) -> Decimal:
    """Return the sum of *a* and *b* as a Decimal.

    Args:
        a: The first operand.
        b: The second operand.

    Returns:
        The sum ``a + b`` as a Decimal.

    Raises:
        TypeError: If either operand is not numeric.
        ValueError: If either operand cannot be converted to a Decimal.
        InvalidOperation: If the addition is undefined (e.g. an ``sNaN``
            operand).  # audit-ignore: InvalidOperation
        Overflow: If the result exceeds the decimal context exponent range.
            # audit-ignore: Overflow

    Examples:
        >>> add("0.1", "0.2")
        Decimal('0.3')
    """
    return _to_decimal(a) + _to_decimal(b)


def subtract(a: Any, b: Any) -> Decimal:
    """Return the difference of *a* and *b* as a Decimal.

    Args:
        a: The first operand.
        b: The second operand.

    Returns:
        The difference ``a - b`` as a Decimal.

    Raises:
        InvalidOperation: If the subtraction is undefined (e.g. an ``sNaN``
            operand).  # audit-ignore: InvalidOperation
        Overflow: If the result exceeds the decimal context exponent range.
            # audit-ignore: Overflow
    """
    return _to_decimal(a) - _to_decimal(b)


def multiply(a: Any, b: Any) -> Decimal:
    """Return the product of *a* and *b* as a Decimal.

    Args:
        a: The first operand.
        b: The second operand.

    Returns:
        The product ``a * b`` as a Decimal.

    Raises:
        InvalidOperation: If the multiplication is undefined (e.g. ``Infinity *
            0`` or an ``sNaN`` operand).  # audit-ignore: InvalidOperation
        Overflow: If the result exceeds the decimal context exponent range.
            # audit-ignore: Overflow
    """
    return _to_decimal(a) * _to_decimal(b)


def divide(a: Any, b: Any) -> Decimal:
    """Return the quotient of *a* and *b* as a Decimal.

    Args:
        a: The dividend.
        b: The divisor.

    Returns:
        The quotient ``a / b`` as a Decimal.

    Raises:
        ZeroDivisionError: If *b`` is zero.
        InvalidOperation: If the division is undefined (e.g. ``Infinity /
            Infinity`` or an ``sNaN`` operand).
            # audit-ignore: InvalidOperation
    """
    dividend = _to_decimal(a)
    divisor = _to_decimal(b)
    if divisor == 0:
        raise ZeroDivisionError("division by zero")
    return dividend / divisor


def power(base: Any, exponent: Any) -> Decimal:
    """Return ``base ** exponent`` as a Decimal.

    Args:
        base: The base value.
        exponent: The exponent value.

    Returns:
        ``base ** exponent`` as a Decimal.

    Raises:
        InvalidOperation: If the power is undefined (e.g. a negative base with
            a fractional exponent, or an ``sNaN`` operand).
            # audit-ignore: InvalidOperation
        Overflow: If the result exceeds the decimal context exponent range.
            # audit-ignore: Overflow
    """
    return _to_decimal(base) ** _to_decimal(exponent)


def quantize(value: Any, places: int = 2) -> Decimal:
    """Round *value* to *places* decimal places using ROUND_HALF_UP.

    Args:
        value: The number to round.
        places: The number of decimal places (non-negative).

    Returns:
        *value* rounded to *places* decimal places.

    Raises:
        TypeError: If *places`` is not an integer.
        ValueError: If *places`` is negative.
        InvalidOperation: If the result cannot be represented in the current
            decimal context (e.g. too many significant digits, or an ``sNaN``
            operand).  # audit-ignore: InvalidOperation

    Examples:
        >>> quantize("3.14159", 2)
        Decimal('3.14')
    """
    if isinstance(places, bool) or not isinstance(places, int):
        raise TypeError(f"places must be an integer, got {type(places).__name__}")
    if places < 0:
        raise ValueError("places must not be negative")
    return _to_decimal(value).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)


def compare(a: Any, b: Any) -> int:
    """Compare *a* and *b*, returning -1, 0, or 1.

    Args:
        a: The first operand.
        b: The second operand.

    Returns:
        -1 if *a* < *b*, 0 if equal, 1 if *a* > *b*.

    Raises:
        ValueError: If either operand is NaN (not comparable).
    """
    left = _to_decimal(a)
    right = _to_decimal(b)
    try:
        if left < right:
            return -1
        if left > right:
            return 1
    except InvalidOperation:
        raise ValueError("cannot compare NaN values") from None
    return 0


def abs_value(value: Any) -> Decimal:
    """Return the absolute value of *value* as a Decimal.

    Raises:
        InvalidOperation: If *value* is an ``sNaN``.
            # audit-ignore: InvalidOperation
    """
    return abs(_to_decimal(value))


def negate(value: Any) -> Decimal:
    """Return the negation of *value* as a Decimal.

    Raises:
        InvalidOperation: If *value* is an ``sNaN``.
            # audit-ignore: InvalidOperation
    """
    return -_to_decimal(value)


def is_positive(value: Any) -> bool:
    """Return ``True`` if *value`` is greater than zero."""
    try:
        return _to_decimal(value) > 0
    except InvalidOperation:
        # NaN comparisons raise InvalidOperation; NaN is not positive
        return False


def is_negative(value: Any) -> bool:
    """Return ``True`` if *value`` is less than zero."""
    try:
        return _to_decimal(value) < 0
    except InvalidOperation:
        # NaN comparisons raise InvalidOperation; NaN is not negative
        return False


def is_zero(value: Any) -> bool:
    """Return ``True`` if *value`` equals zero."""
    try:
        return _to_decimal(value) == 0
    except InvalidOperation:
        # NaN comparisons raise InvalidOperation; NaN is not zero
        return False


def sqrt(value: Any) -> Decimal:
    """Return the square root of *value* as a Decimal.

    Args:
        value: A non-negative number to compute the square root of.

    Returns:
        The square root of *value* as a Decimal.

    Raises:
        TypeError: If *value* is not a numeric type or numeric string.
        ValueError: If *value* cannot be converted to a Decimal, or if *value* is negative.
        InvalidOperation: If the result is undefined (e.g. an ``sNaN`` operand).
            # audit-ignore: InvalidOperation
        Overflow: If the result exceeds the decimal context exponent range.
            # audit-ignore: Overflow

    Examples:
        >>> sqrt("2")
        Decimal('1.414213562373095048801688724')
        >>> sqrt(4)
        Decimal('2')
        >>> sqrt("0")
        Decimal('0')
    """
    d = _to_decimal(value)
    if d < 0:
        raise ValueError("square root is not defined for negative values")
    return d.sqrt()


def ln(value: Any) -> Decimal:
    """Return the natural logarithm (base e) of *value* as a Decimal.

    Args:
        value: A positive number to compute the natural logarithm of.

    Returns:
        The natural logarithm of *value* as a Decimal.

    Raises:
        TypeError: If *value* is not a numeric type or numeric string.
        ValueError: If *value* cannot be converted to a Decimal, or if *value* is not positive.
        InvalidOperation: If the result is undefined (e.g. an ``sNaN`` operand).
            # audit-ignore: InvalidOperation
        Overflow: If the result exceeds the decimal context exponent range.
            # audit-ignore: Overflow

    Examples:
        >>> ln("1")
        Decimal('0')
        >>> ln("2.718281828459045")
        Decimal('0.9999999999999999134157889711')
    """
    d = _to_decimal(value)
    if d <= 0:
        raise ValueError("natural logarithm is only defined for positive values")
    return d.ln()


def log10(value: Any) -> Decimal:
    """Return the base-10 logarithm of *value* as a Decimal.

    Args:
        value: A positive number to compute the base-10 logarithm of.

    Returns:
        The base-10 logarithm of *value* as a Decimal.

    Raises:
        TypeError: If *value* is not a numeric type or numeric string.
        ValueError: If *value* cannot be converted to a Decimal, or if *value* is not positive.
        InvalidOperation: If the result is undefined (e.g. an ``sNaN`` operand).
            # audit-ignore: InvalidOperation
        Overflow: If the result exceeds the decimal context exponent range.
            # audit-ignore: Overflow

    Examples:
        >>> log10("10")
        Decimal('1')
        >>> log10("100")
        Decimal('2')
        >>> log10("1")
        Decimal('0')
    """
    d = _to_decimal(value)
    if d <= 0:
        raise ValueError("base-10 logarithm is only defined for positive values")
    return d.log10()


def exp(value: Any) -> Decimal:
    """Return the exponential (e ** value) of *value* as a Decimal.

    Args:
        value: A number to compute the exponential of.

    Returns:
        The exponential of *value* as a Decimal.

    Raises:
        TypeError: If *value* is not a numeric type or numeric string.
        ValueError: If *value* cannot be converted to a Decimal.
        InvalidOperation: If the result is undefined (e.g. an ``sNaN`` operand).
            # audit-ignore: InvalidOperation
        Overflow: If the result exceeds the decimal context exponent range.
            # audit-ignore: Overflow

    Examples:
        >>> exp("0")
        Decimal('1')
        >>> exp("1")
        Decimal('2.718281828459045235360287471')
    """
    return _to_decimal(value).exp()


def to_integral_value(value: Any) -> Decimal:
    """Round *value* to the nearest integer using the current rounding mode.

    Unlike ``quantize``, this function returns a ``Decimal`` with no fractional
    part, preserving the exponent of the result.

    Args:
        value: The number to round.

    Returns:
        *value* rounded to the nearest integer as a Decimal.

    Raises:
        TypeError: If *value* is not a numeric type or numeric string.
        ValueError: If *value* cannot be converted to a Decimal.
        InvalidOperation: If the result cannot be represented in the current
            decimal context (e.g. an ``sNaN`` operand).
            # audit-ignore: InvalidOperation
        Overflow: If the result exceeds the decimal context exponent range.
            # audit-ignore: Overflow

    Examples:
        >>> to_integral_value("3.14159")
        Decimal('3')
        >>> to_integral_value("3.5")
        Decimal('4')
        >>> to_integral_value("-2.5")
        Decimal('-2')
    """
    return _to_decimal(value).to_integral_value()


def to_integral_exact(value: Any) -> Decimal:
    """Round *value* to the nearest integer, raising if not exactly representable.

    This is like ``to_integral_value`` but raises ``InvalidOperation`` if
    *value* has a non-zero fractional part.

    Args:
        value: The number to round.

    Returns:
        *value* rounded to the nearest integer as a Decimal.

    Raises:
        TypeError: If *value* is not a numeric type or numeric string.
        ValueError: If *value* cannot be converted to a Decimal.
        InvalidOperation: If *value* has a fractional part or the result is
            undefined (e.g. an ``sNaN`` operand).
            # audit-ignore: InvalidOperation
        Overflow: If the result exceeds the decimal context exponent range.
            # audit-ignore: Overflow

    Examples:
        >>> to_integral_exact("3")
        Decimal('3')
        >>> to_integral_exact("3.0")
        Decimal('3')
    """
    return _to_decimal(value).to_integral_exact()


def is_finite(value: Any) -> bool:
    """Return ``True`` if *value* is finite (not NaN or infinite)."""
    try:
        return _to_decimal(value).is_finite()
    except InvalidOperation:
        return False


def is_infinite(value: Any) -> bool:
    """Return ``True`` if *value* is positive or negative infinity."""
    try:
        return _to_decimal(value).is_infinite()
    except InvalidOperation:
        return False


def is_nan(value: Any) -> bool:
    """Return ``True`` if *value* is a NaN (quiet or signaling)."""
    try:
        return _to_decimal(value).is_nan()
    except InvalidOperation:
        return False
