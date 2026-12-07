"""Tests for the backoff strategy utilities."""

import math
import unittest

from backoff_utils import (
    backoff_delay,
    constant_backoff,
    exponential_backoff,
    full_jitter_backoff,
    jittered_backoff,
    linear_backoff,
)


class TestBackoffUtils(unittest.TestCase):
    def test_constant_backoff(self):
        self.assertEqual(constant_backoff(1.0), 1.0)
        self.assertEqual(constant_backoff(0.5), 0.5)
        self.assertEqual(constant_backoff(1.0, attempt=1), 1.0)
        self.assertEqual(constant_backoff(1.0, attempt=5), 1.0)

    def test_constant_backoff_validation(self):
        with self.assertRaises(ValueError):
            constant_backoff(-1.0)
        with self.assertRaises(TypeError):
            constant_backoff("x")

    def test_exponential_backoff_uncapped(self):
        self.assertEqual(exponential_backoff(1.0, 2.0, 100.0, attempt=1), 2.0)
        self.assertEqual(exponential_backoff(1.0, 3.0, 100.0, attempt=1), 3.0)
        self.assertEqual(exponential_backoff(1.0, 2.0, 100.0, attempt=2), 4.0)
        self.assertEqual(exponential_backoff(1.0, 2.0, 100.0, attempt=3), 8.0)

    def test_exponential_backoff_capped(self):
        self.assertEqual(exponential_backoff(10.0, 2.0, 15.0, attempt=1), 15.0)
        self.assertEqual(exponential_backoff(10.0, 100.0, 15.0, attempt=1), 15.0)

    def test_exponential_backoff_validation(self):
        with self.assertRaises(ValueError):
            exponential_backoff(-1.0, 2.0, 100.0)
        with self.assertRaises(ValueError):
            exponential_backoff(1.0, 0.5, 100.0)
        with self.assertRaises(ValueError):
            exponential_backoff(1.0, 2.0, -1.0)
        with self.assertRaises(TypeError):
            exponential_backoff("x", 2.0, 100.0)
        with self.assertRaises(TypeError):
            exponential_backoff(1.0, "x", 100.0)
        with self.assertRaises(TypeError):
            exponential_backoff(1.0, 2.0, "x")
        with self.assertRaises(TypeError):
            exponential_backoff(1.0, 2.0, 100.0, attempt="x")
        with self.assertRaises(ValueError):
            exponential_backoff(1.0, 2.0, 100.0, attempt=0)

    def test_backoff_delay_constant(self):
        self.assertEqual(backoff_delay(strategy="constant", delay=2.5), 2.5)
        self.assertEqual(backoff_delay(strategy="constant", delay=2.5, attempt=3), 2.5)

    def test_backoff_delay_exponential(self):
        call = dict(initial=1.0, factor=2.0, max_delay=50.0, attempt=1)
        self.assertEqual(backoff_delay(strategy="exponential", **call), 2.0)
        call = dict(initial=1.0, factor=2.0, max_delay=50.0, attempt=2)
        self.assertEqual(backoff_delay(strategy="exponential", **call), 4.0)
        call = dict(initial=1.0, factor=2.0, max_delay=50.0, attempt=3)
        self.assertEqual(backoff_delay(strategy="exponential", **call), 8.0)

    def test_backoff_delay_default_strategy(self):
        self.assertEqual(backoff_delay(delay=3.0), 3.0)

    def test_backoff_delay_unknown_strategy(self):
        with self.assertRaises(ValueError):
            backoff_delay(strategy="nonexistent", delay=1.0)

    def test_backoff_delay_validation(self):
        with self.assertRaises(TypeError):
            backoff_delay(strategy="constant", delay=1.0, attempt="x")
        with self.assertRaises(ValueError):
            backoff_delay(strategy="constant", delay=1.0, attempt=0)

    def test_backoff_delay_missing_constant_param(self):
        with self.assertRaises(ValueError):
            backoff_delay(strategy="constant")

    def test_backoff_delay_missing_exponential_params(self):
        with self.assertRaises(ValueError):
            backoff_delay(strategy="exponential")
        with self.assertRaises(ValueError):
            backoff_delay(strategy="exponential", initial=1.0)
        with self.assertRaises(ValueError):
            backoff_delay(strategy="exponential", initial=1.0, factor=2.0)

    def test_jittered_backoff_bounds(self):
        for _ in range(100):
            value = jittered_backoff(10.0, 0.2)
            self.assertGreaterEqual(value, 8.0)
            self.assertLessEqual(value, 12.0)

    def test_jittered_backoff_zero_jitter(self):
        self.assertEqual(jittered_backoff(5.0, 0.0), 5.0)

    def test_jittered_backoff_negative_delay_raises(self):
        with self.assertRaises(ValueError):
            jittered_backoff(-1.0)

    def test_jittered_backoff_bad_jitter_raises(self):
        with self.assertRaises(ValueError):
            jittered_backoff(1.0, 1.5)
        with self.assertRaises(ValueError):
            jittered_backoff(1.0, -0.1)

    def test_jittered_backoff_type_errors(self):
        with self.assertRaises(TypeError):
            jittered_backoff("x")
        with self.assertRaises(TypeError):
            jittered_backoff(1.0, "x")

    def test_constant_backoff_rejects_non_finite(self):
        for value in (float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                constant_backoff(value)

    def test_exponential_backoff_rejects_non_finite(self):
        for value in (float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                exponential_backoff(value, 2.0, 100.0)
            with self.assertRaises(ValueError):
                exponential_backoff(1.0, value, 100.0)
            with self.assertRaises(ValueError):
                exponential_backoff(1.0, 2.0, value)

    def test_exponential_backoff_overflow_caps_at_max_delay(self):
        # ``factor ** attempt`` overflows the float range; the delay must be
        # capped at ``max_delay`` rather than raising OverflowError.
        self.assertEqual(exponential_backoff(1.0, 1e200, 100.0, attempt=2), 100.0)
        self.assertEqual(exponential_backoff(1.0, 1e308, 50.0, attempt=2), 50.0)
        self.assertEqual(exponential_backoff(1.0, 2.0, 100.0, attempt=2000), 100.0)
        # An integer factor produces an exact huge int that overflows on the
        # int-to-float conversion; it must also be capped.
        self.assertEqual(exponential_backoff(1.0, 2, 100.0, attempt=2000), 100.0)

    def test_exponential_backoff_overflow_tiny_initial(self):
        # A tiny ``initial`` scales the overflowing power back below
        # ``max_delay``; the result must be finite and correct, not capped.
        value = exponential_backoff(1e-300, 1e200, 1e308, attempt=2)
        self.assertTrue(math.isfinite(value))
        self.assertTrue(math.isclose(value, 1e100, rel_tol=1e-6))

    def test_exponential_backoff_zero_initial_overflow(self):
        # ``initial == 0`` must yield 0.0 even when the power overflows.
        self.assertEqual(exponential_backoff(0.0, 1e200, 100.0, attempt=2), 0.0)
        self.assertEqual(exponential_backoff(0.0, 2, 100.0, attempt=2000), 0.0)

    def test_jittered_backoff_rejects_non_finite(self):
        for value in (float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                jittered_backoff(value)
            with self.assertRaises(ValueError):
                jittered_backoff(1.0, value)


class TestLinearBackoff(unittest.TestCase):
    def test_linear_backoff_grows(self):
        self.assertEqual(linear_backoff(1.0, 2.0, 100.0, attempt=1), 3.0)
        self.assertEqual(linear_backoff(1.0, 2.0, 100.0, attempt=2), 5.0)
        self.assertEqual(linear_backoff(1.0, 2.0, 100.0, attempt=3), 7.0)
        self.assertEqual(linear_backoff(0.0, 5.0, 100.0, attempt=4), 20.0)

    def test_linear_backoff_capped(self):
        self.assertEqual(linear_backoff(1.0, 2.0, 4.0, attempt=2), 4.0)
        self.assertEqual(linear_backoff(10.0, 100.0, 15.0, attempt=1), 15.0)

    def test_linear_backoff_validation(self):
        with self.assertRaises(ValueError):
            linear_backoff(-1.0, 2.0, 100.0)
        with self.assertRaises(ValueError):
            linear_backoff(1.0, -2.0, 100.0)
        with self.assertRaises(ValueError):
            linear_backoff(1.0, 2.0, -1.0)
        with self.assertRaises(TypeError):
            linear_backoff("x", 2.0, 100.0)
        with self.assertRaises(TypeError):
            linear_backoff(1.0, "x", 100.0)
        with self.assertRaises(TypeError):
            linear_backoff(1.0, 2.0, "x")
        with self.assertRaises(TypeError):
            linear_backoff(1.0, 2.0, 100.0, attempt="x")
        with self.assertRaises(ValueError):
            linear_backoff(1.0, 2.0, 100.0, attempt=0)

    def test_linear_backoff_rejects_non_finite(self):
        for value in (float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                linear_backoff(value, 2.0, 100.0)
            with self.assertRaises(ValueError):
                linear_backoff(1.0, value, 100.0)
            with self.assertRaises(ValueError):
                linear_backoff(1.0, 2.0, value)


class TestFullJitterBackoff(unittest.TestCase):
    def test_full_jitter_backoff_bounds(self):
        for _ in range(100):
            value = full_jitter_backoff(10.0)
            self.assertGreaterEqual(value, 0.0)
            self.assertLessEqual(value, 10.0)

    def test_full_jitter_backoff_zero_delay(self):
        self.assertEqual(full_jitter_backoff(0.0), 0.0)

    def test_full_jitter_backoff_with_max_delay(self):
        for _ in range(100):
            value = full_jitter_backoff(100.0, max_delay=10.0)
            self.assertGreaterEqual(value, 0.0)
            self.assertLessEqual(value, 10.0)

    def test_full_jitter_backoff_negative_delay_raises(self):
        with self.assertRaises(ValueError):
            full_jitter_backoff(-1.0)

    def test_full_jitter_backoff_bad_max_delay_raises(self):
        with self.assertRaises(ValueError):
            full_jitter_backoff(1.0, max_delay=-1.0)
        with self.assertRaises(TypeError):
            full_jitter_backoff(1.0, max_delay="x")

    def test_full_jitter_backoff_type_errors(self):
        with self.assertRaises(TypeError):
            full_jitter_backoff("x")

    def test_full_jitter_backoff_rejects_non_finite(self):
        for value in (float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                full_jitter_backoff(value)
            with self.assertRaises(ValueError):
                full_jitter_backoff(1.0, max_delay=value)


class TestBackoffDelayLinear(unittest.TestCase):
    def test_backoff_delay_linear(self):
        call = dict(base=1.0, increment=2.0, max_delay=100.0, attempt=1)
        self.assertEqual(backoff_delay(strategy="linear", **call), 3.0)
        call = dict(base=1.0, increment=2.0, max_delay=100.0, attempt=2)
        self.assertEqual(backoff_delay(strategy="linear", **call), 5.0)

    def test_backoff_delay_linear_capped(self):
        call = dict(base=1.0, increment=2.0, max_delay=4.0, attempt=2)
        self.assertEqual(backoff_delay(strategy="linear", **call), 4.0)

    def test_backoff_delay_linear_missing_params(self):
        with self.assertRaises(ValueError):
            backoff_delay(strategy="linear")
        with self.assertRaises(ValueError):
            backoff_delay(strategy="linear", base=1.0)
        with self.assertRaises(ValueError):
            backoff_delay(strategy="linear", base=1.0, increment=2.0)


class TestBackoffDelayFullJitter(unittest.TestCase):
    def test_backoff_delay_full_jitter(self):
        for _ in range(50):
            value = backoff_delay(strategy="full_jitter", delay=10.0)
            self.assertGreaterEqual(value, 0.0)
            self.assertLessEqual(value, 10.0)

    def test_backoff_delay_full_jitter_with_max_delay(self):
        for _ in range(50):
            value = backoff_delay(
                strategy="full_jitter", delay=100.0, max_delay=10.0
            )
            self.assertGreaterEqual(value, 0.0)
            self.assertLessEqual(value, 10.0)

    def test_backoff_delay_full_jitter_missing_param(self):
        with self.assertRaises(ValueError):
            backoff_delay(strategy="full_jitter")


if __name__ == "__main__":
    unittest.main()
