"""Tests for math_utils module."""

import math
import unittest

from math_utils import (
    acos,
    acosh,
    asin,
    asinh,
    atan,
    atan2,
    atanh,
    cbrt,
    ceil,
    clamp,
    comb,
    combination,
    copysign,
    cos,
    cosh,
    degrees,
    distance,
    erf,
    erfc,
    exp,
    exp2,
    expm1,
    fabs,
    factorial,
    fibonacci,
    floor,
    fma,
    fmod,
    frexp,
    fsum,
    gamma,
    gcd,
    gcd_many,
    hypot,
    integer_root,
    is_abundant,
    is_composite,
    is_coprime,
    is_cube,
    is_deficient,
    is_even,
    is_fibonacci,
    is_odd,
    is_pentagonal,
    is_perfect_number,
    is_perfect_power,
    is_prime,
    is_square,
    is_triangular,
    isclose,
    isfinite,
    isinf,
    isnan,
    isqrt,
    lcm,
    lcm_many,
    ldexp,
    lgamma,
    log,
    log1p,
    log2,
    log10,
    modf,
    nextafter,
    perm,
    permutation,
    pow,
    prod,
    product,
    radians,
    remainder,
    signum,
    sin,
    sinh,
    sqrt,
    sumprod,
    tan,
    tanh,
    trunc,
    ulp,
)


class TestFactorial(unittest.TestCase):
    def test_factorial_zero(self) -> None:
        self.assertEqual(factorial(0), 1)

    def test_factorial_positive(self) -> None:
        self.assertEqual(factorial(1), 1)
        self.assertEqual(factorial(5), 120)

    def test_factorial_large(self) -> None:
        self.assertEqual(factorial(10), 3628800)
        self.assertEqual(factorial(20), 2432902008176640000)

    def test_factorial_negative_raises(self) -> None:
        with self.assertRaises(ValueError):
            factorial(-1)

    def test_factorial_non_int_raises_type_error(self) -> None:
        with self.assertRaises(TypeError):
            factorial(1.5)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            factorial("5")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            factorial(True)  # type: ignore[arg-type]


class TestFibonacci(unittest.TestCase):
    def test_fibonacci_zero(self) -> None:
        self.assertEqual(fibonacci(0), 0)

    def test_fibonacci_one(self) -> None:
        self.assertEqual(fibonacci(1), 1)

    def test_fibonacci_sequence(self) -> None:
        self.assertEqual(fibonacci(2), 1)
        self.assertEqual(fibonacci(5), 5)
        self.assertEqual(fibonacci(6), 8)
        self.assertEqual(fibonacci(10), 55)

    def test_fibonacci_negative_raises(self) -> None:
        with self.assertRaises(ValueError):
            fibonacci(-1)

    def test_fibonacci_non_int_raises_type_error(self) -> None:
        with self.assertRaises(TypeError):
            fibonacci(1.0)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            fibonacci("5")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            fibonacci(False)  # type: ignore[arg-type]


class TestGCD(unittest.TestCase):
    def test_gcd_basic(self) -> None:
        self.assertEqual(gcd(48, 18), 6)

    def test_gcd_coprime(self) -> None:
        self.assertEqual(gcd(17, 13), 1)

    def test_gcd_same(self) -> None:
        self.assertEqual(gcd(5, 5), 5)

    def test_gcd_with_zero(self) -> None:
        self.assertEqual(gcd(0, 5), 5)
        self.assertEqual(gcd(5, 0), 5)
        self.assertEqual(gcd(0, 0), 0)

    def test_gcd_negative(self) -> None:
        self.assertEqual(gcd(-48, 18), 6)
        self.assertEqual(gcd(48, -18), 6)

    def test_gcd_non_int_raises_type_error(self) -> None:
        with self.assertRaises(TypeError):
            gcd(1.5, 2)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            gcd("48", 18)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            gcd(48, True)  # type: ignore[arg-type]


class TestLCM(unittest.TestCase):
    def test_lcm_basic(self) -> None:
        self.assertEqual(lcm(4, 6), 12)

    def test_lcm_coprime(self) -> None:
        self.assertEqual(lcm(3, 5), 15)

    def test_lcm_zero(self) -> None:
        self.assertEqual(lcm(0, 5), 0)
        self.assertEqual(lcm(5, 0), 0)
        self.assertEqual(lcm(0, 0), 0)

    def test_lcm_negative(self) -> None:
        self.assertEqual(lcm(-4, 6), 12)
        self.assertEqual(lcm(4, -6), 12)

    def test_lcm_non_int_raises_type_error(self) -> None:
        with self.assertRaises(TypeError):
            lcm(1.5, 2)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            lcm("4", 6)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            lcm(4, False)  # type: ignore[arg-type]


class TestGcdMany(unittest.TestCase):
    def test_gcd_many_pair_matches_gcd(self) -> None:
        self.assertEqual(gcd_many(48, 18), gcd(48, 18))
        self.assertEqual(gcd_many(17, 13), gcd(17, 13))

    def test_gcd_many_three_numbers(self) -> None:
        self.assertEqual(gcd_many(48, 18, 30), 6)
        self.assertEqual(gcd_many(12, 18, 24), 6)
        self.assertEqual(gcd_many(7, 13, 17), 1)

    def test_gcd_many_single_number(self) -> None:
        self.assertEqual(gcd_many(12), 12)
        self.assertEqual(gcd_many(7), 7)

    def test_gcd_many_negative_numbers(self) -> None:
        self.assertEqual(gcd_many(-48, 18), 6)
        self.assertEqual(gcd_many(48, -18), 6)
        self.assertEqual(gcd_many(-48, -18), 6)

    def test_gcd_many_no_numbers_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            gcd_many()  # type: ignore[call-arg]

    def test_gcd_many_non_int_raises_type_error(self) -> None:
        with self.assertRaises(TypeError):
            gcd_many(1.5, 2)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            gcd_many(48, "18")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            gcd_many(48, False)  # type: ignore[arg-type]


class TestLcmMany(unittest.TestCase):
    def test_lcm_many_pair_matches_lcm(self) -> None:
        self.assertEqual(lcm_many(4, 6), lcm(4, 6))
        self.assertEqual(lcm_many(3, 5), lcm(3, 5))

    def test_lcm_many_three_numbers(self) -> None:
        self.assertEqual(lcm_many(4, 6, 8), 24)
        self.assertEqual(lcm_many(3, 5, 7), 105)
        self.assertEqual(lcm_many(12, 18, 24), 72)

    def test_lcm_many_single_number(self) -> None:
        self.assertEqual(lcm_many(7), 7)
        self.assertEqual(lcm_many(12), 12)

    def test_lcm_many_zero(self) -> None:
        self.assertEqual(lcm_many(0, 5), 0)
        self.assertEqual(lcm_many(5, 0), 0)
        self.assertEqual(lcm_many(4, 6, 0), 0)

    def test_lcm_many_negative(self) -> None:
        self.assertEqual(lcm_many(-4, 6), 12)
        self.assertEqual(lcm_many(4, -6), 12)
        self.assertEqual(lcm_many(-4, -6), 12)

    def test_lcm_many_no_numbers_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            lcm_many()  # type: ignore[call-arg]

    def test_lcm_many_non_int_raises_type_error(self) -> None:
        with self.assertRaises(TypeError):
            lcm_many(1.5, 2)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            lcm_many(4, "6")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            lcm_many(4, False)  # type: ignore[arg-type]


class TestIsCoprime(unittest.TestCase):
    def test_coprime_pairs(self) -> None:
        self.assertTrue(is_coprime(8, 9))
        self.assertTrue(is_coprime(17, 13))
        self.assertTrue(is_coprime(1, 1))
        self.assertTrue(is_coprime(1, 5))
        self.assertTrue(is_coprime(0, 1))
        self.assertTrue(is_coprime(-8, 9))

    def test_non_coprime_pairs(self) -> None:
        self.assertFalse(is_coprime(12, 18))
        self.assertFalse(is_coprime(7, 7))
        self.assertFalse(is_coprime(6, 9))
        self.assertFalse(is_coprime(0, 5))
        self.assertFalse(is_coprime(0, 0))
        self.assertFalse(is_coprime(-12, 18))

    def test_edge_cases(self) -> None:
        self.assertTrue(is_coprime(1, 0))
        self.assertFalse(is_coprime(2, 4))
        self.assertTrue(is_coprime(2, 3))
        self.assertTrue(is_coprime(14, 25))

    def test_non_int_raises_type_error(self) -> None:
        with self.assertRaises(TypeError):
            is_coprime(1.5, 2)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_coprime("8", 9)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_coprime(8, True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_coprime(None, 9)  # type: ignore[arg-type]


class TestIsPrime(unittest.TestCase):
    def test_prime_numbers(self) -> None:
        self.assertTrue(is_prime(2))
        self.assertTrue(is_prime(3))
        self.assertTrue(is_prime(5))
        self.assertTrue(is_prime(17))

    def test_non_prime_numbers(self) -> None:
        self.assertFalse(is_prime(4))
        self.assertFalse(is_prime(9))
        self.assertFalse(is_prime(15))

    def test_prime_edge_cases(self) -> None:
        with self.assertRaises(ValueError):
            is_prime(1)
        with self.assertRaises(ValueError):
            is_prime(0)
        with self.assertRaises(ValueError):
            is_prime(-7)

    def test_prime_large(self) -> None:
        self.assertTrue(is_prime(9999991))
        self.assertFalse(is_prime(9999993))

    def test_prime_non_int_raises_type_error(self) -> None:
        with self.assertRaises(TypeError):
            is_prime(1.5)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_prime("5")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_prime(True)  # type: ignore[arg-type]


class TestIsComposite(unittest.TestCase):
    def test_composite_numbers(self) -> None:
        self.assertTrue(is_composite(4))
        self.assertTrue(is_composite(6))
        self.assertTrue(is_composite(8))
        self.assertTrue(is_composite(9))
        self.assertTrue(is_composite(10))
        self.assertTrue(is_composite(12))
        self.assertTrue(is_composite(15))
        self.assertTrue(is_composite(100))

    def test_non_composite_numbers(self) -> None:
        self.assertFalse(is_composite(2))
        self.assertFalse(is_composite(3))
        self.assertFalse(is_composite(5))
        self.assertFalse(is_composite(7))
        self.assertFalse(is_composite(11))
        self.assertFalse(is_composite(17))
        self.assertFalse(is_composite(97))

    def test_composite_edge_cases(self) -> None:
        with self.assertRaises(ValueError):
            is_composite(1)
        with self.assertRaises(ValueError):
            is_composite(0)
        with self.assertRaises(ValueError):
            is_composite(-7)

    def test_composite_large(self) -> None:
        self.assertTrue(is_composite(999999))
        self.assertFalse(is_composite(9999991))

    def test_composite_non_int_raises_type_error(self) -> None:
        with self.assertRaises(TypeError):
            is_composite(1.5)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_composite("4")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_composite(True)  # type: ignore[arg-type]


class TestIsSquare(unittest.TestCase):
    def test_perfect_squares(self) -> None:
        self.assertTrue(is_square(0))
        self.assertTrue(is_square(1))
        self.assertTrue(is_square(4))
        self.assertTrue(is_square(9))
        self.assertTrue(is_square(16))
        self.assertTrue(is_square(25))
        self.assertTrue(is_square(100))
        self.assertTrue(is_square(10000))

    def test_non_perfect_squares(self) -> None:
        self.assertFalse(is_square(2))
        self.assertFalse(is_square(3))
        self.assertFalse(is_square(15))
        self.assertFalse(is_square(17))
        self.assertFalse(is_square(99))

    def test_negative_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            is_square(-1)

    def test_non_int_raises_type_error(self) -> None:
        with self.assertRaises(TypeError):
            is_square(1.5)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_square("4")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_square(True)  # type: ignore[arg-type]


class TestClamp(unittest.TestCase):
    def test_clamp_inside_range(self) -> None:
        self.assertEqual(clamp(5, 0, 10), 5)

    def test_clamp_below_range(self) -> None:
        self.assertEqual(clamp(-5, 0, 10), 0)

    def test_clamp_above_range(self) -> None:
        self.assertEqual(clamp(15, 0, 10), 10)

    def test_clamp_at_boundaries(self) -> None:
        self.assertEqual(clamp(0, 0, 10), 0)
        self.assertEqual(clamp(10, 0, 10), 10)

    def test_clamp_floats(self) -> None:
        self.assertAlmostEqual(clamp(2.5, 0.0, 1.0), 1.0)
        self.assertAlmostEqual(clamp(-0.5, 0.0, 1.0), 0.0)
        self.assertAlmostEqual(clamp(0.5, 0.0, 1.0), 0.5)

    def test_clamp_invalid_range(self) -> None:
        with self.assertRaises(ValueError):
            clamp(5, 10, 0)

    def test_clamp_non_number_raises_type_error(self) -> None:
        with self.assertRaises(TypeError):
            clamp("5", 0, 10)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            clamp(5, "0", 10)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            clamp(5, 0, "10")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            clamp(True, 0, 10)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            clamp(5, True, 10)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            clamp(5, 0, False)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            clamp(None, 0, 10)  # type: ignore[arg-type]


class TestIsEven(unittest.TestCase):
    def test_even_ints(self) -> None:
        self.assertTrue(is_even(0))
        self.assertTrue(is_even(2))
        self.assertTrue(is_even(-4))

    def test_odd_ints(self) -> None:
        self.assertFalse(is_even(1))
        self.assertFalse(is_even(3))
        self.assertFalse(is_even(-3))

    def test_non_int_raises_type_error(self) -> None:
        with self.assertRaises(TypeError):
            is_even(1.5)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_even("2")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_even(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_even(False)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_even(None)  # type: ignore[arg-type]


class TestIsOdd(unittest.TestCase):
    def test_odd_ints(self) -> None:
        self.assertTrue(is_odd(1))
        self.assertTrue(is_odd(3))
        self.assertTrue(is_odd(-3))

    def test_even_ints(self) -> None:
        self.assertFalse(is_odd(0))
        self.assertFalse(is_odd(2))
        self.assertFalse(is_odd(-4))

    def test_non_int_raises_type_error(self) -> None:
        with self.assertRaises(TypeError):
            is_odd(1.5)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_odd("2")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_odd(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_odd(False)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_odd(None)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_cube("8")  # type: ignore[arg-type]


class TestIsPerfectPower(unittest.TestCase):
    def test_is_perfect_power_one(self) -> None:
        self.assertTrue(is_perfect_power(1))

    def test_is_perfect_power_squares(self) -> None:
        self.assertTrue(is_perfect_power(4))
        self.assertTrue(is_perfect_power(9))
        self.assertTrue(is_perfect_power(16))
        self.assertTrue(is_perfect_power(25))
        self.assertTrue(is_perfect_power(100))

    def test_is_perfect_power_cubes(self) -> None:
        self.assertTrue(is_perfect_power(8))
        self.assertTrue(is_perfect_power(27))
        self.assertTrue(is_perfect_power(64))
        self.assertTrue(is_perfect_power(1000))

    def test_is_perfect_power_higher_powers(self) -> None:
        self.assertTrue(is_perfect_power(16))   # 2**4
        self.assertTrue(is_perfect_power(81))   # 3**4
        self.assertTrue(is_perfect_power(32))   # 2**5
        self.assertTrue(is_perfect_power(243))  # 3**5
        self.assertTrue(is_perfect_power(1024)) # 2**10

    def test_is_perfect_power_non_powers(self) -> None:
        self.assertFalse(is_perfect_power(2))
        self.assertFalse(is_perfect_power(3))
        self.assertFalse(is_perfect_power(5))
        self.assertFalse(is_perfect_power(6))
        self.assertFalse(is_perfect_power(7))
        self.assertFalse(is_perfect_power(10))
        self.assertFalse(is_perfect_power(15))
        self.assertFalse(is_perfect_power(17))
        self.assertFalse(is_perfect_power(99))

    def test_is_perfect_power_value_error(self) -> None:
        with self.assertRaises(ValueError):
            is_perfect_power(0)
        with self.assertRaises(ValueError):
            is_perfect_power(-1)
        with self.assertRaises(ValueError):
            is_perfect_power(-8)

    def test_is_perfect_power_type_error(self) -> None:
        with self.assertRaises(TypeError):
            is_perfect_power(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_perfect_power(4.0)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_perfect_power("4")  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()


class TestCombination(unittest.TestCase):
    def test_combination_basic(self) -> None:
        self.assertEqual(combination(5, 0), 1)
        self.assertEqual(combination(5, 5), 1)
        self.assertEqual(combination(5, 1), 5)
        self.assertEqual(combination(5, 4), 5)
        self.assertEqual(combination(5, 2), 10)
        self.assertEqual(combination(6, 3), 20)

    def test_combination_large(self) -> None:
        self.assertEqual(combination(10, 3), 120)

    def test_combination_type_errors(self) -> None:
        with self.assertRaises(TypeError):
            combination(5.0, 2)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            combination(5, 2.0)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            combination(True, 2)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            combination(5, False)  # type: ignore[arg-type]

    def test_combination_value_errors(self) -> None:
        with self.assertRaises(ValueError):
            combination(-1, 2)
        with self.assertRaises(ValueError):
            combination(5, -1)
        with self.assertRaises(ValueError):
            combination(2, 3)


class TestPermutation(unittest.TestCase):
    def test_permutation_basic(self) -> None:
        self.assertEqual(permutation(5, 0), 1)
        self.assertEqual(permutation(5, 5), 120)
        self.assertEqual(permutation(5, 1), 5)
        self.assertEqual(permutation(5, 2), 20)
        self.assertEqual(permutation(6, 3), 120)

    def test_permutation_large(self) -> None:
        self.assertEqual(permutation(10, 3), 720)

    def test_permutation_type_errors(self) -> None:
        with self.assertRaises(TypeError):
            permutation(5.0, 2)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            permutation(5, 2.0)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            permutation(True, 2)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            permutation(5, False)  # type: ignore[arg-type]

    def test_permutation_value_errors(self) -> None:
        with self.assertRaises(ValueError):
            permutation(-1, 2)
        with self.assertRaises(ValueError):
            permutation(5, -1)
        with self.assertRaises(ValueError):
            permutation(2, 3)


class TestMathUtilsBoundaries(unittest.TestCase):
    """Additional boundary and type validation tests."""

    def test_factorial_bool_rejected(self):
        with self.assertRaises(TypeError):
            factorial(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            factorial(False)  # type: ignore[arg-type]

    def test_factorial_float_rejected(self):
        with self.assertRaises(TypeError):
            factorial(3.5)  # type: ignore[arg-type]

    def test_fibonacci_bool_rejected(self):
        with self.assertRaises(TypeError):
            fibonacci(True)  # type: ignore[arg-type]

    def test_fibonacci_float_rejected(self):
        with self.assertRaises(TypeError):
            fibonacci(1.0)  # type: ignore[arg-type]

    def test_gcd_bool_rejected(self):
        with self.assertRaises(TypeError):
            gcd(True, 2)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            gcd(2, False)  # type: ignore[arg-type]

    def test_lcm_bool_rejected(self):
        with self.assertRaises(TypeError):
            lcm(True, 3)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            lcm(4, False)  # type: ignore[arg-type]

    def test_is_prime_bool_rejected(self):
        with self.assertRaises(TypeError):
            is_prime(True)  # type: ignore[arg-type]

    def test_is_prime_float_rejected(self):
        with self.assertRaises(TypeError):
            is_prime(2.0)  # type: ignore[arg-type]

    def test_is_composite_bool_rejected(self):
        with self.assertRaises(TypeError):
            is_composite(True)  # type: ignore[arg-type]

    def test_is_square_bool_rejected(self):
        with self.assertRaises(TypeError):
            is_square(False)  # type: ignore[arg-type]

    def test_clamp_bool_rejected(self):
        with self.assertRaises(TypeError):
            clamp(True, 0, 1)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            clamp(0.5, False, 1)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            clamp(0.5, 0, True)  # type: ignore[arg-type]

    def test_clamp_inf_nan(self):
        with self.assertRaises(ValueError):
            clamp(float("inf"), 0, 10)
        with self.assertRaises(ValueError):
            clamp(float("-inf"), 0, 10)
        with self.assertRaises(ValueError):
            clamp(5, float("inf"), 10)
        with self.assertRaises(ValueError):
            clamp(5, 0, float("inf"))
        with self.assertRaises(ValueError):
            clamp(float("nan"), 0, 10)
        with self.assertRaises(ValueError):
            clamp(5, float("nan"), 10)
        with self.assertRaises(ValueError):
            clamp(5, 0, float("nan"))

    def test_clamp_value_errors(self):
        with self.assertRaises(ValueError):
            clamp(5, 10, 0)

    def test_is_even_bool_rejected(self):
        with self.assertRaises(TypeError):
            is_even(True)  # type: ignore[arg-type]

    def test_is_odd_bool_rejected(self):
        with self.assertRaises(TypeError):
            is_odd(False)  # type: ignore[arg-type]

    def test_is_even_odd_values(self):
        self.assertTrue(is_even(0))
        self.assertFalse(is_odd(0))
        self.assertTrue(is_even(-2))
        self.assertTrue(is_odd(-3))
        self.assertFalse(is_even(1))
        self.assertFalse(is_odd(2))

    def test_combination_permutation_boundaries(self):
        self.assertEqual(combination(0, 0), 1)
        self.assertEqual(permutation(0, 0), 1)
        self.assertEqual(combination(5, 0), 1)
        self.assertEqual(combination(5, 5), 1)
        self.assertEqual(permutation(5, 0), 1)
        self.assertEqual(permutation(5, 1), 5)
        self.assertEqual(permutation(5, 5), 120)
        with self.assertRaises(ValueError):
            combination(3, 4)
        with self.assertRaises(ValueError):
            permutation(3, 4)
        with self.assertRaises(ValueError):
            combination(-1, 0)
        with self.assertRaises(ValueError):
            permutation(-1, 0)
        with self.assertRaises(TypeError):
            combination(True, 2)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            permutation(2, False)  # type: ignore[arg-type]

    def test_is_square_boundaries(self):
        self.assertTrue(is_square(0))
        self.assertTrue(is_square(1))
        self.assertTrue(is_square(144))
        self.assertFalse(is_square(2))
        with self.assertRaises(ValueError):
            is_square(-1)  # negative numbers are not perfect squares
        with self.assertRaises(TypeError):
            is_square(4.0)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_square(True)  # type: ignore[arg-type]


class TestMathUtilsBoundariesExtra(unittest.TestCase):
    def test_factorial_bool_rejected(self) -> None:
        with self.assertRaises(TypeError):
            factorial(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            factorial(False)  # type: ignore[arg-type]

    def test_fibonacci_bool_rejected(self) -> None:
        with self.assertRaises(TypeError):
            fibonacci(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            fibonacci(False)  # type: ignore[arg-type]

    def test_gcd_bool_rejected(self) -> None:
        with self.assertRaises(TypeError):
            gcd(True, 5)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            gcd(5, False)  # type: ignore[arg-type]

    def test_lcm_bool_rejected(self) -> None:
        with self.assertRaises(TypeError):
            lcm(True, 6)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            lcm(4, False)  # type: ignore[arg-type]

    def test_is_prime_boundaries(self) -> None:
        self.assertTrue(is_prime(2))
        self.assertTrue(is_prime(3))
        with self.assertRaises(ValueError):
            is_prime(1)
        with self.assertRaises(ValueError):
            is_prime(0)
        with self.assertRaises(ValueError):
            is_prime(-10)
        with self.assertRaises(TypeError):
            is_prime(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_prime(2.0)  # type: ignore[arg-type]

    def test_is_composite_boundaries(self) -> None:
        self.assertTrue(is_composite(4))
        self.assertTrue(is_composite(6))
        self.assertFalse(is_composite(2))
        self.assertFalse(is_composite(3))
        self.assertFalse(is_composite(17))
        with self.assertRaises(ValueError):
            is_composite(1)
        with self.assertRaises(ValueError):
            is_composite(0)
        with self.assertRaises(ValueError):
            is_composite(-4)
        with self.assertRaises(TypeError):
            is_composite(False)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_composite(4.0)  # type: ignore[arg-type]

    def test_is_square_boundaries(self) -> None:
        self.assertTrue(is_square(0))
        self.assertTrue(is_square(1))
        self.assertTrue(is_square(144))
        self.assertFalse(is_square(2))
        self.assertFalse(is_square(10))
        with self.assertRaises(ValueError):
            is_square(-1)
        with self.assertRaises(ValueError):
            is_square(-25)
        with self.assertRaises(TypeError):
            is_square(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_square(16.0)  # type: ignore[arg-type]

    def test_clamp_boundaries(self) -> None:
        self.assertEqual(clamp(5, 0, 10), 5)
        self.assertEqual(clamp(-1, 0, 10), 0)
        self.assertEqual(clamp(11, 0, 10), 10)
        self.assertEqual(clamp(0, 0, 0), 0)
        self.assertEqual(clamp(7.5, 0.0, 10.0), 7.5)
        with self.assertRaises(ValueError):
            clamp(5, 10, 0)
        with self.assertRaises(TypeError):
            clamp(True, 0, 10)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            clamp(5, False, 10)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            clamp(5, 0, None)  # type: ignore[arg-type]

    def test_is_even_odd_boundaries(self) -> None:
        self.assertTrue(is_even(0))
        self.assertTrue(is_even(-2))
        self.assertFalse(is_even(1))
        self.assertTrue(is_odd(1))
        self.assertTrue(is_odd(-3))
        self.assertFalse(is_odd(2))
        with self.assertRaises(TypeError):
            is_even(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_odd(2.0)  # type: ignore[arg-type]

    def test_combination_permutation_boundaries(self) -> None:
        self.assertEqual(combination(4, 0), 1)
        self.assertEqual(combination(4, 4), 1)
        self.assertEqual(combination(5, 2), 10)
        self.assertEqual(permutation(4, 0), 1)
        self.assertEqual(permutation(4, 4), 24)
        self.assertEqual(permutation(5, 2), 20)
        with self.assertRaises(ValueError):
            combination(-1, 2)
        with self.assertRaises(ValueError):
            combination(2, -1)
        with self.assertRaises(ValueError):
            combination(2, 5)
        with self.assertRaises(ValueError):
            permutation(-1, 1)
        with self.assertRaises(ValueError):
            permutation(1, -1)
        with self.assertRaises(ValueError):
            permutation(2, 3)
        with self.assertRaises(TypeError):
            combination(True, 2)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            permutation(5, False)  # type: ignore[arg-type]


class TestIsCube(unittest.TestCase):
    def test_is_cube_zero_and_one(self) -> None:
        self.assertTrue(is_cube(0))
        self.assertTrue(is_cube(1))
        self.assertTrue(is_cube(-1))

    def test_is_cube_positive_cubes(self) -> None:
        self.assertTrue(is_cube(8))
        self.assertTrue(is_cube(27))
        self.assertTrue(is_cube(64))
        self.assertTrue(is_cube(1000))

    def test_is_cube_negative_cubes(self) -> None:
        self.assertTrue(is_cube(-8))
        self.assertTrue(is_cube(-27))
        self.assertTrue(is_cube(-1000))

    def test_is_cube_non_cubes(self) -> None:
        self.assertFalse(is_cube(2))
        self.assertFalse(is_cube(9))
        self.assertFalse(is_cube(26))
        self.assertFalse(is_cube(-26))

    def test_is_cube_large_value(self) -> None:
        self.assertTrue(is_cube(1000000))
        self.assertTrue(is_cube(1073741824))  # 1024**3
        self.assertFalse(is_cube(1073741825))

    def test_is_cube_type_error(self) -> None:
        with self.assertRaises(TypeError):
            is_cube(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_cube(8.0)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_cube("8")  # type: ignore[arg-type]


class TestIsTriangular(unittest.TestCase):
    def test_triangular_values(self) -> None:
        for n in (0, 1, 3, 6, 10, 15, 21, 55):
            self.assertTrue(is_triangular(n))

    def test_non_triangular(self) -> None:
        for n in (2, 4, 5, 7, 11, 12):
            self.assertFalse(is_triangular(n))

    def test_negative_raises(self) -> None:
        with self.assertRaises(ValueError):
            is_triangular(-1)

    def test_type_error(self) -> None:
        with self.assertRaises(TypeError):
            is_triangular(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_triangular(3.0)  # type: ignore[arg-type]


class TestIsPentagonal(unittest.TestCase):
    def test_pentagonal_values(self) -> None:
        for n in (0, 1, 5, 12, 22, 35, 51, 70, 92, 117, 14950, 1499500):
            self.assertTrue(is_pentagonal(n))

    def test_non_pentagonal(self) -> None:
        for n in (2, 3, 4, 6, 7, 8, 9, 10, 11, 13, 14, 15, 100):
            self.assertFalse(is_pentagonal(n))

    def test_negative_raises(self) -> None:
        with self.assertRaises(ValueError):
            is_pentagonal(-1)

    def test_type_error(self) -> None:
        with self.assertRaises(TypeError):
            is_pentagonal(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_pentagonal(3.0)  # type: ignore[arg-type]


class TestIsFibonacci(unittest.TestCase):
    def test_is_fibonacci_zero_and_one(self) -> None:
        self.assertTrue(is_fibonacci(0))
        self.assertTrue(is_fibonacci(1))

    def test_is_fibonacci_sequence(self) -> None:
        for n in (0, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144):
            self.assertTrue(is_fibonacci(n))

    def test_is_fibonacci_non_fibonacci(self) -> None:
        for n in (4, 6, 7, 9, 10, 11, 12, 14, 15, 100):
            self.assertFalse(is_fibonacci(n))

    def test_is_fibonacci_large_value(self) -> None:
        self.assertTrue(is_fibonacci(14930352))  # 36th Fibonacci number
        self.assertTrue(is_fibonacci(701408733))  # 44th Fibonacci number
        self.assertFalse(is_fibonacci(14930353))
        self.assertFalse(is_fibonacci(701408734))

    def test_is_fibonacci_negative_raises(self) -> None:
        with self.assertRaises(ValueError):
            is_fibonacci(-1)
        with self.assertRaises(ValueError):
            is_fibonacci(-13)

    def test_is_fibonacci_type_error(self) -> None:
        with self.assertRaises(TypeError):
            is_fibonacci(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_fibonacci(5.0)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_fibonacci("5")  # type: ignore[arg-type]


class TestIntegerRoot(unittest.TestCase):
    def test_integer_root_basic(self) -> None:
        self.assertEqual(integer_root(0), 0)
        self.assertEqual(integer_root(1), 1)
        self.assertEqual(integer_root(15), 3)
        self.assertEqual(integer_root(16), 4)
        self.assertEqual(integer_root(17), 4)

    def test_integer_root_large(self) -> None:
        self.assertEqual(integer_root(10**12), 10**6)
        self.assertEqual(integer_root(10**12 - 1), 10**6 - 1)

    def test_integer_root_negative_raises(self) -> None:
        with self.assertRaises(ValueError):
            integer_root(-1)
        with self.assertRaises(ValueError):
            integer_root(-100)

    def test_integer_root_type_error(self) -> None:
        with self.assertRaises(TypeError):
            integer_root(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            integer_root(4.0)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            integer_root("4")  # type: ignore[arg-type]


class TestProduct(unittest.TestCase):
    def test_product_empty_is_one(self) -> None:
        self.assertEqual(product([]), 1)

    def test_product_single(self) -> None:
        self.assertEqual(product([5]), 5)

    def test_product_ints(self) -> None:
        self.assertEqual(product([2, 3, 4]), 24)

    def test_product_with_zero(self) -> None:
        self.assertEqual(product([0, 5]), 0)

    def test_product_floats(self) -> None:
        self.assertEqual(product([1.5, 2]), 3.0)

    def test_product_type_errors(self) -> None:
        with self.assertRaises(TypeError):
            product(5)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            product([1, "a"])  # type: ignore[list-item]
        with self.assertRaises(TypeError):
            product([True])  # type: ignore[list-item]

    def test_product_non_finite_raises(self) -> None:
        with self.assertRaises(ValueError):
            product([float("nan")])
        with self.assertRaises(ValueError):
            product([float("inf")])


class TestDistance(unittest.TestCase):
    def test_distance_3_4_5(self) -> None:
        self.assertEqual(distance([0, 0], [3, 4]), 5.0)

    def test_distance_identical_points(self) -> None:
        self.assertEqual(distance([1, 2, 3], [1, 2, 3]), 0.0)

    def test_distance_empty(self) -> None:
        self.assertEqual(distance([], []), 0.0)

    def test_distance_1d(self) -> None:
        self.assertEqual(distance([0], [7]), 7.0)
        self.assertEqual(distance([-2], [2]), 4.0)

    def test_distance_length_mismatch_raises(self) -> None:
        with self.assertRaises(ValueError):
            distance([0, 0], [3])
        with self.assertRaises(ValueError):
            distance([0], [0, 0])

    def test_distance_type_errors(self) -> None:
        with self.assertRaises(TypeError):
            distance(0, [0])  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            distance([0], "ab")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            distance([True], [0])  # type: ignore[list-item]

    def test_distance_non_finite_raises(self) -> None:
        with self.assertRaises(ValueError):
            distance([float("nan")], [0])
        with self.assertRaises(ValueError):
            distance([0], [float("inf")])


class TestHypot(unittest.TestCase):
    def test_hypot_no_args(self) -> None:
        self.assertEqual(hypot(), 0.0)

    def test_hypot_3_4(self) -> None:
        self.assertEqual(hypot(3, 4), 5.0)

    def test_hypot_three_dimensions(self) -> None:
        self.assertEqual(hypot(1, 2, 2), 3.0)

    def test_hypot_single_negative(self) -> None:
        self.assertEqual(hypot(-5), 5.0)

    def test_hypot_type_error(self) -> None:
        with self.assertRaises(TypeError):
            hypot(3, "4")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            hypot(True)  # type: ignore[arg-type]

    def test_hypot_non_finite_raises(self) -> None:
        with self.assertRaises(ValueError):
            hypot(float("inf"))
        with self.assertRaises(ValueError):
            hypot(1, float("nan"))


class TestSignum(unittest.TestCase):
    def test_negative(self) -> None:
        self.assertEqual(signum(-5), -1)

    def test_zero(self) -> None:
        self.assertEqual(signum(0), 0)

    def test_positive(self) -> None:
        self.assertEqual(signum(3.5), 1)

    def test_bool_raises(self) -> None:
        with self.assertRaises(TypeError):
            signum(True)

    def test_non_number_raises(self) -> None:
        with self.assertRaises(TypeError):
            signum("x")  # type: ignore[arg-type]

    def test_nan_raises(self) -> None:
        with self.assertRaises(ValueError):
            signum(float("nan"))


class TestIsPerfectNumber(unittest.TestCase):
    def test_perfect_numbers(self) -> None:
        self.assertTrue(is_perfect_number(6))
        self.assertTrue(is_perfect_number(28))
        self.assertTrue(is_perfect_number(496))

    def test_non_perfect_numbers(self) -> None:
        self.assertFalse(is_perfect_number(12))
        self.assertFalse(is_perfect_number(1))

    def test_invalid_values(self) -> None:
        with self.assertRaises(ValueError):
            is_perfect_number(0)
        with self.assertRaises(ValueError):
            is_perfect_number(-1)
        with self.assertRaises(TypeError):
            is_perfect_number(1.5)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_perfect_number(True)  # type: ignore[arg-type]


class TestIsAbundant(unittest.TestCase):
    def test_abundant_numbers(self) -> None:
        self.assertTrue(is_abundant(12))
        self.assertTrue(is_abundant(24))

    def test_non_abundant_numbers(self) -> None:
        self.assertFalse(is_abundant(6))
        self.assertFalse(is_abundant(1))

    def test_invalid_values(self) -> None:
        with self.assertRaises(ValueError):
            is_abundant(0)
        with self.assertRaises(ValueError):
            is_abundant(-1)
        with self.assertRaises(TypeError):
            is_abundant(1.5)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_abundant(True)  # type: ignore[arg-type]


class TestIsDeficient(unittest.TestCase):
    def test_deficient_numbers(self) -> None:
        self.assertTrue(is_deficient(8))
        self.assertTrue(is_deficient(1))

    def test_non_deficient_numbers(self) -> None:
        self.assertFalse(is_deficient(6))
        self.assertFalse(is_deficient(12))

    def test_invalid_values(self) -> None:
        with self.assertRaises(ValueError):
            is_deficient(0)
        with self.assertRaises(ValueError):
            is_deficient(-1)
        with self.assertRaises(TypeError):
            is_deficient(1.5)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_deficient(True)  # type: ignore[arg-type]


class TestIsqrt(unittest.TestCase):
    def test_basic(self) -> None:
        self.assertEqual(isqrt(9), 3)
        self.assertEqual(isqrt(10), 3)
        self.assertEqual(isqrt(0), 0)

    def test_negative_raises(self) -> None:
        with self.assertRaises(ValueError):
            isqrt(-1)

    def test_non_int_raises(self) -> None:
        with self.assertRaises(TypeError):
            isqrt(1.5)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            isqrt(True)  # type: ignore[arg-type]


class TestCbrt(unittest.TestCase):
    def test_cbrt_positive(self) -> None:
        self.assertEqual(cbrt(8), 2.0)
        self.assertAlmostEqual(cbrt(27), 3.0)
        self.assertAlmostEqual(cbrt(1000), 10.0)
        self.assertAlmostEqual(cbrt(10), 2.15443469, places=8)

    def test_cbrt_negative(self) -> None:
        self.assertAlmostEqual(cbrt(-8), -2.0)
        self.assertAlmostEqual(cbrt(-27), -3.0)
        self.assertAlmostEqual(cbrt(-1000), -10.0)

    def test_cbrt_zero(self) -> None:
        self.assertEqual(cbrt(0), 0.0)

    def test_cbrt_type_error(self) -> None:
        with self.assertRaises(TypeError):
            cbrt(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            cbrt("8")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            cbrt(None)  # type: ignore[arg-type]

    def test_cbrt_non_finite(self) -> None:
        with self.assertRaises(ValueError):
            cbrt(float("inf"))
        with self.assertRaises(ValueError):
            cbrt(float("-inf"))
        with self.assertRaises(ValueError):
            cbrt(float("nan"))


class TestIsclose(unittest.TestCase):
    def test_isclose_equal(self) -> None:
        self.assertTrue(isclose(1.0, 1.0))
        self.assertTrue(isclose(0.0, 0.0))
        self.assertTrue(isclose(-5.0, -5.0))

    def test_isclose_within_tolerance(self) -> None:
        self.assertFalse(isclose(1.0, 1.000000001))
        self.assertTrue(isclose(1e10, 1e10 + 1, rel_tol=1e-8))
        self.assertTrue(isclose(0.0, 1e-10, abs_tol=1e-9))

    def test_isclose_outside_tolerance(self) -> None:
        self.assertFalse(isclose(1.0, 1.1))
        self.assertTrue(isclose(1e10, 1e10 + 1))

    def test_isclose_custom_tolerances(self) -> None:
        self.assertTrue(isclose(100, 101, rel_tol=0.02))
        self.assertFalse(isclose(100, 101, rel_tol=0.005))
        self.assertTrue(isclose(0.0, 0.001, abs_tol=0.01))
        self.assertFalse(isclose(0.0, 0.001, abs_tol=0.0005))

    def test_isclose_type_error(self) -> None:
        with self.assertRaises(TypeError):
            isclose("1", 1)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            isclose(1, True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            isclose(1, 1, rel_tol="0.1")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            isclose(1, 1, abs_tol=None)  # type: ignore[arg-type]

    def test_isclose_negative_tolerance_raises(self) -> None:
        with self.assertRaises(ValueError):
            isclose(1, 1, rel_tol=-0.1)
        with self.assertRaises(ValueError):
            isclose(1, 1, abs_tol=-0.1)

    def test_isclose_non_finite(self) -> None:
        with self.assertRaises(ValueError):
            isclose(float("inf"), 1)
        with self.assertRaises(ValueError):
            isclose(1, float("nan"))
        with self.assertRaises(ValueError):
            isclose(float("-inf"), float("-inf"))


class TestIsfinite(unittest.TestCase):
    def test_finite_values(self) -> None:
        self.assertTrue(isfinite(0))
        self.assertTrue(isfinite(1.5))
        self.assertTrue(isfinite(-100))
        self.assertTrue(isfinite(0.0))

    def test_infinite_values(self) -> None:
        self.assertFalse(isfinite(float("inf")))
        self.assertFalse(isfinite(float("-inf")))

    def test_nan(self) -> None:
        self.assertFalse(isfinite(float("nan")))

    def test_type_error(self) -> None:
        with self.assertRaises(TypeError):
            isfinite(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            isfinite("1")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            isfinite(None)  # type: ignore[arg-type]


class TestIsinf(unittest.TestCase):
    def test_infinite_values(self) -> None:
        self.assertTrue(isinf(float("inf")))
        self.assertTrue(isinf(float("-inf")))

    def test_finite_values(self) -> None:
        self.assertFalse(isinf(0))
        self.assertFalse(isinf(1.5))
        self.assertFalse(isinf(-100))

    def test_nan(self) -> None:
        self.assertFalse(isinf(float("nan")))

    def test_type_error(self) -> None:
        with self.assertRaises(TypeError):
            isinf(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            isinf("1")  # type: ignore[arg-type]


class TestIsnan(unittest.TestCase):
    def test_nan(self) -> None:
        self.assertTrue(isnan(float("nan")))

    def test_finite_values(self) -> None:
        self.assertFalse(isnan(0))
        self.assertFalse(isnan(1.5))
        self.assertFalse(isnan(-100))

    def test_infinite(self) -> None:
        self.assertFalse(isnan(float("inf")))
        self.assertFalse(isnan(float("-inf")))

    def test_type_error(self) -> None:
        with self.assertRaises(TypeError):
            isnan(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            isnan("1")  # type: ignore[arg-type]


class TestCopysign(unittest.TestCase):
    def test_copysign_basic(self) -> None:
        self.assertEqual(copysign(1.0, -2.0), -1.0)
        self.assertEqual(copysign(-3.5, 2.0), 3.5)
        self.assertEqual(copysign(5, -1), -5.0)
        self.assertEqual(copysign(-5, -1), -5.0)
        self.assertEqual(copysign(5, 1), 5.0)

    def test_copysign_zero(self) -> None:
        self.assertEqual(copysign(0.0, -1), -0.0)
        self.assertEqual(copysign(-0.0, 1), 0.0)

    def test_copysign_type_error(self) -> None:
        with self.assertRaises(TypeError):
            copysign("1", 1)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            copysign(1, True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            copysign(True, 1)  # type: ignore[arg-type]

    def test_copysign_non_finite(self) -> None:
        with self.assertRaises(ValueError):
            copysign(float("inf"), 1)
        with self.assertRaises(ValueError):
            copysign(1, float("nan"))
        with self.assertRaises(ValueError):
            copysign(float("-inf"), 1)


class TestDegrees(unittest.TestCase):
    def test_degrees_basic(self) -> None:
        self.assertEqual(degrees(0), 0.0)
        self.assertAlmostEqual(degrees(math.pi / 2), 90.0)
        self.assertAlmostEqual(degrees(math.pi), 180.0)
        self.assertAlmostEqual(degrees(2 * math.pi), 360.0)

    def test_degrees_negative(self) -> None:
        self.assertAlmostEqual(degrees(-math.pi / 2), -90.0)

    def test_degrees_type_error(self) -> None:
        with self.assertRaises(TypeError):
            degrees(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            degrees("1")  # type: ignore[arg-type]

    def test_degrees_non_finite(self) -> None:
        with self.assertRaises(ValueError):
            degrees(float("inf"))
        with self.assertRaises(ValueError):
            degrees(float("nan"))


class TestRadians(unittest.TestCase):
    def test_radians_basic(self) -> None:
        self.assertEqual(radians(0), 0.0)
        self.assertAlmostEqual(radians(90), math.pi / 2)
        self.assertAlmostEqual(radians(180), math.pi)
        self.assertAlmostEqual(radians(360), 2 * math.pi)

    def test_radians_negative(self) -> None:
        self.assertAlmostEqual(radians(-90), -math.pi / 2)

    def test_radians_type_error(self) -> None:
        with self.assertRaises(TypeError):
            radians(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            radians("1")  # type: ignore[arg-type]

    def test_radians_non_finite(self) -> None:
        with self.assertRaises(ValueError):
            radians(float("inf"))
        with self.assertRaises(ValueError):
            radians(float("nan"))


class TestFsum(unittest.TestCase):
    def test_fsum_accurate(self) -> None:
        self.assertEqual(fsum([0.1] * 10), 1.0)
        self.assertEqual(fsum([1e20, 1, -1e20]), 1.0)

    def test_fsum_empty(self) -> None:
        self.assertEqual(fsum([]), 0.0)

    def test_fsum_single(self) -> None:
        self.assertEqual(fsum([5]), 5.0)
        self.assertEqual(fsum([1.5]), 1.5)

    def test_fsum_type_error(self) -> None:
        with self.assertRaises(TypeError):
            fsum(5)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            fsum([1, "a"])  # type: ignore[list-item]
        with self.assertRaises(TypeError):
            fsum([True])  # type: ignore[list-item]

    def test_fsum_non_finite(self) -> None:
        with self.assertRaises(ValueError):
            fsum([float("nan")])
        with self.assertRaises(ValueError):
            fsum([float("inf")])


class TestSumprod(unittest.TestCase):
    def test_sumprod_basic(self) -> None:
        self.assertEqual(sumprod([1, 2, 3], [4, 5, 6]), 32.0)
        self.assertEqual(sumprod([1.0, 2.0], [3.0, 4.0]), 11.0)

    def test_sumprod_empty(self) -> None:
        self.assertEqual(sumprod([], []), 0.0)

    def test_sumprod_type_error(self) -> None:
        with self.assertRaises(TypeError):
            sumprod(5, [1])  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            sumprod([1], "a")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            sumprod([True], [1])  # type: ignore[list-item]

    def test_sumprod_length_mismatch(self) -> None:
        with self.assertRaises(ValueError):
            sumprod([1, 2], [1])
        with self.assertRaises(ValueError):
            sumprod([1], [1, 2])

    def test_sumprod_non_finite(self) -> None:
        with self.assertRaises(ValueError):
            sumprod([float("nan")], [1])
        with self.assertRaises(ValueError):
            sumprod([1], [float("inf")])


class TestRemainder(unittest.TestCase):
    def test_remainder_basic(self) -> None:
        self.assertEqual(remainder(5, 2), 1.0)
        self.assertEqual(remainder(5.5, 2), -0.5)
        self.assertEqual(remainder(-5, 2), -1.0)
        self.assertEqual(remainder(7, 3), 1.0)

    def test_remainder_type_error(self) -> None:
        with self.assertRaises(TypeError):
            remainder("5", 2)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            remainder(5, True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            remainder(True, 2)  # type: ignore[arg-type]

    def test_remainder_zero_divisor(self) -> None:
        with self.assertRaises(ValueError):
            remainder(5, 0)

    def test_remainder_non_finite(self) -> None:
        with self.assertRaises(ValueError):
            remainder(float("inf"), 2)
        with self.assertRaises(ValueError):
            remainder(5, float("nan"))


class TestNextafter(unittest.TestCase):
    def test_nextafter_positive(self) -> None:
        self.assertTrue(nextafter(0, 1) > 0)
        self.assertTrue(nextafter(1, 2) > 1)
        self.assertTrue(nextafter(1, 0) < 1)

    def test_nextafter_negative(self) -> None:
        self.assertTrue(nextafter(0, -1) < 0)
        self.assertTrue(nextafter(-1, 0) > -1)
        self.assertTrue(nextafter(-1, -2) < -1)

    def test_nextafter_type_error(self) -> None:
        with self.assertRaises(TypeError):
            nextafter("1", 0)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            nextafter(1, True)  # type: ignore[arg-type]

    def test_nextafter_non_finite(self) -> None:
        with self.assertRaises(ValueError):
            nextafter(float("inf"), 0)
        with self.assertRaises(ValueError):
            nextafter(0, float("nan"))


class TestUlp(unittest.TestCase):
    def test_ulp_positive(self) -> None:
        self.assertTrue(ulp(1.0) > 0)
        self.assertTrue(ulp(0.0) > 0)
        self.assertEqual(ulp(1.0), ulp(2.0) / 2)

    def test_ulp_type_error(self) -> None:
        with self.assertRaises(TypeError):
            ulp(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            ulp("1")  # type: ignore[arg-type]

    def test_ulp_non_finite(self) -> None:
        with self.assertRaises(ValueError):
            ulp(float("inf"))
        with self.assertRaises(ValueError):
            ulp(float("nan"))


if __name__ == "__main__":
    unittest.main()


class TestCeil(unittest.TestCase):
    def test_ceil_positive(self) -> None:
        self.assertEqual(ceil(1.2), 2)

    def test_ceil_negative(self) -> None:
        self.assertEqual(ceil(-1.2), -1)

    def test_ceil_integer(self) -> None:
        self.assertEqual(ceil(5), 5)

    def test_ceil_type_error(self) -> None:
        with self.assertRaises(TypeError):
            ceil(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            ceil("1.2")  # type: ignore[arg-type]

    def test_ceil_value_error(self) -> None:
        with self.assertRaises(ValueError):
            ceil(float("nan"))
        with self.assertRaises(ValueError):
            ceil(float("inf"))


class TestFloor(unittest.TestCase):
    def test_floor_positive(self) -> None:
        self.assertEqual(floor(1.2), 1)

    def test_floor_negative(self) -> None:
        self.assertEqual(floor(-1.2), -2)

    def test_floor_integer(self) -> None:
        self.assertEqual(floor(5), 5)

    def test_floor_type_error(self) -> None:
        with self.assertRaises(TypeError):
            floor(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            floor("1.2")  # type: ignore[arg-type]

    def test_floor_value_error(self) -> None:
        with self.assertRaises(ValueError):
            floor(float("nan"))
        with self.assertRaises(ValueError):
            floor(float("inf"))


class TestExp(unittest.TestCase):
    def test_exp_zero(self) -> None:
        self.assertEqual(exp(0), 1.0)

    def test_exp_one(self) -> None:
        self.assertAlmostEqual(exp(1), math.e)

    def test_exp_negative(self) -> None:
        self.assertAlmostEqual(exp(-1), 1 / math.e)

    def test_exp_integer_returns_float(self) -> None:
        self.assertIsInstance(exp(2), float)

    def test_exp_matches_math(self) -> None:
        for x in (0, 1, -1, 2.5, -0.5):
            self.assertAlmostEqual(exp(x), math.exp(x))

    def test_exp_type_error(self) -> None:
        with self.assertRaises(TypeError):
            exp(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            exp("1")  # type: ignore[arg-type]

    def test_exp_value_error(self) -> None:
        with self.assertRaises(ValueError):
            exp(float("nan"))
        with self.assertRaises(ValueError):
            exp(float("inf"))


class TestExpm1(unittest.TestCase):
    def test_expm1_zero(self) -> None:
        self.assertEqual(expm1(0), 0.0)

    def test_expm1_matches_math(self) -> None:
        for x in (0, 1, -1, 0.5, -0.5):
            self.assertAlmostEqual(expm1(x), math.expm1(x))

    def test_expm1_type_error(self) -> None:
        with self.assertRaises(TypeError):
            expm1(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            expm1("1")  # type: ignore[arg-type]

    def test_expm1_value_error(self) -> None:
        with self.assertRaises(ValueError):
            expm1(float("nan"))
        with self.assertRaises(ValueError):
            expm1(float("inf"))


class TestExp2(unittest.TestCase):
    def test_exp2_zero(self) -> None:
        self.assertEqual(exp2(0), 1.0)

    def test_exp2_integer_powers(self) -> None:
        self.assertEqual(exp2(3), 8.0)
        self.assertEqual(exp2(4), 16.0)
        self.assertEqual(exp2(10), 1024.0)

    def test_exp2_negative(self) -> None:
        self.assertEqual(exp2(-1), 0.5)
        self.assertEqual(exp2(-2), 0.25)

    def test_exp2_fractional(self) -> None:
        self.assertAlmostEqual(exp2(0.5), math.exp2(0.5))
        self.assertAlmostEqual(exp2(-0.5), math.exp2(-0.5))

    def test_exp2_matches_math(self) -> None:
        for x in (0, 1, 3, 10, 0.5, -2.5):
            self.assertAlmostEqual(exp2(x), math.exp2(x))

    def test_exp2_type_error(self) -> None:
        with self.assertRaises(TypeError):
            exp2(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            exp2("2")  # type: ignore[arg-type]

    def test_exp2_value_error(self) -> None:
        with self.assertRaises(ValueError):
            exp2(float("nan"))
        with self.assertRaises(ValueError):
            exp2(float("inf"))


class TestLog(unittest.TestCase):
    def test_log_one(self) -> None:
        self.assertEqual(log(1), 0.0)

    def test_log_natural(self) -> None:
        self.assertAlmostEqual(log(math.e), 1.0)

    def test_log_custom_base(self) -> None:
        self.assertEqual(log(100, 10), 2.0)
        self.assertEqual(log(8, 2), 3.0)

    def test_log_matches_math(self) -> None:
        for x in (1, 2, 10, 0.5):
            self.assertAlmostEqual(log(x), math.log(x))
            self.assertAlmostEqual(log(x, 10), math.log(x, 10))

    def test_log_type_error(self) -> None:
        with self.assertRaises(TypeError):
            log(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            log("1")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            log(10, True)  # type: ignore[arg-type]

    def test_log_value_error(self) -> None:
        with self.assertRaises(ValueError):
            log(0)
        with self.assertRaises(ValueError):
            log(-1)
        with self.assertRaises(ValueError):
            log(float("nan"))
        with self.assertRaises(ValueError):
            log(float("inf"))
        with self.assertRaises(ValueError):
            log(10, 1)
        with self.assertRaises(ValueError):
            log(10, 0)
        with self.assertRaises(ValueError):
            log(10, -2)


class TestLog1p(unittest.TestCase):
    def test_log1p_zero(self) -> None:
        self.assertEqual(log1p(0), 0.0)

    def test_log1p_matches_math(self) -> None:
        for x in (0, 1, -0.5, 0.5, 10):
            self.assertAlmostEqual(log1p(x), math.log1p(x))

    def test_log1p_type_error(self) -> None:
        with self.assertRaises(TypeError):
            log1p(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            log1p("1")  # type: ignore[arg-type]

    def test_log1p_value_error(self) -> None:
        with self.assertRaises(ValueError):
            log1p(-1)
        with self.assertRaises(ValueError):
            log1p(-2)
        with self.assertRaises(ValueError):
            log1p(float("nan"))
        with self.assertRaises(ValueError):
            log1p(float("inf"))


class TestLog10(unittest.TestCase):
    def test_log10_one(self) -> None:
        self.assertEqual(log10(1), 0.0)

    def test_log10_ten(self) -> None:
        self.assertEqual(log10(10), 1.0)

    def test_log10_hundred(self) -> None:
        self.assertEqual(log10(100), 2.0)

    def test_log10_matches_math(self) -> None:
        for x in (1, 2, 10, 100, 0.5):
            self.assertAlmostEqual(log10(x), math.log10(x))

    def test_log10_type_error(self) -> None:
        with self.assertRaises(TypeError):
            log10(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            log10("1")  # type: ignore[arg-type]

    def test_log10_value_error(self) -> None:
        with self.assertRaises(ValueError):
            log10(0)
        with self.assertRaises(ValueError):
            log10(-1)
        with self.assertRaises(ValueError):
            log10(float("nan"))
        with self.assertRaises(ValueError):
            log10(float("inf"))


class TestLog2(unittest.TestCase):
    def test_log2_one(self) -> None:
        self.assertEqual(log2(1), 0.0)

    def test_log2_two(self) -> None:
        self.assertEqual(log2(2), 1.0)

    def test_log2_eight(self) -> None:
        self.assertEqual(log2(8), 3.0)

    def test_log2_matches_math(self) -> None:
        for x in (1, 2, 8, 1024, 0.5):
            self.assertAlmostEqual(log2(x), math.log2(x))

    def test_log2_type_error(self) -> None:
        with self.assertRaises(TypeError):
            log2(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            log2("1")  # type: ignore[arg-type]

    def test_log2_value_error(self) -> None:
        with self.assertRaises(ValueError):
            log2(0)
        with self.assertRaises(ValueError):
            log2(-1)
        with self.assertRaises(ValueError):
            log2(float("nan"))
        with self.assertRaises(ValueError):
            log2(float("inf"))


class TestPow(unittest.TestCase):
    def test_pow_basic(self) -> None:
        self.assertEqual(pow(2, 3), 8.0)
        self.assertEqual(pow(4, 0.5), 2.0)
        self.assertEqual(pow(9, 0.5), 3.0)

    def test_pow_matches_math(self) -> None:
        for x, y in ((2, 3), (4, 0.5), (10, 2), (0.5, 2), (-2, 3)):
            self.assertAlmostEqual(pow(x, y), math.pow(x, y))

    def test_pow_type_error(self) -> None:
        with self.assertRaises(TypeError):
            pow(True, 2)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            pow(2, "3")  # type: ignore[arg-type]

    def test_pow_value_error(self) -> None:
        with self.assertRaises(ValueError):
            pow(float("nan"), 2)
        with self.assertRaises(ValueError):
            pow(2, float("inf"))


class TestSqrt(unittest.TestCase):
    def test_sqrt_zero(self) -> None:
        self.assertEqual(sqrt(0), 0.0)

    def test_sqrt_perfect_squares(self) -> None:
        self.assertEqual(sqrt(4), 2.0)
        self.assertEqual(sqrt(9), 3.0)
        self.assertEqual(sqrt(16), 4.0)

    def test_sqrt_matches_math(self) -> None:
        for x in (0, 1, 2, 100, 0.25):
            self.assertAlmostEqual(sqrt(x), math.sqrt(x))

    def test_sqrt_type_error(self) -> None:
        with self.assertRaises(TypeError):
            sqrt(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            sqrt("4")  # type: ignore[arg-type]

    def test_sqrt_value_error(self) -> None:
        with self.assertRaises(ValueError):
            sqrt(-1)
        with self.assertRaises(ValueError):
            sqrt(float("nan"))
        with self.assertRaises(ValueError):
            sqrt(float("inf"))


class TestErf(unittest.TestCase):
    def test_erf_zero(self) -> None:
        self.assertEqual(erf(0), 0.0)

    def test_erf_known_values(self) -> None:
        self.assertAlmostEqual(erf(1), 0.842700792949715)
        self.assertAlmostEqual(erf(-1), -0.842700792949715)

    def test_erf_odd_symmetry(self) -> None:
        for x in (0.5, 1.0, 2.5, 10.0):
            self.assertAlmostEqual(erf(-x), -erf(x))

    def test_erf_matches_math(self) -> None:
        for x in (0, 0.1, 0.5, 1, 3, -2.5):
            self.assertAlmostEqual(erf(x), math.erf(x))

    def test_erf_type_error(self) -> None:
        with self.assertRaises(TypeError):
            erf(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            erf("1")  # type: ignore[arg-type]

    def test_erf_value_error(self) -> None:
        with self.assertRaises(ValueError):
            erf(float("nan"))
        with self.assertRaises(ValueError):
            erf(float("inf"))


class TestErfc(unittest.TestCase):
    def test_erfc_zero(self) -> None:
        self.assertEqual(erfc(0), 1.0)

    def test_erfc_known_values(self) -> None:
        self.assertAlmostEqual(erfc(1), 0.15729920705028513)
        self.assertAlmostEqual(erfc(-1), 1.8427007929497149)

    def test_erfc_complement(self) -> None:
        for x in (0.5, 1.0, 2.5, 10.0):
            self.assertAlmostEqual(erfc(x), 1.0 - erf(x))

    def test_erfc_matches_math(self) -> None:
        for x in (0, 0.1, 0.5, 1, 3, -2.5):
            self.assertAlmostEqual(erfc(x), math.erfc(x))

    def test_erfc_type_error(self) -> None:
        with self.assertRaises(TypeError):
            erfc(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            erfc("1")  # type: ignore[arg-type]

    def test_erfc_value_error(self) -> None:
        with self.assertRaises(ValueError):
            erfc(float("nan"))
        with self.assertRaises(ValueError):
            erfc(float("inf"))


class TestGamma(unittest.TestCase):
    def test_gamma_positive_integer(self) -> None:
        self.assertEqual(gamma(5), 24.0)
        self.assertEqual(gamma(1), 1.0)

    def test_gamma_half_integer(self) -> None:
        self.assertAlmostEqual(gamma(0.5), math.sqrt(math.pi))

    def test_gamma_matches_math(self) -> None:
        for x in (0.1, 0.5, 1, 2.5, 5, 10):
            self.assertAlmostEqual(gamma(x), math.gamma(x))

    def test_gamma_pole_raises(self) -> None:
        with self.assertRaises(ValueError):
            gamma(0)
        with self.assertRaises(ValueError):
            gamma(-1)

    def test_gamma_type_error(self) -> None:
        with self.assertRaises(TypeError):
            gamma(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            gamma("1")  # type: ignore[arg-type]

    def test_gamma_value_error(self) -> None:
        with self.assertRaises(ValueError):
            gamma(float("nan"))
        with self.assertRaises(ValueError):
            gamma(float("inf"))


class TestLgamma(unittest.TestCase):
    def test_lgamma_one(self) -> None:
        self.assertEqual(lgamma(1), 0.0)

    def test_lgamma_known_values(self) -> None:
        self.assertAlmostEqual(lgamma(5), math.log(24.0))
        self.assertAlmostEqual(lgamma(0.5), math.log(math.sqrt(math.pi)))

    def test_lgamma_matches_math(self) -> None:
        for x in (0.1, 0.5, 1, 2.5, 5, 10):
            self.assertAlmostEqual(lgamma(x), math.lgamma(x))

    def test_lgamma_pole_raises(self) -> None:
        with self.assertRaises(ValueError):
            lgamma(0)
        with self.assertRaises(ValueError):
            lgamma(-2)

    def test_lgamma_type_error(self) -> None:
        with self.assertRaises(TypeError):
            lgamma(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            lgamma("1")  # type: ignore[arg-type]

    def test_lgamma_value_error(self) -> None:
        with self.assertRaises(ValueError):
            lgamma(float("nan"))
        with self.assertRaises(ValueError):
            lgamma(float("inf"))


class TestAtan2(unittest.TestCase):
    def test_atan2_origin_axis(self) -> None:
        self.assertEqual(atan2(0, 1), 0.0)

    def test_atan2_known_values(self) -> None:
        self.assertAlmostEqual(atan2(1, 1), math.pi / 4)
        self.assertAlmostEqual(atan2(1, 0), math.pi / 2)
        self.assertAlmostEqual(atan2(0, -1), math.pi)

    def test_atan2_matches_math(self) -> None:
        for y, x in ((1, 1), (-1, 1), (1, -1), (-1, -1), (0, 1), (2.5, 0.5)):
            self.assertAlmostEqual(atan2(y, x), math.atan2(y, x))

    def test_atan2_type_error(self) -> None:
        with self.assertRaises(TypeError):
            atan2(True, 1)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            atan2(1, "1")  # type: ignore[arg-type]

    def test_atan2_value_error(self) -> None:
        with self.assertRaises(ValueError):
            atan2(float("nan"), 1)
        with self.assertRaises(ValueError):
            atan2(1, float("inf"))


class TestFmod(unittest.TestCase):
    def test_fmod_known_values(self) -> None:
        self.assertEqual(fmod(5, 2), 1.0)
        self.assertEqual(fmod(-5, 2), -1.0)
        self.assertEqual(fmod(5.5, 2), 1.5)

    def test_fmod_matches_math(self) -> None:
        for x, y in ((5, 2), (-5, 2), (5.5, 2), (-5.5, 2), (1, 3)):
            self.assertAlmostEqual(fmod(x, y), math.fmod(x, y))

    def test_fmod_zero_divisor_raises(self) -> None:
        with self.assertRaises(ValueError):
            fmod(5, 0)

    def test_fmod_type_error(self) -> None:
        with self.assertRaises(TypeError):
            fmod(True, 2)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            fmod(5, "2")  # type: ignore[arg-type]

    def test_fmod_value_error(self) -> None:
        with self.assertRaises(ValueError):
            fmod(float("nan"), 2)
        with self.assertRaises(ValueError):
            fmod(5, float("inf"))


class TestFma(unittest.TestCase):
    def test_fma_known_values(self) -> None:
        self.assertEqual(fma(2, 3, 4), 10.0)
        self.assertEqual(fma(1, 2, 3), 5.0)

    def test_fma_matches_math(self) -> None:
        self.assertEqual(fma(1.5, 2.5, 3.5), 1.5 * 2.5 + 3.5)

    def test_fma_type_error(self) -> None:
        with self.assertRaises(TypeError):
            fma(True, 2, 3)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            fma(1, "2", 3)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            fma(1, 2, None)  # type: ignore[arg-type]

    def test_fma_value_error(self) -> None:
        with self.assertRaises(ValueError):
            fma(float("nan"), 2, 3)
        with self.assertRaises(ValueError):
            fma(1, float("inf"), 3)


class TestTrigonometric(unittest.TestCase):
    def test_sin_known_values(self) -> None:
        self.assertEqual(sin(0), 0.0)
        self.assertAlmostEqual(sin(math.pi / 2), 1.0)
        self.assertAlmostEqual(sin(math.pi), 0.0)

    def test_cos_known_values(self) -> None:
        self.assertEqual(cos(0), 1.0)
        self.assertAlmostEqual(cos(math.pi), -1.0)

    def test_tan_known_values(self) -> None:
        self.assertEqual(tan(0), 0.0)
        self.assertAlmostEqual(tan(math.pi / 4), 1.0)

    def test_trig_matches_math(self) -> None:
        for x in (0.0, 0.5, 1.0, -1.0, 2.5):
            self.assertAlmostEqual(sin(x), math.sin(x))
            self.assertAlmostEqual(cos(x), math.cos(x))
            self.assertAlmostEqual(tan(x), math.tan(x))

    def test_trig_type_error(self) -> None:
        for func in (sin, cos, tan):
            with self.assertRaises(TypeError):
                func(True)  # type: ignore[arg-type]
            with self.assertRaises(TypeError):
                func("0")  # type: ignore[arg-type]

    def test_trig_value_error(self) -> None:
        for func in (sin, cos, tan):
            with self.assertRaises(ValueError):
                func(float("nan"))
            with self.assertRaises(ValueError):
                func(float("inf"))


class TestInverseTrigonometric(unittest.TestCase):
    def test_asin_known_values(self) -> None:
        self.assertEqual(asin(0), 0.0)
        self.assertAlmostEqual(asin(0.5), math.pi / 6)
        self.assertAlmostEqual(asin(1), math.pi / 2)

    def test_acos_known_values(self) -> None:
        self.assertEqual(acos(1), 0.0)
        self.assertAlmostEqual(acos(0.5), math.pi / 3)

    def test_atan_known_values(self) -> None:
        self.assertEqual(atan(0), 0.0)
        self.assertAlmostEqual(atan(1), math.pi / 4)

    def test_inverse_trig_matches_math(self) -> None:
        for x in (0.0, 0.5, -0.5, 1.0, -1.0):
            self.assertAlmostEqual(asin(x), math.asin(x))
            self.assertAlmostEqual(acos(x), math.acos(x))
        for x in (0.0, 0.5, -0.5, 2.0):
            self.assertAlmostEqual(atan(x), math.atan(x))

    def test_asin_acos_domain_error(self) -> None:
        for func in (asin, acos):
            with self.assertRaises(ValueError):
                func(2.0)
            with self.assertRaises(ValueError):
                func(-2.0)

    def test_inverse_trig_type_error(self) -> None:
        for func in (asin, acos, atan):
            with self.assertRaises(TypeError):
                func(True)  # type: ignore[arg-type]
            with self.assertRaises(TypeError):
                func("0")  # type: ignore[arg-type]

    def test_inverse_trig_value_error(self) -> None:
        for func in (asin, acos, atan):
            with self.assertRaises(ValueError):
                func(float("nan"))
            with self.assertRaises(ValueError):
                func(float("inf"))


class TestHyperbolic(unittest.TestCase):
    def test_sinh_known_values(self) -> None:
        self.assertEqual(sinh(0), 0.0)
        self.assertAlmostEqual(sinh(1), (math.e - 1 / math.e) / 2)

    def test_cosh_known_values(self) -> None:
        self.assertEqual(cosh(0), 1.0)
        self.assertAlmostEqual(cosh(1), (math.e + 1 / math.e) / 2)

    def test_tanh_known_values(self) -> None:
        self.assertEqual(tanh(0), 0.0)
        self.assertAlmostEqual(tanh(1), math.sinh(1) / math.cosh(1))

    def test_hyperbolic_matches_math(self) -> None:
        for x in (0.0, 0.5, 1.0, -1.0):
            self.assertAlmostEqual(sinh(x), math.sinh(x))
            self.assertAlmostEqual(cosh(x), math.cosh(x))
            self.assertAlmostEqual(tanh(x), math.tanh(x))

    def test_hyperbolic_type_error(self) -> None:
        for func in (sinh, cosh, tanh):
            with self.assertRaises(TypeError):
                func(True)  # type: ignore[arg-type]
            with self.assertRaises(TypeError):
                func("0")  # type: ignore[arg-type]

    def test_hyperbolic_value_error(self) -> None:
        for func in (sinh, cosh, tanh):
            with self.assertRaises(ValueError):
                func(float("nan"))
            with self.assertRaises(ValueError):
                func(float("inf"))


class TestInverseHyperbolic(unittest.TestCase):
    def test_asinh_known_values(self) -> None:
        self.assertEqual(asinh(0), 0.0)
        self.assertAlmostEqual(asinh(1), math.log(1 + math.sqrt(2)))

    def test_acosh_known_values(self) -> None:
        self.assertEqual(acosh(1), 0.0)
        self.assertAlmostEqual(acosh(2), math.log(2 + math.sqrt(3)))

    def test_atanh_known_values(self) -> None:
        self.assertEqual(atanh(0), 0.0)
        self.assertAlmostEqual(atanh(0.5), 0.5 * math.log(3))

    def test_inverse_hyperbolic_matches_math(self) -> None:
        for x in (0.0, 0.5, -0.5, 1.0):
            self.assertAlmostEqual(asinh(x), math.asinh(x))
        for x in (1.0, 2.0, 3.0):
            self.assertAlmostEqual(acosh(x), math.acosh(x))
        for x in (0.0, 0.5, -0.5):
            self.assertAlmostEqual(atanh(x), math.atanh(x))

    def test_acosh_domain_error(self) -> None:
        with self.assertRaises(ValueError):
            acosh(0.5)

    def test_atanh_domain_error(self) -> None:
        with self.assertRaises(ValueError):
            atanh(1.0)
        with self.assertRaises(ValueError):
            atanh(-1.0)

    def test_inverse_hyperbolic_type_error(self) -> None:
        for func in (asinh, acosh, atanh):
            with self.assertRaises(TypeError):
                func(True)  # type: ignore[arg-type]
            with self.assertRaises(TypeError):
                func("0")  # type: ignore[arg-type]

    def test_inverse_hyperbolic_value_error(self) -> None:
        for func in (asinh, acosh, atanh):
            with self.assertRaises(ValueError):
                func(float("nan"))
            with self.assertRaises(ValueError):
                func(float("inf"))


class TestFabs(unittest.TestCase):
    def test_fabs_known_values(self) -> None:
        self.assertEqual(fabs(-3.5), 3.5)
        self.assertEqual(fabs(2), 2.0)
        self.assertEqual(fabs(0.0), 0.0)

    def test_fabs_matches_math(self) -> None:
        for x in (-3.5, -1, 0, 2, 4.25):
            self.assertEqual(fabs(x), math.fabs(x))

    def test_fabs_type_error(self) -> None:
        with self.assertRaises(TypeError):
            fabs(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            fabs("1")  # type: ignore[arg-type]

    def test_fabs_value_error(self) -> None:
        with self.assertRaises(ValueError):
            fabs(float("nan"))
        with self.assertRaises(ValueError):
            fabs(float("-inf"))


class TestTrunc(unittest.TestCase):
    def test_trunc_known_values(self) -> None:
        self.assertEqual(trunc(3.7), 3)
        self.assertEqual(trunc(-3.7), -3)
        self.assertEqual(trunc(2), 2)

    def test_trunc_matches_math(self) -> None:
        for x in (3.7, -3.7, 0.5, -0.5, 2.0):
            self.assertEqual(trunc(x), math.trunc(x))

    def test_trunc_type_error(self) -> None:
        with self.assertRaises(TypeError):
            trunc(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            trunc("1")  # type: ignore[arg-type]

    def test_trunc_value_error(self) -> None:
        with self.assertRaises(ValueError):
            trunc(float("nan"))
        with self.assertRaises(ValueError):
            trunc(float("inf"))


class TestFrexp(unittest.TestCase):
    def test_frexp_known_values(self) -> None:
        self.assertEqual(frexp(3.0), (0.75, 2))
        self.assertEqual(frexp(0.0), (0.0, 0))

    def test_frexp_roundtrip(self) -> None:
        for x in (3.0, 0.25, -12.5, 1.0):
            mantissa, exponent = frexp(x)
            self.assertAlmostEqual(mantissa * 2 ** exponent, x)

    def test_frexp_matches_math(self) -> None:
        for x in (3.0, 0.25, -12.5, 1.0):
            self.assertEqual(frexp(x), math.frexp(x))

    def test_frexp_type_error(self) -> None:
        with self.assertRaises(TypeError):
            frexp(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            frexp("1")  # type: ignore[arg-type]

    def test_frexp_value_error(self) -> None:
        with self.assertRaises(ValueError):
            frexp(float("nan"))
        with self.assertRaises(ValueError):
            frexp(float("inf"))


class TestLdexp(unittest.TestCase):
    def test_ldexp_known_values(self) -> None:
        self.assertEqual(ldexp(3.0, 2), 12.0)
        self.assertEqual(ldexp(1.0, -1), 0.5)

    def test_ldexp_inverse_of_frexp(self) -> None:
        for x in (3.0, 0.25, -12.5):
            mantissa, exponent = frexp(x)
            self.assertAlmostEqual(ldexp(mantissa, exponent), x)

    def test_ldexp_matches_math(self) -> None:
        for x, i in ((3.0, 2), (1.0, -1), (2.5, 3)):
            self.assertEqual(ldexp(x, i), math.ldexp(x, i))

    def test_ldexp_type_error(self) -> None:
        with self.assertRaises(TypeError):
            ldexp(True, 2)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            ldexp(1.0, True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            ldexp(1.0, 2.0)  # type: ignore[arg-type]

    def test_ldexp_value_error(self) -> None:
        with self.assertRaises(ValueError):
            ldexp(float("nan"), 2)
        with self.assertRaises(ValueError):
            ldexp(float("inf"), 2)


class TestModf(unittest.TestCase):
    def test_modf_known_values(self) -> None:
        self.assertEqual(modf(3.5), (0.5, 3.0))
        self.assertEqual(modf(-3.5), (-0.5, -3.0))

    def test_modf_matches_math(self) -> None:
        for x in (3.5, -3.5, 0.0, 2.0):
            self.assertEqual(modf(x), math.modf(x))

    def test_modf_type_error(self) -> None:
        with self.assertRaises(TypeError):
            modf(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            modf("1")  # type: ignore[arg-type]

    def test_modf_value_error(self) -> None:
        with self.assertRaises(ValueError):
            modf(float("nan"))
        with self.assertRaises(ValueError):
            modf(float("inf"))


class TestProd(unittest.TestCase):
    def test_prod_known_values(self) -> None:
        self.assertEqual(prod([1, 2, 3, 4]), 24)
        self.assertEqual(prod((2, 5)), 10)

    def test_prod_empty_uses_start(self) -> None:
        self.assertEqual(prod([], start=10), 10)
        self.assertEqual(prod((), start=7), 7)
        self.assertEqual(prod([]), 1)

    def test_prod_matches_math(self) -> None:
        cases: tuple[list[int | float], ...] = ([1, 2, 3], [5], [], [2.5, 4.0], [-1, 2, 3])
        for case in cases:
            self.assertEqual(prod(case), math.prod(case))

    def test_prod_start_matches_math(self) -> None:
        values = [2, 3]
        self.assertEqual(prod(values, start=10), math.prod(values, start=10))

    def test_prod_type_error(self) -> None:
        with self.assertRaises(TypeError):
            prod(5)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            prod([1, "2"])  # type: ignore[list-item]
        with self.assertRaises(TypeError):
            prod([1, 2], start=True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            prod([1, 2], start="3")  # type: ignore[arg-type]

    def test_prod_value_error(self) -> None:
        with self.assertRaises(ValueError):
            prod([1, float("nan")])
        with self.assertRaises(ValueError):
            prod([1, float("inf")])
        with self.assertRaises(ValueError):
            prod([], start=float("nan"))


class TestComb(unittest.TestCase):
    def test_comb_known_values(self) -> None:
        self.assertEqual(comb(10, 3), 120)
        self.assertEqual(comb(5, 5), 1)
        self.assertEqual(comb(5, 0), 1)
        self.assertEqual(comb(0, 0), 1)

    def test_comb_matches_math(self) -> None:
        for n in range(0, 15):
            for k in range(0, n + 1):
                self.assertEqual(comb(n, k), math.comb(n, k))

    def test_comb_type_error(self) -> None:
        with self.assertRaises(TypeError):
            comb(5.0, 2)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            comb(5, 2.0)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            comb(True, 2)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            comb("5", 2)  # type: ignore[arg-type]

    def test_comb_value_error(self) -> None:
        with self.assertRaises(ValueError):
            comb(-1, 2)
        with self.assertRaises(ValueError):
            comb(5, -2)
        with self.assertRaises(ValueError):
            comb(5, 10)


class TestPerm(unittest.TestCase):
    def test_perm_known_values(self) -> None:
        self.assertEqual(perm(10, 3), 720)
        self.assertEqual(perm(5, 5), 120)
        self.assertEqual(perm(5, 0), 1)
        self.assertEqual(perm(5), 120)

    def test_perm_matches_math(self) -> None:
        for n in range(0, 12):
            for k in range(0, n + 1):
                self.assertEqual(perm(n, k), math.perm(n, k))
            self.assertEqual(perm(n), math.perm(n))

    def test_perm_type_error(self) -> None:
        with self.assertRaises(TypeError):
            perm(5.0, 2)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            perm(5, 2.0)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            perm(True, 2)  # type: ignore[arg-type]

    def test_perm_value_error(self) -> None:
        with self.assertRaises(ValueError):
            perm(-1, 2)
        with self.assertRaises(ValueError):
            perm(5, -2)
        with self.assertRaises(ValueError):
            perm(5, 10)
