"""Tests for functools_utils module."""

import unittest
from typing import TypeVar

from functools_utils import (
    R,
    T,
    apply,
    cache,
    cached_property,
    cmp_to_key,
    compose,
    const,
    curry,
    flip,
    lru_cache,
    partial,
    partialmethod,
    pipe,
    recursive_repr,
    reduce,
    singledispatch,
    singledispatchmethod,
    total_ordering,
    update_wrapper,
    wraps,
)


class TestCompose(unittest.TestCase):
    def test_compose_basic(self) -> None:
        def add_one(x: int) -> int:
            return x + 1

        def multiply_by_two(x: int) -> int:
            return x * 2

        composed = compose(multiply_by_two, add_one)
        self.assertEqual(composed(3), 8)

    def test_compose_single_function(self) -> None:
        def double(x: int) -> int:
            return x * 2

        composed = compose(double)
        self.assertEqual(composed(5), 10)

    def test_compose_multiple_functions(self) -> None:
        def add_one(x: int) -> int:
            return x + 1

        def double(x: int) -> int:
            return x * 2

        def subtract_three(x: int) -> int:
            return x - 3

        composed = compose(subtract_three, double, add_one)
        self.assertEqual(composed(4), 7)

    def test_compose_no_functions_raises(self) -> None:
        with self.assertRaises(ValueError):
            compose()


class TestPipe(unittest.TestCase):
    def test_pipe_basic(self) -> None:
        def add_one(x: int) -> int:
            return x + 1

        def multiply_by_two(x: int) -> int:
            return x * 2

        result = pipe(3, add_one, multiply_by_two)
        self.assertEqual(result, 8)

    def test_pipe_no_functions(self) -> None:
        result = pipe(5)
        self.assertEqual(result, 5)

    def test_pipe_multiple_functions(self) -> None:
        def double(x: int) -> int:
            return x * 2

        def add_three(x: int) -> int:
            return x + 3

        def subtract_one(x: int) -> int:
            return x - 1

        result = pipe(2, double, add_three, subtract_one)
        self.assertEqual(result, 6)


class TestCurry(unittest.TestCase):
    def test_curry_simple_function(self) -> None:
        def add(x: int, y: int) -> int:
            return x + y

        curried = curry(add)
        self.assertEqual(curried(1)(2), 3)

    def test_curry_full_application_immediate(self) -> None:
        def add(x: int, y: int) -> int:
            return x + y

        curried = curry(add)
        self.assertEqual(curried(1, 2), 3)

    def test_curry_three_args(self) -> None:
        def multiply(a: int, b: int, c: int) -> int:
            return a * b * c

        curried = curry(multiply)
        self.assertEqual(curried(2)(3)(4), 24)
        self.assertEqual(curried(2, 3)(4), 24)
        self.assertEqual(curried(2)(3, 4), 24)

    def test_curry_non_callable_raises(self) -> None:
        with self.assertRaises(TypeError):
            curry("not callable")  # type: ignore[arg-type]

    def test_curry_builtin_function(self) -> None:
        curried = curry(len)
        self.assertEqual(curried([1, 2, 3]), 3)

    def test_curry_with_default_args(self) -> None:
        def add(x: int, y: int, z: int = 10) -> int:
            return x + y + z

        curried = curry(add)
        # Standard currying: call when all required args are satisfied;
        # defaults apply for any remaining parameters.
        self.assertEqual(curried(1)(2), 13)
        self.assertEqual(curried(1, 2), 13)
        self.assertEqual(curried(1)(2, 3), 6)
        self.assertEqual(curried(1, 2, 3), 6)

    def test_curry_with_keyword_only_args(self) -> None:
        def func(a: int, *, b: int = 5) -> int:
            return a + b

        curried = curry(func)
        # b has a default, so supplying a alone completes the call.
        self.assertEqual(curried(1), 6)
        self.assertEqual(curried(1, b=2), 3)

    def test_curry_with_varargs(self) -> None:
        def total(*values: int) -> int:
            return sum(values)

        curried = curry(total)
        # Variadic functions have no required parameters, so the first
        # application is already a complete call.
        self.assertEqual(curried(1), 1)
        self.assertEqual(curried(1, 2, 3), 6)


class TestApply(unittest.TestCase):
    def test_apply_basic(self) -> None:
        result = apply(lambda x: x * 2, 5)
        self.assertEqual(result, 10)

    def test_apply_non_callable_raises(self) -> None:
        with self.assertRaises(TypeError):
            apply("not callable", 5)  # type: ignore[arg-type]


class TestExportedTypeVars(unittest.TestCase):
    def test_r_typevar(self) -> None:
        self.assertIsInstance(R, TypeVar)
        self.assertEqual(R.__name__, "R")

    def test_t_typevar(self) -> None:
        self.assertIsInstance(T, TypeVar)
        self.assertEqual(T.__name__, "T")


class TestFlip(unittest.TestCase):
    def test_flip_swaps_first_two_args(self) -> None:
        def subtract(a: int, b: int) -> int:
            return a - b

        self.assertEqual(flip(subtract)(3, 10), 7)

    def test_flip_preserves_extra_args(self) -> None:
        def concat(a: str, b: str, sep: str) -> str:
            return f"{a}{sep}{b}"

        self.assertEqual(flip(concat)("a", "b", "-"), "b-a")

    def test_flip_non_callable_raises(self) -> None:
        with self.assertRaises(TypeError):
            flip("not callable")  # type: ignore[arg-type]


class TestConst(unittest.TestCase):
    def test_const_returns_fixed_value(self) -> None:
        answer = const(42)
        self.assertEqual(answer(), 42)

    def test_const_ignores_arguments(self) -> None:
        answer = const("x")
        self.assertEqual(answer(1, 2, 3, key="ignored"), "x")

    def test_const_returns_callable(self) -> None:
        self.assertTrue(callable(const(None)))


class TestPartial(unittest.TestCase):
    def test_partial_fixes_leading_args(self) -> None:
        def multiply(a: int, b: int, c: int) -> int:
            return a * b * c

        triple = partial(multiply, 3)
        self.assertEqual(triple(2, 4), 24)

    def test_partial_fixes_keyword_args(self) -> None:
        def greet(name: str, greeting: str) -> str:
            return f"{greeting}, {name}"

        hello = partial(greet, greeting="Hello")
        self.assertEqual(hello("World"), "Hello, World")

    def test_partial_non_callable_raises(self) -> None:
        with self.assertRaises(TypeError):
            partial("not callable")  # type: ignore[arg-type]


class TestReduce(unittest.TestCase):
    def test_reduce_without_initializer(self) -> None:
        self.assertEqual(reduce(lambda acc, x: acc + x, [1, 2, 3, 4]), 10)

    def test_reduce_with_initializer(self) -> None:
        self.assertEqual(reduce(lambda acc, x: acc + x, [1, 2, 3], 10), 16)

    def test_reduce_single_element(self) -> None:
        self.assertEqual(reduce(lambda acc, x: acc + x, [7]), 7)

    def test_reduce_with_none_initializer(self) -> None:
        self.assertEqual(reduce(lambda acc, x: (acc or 0) + x, [1, 2], None), 3)


class TestLruCache(unittest.TestCase):
    def test_lru_cache_basic(self) -> None:
        call_count = 0

        @lru_cache(maxsize=32)
        def add_one(x: int) -> int:
            nonlocal call_count
            call_count += 1
            return x + 1

        self.assertEqual(add_one(1), 2)
        self.assertEqual(call_count, 1)
        self.assertEqual(add_one(1), 2)  # cached
        self.assertEqual(call_count, 1)
        self.assertEqual(add_one(2), 3)
        self.assertEqual(call_count, 2)

    def test_lru_cache_maxsize_none(self) -> None:
        call_count = 0

        @lru_cache(maxsize=None)
        def multiply(x: int) -> int:
            nonlocal call_count
            call_count += 1
            return x * 2

        self.assertEqual(multiply(5), 10)
        self.assertEqual(call_count, 1)
        self.assertEqual(multiply(5), 10)  # cached
        self.assertEqual(call_count, 1)

    def test_lru_cache_typed(self) -> None:
        call_count = 0

        @lru_cache(maxsize=32, typed=True)
        def identity(x: int) -> int:
            nonlocal call_count
            call_count += 1
            return x

        self.assertEqual(identity(1), 1)
        self.assertEqual(call_count, 1)
        # With typed=True, int and float are cached separately
        self.assertEqual(identity(1.0), 1)
        self.assertEqual(call_count, 2)

    def test_lru_cache_info(self) -> None:
        @lru_cache(maxsize=2)
        def func(x: int) -> int:
            return x

        func(1)
        func(1)
        func(2)
        info = func.cache_info()  # type: ignore[attr-defined]
        self.assertEqual(info.hits, 1)
        self.assertEqual(info.misses, 2)
        self.assertEqual(info.maxsize, 2)
        self.assertEqual(info.currsize, 2)

    def test_lru_cache_clear(self) -> None:
        call_count = 0

        @lru_cache(maxsize=32)
        def func(x: int) -> int:
            nonlocal call_count
            call_count += 1
            return x

        func(1)
        func(1)
        self.assertEqual(call_count, 1)
        func.cache_clear()  # type: ignore[attr-defined]
        func(1)
        self.assertEqual(call_count, 2)

    def test_lru_cache_type_errors(self) -> None:
        with self.assertRaises(TypeError):
            lru_cache(maxsize="32")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            lru_cache(maxsize=True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            lru_cache(typed="true")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            lru_cache(typed=1)  # type: ignore[arg-type]

    def test_lru_cache_value_errors(self) -> None:
        with self.assertRaises(ValueError):
            lru_cache(maxsize=-1)


class TestCache(unittest.TestCase):
    def test_cache_basic(self) -> None:
        call_count = 0

        @cache
        def square(x: int) -> int:
            nonlocal call_count
            call_count += 1
            return x * x

        self.assertEqual(square(5), 25)
        self.assertEqual(call_count, 1)
        self.assertEqual(square(5), 25)  # cached
        self.assertEqual(call_count, 1)
        self.assertEqual(square(6), 36)
        self.assertEqual(call_count, 2)

    def test_cache_unbounded(self) -> None:
        @cache
        def func(x: int) -> int:
            return x

        # Add many entries to verify no eviction
        for i in range(100):
            self.assertEqual(func(i), i)
        self.assertEqual(func.cache_info().currsize, 100)  # type: ignore[attr-defined]

    def test_cache_non_callable_raises(self) -> None:
        with self.assertRaises(TypeError):
            cache("not callable")  # type: ignore[arg-type]


class TestCachedProperty(unittest.TestCase):
    def test_cached_property_basic(self) -> None:
        class Data:
            def __init__(self, value: int):
                self.value = value
                self.call_count = 0

            @cached_property
            def squared(self) -> int:
                self.call_count += 1
                return self.value ** 2

        d = Data(5)
        self.assertEqual(d.call_count, 0)
        self.assertEqual(d.squared, 25)
        self.assertEqual(d.call_count, 1)
        self.assertEqual(d.squared, 25)  # cached
        self.assertEqual(d.call_count, 1)

    def test_cached_property_different_instances(self) -> None:
        class Data:
            def __init__(self, value: int):
                self.value = value
                self.call_count = 0

            @cached_property
            def squared(self) -> int:
                self.call_count += 1
                return self.value ** 2

        d1 = Data(3)
        d2 = Data(4)
        self.assertEqual(d1.squared, 9)
        self.assertEqual(d2.squared, 16)
        self.assertEqual(d1.call_count, 1)
        self.assertEqual(d2.call_count, 1)

    def test_cached_property_non_callable_raises(self) -> None:
        with self.assertRaises(TypeError):
            cached_property("not callable")  # type: ignore[arg-type]


class TestCmpToKey(unittest.TestCase):
    def test_cmp_to_key_basic(self) -> None:
        def compare(a: int, b: int) -> int:
            return a - b

        key = cmp_to_key(compare)
        self.assertEqual(sorted([3, 1, 2], key=key), [1, 2, 3])

    def test_cmp_to_key_reverse(self) -> None:
        def compare(a: int, b: int) -> int:
            return b - a

        key = cmp_to_key(compare)
        self.assertEqual(sorted([1, 2, 3], key=key), [3, 2, 1])

    def test_cmp_to_key_with_min_max(self) -> None:
        def compare(a: int, b: int) -> int:
            return a - b

        key = cmp_to_key(compare)
        self.assertEqual(min([3, 1, 2], key=key), 1)
        self.assertEqual(max([3, 1, 2], key=key), 3)

    def test_cmp_to_key_non_callable_raises(self) -> None:
        with self.assertRaises(TypeError):
            cmp_to_key("not callable")  # type: ignore[arg-type]

    def test_cmp_to_key_consistency_with_itertools(self) -> None:
        import functools

        def compare(a: int, b: int) -> int:
            return a - b

        self.assertEqual(
            sorted([3, 1, 2], key=cmp_to_key(compare)),
            sorted([3, 1, 2], key=functools.cmp_to_key(compare)),
        )


class TestTotalOrdering(unittest.TestCase):
    def test_total_ordering_lt_only(self) -> None:
        @total_ordering
        class Point:
            def __init__(self, x: int, y: int):
                self.x = x
                self.y = y

            def __eq__(self, other: object) -> bool:
                return isinstance(other, Point) and self.x == other.x and self.y == other.y

            def __lt__(self, other: "Point") -> bool:
                return (self.x, self.y) < (other.x, other.y)

        self.assertTrue(Point(1, 2) < Point(3, 4))  # type: ignore[operator]
        self.assertTrue(Point(1, 2) <= Point(1, 2))  # type: ignore[operator]
        self.assertTrue(Point(1, 2) <= Point(3, 4))  # type: ignore[operator]
        self.assertTrue(Point(3, 4) > Point(1, 2))  # type: ignore[operator]
        self.assertTrue(Point(1, 2) >= Point(1, 2))  # type: ignore[operator]
        self.assertTrue(Point(3, 4) >= Point(1, 2))  # type: ignore[operator]

    def test_total_ordering_le_only(self) -> None:
        @total_ordering
        class Point:
            def __init__(self, x: int):
                self.x = x

            def __eq__(self, other: object) -> bool:
                return isinstance(other, Point) and self.x == other.x

            def __le__(self, other: "Point") -> bool:
                return self.x <= other.x

        self.assertTrue(Point(1) < Point(2))  # type: ignore[operator]
        self.assertTrue(Point(1) <= Point(2))  # type: ignore[operator]
        self.assertTrue(Point(2) > Point(1))  # type: ignore[operator]
        self.assertTrue(Point(2) >= Point(1))  # type: ignore[operator]

    def test_total_ordering_gt_only(self) -> None:
        @total_ordering
        class Point:
            def __init__(self, x: int):
                self.x = x

            def __eq__(self, other: object) -> bool:
                return isinstance(other, Point) and self.x == other.x

            def __gt__(self, other: "Point") -> bool:
                return self.x > other.x

        self.assertTrue(Point(2) > Point(1))  # type: ignore[operator]
        self.assertTrue(Point(2) >= Point(1))  # type: ignore[operator]
        self.assertTrue(Point(1) < Point(2))  # type: ignore[operator]
        self.assertTrue(Point(1) <= Point(2))  # type: ignore[operator]

    def test_total_ordering_ge_only(self) -> None:
        @total_ordering
        class Point:
            def __init__(self, x: int):
                self.x = x

            def __eq__(self, other: object) -> bool:
                return isinstance(other, Point) and self.x == other.x

            def __ge__(self, other: "Point") -> bool:
                return self.x >= other.x

        self.assertTrue(Point(2) > Point(1))  # type: ignore[operator]
        self.assertTrue(Point(2) >= Point(1))  # type: ignore[operator]
        self.assertTrue(Point(1) < Point(2))  # type: ignore[operator]
        self.assertTrue(Point(1) <= Point(2))  # type: ignore[operator]

    def test_total_ordering_non_class_raises(self) -> None:
        with self.assertRaises(TypeError):
            total_ordering("not a class")  # type: ignore[arg-type]

    def test_total_ordering_consistency_with_functools(self) -> None:
        import functools

        @functools.total_ordering
        class StdPoint:
            def __init__(self, x: int):
                self.x = x

            def __eq__(self, other: object) -> bool:
                return isinstance(other, StdPoint) and self.x == other.x

            def __lt__(self, other: "StdPoint") -> bool:
                return self.x < other.x

        @total_ordering
        class OurPoint:
            def __init__(self, x: int):
                self.x = x

            def __eq__(self, other: object) -> bool:
                return isinstance(other, OurPoint) and self.x == other.x

            def __lt__(self, other: "OurPoint") -> bool:
                return self.x < other.x

        a1, a2 = StdPoint(1), StdPoint(2)
        b1, b2 = OurPoint(1), OurPoint(2)
        self.assertEqual(a1 < a2, b1 < b2)  # type: ignore[operator]
        self.assertEqual(a1 <= a2, b1 <= b2)  # type: ignore[operator]
        self.assertEqual(a1 > a2, b1 > b2)  # type: ignore[operator]
        self.assertEqual(a1 >= a2, b1 >= b2)  # type: ignore[operator]


class TestSingledispatch(unittest.TestCase):
    def test_singledispatch_basic(self) -> None:
        @singledispatch
        def fun(arg):
            return f"default: {arg!r}"

        @fun.register
        def _(arg: int):
            return f"int: {arg}"

        @fun.register
        def _(arg: str):
            return f"str: {arg}"

        self.assertEqual(fun(1), "int: 1")
        self.assertEqual(fun("hello"), "str: hello")
        self.assertEqual(fun(1.5), "default: 1.5")

    def test_singledispatch_register_with_type(self) -> None:
        @singledispatch
        def fun(arg):
            return "default"

        @fun.register(int)
        def _(arg):
            return "int"

        @fun.register(float)
        def _(arg):
            return "float"

        self.assertEqual(fun(1), "int")
        self.assertEqual(fun(1.0), "float")
        self.assertEqual(fun("x"), "default")

    def test_singledispatch_mro_resolution(self) -> None:
        class Base:
            pass

        class Derived(Base):
            pass

        @singledispatch
        def fun(arg):
            return "default"

        @fun.register(Base)
        def _(arg):
            return "base"

        # Derived should use Base's implementation
        self.assertEqual(fun(Derived()), "base")

    def test_singledispatch_non_callable_raises(self) -> None:
        with self.assertRaises(TypeError):
            singledispatch("not callable")  # type: ignore[arg-type]

    def test_singledispatch_consistency_with_functools(self) -> None:
        import functools

        @functools.singledispatch
        def std_fun(arg):
            return "std"

        @std_fun.register(int)
        def _(arg):
            return "int"

        @singledispatch
        def our_fun(arg):
            return "std"

        @our_fun.register(int)
        def _(arg):
            return "int"

        # Both should dispatch the same way
        self.assertEqual(std_fun(1), our_fun(1))
        self.assertEqual(std_fun("x"), our_fun("x"))
        self.assertEqual(std_fun(1.5), our_fun(1.5))


class TestSingledispatchMethod(unittest.TestCase):
    def test_singledispatchmethod_basic(self) -> None:
        class Negator:
            @singledispatchmethod
            def neg(self, arg):
                raise NotImplementedError(f"Cannot negate {type(arg)}")

            @neg.register
            def _(self, arg: int):
                return -arg

            @neg.register
            def _(self, arg: bool):
                return not arg

        n = Negator()
        self.assertEqual(n.neg(5), -5)
        self.assertEqual(n.neg(True), False)

    def test_singledispatchmethod_register_with_type(self) -> None:
        class Processor:
            @singledispatchmethod
            def process(self, arg):
                return "default"

            @process.register
            def _(self, arg: int):
                return f"int: {arg * 2}"

            @process.register
            def _(self, arg: str):
                return f"str: {arg.upper()}"

        p = Processor()
        self.assertEqual(p.process(3), "int: 6")
        self.assertEqual(p.process("hello"), "str: HELLO")
        self.assertEqual(p.process([1, 2]), "default")

    def test_singledispatchmethod_inheritance(self) -> None:
        class Base:
            @singledispatchmethod
            def handle(self, arg):
                return "base default"

            @handle.register
            def _(self, arg: int):
                return "base int"

        class Derived(Base):
            @singledispatchmethod
            def handle(self, arg):
                return "derived default"

            @handle.register
            def _(self, arg: str):
                return "derived str"

        d = Derived()
        # Should use Derived's handlers
        self.assertEqual(d.handle("x"), "derived str")
        self.assertEqual(d.handle(1), "derived default")

    def test_singledispatchmethod_non_callable_raises(self) -> None:
        with self.assertRaises(TypeError):
            singledispatchmethod("not callable")  # type: ignore[arg-type]

    def test_singledispatchmethod_consistency_with_functools(self) -> None:
        import functools

        class StdNegator:
            @functools.singledispatchmethod
            def neg(self, arg):
                return "std"

            @neg.register
            def _(self, arg: int):
                return -arg

        class OurNegator:
            @singledispatchmethod
            def neg(self, arg):
                return "our"

            @neg.register
            def _(self, arg: int):
                return -arg

        s = StdNegator()
        o = OurNegator()
        self.assertEqual(s.neg(5), o.neg(5))
        self.assertEqual(s.neg(True), o.neg(True))


class TestWraps(unittest.TestCase):
    def test_wraps_copies_metadata(self) -> None:
        def my_decorator(func):
            @wraps(func)
            def wrapper(*args, **kwargs):
                """Wrapper docstring."""
                return func(*args, **kwargs)

            return wrapper

        @my_decorator
        def original(x):
            """Original docstring."""
            return x * 2

        self.assertEqual(original.__name__, "original")
        self.assertEqual(original.__doc__, "Original docstring.")
        self.assertEqual(original(5), 10)

    def test_wraps_non_callable_raises(self) -> None:
        with self.assertRaises(TypeError):
            wraps("not callable")  # type: ignore[arg-type]


class TestUpdateWrapper(unittest.TestCase):
    def test_update_wrapper_copies_metadata(self) -> None:
        def original(x):
            """Original docstring."""
            return x * 2

        def wrapper(*args, **kwargs):
            """Wrapper docstring."""
            return original(*args, **kwargs)

        update_wrapper(wrapper, original)

        self.assertEqual(wrapper.__name__, "original")
        self.assertEqual(wrapper.__doc__, "Original docstring.")
        self.assertEqual(wrapper(5), 10)

    def test_update_wrapper_returns_wrapper(self) -> None:
        def original(x):
            return x + 1

        def wrapper(*args, **kwargs):
            return original(*args, **kwargs)

        result = update_wrapper(wrapper, original)
        self.assertIs(result, wrapper)

    def test_update_wrapper_custom_assigned_updated(self) -> None:
        def original(x):
            """Original docstring."""
            return x

        def wrapper(*args, **kwargs):
            """Wrapper docstring."""
            return original(*args, **kwargs)

        update_wrapper(wrapper, original, assigned=("__name__",), updated=())
        self.assertEqual(wrapper.__name__, "original")
        self.assertNotEqual(wrapper.__doc__, "Original docstring.")

    def test_update_wrapper_non_callable_wrapper_raises(self) -> None:
        def original(x):
            return x

        with self.assertRaises(TypeError):
            update_wrapper("not callable", original)  # type: ignore[arg-type]

    def test_update_wrapper_non_callable_wrapped_raises(self) -> None:
        def wrapper(*args, **kwargs):
            pass

        with self.assertRaises(TypeError):
            update_wrapper(wrapper, "not callable")  # type: ignore[arg-type]


class TestPartialmethod(unittest.TestCase):
    def test_partialmethod_positional(self) -> None:
        class Adder:
            def add(self, a: int, b: int) -> int:
                return a + b

            add_five = partialmethod(add, 5)

        self.assertEqual(Adder().add_five(3), 8)

    def test_partialmethod_keyword(self) -> None:
        class Greeter:
            def greet(self, punct: str = "!") -> str:
                return f"Hello{punct}"

            excited = partialmethod(greet, punct="!!")

        self.assertEqual(Greeter().excited(), "Hello!!")

    def test_partialmethod_non_callable_raises(self) -> None:
        with self.assertRaises(TypeError):
            partialmethod("not callable")  # type: ignore[arg-type]

    def test_partialmethod_consistency_with_functools(self) -> None:
        import functools

        class StdAdder:
            def add(self, a: int, b: int) -> int:
                return a + b

            add_five = functools.partialmethod(add, 5)

        class OurAdder:
            def add(self, a: int, b: int) -> int:
                return a + b

            add_five = partialmethod(add, 5)

        self.assertEqual(StdAdder().add_five(3), OurAdder().add_five(3))


if __name__ == "__main__":
    unittest.main()


class TestRecursiveRepr(unittest.TestCase):
    def test_recursive_repr(self) -> None:
        class Node:
            def __init__(self, value: int, child: "Node | None" = None) -> None:
                self.value = value
                self.child = child

            @recursive_repr()
            def __repr__(self) -> str:
                return f"Node({self.value}, {self.child!r})"

        node = Node(1)
        node.child = node
        self.assertEqual(repr(node), "Node(1, ...)")
