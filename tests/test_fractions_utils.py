"""Tests for fractions_utils."""

import unittest

from fractions_utils import (
    abs_value,
    add,
    as_integer_ratio,
    ceil,
    compare,
    denominator,
    divide,
    floor,
    from_decimal,
    from_float,
    is_integer,
    is_negative,
    is_positive,
    is_zero,
    limit_denominator,
    multiply,
    negate,
    numerator,
    power,
    reciprocal,
    round,
    subtract,
    to_float,
    to_fraction,
    trunc,
)


class TestToFraction(unittest.TestCase):
    def test_from_string(self):
        self.assertEqual(to_fraction("1/3"), to_fraction("1/3"))
        self.assertEqual(str(to_fraction("1/3")), "1/3")

    def test_from_int(self):
        self.assertEqual(to_fraction(3), to_fraction("3"))

    def test_from_float(self):
        self.assertEqual(to_fraction(0.5), to_fraction("1/2"))

    def test_from_fraction_passthrough(self):
        from fractions import Fraction

        value = Fraction(2, 3)
        self.assertIs(to_fraction(value), value)

    def test_type_errors(self):
        with self.assertRaises(TypeError):
            to_fraction(None)
        with self.assertRaises(TypeError):
            to_fraction([1, 2])
        with self.assertRaises(TypeError):
            to_fraction(True)

    def test_value_errors(self):
        with self.assertRaises(ValueError):
            to_fraction("not-a-number")
        with self.assertRaises(ValueError):
            to_fraction("")
        with self.assertRaises(ValueError):
            to_fraction(float("inf"))
        with self.assertRaises(ValueError):
            to_fraction(float("-inf"))
        with self.assertRaises(ValueError):
            to_fraction(float("nan"))


class TestAddSubtractMultiply(unittest.TestCase):
    def test_add_exact(self):
        self.assertEqual(add("1/10", "2/10"), to_fraction("3/10"))
        self.assertEqual(add("1/3", "1/3"), to_fraction("2/3"))

    def test_subtract(self):
        self.assertEqual(subtract("5", "2"), to_fraction("3"))
        self.assertEqual(subtract("1/2", "1/4"), to_fraction("1/4"))

    def test_multiply(self):
        self.assertEqual(multiply("1/2", "2/3"), to_fraction("1/3"))
        self.assertEqual(multiply(-2, "3/4"), to_fraction("-3/2"))

    def test_inf_nan_rejected(self):
        for bad in (float("inf"), float("-inf"), float("nan")):
            with self.assertRaises(ValueError):
                add(bad, 1)
            with self.assertRaises(ValueError):
                subtract(bad, 1)
            with self.assertRaises(ValueError):
                multiply(bad, 1)
            with self.assertRaises(ValueError):
                divide(bad, 1)
            with self.assertRaises(ValueError):
                power(bad, 1)
            with self.assertRaises(ValueError):
                compare(bad, 1)
            with self.assertRaises(ValueError):
                abs_value(bad)
            with self.assertRaises(ValueError):
                negate(bad)
            with self.assertRaises(ValueError):
                is_positive(bad)
            with self.assertRaises(ValueError):
                is_negative(bad)
            with self.assertRaises(ValueError):
                is_zero(bad)
            with self.assertRaises(ValueError):
                is_integer(bad)
            with self.assertRaises(ValueError):
                numerator(bad)
            with self.assertRaises(ValueError):
                denominator(bad)
            with self.assertRaises(ValueError):
                to_float(bad)
            with self.assertRaises(ValueError):
                from_float(bad)


class TestDivide(unittest.TestCase):
    def test_divide(self):
        self.assertEqual(divide("1/2", "1/4"), to_fraction("2"))
        self.assertEqual(divide(6, "1/3"), to_fraction("18"))

    def test_divide_by_zero(self):
        with self.assertRaises(ZeroDivisionError):
            divide(5, 0)


class TestPower(unittest.TestCase):
    def test_power(self):
        self.assertEqual(power("1/2", 2), to_fraction("1/4"))
        self.assertEqual(power(2, 3), to_fraction("8"))
        self.assertEqual(power("2/3", -1), to_fraction("3/2"))

    def test_power_negative_base_fractional_exponent_raises(self):
        with self.assertRaises(ValueError):
            power(-2, "1/2")
        with self.assertRaises(ValueError):
            power(-8, "1/3")


class TestCompare(unittest.TestCase):
    def test_compare(self):
        self.assertEqual(compare("1/2", "1/3"), 1)
        self.assertEqual(compare("1/3", "1/2"), -1)
        self.assertEqual(compare("1/2", "1/2"), 0)


class TestAbsNegate(unittest.TestCase):
    def test_abs_value(self):
        self.assertEqual(abs_value("-3/4"), to_fraction("3/4"))
        self.assertEqual(abs_value("3/4"), to_fraction("3/4"))

    def test_negate(self):
        self.assertEqual(negate("3/4"), to_fraction("-3/4"))
        self.assertEqual(negate("-3/4"), to_fraction("3/4"))


class TestPredicates(unittest.TestCase):
    def test_is_positive(self):
        self.assertTrue(is_positive("1/2"))
        self.assertFalse(is_positive("-1/2"))
        self.assertFalse(is_positive(0))

    def test_is_negative(self):
        self.assertTrue(is_negative("-1/2"))
        self.assertFalse(is_negative("1/2"))
        self.assertFalse(is_negative(0))

    def test_is_zero(self):
        self.assertTrue(is_zero(0))
        self.assertTrue(is_zero("0/5"))
        self.assertFalse(is_zero("1/2"))

    def test_is_integer(self):
        self.assertTrue(is_integer(3))
        self.assertTrue(is_integer("6/2"))
        self.assertFalse(is_integer("1/2"))


class TestNumeratorDenominator(unittest.TestCase):
    def test_numerator_denominator(self):
        self.assertEqual(numerator("6/8"), 3)
        self.assertEqual(denominator("6/8"), 4)
        self.assertEqual(numerator("-3/4"), -3)
        self.assertEqual(denominator("-3/4"), 4)


class TestFloatConversion(unittest.TestCase):
    def test_to_float(self):
        self.assertEqual(to_float("1/2"), 0.5)
        self.assertEqual(to_float("1/3"), 1 / 3)

    def test_from_float(self):
        self.assertEqual(from_float(0.5), to_fraction("1/2"))


if __name__ == "__main__":
    unittest.main()


class TestLimitDenominator(unittest.TestCase):
    def test_limit_denominator_basic(self):
        self.assertEqual(limit_denominator("3.141592653589793", 100), to_fraction("311/99"))
        self.assertEqual(limit_denominator("0.3333333333", 10), to_fraction("1/3"))
        self.assertEqual(limit_denominator("0.125", 10), to_fraction("1/8"))

    def test_limit_denominator_exact_fraction(self):
        self.assertEqual(limit_denominator("1/3", 10), to_fraction("1/3"))
        self.assertEqual(limit_denominator("2/7", 100), to_fraction("2/7"))

    def test_limit_denominator_default_max(self):
        expected = limit_denominator(3.141592653589793, 1000000)
        self.assertEqual(limit_denominator(3.141592653589793), expected)

    def test_limit_denominator_type_error_max(self):
        with self.assertRaises(TypeError):
            limit_denominator("1/2", "10")
        with self.assertRaises(TypeError):
            limit_denominator("1/2", True)

    def test_limit_denominator_value_error_max(self):
        with self.assertRaises(ValueError):
            limit_denominator("1/2", 0)
        with self.assertRaises(ValueError):
            limit_denominator("1/2", -1)

    def test_limit_denominator_invalid_value(self):
        with self.assertRaises(ValueError):
            limit_denominator("not-a-number", 10)


class TestFloor(unittest.TestCase):
    def test_floor_positive(self):
        self.assertEqual(floor("7/3"), 2)
        self.assertEqual(floor("5/2"), 2)
        self.assertEqual(floor("1/2"), 0)

    def test_floor_negative(self):
        self.assertEqual(floor("-7/3"), -3)
        self.assertEqual(floor("-5/2"), -3)
        self.assertEqual(floor("-1/2"), -1)

    def test_floor_integer(self):
        self.assertEqual(floor(5), 5)
        self.assertEqual(floor(-3), -3)

    def test_floor_type_error(self):
        with self.assertRaises(TypeError):
            floor(True)
        with self.assertRaises(TypeError):
            floor([1, 2])


class TestCeil(unittest.TestCase):
    def test_ceil_positive(self):
        self.assertEqual(ceil("7/3"), 3)
        self.assertEqual(ceil("5/2"), 3)
        self.assertEqual(ceil("1/2"), 1)

    def test_ceil_negative(self):
        self.assertEqual(ceil("-7/3"), -2)
        self.assertEqual(ceil("-5/2"), -2)
        self.assertEqual(ceil("-1/2"), 0)

    def test_ceil_integer(self):
        self.assertEqual(ceil(5), 5)
        self.assertEqual(ceil(-3), -3)

    def test_ceil_type_error(self):
        with self.assertRaises(TypeError):
            ceil(True)
        with self.assertRaises(TypeError):
            ceil([1, 2])


class TestTrunc(unittest.TestCase):
    def test_trunc_positive(self):
        self.assertEqual(trunc("7/3"), 2)
        self.assertEqual(trunc("5/2"), 2)
        self.assertEqual(trunc("1/2"), 0)

    def test_trunc_negative(self):
        self.assertEqual(trunc("-7/3"), -2)
        self.assertEqual(trunc("-5/2"), -2)
        self.assertEqual(trunc("-1/2"), 0)

    def test_trunc_integer(self):
        self.assertEqual(trunc(5), 5)
        self.assertEqual(trunc(-3), -3)

    def test_trunc_type_error(self):
        with self.assertRaises(TypeError):
            trunc(True)
        with self.assertRaises(TypeError):
            trunc([1, 2])


class TestRound(unittest.TestCase):
    def test_round_no_ndigits(self):
        self.assertEqual(round("7/3"), 2)
        self.assertEqual(round("5/2"), 2)
        self.assertEqual(round("1/2"), 0)
        self.assertEqual(round("-7/3"), -2)
        self.assertEqual(round("-5/2"), -2)
        self.assertEqual(round("-1/2"), 0)

    def test_round_integer(self):
        self.assertEqual(round(5), 5)
        self.assertEqual(round(-3), -3)

    def test_round_with_ndigits(self):
        self.assertEqual(round("7/3", 2), to_fraction("233/100"))
        self.assertEqual(round("1/3", 3), to_fraction("333/1000"))
        self.assertEqual(round("-7/3", 1), to_fraction("-23/10"))
        self.assertEqual(round("1/8", 2), to_fraction("3/25"))

    def test_round_zero_ndigits(self):
        self.assertEqual(round("7/3", 0), to_fraction("2"))
        self.assertEqual(round("-7/3", 0), to_fraction("-2"))

    def test_round_type_error_ndigits(self):
        with self.assertRaises(TypeError):
            round("1/2", "2")
        with self.assertRaises(TypeError):
            round("1/2", True)
        with self.assertRaises(TypeError):
            round("1/2", 1.5)

    def test_round_type_error_value(self):
        with self.assertRaises(TypeError):
            round(True, 2)
        with self.assertRaises(TypeError):
            round([1, 2], 2)


class TestReciprocal(unittest.TestCase):
    def test_reciprocal_basic(self):
        self.assertEqual(reciprocal("3/4"), to_fraction("4/3"))
        self.assertEqual(reciprocal(5), to_fraction("1/5"))
        self.assertEqual(reciprocal("1/2"), to_fraction("2"))
        self.assertEqual(reciprocal(-4), to_fraction("-1/4"))

    def test_reciprocal_zero_raises(self):
        with self.assertRaises(ZeroDivisionError):
            reciprocal(0)
        with self.assertRaises(ZeroDivisionError):
            reciprocal("0/5")

    def test_reciprocal_type_error(self):
        with self.assertRaises(TypeError):
            reciprocal(True)
        with self.assertRaises(TypeError):
            reciprocal([1, 2])


class TestFromDecimal(unittest.TestCase):
    def test_from_decimal_string(self):
        self.assertEqual(from_decimal("0.1"), to_fraction("1/10"))
        self.assertEqual(from_decimal("0.5"), to_fraction("1/2"))
        self.assertEqual(from_decimal("2.5"), to_fraction("5/2"))

    def test_from_decimal_int(self):
        self.assertEqual(from_decimal(3), to_fraction("3"))
        self.assertEqual(from_decimal(-2), to_fraction("-2"))

    def test_from_decimal_fraction(self):
        self.assertEqual(from_decimal(to_fraction("3/4")), to_fraction("3/4"))

    def test_from_decimal_decimal_object(self):
        from decimal import Decimal
        self.assertEqual(from_decimal(Decimal("0.125")), to_fraction("1/8"))
        self.assertEqual(from_decimal(Decimal("-3.14")), to_fraction("-157/50"))

    def test_from_decimal_nan_inf_raises(self):
        from decimal import Decimal
        with self.assertRaises(ValueError):
            from_decimal(Decimal("NaN"))
        with self.assertRaises(ValueError):
            from_decimal(Decimal("Infinity"))
        with self.assertRaises(ValueError):
            from_decimal(Decimal("-Infinity"))

    def test_from_decimal_type_error(self):
        with self.assertRaises(TypeError):
            from_decimal(True)
        with self.assertRaises(TypeError):
            from_decimal([1, 2])


class TestAsIntegerRatio(unittest.TestCase):
    def test_as_integer_ratio_basic(self):
        self.assertEqual(as_integer_ratio("3/4"), (3, 4))
        self.assertEqual(as_integer_ratio("-3/4"), (-3, 4))
        self.assertEqual(as_integer_ratio(5), (5, 1))
        self.assertEqual(as_integer_ratio(-2), (-2, 1))

    def test_as_integer_ratio_reduced(self):
        self.assertEqual(as_integer_ratio("6/8"), (3, 4))
        self.assertEqual(as_integer_ratio("10/4"), (5, 2))

    def test_as_integer_ratio_type_error(self):
        with self.assertRaises(TypeError):
            as_integer_ratio(True)
        with self.assertRaises(TypeError):
            as_integer_ratio([1, 2])
