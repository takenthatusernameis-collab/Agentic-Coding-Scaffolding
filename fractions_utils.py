"""Fraction arithmetic utilities for exact rational number operations.

This module provides helpers for performing arithmetic on
``fractions.Fraction`` values with exact precision, avoiding the binary
floating-point pitfalls of ``float`` arithmetic.
All functions validate their inputs and raise ``TypeError`` or ``ValueError``
on invalid arguments.
"""

from __future__ import annotations

import builtins
from fractions import Fraction
from typing import Any, Union

__all__: list[str] = [
    "to_fraction",
    "add",
    "subtract",
    "multiply",
    "divide",
    "power",
    "compare",
    "abs_value",
    "negate",
    "is_positive",
    "is_negative",
    "is_zero",
    "is_integer",
    "numerator",
    "denominator",
    "to_float",
    "from_float",
    "limit_denominator",
    "floor",
    "ceil",
    "trunc",
    "round",
    "reciprocal",
    "from_decimal",
    "as_integer_ratio",
]

Numeric = Union[int, float, str, Fraction]


def _to_fraction(value: Any) -> Fraction:
    """Coerce *value* to a ``Fraction`` or raise ``TypeError``/``ValueError``."""
    if isinstance(value, Fraction):
        return value
    if isinstance(value, bool):
        raise TypeError(f"value must be a number, got {type(value).__name__}")
    if isinstance(value, (int, float, str)):
        try:
            return Fraction(value)
        except (ZeroDivisionError, ValueError, TypeError, OverflowError) as exc:
            raise ValueError(f"could not convert {value!r} to Fraction: {exc}") from exc
    raise TypeError(f"value must be a number or numeric string, got {type(value).__name__}")


def to_fraction(value: Any) -> Fraction:
    """Convert *value* to a ``Fraction``.

    Args:
        value: An int, float, str, or Fraction to convert.

    Returns:
        The Fraction representation of *value*.

    Raises:
        TypeError: If *value`` is not a numeric type or numeric string.
        ValueError: If *value`` cannot be converted to a Fraction.

    Examples:
        >>> to_fraction("1/3")
        Fraction(1, 3)
        >>> to_fraction(0.5)
        Fraction(1, 2)
    """
    return _to_fraction(value)


def add(a: Any, b: Any) -> Fraction:
    """Return the sum of *a* and *b* as a Fraction.

    Args:
        a: The first operand.
        b: The second operand.

    Returns:
        The sum ``a + b`` as a Fraction.

    Raises:
        TypeError: If either operand is not numeric.
        ValueError: If either operand cannot be converted to a Fraction.

    Examples:
        >>> add("1/10", "2/10")
        Fraction(3, 10)
    """
    return _to_fraction(a) + _to_fraction(b)


def subtract(a: Any, b: Any) -> Fraction:
    """Return the difference of *a* and *b* as a Fraction.

    Args:
        a: The first operand.
        b: The second operand.

    Returns:
        The difference ``a - b`` as a Fraction.
    """
    return _to_fraction(a) - _to_fraction(b)


def multiply(a: Any, b: Any) -> Fraction:
    """Return the product of *a* and *b* as a Fraction.

    Args:
        a: The first operand.
        b: The second operand.

    Returns:
        The product ``a * b`` as a Fraction.
    """
    return _to_fraction(a) * _to_fraction(b)


def divide(a: Any, b: Any) -> Fraction:
    """Return the quotient of *a* and *b* as a Fraction.

    Args:
        a: The dividend.
        b: The divisor.

    Returns:
        The quotient ``a / b`` as a Fraction.

    Raises:
        ZeroDivisionError: If *b`` is zero.
        ValueError: If *a* or *b* cannot be converted to a Fraction (e.g. NaN/inf).
            # audit-ignore: ValueError
    """
    dividend = _to_fraction(a)
    divisor = _to_fraction(b)
    if divisor == 0:
        raise ZeroDivisionError("division by zero")
    return dividend / divisor


def power(base: Any, exponent: Any) -> Fraction:
    """Return ``base ** exponent`` as a Fraction.

    Args:
        base: The base value.
        exponent: The exponent value.

    Returns:
        ``base ** exponent`` as a Fraction.

    Raises:
        ValueError: If *base* or *exponent* cannot be converted to a Fraction
            (e.g. NaN/inf), or if *base* is negative and *exponent* is not an
            integer (the result is not a real number).
            # audit-ignore: ValueError
    """
    result = _to_fraction(base) ** _to_fraction(exponent)
    if isinstance(result, float):
        return Fraction(result)
    if isinstance(result, complex):
        raise ValueError(
            "negative base with a non-integral exponent is not "
            "representable as a real Fraction"
        )
    return result


def compare(a: Any, b: Any) -> int:
    """Compare *a* and *b*, returning -1, 0, or 1.

    Args:
        a: The first operand.
        b: The second operand.

    Returns:
        -1 if *a* < *b*, 0 if equal, 1 if *a* > *b*.
    """
    left = _to_fraction(a)
    right = _to_fraction(b)
    if left < right:
        return -1
    if left > right:
        return 1
    return 0


def abs_value(value: Any) -> Fraction:
    """Return the absolute value of *value* as a Fraction."""
    return abs(_to_fraction(value))


def negate(value: Any) -> Fraction:
    """Return the negation of *value* as a Fraction."""
    return -_to_fraction(value)


def is_positive(value: Any) -> bool:
    """Return ``True`` if *value`` is greater than zero."""
    return _to_fraction(value) > 0


def is_negative(value: Any) -> bool:
    """Return ``True`` if *value`` is less than zero."""
    return _to_fraction(value) < 0


def is_zero(value: Any) -> bool:
    """Return ``True`` if *value`` equals zero."""
    return _to_fraction(value) == 0


def is_integer(value: Any) -> bool:
    """Return ``True`` if *value`` is a whole number (denominator is 1)."""
    return _to_fraction(value).denominator == 1


def numerator(value: Any) -> int:
    """Return the numerator of *value* in lowest terms."""
    return _to_fraction(value).numerator


def denominator(value: Any) -> int:
    """Return the denominator of *value* in lowest terms."""
    return _to_fraction(value).denominator


def to_float(value: Any) -> float:
    """Convert *value* to a ``float``.

    Raises:
        ValueError: If *value* cannot be converted to a Fraction (e.g. NaN/inf)
            or the result is too large to represent as a finite float.
            # audit-ignore: ValueError
    """
    try:
        return float(_to_fraction(value))
    except OverflowError:
        raise ValueError("result is too large to represent as a finite float")


def from_float(value: Any) -> Fraction:
    """Convert *value* to an exact ``Fraction``.

    Args:
        value: A float or other numeric value to convert exactly.

    Returns:
        The exact Fraction representation of *value*.

    Raises:
        ValueError: If *value* cannot be converted to a Fraction (e.g. NaN/inf).
            # audit-ignore: ValueError
    """
    return _to_fraction(value)


def limit_denominator(value: Any, max_denominator: int = 1000000) -> Fraction:
    """Return the closest Fraction to *value* with denominator at most *max_denominator*.

    This is useful for finding rational approximations of floats.

    Args:
        value: The value to approximate.
        max_denominator: The maximum allowed denominator (default: 1_000_000).

    Returns:
        A Fraction with denominator <= *max_denominator* that is closest to *value*.

    Raises:
        TypeError: If *max_denominator* is not an int.
        ValueError: If *max_denominator* < 1 or *value* cannot be converted to a Fraction.

    Examples:
        >>> limit_denominator(3.141592653589793, 100)
        Fraction(311, 99)
        >>> limit_denominator("0.3333333333", 10)
        Fraction(1, 3)
    """
    if isinstance(max_denominator, bool) or not isinstance(max_denominator, int):
        raise TypeError(f"max_denominator must be an integer, got {type(max_denominator).__name__}")
    if max_denominator < 1:
        raise ValueError("max_denominator must be >= 1")
    return _to_fraction(value).limit_denominator(max_denominator)


def floor(value: Any) -> int:
    """Return the floor of *value* as an int (the greatest integer <= *value*).

    Args:
        value: The value to floor.

    Returns:
        The floor of *value* as an int.

    Raises:
        ValueError: If *value* cannot be converted to a Fraction.

    Examples:
        >>> floor("7/3")
        2
        >>> floor("-7/3")
        -3
    """
    return _to_fraction(value).__floor__()


def ceil(value: Any) -> int:
    """Return the ceiling of *value* as an int (the least integer >= *value*).

    Args:
        value: The value to ceil.

    Returns:
        The ceiling of *value* as an int.

    Raises:
        ValueError: If *value* cannot be converted to a Fraction.

    Examples:
        >>> ceil("7/3")
        3
        >>> ceil("-7/3")
        -2
    """
    return _to_fraction(value).__ceil__()


def trunc(value: Any) -> int:
    """Return the truncated value of *value* as an int (round towards zero).

    Args:
        value: The value to truncate.

    Returns:
        The truncated value of *value* as an int.

    Raises:
        ValueError: If *value* cannot be converted to a Fraction.

    Examples:
        >>> trunc("7/3")
        2
        >>> trunc("-7/3")
        -2
    """
    return _to_fraction(value).__trunc__()


def round(value: Any, ndigits: int | None = None) -> int | Fraction:
    """Return *value* rounded to *ndigits* precision.

    This wraps the built-in :func:`round` for :class:`fractions.Fraction`
    objects, returning an ``int`` when *ndigits* is omitted or ``None``,
    and a ``Fraction`` when *ndigits* is provided.

    Args:
        value: The value to round.
        ndigits: Number of decimal places to round to (default: ``None``,
            which rounds to the nearest integer).

    Returns:
        An ``int`` if *ndigits* is ``None`` or omitted, otherwise a
        ``Fraction`` rounded to *ndigits* decimal places.

    Raises:
        TypeError: If *ndigits* is not an int or ``None``.
        ValueError: If *value* cannot be converted to a Fraction.

    Examples:
        >>> round("7/3")
        2
        >>> round("7/3", 2)
        Fraction(233, 100)
        >>> round("-7/3", 1)
        Fraction(-23, 10)
    """
    if ndigits is not None and (isinstance(ndigits, bool) or not isinstance(ndigits, int)):
        raise TypeError(f"ndigits must be an integer or None, got {type(ndigits).__name__}")
    frac = _to_fraction(value)
    if ndigits is None:
        return builtins.round(frac)
    return builtins.round(frac, ndigits)


def reciprocal(value: Any) -> Fraction:
    """Return the reciprocal (1 / *value*) as a Fraction.

    Args:
        value: The value to invert.

    Returns:
        The reciprocal of *value* as a Fraction.

    Raises:
        ZeroDivisionError: If *value* is zero.
        ValueError: If *value* cannot be converted to a Fraction.

    Examples:
        >>> reciprocal("3/4")
        Fraction(4, 3)
        >>> reciprocal(5)
        Fraction(1, 5)
    """
    frac = _to_fraction(value)
    if frac == 0:
        raise ZeroDivisionError("reciprocal of zero is undefined")
    return Fraction(1) / frac


def from_decimal(value: Any) -> Fraction:
    """Convert a Decimal to an exact Fraction.

    Args:
        value: A Decimal, or a value convertible to Decimal.

    Returns:
        The exact Fraction representation of the Decimal.

    Raises:
        TypeError: If *value* is not a numeric type, numeric string, or Decimal.
        ValueError: If *value* cannot be converted to a Fraction (e.g. NaN/inf).

    Examples:
        >>> from_decimal("0.1")
        Fraction(1, 10)
        >>> from_decimal("0.33333333333333333333")
        Fraction(33333333333333333333, 100000000000000000000)
    """
    from decimal import Decimal
    if isinstance(value, bool):
        raise TypeError(f"value must be a number, got {type(value).__name__}")
    if isinstance(value, (int, float, str, Fraction)):
        value = _to_fraction(value)
        return Fraction(value.numerator, value.denominator)
    if isinstance(value, Decimal):
        # Decimal.as_tuple() gives sign, digits, exponent
        sign, digits, exponent = value.as_tuple()
        if sign not in (0, 1) or exponent == "F" or exponent == "n" or exponent == "N":
            raise ValueError(f"cannot convert {value!r} to Fraction: NaN or infinity")
        num = 0
        for d in digits:
            num = num * 10 + d
        if exponent >= 0:
            num *= 10 ** exponent
            return Fraction(num if sign == 0 else -num, 1)
        else:
            den = 10 ** (-exponent)
            return Fraction(num if sign == 0 else -num, den)
    raise TypeError(
        "value must be a number, numeric string, or Decimal, "
        f"got {type(value).__name__}"
    )


def as_integer_ratio(value: Any) -> tuple[int, int]:
    """Return a pair (numerator, denominator) of *value* in lowest terms.

    Args:
        value: The value to convert.

    Returns:
        A tuple (numerator, denominator) with denominator > 0.

    Raises:
        ValueError: If *value* cannot be converted to a Fraction.

    Examples:
        >>> as_integer_ratio("3/4")
        (3, 4)
        >>> as_integer_ratio(-2)
        (-2, 1)
    """
    frac = _to_fraction(value)
    return (frac.numerator, frac.denominator)
