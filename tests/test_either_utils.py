"""Tests for either_utils module."""

import unittest
from typing import Callable, TypeVar, cast

from either_utils import (
    E,
    Either,
    L,
    R,
    T,
    U,
    and_then,
    filter,
    flat_map,
    fold,
    is_left,
    is_right,
    map,
    map_left,
    or_else,
    partition,
    sequence,
    swap,
    traverse,
    unwrap_or,
    unwrap_or_else,
)


class TestEither(unittest.TestCase):
    def test_right_creation(self) -> None:
        e = Either.right(42)
        self.assertTrue(e.is_right())
        self.assertFalse(e.is_left())
        self.assertTrue(e.is_ok())
        self.assertFalse(e.is_err())
        self.assertEqual(e.unwrap(), 42)

    def test_left_creation(self) -> None:
        e = Either.left("error")
        self.assertFalse(e.is_right())
        self.assertTrue(e.is_left())
        self.assertFalse(e.is_ok())
        self.assertTrue(e.is_err())

    def test_ok_err_aliases(self) -> None:
        self.assertTrue(Either.ok(5).is_ok())
        self.assertTrue(Either.err("bad").is_err())

    def test_from_optional(self) -> None:
        self.assertTrue(Either.from_optional(5, "missing").is_right())
        self.assertTrue(Either.from_optional(None, "missing").is_left())

    def test_unwrap_raises_on_left(self) -> None:
        with self.assertRaises(ValueError):
            Either.left("error").unwrap()

    def test_unwrap_left_raises_on_right(self) -> None:
        with self.assertRaises(ValueError):
            Either.right(42).unwrap_left()

    def test_unwrap_or(self) -> None:
        self.assertEqual(Either.right(10).unwrap_or(0), 10)
        self.assertEqual(Either.left("err").unwrap_or(0), 0)

    def test_unwrap_or_else(self) -> None:
        self.assertEqual(Either.right(10).unwrap_or_else(lambda e: 0), 10)
        self.assertEqual(Either.left("err").unwrap_or_else(lambda e: len(e)), 3)

    def test_map(self) -> None:
        e = Either.right(5).map(lambda x: x * 2)
        self.assertEqual(e.unwrap(), 10)
        self.assertTrue(Either.left("err").map(lambda x: x * 2).is_left())

    def test_map_left(self) -> None:
        e = Either.left("err").map_left(lambda e: e.upper())
        self.assertEqual(e.unwrap_left(), "ERR")
        self.assertTrue(Either.right(5).map_left(lambda e: e).is_right())

    def test_map_left_captures_exception(self) -> None:
        def boom(_value: int) -> str:
            raise RuntimeError("boom")

        result = Either.left(5).map_left(boom)
        self.assertTrue(result.is_left())
        self.assertIsInstance(result.unwrap_left(), RuntimeError)

    def test_flat_map(self) -> None:
        e = Either.right(5).flat_map(lambda x: Either.right(x + 1))
        self.assertEqual(e.unwrap(), 6)
        self.assertTrue(Either.left("err").flat_map(lambda x: Either.right(x)).is_left())

    def test_or_else(self) -> None:
        self.assertEqual(Either.right(1).or_else(Either.right(2)).unwrap(), 1)
        self.assertEqual(Either.left("a").or_else(Either.right(2)).unwrap(), 2)

    def test_filter(self) -> None:
        self.assertTrue(Either.right(10).filter(lambda x: x > 5).is_right())
        self.assertTrue(Either.right(3).filter(lambda x: x > 5).is_left())
        self.assertTrue(Either.left("err").filter(lambda x: x > 5).is_left())

    def test_filter_captures_predicate_exception(self) -> None:
        def boom(_value: int) -> bool:
            raise RuntimeError("boom")

        result = Either.right(5).filter(boom)
        self.assertTrue(result.is_left())
        self.assertIsInstance(result.unwrap_left(), RuntimeError)

    def test_fold(self) -> None:
        self.assertEqual(Either.right(5).fold(lambda e: -1, lambda x: x * 2), 10)
        self.assertEqual(Either.left("err").fold(lambda e: len(e), lambda x: x), 3)

    def test_swap(self) -> None:
        e = Either.left("err").swap()
        self.assertTrue(e.is_right())
        e2 = Either.right(5).swap()
        self.assertTrue(e2.is_left())

    def test_bool(self) -> None:
        self.assertTrue(bool(Either.right(1)))
        self.assertFalse(bool(Either.left("err")))

    def test_eq(self) -> None:
        self.assertEqual(Either.right(1), Either.right(1))
        self.assertNotEqual(Either.right(1), Either.right(2))
        self.assertEqual(Either.left("a"), Either.left("a"))
        self.assertNotEqual(Either.right(1), Either.left(1))

    def test_map_captures_exception(self) -> None:
        def boom(_value: int) -> int:
            raise RuntimeError("boom")

        result = Either.right(5).map(boom)
        self.assertTrue(result.is_left())
        self.assertIsInstance(result.unwrap_left(), RuntimeError)

    def test_flat_map_wraps_non_either_result(self) -> None:
        fn = cast(Callable[[int], "Either[int, int]"], lambda x: x + 1)
        result = Either.right(5).flat_map(fn)
        self.assertTrue(result.is_right())
        self.assertEqual(result.unwrap(), 6)

    def test_flat_map_captures_exception(self) -> None:
        def boom(_value: int) -> "Either[int, int]":
            raise RuntimeError("boom")

        result = Either.right(5).flat_map(boom)
        self.assertTrue(result.is_left())
        self.assertIsInstance(result.unwrap_left(), RuntimeError)

    def test_and_then_aliases_flat_map(self) -> None:
        result = Either.right(5).and_then(lambda x: Either.right(x + 1))
        self.assertTrue(result.is_right())
        self.assertEqual(result.unwrap(), 6)
        self.assertTrue(Either.left("err").and_then(lambda x: Either.right(x)).is_left())

    def test_repr_right(self) -> None:
        self.assertEqual(repr(Either.right(5)), "Right(5)")

    def test_repr_left(self) -> None:
        self.assertEqual(repr(Either.left("err")), "Left('err')")

    def test_eq_non_either_returns_notimplemented(self) -> None:
        self.assertIs(Either.right(1).__eq__(42), NotImplemented)


class TestExportedTypeVars(unittest.TestCase):
    def test_e_typevar(self) -> None:
        self.assertIsInstance(E, TypeVar)
        self.assertEqual(E.__name__, "E")

    def test_l_typevar(self) -> None:
        self.assertIsInstance(L, TypeVar)
        self.assertEqual(L.__name__, "L")

    def test_r_typevar(self) -> None:
        self.assertIsInstance(R, TypeVar)
        self.assertEqual(R.__name__, "R")

    def test_t_typevar(self) -> None:
        self.assertIsInstance(T, TypeVar)
        self.assertEqual(T.__name__, "T")

    def test_u_typevar(self) -> None:
        self.assertIsInstance(U, TypeVar)
        self.assertEqual(U.__name__, "U")


if __name__ == "__main__":
    unittest.main()


class TestSequence:
    def test_all_right(self):
        assert sequence([Either.right(1), Either.right(2)]) == Either.right([1, 2])

    def test_first_left(self):
        assert sequence([Either.right(1), Either.left("e"), Either.right(3)]) == Either.left("e")

    def test_empty(self):
        assert sequence([]) == Either.right([])


class TestTraverse:
    def test_all_right(self):
        assert traverse([1, 2], lambda x: Either.right(x * 2)) == Either.right([2, 4])

    def test_left(self):
        def fn(x):
            return Either.left("bad") if x == 2 else Either.right(x)
        assert traverse([1, 2, 3], fn) == Either.left("bad")


class TestPartition:
    def test_mixed(self):
        assert partition([Either.right(1), Either.left("e"), Either.right(2)]) == (["e"], [1, 2])

    def test_empty(self):
        assert partition([]) == ([], [])

    def test_all_right(self):
        assert partition([Either.right(1), Either.right(2)]) == ([], [1, 2])

    def test_all_left(self):
        assert partition([Either.left("a"), Either.left("b")]) == (["a", "b"], [])

    def test_type_error(self):
        try:
            partition("no")  # type: ignore[arg-type]
        except TypeError:
            pass
        else:
            raise AssertionError("expected TypeError")


class TestIsRight:
    def test_right(self):
        assert is_right(Either.right(5)) is True

    def test_left(self):
        assert is_right(Either.left("e")) is False

    def test_type_error(self):
        try:
            is_right("no")  # type: ignore[arg-type]
        except TypeError:
            pass
        else:
            raise AssertionError("expected TypeError")


class TestIsLeft:
    def test_left(self):
        assert is_left(Either.left("e")) is True

    def test_right(self):
        assert is_left(Either.right(5)) is False

    def test_type_error(self):
        try:
            is_left("no")  # type: ignore[arg-type]
        except TypeError:
            pass
        else:
            raise AssertionError("expected TypeError")


class TestMap:
    def test_right(self):
        assert map(Either.right(5), lambda x: x * 2) == Either.right(10)

    def test_left(self):
        assert map(Either.left("err"), lambda x: x * 2) == Either.left("err")

    def test_type_error(self):
        try:
            map("no", lambda x: x)  # type: ignore[arg-type]
        except TypeError:
            pass
        else:
            raise AssertionError("expected TypeError")


class TestMapLeft:
    def test_left(self):
        assert map_left(Either.left("err"), lambda e: e.upper()) == Either.left("ERR")

    def test_right(self):
        assert map_left(Either.right(5), lambda e: e.upper()) == Either.right(5)

    def test_type_error(self):
        try:
            map_left("no", lambda e: e)  # type: ignore[arg-type]
        except TypeError:
            pass
        else:
            raise AssertionError("expected TypeError")


class TestFlatMap:
    def test_right(self):
        assert flat_map(Either.right(5), lambda x: Either.right(x + 1)) == Either.right(6)

    def test_left(self):
        assert flat_map(Either.left("err"), lambda x: Either.right(x)) == Either.left("err")

    def test_type_error(self):
        try:
            flat_map("no", lambda x: Either.right(x))  # type: ignore[arg-type]
        except TypeError:
            pass
        else:
            raise AssertionError("expected TypeError")


class TestAndThen:
    def test_right(self):
        assert and_then(Either.right(5), lambda x: Either.right(x + 1)) == Either.right(6)

    def test_left(self):
        assert and_then(Either.left("err"), lambda x: Either.right(x)) == Either.left("err")

    def test_aliases_flat_map(self):
        assert and_then is flat_map


class TestOrElse:
    def test_right(self):
        assert or_else(Either.right(1), Either.right(2)) == Either.right(1)

    def test_left(self):
        assert or_else(Either.left("a"), Either.right(2)) == Either.right(2)

    def test_type_error(self):
        try:
            or_else("no", Either.right(2))  # type: ignore[arg-type]
        except TypeError:
            pass
        else:
            raise AssertionError("expected TypeError")


class TestFold:
    def test_right(self):
        assert fold(Either.right(5), lambda e: -1, lambda x: x * 2) == 10

    def test_left(self):
        assert fold(Either.left("err"), lambda e: len(e), lambda x: x) == 3

    def test_type_error(self):
        try:
            fold("no", lambda e: -1, lambda x: x)  # type: ignore[arg-type]
        except TypeError:
            pass
        else:
            raise AssertionError("expected TypeError")


class TestSwap:
    def test_right(self):
        assert swap(Either.right(5)) == Either.left(5)

    def test_left(self):
        assert swap(Either.left("err")) == Either.right("err")

    def test_type_error(self):
        try:
            swap("no")  # type: ignore[arg-type]
        except TypeError:
            pass
        else:
            raise AssertionError("expected TypeError")


class TestUnwrapOr:
    def test_right(self):
        assert unwrap_or(Either.right(10), 0) == 10

    def test_left(self):
        assert unwrap_or(Either.left("err"), 0) == 0

    def test_type_error(self):
        try:
            unwrap_or("no", 0)  # type: ignore[arg-type]
        except TypeError:
            pass
        else:
            raise AssertionError("expected TypeError")


class TestUnwrapOrElse:
    def test_right(self):
        assert unwrap_or_else(Either.right(10), lambda e: 0) == 10

    def test_left(self):
        assert unwrap_or_else(Either.left("err"), lambda e: len(e)) == 3

    def test_type_error(self):
        try:
            unwrap_or_else("no", lambda e: 0)  # type: ignore[arg-type]
        except TypeError:
            pass
        else:
            raise AssertionError("expected TypeError")


class TestFilter:
    def test_right_matches(self):
        assert filter(Either.right(10), lambda x: x > 5) == Either.right(10)

    def test_right_does_not_match(self):
        assert filter(Either.right(3), lambda x: x > 5) == Either.left(3)

    def test_left(self):
        assert filter(Either.left("err"), lambda x: x > 5) == Either.left("err")

    def test_type_error(self):
        try:
            filter("no", lambda x: x > 5)  # type: ignore[arg-type]
        except TypeError:
            pass
        else:
            raise AssertionError("expected TypeError")
