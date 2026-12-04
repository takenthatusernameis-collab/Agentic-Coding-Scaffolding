"""Tests for maybe_utils module."""

import unittest
from typing import TypeVar

from maybe_utils import (
    E,
    Maybe,
    T,
    U,
    V,
    and_then,
    filter_map,
    flat_map,
    flatten,
    is_nothing,
    is_some,
    map_or,
    map_or_else,
    or_else,
    partition,
    sequence,
    traverse,
    unwrap_or,
    unwrap_or_else,
    zip_many,
    zip_maybe,
)


class TestMaybe(unittest.TestCase):
    def test_some_creation(self) -> None:
        m = Maybe.some(42)
        self.assertTrue(m.is_some())
        self.assertFalse(m.is_nothing())
        self.assertEqual(m.unwrap(), 42)

    def test_nothing_creation(self) -> None:
        m = Maybe.nothing()
        self.assertFalse(m.is_some())
        self.assertTrue(m.is_nothing())

    def test_from_optional(self) -> None:
        self.assertTrue(Maybe.from_optional(5).is_some())
        self.assertTrue(Maybe.from_optional(None).is_nothing())

    def test_unwrap_raises_on_nothing(self) -> None:
        with self.assertRaises(ValueError):
            Maybe.nothing().unwrap()

    def test_unwrap_or(self) -> None:
        self.assertEqual(Maybe.some(10).unwrap_or(0), 10)
        self.assertEqual(Maybe.nothing().unwrap_or(0), 0)

    def test_unwrap_or_else(self) -> None:
        self.assertEqual(Maybe.some(10).unwrap_or_else(lambda: 0), 10)
        self.assertEqual(Maybe.nothing().unwrap_or_else(lambda: 5), 5)

    def test_map(self) -> None:
        m = Maybe.some(5).map(lambda x: x * 2)
        self.assertEqual(m.unwrap(), 10)
        self.assertTrue(Maybe.nothing().map(lambda x: x * 2).is_nothing())

    def test_map_or_module(self) -> None:
        self.assertEqual(map_or(Maybe.some(5), 0, lambda x: x * 2), 10)
        self.assertEqual(map_or(Maybe.nothing(), 0, lambda x: x * 2), 0)

    def test_map_or_else_module(self) -> None:
        self.assertEqual(map_or_else(Maybe.some(5), lambda: 0, lambda x: x * 2), 10)
        self.assertEqual(map_or_else(Maybe.nothing(), lambda: 7, lambda x: x * 2), 7)

    def test_flat_map(self) -> None:
        m = Maybe.some(5).flat_map(lambda x: Maybe.some(x + 1))
        self.assertEqual(m.unwrap(), 6)

    def test_filter(self) -> None:
        self.assertTrue(Maybe.some(10).filter(lambda x: x > 5).is_some())
        self.assertTrue(Maybe.some(3).filter(lambda x: x > 5).is_nothing())

    def test_filter_keeps_value_when_predicate_matches(self) -> None:
        # filter keeps the value when the predicate matches; the docstring must
        # describe "matches", not "doesn't match".
        self.assertTrue(Maybe.some(10).filter(lambda x: x > 5).is_some())
        self.assertEqual(Maybe.some(10).filter(lambda x: x > 5).unwrap(), 10)

    def test_filter_drops_value_when_predicate_does_not_match(self) -> None:
        self.assertTrue(Maybe.some(3).filter(lambda x: x > 5).is_nothing())
        self.assertTrue(Maybe.nothing().filter(lambda x: x > 5).is_nothing())

    def test_or_else(self) -> None:
        self.assertEqual(Maybe.some(1).or_else(Maybe.some(2)).unwrap(), 1)
        self.assertEqual(Maybe.nothing().or_else(Maybe.some(2)).unwrap(), 2)

    def test_bool(self) -> None:
        self.assertTrue(bool(Maybe.some(1)))
        self.assertFalse(bool(Maybe.nothing()))

    def test_eq(self) -> None:
        self.assertEqual(Maybe.some(1), Maybe.some(1))
        self.assertNotEqual(Maybe.some(1), Maybe.some(2))
        self.assertEqual(Maybe.nothing(), Maybe.nothing())

    def test_map_or(self) -> None:
        self.assertEqual(Maybe.some(5).map_or(0, lambda x: x * 2), 10)
        self.assertEqual(Maybe.nothing().map_or(0, lambda x: x * 2), 0)

    def test_map_or_default_returned_on_nothing(self) -> None:
        self.assertEqual(Maybe.nothing().map_or(-1, lambda x: x + 1), -1)

    def test_map_or_passes_value_through_fn(self) -> None:
        self.assertEqual(Maybe.some(3).map_or(0, lambda x: x - 1), 2)

    def test_map_or_returns_default_when_fn_returns_none(self) -> None:
        self.assertEqual(Maybe.some(5).map_or(0, lambda x: None), 0)  # type: ignore[arg-type,return-value]

    def test_map_or_returns_default_when_fn_raises(self) -> None:
        def boom(x: int) -> int:
            raise RuntimeError("boom")

        self.assertEqual(Maybe.some(5).map_or(0, boom), 0)

    def test_map_or_default_returned_on_nothing_with_raising_fn(self) -> None:
        def boom(x: int) -> int:
            raise RuntimeError("boom")

        self.assertEqual(Maybe.nothing().map_or(7, boom), 7)

    def test_map_or_floats(self) -> None:
        self.assertAlmostEqual(Maybe.some(2.5).map_or(0.0, lambda x: x * 2.0), 5.0)
        self.assertEqual(Maybe.nothing().map_or(1.5, lambda x: x * 2.0), 1.5)

    def test_map_or_else(self) -> None:
        self.assertEqual(Maybe.some(5).map_or_else(lambda: 0, lambda x: x * 2), 10)
        self.assertEqual(Maybe.nothing().map_or_else(lambda: 7, lambda x: x * 2), 7)

    def test_map_or_else_returns_default_when_fn_returns_none(self) -> None:
        self.assertEqual(Maybe.some(5).map_or_else(lambda: 0, lambda x: None), 0)  # type: ignore[arg-type,return-value]

    def test_map_or_else_calls_default_when_fn_raises(self) -> None:
        def boom(x: int) -> int:
            raise RuntimeError("boom")

        self.assertEqual(Maybe.some(5).map_or_else(lambda: 42, boom), 42)

    def test_direct_none_constructor_is_nothing(self) -> None:
        # Maybe(None) with the default is_some=True collapses to Nothing.
        m: Maybe[int] = Maybe(None)
        self.assertTrue(m.is_nothing())
        self.assertIsNone(m._value)

    def test_some_none_raises(self) -> None:
        with self.assertRaises(TypeError):
            Maybe.some(None)

    def test_map_or_else_default_raises_on_nothing(self) -> None:
        def boom() -> int:
            raise RuntimeError("boom")

        with self.assertRaises(RuntimeError):
            Maybe.nothing().map_or_else(boom, lambda x: x)

    def test_map_or_else_both_raise(self) -> None:
        def boom(x: int) -> int:
            raise RuntimeError("boom")

        def boom_default() -> int:
            raise RuntimeError("boom-default")

        with self.assertRaises(RuntimeError):
            Maybe.some(5).map_or_else(boom_default, boom)

    def test_map_returns_nothing_when_fn_returns_none(self) -> None:
        self.assertTrue(Maybe.some(5).map(lambda x: None).is_nothing())  # type: ignore[arg-type,return-value]

    def test_map_returns_nothing_when_fn_raises(self) -> None:
        def boom(x: int) -> int:
            raise RuntimeError("boom")

        self.assertTrue(Maybe.some(5).map(boom).is_nothing())

    def test_flat_map_on_nothing_returns_nothing(self) -> None:
        self.assertTrue(Maybe.nothing().flat_map(lambda x: Maybe.some(x)).is_nothing())

    def test_flat_map_returns_nothing_when_fn_raises(self) -> None:
        def boom(x: int) -> "Maybe[int]":
            raise RuntimeError("boom")

        self.assertTrue(Maybe.some(5).flat_map(boom).is_nothing())

    def test_filter_returns_nothing_when_predicate_raises(self) -> None:
        def boom(x: int) -> bool:
            raise RuntimeError("boom")

        self.assertTrue(Maybe.some(5).filter(boom).is_nothing())

    def test_and_then_aliases_flat_map(self) -> None:
        self.assertEqual(Maybe.some(5).and_then(lambda x: Maybe.some(x + 1)).unwrap(), 6)
        self.assertTrue(Maybe.nothing().and_then(lambda x: Maybe.some(x)).is_nothing())

    def test_repr(self) -> None:
        self.assertEqual(repr(Maybe.some(5)), "Some(5)")
        self.assertEqual(repr(Maybe.nothing()), "Nothing")

    def test_eq_non_maybe_is_false(self) -> None:
        self.assertFalse(Maybe.some(1) == 5)

    def test_eq_some_vs_nothing_is_false(self) -> None:
        self.assertNotEqual(Maybe.some(1), Maybe.nothing())


class TestExportedTypeVars(unittest.TestCase):
    def test_e_typevar(self) -> None:
        self.assertIsInstance(E, TypeVar)
        self.assertEqual(E.__name__, "E")

    def test_t_typevar(self) -> None:
        self.assertIsInstance(T, TypeVar)
        self.assertEqual(T.__name__, "T")

    def test_u_typevar(self) -> None:
        self.assertIsInstance(U, TypeVar)
        self.assertEqual(U.__name__, "U")

    def test_v_typevar(self) -> None:
        self.assertIsInstance(V, TypeVar)
        self.assertEqual(V.__name__, "V")


class TestSequence(unittest.TestCase):
    def test_all_some(self) -> None:
        self.assertEqual(sequence([Maybe.some(1), Maybe.some(2)]).unwrap(), [1, 2])

    def test_any_nothing(self) -> None:
        self.assertTrue(sequence([Maybe.some(1), Maybe.nothing()]).is_nothing())

    def test_empty(self) -> None:
        self.assertEqual(sequence([]).unwrap(), [])

    def test_type_error(self) -> None:
        with self.assertRaises(TypeError):
            sequence("not a list")  # type: ignore[arg-type]


class TestTraverse(unittest.TestCase):
    def test_all_some(self) -> None:
        self.assertEqual(traverse([1, 2, 3], lambda x: Maybe.some(x * 2)).unwrap(), [2, 4, 6])

    def test_any_nothing(self) -> None:
        result = traverse(
            [1, 2, 3],
            lambda x: Maybe.nothing() if x == 2 else Maybe.some(x),
        )
        self.assertTrue(result.is_nothing())

    def test_type_error_items(self) -> None:
        with self.assertRaises(TypeError):
            traverse("not a list", lambda x: Maybe.some(x))  # type: ignore[arg-type]

    def test_type_error_fn(self) -> None:
        with self.assertRaises(TypeError):
            traverse([1, 2, 3], "not callable")  # type: ignore[arg-type]


class TestPartition(unittest.TestCase):
    def test_mixed(self) -> None:
        self.assertEqual(
            partition([Maybe.some(1), Maybe.nothing(), Maybe.some(2)]), ([1, 2], 1)
        )

    def test_empty(self) -> None:
        self.assertEqual(partition([]), ([], 0))

    def test_all_some(self) -> None:
        self.assertEqual(partition([Maybe.some(1), Maybe.some(2)]), ([1, 2], 0))

    def test_all_nothing(self) -> None:
        self.assertEqual(partition([Maybe.nothing(), Maybe.nothing()]), ([], 2))

    def test_type_error(self) -> None:
        with self.assertRaises(TypeError):
            partition("no")  # type: ignore[arg-type]


class TestFlatten(unittest.TestCase):
    def test_some_some(self) -> None:
        self.assertEqual(flatten(Maybe.some(Maybe.some(5))).unwrap(), 5)

    def test_some_nothing(self) -> None:
        self.assertTrue(flatten(Maybe.some(Maybe.nothing())).is_nothing())

    def test_nothing(self) -> None:
        self.assertTrue(flatten(Maybe.nothing()).is_nothing())

    def test_type_error(self) -> None:
        with self.assertRaises(TypeError):
            flatten("no")  # type: ignore[arg-type]


class TestFilterMap(unittest.TestCase):
    def test_collects_some_values(self) -> None:
        result = filter_map(
            [1, 2, 3, 4],
            lambda x: Maybe.some(x * 10) if x % 2 == 0 else Maybe.nothing(),
        )
        self.assertEqual(result, [20, 40])

    def test_empty(self) -> None:
        self.assertEqual(filter_map([], lambda x: Maybe.some(x)), [])

    def test_all_nothing(self) -> None:
        self.assertEqual(filter_map([1, 2, 3], lambda x: Maybe.nothing()), [])

    def test_preserves_order(self) -> None:
        self.assertEqual(
            filter_map([3, 1, 2], lambda x: Maybe.some(x)),
            [3, 1, 2],
        )

    def test_type_error_items(self) -> None:
        with self.assertRaises(TypeError):
            filter_map("no", lambda x: Maybe.some(x))  # type: ignore[arg-type]

    def test_type_error_fn(self) -> None:
        with self.assertRaises(TypeError):
            filter_map([1, 2], "not callable")  # type: ignore[arg-type]

    def test_type_error_fn_return(self) -> None:
        with self.assertRaises(TypeError):
            filter_map([1, 2], lambda x: x)  # type: ignore[arg-type,return-value]



class TestZipMaybe(unittest.TestCase):
    def test_both_some(self) -> None:
        self.assertEqual(zip_maybe(Maybe.some(1), Maybe.some("x")), Maybe.some((1, "x")))

    def test_one_nothing(self) -> None:
        self.assertEqual(zip_maybe(Maybe.some(1), Maybe.nothing()), Maybe.nothing())
        self.assertEqual(zip_maybe(Maybe.nothing(), Maybe.some("x")), Maybe.nothing())

    def test_type_error(self) -> None:
        with self.assertRaises(TypeError):
            zip_maybe("no", Maybe.some(1))  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            zip_maybe(Maybe.some(1), 2)  # type: ignore[arg-type]


class TestZipMany(unittest.TestCase):
    def test_all_some(self) -> None:
        self.assertEqual(
            zip_many(Maybe.some(1), Maybe.some("x"), Maybe.some(True)),
            Maybe.some((1, "x", True)),
        )

    def test_one_nothing(self) -> None:
        self.assertEqual(zip_many(Maybe.some(1), Maybe.nothing()), Maybe.nothing())

    def test_empty(self) -> None:
        self.assertEqual(zip_many(), Maybe.some(()))

    def test_type_error(self) -> None:
        with self.assertRaises(TypeError):
            zip_many("no")  # type: ignore[arg-type]



class TestIsSome(unittest.TestCase):
    def test_some_is_true(self) -> None:
        self.assertTrue(is_some(Maybe.some(5)))

    def test_nothing_is_false(self) -> None:
        self.assertFalse(is_some(Maybe.nothing()))

    def test_type_error(self) -> None:
        with self.assertRaises(TypeError):
            is_some("no")  # type: ignore[arg-type]


class TestIsNothing(unittest.TestCase):
    def test_nothing_is_true(self) -> None:
        self.assertTrue(is_nothing(Maybe.nothing()))

    def test_some_is_false(self) -> None:
        self.assertFalse(is_nothing(Maybe.some(5)))

    def test_type_error(self) -> None:
        with self.assertRaises(TypeError):
            is_nothing("no")  # type: ignore[arg-type]


class TestUnwrapOr(unittest.TestCase):
    def test_some_returns_value(self) -> None:
        self.assertEqual(unwrap_or(Maybe.some(10), 0), 10)

    def test_nothing_returns_default(self) -> None:
        self.assertEqual(unwrap_or(Maybe.nothing(), 0), 0)

    def test_type_error(self) -> None:
        with self.assertRaises(TypeError):
            unwrap_or("no", 0)  # type: ignore[arg-type]


class TestUnwrapOrElse(unittest.TestCase):
    def test_some_returns_value(self) -> None:
        self.assertEqual(unwrap_or_else(Maybe.some(10), lambda: 0), 10)

    def test_nothing_computes_default(self) -> None:
        self.assertEqual(unwrap_or_else(Maybe.nothing(), lambda: 5), 5)

    def test_type_error(self) -> None:
        with self.assertRaises(TypeError):
            unwrap_or_else("no", lambda: 0)  # type: ignore[arg-type]


class TestOrElse(unittest.TestCase):
    def test_some_returns_self(self) -> None:
        self.assertEqual(or_else(Maybe.some(1), Maybe.some(2)), Maybe.some(1))

    def test_nothing_returns_other(self) -> None:
        self.assertEqual(or_else(Maybe.nothing(), Maybe.some(2)), Maybe.some(2))

    def test_type_error(self) -> None:
        with self.assertRaises(TypeError):
            or_else("no", Maybe.some(1))  # type: ignore[arg-type]


class TestFlatMap(unittest.TestCase):
    def test_some_chains(self) -> None:
        self.assertEqual(
            flat_map(Maybe.some(5), lambda x: Maybe.some(x + 1)), Maybe.some(6)
        )

    def test_nothing_returns_nothing(self) -> None:
        self.assertTrue(
            flat_map(Maybe.nothing(), lambda x: Maybe.some(x)).is_nothing()
        )

    def test_type_error(self) -> None:
        with self.assertRaises(TypeError):
            flat_map("no", lambda x: Maybe.some(x))  # type: ignore[arg-type]


class TestAndThen(unittest.TestCase):
    def test_some_chains(self) -> None:
        self.assertEqual(
            and_then(Maybe.some(5), lambda x: Maybe.some(x * 2)), Maybe.some(10)
        )

    def test_nothing_returns_nothing(self) -> None:
        self.assertTrue(
            and_then(Maybe.nothing(), lambda x: Maybe.some(x)).is_nothing()
        )

    def test_type_error(self) -> None:
        with self.assertRaises(TypeError):
            and_then("no", lambda x: Maybe.some(x))  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()
