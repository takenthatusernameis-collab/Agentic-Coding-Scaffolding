"""Tests for random_utils module."""

import unittest
from typing import TypeVar

import random_utils
from random_utils import (
    coin_flip,
    random_bool,
    random_choice,
    random_choice_with_replacement,
    random_choices,
    random_gaussian,
    random_int,
    random_randrange,
    random_sample,
    random_shuffle,
    random_uniform,
    weighted_choice,
)


class TestRandomInt(unittest.TestCase):
    def test_in_range(self) -> None:
        for _ in range(100):
            value = random_int(1, 10)
            self.assertTrue(1 <= value <= 10)

    def test_single_value_range(self) -> None:
        self.assertEqual(random_int(5, 5), 5)

    def test_negative_range(self) -> None:
        for _ in range(100):
            value = random_int(-10, -1)
            self.assertTrue(-10 <= value <= -1)

    def test_invalid_range_raises(self) -> None:
        with self.assertRaises(ValueError):
            random_int(10, 1)

    def test_seeded_is_reproducible(self) -> None:
        self.assertEqual(random_int(1, 100, seed=42), random_int(1, 100, seed=42))

    def test_different_seeds_differ(self) -> None:
        # Over a large enough range, two distinct seeds should not always match.
        a = [random_int(1, 1_000_000, seed=i) for i in range(10)]
        self.assertEqual(len(set(a)), len(a))


class TestRandomRandrange(unittest.TestCase):
    def test_single_arg_in_range(self) -> None:
        for _ in range(100):
            value = random_randrange(10)
            self.assertTrue(0 <= value < 10)

    def test_single_arg_zero_raises(self) -> None:
        with self.assertRaises(ValueError):
            random_randrange(0)

    def test_two_args_in_range(self) -> None:
        for _ in range(100):
            value = random_randrange(1, 10)
            self.assertTrue(1 <= value < 10)

    def test_two_args_single_value(self) -> None:
        self.assertEqual(random_randrange(5, 6), 5)

    def test_two_args_empty_range_raises(self) -> None:
        with self.assertRaises(ValueError):
            random_randrange(5, 5)

    def test_with_step(self) -> None:
        for _ in range(100):
            value = random_randrange(0, 10, 2)
            self.assertTrue(value in range(0, 10, 2))

    def test_step_zero_raises(self) -> None:
        with self.assertRaises(ValueError):
            random_randrange(0, 10, 0)

    def test_seeded_is_reproducible(self) -> None:
        self.assertEqual(random_randrange(100, seed=42), random_randrange(100, seed=42))
        self.assertEqual(
            random_randrange(1, 100, seed=42), random_randrange(1, 100, seed=42)
        )
        self.assertEqual(
            random_randrange(0, 100, 7, seed=42),
            random_randrange(0, 100, 7, seed=42),
        )

    def test_different_seeds_differ(self) -> None:
        values = [random_randrange(1, 1_000_000, seed=i) for i in range(10)]
        self.assertEqual(len(set(values)), len(values))

    def test_start_type_error(self) -> None:
        with self.assertRaises(TypeError):
            random_randrange("10")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            random_randrange(True)  # type: ignore[arg-type]

    def test_stop_type_error(self) -> None:
        with self.assertRaises(TypeError):
            random_randrange(1, "10")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            random_randrange(1, True)  # type: ignore[arg-type]

    def test_step_type_error(self) -> None:
        with self.assertRaises(TypeError):
            random_randrange(0, 10, "2")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            random_randrange(0, 10, True)  # type: ignore[arg-type]


class TestRandomChoice(unittest.TestCase):
    def test_returns_member(self) -> None:
        items = ["apple", "banana", "cherry"]
        self.assertIn(random_choice(items), items)

    def test_empty_raises(self) -> None:
        with self.assertRaises(ValueError):
            random_choice([])

    def test_seeded_is_reproducible(self) -> None:
        self.assertEqual(
            random_choice(["a", "b", "c"], seed=0),
            random_choice(["a", "b", "c"], seed=0),
        )


class TestRandomSample(unittest.TestCase):
    def test_size(self) -> None:
        sample = random_sample([1, 2, 3, 4, 5], 3)
        self.assertEqual(len(sample), 3)

    def test_unique_without_replacement(self) -> None:
        sample = random_sample([1, 2, 3, 4], 2)
        self.assertEqual(len(set(sample)), 2)

    def test_sample_all(self) -> None:
        sample = random_sample([1, 2, 3], 3)
        self.assertEqual(sorted(sample), [1, 2, 3])

    def test_zero_sample(self) -> None:
        self.assertEqual(random_sample([1, 2, 3], 0), [])

    def test_empty_raises(self) -> None:
        with self.assertRaises(ValueError):
            random_sample([], 1)

    def test_negative_n_raises(self) -> None:
        with self.assertRaises(ValueError):
            random_sample([1, 2, 3], -1)

    def test_n_too_large_raises(self) -> None:
        with self.assertRaises(ValueError):
            random_sample([1, 2, 3], 4)

    def test_seeded_is_reproducible(self) -> None:
        self.assertEqual(
            random_sample([1, 2, 3, 4, 5], 2, seed=7),
            random_sample([1, 2, 3, 4, 5], 2, seed=7),
        )


class TestRandomShuffle(unittest.TestCase):
    def test_returns_permutation(self) -> None:
        items = [1, 2, 3, 4, 5]
        shuffled = random_shuffle(items)
        self.assertEqual(sorted(shuffled), sorted(items))
        self.assertEqual(items, [1, 2, 3, 4, 5])  # original unchanged

    def test_empty_raises(self) -> None:
        with self.assertRaises(ValueError):
            random_shuffle([])

    def test_seeded_is_reproducible(self) -> None:
        self.assertEqual(
            random_shuffle([1, 2, 3, 4, 5], seed=99),
            random_shuffle([1, 2, 3, 4, 5], seed=99),
        )

    def test_single_element(self) -> None:
        self.assertEqual(random_shuffle([42]), [42])


class TestWeightedChoice(unittest.TestCase):
    def test_returns_member(self) -> None:
        items = ["a", "b", "c"]
        self.assertIn(weighted_choice(items, [1, 1, 1], seed=1), items)

    def test_zero_weight_is_excluded(self) -> None:
        # With only "b" having positive weight, it should always be chosen.
        self.assertEqual(weighted_choice(["a", "b"], [0, 1], seed=5), "b")

    def test_empty_raises(self) -> None:
        with self.assertRaises(ValueError):
            weighted_choice([], [])

    def test_mismatched_lengths_raises(self) -> None:
        with self.assertRaises(ValueError):
            weighted_choice(["a", "b"], [1])

    def test_negative_weight_raises(self) -> None:
        with self.assertRaises(ValueError):
            weighted_choice(["a", "b"], [1, -1])

    def test_non_finite_weight_raises(self) -> None:
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(ValueError):
                weighted_choice(["a", "b"], [1, bad])

    def test_seeded_is_reproducible(self) -> None:
        self.assertEqual(
            weighted_choice(["a", "b", "c"], [1, 2, 3], seed=42),
            weighted_choice(["a", "b", "c"], [1, 2, 3], seed=42),
        )


class TestRandomUniform(unittest.TestCase):
    def test_in_range(self) -> None:
        for _ in range(100):
            value = random_uniform(0, 1)
            self.assertTrue(0 <= value <= 1)

    def test_invalid_range_raises(self) -> None:
        with self.assertRaises(ValueError):
            random_uniform(10, 1)

    def test_non_finite_bounds_raise(self) -> None:
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(ValueError):
                random_uniform(bad, 10)
            with self.assertRaises(ValueError):
                random_uniform(10, bad)

    def test_non_number_bounds_raise(self) -> None:
        with self.assertRaises(TypeError):
            random_uniform("0", 1)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            random_uniform(0, "1")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            random_uniform(True, 1)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            random_uniform(0, True)  # type: ignore[arg-type]

    def test_seeded_is_reproducible(self) -> None:
        self.assertAlmostEqual(random_uniform(0, 1, seed=13), random_uniform(0, 1, seed=13))


class TestRandomGaussian(unittest.TestCase):
    def test_returns_float(self) -> None:
        self.assertIsInstance(random_gaussian(seed=3), float)

    def test_negative_sigma_raises(self) -> None:
        with self.assertRaises(ValueError):
            random_gaussian(sigma=-1)

    def test_non_finite_sigma_raises(self) -> None:
        for bad_sigma in (float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(ValueError):
                random_gaussian(sigma=bad_sigma)

    def test_non_finite_mu_raises(self) -> None:
        for bad_mu in (float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(ValueError):
                random_gaussian(mu=bad_mu, sigma=1.0)

    def test_non_numeric_mu_raises(self) -> None:
        with self.assertRaises(TypeError):
            random_gaussian(mu="abc", sigma=1.0)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            random_gaussian(mu=None, sigma=1.0)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            random_gaussian(mu=True, sigma=1.0)  # type: ignore[arg-type]

    def test_bool_sigma_raises(self) -> None:
        with self.assertRaises(TypeError):
            random_gaussian(sigma=True)  # type: ignore[arg-type]

    def test_seeded_is_reproducible(self) -> None:
        self.assertAlmostEqual(random_gaussian(0, 1, seed=17), random_gaussian(0, 1, seed=17))


class TestRandomBool(unittest.TestCase):
    def test_returns_bool(self) -> None:
        self.assertIsInstance(random_bool(seed=1), bool)

    def test_probability_one(self) -> None:
        self.assertTrue(random_bool(1.0, seed=5))
        self.assertTrue(random_bool(1, seed=5))

    def test_probability_zero(self) -> None:
        self.assertFalse(random_bool(0.0, seed=5))
        self.assertFalse(random_bool(0, seed=5))

    def test_probabilities_in_range(self) -> None:
        for _ in range(50):
            value = random_bool(0.5)
            self.assertIn(value, (True, False))

    def test_seeded_is_reproducible(self) -> None:
        self.assertEqual(random_bool(0.3, seed=7), random_bool(0.3, seed=7))

    def test_out_of_range_raises(self) -> None:
        with self.assertRaises(ValueError):
            random_bool(-0.1)
        with self.assertRaises(ValueError):
            random_bool(1.1)

    def test_non_finite_probability_raises(self) -> None:
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(ValueError):
                random_bool(bad)

    def test_non_numeric_raises(self) -> None:
        with self.assertRaises(TypeError):
            random_bool("0.5")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            random_bool(True)  # type: ignore[arg-type]


class TestCoinFlip(unittest.TestCase):
    def test_returns_bool(self) -> None:
        self.assertIsInstance(coin_flip(seed=9), bool)

    def test_seeded_is_reproducible(self) -> None:
        self.assertEqual(coin_flip(seed=11), coin_flip(seed=11))


class TestRandomChoices(unittest.TestCase):
    def test_basic_with_replacement(self) -> None:
        result = random_choices([1, 2, 3], k=4, seed=1)
        self.assertEqual(len(result), 4)
        self.assertTrue(all(x in [1, 2, 3] for x in result))

    def test_with_weights(self) -> None:
        result = random_choices(["a", "b"], weights=[0, 1], k=3, seed=5)
        self.assertEqual(result, ["b", "b", "b"])

    def test_single_item(self) -> None:
        self.assertEqual(random_choices(["x"], k=3, seed=0), ["x", "x", "x"])

    def test_seeded_is_reproducible(self) -> None:
        self.assertEqual(
            random_choices([1, 2, 3], k=3, seed=42),
            random_choices([1, 2, 3], k=3, seed=42),
        )

    def test_alias(self) -> None:
        self.assertEqual(
            random_choice_with_replacement([1, 2], k=2, seed=7),
            random_choices([1, 2], k=2, seed=7),
        )

    def test_non_finite_weight_raises(self) -> None:
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(ValueError):
                random_choices(["a", "b"], weights=[1, bad], k=1)

    def test_negative_k_raises(self) -> None:
        with self.assertRaises(ValueError):
            random_choices([1, 2], k=-1)

    def test_non_int_k_raises(self) -> None:
        with self.assertRaises(TypeError):
            random_choices([1, 2], k=1.5)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            random_choices([1, 2], k=True)  # type: ignore[arg-type]

    def test_weights_length_mismatch_raises(self) -> None:
        with self.assertRaises(ValueError):
            random_choices([1, 2], weights=[1], k=1)

    def test_negative_weight_raises(self) -> None:
        with self.assertRaises(ValueError):
            random_choices([1, 2], weights=[1, -0.5], k=1)

    def test_all_zero_weights_raises(self) -> None:
        with self.assertRaises(ValueError):
            random_choices([1, 2], weights=[0, 0], k=1)


class TestExportedTypeVars(unittest.TestCase):
    def test_typevar_exported(self):
        self.assertIsInstance(random_utils.T, TypeVar)
        self.assertEqual(random_utils.T.__name__, "T")


if __name__ == "__main__":
    unittest.main()
