import typing
import unittest
from typing import List, Optional, TypedDict

from typing_utils import (
    ClassVar,
    Final,
    Literal,
    Self,
    TypeAlias,
    assert_never,
    assert_type,
    cast,
    clear_overloads,
    final,
    get_args,
    get_origin,
    get_overloads,
    get_type_hints,
    is_literal,
    is_typeddict,
    no_type_check,
    overload,
    reveal_type,
    runtime_checkable,
)


class TestTypingUtils(unittest.TestCase):
    def test_get_type_hints(self):
        def greet(name: str) -> str:
            return f"hello {name}"

        hints = get_type_hints(greet)
        self.assertEqual(hints["name"], str)
        self.assertEqual(hints["return"], str)

    def test_get_origin(self):
        self.assertEqual(get_origin(List[int]), list)
        self.assertIsNone(get_origin(int))

    def test_get_args(self):
        self.assertEqual(get_args(List[int]), (int,))
        self.assertEqual(get_args(dict), ())
        self.assertEqual(get_args(Optional[str]), (str, type(None)))

    def test_assert_type(self):
        self.assertIs(assert_type(1, int), 1)

    def test_assert_never(self):
        with self.assertRaises(AssertionError):
            assert_never(42)
        with self.assertRaises(AssertionError):
            assert_never("unexpected")

    def test_is_typeddict(self):
        class Point(TypedDict):
            x: int
            y: int

        self.assertTrue(is_typeddict(Point))
        self.assertFalse(is_typeddict(int))

    def test_is_literal(self):
        self.assertTrue(is_literal(Literal["a", "b"]))
        self.assertTrue(is_literal(Literal[1, 2]))
        self.assertFalse(is_literal(int))
        self.assertFalse(is_literal(str))

    def test_final(self):
        @final
        class FinalClass:
            pass

        @final
        def final_method(self) -> None:
            pass

        self.assertTrue(hasattr(FinalClass, "__final__"))

    def test_runtime_checkable(self):
        from typing import Protocol

        @runtime_checkable
        class MyProto(Protocol):
            def method(self) -> int: ...

        class Implements:
            def method(self) -> int:
                return 1

        class NotImplements:
            pass

        self.assertTrue(isinstance(Implements(), MyProto))  # type: ignore[misc]
        self.assertFalse(isinstance(NotImplements(), MyProto))  # type: ignore[misc]

    def test_clear_overloads(self):
        from typing import overload

        @overload
        def func(x: int) -> int: ...

        @overload
        def func(x: str) -> str: ...

        clear_overloads()

    def test_get_overloads(self):
        from typing import overload

        @overload
        def func(x: int) -> int: ...

        @overload
        def func(x: str) -> str: ...

        def func(x):
            return x

        self.assertEqual(len(get_overloads(func)), 2)

    def test_no_type_check(self):
        @no_type_check
        def untyped_func(x):
            return x.unknown_attribute

        @no_type_check
        class UntypedClass:
            def method(self):
                return self.unknown_attribute

        self.assertTrue(callable(untyped_func))

    def test_reexports_match_typing(self):
        self.assertIs(overload, typing.overload)
        self.assertIs(Final, typing.Final)
        self.assertIs(Literal, typing.Literal)
        self.assertIs(ClassVar, typing.ClassVar)
        self.assertIs(Self, typing.Self)

    def test_cast(self):
        self.assertEqual(cast(int, "42"), "42")

    def test_reveal_type(self):
        self.assertEqual(reveal_type(42), 42)

    def test_typealias(self):
        self.assertIs(TypeAlias, typing.TypeAlias)

if __name__ == "__main__":
    unittest.main()
