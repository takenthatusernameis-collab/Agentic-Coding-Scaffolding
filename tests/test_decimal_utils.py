"""Tests for decimal_utils."""

import unittest
from decimal import Decimal, InvalidOperation, Overflow

from decimal_utils import (
    abs_value,
    add,
    compare,
    divide,
    exp,
    is_finite,
    is_infinite,
    is_nan,
    is_negative,
    is_positive,
    is_zero,
    ln,
    log10,
    multiply,
    negate,
    power,
    quantize,
    sqrt,
    subtract,
    to_decimal,
    to_integral_exact,
    to_integral_value,
)


class TestToDecimal(unittest.TestCase):
    def test_from_string(self):
        self.assertEqual(to_decimal("10.5"), to_decimal("10.5"))
        self.assertEqual(str(to_decimal("10.5")), "10.5")

    def test_from_int(self):
        self.assertEqual(to_decimal(3), to_decimal("3"))

    def test_from_float(self):
        self.assertEqual(to_decimal(1.5), to_decimal("1.5"))

    def test_from_decimal_passthrough(self):
        from decimal import Decimal

        value = Decimal("2.75")
        self.assertIs(to_decimal(value), value)

    def test_type_errors(self):
        with self.assertRaises(TypeError):
            to_decimal(None)
        with self.assertRaises(TypeError):
            to_decimal([1, 2])
        with self.assertRaises(TypeError):
            to_decimal(True)

    def test_value_errors(self):
        with self.assertRaises(ValueError):
            to_decimal("not-a-number")
        with self.assertRaises(ValueError):
            to_decimal("")


class TestAddSubtractMultiply(unittest.TestCase):
    def test_add_avoids_float_error(self):
        self.assertEqual(add("0.1", "0.2"), to_decimal("0.3"))

    def test_subtract(self):
        self.assertEqual(subtract("5", "2"), to_decimal("3"))

    def test_multiply(self):
        self.assertEqual(multiply("2", "3"), to_decimal("6"))


class TestDivide(unittest.TestCase):
    def test_divide(self):
        self.assertEqual(divide("10", "2"), to_decimal("5"))

    def test_divide_by_zero(self):
        with self.assertRaises(ZeroDivisionError):
            divide("5", "0")


class TestPower(unittest.TestCase):
    def test_power(self):
        self.assertEqual(power("2", "3"), to_decimal("8"))


class TestQuantize(unittest.TestCase):
    def test_quantize(self):
        self.assertEqual(quantize("3.14159", 2), to_decimal("3.14"))
        self.assertEqual(quantize("3.145", 2), to_decimal("3.15"))

    def test_default_places(self):
        self.assertEqual(quantize("3.14159"), to_decimal("3.14"))

    def test_type_errors(self):
        with self.assertRaises(TypeError):
            quantize("1.5", "2")
        with self.assertRaises(TypeError):
            quantize("1.5", True)

    def test_value_errors(self):
        with self.assertRaises(ValueError):
            quantize("1.5", -1)


class TestCompare(unittest.TestCase):
    def test_compare(self):
        self.assertEqual(compare("1", "2"), -1)
        self.assertEqual(compare("2", "2"), 0)
        self.assertEqual(compare("3", "2"), 1)

    def test_compare_nan_raises_value_error(self):
        # Comparing with NaN should raise ValueError, not InvalidOperation
        with self.assertRaises(ValueError):
            compare("NaN", "0")
        with self.assertRaises(ValueError):
            compare("0", "NaN")
        with self.assertRaises(ValueError):
            compare(Decimal("NaN"), Decimal("0"))
        with self.assertRaises(ValueError):
            compare(Decimal("0"), Decimal("NaN"))


class TestAbsNegate(unittest.TestCase):
    def test_abs_value(self):
        self.assertEqual(abs_value("-5"), to_decimal("5"))
        self.assertEqual(abs_value("5"), to_decimal("5"))

    def test_negate(self):
        self.assertEqual(negate("5"), to_decimal("-5"))


class TestPredicates(unittest.TestCase):
    def test_is_positive(self):
        self.assertTrue(is_positive("1"))
        self.assertFalse(is_positive("0"))
        self.assertFalse(is_positive("-1"))

    def test_is_positive_nan(self):
        # NaN is not positive
        self.assertFalse(is_positive("NaN"))
        self.assertFalse(is_positive(Decimal("NaN")))

    def test_is_negative(self):
        self.assertTrue(is_negative("-1"))
        self.assertFalse(is_negative("0"))
        self.assertFalse(is_negative("1"))

    def test_is_negative_nan(self):
        # NaN is not negative
        self.assertFalse(is_negative("NaN"))
        self.assertFalse(is_negative(Decimal("NaN")))

    def test_is_zero(self):
        self.assertTrue(is_zero("0"))
        self.assertFalse(is_zero("1"))

    def test_is_zero_nan(self):
        # NaN is not zero
        self.assertFalse(is_zero("NaN"))
        self.assertFalse(is_zero(Decimal("NaN")))

    def test_infinity(self):
        self.assertTrue(is_positive("Infinity"))
        self.assertFalse(is_negative("Infinity"))
        self.assertFalse(is_zero("Infinity"))
        self.assertFalse(is_positive("-Infinity"))
        self.assertTrue(is_negative("-Infinity"))
        self.assertFalse(is_zero("-Infinity"))


class TestDecimalContextLeaks(unittest.TestCase):
    """Pin the decimal.InvalidOperation / decimal.Overflow leaks.

    These are genuine stdlib ``decimal`` delegation signals (not input
    validation): the module documents them in ``Raises:`` with
    ``# audit-ignore:`` and these tests pin the behavior.
    """

    def test_add_overflow(self):
        with self.assertRaises(Overflow):
            add("1e1000000", "1e1000000")

    def test_subtract_overflow(self):
        with self.assertRaises(Overflow):
            subtract("1e1000000", "-1e1000000")

    def test_multiply_overflow(self):
        with self.assertRaises(Overflow):
            multiply("1e1000000", "1e1000000")

    def test_multiply_infinity_zero_invalid(self):
        with self.assertRaises(InvalidOperation):
            multiply("Infinity", 0)

    def test_divide_infinity_invalid(self):
        with self.assertRaises(InvalidOperation):
            divide("Infinity", "Infinity")

    def test_power_negative_fractional_invalid(self):
        with self.assertRaises(InvalidOperation):
            power(-1, "0.5")

    def test_power_overflow(self):
        with self.assertRaises(Overflow):
            power(10, 1000000)

    def test_quantize_too_many_digits_invalid(self):
        with self.assertRaises(InvalidOperation):
            quantize("1e100", 2)

    def test_snan_operands_raise_invalid(self):
        with self.assertRaises(InvalidOperation):
            add("sNaN", 1)
        with self.assertRaises(InvalidOperation):
            subtract("sNaN", 1)
        with self.assertRaises(InvalidOperation):
            multiply("sNaN", 1)
        with self.assertRaises(InvalidOperation):
            divide("sNaN", 1)
        with self.assertRaises(InvalidOperation):
            power("sNaN", 1)
        with self.assertRaises(InvalidOperation):
            quantize("sNaN", 2)
        with self.assertRaises(InvalidOperation):
            abs_value("sNaN")
        with self.assertRaises(InvalidOperation):
            negate("sNaN")


class TestSqrt(unittest.TestCase):
    def test_sqrt_basic(self):
        self.assertEqual(sqrt("4"), to_decimal("2"))
        self.assertEqual(sqrt("2"), to_decimal("1.414213562373095048801688724"))
        self.assertEqual(sqrt("0"), to_decimal("0"))
        self.assertEqual(sqrt("0.25"), to_decimal("0.5"))

    def test_sqrt_negative_raises(self):
        with self.assertRaises(ValueError):
            sqrt("-1")
        with self.assertRaises(ValueError):
            sqrt("-0.5")

    def test_sqrt_type_errors(self):
        with self.assertRaises(TypeError):
            sqrt(None)
        with self.assertRaises(TypeError):
            sqrt(True)
        with self.assertRaises(TypeError):
            sqrt([1, 2])


class TestLn(unittest.TestCase):
    def test_ln_basic(self):
        self.assertEqual(ln("1"), to_decimal("0"))
        # ln(e) ≈ 1, but with finite precision it's slightly less
        result = ln("2.718281828459045")
        self.assertAlmostEqual(float(result), 1.0, places=6)

    def test_ln_non_positive_raises(self):
        with self.assertRaises(ValueError):
            ln("0")
        with self.assertRaises(ValueError):
            ln("-1")
        with self.assertRaises(ValueError):
            ln("-0.5")

    def test_ln_type_errors(self):
        with self.assertRaises(TypeError):
            ln(None)
        with self.assertRaises(TypeError):
            ln(True)


class TestLog10(unittest.TestCase):
    def test_log10_basic(self):
        self.assertEqual(log10("10"), to_decimal("1"))
        self.assertEqual(log10("100"), to_decimal("2"))
        self.assertEqual(log10("1"), to_decimal("0"))
        self.assertEqual(log10("0.1"), to_decimal("-1"))

    def test_log10_non_positive_raises(self):
        with self.assertRaises(ValueError):
            log10("0")
        with self.assertRaises(ValueError):
            log10("-1")
        with self.assertRaises(ValueError):
            log10("-0.5")

    def test_log10_type_errors(self):
        with self.assertRaises(TypeError):
            log10(None)
        with self.assertRaises(TypeError):
            log10(True)


class TestExp(unittest.TestCase):
    def test_exp_basic(self):
        self.assertEqual(exp("0"), to_decimal("1"))
        self.assertEqual(str(exp("1"))[:10], "2.71828182")

    def test_exp_type_errors(self):
        with self.assertRaises(TypeError):
            exp(None)
        with self.assertRaises(TypeError):
            exp(True)


class TestToIntegralValue(unittest.TestCase):
    def test_to_integral_value_basic(self):
        self.assertEqual(to_integral_value("3.14159"), to_decimal("3"))
        self.assertEqual(to_integral_value("3.5"), to_decimal("4"))
        self.assertEqual(to_integral_value("-2.5"), to_decimal("-2"))
        self.assertEqual(to_integral_value("3"), to_decimal("3"))

    def test_to_integral_value_type_errors(self):
        with self.assertRaises(TypeError):
            to_integral_value(None)
        with self.assertRaises(TypeError):
            to_integral_value(True)


class TestToIntegralExact(unittest.TestCase):
    def test_to_integral_exact_basic(self):
        self.assertEqual(to_integral_exact("3"), to_decimal("3"))
        self.assertEqual(to_integral_exact("3.0"), to_decimal("3"))
        self.assertEqual(to_integral_exact("0"), to_decimal("0"))

    def test_to_integral_exact_fractional(self):
        # to_integral_exact rounds like to_integral_value when Inexact trap is not set
        self.assertEqual(to_integral_exact("3.5"), to_decimal("4"))
        self.assertEqual(to_integral_exact("3.14159"), to_decimal("3"))

    def test_to_integral_exact_type_errors(self):
        with self.assertRaises(TypeError):
            to_integral_exact(None)
        with self.assertRaises(TypeError):
            to_integral_exact(True)


class TestPredicatesExtended(unittest.TestCase):
    def test_is_finite(self):
        self.assertTrue(is_finite("1"))
        self.assertTrue(is_finite("0"))
        self.assertTrue(is_finite("-1"))
        self.assertTrue(is_finite("3.14159"))
        self.assertFalse(is_finite("Infinity"))
        self.assertFalse(is_finite("-Infinity"))
        self.assertFalse(is_finite("NaN"))

    def test_is_infinite(self):
        self.assertTrue(is_infinite("Infinity"))
        self.assertTrue(is_infinite("-Infinity"))
        self.assertFalse(is_infinite("1"))
        self.assertFalse(is_infinite("0"))
        self.assertFalse(is_infinite("-1"))
        self.assertFalse(is_infinite("NaN"))

    def test_is_nan(self):
        self.assertTrue(is_nan("NaN"))
        self.assertTrue(is_nan("sNaN"))
        self.assertFalse(is_nan("1"))
        self.assertFalse(is_nan("0"))
        self.assertFalse(is_nan("Infinity"))
        self.assertFalse(is_nan("-Infinity"))

    def test_type_errors(self):
        for func in (is_finite, is_infinite, is_nan):
            with self.assertRaises(TypeError):
                func(None)
            with self.assertRaises(TypeError):
                func(True)


class TestDecimalContextLeaksExtended(unittest.TestCase):
    """Pin the decimal.InvalidOperation / decimal.Overflow leaks for new functions."""

    def test_sqrt_overflow(self):
        with self.assertRaises(Overflow):
            sqrt("1e2000000")

    def test_sqrt_negative_invalid(self):
        with self.assertRaises(ValueError):
            sqrt("-1")

    def test_ln_non_positive_invalid(self):
        with self.assertRaises(ValueError):
            ln("0")
        with self.assertRaises(ValueError):
            ln("-1")

    def test_log10_non_positive_invalid(self):
        with self.assertRaises(ValueError):
            log10("0")
        with self.assertRaises(ValueError):
            log10("-1")

    def test_exp_overflow(self):
        with self.assertRaises(Overflow):
            exp("2302586")

    def test_snan_operands_raise_invalid(self):
        with self.assertRaises(InvalidOperation):
            sqrt("sNaN")
        with self.assertRaises(InvalidOperation):
            ln("sNaN")
        with self.assertRaises(InvalidOperation):
            log10("sNaN")
        with self.assertRaises(InvalidOperation):
            exp("sNaN")
        with self.assertRaises(InvalidOperation):
            to_integral_value("sNaN")
        with self.assertRaises(InvalidOperation):
            to_integral_exact("sNaN")


if __name__ == "__main__":
    unittest.main()
