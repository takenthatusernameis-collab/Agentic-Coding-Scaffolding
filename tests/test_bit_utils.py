"""Unit tests for bit_utils module."""

import unittest

from bit_utils import (
    bit_parity,
    clear_bit,
    clear_lowest_set_bit,
    count_leading_ones,
    count_leading_zeros,
    count_set_bits,
    count_trailing_ones,
    count_trailing_zeros,
    find_first_set_bit,
    find_last_set_bit,
    get_bit,
    has_leading_ones,
    has_leading_zeros,
    has_set_bits,
    has_trailing_ones,
    has_trailing_zeros,
    is_even,
    is_odd,
    is_power_of_two,
    isolate_lowest_set_bit,
    next_power_of_two,
    prev_power_of_two,
    reverse_bits,
    rotate_left,
    rotate_right,
    set_bit,
    toggle_bit,
)


class TestCountSetBits(unittest.TestCase):
    def test_zero(self):
        self.assertEqual(count_set_bits(0), 0)

    def test_single_bit(self):
        self.assertEqual(count_set_bits(1), 1)
        self.assertEqual(count_set_bits(8), 1)

    def test_multiple_bits(self):
        self.assertEqual(count_set_bits(5), 2)  # 0b101
        self.assertEqual(count_set_bits(7), 3)  # 0b111
        self.assertEqual(count_set_bits(255), 8)

    def test_type_errors(self):
        with self.assertRaises(TypeError):
            count_set_bits("5")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            count_set_bits(True)  # type: ignore[arg-type]

    def test_value_errors(self):
        with self.assertRaises(ValueError):
            count_set_bits(-1)


class TestHasSetBits(unittest.TestCase):
    def test_zero(self):
        self.assertFalse(has_set_bits(0))

    def test_single_bit(self):
        self.assertTrue(has_set_bits(1))
        self.assertTrue(has_set_bits(8))

    def test_multiple_bits(self):
        self.assertTrue(has_set_bits(5))
        self.assertTrue(has_set_bits(7))

    def test_type_errors(self):
        with self.assertRaises(TypeError):
            has_set_bits("5")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            has_set_bits(True)  # type: ignore[arg-type]

    def test_value_errors(self):
        with self.assertRaises(ValueError):
            has_set_bits(-1)


class TestIsPowerOfTwo(unittest.TestCase):
    def test_powers_of_two(self):
        self.assertTrue(is_power_of_two(1))
        self.assertTrue(is_power_of_two(2))
        self.assertTrue(is_power_of_two(1024))

    def test_not_powers_of_two(self):
        self.assertFalse(is_power_of_two(0))
        self.assertFalse(is_power_of_two(3))
        self.assertFalse(is_power_of_two(18))

    def test_type_errors(self):
        with self.assertRaises(TypeError):
            is_power_of_two("8")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_power_of_two(True)  # type: ignore[arg-type]


class TestNextPrevPowerOfTwo(unittest.TestCase):
    def test_next_power_of_two(self):
        self.assertEqual(next_power_of_two(0), 1)
        self.assertEqual(next_power_of_two(1), 1)
        self.assertEqual(next_power_of_two(5), 8)
        self.assertEqual(next_power_of_two(16), 16)
        self.assertEqual(next_power_of_two(17), 32)

    def test_prev_power_of_two(self):
        self.assertEqual(prev_power_of_two(0), 0)
        self.assertEqual(prev_power_of_two(1), 1)
        self.assertEqual(prev_power_of_two(5), 4)
        self.assertEqual(prev_power_of_two(16), 16)
        self.assertEqual(prev_power_of_two(17), 16)

    def test_errors(self):
        with self.assertRaises(ValueError):
            next_power_of_two(-1)
        with self.assertRaises(ValueError):
            prev_power_of_two(-1)
        with self.assertRaises(TypeError):
            next_power_of_two("5")  # type: ignore[arg-type]


class TestReverseBits(unittest.TestCase):
    def test_reverse_within_width(self):
        self.assertEqual(reverse_bits(0b0001, 4), 0b1000)
        self.assertEqual(reverse_bits(13, 4), 11)  # 1101 -> 1011
        self.assertEqual(reverse_bits(0, 4), 0)

    def test_default_width(self):
        self.assertEqual(reverse_bits(1), 1)
        self.assertEqual(reverse_bits(0), 0)

    def test_errors(self):
        with self.assertRaises(ValueError):
            reverse_bits(-1, 4)
        with self.assertRaises(ValueError):
            reverse_bits(5, 0)
        with self.assertRaises(TypeError):
            reverse_bits(5, "4")  # type: ignore[arg-type]


class TestRotate(unittest.TestCase):
    def test_rotate_left(self):
        self.assertEqual(rotate_left(0b0001, 1, 4), 0b0010)
        self.assertEqual(rotate_left(0b1000, 1, 4), 0b0001)
        self.assertEqual(rotate_left(0b0011, 2, 4), 0b1100)

    def test_rotate_right(self):
        self.assertEqual(rotate_right(0b1000, 1, 4), 0b0100)
        self.assertEqual(rotate_right(0b0001, 1, 4), 0b1000)
        self.assertEqual(rotate_right(0b1100, 2, 4), 0b0011)

    def test_shift_wraps(self):
        self.assertEqual(rotate_left(0b0001, 5, 4), 0b0010)
        self.assertEqual(rotate_right(0b0001, 5, 4), 0b1000)

    def test_errors(self):
        with self.assertRaises(ValueError):
            rotate_left(-1, 1, 4)
        with self.assertRaises(ValueError):
            rotate_left(1, 1, 0)
        with self.assertRaises(TypeError):
            rotate_left(1, "1", 4)  # type: ignore[arg-type]


class TestBitAccess(unittest.TestCase):
    def test_get_bit(self):
        self.assertEqual(get_bit(0b1010, 0), 0)
        self.assertEqual(get_bit(0b1010, 1), 1)
        self.assertEqual(get_bit(0b1010, 2), 0)
        self.assertEqual(get_bit(0b1010, 3), 1)

    def test_set_bit(self):
        self.assertEqual(set_bit(0b0000, 2), 0b0100)
        self.assertEqual(set_bit(0b1010, 0), 0b1011)

    def test_clear_bit(self):
        self.assertEqual(clear_bit(0b1111, 1), 0b1101)
        self.assertEqual(clear_bit(0b1010, 3), 0b0010)

    def test_toggle_bit(self):
        self.assertEqual(toggle_bit(0b1010, 1), 0b1000)
        self.assertEqual(toggle_bit(0b1010, 0), 0b1011)

    def test_errors(self):
        with self.assertRaises(ValueError):
            get_bit(-1, 0)
        with self.assertRaises(ValueError):
            set_bit(0, -1)
        with self.assertRaises(TypeError):
            get_bit(0, "0")  # type: ignore[arg-type]


class TestEvenOdd(unittest.TestCase):
    def test_is_even(self):
        self.assertTrue(is_even(0))
        self.assertTrue(is_even(4))
        self.assertFalse(is_even(7))

    def test_is_odd(self):
        self.assertFalse(is_odd(0))
        self.assertFalse(is_odd(4))
        self.assertTrue(is_odd(7))

    def test_errors(self):
        with self.assertRaises(TypeError):
            is_even("4")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_odd(True)  # type: ignore[arg-type]


class TestCountTrailingZeros(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(count_trailing_zeros(0), 0)
        self.assertEqual(count_trailing_zeros(1), 0)
        self.assertEqual(count_trailing_zeros(8), 3)
        self.assertEqual(count_trailing_zeros(12), 2)

    def test_errors(self):
        with self.assertRaises(TypeError):
            count_trailing_zeros("4")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            count_trailing_zeros(True)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            count_trailing_zeros(-1)


class TestHasTrailingZeros(unittest.TestCase):
    def test_basic(self):
        self.assertFalse(has_trailing_zeros(0))
        self.assertFalse(has_trailing_zeros(1))
        self.assertTrue(has_trailing_zeros(8))
        self.assertTrue(has_trailing_zeros(12))

    def test_errors(self):
        with self.assertRaises(TypeError):
            has_trailing_zeros("4")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            has_trailing_zeros(True)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            has_trailing_zeros(-1)

class TestCountLeadingZeros(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(count_leading_zeros(1, 8), 7)
        self.assertEqual(count_leading_zeros(8, 8), 4)
        self.assertEqual(count_leading_zeros(0, 8), 8)
        self.assertEqual(count_leading_zeros(255, 8), 0)
        self.assertEqual(count_leading_zeros(0b0100, 4), 1)

    def test_width_one(self):
        self.assertEqual(count_leading_zeros(0, 1), 1)
        self.assertEqual(count_leading_zeros(1, 1), 0)

    def test_large_width(self):
        self.assertEqual(count_leading_zeros(1, 32), 31)
        self.assertEqual(count_leading_zeros(0, 32), 32)

    def test_value_too_wide(self):
        with self.assertRaises(ValueError):
            count_leading_zeros(256, 8)
        with self.assertRaises(ValueError):
            count_leading_zeros(16, 4)

    def test_errors(self):
        with self.assertRaises(TypeError):
            count_leading_zeros("1", 8)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            count_leading_zeros(1, "8")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            count_leading_zeros(True, 8)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            count_leading_zeros(1, True)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            count_leading_zeros(-1, 8)
        with self.assertRaises(ValueError):
            count_leading_zeros(1, 0)
        with self.assertRaises(ValueError):
            count_leading_zeros(1, -8)


class TestHasLeadingZeros(unittest.TestCase):
    def test_basic(self):
        self.assertTrue(has_leading_zeros(1, 8))
        self.assertFalse(has_leading_zeros(255, 8))
        self.assertTrue(has_leading_zeros(0, 8))
        self.assertFalse(has_leading_zeros(0b1111, 4))

    def test_consistency(self):
        for v, w in [(0, 8), (1, 8), (7, 8), (128, 8), (255, 8), (3, 16)]:
            self.assertEqual(
                has_leading_zeros(v, w),
                count_leading_zeros(v, w) > 0,
            )

    def test_errors(self):
        with self.assertRaises(TypeError):
            has_leading_zeros("1", 8)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            has_leading_zeros(256, 8)


class TestCountLeadingOnes(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(count_leading_ones(255, 8), 8)
        self.assertEqual(count_leading_ones(128, 8), 1)
        self.assertEqual(count_leading_ones(0, 8), 0)
        self.assertEqual(count_leading_ones(254, 8), 7)
        self.assertEqual(count_leading_ones(0b0100, 4), 0)

    def test_width_one(self):
        self.assertEqual(count_leading_ones(0, 1), 0)
        self.assertEqual(count_leading_ones(1, 1), 1)

    def test_large_width(self):
        self.assertEqual(count_leading_ones(0, 32), 0)
        self.assertEqual(count_leading_ones(0xFFFFFFFF, 32), 32)
        self.assertEqual(count_leading_ones(1, 32), 0)

    def test_value_too_wide(self):
        with self.assertRaises(ValueError):
            count_leading_ones(256, 8)
        with self.assertRaises(ValueError):
            count_leading_ones(16, 4)

    def test_errors(self):
        with self.assertRaises(TypeError):
            count_leading_ones("1", 8)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            count_leading_ones(1, "8")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            count_leading_ones(True, 8)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            count_leading_ones(1, True)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            count_leading_ones(-1, 8)
        with self.assertRaises(ValueError):
            count_leading_ones(1, 0)
        with self.assertRaises(ValueError):
            count_leading_ones(1, -8)


class TestHasLeadingOnes(unittest.TestCase):
    def test_basic(self):
        self.assertTrue(has_leading_ones(255, 8))
        self.assertFalse(has_leading_ones(0, 8))
        self.assertTrue(has_leading_ones(128, 8))
        self.assertFalse(has_leading_ones(0b0111, 4))

    def test_consistency(self):
        for v, w in [(0, 8), (1, 8), (7, 8), (128, 8), (255, 8), (3, 16), (0xFFFFFFFF, 32)]:
            self.assertEqual(
                has_leading_ones(v, w),
                count_leading_ones(v, w) > 0,
            )

    def test_errors(self):
        with self.assertRaises(TypeError):
            has_leading_ones("1", 8)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            has_leading_ones(256, 8)


class TestClearLowestSetBit(unittest.TestCase):
    def test_clear_lowest_set_bit(self):
        self.assertEqual(clear_lowest_set_bit(0), 0)
        self.assertEqual(clear_lowest_set_bit(1), 0)
        self.assertEqual(clear_lowest_set_bit(10), 8)
        self.assertEqual(clear_lowest_set_bit(12), 8)
        self.assertEqual(clear_lowest_set_bit(0b1010), 0b1000)
        self.assertEqual(clear_lowest_set_bit(0b1000), 0)
        # clearing repeatedly yields 0 and decrements set-bit count by 1
        v = 0b1111
        for expected in (0b1110, 0b1100, 0b1000, 0):
            v = clear_lowest_set_bit(v)
            self.assertEqual(v, expected)

    def test_clear_lowest_set_bit_errors(self):
        with self.assertRaises(TypeError):
            clear_lowest_set_bit("1")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            clear_lowest_set_bit(True)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            clear_lowest_set_bit(-1)


class TestIsolateLowestSetBit(unittest.TestCase):
    def test_isolate_lowest_set_bit(self):
        self.assertEqual(isolate_lowest_set_bit(0), 0)
        self.assertEqual(isolate_lowest_set_bit(1), 1)  # 0b1
        self.assertEqual(isolate_lowest_set_bit(2), 2)  # 0b10
        self.assertEqual(isolate_lowest_set_bit(10), 2)  # 0b1010 -> 0b0010
        self.assertEqual(isolate_lowest_set_bit(12), 4)  # 0b1100 -> 0b0100
        self.assertEqual(isolate_lowest_set_bit(0b1010), 0b0010)
        self.assertEqual(isolate_lowest_set_bit(0b1000), 0b1000)
        # only the lowest set bit survives
        self.assertEqual(isolate_lowest_set_bit(0b1111), 0b0001)
        self.assertEqual(isolate_lowest_set_bit(0b1100000), 0b0100000)

    def test_isolate_lowest_set_bit_is_power_of_two(self):
        for value in range(1, 1024):
            isolated = isolate_lowest_set_bit(value)
            self.assertTrue(is_power_of_two(isolated) or isolated == 0)

    def test_isolate_lowest_set_bit_errors(self):
        with self.assertRaises(TypeError):
            isolate_lowest_set_bit("1")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            isolate_lowest_set_bit(True)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            isolate_lowest_set_bit(-1)


class TestCountTrailingOnes(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(count_trailing_ones(0), 0)
        self.assertEqual(count_trailing_ones(1), 1)
        self.assertEqual(count_trailing_ones(5), 1)  # 0b101
        self.assertEqual(count_trailing_ones(7), 3)  # 0b111
        self.assertEqual(count_trailing_ones(8), 0)  # 0b1000
        self.assertEqual(count_trailing_ones(15), 4)  # 0b1111
        self.assertEqual(count_trailing_ones(11), 2)  # 0b1011

    def test_errors(self):
        with self.assertRaises(TypeError):
            count_trailing_ones("4")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            count_trailing_ones(True)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            count_trailing_ones(-1)


class TestHasTrailingOnes(unittest.TestCase):
    def test_basic(self):
        self.assertFalse(has_trailing_ones(0))
        self.assertTrue(has_trailing_ones(1))
        self.assertTrue(has_trailing_ones(5))  # 0b101
        self.assertTrue(has_trailing_ones(7))  # 0b111
        self.assertFalse(has_trailing_ones(8))  # 0b1000
        self.assertTrue(has_trailing_ones(15))

    def test_consistency(self):
        for v in range(0, 200):
            self.assertEqual(
                has_trailing_ones(v),
                count_trailing_ones(v) > 0,
            )

    def test_errors(self):
        with self.assertRaises(TypeError):
            has_trailing_ones("4")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            has_trailing_ones(True)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            has_trailing_ones(-1)


class TestBitParity(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(bit_parity(0), 0)
        self.assertEqual(bit_parity(5), 0)
        self.assertEqual(bit_parity(7), 1)

    def test_errors(self):
        with self.assertRaises(TypeError):
            bit_parity("4")  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            bit_parity(-1)


class TestFindFirstSetBit(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(find_first_set_bit(0), -1)
        self.assertEqual(find_first_set_bit(1), 0)
        self.assertEqual(find_first_set_bit(2), 1)
        self.assertEqual(find_first_set_bit(8), 3)
        self.assertEqual(find_first_set_bit(12), 2)
        self.assertEqual(find_first_set_bit(0b1010), 1)
        self.assertEqual(find_first_set_bit(0b1000), 3)

    def test_consistency_with_trailing_zeros(self):
        for v in range(1, 1024):
            self.assertEqual(find_first_set_bit(v), count_trailing_zeros(v))

    def test_errors(self):
        with self.assertRaises(TypeError):
            find_first_set_bit("4")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            find_first_set_bit(True)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            find_first_set_bit(-1)


class TestFindLastSetBit(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(find_last_set_bit(0), -1)
        self.assertEqual(find_last_set_bit(1), 0)
        self.assertEqual(find_last_set_bit(2), 1)
        self.assertEqual(find_last_set_bit(8), 3)
        self.assertEqual(find_last_set_bit(12), 3)
        self.assertEqual(find_last_set_bit(0b1010), 3)
        self.assertEqual(find_last_set_bit(0b1000), 3)

    def test_consistency_with_bit_length(self):
        for v in range(1, 1024):
            self.assertEqual(find_last_set_bit(v), v.bit_length() - 1)

    def test_errors(self):
        with self.assertRaises(TypeError):
            find_last_set_bit("4")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            find_last_set_bit(True)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            find_last_set_bit(-1)


if __name__ == "__main__":
    unittest.main()
