"""Mathematical utility functions."""

from __future__ import annotations

import math
from typing import Iterable, List

__all__: List[str] = [
    "factorial",
    "fibonacci",
    "gcd",
    "is_coprime",
    "lcm",
    "gcd_many",
    "lcm_many",
    "is_prime",
    "is_composite",
    "is_square",
    "is_cube",
    "is_triangular",
    "is_pentagonal",
    "is_fibonacci",
    "is_perfect_power",
    "clamp",
    "is_even",
    "is_odd",
    "is_perfect_number",
    "is_abundant",
    "is_deficient",
    "combination",
    "comb",
    "permutation",
    "perm",
    "integer_root",
    "product",
    "prod",
    "distance",
    "hypot",
    "signum",
    "isqrt",
    "cbrt",
    "ceil",
    "floor",
    "isclose",
    "isfinite",
    "isinf",
    "isnan",
    "copysign",
    "degrees",
    "radians",
    "fsum",
    "sumprod",
    "remainder",
    "nextafter",
    "ulp",
    "exp",
    "expm1",
    "exp2",
    "erf",
    "erfc",
    "gamma",
    "lgamma",
    "atan2",
    "fmod",
    "fma",
    "sin",
    "cos",
    "tan",
    "asin",
    "acos",
    "atan",
    "sinh",
    "cosh",
    "tanh",
    "asinh",
    "acosh",
    "atanh",
    "fabs",
    "trunc",
    "frexp",
    "ldexp",
    "modf",
    "log",
    "log1p",
    "log10",
    "log2",
    "pow",
    "sqrt",
]


def _require_int(value: object, name: str) -> int:
    """Validate that *value* is an int (rejecting bool) and return it."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be an int, got {type(value).__name__}")
    return value


def _require_finite(value: float, name: str) -> None:
    """Validate that *value* is a finite number (rejects ``NaN`` and ``±inf``)."""
    if isinstance(value, float) and (math.isnan(value) or math.isinf(value)):
        raise ValueError(f"{name} must be a finite number")


def _require_real(value: object, name: str) -> float:
    """Validate that *value* is a finite int or float (rejecting bool)."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be an int or float, got {type(value).__name__}")
    _require_finite(value, name)
    return value


def factorial(n: int) -> int:
    """Calculate the factorial of a non-negative integer n.

    Args:
        n: The number to calculate factorial for.

    Returns:
        The factorial of n (n!).

    Raises:
        TypeError: If *n* is not an int.
        ValueError: If *n* is negative.

    Examples:
        >>> factorial(0)
        1
        >>> factorial(5)
        120
    """
    n = _require_int(n, "n")
    if n < 0:
        raise ValueError("Factorial is not defined for negative numbers")
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result


def fibonacci(n: int) -> int:
    """Calculate the nth Fibonacci number.

    Args:
        n: The index of the Fibonacci number (n >= 0).

    Returns:
        The nth Fibonacci number.

    Raises:
        TypeError: If *n* is not an int.
        ValueError: If *n* is negative.

    Examples:
        >>> fibonacci(0)
        0
        >>> fibonacci(1)
        1
        >>> fibonacci(5)
        5
    """
    n = _require_int(n, "n")
    if n < 0:
        raise ValueError("Fibonacci is not defined for negative numbers")
    if n == 0:
        return 0
    if n == 1:
        return 1
    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b
    return b


def gcd(a: int, b: int) -> int:
    """Calculate the Greatest Common Divisor of two integers.

    Args:
        a: First integer.
        b: Second integer.

    Returns:
        The GCD of a and b.

    Raises:
        TypeError: If *a* or *b* is not an int.

    Examples:
        >>> gcd(48, 18)
        6
        >>> gcd(17, 13)
        1
    """
    a = _require_int(a, "a")
    b = _require_int(b, "b")
    return math.gcd(a, b)


def lcm(a: int, b: int) -> int:
    """Calculate the Least Common Multiple of two integers.

    Args:
        a: First integer.
        b: Second integer.

    Returns:
        The LCM of a and b.

    Raises:
        TypeError: If *a* or *b* is not an int.

    Examples:
        >>> lcm(4, 6)
        12
        >>> lcm(3, 5)
        15
    """
    a = _require_int(a, "a")
    b = _require_int(b, "b")
    if a == 0 or b == 0:
        return 0
    return abs(a * b) // math.gcd(a, b)


def gcd_many(*numbers: int) -> int:
    """Return the Greatest Common Divisor of all *numbers*.

    This is the variadic complement of :func:`gcd`: it reduces every supplied
    integer to a single GCD (``gcd_many(a, b) == gcd(a, b)``). At least one
    integer is required.

    Args:
        numbers: The integers to compute the GCD of.

    Returns:
        The GCD of all *numbers*.

    Raises:
        TypeError: If any argument is not an int.
        ValueError: If no integers are supplied.

    Examples:
        >>> gcd_many(48, 18)
        6
        >>> gcd_many(48, 18, 30)
        6
        >>> gcd_many(17, 13)
        1
        >>> gcd_many(12)
        12
    """
    if not numbers:
        raise ValueError("gcd_many requires at least one integer")
    result = _require_int(numbers[0], "numbers[0]")
    for index, number in enumerate(numbers[1:], start=1):
        result = math.gcd(result, _require_int(number, f"numbers[{index}]"))
    return abs(result)


def lcm_many(*numbers: int) -> int:
    """Return the Least Common Multiple of all *numbers*.

    This is the variadic complement of :func:`lcm`: it reduces every supplied
    integer to a single LCM (``lcm_many(a, b) == lcm(a, b)``). At least one
    integer is required; if any number is zero, the LCM is zero.

    Args:
        numbers: The integers to compute the LCM of.

    Returns:
        The LCM of all *numbers*.

    Raises:
        TypeError: If any argument is not an int.
        ValueError: If no integers are supplied.

    Examples:
        >>> lcm_many(4, 6)
        12
        >>> lcm_many(4, 6, 8)
        24
        >>> lcm_many(3, 5)
        15
        >>> lcm_many(7)
        7
    """
    if not numbers:
        raise ValueError("lcm_many requires at least one integer")
    result = _require_int(numbers[0], "numbers[0]")
    for index, number in enumerate(numbers[1:], start=1):
        number = _require_int(number, f"numbers[{index}]")
        if result == 0 or number == 0:
            result = 0
        else:
            result = abs(result * number) // math.gcd(result, number)
    return abs(result)


def is_coprime(a: int, b: int) -> bool:
    """Return True if *a* and *b* are coprime (their GCD is 1).

    Two integers are coprime when their greatest common divisor is 1. By
    convention, 0 is coprime only with 1 and -1 (since gcd(0, n) equals
    abs(n)), and no integer other than +/-1 is coprime with 0.

    Args:
        a: First integer.
        b: Second integer.

    Returns:
        True if *a* and *b* are coprime, False otherwise.

    Raises:
        TypeError: If *a* or *b* is not an int.

    Examples:
        >>> is_coprime(8, 9)
        True
        >>> is_coprime(12, 18)
        False
        >>> is_coprime(7, 7)
        False
        >>> is_coprime(1, 1)
        True
        >>> is_coprime(0, 1)
        True
        >>> is_coprime(0, 5)
        False
    """
    a = _require_int(a, "a")
    b = _require_int(b, "b")
    return math.gcd(a, b) == 1


def is_prime(n: int) -> bool:
    """Check if a number is prime.

    Args:
        n: The number to check.

    Returns:
        True if n is prime, False otherwise.

    Raises:
        TypeError: If *n* is not an int.
        ValueError: If *n* < 2.

    Examples:
        >>> is_prime(2)
        True
        >>> is_prime(9)
        False
        >>> is_prime(17)
        True
    """
    n = _require_int(n, "n")
    if n < 2:
        raise ValueError("Prime check is only defined for integers >= 2")
    if n <= 3:
        return True
    if n % 2 == 0 or n % 3 == 0:
        return False
    i = 5
    while i * i <= n:
        if n % i == 0 or n % (i + 2) == 0:
            return False
        i += 6
    return True


def is_composite(n: int) -> bool:
    """Return True if *n* is a composite number.

    A composite number is a positive integer greater than 1 that is not
    prime (i.e. it has a divisor other than 1 and itself). The number 1 is
    neither prime nor composite; 0 and negative integers are neither.

    Args:
        n: The integer to test.

    Returns:
        True if *n* is composite, False otherwise.

    Raises:
        TypeError: If *n* is not an int.
        ValueError: If *n* is less than 2.

    Examples:
        >>> is_composite(4)
        True
        >>> is_composite(6)
        True
        >>> is_composite(2)
        False
        >>> is_composite(17)
        False
    """
    n = _require_int(n, "n")
    if n < 2:
        raise ValueError("Composite check is only defined for integers >= 2")
    return not is_prime(n)


def is_square(n: int) -> bool:
    """Return True if *n* is a perfect square.

    A perfect square is a non-negative integer that is the square of an
    integer (e.g. 0, 1, 4, 9, 16, 25).

    Args:
        n: The integer to test.

    Returns:
        True if *n* is a perfect square, False otherwise.

    Raises:
        TypeError: If *n* is not an int.
        ValueError: If *n* is negative.

    Examples:
        >>> is_square(0)
        True
        >>> is_square(1)
        True
        >>> is_square(16)
        True
        >>> is_square(15)
        False
    """
    n = _require_int(n, "n")
    if n < 0:
        raise ValueError("Perfect square check is only defined for non-negative integers")
    root = math.isqrt(n)
    return root * root == n


def is_cube(n: int) -> bool:
    """Return True if *n* is a perfect cube.

    A perfect cube is an integer that is the cube of an integer (e.g. 0, 1,
    8, 27, 64). Negative integers are supported: ``-8`` is a perfect cube
    because ``(-2)**3 == -8``.

    Args:
        n: The integer to test.

    Returns:
        True if *n* is a perfect cube, False otherwise.

    Raises:
        TypeError: If *n* is not an int.

    Examples:
        >>> is_cube(0)
        True
        >>> is_cube(1)
        True
        >>> is_cube(27)
        True
        >>> is_cube(26)
        False
        >>> is_cube(-8)
        True
    """
    n = _require_int(n, "n")
    magnitude = abs(n)
    if magnitude < 2:
        return True
    # Exact integer cube root via Newton's method. A float ``magnitude ** (1/3)``
    # estimate loses precision for large integers and overflows for values too
    # large to convert to float.
    root = 1 << ((magnitude.bit_length() + 2) // 3)
    while True:
        nxt = (2 * root + magnitude // (root * root)) // 3
        if nxt >= root:
            break
        root = nxt
    return root**3 == magnitude


def is_triangular(n: int) -> bool:
    """Return True if *n* is a triangular number."""
    n = _require_int(n, "n")
    if n < 0:
        raise ValueError("Triangular check is only defined for non-negative integers")
    discriminant = 8 * n + 1
    root = math.isqrt(discriminant)
    return root * root == discriminant and root % 2 == 1


def is_pentagonal(n: int) -> bool:
    """Return True if *n* is a pentagonal number.

    A pentagonal number is a figurate number extending triangular and square
    numbers to the pentagon; the kth pentagonal number is ``k * (3*k - 1) // 2``
    (0, 1, 5, 12, 22, 35, 51, ...).

    Args:
        n: The integer to test.

    Returns:
        True if *n* is a pentagonal number, False otherwise.

    Raises:
        TypeError: If *n* is not an int.
        ValueError: If *n* is negative.

    Examples:
        >>> is_pentagonal(0)
        True
        >>> is_pentagonal(1)
        True
        >>> is_pentagonal(5)
        True
        >>> is_pentagonal(12)
        True
        >>> is_pentagonal(22)
        True
        >>> is_pentagonal(6)
        False
        >>> is_pentagonal(11)
        False
    """
    n = _require_int(n, "n")
    if n < 0:
        raise ValueError("Pentagonal check is only defined for non-negative integers")
    if n == 0:
        return True
    discriminant = 24 * n + 1
    root = math.isqrt(discriminant)
    return root * root == discriminant and (1 + root) % 6 == 0


def is_fibonacci(n: int) -> bool:
    """Return True if *n* is a Fibonacci number.

    A non-negative integer *n* is Fibonacci when it appears in the Fibonacci
    sequence (0, 1, 1, 2, 3, 5, 8, ...). A classic theorem states that *n* is
    Fibonacci iff ``5 * n**2 + 4`` or ``5 * n**2 - 4`` is a perfect square, so
    this check reuses :func:`is_square` and works for arbitrarily large integers
    without any floating-point approximation.

    Args:
        n: The integer to test.

    Returns:
        True if *n* is a Fibonacci number, False otherwise.

    Raises:
        TypeError: If *n* is not an int.
        ValueError: If *n* is negative.

    Examples:
        >>> is_fibonacci(0)
        True
        >>> is_fibonacci(1)
        True
        >>> is_fibonacci(2)
        True
        >>> is_fibonacci(3)
        True
        >>> is_fibonacci(4)
        False
        >>> is_fibonacci(5)
        True
        >>> is_fibonacci(13)
        True
        >>> is_fibonacci(14)
        False
    """
    n = _require_int(n, "n")
    if n < 0:
        raise ValueError("Fibonacci check is only defined for non-negative integers")
    candidate1 = 5 * n * n + 4
    candidate2 = 5 * n * n - 4
    return is_square(candidate1) or is_square(candidate2)


def is_perfect_power(n: int) -> bool:
    """Return True if *n* is a perfect power.

    A perfect power is an integer that can be expressed as ``b**e`` where
    ``b >= 1`` and ``e >= 2`` are integers. Examples include perfect squares
    (e=2), perfect cubes (e=3), and higher powers like 16=2**4, 81=3**4,
    1024=2**10.

    Args:
        n: The integer to test.

    Returns:
        True if *n* is a perfect power, False otherwise.

    Raises:
        TypeError: If *n* is not an int.
        ValueError: If *n* < 1.

    Examples:
        >>> is_perfect_power(1)
        True
        >>> is_perfect_power(4)
        True
        >>> is_perfect_power(8)
        True
        >>> is_perfect_power(16)
        True
        >>> is_perfect_power(27)
        True
        >>> is_perfect_power(81)
        True
        >>> is_perfect_power(15)
        False
        >>> is_perfect_power(10)
        False
    """
    n = _require_int(n, "n")
    if n < 1:
        raise ValueError("Perfect power check is only defined for positive integers")
    if n == 1:
        return True
    # Check for all possible exponents from 2 up to log2(n)
    max_exponent = n.bit_length()
    for e in range(2, max_exponent + 1):
        # Binary search for base b such that b**e == n
        low, high = 2, int(n ** (1.0 / e)) + 2
        while low <= high:
            mid = (low + high) // 2
            power = mid ** e
            if power == n:
                return True
            elif power < n:
                low = mid + 1
            else:
                high = mid - 1
    return False


def clamp(value: float, min_val: float, max_val: float) -> float:
    """Clamp a value between min_val and max_val.

    Args:
        value: The value to clamp.
        min_val: The minimum allowed value.
        max_val: The maximum allowed value.

    Returns:
        The clamped value.

    Raises:
        TypeError: If any argument is not a number.
        ValueError: If min_val > max_val, or if any argument is NaN or infinite.

    Examples:
        >>> clamp(5, 0, 10)
        5
        >>> clamp(-5, 0, 10)
        0
        >>> clamp(15, 0, 10)
        10
    """
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"value must be a number, got {type(value).__name__}")
    if isinstance(min_val, bool) or not isinstance(min_val, (int, float)):
        raise TypeError(f"min_val must be a number, got {type(min_val).__name__}")
    if isinstance(max_val, bool) or not isinstance(max_val, (int, float)):
        raise TypeError(f"max_val must be a number, got {type(max_val).__name__}")
    _require_finite(value, "value")
    _require_finite(min_val, "min_val")
    _require_finite(max_val, "max_val")
    if min_val > max_val:
        raise ValueError("min_val must be <= max_val")
    return max(min_val, min(value, max_val))


def is_even(value: int) -> bool:
    """Return True if *value* is an even integer.

    Args:
        value: The integer to test.

    Returns:
        True if *value* is even.

    Raises:
        TypeError: If *value* is not an int.

    Examples:
        >>> is_even(2)
        True
        >>> is_even(3)
        False
    """
    value = _require_int(value, "value")
    return value % 2 == 0


def is_odd(value: int) -> bool:
    """Return True if *value* is an odd integer.

    Args:
        value: The integer to test.

    Returns:
        True if *value* is odd.

    Raises:
        TypeError: If *value* is not an int.

    Examples:
        >>> is_odd(3)
        True
        >>> is_odd(2)
        False
    """
    value = _require_int(value, "value")
    return value % 2 != 0


def combination(n: int, k: int) -> int:
    """Return the number of combinations of *n* items taken *k* at a time.

    This is C(n, k) = n! / (k! * (n - k)!).

    Args:
        n: The total number of items.
        k: The number of items to choose.

    Returns:
        The number of combinations.

    Raises:
        TypeError: If *n* or *k* is not an int.
        ValueError: If *n* or *k* is negative or if *k* is greater than *n*.

    Examples:
        >>> combination(5, 2)
        10
        >>> combination(4, 0)
        1
        >>> combination(4, 4)
        1
    """
    n = _require_int(n, "n")
    k = _require_int(k, "k")
    if n < 0:
        raise ValueError("n must be non-negative")
    if k < 0:
        raise ValueError("k must be non-negative")
    if k > n:
        raise ValueError("k must not be greater than n")
    k = min(k, n - k)
    numerator = 1
    denominator = 1
    for i in range(n - k + 1, n + 1):
        numerator *= i
    for i in range(1, k + 1):
        denominator *= i
    return numerator // denominator


def permutation(n: int, k: int) -> int:
    """Return the number of permutations of *n* items taken *k* at a time.

    This is P(n, k) = n! / (n - k)!.

    Args:
        n: The total number of items.
        k: The number of items to choose and arrange.

    Returns:
        The number of permutations.

    Raises:
        TypeError: If *n* or *k* is not an int.
        ValueError: If *n* or *k* is negative or if *k* is greater than *n*.

    Examples:
        >>> permutation(5, 2)
        20
        >>> permutation(4, 0)
        1
        >>> permutation(4, 4)
        24
    """
    n = _require_int(n, "n")
    k = _require_int(k, "k")
    if n < 0:
        raise ValueError("n must be non-negative")
    if k < 0:
        raise ValueError("k must be non-negative")
    if k > n:
        raise ValueError("k must not be greater than n")
    result = 1
    for i in range(n - k + 1, n + 1):
        result *= i
    return result


def integer_root(n: int) -> int:
    """Return the exact integer square root of a non-negative integer.

    This is the floor of the real square root, computed exactly with
    :func:`math.isqrt` (no floating point rounding is involved).

    Args:
        n: The non-negative integer.

    Returns:
        The largest integer ``r`` such that ``r * r <= n``.

    Raises:
        TypeError: If *n* is not an int.
        ValueError: If *n* is negative.

    Examples:
        >>> integer_root(0)
        0
        >>> integer_root(16)
        4
        >>> integer_root(15)
        3
        >>> integer_root(10**12)
        1000000
    """
    n = _require_int(n, "n")
    if n < 0:
        raise ValueError("integer_root is only defined for non-negative integers")
    return math.isqrt(n)


def product(values: List[int | float]) -> int | float:
    """Return the product of a list of numbers.

    The empty list yields ``1`` (the multiplicative identity), matching
    :func:`math.prod`.

    Args:
        values: A list of ints or floats.

    Returns:
        The product of all values.

    Raises:
        TypeError: If *values* is not a list or contains a non-numeric entry.
        ValueError: If any float entry is ``NaN`` or infinite.

    Examples:
        >>> product([])
        1
        >>> product([5])
        5
        >>> product([2, 3, 4])
        24
        >>> product([1.5, 2])
        3.0
    """
    if not isinstance(values, list):
        raise TypeError(f"values must be a list, got {type(values).__name__}")
    for index, value in enumerate(values):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(
                f"values[{index}] must be an int or float, got {type(value).__name__}"
            )
        _require_finite(value, f"values[{index}]")
    return math.prod(values)


def distance(point_a: List[int | float], point_b: List[int | float]) -> float:
    """Return the Euclidean distance between two points.

    Both points must be sequences of the same length; each coordinate may
    be an int or a float.

    Args:
        point_a: The first point's coordinates.
        point_b: The second point's coordinates.

    Returns:
        The Euclidean distance as a float.

    Raises:
        TypeError: If either argument is not a list or contains a
            non-numeric coordinate.
        ValueError: If the points have different lengths or a coordinate
            is ``NaN`` or infinite.

    Examples:
        >>> distance([0, 0], [3, 4])
        5.0
        >>> distance([1, 2, 3], [1, 2, 3])
        0.0
        >>> distance([], [])
        0.0
    """
    for name, point in (("point_a", point_a), ("point_b", point_b)):
        if not isinstance(point, list):
            raise TypeError(f"{name} must be a list, got {type(point).__name__}")
        for index, value in enumerate(point):
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise TypeError(
                    f"{name}[{index}] must be an int or float, got {type(value).__name__}"
                )
            _require_finite(value, f"{name}[{index}]")
    if len(point_a) != len(point_b):
        raise ValueError("point_a and point_b must have the same length")
    return math.dist(point_a, point_b)


def hypot(*values: int | float) -> float:
    """Return the Euclidean norm of the given coordinates.

    With no arguments the result is ``0.0``. The computation is exact in
    the sense that :func:`math.hypot` avoids intermediate overflow and
    underflow.

    Args:
        *values: The coordinates (ints or floats).

    Returns:
        The Euclidean norm as a float.

    Raises:
        TypeError: If any coordinate is not an int or float.
        ValueError: If any coordinate is ``NaN`` or infinite.

    Examples:
        >>> hypot()
        0.0
        >>> hypot(3, 4)
        5.0
        >>> hypot(1, 2, 2)
        3.0
        >>> hypot(-5)
        5.0
    """
    for index, value in enumerate(values):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(
                f"values[{index}] must be an int or float, got {type(value).__name__}"
            )
        _require_finite(value, f"values[{index}]")
    return math.hypot(*values)


def signum(value: int | float) -> int:
    """Return the sign of *value*: ``-1``, ``0``, or ``1``.

    Args:
        value: An int or float.

    Returns:
        ``-1`` if *value* is negative, ``1`` if positive, ``0`` if zero.

    Raises:
        TypeError: If *value* is not an int or float (including ``bool``).
        ValueError: If *value* is ``NaN`` or infinite.

    Examples:
        >>> signum(-5)
        -1
        >>> signum(0)
        0
        >>> signum(3.5)
        1
    """
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"value must be an int or float, got {type(value).__name__}")
    _require_finite(value, "value")
    if value < 0:
        return -1
    if value > 0:
        return 1
    return 0


def _proper_divisor_sum(n: int) -> int:
    if n < 1:
        return 0
    total = 1
    i = 2
    while i * i <= n:
        if n % i == 0:
            total += i
            if i != n // i:
                total += n // i
        i += 1
    if n == 1:
        total = 0
    return total


def is_perfect_number(n: int) -> bool:
    """Return True if *n* is a perfect number.

    A perfect number equals the sum of its proper divisors.

    Args:
        n: The integer to test.

    Returns:
        True if *n* is perfect, False otherwise.

    Raises:
        TypeError: If *n* is not an int.
        ValueError: If *n* < 1.

    Examples:
        >>> is_perfect_number(6)
        True
        >>> is_perfect_number(28)
        True
        >>> is_perfect_number(12)
        False
    """
    n = _require_int(n, "n")
    if n < 1:
        raise ValueError("Perfect number check is only defined for integers >= 1")
    return _proper_divisor_sum(n) == n


def is_abundant(n: int) -> bool:
    """Return True if *n* is an abundant number.

    An abundant number's proper divisor sum exceeds *n*.

    Args:
        n: The integer to test.

    Returns:
        True if *n* is abundant, False otherwise.

    Raises:
        TypeError: If *n* is not an int.
        ValueError: If *n* < 1.

    Examples:
        >>> is_abundant(12)
        True
        >>> is_abundant(6)
        False
    """
    n = _require_int(n, "n")
    if n < 1:
        raise ValueError("Abundant number check is only defined for integers >= 1")
    return _proper_divisor_sum(n) > n


def is_deficient(n: int) -> bool:
    """Return True if *n* is a deficient number.

    A deficient number's proper divisor sum is less than *n*.

    Args:
        n: The integer to test.

    Returns:
        True if *n* is deficient, False otherwise.

    Raises:
        TypeError: If *n* is not an int.
        ValueError: If *n* < 1.

    Examples:
        >>> is_deficient(8)
        True
        >>> is_deficient(6)
        False
    """
    n = _require_int(n, "n")
    if n < 1:
        raise ValueError("Deficient number check is only defined for integers >= 1")
    return _proper_divisor_sum(n) < n


def isqrt(n: int) -> int:
    """Return the integer square root of the non-negative integer *n*.

    Args:
        n: A non-negative integer.

    Returns:
        The largest integer whose square is less than or equal to *n*.

    Raises:
        TypeError: If *n* is not an int (including ``bool``).
        ValueError: If *n* is negative.

    Examples:
        >>> isqrt(9)
        3
        >>> isqrt(10)
        3
        >>> isqrt(0)
        0
    """
    import math as _math

    n = _require_int(n, "n")
    if n < 0:
        raise ValueError("isqrt is only defined for non-negative integers")
    return _math.isqrt(n)


def cbrt(x: int | float) -> float:
    """Return the cube root of *x*.

    Args:
        x: A real number (int or float).

    Returns:
        The real cube root of *x* as a float.

    Raises:
        TypeError: If *x* is not an int or float (including ``bool``).
        ValueError: If *x* is ``NaN`` or infinite.

    Examples:
        >>> cbrt(8)
        2.0
        >>> round(cbrt(-27), 10)
        -3.0
        >>> cbrt(0)
        0.0
        >>> round(cbrt(10), 10)
        2.15443469
    """
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise TypeError(f"x must be an int or float, got {type(x).__name__}")
    _require_finite(x, "x")
    return math.cbrt(x)


def ceil(x: int | float) -> int:
    """Return the ceiling of *x* as an int.

    The ceiling is the smallest integer greater than or equal to *x*.

    Args:
        x: A real number (int or float).

    Returns:
        The ceiling of *x* as an int.

    Raises:
        TypeError: If *x* is not an int or float (including ``bool``).
        ValueError: If *x* is ``NaN`` or infinite.

    Examples:
        >>> ceil(1.2)
        2
        >>> ceil(-1.2)
        -1
        >>> ceil(5)
        5
    """
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise TypeError(f"x must be an int or float, got {type(x).__name__}")
    _require_finite(x, "x")
    return math.ceil(x)


def floor(x: int | float) -> int:
    """Return the floor of *x* as an int.

    The floor is the largest integer less than or equal to *x*.

    Args:
        x: A real number (int or float).

    Returns:
        The floor of *x* as an int.

    Raises:
        TypeError: If *x* is not an int or float (including ``bool``).
        ValueError: If *x* is ``NaN`` or infinite.

    Examples:
        >>> floor(1.2)
        1
        >>> floor(-1.2)
        -2
        >>> floor(5)
        5
    """
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise TypeError(f"x must be an int or float, got {type(x).__name__}")
    _require_finite(x, "x")
    return math.floor(x)


def isclose(a: float, b: float, *, rel_tol: float = 1e-09, abs_tol: float = 0.0) -> bool:
    """Return True if *a* and *b* are close to each other.

    Determines whether two floating-point values are close in value,
    using relative and absolute tolerances.

    Args:
        a: First value.
        b: Second value.
        rel_tol: Relative tolerance (default 1e-09).
        abs_tol: Absolute tolerance (default 0.0).

    Returns:
        True if the values are close, False otherwise.

    Raises:
        TypeError: If any argument is not a number (including ``bool``).
        ValueError: If any argument is ``NaN`` or infinite, or if tolerances are negative.

    Examples:
        >>> isclose(1.0, 1.0)
        True
        >>> isclose(1.0, 1.000000001)
        False
        >>> isclose(1.0, 1.1)
        False
        >>> isclose(1e10, 1e10 + 1)
        True
        >>> isclose(1e10, 1e10 + 1, rel_tol=1e-8)
        True
        >>> isclose(0.0, 1e-10, abs_tol=1e-9)
        True
    """
    for name, value in (("a", a), ("b", b), ("rel_tol", rel_tol), ("abs_tol", abs_tol)):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} must be a number, got {type(value).__name__}")
        _require_finite(value, name)
    if rel_tol < 0 or abs_tol < 0:
        raise ValueError("tolerances must be non-negative")
    return math.isclose(a, b, rel_tol=rel_tol, abs_tol=abs_tol)


def isfinite(x: int | float) -> bool:
    """Return True if *x* is a finite number.

    Args:
        x: A number to check.

    Returns:
        True if *x* is neither ``NaN`` nor infinite, False otherwise.

    Raises:
        TypeError: If *x* is not an int or float (including ``bool``).

    Examples:
        >>> isfinite(1.0)
        True
        >>> isfinite(0)
        True
        >>> isfinite(float('inf'))
        False
        >>> isfinite(float('-inf'))
        False
        >>> isfinite(float('nan'))
        False
    """
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise TypeError(f"x must be an int or float, got {type(x).__name__}")
    return math.isfinite(x)


def isinf(x: int | float) -> bool:
    """Return True if *x* is positive or negative infinity.

    Args:
        x: A number to check.

    Returns:
        True if *x* is infinite, False otherwise.

    Raises:
        TypeError: If *x* is not an int or float (including ``bool``).

    Examples:
        >>> isinf(float('inf'))
        True
        >>> isinf(float('-inf'))
        True
        >>> isinf(1.0)
        False
        >>> isinf(float('nan'))
        False
    """
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise TypeError(f"x must be an int or float, got {type(x).__name__}")
    return math.isinf(x)


def isnan(x: int | float) -> bool:
    """Return True if *x* is a NaN (Not a Number).

    Args:
        x: A number to check.

    Returns:
        True if *x* is ``NaN``, False otherwise.

    Raises:
        TypeError: If *x* is not an int or float (including ``bool``).

    Examples:
        >>> isnan(float('nan'))
        True
        >>> isnan(1.0)
        False
        >>> isnan(float('inf'))
        False
    """
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise TypeError(f"x must be an int or float, got {type(x).__name__}")
    return math.isnan(x)


def copysign(x: int | float, y: int | float) -> float:
    """Return a float with the magnitude of *x* and the sign of *y*.

    Args:
        x: The value whose magnitude is used.
        y: The value whose sign is used.

    Returns:
        A float with the magnitude of *x* and the sign of *y*.

    Raises:
        TypeError: If either argument is not an int or float (including ``bool``).
        ValueError: If either argument is ``NaN`` or infinite.

    Examples:
        >>> copysign(1.0, -2.0)
        -1.0
        >>> copysign(-3.5, 2.0)
        3.5
        >>> copysign(5, -1)
        -5.0
    """
    for name, value in (("x", x), ("y", y)):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} must be an int or float, got {type(value).__name__}")
        _require_finite(value, name)
    return math.copysign(x, y)


def degrees(x: int | float) -> float:
    """Convert angle *x* from radians to degrees.

    Args:
        x: Angle in radians.

    Returns:
        Angle in degrees.

    Raises:
        TypeError: If *x* is not an int or float (including ``bool``).
        ValueError: If *x* is ``NaN`` or infinite.

    Examples:
        >>> degrees(0)
        0.0
        >>> degrees(math.pi / 2)
        90.0
        >>> degrees(math.pi)
        180.0
    """
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise TypeError(f"x must be an int or float, got {type(x).__name__}")
    _require_finite(x, "x")
    return math.degrees(x)


def radians(x: int | float) -> float:
    """Convert angle *x* from degrees to radians.

    Args:
        x: Angle in degrees.

    Returns:
        Angle in radians.

    Raises:
        TypeError: If *x* is not an int or float (including ``bool``).
        ValueError: If *x* is ``NaN`` or infinite.

    Examples:
        >>> radians(0)
        0.0
        >>> radians(90)
        1.5707963267948966
        >>> radians(180)
        3.141592653589793
    """
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise TypeError(f"x must be an int or float, got {type(x).__name__}")
    _require_finite(x, "x")
    return math.radians(x)


def fsum(values: List[int | float]) -> float:
    """Return an accurate floating-point sum of *values*.

    Unlike the built-in ``sum``, this uses a high-precision algorithm
    that avoids loss of precision when summing many floats.

    Args:
        values: A list of ints or floats.

    Returns:
        The sum as a float.

    Raises:
        TypeError: If *values* is not a list or contains a non-numeric entry.
        ValueError: If any float entry is ``NaN`` or infinite.

    Examples:
        >>> fsum([0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1])
        1.0
        >>> fsum([1e20, 1, -1e20])
        1.0
        >>> fsum([])
        0.0
    """
    if not isinstance(values, list):
        raise TypeError(f"values must be a list, got {type(values).__name__}")
    for index, value in enumerate(values):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(
                f"values[{index}] must be an int or float, got {type(value).__name__}"
            )
        _require_finite(value, f"values[{index}]")
    return math.fsum(values)


def sumprod(p: List[int | float], q: List[int | float]) -> float:
    """Return the sum of products of corresponding elements from *p* and *q*.

    Equivalent to ``sum(x * y for x, y in zip(p, q))`` but computed
    with higher precision using ``math.fsum`` internally.

    Args:
        p: First list of numbers.
        q: Second list of numbers.

    Returns:
        The sum of products as a float.

    Raises:
        TypeError: If either argument is not a list or contains a non-numeric entry.
        ValueError: If the lists have different lengths or any float is ``NaN`` or infinite.

    Examples:
        >>> sumprod([1, 2, 3], [4, 5, 6])
        32.0
        >>> sumprod([], [])
        0.0
    """
    for name, seq in (("p", p), ("q", q)):
        if not isinstance(seq, list):
            raise TypeError(f"{name} must be a list, got {type(seq).__name__}")
        for index, value in enumerate(seq):
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise TypeError(
                    f"{name}[{index}] must be an int or float, got {type(value).__name__}"
                )
            _require_finite(value, f"{name}[{index}]")
    if len(p) != len(q):
        raise ValueError("p and q must have the same length")
    return float(math.sumprod(p, q))  # type: ignore[attr-defined]


def remainder(x: int | float, y: int | float) -> float:
    """Return the IEEE 754 remainder of *x* divided by *y*.

    The result has the same sign as *x* and magnitude less than
    ``abs(y) / 2``. This differs from the ``%`` operator.

    Args:
        x: Dividend.
        y: Divisor.

    Returns:
        The IEEE 754 remainder.

    Raises:
        TypeError: If either argument is not an int or float (including ``bool``).
        ValueError: If either argument is ``NaN`` or infinite, or if *y* is zero.

    Examples:
        >>> remainder(5, 2)
        1.0
        >>> remainder(5.5, 2)
        -0.5
        >>> remainder(-5, 2)
        -1.0
    """
    for name, value in (("x", x), ("y", y)):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} must be an int or float, got {type(value).__name__}")
        _require_finite(value, name)
    if y == 0:
        raise ValueError("remainder divisor cannot be zero")
    return math.remainder(x, y)


def nextafter(x: int | float, y: int | float) -> float:
    """Return the next representable floating-point value after *x* towards *y*.

    Args:
        x: Starting value.
        y: Direction value.

    Returns:
        The next float after *x* in the direction of *y*.

    Raises:
        TypeError: If either argument is not an int or float (including ``bool``).
        ValueError: If either argument is ``NaN`` or infinite.

    Examples:
        >>> nextafter(0, 1) > 0
        True
        >>> nextafter(1, 0) < 1
        True
        >>> nextafter(0, -1) < 0
        True
    """
    for name, value in (("x", x), ("y", y)):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} must be an int or float, got {type(value).__name__}")
        _require_finite(value, name)
    return math.nextafter(x, y)


def ulp(x: int | float) -> float:
    """Return the value of the least significant bit of *x*.

    This is the spacing between *x* and the next representable float
    in the direction of positive infinity.

    Args:
        x: A finite float or int.

    Returns:
        The ULP (Unit in the Last Place) of *x* as a float.

    Raises:
        TypeError: If *x* is not an int or float (including ``bool``).
        ValueError: If *x* is ``NaN`` or infinite.

    Examples:
        >>> ulp(1.0) > 0
        True
        >>> ulp(0.0) > 0
        True
        >>> ulp(1.0) == ulp(2.0) / 2
        True
    """
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise TypeError(f"x must be an int or float, got {type(x).__name__}")
    _require_finite(x, "x")
    return math.ulp(x)


def exp(x: int | float) -> float:
    """Return e raised to the power of *x*.

    This mirrors :func:`math.exp`.

    Args:
        x: The exponent (a real number).

    Returns:
        e raised to the power of *x*.

    Raises:
        TypeError: If *x* is not an int or float (including ``bool``).
        ValueError: If *x* is ``NaN`` or infinite, or if the result overflows.

    Examples:
        >>> exp(0)
        1.0
        >>> round(exp(1), 5)
        2.71828
        >>> round(exp(-1), 5)
        0.36788
    """
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise TypeError(f"x must be an int or float, got {type(x).__name__}")
    _require_finite(x, "x")
    try:
        return math.exp(x)
    except OverflowError:
        raise ValueError("result is too large to represent as a finite float")


def expm1(x: int | float) -> float:
    """Return ``e**x - 1`` computed accurately for small *x*.

    This mirrors :func:`math.expm1`.

    Args:
        x: The exponent (a real number).

    Returns:
        ``e**x - 1``.

    Raises:
        TypeError: If *x* is not an int or float (including ``bool``).
        ValueError: If *x* is ``NaN`` or infinite.

    Examples:
        >>> expm1(0)
        0.0
        >>> round(expm1(1), 5)
        1.71828
        >>> expm1(-1) < 0
        True
    """
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise TypeError(f"x must be an int or float, got {type(x).__name__}")
    _require_finite(x, "x")
    return math.expm1(x)


def exp2(x: int | float) -> float:
    """Return ``2`` raised to the power of *x*.

    This mirrors :func:`math.exp2`.

    Args:
        x: The exponent (a real number).

    Returns:
        ``2`` raised to the power of *x*.

    Raises:
        TypeError: If *x* is not an int or float (including ``bool``).
        ValueError: If *x* is ``NaN`` or infinite.

    Examples:
        >>> exp2(0)
        1.0
        >>> exp2(3)
        8.0
        >>> round(exp2(0.5), 6)
        1.414214
        >>> round(exp2(-2), 6)
        0.25
    """
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise TypeError(f"x must be an int or float, got {type(x).__name__}")
    _require_finite(x, "x")
    return math.exp2(x)


def log(x: int | float, base: int | float | None = None) -> float:
    """Return the logarithm of *x* to the given *base*.

    When *base* is not given, returns the natural logarithm of *x*. This
    mirrors :func:`math.log`.

    Args:
        x: The value (must be positive).
        base: The logarithm base (must be positive and not 1).

    Returns:
        The logarithm of *x*.

    Raises:
        TypeError: If *x* or *base* is not a real number (including ``bool``).
        ValueError: If *x* is not positive, *base* is not positive, *base* is
            1, or any argument is ``NaN`` or infinite.

    Examples:
        >>> log(1)
        0.0
        >>> round(log(math.e), 10)
        1.0
        >>> log(100, 10)
        2.0
        >>> round(log(8, 2), 10)
        3.0
    """
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise TypeError(f"x must be a real number, got {type(x).__name__}")
    _require_finite(x, "x")
    if x <= 0:
        raise ValueError("math domain error: log of a non-positive number")
    if base is None:
        return math.log(x)
    if isinstance(base, bool) or not isinstance(base, (int, float)):
        raise TypeError(f"base must be a real number, got {type(base).__name__}")
    _require_finite(base, "base")
    if base <= 0:
        raise ValueError("math domain error: log base must be positive")
    if base == 1:
        raise ValueError("math domain error: log base cannot be 1")
    return math.log(x, base)


def log1p(x: int | float) -> float:
    """Return the natural logarithm of ``1 + x`` accurately for small *x*.

    This mirrors :func:`math.log1p`.

    Args:
        x: A real number greater than -1.

    Returns:
        The natural logarithm of ``1 + x``.

    Raises:
        TypeError: If *x* is not an int or float (including ``bool``).
        ValueError: If *x* is ``NaN``, infinite, or less than or equal to -1.

    Examples:
        >>> log1p(0)
        0.0
        >>> round(log1p(1), 5)
        0.69315
        >>> round(log1p(-0.5), 5)
        -0.69315
    """
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise TypeError(f"x must be an int or float, got {type(x).__name__}")
    _require_finite(x, "x")
    if x <= -1:
        raise ValueError("math domain error: log1p of a value <= -1")
    return math.log1p(x)


def log10(x: int | float) -> float:
    """Return the base-10 logarithm of *x*.

    This mirrors :func:`math.log10`.

    Args:
        x: A positive real number.

    Returns:
        The base-10 logarithm of *x*.

    Raises:
        TypeError: If *x* is not an int or float (including ``bool``).
        ValueError: If *x* is not positive or is ``NaN`` or infinite.

    Examples:
        >>> log10(1)
        0.0
        >>> log10(10)
        1.0
        >>> log10(100)
        2.0
    """
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise TypeError(f"x must be an int or float, got {type(x).__name__}")
    _require_finite(x, "x")
    if x <= 0:
        raise ValueError("math domain error: log10 of a non-positive number")
    return math.log10(x)


def log2(x: int | float) -> float:
    """Return the base-2 logarithm of *x*.

    This mirrors :func:`math.log2`.

    Args:
        x: A positive real number.

    Returns:
        The base-2 logarithm of *x*.

    Raises:
        TypeError: If *x* is not an int or float (including ``bool``).
        ValueError: If *x* is not positive or is ``NaN`` or infinite.

    Examples:
        >>> log2(1)
        0.0
        >>> log2(2)
        1.0
        >>> log2(8)
        3.0
    """
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise TypeError(f"x must be an int or float, got {type(x).__name__}")
    _require_finite(x, "x")
    if x <= 0:
        raise ValueError("math domain error: log2 of a non-positive number")
    return math.log2(x)


def pow(x: int | float, y: int | float) -> float:
    """Return *x* raised to the power *y*.

    This mirrors :func:`math.pow`, always returning a float.

    Args:
        x: The base.
        y: The exponent.

    Returns:
        *x* raised to the power *y*.

    Raises:
        TypeError: If *x* or *y* is not a real number (including ``bool``).
        ValueError: If either argument is ``NaN`` or infinite, or if the
            result is not a real number (e.g. a negative base with a
            non-integer exponent).

    Examples:
        >>> pow(2, 3)
        8.0
        >>> pow(4, 0.5)
        2.0
        >>> pow(9, 0.5)
        3.0
    """
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise TypeError(f"x must be a real number, got {type(x).__name__}")
    if isinstance(y, bool) or not isinstance(y, (int, float)):
        raise TypeError(f"y must be a real number, got {type(y).__name__}")
    _require_finite(x, "x")
    _require_finite(y, "y")
    return math.pow(x, y)


def sqrt(x: int | float) -> float:
    """Return the square root of *x*.

    This mirrors :func:`math.sqrt`.

    Args:
        x: A non-negative real number.

    Returns:
        The square root of *x*.

    Raises:
        TypeError: If *x* is not an int or float (including ``bool``).
        ValueError: If *x* is negative or is ``NaN`` or infinite.

    Examples:
        >>> sqrt(0)
        0.0
        >>> sqrt(4)
        2.0
        >>> round(sqrt(2), 5)
        1.41421
    """
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise TypeError(f"x must be an int or float, got {type(x).__name__}")
    _require_finite(x, "x")
    if x < 0:
        raise ValueError("math domain error: sqrt of a negative number")
    return math.sqrt(x)


def erf(x: int | float) -> float:
    """Return the error function of *x*.

    This mirrors :func:`math.erf`. The error function is defined for every
    real number and equals ``2/sqrt(pi)`` times the integral of ``exp(-t**2)``
    from ``0`` to *x*; it is the cumulative distribution of the standard
    normal distribution up to a scale factor.

    Args:
        x: A real number.

    Returns:
        The error function of *x* as a float.

    Raises:
        TypeError: If *x* is not an int or float (including ``bool``).
        ValueError: If *x* is ``NaN`` or infinite.

    Examples:
        >>> erf(0)
        0.0
        >>> round(erf(1), 6)
        0.842701
        >>> round(erf(-1), 6)
        -0.842701
    """
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise TypeError(f"x must be an int or float, got {type(x).__name__}")
    _require_finite(x, "x")
    return math.erf(x)


def erfc(x: int | float) -> float:
    """Return the complementary error function of *x*.

    This mirrors :func:`math.erfc`. It satisfies
    ``erfc(x) == 1 - erf(x)`` and is defined for every real number; the
    stdlib implementation avoids the loss of precision that ``1 - erf(x)``
    suffers for large *x*.

    Args:
        x: A real number.

    Returns:
        The complementary error function of *x* as a float.

    Raises:
        TypeError: If *x* is not an int or float (including ``bool``).
        ValueError: If *x* is ``NaN`` or infinite.

    Examples:
        >>> erfc(0)
        1.0
        >>> round(erfc(1), 6)
        0.157299
        >>> round(erfc(-1), 6)
        1.842701
    """
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise TypeError(f"x must be an int or float, got {type(x).__name__}")
    _require_finite(x, "x")
    return math.erfc(x)


def gamma(x: int | float) -> float:
    """Return the gamma function of *x*.

    This mirrors :func:`math.gamma`. The gamma function extends the factorial
    to real numbers via ``gamma(n) == (n - 1)!`` for positive integers.

    Args:
        x: A real number that is not a non-positive integer.

    Returns:
        The gamma function of *x* as a float.

    Raises:
        TypeError: If *x* is not an int or float (including ``bool``).
        ValueError: If *x* is ``NaN`` or infinite, is a non-positive integer
            (a pole of the gamma function), or if the result overflows.

    Examples:
        >>> gamma(5)
        24.0
        >>> round(gamma(0.5), 6)
        1.772454
        >>> gamma(1)
        1.0
    """
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise TypeError(f"x must be an int or float, got {type(x).__name__}")
    _require_finite(x, "x")
    try:
        return math.gamma(x)
    except OverflowError:
        raise ValueError("result is too large to represent as a finite float")


def lgamma(x: int | float) -> float:
    """Return the natural logarithm of the absolute value of the gamma function.

    This mirrors :func:`math.lgamma`. It is defined for every real number
    except the non-positive integers and is numerically stable for large *x*.

    Args:
        x: A real number that is not a non-positive integer.

    Returns:
        ``log(abs(gamma(x)))`` as a float.

    Raises:
        TypeError: If *x* is not an int or float (including ``bool``).
        ValueError: If *x* is ``NaN`` or infinite, or is a non-positive integer.

    Examples:
        >>> lgamma(1)
        0.0
        >>> round(lgamma(5), 6)
        3.178054
        >>> round(lgamma(0.5), 6)
        0.572365
    """
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise TypeError(f"x must be an int or float, got {type(x).__name__}")
    _require_finite(x, "x")
    return math.lgamma(x)


def atan2(y: int | float, x: int | float) -> float:
    """Return the arc tangent of ``y / x`` in radians.

    This mirrors :func:`math.atan2`. Unlike :func:`math.atan` of the quotient,
    it uses the signs of both arguments to place the result in the correct
    quadrant; the result lies in the range ``[-pi, pi]``.

    Args:
        y: The numerator (the vertical coordinate).
        x: The denominator (the horizontal coordinate).

    Returns:
        The angle in radians between the positive *x* axis and the point
        ``(x, y)``.

    Raises:
        TypeError: If either argument is not an int or float (including ``bool``).
        ValueError: If either argument is ``NaN`` or infinite.

    Examples:
        >>> atan2(0, 1)
        0.0
        >>> round(atan2(1, 1), 6)
        0.785398
        >>> round(atan2(1, 0), 6)
        1.570796
    """
    for name, value in (("y", y), ("x", x)):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} must be an int or float, got {type(value).__name__}")
        _require_finite(value, name)
    return math.atan2(y, x)


def fmod(x: int | float, y: int | float) -> float:
    """Return the floating-point remainder of *x* divided by *y*.

    This mirrors :func:`math.fmod`. The result keeps the sign of *x*, which
    differs from the ``%`` operator for negative operands.

    Args:
        x: Dividend.
        y: Divisor.

    Returns:
        The floating-point remainder with the sign of *x*.

    Raises:
        TypeError: If either argument is not an int or float (including ``bool``).
        ValueError: If either argument is ``NaN`` or infinite, or if *y* is zero.

    Examples:
        >>> fmod(5, 2)
        1.0
        >>> fmod(-5, 2)
        -1.0
        >>> fmod(5.5, 2)
        1.5
    """
    for name, value in (("x", x), ("y", y)):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} must be an int or float, got {type(value).__name__}")
        _require_finite(value, name)
    if y == 0:
        raise ValueError("fmod divisor cannot be zero")
    return math.fmod(x, y)


def sin(x: int | float) -> float:
    """Return the sine of *x* radians.

    This mirrors :func:`math.sin`.

    Args:
        x: An angle in radians.

    Returns:
        The sine of *x* as a float.

    Raises:
        TypeError: If *x* is not an int or float (including ``bool``).
        ValueError: If *x* is ``NaN`` or infinite.

    Examples:
        >>> sin(0)
        0.0
        >>> round(sin(math.pi / 2), 6)
        1.0
    """
    return math.sin(_require_real(x, "x"))


def cos(x: int | float) -> float:
    """Return the cosine of *x* radians.

    This mirrors :func:`math.cos`.

    Args:
        x: An angle in radians.

    Returns:
        The cosine of *x* as a float.

    Raises:
        TypeError: If *x* is not an int or float (including ``bool``).
        ValueError: If *x* is ``NaN`` or infinite.

    Examples:
        >>> cos(0)
        1.0
        >>> round(cos(math.pi), 6)
        -1.0
    """
    return math.cos(_require_real(x, "x"))


def tan(x: int | float) -> float:
    """Return the tangent of *x* radians.

    This mirrors :func:`math.tan`.

    Args:
        x: An angle in radians.

    Returns:
        The tangent of *x* as a float.

    Raises:
        TypeError: If *x* is not an int or float (including ``bool``).
        ValueError: If *x* is ``NaN`` or infinite.

    Examples:
        >>> tan(0)
        0.0
        >>> round(tan(math.pi / 4), 6)
        1.0
    """
    return math.tan(_require_real(x, "x"))


def asin(x: int | float) -> float:
    """Return the arc sine of *x* in radians.

    This mirrors :func:`math.asin`.

    Args:
        x: A number in the closed interval ``[-1, 1]``.

    Returns:
        The arc sine of *x* in radians, in ``[-pi / 2, pi / 2]``.

    Raises:
        TypeError: If *x* is not an int or float (including ``bool``).
        ValueError: If *x* is ``NaN`` or infinite, or outside ``[-1, 1]``.

    Examples:
        >>> asin(0)
        0.0
        >>> round(asin(0.5), 6)
        0.523599
    """
    return math.asin(_require_real(x, "x"))


def acos(x: int | float) -> float:
    """Return the arc cosine of *x* in radians.

    This mirrors :func:`math.acos`.

    Args:
        x: A number in the closed interval ``[-1, 1]``.

    Returns:
        The arc cosine of *x* in radians, in ``[0, pi]``.

    Raises:
        TypeError: If *x* is not an int or float (including ``bool``).
        ValueError: If *x* is ``NaN`` or infinite, or outside ``[-1, 1]``.

    Examples:
        >>> acos(1)
        0.0
        >>> round(acos(0.5), 6)
        1.047198
    """
    return math.acos(_require_real(x, "x"))


def atan(x: int | float) -> float:
    """Return the arc tangent of *x* in radians.

    This mirrors :func:`math.atan`.

    Args:
        x: A real number.

    Returns:
        The arc tangent of *x* in radians, in ``[-pi / 2, pi / 2]``.

    Raises:
        TypeError: If *x* is not an int or float (including ``bool``).
        ValueError: If *x* is ``NaN`` or infinite.

    Examples:
        >>> atan(0)
        0.0
        >>> round(atan(1), 6)
        0.785398
    """
    return math.atan(_require_real(x, "x"))


def sinh(x: int | float) -> float:
    """Return the hyperbolic sine of *x*.

    This mirrors :func:`math.sinh`.

    Args:
        x: A real number.

    Returns:
        The hyperbolic sine of *x* as a float.

    Raises:
        TypeError: If *x* is not an int or float (including ``bool``).
        ValueError: If *x* is ``NaN`` or infinite.

    Examples:
        >>> sinh(0)
        0.0
        >>> round(sinh(1), 6)
        1.175201
    """
    return math.sinh(_require_real(x, "x"))


def cosh(x: int | float) -> float:
    """Return the hyperbolic cosine of *x*.

    This mirrors :func:`math.cosh`.

    Args:
        x: A real number.

    Returns:
        The hyperbolic cosine of *x* as a float.

    Raises:
        TypeError: If *x* is not an int or float (including ``bool``).
        ValueError: If *x* is ``NaN`` or infinite.

    Examples:
        >>> cosh(0)
        1.0
        >>> round(cosh(1), 6)
        1.543081
    """
    return math.cosh(_require_real(x, "x"))


def tanh(x: int | float) -> float:
    """Return the hyperbolic tangent of *x*.

    This mirrors :func:`math.tanh`.

    Args:
        x: A real number.

    Returns:
        The hyperbolic tangent of *x* as a float.

    Raises:
        TypeError: If *x* is not an int or float (including ``bool``).
        ValueError: If *x* is ``NaN`` or infinite.

    Examples:
        >>> tanh(0)
        0.0
        >>> round(tanh(1), 6)
        0.761594
    """
    return math.tanh(_require_real(x, "x"))


def asinh(x: int | float) -> float:
    """Return the inverse hyperbolic sine of *x*.

    This mirrors :func:`math.asinh`.

    Args:
        x: A real number.

    Returns:
        The inverse hyperbolic sine of *x* as a float.

    Raises:
        TypeError: If *x* is not an int or float (including ``bool``).
        ValueError: If *x* is ``NaN`` or infinite.

    Examples:
        >>> asinh(0)
        0.0
        >>> round(asinh(1), 6)
        0.881374
    """
    return math.asinh(_require_real(x, "x"))


def acosh(x: int | float) -> float:
    """Return the inverse hyperbolic cosine of *x*.

    This mirrors :func:`math.acosh`.

    Args:
        x: A real number greater than or equal to 1.

    Returns:
        The inverse hyperbolic cosine of *x* as a float.

    Raises:
        TypeError: If *x* is not an int or float (including ``bool``).
        ValueError: If *x* is ``NaN`` or infinite, or less than 1.

    Examples:
        >>> acosh(1)
        0.0
        >>> round(acosh(2), 6)
        1.316958
    """
    return math.acosh(_require_real(x, "x"))


def atanh(x: int | float) -> float:
    """Return the inverse hyperbolic tangent of *x*.

    This mirrors :func:`math.atanh`.

    Args:
        x: A real number in the open interval ``(-1, 1)``.

    Returns:
        The inverse hyperbolic tangent of *x* as a float.

    Raises:
        TypeError: If *x* is not an int or float (including ``bool``).
        ValueError: If *x* is ``NaN`` or infinite, or outside ``(-1, 1)``.

    Examples:
        >>> atanh(0)
        0.0
        >>> round(atanh(0.5), 6)
        0.549306
    """
    return math.atanh(_require_real(x, "x"))


def fabs(x: int | float) -> float:
    """Return the absolute value of *x* as a float.

    This mirrors :func:`math.fabs`.

    Args:
        x: A real number.

    Returns:
        The absolute value of *x* as a float.

    Raises:
        TypeError: If *x* is not an int or float (including ``bool``).
        ValueError: If *x* is ``NaN`` or infinite.

    Examples:
        >>> fabs(-3.5)
        3.5
        >>> fabs(2)
        2.0
    """
    return math.fabs(_require_real(x, "x"))


def trunc(x: int | float) -> int:
    """Return the integer part of *x*, truncating toward zero.

    This mirrors :func:`math.trunc`.

    Args:
        x: A real number.

    Returns:
        The truncated integer value of *x*.

    Raises:
        TypeError: If *x* is not an int or float (including ``bool``).
        ValueError: If *x* is ``NaN`` or infinite.

    Examples:
        >>> trunc(3.7)
        3
        >>> trunc(-3.7)
        -3
    """
    return math.trunc(_require_real(x, "x"))


def frexp(x: int | float) -> tuple[float, int]:
    """Return the mantissa and exponent of *x* as ``(m, e)``.

    This mirrors :func:`math.frexp`. The pair satisfies ``x == m * 2 ** e``
    with ``0.5 <= abs(m) < 1`` (or ``m == 0.0`` when *x* is zero).

    Args:
        x: A real number.

    Returns:
        A ``(mantissa, exponent)`` tuple.

    Raises:
        TypeError: If *x* is not an int or float (including ``bool``).
        ValueError: If *x* is ``NaN`` or infinite.

    Examples:
        >>> frexp(3.0)
        (0.75, 2)
        >>> frexp(0.0)
        (0.0, 0)
    """
    return math.frexp(_require_real(x, "x"))


def ldexp(x: int | float, i: int) -> float:
    """Return ``x * (2 ** i)``.

    This mirrors :func:`math.ldexp` and is the inverse of :func:`frexp`.

    Args:
        x: A real number.
        i: An integer exponent.

    Returns:
        ``x`` scaled by ``2 ** i`` as a float.

    Raises:
        TypeError: If *x* is not an int or float (including ``bool``), or if
            *i* is not an int.
        ValueError: If *x* is ``NaN`` or infinite.

    Examples:
        >>> ldexp(3.0, 2)
        12.0
        >>> ldexp(1.0, -1)
        0.5
    """
    x = _require_real(x, "x")
    i = _require_int(i, "i")
    return math.ldexp(x, i)


def modf(x: int | float) -> tuple[float, float]:
    """Return the fractional and integer parts of *x*.

    This mirrors :func:`math.modf`. Both parts carry the sign of *x* and are
    returned as floats.

    Args:
        x: A real number.

    Returns:
        A ``(fractional, integer)`` tuple.

    Raises:
        TypeError: If *x* is not an int or float (including ``bool``).
        ValueError: If *x* is ``NaN`` or infinite.

    Examples:
        >>> modf(3.5)
        (0.5, 3.0)
        >>> modf(-3.5)
        (-0.5, -3.0)
    """
    return math.modf(_require_real(x, "x"))


def prod(values: Iterable[int | float], *, start: int | float = 1) -> int | float:
    """Return the product of the numbers in *values*.

    This mirrors :func:`math.prod` (Python 3.8+). The product of an empty
    iterable is *start* (defaulting to ``1``).

    Args:
        values: An iterable of real numbers.
        start: The starting value of the product (default: ``1``).

    Returns:
        The product of *values*, starting from *start*.

    Raises:
        TypeError: If *values* is not iterable, if *start* is not an int or
            float (including ``bool``), or if any element is not an int or
            float.
        ValueError: If *start* or any element is ``NaN`` or infinite.

    Examples:
        >>> prod([1, 2, 3, 4])
        24
        >>> prod((), start=10)
        10
        >>> prod([], start=7)
        7
        >>> prod([2.5, 4.0])
        10.0
    """
    try:
        iterator = iter(values)
    except TypeError:
        raise TypeError(f"values must be iterable, got {type(values).__name__}")
    if isinstance(start, bool) or not isinstance(start, (int, float)):
        raise TypeError(f"start must be an int or float, got {type(start).__name__}")
    _require_finite(start, "start")
    result = start
    for index, value in enumerate(iterator):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(
                f"values[{index}] must be an int or float, got {type(value).__name__}"
            )
        _require_finite(value, f"values[{index}]")
        result *= value
    return result


def comb(n: int, k: int) -> int:
    """Return the number of ways to choose *k* items from *n* items.

    This mirrors :func:`math.comb` (Python 3.8+). Order does not matter and
    items are not repeated.

    Args:
        n: The total number of items. Must be a non-negative int.
        k: The number of items to choose. Must be a non-negative int.

    Returns:
        The number of combinations, i.e. ``n choose k``.

    Raises:
        TypeError: If *n* or *k* is not an int.
        ValueError: If *n* or *k* is negative, or if *k* is greater than *n*.

    Examples:
        >>> comb(10, 3)
        120
        >>> comb(5, 5)
        1
        >>> comb(5, 0)
        1
    """
    _require_int(n, "n")
    _require_int(k, "k")
    if n < 0 or k < 0:
        raise ValueError("n and k must be non-negative")
    if k > n:
        raise ValueError("k must not be greater than n")
    return math.comb(n, k)


def perm(n: int, k: int | None = None) -> int:
    """Return the number of ways to choose *k* items from *n* items in order.

    This mirrors :func:`math.perm` (Python 3.8+). When *k* is ``None`` it
    defaults to *n*, returning ``n!``.

    Args:
        n: The total number of items. Must be a non-negative int.
        k: The number of items to choose. Must be a non-negative int not
            greater than *n*. Defaults to *n*.

    Returns:
        The number of permutations.

    Raises:
        TypeError: If *n* or *k* is not an int.
        ValueError: If *n* or *k* is negative, or if *k* is greater than *n*.

    Examples:
        >>> perm(10, 3)
        720
        >>> perm(5, 5)
        120
        >>> perm(5)
        120
    """
    _require_int(n, "n")
    if k is None:
        k = n
    else:
        _require_int(k, "k")
    if n < 0 or k < 0:
        raise ValueError("n and k must be non-negative")
    if k > n:
        raise ValueError("k must not be greater than n")
    return math.perm(n, k)


def fma(x: int | float, y: int | float, z: int | float) -> float:
    """Return ``x * y + z`` computed as a fused multiply-add.

    The result is computed with a single rounding, avoiding the loss of
    precision that can occur when the intermediate product is rounded.

    Args:
        x: The first multiplicand.
        y: The second multiplicand.
        z: The value added to the product.

    Returns:
        The fused multiply-add result as a float.

    Raises:
        TypeError: If any argument is not an int or float (including bool).
        ValueError: If any argument is ``NaN`` or infinite.

    Examples:
        >>> fma(2.0, 3.0, 4.0)
        10.0
        >>> fma(1.0, 2.0, 3.0) == 1.0 * 2.0 + 3.0
        True
    """
    for name, value in (("x", x), ("y", y), ("z", z)):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} must be an int or float, got {type(value).__name__}")
        _require_finite(value, name)
    return x * y + z
