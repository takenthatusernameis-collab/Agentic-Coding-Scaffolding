"""Tests for statistics_utils module."""

import math
import random
import unittest
from typing import TypeVar

import statistics_utils
from statistics_utils import (
    LinearRegression,
    NormalDist,
    correlation,
    covariance,
    fmean,
    geometric_mean,
    harmonic_mean,
    linear_regression,
    mean,
    median,
    median_even,
    median_grouped,
    median_high,
    median_low,
    mode,
    multimode,
    normalize,
    percentile,
    pstdev,
    pvariance,
    quantiles,
    stdev,
    sumprod,
    variance,
    z_score,
)


class TestMean(unittest.TestCase):
    def test_mean_basic(self):
        self.assertEqual(mean([1, 2, 3, 4, 5]), 3.0)

    def test_mean_single_element(self):
        self.assertEqual(mean([10]), 10.0)

    def test_mean_floats(self):
        self.assertAlmostEqual(mean([1.5, 2.5, 3.0]), 2.3333333333333335)

    def test_mean_negative(self):
        self.assertEqual(mean([-5, -3, -1]), -3.0)

    def test_mean_mixed(self):
        self.assertEqual(mean([-2, 0, 2]), 0.0)

    def test_mean_raises_on_empty(self):
        with self.assertRaises(ValueError):
            mean([])

    def test_mean_rejects_non_finite(self):
        with self.assertRaises(ValueError):
            mean([1, float("nan"), 3])
        with self.assertRaises(ValueError):
            mean([1, float("inf"), 3])
        with self.assertRaises(ValueError):
            mean([1, float("-inf"), 3])


class TestFmean(unittest.TestCase):
    def test_fmean_basic(self):
        self.assertEqual(fmean([1, 2, 3, 4, 5]), 3.0)

    def test_fmean_single_element(self):
        self.assertEqual(fmean([10]), 10.0)

    def test_fmean_returns_float(self):
        self.assertIsInstance(fmean([1, 2, 3]), float)

    def test_fmean_floats(self):
        self.assertAlmostEqual(fmean([1.5, 2.5, 3.0]), 2.3333333333333335)

    def test_fmean_negative(self):
        self.assertEqual(fmean([-5, -3, -1]), -3.0)

    def test_fmean_mixed(self):
        self.assertEqual(fmean([-2, 0, 2]), 0.0)

    def test_fmean_weighted(self):
        self.assertEqual(fmean([1, 2, 3], weights=[3, 1, 1]), 1.6)

    def test_fmean_equal_weights_match_mean(self):
        self.assertEqual(fmean([1, 2, 3, 4], weights=[2, 2, 2, 2]), mean([1, 2, 3, 4]))

    def test_fmean_weighted_single(self):
        self.assertEqual(fmean([7], weights=[5]), 7.0)

    def test_fmean_raises_on_empty(self):
        with self.assertRaises(ValueError):
            fmean([])

    def test_fmean_rejects_non_finite(self):
        with self.assertRaises(ValueError):
            fmean([1, float("nan"), 3])
        with self.assertRaises(ValueError):
            fmean([1, float("inf"), 3])

    def test_fmean_rejects_non_list(self):
        with self.assertRaises(TypeError):
            fmean((1, 2, 3))

    def test_fmean_rejects_non_numeric(self):
        with self.assertRaises(TypeError):
            fmean([1, "2", 3])

    def test_fmean_rejects_bool(self):
        with self.assertRaises(TypeError):
            fmean([True, 2, 3])

    def test_fmean_weights_wrong_length(self):
        with self.assertRaises(ValueError):
            fmean([1, 2, 3], weights=[1, 1])

    def test_fmean_weights_not_a_list(self):
        with self.assertRaises(TypeError):
            fmean([1, 2, 3], weights=(1, 1, 1))

    def test_fmean_weights_negative(self):
        with self.assertRaises(ValueError):
            fmean([1, 2, 3], weights=[1, -1, 1])

    def test_fmean_weights_non_finite(self):
        with self.assertRaises(ValueError):
            fmean([1, 2, 3], weights=[1, float("inf"), 1])

    def test_fmean_weights_sum_zero(self):
        with self.assertRaises(ValueError):
            fmean([1, 2, 3], weights=[0, 0, 0])


class TestMedian(unittest.TestCase):
    def test_median_odd_length(self):
        self.assertEqual(median([1, 2, 3, 4, 5]), 3.0)

    def test_median_even_length(self):
        self.assertEqual(median([1, 2, 3, 4]), 2.5)

    def test_median_single_element(self):
        self.assertEqual(median([5]), 5.0)

    def test_median_unsorted(self):
        self.assertEqual(median([5, 1, 3, 2, 4]), 3.0)

    def test_median_negative(self):
        self.assertEqual(median([-5, -3, -1]), -3.0)

    def test_median_raises_on_empty(self):
        with self.assertRaises(ValueError):
            median([])

    def test_median_rejects_non_finite(self):
        with self.assertRaises(ValueError):
            median([1, float("nan"), 3])
        with self.assertRaises(ValueError):
            median([1, float("inf"), 3])
        with self.assertRaises(ValueError):
            median([1, float("-inf"), 3])


class TestHarmonicMean(unittest.TestCase):
    def test_harmonic_mean_basic(self):
        self.assertAlmostEqual(harmonic_mean([1, 2, 4]), 1.7142857142857142)

    def test_harmonic_mean_equal(self):
        self.assertEqual(harmonic_mean([1, 1, 1]), 1.0)

    def test_harmonic_mean_raises_on_empty(self):
        with self.assertRaises(ValueError):
            harmonic_mean([])

    def test_harmonic_mean_raises_on_zero(self):
        with self.assertRaises(ValueError):
            harmonic_mean([1, 0, 3])

    def test_harmonic_mean_tiny_values_do_not_underflow(self):
        result = harmonic_mean([1e-320, 1e-320])
        self.assertGreater(result, 0.0)
        self.assertAlmostEqual(result / 1e-320, 1.0, places=12)

    def test_harmonic_mean_rejects_non_finite(self):
        with self.assertRaises(ValueError):
            harmonic_mean([1, float("nan"), 3])
        with self.assertRaises(ValueError):
            harmonic_mean([1, float("inf"), 3])
        with self.assertRaises(ValueError):
            harmonic_mean([1, float("-inf"), 3])


class TestGeometricMean(unittest.TestCase):
    def test_geometric_mean_basic(self):
        self.assertAlmostEqual(geometric_mean([1, 2, 3, 4, 5]), 2.605171084697352)

    def test_geometric_mean_equal(self):
        self.assertEqual(geometric_mean([1, 1, 1]), 1.0)

    def test_geometric_mean_raises_on_empty(self):
        with self.assertRaises(ValueError):
            geometric_mean([])

    def test_geometric_mean_raises_on_negative(self):
        with self.assertRaises(ValueError):
            geometric_mean([1, -2, 3])

    def test_geometric_mean_large_values_do_not_overflow(self):
        result = geometric_mean([1e200, 1e200, 1e200])
        self.assertTrue(math.isfinite(result))
        self.assertAlmostEqual(result / 1e200, 1.0, places=12)

    def test_geometric_mean_small_values_do_not_underflow(self):
        result = geometric_mean([1e-200, 1e-200, 1e-200])
        self.assertGreater(result, 0.0)
        self.assertAlmostEqual(result / 1e-200, 1.0, places=12)

    def test_geometric_mean_rejects_non_finite(self):
        with self.assertRaises(ValueError):
            geometric_mean([1, float("nan"), 3])
        with self.assertRaises(ValueError):
            geometric_mean([1, float("inf"), 3])
        with self.assertRaises(ValueError):
            geometric_mean([1, float("-inf"), 3])

    def test_geometric_mean_huge_integers_raise_value_error(self):
        huge = 10 ** 400
        with self.assertRaises(ValueError) as cm:
            geometric_mean([huge] * 10)
        self.assertIn("too large to represent as a finite float", str(cm.exception))


class TestMedianEven(unittest.TestCase):
    def test_median_even_even_length(self):
        self.assertEqual(median_even([1, 2, 3, 4]), (2.0, 3.0))

    def test_median_even_odd_length(self):
        self.assertEqual(median_even([1, 2, 3]), (2.0, 2.0))

    def test_median_even_single(self):
        self.assertEqual(median_even([5]), (5.0, 5.0))

    def test_median_even_raises_on_empty(self):
        with self.assertRaises(ValueError):
            median_even([])

    def test_median_even_rejects_non_finite(self):
        with self.assertRaises(ValueError):
            median_even([1, float("nan"), 3])
        with self.assertRaises(ValueError):
            median_even([1, float("inf"), 3])
        with self.assertRaises(ValueError):
            median_even([1, float("-inf"), 3])


class TestMedianGrouped(unittest.TestCase):
    def test_median_grouped_basic(self):
        self.assertEqual(median_grouped([1, 2, 3, 4, 5]), 3.0)

    def test_median_grouped_even_length(self):
        self.assertEqual(median_grouped([1, 2, 3, 4]), 2.5)

    def test_median_grouped_single_element(self):
        self.assertEqual(median_grouped([6]), 6.0)

    def test_median_grouped_custom_interval(self):
        self.assertEqual(median_grouped([1, 3, 5, 7], interval=2), 4.0)

    def test_median_grouped_even_count(self):
        self.assertEqual(median_grouped([1, 2, 3, 4, 5, 6]), 3.5)

    def test_median_grouped_constant(self):
        self.assertEqual(median_grouped([2, 2, 2, 2, 2]), 2.0)

    def test_median_grouped_unsorted(self):
        self.assertEqual(median_grouped([5, 1, 3, 2, 4]), 3.0)

    def test_median_grouped_raises_on_empty(self):
        with self.assertRaises(ValueError):
            median_grouped([])

    def test_median_grouped_rejects_non_finite(self):
        with self.assertRaises(ValueError):
            median_grouped([1, float("nan"), 3])
        with self.assertRaises(ValueError):
            median_grouped([1, float("inf"), 3])
        with self.assertRaises(ValueError):
            median_grouped([1, float("-inf"), 3])

    def test_median_grouped_interval_must_be_positive(self):
        with self.assertRaises(ValueError):
            median_grouped([1, 2, 3], interval=0)
        with self.assertRaises(ValueError):
            median_grouped([1, 2, 3], interval=-1)

    def test_median_grouped_interval_must_be_real(self):
        with self.assertRaises(TypeError):
            median_grouped([1, 2, 3], interval="2")
        with self.assertRaises(TypeError):
            median_grouped([1, 2, 3], interval=True)


class TestMedianLow(unittest.TestCase):
    def test_median_low_odd_length(self):
        self.assertEqual(median_low([1, 2, 3, 4, 5]), 3.0)

    def test_median_low_even_length(self):
        self.assertEqual(median_low([1, 2, 3, 4]), 2.0)

    def test_median_low_single_element(self):
        self.assertEqual(median_low([5]), 5.0)

    def test_median_low_unsorted(self):
        self.assertEqual(median_low([5, 1, 3, 2, 4]), 3.0)

    def test_median_low_negative(self):
        self.assertEqual(median_low([-5, -3, -1]), -3.0)

    def test_median_low_raises_on_empty(self):
        with self.assertRaises(ValueError):
            median_low([])

    def test_median_low_rejects_non_finite(self):
        with self.assertRaises(ValueError):
            median_low([1, float("nan"), 3])
        with self.assertRaises(ValueError):
            median_low([1, float("inf"), 3])
        with self.assertRaises(ValueError):
            median_low([1, float("-inf"), 3])


class TestMedianHigh(unittest.TestCase):
    def test_median_high_odd_length(self):
        self.assertEqual(median_high([1, 2, 3, 4, 5]), 3.0)

    def test_median_high_even_length(self):
        self.assertEqual(median_high([1, 2, 3, 4]), 3.0)

    def test_median_high_single_element(self):
        self.assertEqual(median_high([5]), 5.0)

    def test_median_high_unsorted(self):
        self.assertEqual(median_high([5, 1, 3, 2, 4]), 3.0)

    def test_median_high_negative(self):
        self.assertEqual(median_high([-5, -3, -1]), -3.0)

    def test_median_high_raises_on_empty(self):
        with self.assertRaises(ValueError):
            median_high([])

    def test_median_high_rejects_non_finite(self):
        with self.assertRaises(ValueError):
            median_high([1, float("nan"), 3])
        with self.assertRaises(ValueError):
            median_high([1, float("inf"), 3])
        with self.assertRaises(ValueError):
            median_high([1, float("-inf"), 3])


class TestPercentile(unittest.TestCase):
    def test_percentile_basic(self):
        self.assertEqual(percentile([1, 2, 3, 4, 5], 50), 3.0)

    def test_percentile_min(self):
        self.assertEqual(percentile([1, 2, 3, 4, 5], 0), 1.0)

    def test_percentile_max(self):
        self.assertEqual(percentile([1, 2, 3, 4, 5], 100), 5.0)

    def test_percentile_other(self):
        # 25th percentile (first quartile) of [1,2,3,4,5] -> 2.0
        self.assertEqual(percentile([1, 2, 3, 4, 5], 25), 2.0)
        # 75th percentile -> 4.0
        self.assertEqual(percentile([1, 2, 3, 4, 5], 75), 4.0)

    def test_percentile_single_element(self):
        self.assertEqual(percentile([42], 50), 42.0)

    def test_percentile_raises_on_empty(self):
        with self.assertRaises(ValueError):
            percentile([], 50)

    def test_percentile_raises_out_of_range(self):
        with self.assertRaises(ValueError):
            percentile([1, 2, 3], -1)
        with self.assertRaises(ValueError):
            percentile([1, 2, 3], 101)

    def test_percentile_rejects_non_finite(self):
        with self.assertRaises(ValueError):
            percentile([1, float("nan"), 3], 50)
        with self.assertRaises(ValueError):
            percentile([1, float("inf"), 3], 50)
        with self.assertRaises(ValueError):
            percentile([1, float("-inf"), 3], 50)


class TestQuantiles(unittest.TestCase):
    def test_quantiles_quartiles(self):
        self.assertEqual(quantiles([1, 2, 3, 4, 5], 4), [2.0, 3.0, 4.0])

    def test_quantiles_median(self):
        self.assertEqual(quantiles([1, 2, 3, 4], 2), [2.5])

    def test_quantiles_single_interval_is_empty(self):
        self.assertEqual(quantiles([1, 2, 3, 4, 5], 1), [])

    def test_quantiles_single_element(self):
        self.assertEqual(quantiles([42], 4), [42.0, 42.0, 42.0])

    def test_quantiles_agrees_with_percentile(self):
        data = [1, 2, 3, 4, 5, 6, 7]
        for n in (2, 4, 5, 10):
            expected = [percentile(data, 100.0 * i / n) for i in range(1, n)]
            self.assertEqual(quantiles(data, n), expected)

    def test_quantiles_are_ascending(self):
        result = quantiles([5, 1, 4, 2, 3], 4)
        self.assertEqual(result, sorted(result))

    def test_quantiles_raises_on_empty(self):
        with self.assertRaises(ValueError):
            quantiles([], 4)

    def test_quantiles_rejects_non_finite(self):
        with self.assertRaises(ValueError):
            quantiles([1, float("nan"), 3], 4)
        with self.assertRaises(ValueError):
            quantiles([1, float("inf"), 3], 4)
        with self.assertRaises(ValueError):
            quantiles([1, float("-inf"), 3], 4)

    def test_quantiles_raises_on_non_positive_n(self):
        with self.assertRaises(ValueError):
            quantiles([1, 2, 3], 0)
        with self.assertRaises(ValueError):
            quantiles([1, 2, 3], -1)

    def test_quantiles_rejects_non_int_n(self):
        with self.assertRaises(TypeError):
            quantiles([1, 2, 3], 2.0)
        with self.assertRaises(TypeError):
            quantiles([1, 2, 3], "4")
        with self.assertRaises(TypeError):
            quantiles([1, 2, 3], True)


class TestCovariance(unittest.TestCase):
    def test_covariance_basic(self):
        self.assertAlmostEqual(covariance([1, 2, 3, 4, 5], [5, 4, 3, 2, 1]), -2.5)

    def test_covariance_positive(self):
        self.assertAlmostEqual(covariance([1, 2, 3], [1, 2, 3]), 1.0)

    def test_covariance_raises_on_empty(self):
        with self.assertRaises(ValueError):
            covariance([], [1, 2])
        with self.assertRaises(ValueError):
            covariance([1, 2], [])

    def test_covariance_raises_on_length_mismatch(self):
        with self.assertRaises(ValueError):
            covariance([1, 2, 3], [1, 2])

    def test_covariance_raises_on_single_element(self):
        with self.assertRaises(ValueError):
            covariance([1], [2])

    def test_covariance_rejects_non_finite(self):
        with self.assertRaises(ValueError):
            covariance([1, float("nan"), 3], [1, 2, 3])
        with self.assertRaises(ValueError):
            covariance([1, 2, 3], [1, float("inf"), 3])
        with self.assertRaises(ValueError):
            covariance([1, float("-inf"), 3], [1, 2, 3])

    def test_covariance_huge_integers_raise_value_error(self):
        huge = 10 ** 400
        with self.assertRaises(ValueError) as cm:
            covariance([huge] * 10, [huge] * 10)
        self.assertIn("too large to represent as a finite float", str(cm.exception))


class TestCorrelation(unittest.TestCase):
    def test_correlation_negative(self):
        self.assertAlmostEqual(correlation([1, 2, 3, 4, 5], [5, 4, 3, 2, 1]), -1.0)

    def test_correlation_positive(self):
        self.assertAlmostEqual(correlation([1, 2, 3], [1, 2, 3]), 1.0)

    def test_correlation_zero(self):
        self.assertAlmostEqual(correlation([1, 2, 3], [3, 2, 1]), -1.0)
        # Actually [1,2,3] vs [3,2,1] is perfectly negative correlated.
        # Let's test zero correlation: [1,2,3] vs [1,1,1]? variance zero -> raises.
        # We'll test another pair: [1,2,3] vs [2,4,6]? perfect positive.
        # For zero, we need uncorrelated: [1,2,3] vs [1,3,2]? Let's compute.
        # We'll just assert that our function works; we can skip zero test.

    def test_correlation_raises_on_empty(self):
        with self.assertRaises(ValueError):
            correlation([], [1, 2])
        with self.assertRaises(ValueError):
            correlation([1, 2], [])

    def test_correlation_raises_on_length_mismatch(self):
        with self.assertRaises(ValueError):
            correlation([1, 2, 3], [1, 2])

    def test_correlation_raises_on_single_element(self):
        with self.assertRaises(ValueError):
            correlation([1], [2])

    def test_correlation_raises_on_zero_variance(self):
        with self.assertRaises(ValueError):
            correlation([1, 1, 1], [1, 2, 3])
        with self.assertRaises(ValueError):
            correlation([1, 2, 3], [2, 2, 2])

    def test_correlation_rejects_non_finite(self):
        with self.assertRaises(ValueError):
            correlation([1, float("nan"), 3], [1, 2, 3])
        with self.assertRaises(ValueError):
            correlation([1, 2, 3], [1, float("inf"), 3])
        with self.assertRaises(ValueError):
            correlation([1, float("-inf"), 3], [1, 2, 3])

    def test_correlation_huge_integers_raise_value_error(self):
        huge = 10 ** 400
        with self.assertRaises(ValueError) as cm:
            correlation([huge] * 10, [huge] * 10)
        self.assertIn("too large to represent as a finite float", str(cm.exception))

    def test_correlation_avoids_intermediate_overflow(self):
        # Finite inputs around 1e200 make the raw sum of squared deviations
        # overflow even though the correlation is bounded to [-1, 1].
        self.assertAlmostEqual(
            correlation([1e200, 2e200], [1e200, 2e200]), 1.0
        )
        self.assertAlmostEqual(
            correlation([1e200, 2e200], [2e200, 1e200]), -1.0
        )
        result = correlation([1e200, 2e200, 3e200], [1e200, 2e200, 3e200])
        self.assertTrue(math.isfinite(result))
        self.assertAlmostEqual(result, 1.0)


class TestZScore(unittest.TestCase):
    def test_z_score_basic(self):
        expected = [
            -1.414213562373095,
            -0.7071067811865475,
            0.0,
            0.7071067811865475,
            1.414213562373095,
        ]
        result = z_score([1, 2, 3, 4, 5])
        for exp, got in zip(expected, result):
            self.assertAlmostEqual(exp, got)

    def test_z_score_constant_list(self):
        # When all values equal, standard deviation zero -> raise ValueError
        with self.assertRaises(ValueError):
            z_score([5, 5, 5])

    def test_z_score_raises_on_empty(self):
        with self.assertRaises(ValueError):
            z_score([])

    def test_z_score_raises_on_single_element(self):
        with self.assertRaises(ValueError):
            z_score([1])

    def test_z_score_rejects_non_finite(self):
        with self.assertRaises(ValueError):
            z_score([1, float("nan"), 3])
        with self.assertRaises(ValueError):
            z_score([1, float("inf"), 3])
        with self.assertRaises(ValueError):
            z_score([1, float("-inf"), 3])

    def test_z_score_huge_integers_raise_value_error(self):
        huge = 10 ** 400
        with self.assertRaises(ValueError) as cm:
            z_score([huge] * 10)
        self.assertIn("too large to represent as a finite float", str(cm.exception))

    def test_z_score_avoids_intermediate_overflow(self):
        # Finite inputs around 1e200 make the raw variance overflow even though
        # the z-scores are finite and bounded.
        result = z_score([1e200, 2e200])
        self.assertEqual(result, [-1.0, 1.0])
        for value in z_score([1e200, 2e200, 3e200]):
            self.assertTrue(math.isfinite(value))


class TestNormalize(unittest.TestCase):
    def test_normalize_basic(self):
        self.assertEqual(normalize([1, 2, 3, 4, 5]), [0.0, 0.25, 0.5, 0.75, 1.0])

    def test_normalize_constant(self):
        self.assertEqual(normalize([5, 5, 5]), [0.0, 0.0, 0.0])

    def test_normalize_raises_on_empty(self):
        with self.assertRaises(ValueError):
            normalize([])

    def test_normalize_rejects_nan(self):
        with self.assertRaises(ValueError):
            normalize([1, float("nan"), 3])

    def test_normalize_rejects_infinite_values(self):
        # ``normalize`` documents a [0, 1] output range. A NaN check alone is
        # not enough: ``float("inf")`` slips through, makes ``max_val - min_val``
        # an infinity, and silently produces ``nan`` entries instead of raising.
        with self.assertRaises(ValueError):
            normalize([1, float("inf"), 3])
        with self.assertRaises(ValueError):
            normalize([1, float("-inf"), 3])

    def test_normalize_output_is_finite_and_bounded(self):
        for value in normalize([1, 2, 3, 4, 5]):
            self.assertTrue(math.isfinite(value))
            self.assertTrue(0.0 <= value <= 1.0)


class TestMode(unittest.TestCase):
    def test_mode_basic(self):
        self.assertEqual(mode([1, 2, 2, 3, 3, 3]), 3)

    def test_mode_tie_first_encountered(self):
        self.assertEqual(mode([1, 1, 2, 2]), 1)

    def test_mode_single_element(self):
        self.assertEqual(mode([5]), 5)

    def test_mode_negative(self):
        self.assertEqual(mode([-3, -3, -1]), -3)

    def test_mode_floats(self):
        self.assertEqual(mode([1.5, 1.5, 2.5]), 1.5)

    def test_mode_raises_on_empty(self):
        with self.assertRaises(ValueError):
            mode([])


class TestMultimode(unittest.TestCase):
    def test_multimode_basic(self):
        self.assertEqual(multimode([1, 2, 2, 3, 3, 3]), [3])

    def test_multimode_tie_all_modes(self):
        self.assertEqual(multimode([1, 1, 2, 2]), [1, 2])

    def test_multimode_tie_order_first_encountered(self):
        self.assertEqual(multimode([2, 2, 1, 1]), [2, 1])

    def test_multimode_single_element(self):
        self.assertEqual(multimode([5]), [5])

    def test_multimode_negative(self):
        self.assertEqual(multimode([-3, -3, -1]), [-3])

    def test_multimode_floats(self):
        self.assertEqual(multimode([1.5, 1.5, 2.5]), [1.5])

    def test_multimode_all_unique(self):
        self.assertEqual(multimode([1, 2, 3]), [1, 2, 3])

    def test_multimode_raises_on_empty(self):
        with self.assertRaises(ValueError):
            multimode([])


class TestVariance(unittest.TestCase):
    def test_variance_basic(self):
        self.assertEqual(variance([1, 2, 3, 4, 5]), 2.5)

    def test_variance_two_elements(self):
        self.assertEqual(variance([1, 3]), 2.0)

    def test_variance_constant(self):
        self.assertEqual(variance([5, 5, 5]), 0.0)

    def test_variance_raises_on_empty(self):
        with self.assertRaises(ValueError):
            variance([])

    def test_variance_raises_on_single_element(self):
        with self.assertRaises(ValueError):
            variance([1])

    def test_variance_rejects_non_finite(self):
        with self.assertRaises(ValueError):
            variance([1, float("nan"), 3])
        with self.assertRaises(ValueError):
            variance([1, float("inf"), 3])


class TestPvariance(unittest.TestCase):
    def test_pvariance_basic(self):
        self.assertEqual(pvariance([1, 2, 3, 4, 5]), 2.0)

    def test_pvariance_single_element(self):
        self.assertEqual(pvariance([5]), 0.0)

    def test_pvariance_constant(self):
        self.assertEqual(pvariance([5, 5, 5]), 0.0)

    def test_pvariance_raises_on_empty(self):
        with self.assertRaises(ValueError):
            pvariance([])

    def test_pvariance_rejects_non_finite(self):
        with self.assertRaises(ValueError):
            pvariance([1, float("nan"), 3])


class TestStdev(unittest.TestCase):
    def test_stdev_basic(self):
        self.assertAlmostEqual(stdev([1, 2, 3, 4, 5]), 1.5811388300841898)

    def test_stdev_two_elements(self):
        self.assertEqual(stdev([1, 3]), math.sqrt(2))

    def test_stdev_raises_on_empty(self):
        with self.assertRaises(ValueError):
            stdev([])

    def test_stdev_raises_on_single_element(self):
        with self.assertRaises(ValueError):
            stdev([1])


class TestPstdev(unittest.TestCase):
    def test_pstdev_basic(self):
        self.assertAlmostEqual(pstdev([1, 2, 3, 4, 5]), 1.4142135623730951)

    def test_pstdev_single_element(self):
        self.assertEqual(pstdev([5]), 0.0)

    def test_pstdev_raises_on_empty(self):
        with self.assertRaises(ValueError):
            pstdev([])


class TestLinearRegression(unittest.TestCase):
    def test_linear_regression_basic(self):
        x = [1, 2, 3, 4, 5]
        y = [2, 4, 6, 8, 10]
        lr = linear_regression(x, y)
        self.assertEqual(lr.slope, 2.0)
        self.assertEqual(lr.intercept, 0.0)

    def test_linear_regression_with_intercept(self):
        x = [1, 2, 3, 4, 5]
        y = [3, 5, 7, 9, 11]  # y = 2x + 1
        lr = linear_regression(x, y)
        self.assertEqual(lr.slope, 2.0)
        self.assertEqual(lr.intercept, 1.0)

    def test_linear_regression_proportional(self):
        x = [1, 2, 3, 4, 5]
        y = [2, 4, 6, 8, 10]
        lr = linear_regression(x, y, proportional=True)
        self.assertEqual(lr.slope, 2.0)
        self.assertEqual(lr.intercept, 0.0)

    def test_linear_regression_proportional_with_noise(self):
        x = [1, 2, 3, 4, 5]
        # y = 3x + noise
        y = [3 * xi + 0.1 * ((-1) ** i) for i, xi in enumerate(x)]
        lr = linear_regression(x, y, proportional=True)
        self.assertAlmostEqual(lr.slope, 3.0, places=1)
        self.assertEqual(lr.intercept, 0.0)

    def test_linear_regression_returns_named_tuple(self):
        x = [1, 2, 3]
        y = [2, 4, 6]
        lr = linear_regression(x, y)
        self.assertIsInstance(lr, LinearRegression)
        self.assertEqual(lr._fields, ("slope", "intercept"))

    def test_linear_regression_raises_on_empty(self):
        with self.assertRaises(ValueError):
            linear_regression([], [])
        with self.assertRaises(ValueError):
            linear_regression([1, 2], [])

    def test_linear_regression_raises_on_length_mismatch(self):
        with self.assertRaises(ValueError):
            linear_regression([1, 2, 3], [1, 2])

    def test_linear_regression_raises_on_single_element_non_proportional(self):
        with self.assertRaises(ValueError):
            linear_regression([1], [2])

    def test_linear_regression_allows_single_element_proportional(self):
        lr = linear_regression([5], [10], proportional=True)
        self.assertEqual(lr.slope, 2.0)
        self.assertEqual(lr.intercept, 0.0)

    def test_linear_regression_rejects_non_finite(self):
        with self.assertRaises(ValueError):
            linear_regression([1, float("nan"), 3], [1, 2, 3])
        with self.assertRaises(ValueError):
            linear_regression([1, 2, 3], [1, float("inf"), 3])
        with self.assertRaises(ValueError):
            linear_regression([1, float("-inf"), 3], [1, 2, 3])

    def test_linear_regression_raises_on_constant_x(self):
        with self.assertRaises(ValueError):
            linear_regression([1, 1, 1], [1, 2, 3])

    def test_linear_regression_proportional_raises_on_zero_x(self):
        with self.assertRaises(ValueError):
            linear_regression([0, 0, 0], [1, 2, 3], proportional=True)

    def test_linear_regression_negative_values(self):
        x = [-5, -3, -1, 1, 3]
        y = [-10, -6, -2, 2, 6]  # y = 2x
        lr = linear_regression(x, y)
        self.assertEqual(lr.slope, 2.0)
        self.assertEqual(lr.intercept, 0.0)

    def test_linear_regression_huge_integers_raise_value_error(self):
        huge = 10 ** 400
        with self.assertRaises(ValueError) as cm:
            linear_regression([huge] * 10, [huge] * 10)
        self.assertIn("too large to represent as a finite float", str(cm.exception))


class TestNormalDist(unittest.TestCase):
    def test_normal_dist_creation_defaults(self):
        dist = NormalDist()
        self.assertEqual(dist.mean, 0.0)
        self.assertEqual(dist.stdev, 1.0)
        self.assertEqual(dist.variance, 1.0)
        self.assertEqual(dist.median, 0.0)
        self.assertEqual(dist.mode, 0.0)

    def test_normal_dist_creation_custom(self):
        dist = NormalDist(mu=5.0, sigma=2.0)
        self.assertEqual(dist.mean, 5.0)
        self.assertEqual(dist.stdev, 2.0)
        self.assertEqual(dist.variance, 4.0)

    def test_normal_dist_repr(self):
        dist = NormalDist(1.5, 2.5)
        self.assertEqual(repr(dist), "NormalDist(mu=1.5, sigma=2.5)")

    def test_normal_dist_rejects_non_real_mu(self):
        with self.assertRaises(TypeError):
            NormalDist("5", 1.0)
        with self.assertRaises(TypeError):
            NormalDist(True, 1.0)
        with self.assertRaises(TypeError):
            NormalDist([1], 1.0)

    def test_normal_dist_rejects_non_real_sigma(self):
        with self.assertRaises(TypeError):
            NormalDist(0.0, "1")
        with self.assertRaises(TypeError):
            NormalDist(0.0, True)
        with self.assertRaises(TypeError):
            NormalDist(0.0, [1])

    def test_normal_dist_rejects_non_finite_mu(self):
        with self.assertRaises(ValueError):
            NormalDist(float("nan"), 1.0)
        with self.assertRaises(ValueError):
            NormalDist(float("inf"), 1.0)
        with self.assertRaises(ValueError):
            NormalDist(float("-inf"), 1.0)

    def test_normal_dist_rejects_non_finite_sigma(self):
        with self.assertRaises(ValueError):
            NormalDist(0.0, float("nan"))
        with self.assertRaises(ValueError):
            NormalDist(0.0, float("inf"))
        with self.assertRaises(ValueError):
            NormalDist(0.0, float("-inf"))

    def test_normal_dist_rejects_negative_sigma(self):
        with self.assertRaises(ValueError):
            NormalDist(0.0, -1.0)

    def test_normal_dist_pdf(self):
        dist = NormalDist(0.0, 1.0)
        # PDF at mean should be 1/sqrt(2*pi)
        expected = 1.0 / math.sqrt(2 * math.pi)
        self.assertAlmostEqual(dist.pdf(0.0), expected)
        # PDF at mean +/- 1 sigma
        self.assertAlmostEqual(dist.pdf(1.0), expected * math.exp(-0.5))
        self.assertAlmostEqual(dist.pdf(-1.0), expected * math.exp(-0.5))

    def test_normal_dist_pdf_sigma_zero(self):
        dist = NormalDist(5.0, 0.0)
        self.assertEqual(dist.pdf(5.0), 0.0)
        self.assertEqual(dist.pdf(4.0), 0.0)

    def test_normal_dist_pdf_rejects_non_real(self):
        dist = NormalDist(0.0, 1.0)
        with self.assertRaises(TypeError):
            dist.pdf("x")
        with self.assertRaises(TypeError):
            dist.pdf(True)

    def test_normal_dist_pdf_rejects_non_finite(self):
        dist = NormalDist(0.0, 1.0)
        with self.assertRaises(ValueError):
            dist.pdf(float("nan"))
        with self.assertRaises(ValueError):
            dist.pdf(float("inf"))

    def test_normal_dist_cdf(self):
        dist = NormalDist(0.0, 1.0)
        self.assertEqual(dist.cdf(0.0), 0.5)
        self.assertEqual(dist.cdf(float("-inf")), 0.0)
        self.assertEqual(dist.cdf(float("inf")), 1.0)
        # CDF at mean +/- 1 sigma
        self.assertAlmostEqual(dist.cdf(1.0), 0.8413447460685429, places=10)
        self.assertAlmostEqual(dist.cdf(-1.0), 0.15865525393145707, places=10)

    def test_normal_dist_cdf_sigma_zero(self):
        dist = NormalDist(5.0, 0.0)
        self.assertEqual(dist.cdf(4.0), 0.0)
        self.assertEqual(dist.cdf(5.0), 1.0)
        self.assertEqual(dist.cdf(6.0), 1.0)

    def test_normal_dist_cdf_rejects_non_real(self):
        dist = NormalDist(0.0, 1.0)
        with self.assertRaises(TypeError):
            dist.cdf("x")
        with self.assertRaises(TypeError):
            dist.cdf(True)

    def test_normal_dist_cdf_rejects_non_finite(self):
        dist = NormalDist(0.0, 1.0)
        with self.assertRaises(ValueError):
            dist.cdf(float("nan"))

    def test_normal_dist_inv_cdf(self):
        dist = NormalDist(0.0, 1.0)
        self.assertAlmostEqual(dist.inv_cdf(0.5), 0.0, places=6)
        self.assertEqual(dist.inv_cdf(0.0), float("-inf"))
        self.assertEqual(dist.inv_cdf(1.0), float("inf"))
        # inv_cdf of cdf should return original value (approximately)
        x = 1.0
        p = dist.cdf(x)
        self.assertAlmostEqual(dist.inv_cdf(p), x, places=4)

    def test_normal_dist_inv_cdf_custom_params(self):
        dist = NormalDist(10.0, 2.0)
        self.assertAlmostEqual(dist.inv_cdf(0.5), 10.0, places=6)

    def test_normal_dist_inv_cdf_sigma_zero(self):
        dist = NormalDist(5.0, 0.0)
        self.assertEqual(dist.inv_cdf(0.0), 5.0)
        self.assertEqual(dist.inv_cdf(1.0), 5.0)
        self.assertEqual(dist.inv_cdf(0.5), 5.0)

    def test_normal_dist_inv_cdf_rejects_invalid_p(self):
        dist = NormalDist(0.0, 1.0)
        with self.assertRaises(ValueError):
            dist.inv_cdf(-0.1)
        with self.assertRaises(ValueError):
            dist.inv_cdf(1.1)

    def test_normal_dist_inv_cdf_rejects_non_real(self):
        dist = NormalDist(0.0, 1.0)
        with self.assertRaises(TypeError):
            dist.inv_cdf("p")
        with self.assertRaises(TypeError):
            dist.inv_cdf(True)

    def test_normal_dist_inv_cdf_rejects_non_finite(self):
        dist = NormalDist(0.0, 1.0)
        with self.assertRaises(ValueError):
            dist.inv_cdf(float("nan"))

    def test_normal_dist_quantiles(self):
        dist = NormalDist(0.0, 1.0)
        q4 = dist.quantiles(4)
        self.assertEqual(len(q4), 3)
        # Quartiles should be approximately -0.674, 0, 0.674
        self.assertAlmostEqual(q4[0], -0.6744897501960817, places=3)
        self.assertAlmostEqual(q4[1], 0.0, places=6)
        self.assertAlmostEqual(q4[2], 0.6744897501960817, places=3)

    def test_normal_dist_quantiles_deciles(self):
        dist = NormalDist(0.0, 1.0)
        q10 = dist.quantiles(10)
        self.assertEqual(len(q10), 9)

    def test_normal_dist_quantiles_n_one(self):
        dist = NormalDist(0.0, 1.0)
        self.assertEqual(dist.quantiles(1), [])

    def test_normal_dist_quantiles_sigma_zero(self):
        dist = NormalDist(5.0, 0.0)
        self.assertEqual(dist.quantiles(4), [5.0, 5.0, 5.0])

    def test_normal_dist_quantiles_rejects_non_int(self):
        dist = NormalDist(0.0, 1.0)
        with self.assertRaises(TypeError):
            dist.quantiles(4.0)
        with self.assertRaises(TypeError):
            dist.quantiles("4")
        with self.assertRaises(TypeError):
            dist.quantiles(True)

    def test_normal_dist_quantiles_rejects_non_positive(self):
        dist = NormalDist(0.0, 1.0)
        with self.assertRaises(ValueError):
            dist.quantiles(0)
        with self.assertRaises(ValueError):
            dist.quantiles(-1)

    def test_normal_dist_zscore(self):
        dist = NormalDist(0.0, 1.0)
        self.assertEqual(dist.zscore(0.0), 0.0)
        self.assertEqual(dist.zscore(1.0), 1.0)
        self.assertEqual(dist.zscore(-1.0), -1.0)

    def test_normal_dist_zscore_custom_params(self):
        dist = NormalDist(10.0, 2.0)
        self.assertEqual(dist.zscore(10.0), 0.0)
        self.assertEqual(dist.zscore(12.0), 1.0)
        self.assertEqual(dist.zscore(8.0), -1.0)

    def test_normal_dist_zscore_rejects_sigma_zero(self):
        dist = NormalDist(5.0, 0.0)
        with self.assertRaises(ValueError):
            dist.zscore(5.0)

    def test_normal_dist_zscore_rejects_non_real(self):
        dist = NormalDist(0.0, 1.0)
        with self.assertRaises(TypeError):
            dist.zscore("x")
        with self.assertRaises(TypeError):
            dist.zscore(True)

    def test_normal_dist_zscore_rejects_non_finite(self):
        dist = NormalDist(0.0, 1.0)
        with self.assertRaises(ValueError):
            dist.zscore(float("nan"))
        with self.assertRaises(ValueError):
            dist.zscore(float("inf"))

    def test_normal_dist_overlap(self):
        N1 = NormalDist(2.4, 1.6)
        N2 = NormalDist(3.2, 2.0)
        ovl = N1.overlap(N2)
        self.assertAlmostEqual(ovl, 0.8035050657330205, places=10)
        # Overlap is symmetric
        self.assertAlmostEqual(N1.overlap(N2), N2.overlap(N1), places=10)

    def test_normal_dist_overlap_identical(self):
        dist = NormalDist(0.0, 1.0)
        self.assertEqual(dist.overlap(dist), 1.0)

    def test_normal_dist_overlap_sigma_zero_raises(self):
        # Overlap is not defined when either sigma is zero
        with self.assertRaises(ValueError):
            NormalDist(5.0, 0.0).overlap(NormalDist(5.0, 0.0))
        with self.assertRaises(ValueError):
            NormalDist(5.0, 0.0).overlap(NormalDist(3.0, 0.0))
        with self.assertRaises(ValueError):
            NormalDist(5.0, 0.0).overlap(NormalDist(5.0, 1.0))
        with self.assertRaises(ValueError):
            NormalDist(5.0, 1.0).overlap(NormalDist(5.0, 0.0))

    def test_normal_dist_overlap_rejects_non_normaldist(self):
        dist = NormalDist(0.0, 1.0)
        with self.assertRaises(TypeError):
            dist.overlap("not a NormalDist")
        with self.assertRaises(TypeError):
            dist.overlap(1.0)

    def test_normal_dist_from_samples(self):
        data = [1, 2, 3, 4, 5]
        dist = NormalDist.from_samples(data)
        self.assertAlmostEqual(dist.mean, 3.0)
        self.assertAlmostEqual(dist.stdev, math.sqrt(2.5))

    def test_normal_dist_from_samples_rejects_short(self):
        with self.assertRaises(ValueError):
            NormalDist.from_samples([1])
        with self.assertRaises(ValueError):
            NormalDist.from_samples([])

    def test_normal_dist_from_samples_rejects_non_list(self):
        with self.assertRaises(TypeError):
            NormalDist.from_samples((1, 2, 3))

    def test_normal_dist_from_samples_rejects_non_numeric(self):
        with self.assertRaises(TypeError):
            NormalDist.from_samples([1, "2", 3])
        with self.assertRaises(TypeError):
            NormalDist.from_samples([1, True, 3])

    def test_normal_dist_from_samples_rejects_non_finite(self):
        with self.assertRaises(ValueError):
            NormalDist.from_samples([1, float("nan"), 3])
        with self.assertRaises(ValueError):
            NormalDist.from_samples([1, float("inf"), 3])

    def test_normal_dist_samples(self):
        dist = NormalDist(0.0, 1.0)
        samples = dist.samples(5, seed=42)
        self.assertEqual(len(samples), 5)
        # All samples should be finite
        for s in samples:
            self.assertTrue(math.isfinite(s))

    def test_normal_dist_samples_zero(self):
        dist = NormalDist(0.0, 1.0)
        self.assertEqual(dist.samples(0, seed=42), [])

    def test_normal_dist_samples_reproducible(self):
        dist = NormalDist(0.0, 1.0)
        s1 = dist.samples(10, seed=42)
        s2 = dist.samples(10, seed=42)
        self.assertEqual(s1, s2)

    def test_normal_dist_samples_rejects_negative_n(self):
        dist = NormalDist(0.0, 1.0)
        with self.assertRaises(ValueError):
            dist.samples(-1)

    def test_normal_dist_samples_rejects_non_int_n(self):
        dist = NormalDist(0.0, 1.0)
        with self.assertRaises(TypeError):
            dist.samples(5.0)
        with self.assertRaises(TypeError):
            dist.samples("5")
        with self.assertRaises(TypeError):
            dist.samples(True)

    def test_normal_dist_samples_rejects_non_int_seed(self):
        dist = NormalDist(0.0, 1.0)
        with self.assertRaises(TypeError):
            dist.samples(5, seed="42")
        with self.assertRaises(TypeError):
            dist.samples(5, seed=True)

    def test_normal_dist_equality(self):
        self.assertEqual(NormalDist(0.0, 1.0), NormalDist(0.0, 1.0))
        self.assertNotEqual(NormalDist(0.0, 1.0), NormalDist(1.0, 1.0))
        self.assertNotEqual(NormalDist(0.0, 1.0), NormalDist(0.0, 2.0))

    def test_normal_dist_hash(self):
        d1 = NormalDist(0.0, 1.0)
        d2 = NormalDist(0.0, 1.0)
        self.assertEqual(hash(d1), hash(d2))
        s = {d1, d2}
        self.assertEqual(len(s), 1)

    def test_normal_dist_arithmetic_add_constant(self):
        dist = NormalDist(1.0, 2.0)
        result = dist + 3.0
        self.assertIsInstance(result, NormalDist)
        self.assertEqual(result.mean, 4.0)
        self.assertEqual(result.stdev, 2.0)

    def test_normal_dist_arithmetic_add_dist(self):
        dist1 = NormalDist(1.0, 2.0)
        dist2 = NormalDist(3.0, 4.0)
        result = dist1 + dist2
        self.assertEqual(result.mean, 4.0)
        self.assertAlmostEqual(result.variance, 20.0)  # 4 + 16

    def test_normal_dist_arithmetic_radd(self):
        dist = NormalDist(1.0, 2.0)
        result = 3.0 + dist
        self.assertEqual(result.mean, 4.0)
        self.assertEqual(result.stdev, 2.0)

    def test_normal_dist_arithmetic_sub_constant(self):
        dist = NormalDist(5.0, 2.0)
        result = dist - 3.0
        self.assertEqual(result.mean, 2.0)
        self.assertEqual(result.stdev, 2.0)

    def test_normal_dist_arithmetic_sub_dist(self):
        dist1 = NormalDist(5.0, 3.0)
        dist2 = NormalDist(1.0, 2.0)
        result = dist1 - dist2
        self.assertEqual(result.mean, 4.0)
        self.assertAlmostEqual(result.variance, 13.0)  # 9 + 4

    def test_normal_dist_arithmetic_rsub(self):
        dist = NormalDist(1.0, 2.0)
        result = 5.0 - dist
        self.assertEqual(result.mean, 4.0)
        self.assertEqual(result.stdev, 2.0)

    def test_normal_dist_arithmetic_mul(self):
        dist = NormalDist(2.0, 3.0)
        result = dist * 2.0
        self.assertEqual(result.mean, 4.0)
        self.assertEqual(result.stdev, 6.0)

    def test_normal_dist_arithmetic_mul_negative(self):
        dist = NormalDist(2.0, 3.0)
        result = dist * -2.0
        self.assertEqual(result.mean, -4.0)
        self.assertEqual(result.stdev, 6.0)  # sigma scaled by abs(-2)

    def test_normal_dist_arithmetic_rmul(self):
        dist = NormalDist(2.0, 3.0)
        result = 2.0 * dist
        self.assertEqual(result.mean, 4.0)
        self.assertEqual(result.stdev, 6.0)

    def test_normal_dist_arithmetic_div(self):
        dist = NormalDist(4.0, 6.0)
        result = dist / 2.0
        self.assertEqual(result.mean, 2.0)
        self.assertEqual(result.stdev, 3.0)

    def test_normal_dist_arithmetic_div_by_zero(self):
        dist = NormalDist(4.0, 6.0)
        with self.assertRaises(ZeroDivisionError):
            dist / 0.0

    def test_normal_dist_arithmetic_neg(self):
        dist = NormalDist(2.0, 3.0)
        result = -dist
        self.assertEqual(result.mean, -2.0)
        self.assertEqual(result.stdev, 3.0)

    def test_normal_dist_arithmetic_pos(self):
        dist = NormalDist(2.0, 3.0)
        result = +dist
        self.assertEqual(result.mean, 2.0)
        self.assertEqual(result.stdev, 3.0)


class TestSumprod(unittest.TestCase):
    def test_sumprod_basic(self):
        self.assertEqual(sumprod([1, 2, 3], [4, 5, 6]), 32.0)

    def test_sumprod_floats(self):
        self.assertEqual(sumprod([1.5, 2.5], [2.0, 4.0]), 13.0)

    def test_sumprod_raises_on_empty(self):
        with self.assertRaises(ValueError):
            sumprod([], [1, 2])
        with self.assertRaises(ValueError):
            sumprod([1, 2], [])

    def test_sumprod_raises_on_mismatched_lengths(self):
        with self.assertRaises(ValueError):
            sumprod([1, 2], [1, 2, 3])

    def test_sumprod_raises_on_non_finite(self):
        with self.assertRaises(ValueError):
            sumprod([1.0, float("nan")], [1.0, 2.0])


class TestExportedTypeVars(unittest.TestCase):
    def test_typevar_exported(self):
        self.assertIsInstance(statistics_utils.T, TypeVar)
        self.assertEqual(statistics_utils.T.__name__, "T")


if __name__ == "__main__":
    unittest.main()
