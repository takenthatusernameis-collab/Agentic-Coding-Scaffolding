import typing
import unittest
from typing import List, Optional, TypedDict

from typing_utils import (
    Annotated,
    ClassVar,
    Concatenate,
    Final,
    Generic,
    Literal,
    LiteralString,
    Never,
    NewType,
    NotRequired,
    ParamSpec,
    ParamSpecArgs,
    ParamSpecKwargs,
    Protocol,
    Required,
    Self,
    TypeAlias,
    TypeAliasType,
    TypeGuard,
    TypeVar,
    TypeVarTuple,
    Unpack,
    assert_never,
    assert_type,
    cast,
    clear_overloads,
    dataclass_transform,
    final,
    get_args,
    get_origin,
    get_overloads,
    get_type_hints,
    is_literal,
    is_typeddict,
    no_type_check,
    no_type_check_decorator,
    overload,
    override,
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

    def test_cast(self):
        self.assertEqual(cast(int, "42"), "42")

    def test_reveal_type(self):
        self.assertEqual(reveal_type(42), 42)

    def test_typealias(self):
        self.assertIs(TypeAlias, typing.TypeAlias)

    def test_no_type_check_decorator(self):
        @no_type_check_decorator
        def untyped_func(x):
            return x.unknown_attribute

        @no_type_check_decorator
        class UntypedClass:
            def method(self):
                return self.unknown_attribute

        self.assertTrue(callable(untyped_func))

    def test_dataclass_transform(self):
        @dataclass_transform()
        def create_model(**fields):
            pass

        @dataclass_transform(eq_default=False, order_default=True)
        class ModelFactory:
            pass

        self.assertTrue(callable(create_model))

    def test_override(self):
        class Base:
            def method(self) -> int:
                return 1

        class Derived(Base):
            @override
            def method(self) -> int:
                return 42

        self.assertEqual(Derived().method(), 42)

    def test_reexports_match_typing(self):
        self.assertIs(overload, typing.overload)
        self.assertIs(Final, typing.Final)
        self.assertIs(Literal, typing.Literal)
        self.assertIs(ClassVar, typing.ClassVar)
        self.assertIs(Self, typing.Self)
        self.assertIs(Never, typing.Never)
        self.assertIs(TypeGuard, typing.TypeGuard)
        self.assertIs(ParamSpec, typing.ParamSpec)
        self.assertIs(ParamSpecArgs, typing.ParamSpecArgs)
        self.assertIs(ParamSpecKwargs, typing.ParamSpecKwargs)
        self.assertIs(TypeVarTuple, typing.TypeVarTuple)
        self.assertIs(LiteralString, typing.LiteralString)
        self.assertIs(Required, typing.Required)
        self.assertIs(NotRequired, typing.NotRequired)
        self.assertIs(Unpack, typing.Unpack)
        self.assertIs(TypeAliasType, typing.TypeAliasType)
        self.assertIs(override, typing.override)

    def test_typeguard_usage(self):
        from typing import TypeGuard

        def is_str(val: object) -> TypeGuard[str]:
            return isinstance(val, str)

        self.assertTrue(is_str("hello"))
        self.assertFalse(is_str(42))

    def test_required_notrequired(self):
        from typing import NotRequired, Required, TypedDict

        class Person(TypedDict):
            name: Required[str]
            age: NotRequired[int]

        self.assertIs(Required, typing.Required)
        self.assertIs(NotRequired, typing.NotRequired)

    def test_paramspec(self):
        from typing import Callable, ParamSpec

        P = ParamSpec("P")

        def decorator(func: Callable[P, int]) -> Callable[P, str]:
            def wrapper(*args: P.args, **kwargs: P.kwargs) -> str:
                return str(func(*args, **kwargs))
            return wrapper

        @decorator
        def add(a: int, b: int) -> int:
            return a + b

        self.assertEqual(add(1, 2), "3")

    def test_typevar(self):
        T = TypeVar("T")
        self.assertEqual(T.__name__, "T")
        self.assertIs(TypeVar, typing.TypeVar)

    def test_typevar_tuple(self):
        from typing import Generic, TypeVarTuple

        Ts = TypeVarTuple("Ts")

        class TupleContainer(Generic[*Ts]):
            pass

        self.assertIsInstance(TupleContainer[int, str](), TupleContainer)

    def test_literal_string(self):
        from typing import LiteralString

        def accept_literal_string(s: LiteralString) -> LiteralString:
            return s

        self.assertEqual(accept_literal_string("hello"), "hello")

    def test_unpack(self):
        from typing import TypedDict, Unpack

        class Movie(TypedDict):
            title: str
            year: int

        def func(**kwargs: Unpack[Movie]) -> None:
            pass

        func(title="Inception", year=2010)

    def test_typealiastype(self):
        from typing import TypeAliasType

        MyInt = TypeAliasType("MyInt", int)
        self.assertTrue(hasattr(MyInt, "__value__"))

    def test_never(self):
        from typing import Never

        def never_returns() -> Never:
            raise Exception("never returns")

        with self.assertRaises(Exception):
            never_returns()

    def test_annotated_reexport(self):
        self.assertIs(Annotated, typing.Annotated)

    def test_concatenate_reexport(self):
        self.assertIs(Concatenate, typing.Concatenate)

    def test_generic_reexport(self):
        self.assertIs(Generic, typing.Generic)

    def test_newtype_reexport(self):
        self.assertIs(NewType, typing.NewType)

    def test_protocol_reexport(self):
        self.assertIs(Protocol, typing.Protocol)

    def test_annotated_usage(self):
        from typing import Annotated
        # Annotated allows adding metadata to types
        MyInt = Annotated[int, "some metadata", 42]
        self.assertTrue(hasattr(MyInt, "__metadata__"))
        self.assertEqual(MyInt.__metadata__, ("some metadata", 42))

    def test_newtype_usage(self):
        UserId = NewType("UserId", int)
        uid = UserId(42)
        self.assertEqual(uid, 42)
        self.assertIsInstance(uid, int)
        # NewType creates a distinct type at static check time
        self.assertTrue(hasattr(UserId, "__supertype__"))
        self.assertEqual(UserId.__supertype__, int)

    def test_protocol_usage(self):
        from typing import Protocol

        @runtime_checkable
        class Drawable(Protocol):
            def draw(self) -> str: ...

        class Circle:
            def draw(self) -> str:
                return "circle"

        class Square:
            def draw(self) -> str:
                return "square"

        self.assertIsInstance(Circle(), Drawable)
        self.assertIsInstance(Square(), Drawable)
        self.assertNotIsInstance(object(), Drawable)

    def test_generic_usage(self):
        from typing import Generic, TypeVar

        T = TypeVar("T")

        class Container(Generic[T]):
            def __init__(self, value: T) -> None:
                self.value = value

            def get(self) -> T:
                return self.value

        c = Container(42)
        self.assertEqual(c.get(), 42)
        self.assertIsInstance(c, Container)

    def test_concatenate_usage(self):
        from typing import Callable, Concatenate, ParamSpec

        P = ParamSpec("P")

        def decorator(func: Callable[Concatenate[int, P], str]) -> Callable[P, str]:
            def wrapper(*args: P.args, **kwargs: P.kwargs) -> str:
                return func(42, *args, **kwargs)
            return wrapper

        @decorator
        def greet(prefix: int, name: str) -> str:
            return f"{prefix}: Hello {name}"

        self.assertEqual(greet("world"), "42: Hello world")

if __name__ == "__main__":
    unittest.main()
