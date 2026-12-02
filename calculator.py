import math

__all__ = [
    "add",
    "abs_difference",
    "subtract",
    "multiply",
    "divide",
    "modulo",
    "floor_divide",
    "power",
    "sqrt",
    "negate",
    "absolute",
    "clamp",
    "reciprocal",
    "percentage",
    "average_of_two",
    "round_to",
    "factorial",
    "gcd",
    "lcm",
    "is_even",
    "is_odd",
    "is_prime",
    "prime_factors",
    "combination",
    "permutation",
    "mod_pow",
    "sign",
    "is_perfect_square",
    "is_perfect_cube",
    "is_power_of_two",
    "is_coprime",
    "hypotenuse",
    "distance",
]


def _require_finite(value: float, name: str) -> None:
    """Validate that *value* is a finite number (rejects NaN and ±inf)."""
    if isinstance(value, float) and (math.isnan(value) or math.isinf(value)):
        raise ValueError(f"{name} must be a finite number")


def add(a: float, b: float) -> float:
    """Return the sum of a and b.

    Raises:
        TypeError: If either argument is not a real number (int or float).
        ValueError: If either argument is NaN or infinite.
    """
    if (
        isinstance(a, bool)
        or isinstance(b, bool)
        or not isinstance(a, (int, float))
        or not isinstance(b, (int, float))
    ):
        raise TypeError("a and b must be real numbers")
    _require_finite(a, "a")
    _require_finite(b, "b")
    return a + b


def abs_difference(a: float, b: float) -> float:
    """Return the absolute difference |a - b|.

    Args:
        a: The first number.
        b: The second number.

    Raises:
        TypeError: If either argument is not a real number (int or float).

    Examples:
        >>> abs_difference(5, 3)
        2
        >>> abs_difference(3, 5)
        2
        >>> abs_difference(-2, -5)
        3
    """
    if (
        isinstance(a, bool)
        or isinstance(b, bool)
        or not isinstance(a, (int, float))
        or not isinstance(b, (int, float))
    ):
        raise TypeError("a and b must be real numbers")
    _require_finite(a, "a")
    _require_finite(b, "b")
    return abs(a - b)


def subtract(a: float, b: float) -> float:
    """Return the difference of a and b.

    Raises:
        TypeError: If either argument is not a real number (int or float).
        ValueError: If either argument is NaN or infinite.
    """
    if (
        isinstance(a, bool)
        or isinstance(b, bool)
        or not isinstance(a, (int, float))
        or not isinstance(b, (int, float))
    ):
        raise TypeError("a and b must be real numbers")
    _require_finite(a, "a")
    _require_finite(b, "b")
    return a - b


def multiply(a: float, b: float) -> float:
    """Return the product of a and b.

    Raises:
        TypeError: If either argument is not a real number (int or float).
        ValueError: If either argument is NaN or infinite.
    """
    if (
        isinstance(a, bool)
        or isinstance(b, bool)
        or not isinstance(a, (int, float))
        or not isinstance(b, (int, float))
    ):
        raise TypeError("a and b must be real numbers")
    _require_finite(a, "a")
    _require_finite(b, "b")
    return a * b


def divide(a: float, b: float) -> float:
    """Return the quotient of a and b.

    Raises:
        TypeError: If either argument is not a real number (int or float).
        ValueError: If b is zero or either argument is NaN or infinite,
            or if the result is too large to represent as a finite float.
    """
    if (
        isinstance(a, bool)
        or isinstance(b, bool)
        or not isinstance(a, (int, float))
        or not isinstance(b, (int, float))
    ):
        raise TypeError("a and b must be real numbers")
    _require_finite(a, "a")
    _require_finite(b, "b")
    if b == 0:
        raise ValueError("Cannot divide by zero.")
    try:
        return a / b
    except OverflowError:
        raise ValueError("result is too large to represent as a finite float")


def modulo(a: float, b: float) -> float:
    """Return the remainder of a divided by b.

    Raises:
        TypeError: If either argument is not a real number (int or float).
        ValueError: If b is zero or either argument is NaN or infinite.
    """
    if (
        isinstance(a, bool)
        or isinstance(b, bool)
        or not isinstance(a, (int, float))
        or not isinstance(b, (int, float))
    ):
        raise TypeError("a and b must be real numbers")
    _require_finite(a, "a")
    _require_finite(b, "b")
    if b == 0:
        raise ValueError("Cannot divide by zero.")
    return a % b


def floor_divide(a: float, b: float) -> float:
    """Return the floor division of a by b.

    Raises:
        TypeError: If either argument is not a real number (int or float).
        ValueError: If b is zero or either argument is NaN or infinite.
    """
    if (
        isinstance(a, bool)
        or isinstance(b, bool)
        or not isinstance(a, (int, float))
        or not isinstance(b, (int, float))
    ):
        raise TypeError("a and b must be real numbers")
    _require_finite(a, "a")
    _require_finite(b, "b")
    if b == 0:
        raise ValueError("Cannot divide by zero.")
    return a // b


def power(a: float, b: float) -> float:
    """Return a raised to the power b.

    Raises:
        TypeError: If either argument is not a real number (int or float)
            or is a bool.
        ValueError: If *a* is NaN or infinite, or *b* is NaN or infinite,
            or if *a* is negative and *b* is not an integer,
            or if *a* is zero and *b* is negative,
            or if the result is too large to represent as a finite float.
    """
    if (
        isinstance(a, bool)
        or isinstance(b, bool)
        or not isinstance(a, (int, float))
        or not isinstance(b, (int, float))
    ):
        raise TypeError("a and b must be real numbers")
    if isinstance(a, float) and (math.isnan(a) or math.isinf(a)):
        raise ValueError("a must be a finite number")
    if isinstance(b, float) and (math.isnan(b) or math.isinf(b)):
        raise ValueError("b must be a finite number")
    if a < 0 and not (isinstance(b, int) or (isinstance(b, float) and b.is_integer())):
        raise ValueError("negative base requires an integer exponent")
    if a == 0 and b < 0:
        raise ValueError("zero base cannot be raised to a negative power")
    try:
        return float(a**b)
    except OverflowError:
        raise ValueError("result is too large to represent as a finite float")


def sqrt(a: float) -> float:
    """Return the square root of a.

    Raises:
        TypeError: If a is not a real number (int or float).
        ValueError: If a is negative, or if the result is too large to
            represent as a finite float.
    """
    if isinstance(a, bool) or not isinstance(a, (int, float)):
        raise TypeError("a must be a real number")
    if isinstance(a, float) and (math.isnan(a) or math.isinf(a)):
        raise ValueError("a must be a finite number")
    if a < 0:
        raise ValueError("Cannot take square root of negative number.")
    try:
        return float(a**0.5)
    except OverflowError:
        raise ValueError("result is too large to represent as a finite float")


def negate(a: float) -> float:
    """Return the negation of a.

    Raises:
        TypeError: If a is not a real number (int or float).
        ValueError: If a is NaN or infinite.
    """
    if isinstance(a, bool) or not isinstance(a, (int, float)):
        raise TypeError("a must be a real number")
    _require_finite(a, "a")
    return -a


def absolute(a: float) -> float:
    """Return the absolute value of a.

    Raises:
        TypeError: If a is not a real number (int or float).
        ValueError: If a is NaN or infinite.
    """
    if isinstance(a, bool) or not isinstance(a, (int, float)):
        raise TypeError("a must be a real number")
    _require_finite(a, "a")
    return abs(a)


def clamp(value: float, low: float, high: float) -> float:
    """Clamp value to the inclusive range [low, high].

    Raises:
        TypeError: If any argument is not a real number (int or float).
        ValueError: If low > high, or if any argument is NaN or infinite.
    """
    if (
        isinstance(value, bool)
        or isinstance(low, bool)
        or isinstance(high, bool)
        or not isinstance(value, (int, float))
        or not isinstance(low, (int, float))
        or not isinstance(high, (int, float))
    ):
        raise TypeError("value, low, and high must be real numbers")
    # Guard each NaN check with ``isinstance(..., float)``: ``math.isnan``
    # raises ``OverflowError`` for an int too large to convert to a float (for
    # example ``10 ** 400``), which is a valid real endpoint. ``_require_finite``
    # below already guards the finiteness check the same way; this explicit NaN
    # check only adds a combined error message, so it must not crash on a huge
    # int before ``_require_finite`` runs.
    if (
        (isinstance(value, float) and math.isnan(value))
        or (isinstance(low, float) and math.isnan(low))
        or (isinstance(high, float) and math.isnan(high))
    ):
        raise ValueError("value, low, and high must not be NaN")
    _require_finite(value, "value")
    _require_finite(low, "low")
    _require_finite(high, "high")
    if low > high:
        raise ValueError("low must not exceed high.")
    return max(low, min(high, value))


def reciprocal(x: float) -> float:
    """Return 1/x.

    Raises:
        TypeError: If x is not a real number (int or float).
        ValueError: If x is zero, NaN, infinite, or if the result is too
            large to represent as a finite float.
    """
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise TypeError("x must be a real number")
    _require_finite(x, "x")
    if x == 0:
        raise ValueError("Cannot divide by zero")
    try:
        return float(1.0 / x)
    except OverflowError:
        raise ValueError("result is too large to represent as a finite float")


def percentage(value: float, percent: float) -> float:
    """Return (value * percent) / 100.

    Raises:
        TypeError: If value or percent is not a real number (int or float).
        ValueError: If value or percent is NaN or infinite, or if the result
            is too large to represent as a finite float.
    """
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("value must be a real number")
    if isinstance(percent, bool) or not isinstance(percent, (int, float)):
        raise TypeError("percent must be a real number")
    _require_finite(value, "value")
    _require_finite(percent, "percent")
    try:
        return float((value * percent) / 100.0)
    except OverflowError:
        raise ValueError("result is too large to represent as a finite float")


def average_of_two(a: float, b: float) -> float:
    """Return the average of a and b.

    Raises:
        TypeError: If either argument is not a real number (int or float).
        ValueError: If either argument is NaN or infinite, or if the result
            is too large to represent as a finite float.
    """
    if (
        isinstance(a, bool)
        or isinstance(b, bool)
        or not isinstance(a, (int, float))
        or not isinstance(b, (int, float))
    ):
        raise TypeError("a and b must be real numbers")
    _require_finite(a, "a")
    _require_finite(b, "b")
    try:
        return float((a + b) / 2.0)
    except OverflowError:
        raise ValueError("result is too large to represent as a finite float")


def round_to(value: float, places: int = 0) -> float:
    """Round a value to the given number of decimal places.

    Uses banker's rounding (round-half-to-even), matching Python's built-in
    :func:`round`.

    Args:
        value: The value to round.
        places: The number of decimal places. Must be non-negative.

    Returns:
        The rounded value.

    Raises:
        TypeError: If *value* is not a real number (int or float) or *places*
            is not an int.
        ValueError: If *places* is negative, or if the result is too large
            to represent as a finite float.

    Examples:
        >>> round_to(2.5)
        2.0
        >>> round_to(3.5)
        4.0
        >>> round_to(3.14159, 2)
        3.14
    """
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("value must be a real number")
    _require_finite(value, "value")
    if isinstance(places, bool) or not isinstance(places, int):
        raise TypeError(f"places must be an int, got {type(places).__name__}")
    if places < 0:
        raise ValueError("places must be non-negative")
    try:
        return float(round(value, places))
    except OverflowError:
        raise ValueError("result is too large to represent as a finite float")


def factorial(n: int) -> int:
    """Return n factorial (n!).

    Args:
        n: The non-negative integer to compute factorial of.

    Returns:
        The factorial of n as an integer.

    Raises:
        TypeError: If *n* is not an int.
        ValueError: If *n* is negative.

    Examples:
        >>> factorial(0)
        1
        >>> factorial(5)
        120
        >>> factorial(3)
        6
    """
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("n must be an int")
    if n < 0:
        raise ValueError("n must be non-negative")
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result


def gcd(a: int, b: int) -> int:
    """Return the greatest common divisor of a and b.

    Uses Euclid's algorithm. Both numbers must be integers; only
    non-negative results are returned (gcd(0,0) returns 0).

    Args:
        a: The first integer.
        b: The second integer.

    Returns:
        The greatest common divisor of |a| and |b|.

    Raises:
        TypeError: If *a* or *b* is not an int (bools rejected).
        ValueError: If either value is negative.
    """
    if isinstance(a, bool) or isinstance(b, bool):
        raise TypeError("a and b must be ints")
    if not isinstance(a, int) or not isinstance(b, int):
        raise TypeError("a and b must be ints")
    if a < 0 or b < 0:
        raise ValueError("a and b must be non-negative")
    a_abs = abs(a)
    b_abs = abs(b)
    while b_abs:
        a_abs, b_abs = b_abs, a_abs % b_abs
    return a_abs


def lcm(a: int, b: int) -> int:
    """Return the least common multiple of a and b.

    Both numbers must be integers and non-negative.

    Args:
        a: The first integer.
        b: The second integer.

    Returns:
        The least common multiple of a and b.

    Raises:
        TypeError: If *a* or *b* is not an int (bools rejected).
        ValueError: If either value is negative.
    """
    if isinstance(a, bool) or isinstance(b, bool):
        raise TypeError("a and b must be ints")
    if not isinstance(a, int) or not isinstance(b, int):
        raise TypeError("a and b must be ints")
    if a < 0 or b < 0:
        raise ValueError("a and b must be non-negative")
    if a == 0 or b == 0:
        return 0
    return abs(a * b) // gcd(a, b)


def is_even(value: int) -> bool:
    """Return True if value is an even integer.

    Args:
        value: The integer to test.

    Returns:
        True if value is even.

    Raises:
        TypeError: If value is not an int (bools rejected).
    """
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("value must be an int")
    return value % 2 == 0


def is_odd(value: int) -> bool:
    """Return True if value is an odd integer.

    Args:
        value: The integer to test.

    Returns:
        True if value is odd.

    Raises:
        TypeError: If value is not an int (bools rejected).
    """
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("value must be an int")
    return value % 2 != 0


def combination(n: int, k: int) -> int:
    """Return the number of combinations of *n* items taken *k* at a time.

    This is C(n, k) = n! / (k! * (n - k)!).
    """
    if isinstance(n, bool) or isinstance(k, bool):
        raise TypeError("n and k must be ints")
    if not isinstance(n, int) or not isinstance(k, int):
        raise TypeError("n and k must be ints")
    if n < 0:
        raise ValueError("n must be non-negative")
    if k < 0:
        raise ValueError("k must be non-negative")
    if k > n:
        raise ValueError("k must not be greater than n")
    k_small = min(k, n - k)
    numerator = 1
    denominator = 1
    for i in range(n - k_small + 1, n + 1):
        numerator *= i
    for i in range(1, k_small + 1):
        denominator *= i
    return numerator // denominator


def permutation(n: int, k: int) -> int:
    """Return the number of permutations of *n* items taken *k* at a time.

    This is P(n, k) = n! / (n - k)!.
    """
    if isinstance(n, bool) or isinstance(k, bool):
        raise TypeError("n and k must be ints")
    if not isinstance(n, int) or not isinstance(k, int):
        raise TypeError("n and k must be ints")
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


# Deterministic Miller-Rabin witness bases proven correct for all n < 2^64.
# (Jim Sinclair, 2011; see OEIS A014233 / deterministic Miller-Rabin sets.)
_MILLER_RABIN_BASES: tuple[int, ...] = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def is_prime(n: int) -> bool:
    """Return True if n is a prime number.

    Uses a deterministic Miller-Rabin test with the witness set proven correct
    for every integer below 2^64. This avoids the false positives a
    single-base test produces (for example, 2047 = 23 * 89 is a strong
    pseudoprime to base 2).

    Args:
        n: The integer to test.

    Returns:
        True if n is prime.

    Raises:
        TypeError: If n is not an int.
        ValueError: If n is less than 2.

    Examples:
        >>> is_prime(2)
        True
        >>> is_prime(7)
        True
        >>> is_prime(4)
        False
        >>> is_prime(2047)
        False
    """
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("n must be an int")
    if n < 2:
        raise ValueError("n must be >= 2")
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    d = n - 1
    r = 0
    while d % 2 == 0:
        d //= 2
        r += 1
    for a in _MILLER_RABIN_BASES:
        if a % n == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    return True


def prime_factors(n: int) -> list[int]:
    """Return the prime factors of n in non-decreasing order.

    Uses trial division: extract every factor of 2, then try odd candidates
    up to the square root of the remaining value. Any leftover greater than 1
    is itself prime and is appended last.

    Args:
        n: The integer to factorize. Must be >= 2.

    Returns:
        A list of prime factors whose product is n.

    Raises:
        TypeError: If n is not an int.
        ValueError: If n is less than 2.

    Examples:
        >>> prime_factors(12)
        [2, 2, 3]
        >>> prime_factors(17)
        [17]
        >>> prime_factors(100)
        [2, 2, 5, 5]
        >>> prime_factors(2)
        [2]
    """
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("n must be an int")
    if n < 2:
        raise ValueError("n must be >= 2")
    factors: list[int] = []
    remainder = n
    candidate = 2
    while candidate * candidate <= remainder:
        while remainder % candidate == 0:
            factors.append(candidate)
            remainder //= candidate
        candidate += 1 if candidate == 2 else 2
    if remainder > 1:
        factors.append(remainder)
    return factors


def mod_pow(base: int, exp: int, mod: int) -> int:
    """Return (base ** exp) mod mod.

    Raises:
        TypeError: If base, exp, or mod are not ints.
        ValueError: If exp is negative or mod <= 0.
    """
    if isinstance(base, bool) or isinstance(exp, bool) or isinstance(mod, bool):
        raise TypeError("base, exp, and mod must be ints")
    if not isinstance(base, int) or not isinstance(exp, int) or not isinstance(mod, int):
        raise TypeError("base, exp, and mod must be ints")
    if exp < 0:
        raise ValueError("exp must be non-negative")
    if mod <= 0:
        raise ValueError("mod must be positive")
    return pow(base, exp, mod)


def sign(x: float) -> int:
    """Return the sign of a number: -1 if negative, 0 if zero, 1 if positive.

    Args:
        x: The number to check.

    Raises:
        TypeError: If x is not a real number (int or float) or is a bool.
        ValueError: If x is NaN, which has no sign.

    Examples:
        >>> sign(5)
        1
        >>> sign(-3)
        -1
        >>> sign(0)
        0
    """
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise TypeError("x must be a real number")
    # Guard the NaN check with ``isinstance(x, float)``: ``math.isnan`` raises
    # ``OverflowError`` for an int too large to convert to a float (for example
    # ``10 ** 400``), which is a valid real number whose sign is well defined.
    # Every other numeric helper in this module already guards the check this
    # way (see ``_require_finite``); ``sign`` was the outlier that leaked the
    # undocumented ``OverflowError``.
    if isinstance(x, float) and math.isnan(x):
        raise ValueError("x must not be NaN")
    if x > 0:
        return 1
    if x < 0:
        return -1
    return 0


def is_power_of_two(n: int) -> bool:
    """Return True if n is a power of two.

    Args:
        n: The integer to check.

    Raises:
        TypeError: If n is not an int or is a bool.
    """
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("n must be an int")
    if n < 1:
        return False
    return (n & (n - 1)) == 0


def is_perfect_square(n: int) -> bool:
    """Return True if n is a perfect square.

    Args:
        n: The integer to check.

    Raises:
        TypeError: If n is not an int or is a bool.
        ValueError: If n is negative.
    """
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("n must be an int")
    if n < 0:
        raise ValueError("n must be non-negative")
    root = math.isqrt(n)
    return root * root == n


def is_perfect_cube(n: int) -> bool:
    """Return True if n is a perfect cube.

    A perfect cube is an integer that is the cube of an integer (e.g. 0, 1,
    8, 27, 64). Negative integers are supported: ``-8`` is a perfect cube
    because ``(-2)**3 == -8``.

    Args:
        n: The integer to test.

    Returns:
        True if n is a perfect cube, False otherwise.

    Raises:
        TypeError: If n is not an int.

    Examples:
        >>> is_perfect_cube(0)
        True
        >>> is_perfect_cube(1)
        True
        >>> is_perfect_cube(27)
        True
        >>> is_perfect_cube(26)
        False
        >>> is_perfect_cube(-8)
        True
    """
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("n must be an int")
    magnitude = abs(n)
    if magnitude < 2:
        return True
    # Exact integer cube root via Newton's method. A float ``n ** (1/3)``
    # estimate loses precision for large integers and overflows for values too
    # large to convert to float.
    root = 1 << ((magnitude.bit_length() + 2) // 3)
    while True:
        nxt = (2 * root + magnitude // (root * root)) // 3
        if nxt >= root:
            break
        root = nxt
    return root**3 == magnitude


def is_coprime(a: int, b: int) -> bool:
    """Return True if a and b are coprime (gcd is 1).

    Args:
        a: The first integer.
        b: The second integer.

    Raises:
        TypeError: If *a* or *b* is not an int (bools rejected).
        ValueError: If either value is negative.
    """
    if isinstance(a, bool) or isinstance(b, bool):
        raise TypeError("a and b must be ints")
    if not isinstance(a, int) or not isinstance(b, int):
        raise TypeError("a and b must be ints")
    if a < 0 or b < 0:
        raise ValueError("a and b must be non-negative")
    return gcd(a, b) == 1


def hypotenuse(a: float, b: float) -> float:
    """Return the hypotenuse of a right triangle with legs a and b.

    Args:
        a: Length of first leg.
        b: Length of second leg.

    Returns:
        sqrt(a^2 + b^2).

    Uses :func:`math.hypot`, which rescales internally so that large but
    finite legs (for example ``1e200``) do not overflow the intermediate
    ``a * a + b * b`` to infinity.

    Raises:
        TypeError: If a or b is not a real number or is a bool.
        ValueError: If a or b is negative, or if the result is too large
            to represent as a finite float.
    """
    if (
        isinstance(a, bool)
        or isinstance(b, bool)
        or not isinstance(a, (int, float))
        or not isinstance(b, (int, float))
    ):
        raise TypeError("a and b must be real numbers")
    if (isinstance(a, float) and (math.isnan(a) or math.isinf(a))) or (
        isinstance(b, float) and (math.isnan(b) or math.isinf(b))
    ):
        raise ValueError("a and b must be finite")
    if a < 0 or b < 0:
        raise ValueError("a and b must be non-negative")
    try:
        return math.hypot(a, b)
    except OverflowError:
        raise ValueError("result is too large to represent as a finite float")


def distance(x1: float, y1: float, x2: float, y2: float) -> float:
    """Return the Euclidean distance between two points.

    Args:
        x1: x-coordinate of the first point.
        y1: y-coordinate of the first point.
        x2: x-coordinate of the second point.
        y2: y-coordinate of the second point.

    Returns:
        sqrt((x2 - x1)^2 + (y2 - y1)^2).

    Uses :func:`math.hypot`, which rescales internally so that large but
    finite coordinate separations (for example ``1e200``) do not overflow the
    intermediate squares to infinity.

    Raises:
        TypeError: If any argument is not a real number or is a bool.
        ValueError: If any argument is not finite, or if the result is too
            large to represent as a finite float.
    """
    for value in (x1, y1, x2, y2):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError("coordinates must be real numbers")
        if isinstance(value, float) and (math.isnan(value) or math.isinf(value)):
            raise ValueError("coordinates must be finite")
    # ``math.hypot`` converts its arguments to float, so an int too large to
    # convert (for example ``10 ** 400``) raises ``OverflowError`` rather than
    # returning ``inf``. Treat that as the documented finite-float contract.
    try:
        return math.hypot(x2 - x1, y2 - y1)
    except OverflowError:
        raise ValueError("result is too large to represent as a finite float")
