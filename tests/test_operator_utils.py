"""Tests for operator_utils."""

import unittest

from operator_utils import (
    absolute,
    add,
    and_,
    attrgetter,
    between,
    call,
    clamp,
    concat,
    contains,
    countOf,
    delitem,
    divide,
    eq,
    floordiv,
    ge,
    getitem,
    gt,
    iadd,
    iand,
    iconcat,
    identity,
    ifloordiv,
    ilshift,
    imatmul,
    imod,
    imul,
    index,
    indexOf,
    invert,
    ior,
    ipow,
    irshift,
    is_,
    is_not,
    isub,
    itemgetter,
    itruediv,
    ixor,
    le,
    length_hint,
    lshift,
    lt,
    matmul,
    methodcaller,
    modulo,
    multiply,
    ne,
    negate,
    not_,
    or_,
    pos,
    power,
    rshift,
    setitem,
    subtract,
    truth,
    xor,
)


class TestOperatorUtils(unittest.TestCase):
    def test_identity(self):
        self.assertEqual(identity(5), 5)
        self.assertEqual(identity("x"), "x")

    def test_negate(self):
        self.assertEqual(negate(3), -3)

    def test_negate_rejects_nan(self):
        with self.assertRaises(ValueError):
            negate(float("nan"))
        with self.assertRaises(ValueError):
            negate(float("inf"))
        with self.assertRaises(ValueError):
            negate(float("-inf"))

    def test_negate_rejects_non_number(self):
        with self.assertRaises(TypeError):
            negate("3")
        with self.assertRaises(TypeError):
            negate(True)

    def test_pos(self):
        self.assertEqual(pos(5), 5)
        self.assertEqual(pos(-3), -3)
        self.assertEqual(pos(0), 0)
        self.assertEqual(pos(0.0), 0.0)
        self.assertEqual(pos(2.5), 2.5)

    def test_pos_rejects_nan_inf(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(ValueError):
                pos(bad)

    def test_pos_rejects_non_number(self):
        with self.assertRaises(TypeError):
            pos("5")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            pos(True)
        with self.assertRaises(TypeError):
            pos(None)  # type: ignore[arg-type]

    def test_absolute(self):
        self.assertEqual(absolute(5), 5)
        self.assertEqual(absolute(-3), 3)
        self.assertEqual(absolute(0), 0)
        self.assertEqual(absolute(-2.5), 2.5)
        self.assertEqual(absolute(0.0), 0.0)

    def test_absolute_rejects_nan_inf(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(ValueError):
                absolute(bad)

    def test_absolute_rejects_non_number(self):
        with self.assertRaises(TypeError):
            absolute("5")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            absolute(True)
        with self.assertRaises(TypeError):
            absolute(None)  # type: ignore[arg-type]

    def test_add_subtract_multiply(self):
        self.assertEqual(add(2, 3), 5)
        self.assertEqual(subtract(5, 2), 3)
        self.assertEqual(multiply(2, 3), 6)

    def test_add_rejects_nan_inf(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(ValueError):
                add(bad, 1)
            with self.assertRaises(ValueError):
                add(1, bad)

    def test_subtract_rejects_nan_inf(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(ValueError):
                subtract(bad, 1)
            with self.assertRaises(ValueError):
                subtract(1, bad)

    def test_multiply_rejects_nan_inf(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(ValueError):
                multiply(bad, 1)
            with self.assertRaises(ValueError):
                multiply(1, bad)

    def test_divide_power_modulo(self):
        self.assertEqual(divide(10, 2), 5.0)
        self.assertEqual(power(2, 3), 8)
        self.assertEqual(modulo(10, 3), 1)

    def test_divide_rejects_nan_inf(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(ValueError):
                divide(bad, 1)
            with self.assertRaises(ValueError):
                divide(1, bad)

    def test_power_rejects_nan_inf(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(ValueError):
                power(bad, 2)
            with self.assertRaises(ValueError):
                power(2, bad)

    def test_modulo_rejects_nan_inf(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(ValueError):
                modulo(bad, 3)
            with self.assertRaises(ValueError):
                modulo(10, bad)

    def test_floordiv(self):
        self.assertEqual(floordiv(10, 3), 3)
        self.assertEqual(floordiv(-10, 3), -4)
        self.assertEqual(floordiv(10.5, 3), 3.0)
        self.assertEqual(floordiv(7, 2), 3)

    def test_floordiv_rejects_nan_inf(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(ValueError):
                floordiv(bad, 3)
            with self.assertRaises(ValueError):
                floordiv(10, bad)

    def test_floordiv_rejects_non_number(self):
        with self.assertRaises(TypeError):
            floordiv("10", 3)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            floordiv(10, "3")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            floordiv(True, 3)
        with self.assertRaises(TypeError):
            floordiv(10, False)

    def test_floordiv_zero_division(self):
        with self.assertRaises(ZeroDivisionError):
            floordiv(1, 0)

    def test_clamp(self):
        self.assertEqual(clamp(5, 0, 10), 5)
        self.assertEqual(clamp(-1, 0, 10), 0)
        self.assertEqual(clamp(11, 0, 10), 10)

    def test_clamp_rejects_non_finite(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(ValueError):
                clamp(bad, 0, 10)
            with self.assertRaises(ValueError):
                clamp(5, bad, 10)
            with self.assertRaises(ValueError):
                clamp(5, 0, bad)

    def test_clamp_rejects_inverted_bounds_and_non_number(self):
        with self.assertRaises(ValueError):
            clamp(5, 10, 0)
        with self.assertRaises(TypeError):
            clamp("5", 0, 10)
        with self.assertRaises(TypeError):
            clamp(5, "0", 10)
        with self.assertRaises(TypeError):
            clamp(5, 0, True)

    def test_between(self):
        self.assertTrue(between(5, 0, 10))
        self.assertTrue(between(0, 0, 10))
        self.assertFalse(between(0, 0, 10, inclusive=False))

    def test_between_rejects_nan_inf(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(ValueError):
                between(bad, 0, 10)
            with self.assertRaises(ValueError):
                between(5, bad, 10)
            with self.assertRaises(ValueError):
                between(5, 0, bad)

    def test_between_rejects_inverted_bounds(self):
        with self.assertRaises(ValueError):
            between(5, 10, 0)

    def test_between_rejects_non_number(self):
        with self.assertRaises(TypeError):
            between("5", 0, 10)
        with self.assertRaises(TypeError):
            between(5, "0", 10)
        with self.assertRaises(TypeError):
            between(5, 0, True)

    # Comparison operators
    def test_eq(self):
        self.assertTrue(eq(5, 5))
        self.assertTrue(eq("a", "a"))
        self.assertFalse(eq(5, 3))
        self.assertFalse(eq("a", "b"))

    def test_eq_rejects_non_comparable(self):
        with self.assertRaises(TypeError):
            eq(5, {})
        with self.assertRaises(TypeError):
            eq({}, 5)

    def test_ne(self):
        self.assertTrue(ne(5, 3))
        self.assertTrue(ne("a", "b"))
        self.assertFalse(ne(5, 5))
        self.assertFalse(ne("a", "a"))

    def test_lt(self):
        self.assertTrue(lt(3, 5))
        self.assertTrue(lt("a", "b"))
        self.assertFalse(lt(5, 3))
        self.assertFalse(lt(5, 5))

    def test_lt_rejects_non_comparable(self):
        with self.assertRaises(TypeError):
            lt(5, {})

    def test_le(self):
        self.assertTrue(le(3, 5))
        self.assertTrue(le(5, 5))
        self.assertTrue(le("a", "b"))
        self.assertFalse(le(5, 3))

    def test_gt(self):
        self.assertTrue(gt(5, 3))
        self.assertTrue(gt("b", "a"))
        self.assertFalse(gt(3, 5))
        self.assertFalse(gt(5, 5))

    def test_ge(self):
        self.assertTrue(ge(5, 3))
        self.assertTrue(ge(5, 5))
        self.assertTrue(ge("b", "a"))
        self.assertFalse(ge(3, 5))

    # Logical operators
    def test_and(self):
        self.assertTrue(and_(True, True))
        self.assertFalse(and_(True, False))
        self.assertFalse(and_(False, True))
        self.assertFalse(and_(False, False))
        self.assertEqual(and_(1, 2), 2)
        self.assertEqual(and_(0, 2), 0)

    def test_or(self):
        self.assertTrue(or_(True, True))
        self.assertTrue(or_(True, False))
        self.assertTrue(or_(False, True))
        self.assertFalse(or_(False, False))
        self.assertEqual(or_(0, 2), 2)
        self.assertEqual(or_(1, 0), 1)

    def test_not(self):
        self.assertTrue(not_(False))
        self.assertFalse(not_(True))
        self.assertTrue(not_(0))
        self.assertFalse(not_(1))

    def test_truth(self):
        self.assertTrue(truth(1))
        self.assertTrue(truth(42))
        self.assertTrue(truth(3.14))
        self.assertTrue(truth("hello"))
        self.assertTrue(truth([1, 2]))
        self.assertTrue(truth({"a": 1}))
        self.assertTrue(truth(True))

        self.assertFalse(truth(0))
        self.assertFalse(truth(0.0))
        self.assertFalse(truth(""))
        self.assertFalse(truth([]))
        self.assertFalse(truth({}))
        self.assertFalse(truth(None))
        self.assertFalse(truth(False))

    # Bitwise operators
    def test_invert(self):
        self.assertEqual(invert(0), -1)
        self.assertEqual(invert(1), -2)
        self.assertEqual(invert(-1), 0)

    def test_invert_rejects_non_integer(self):
        with self.assertRaises(TypeError):
            invert(1.5)
        with self.assertRaises(TypeError):
            invert("1")
        with self.assertRaises(TypeError):
            invert(True)

    def test_lshift(self):
        self.assertEqual(lshift(1, 1), 2)
        self.assertEqual(lshift(3, 2), 12)
        self.assertEqual(lshift(1, 0), 1)

    def test_lshift_rejects_negative(self):
        with self.assertRaises(ValueError):
            lshift(1, -1)

    def test_lshift_rejects_non_integer(self):
        with self.assertRaises(TypeError):
            lshift(1.5, 1)
        with self.assertRaises(TypeError):
            lshift(1, "1")
        with self.assertRaises(TypeError):
            lshift(True, 1)

    def test_rshift(self):
        self.assertEqual(rshift(4, 1), 2)
        self.assertEqual(rshift(12, 2), 3)
        self.assertEqual(rshift(1, 0), 1)

    def test_rshift_rejects_negative(self):
        with self.assertRaises(ValueError):
            rshift(4, -1)

    def test_rshift_rejects_non_integer(self):
        with self.assertRaises(TypeError):
            rshift(4.5, 1)
        with self.assertRaises(TypeError):
            rshift(4, "1")
        with self.assertRaises(TypeError):
            rshift(True, 1)

    def test_xor(self):
        self.assertEqual(xor(1, 2), 3)
        self.assertEqual(xor(5, 3), 6)
        self.assertEqual(xor(0, 0), 0)

    def test_xor_rejects_non_integer(self):
        with self.assertRaises(TypeError):
            xor(1.5, 2)
        with self.assertRaises(TypeError):
            xor(1, "2")
        with self.assertRaises(TypeError):
            xor(True, 1)

    # Accessor functions
    def test_attrgetter_single(self):
        class Point:
            def __init__(self, x, y):
                self.x = x
                self.y = y
        getter = attrgetter("x")
        self.assertEqual(getter(Point(1, 2)), 1)
        self.assertEqual(getter(Point(5, 10)), 5)

    def test_attrgetter_multiple(self):
        class Point:
            def __init__(self, x, y):
                self.x = x
                self.y = y
        getter = attrgetter("x", "y")
        self.assertEqual(getter(Point(1, 2)), (1, 2))
        self.assertEqual(getter(Point(5, 10)), (5, 10))

    def test_attrgetter_rejects_non_string(self):
        with self.assertRaises(TypeError):
            attrgetter(123)
        with self.assertRaises(TypeError):
            attrgetter("x", 123)

    def test_itemgetter_single(self):
        getter = itemgetter(1)
        self.assertEqual(getter([10, 20, 30]), 20)
        getter = itemgetter("name")
        self.assertEqual(getter({"name": "Alice", "age": 30}), "Alice")

    def test_itemgetter_multiple(self):
        getter = itemgetter(1, 3)
        self.assertEqual(getter([10, 20, 30, 40]), (20, 40))
        getter = itemgetter("name", "age")
        self.assertEqual(getter({"name": "Alice", "age": 30}), ("Alice", 30))

    def test_methodcaller_no_args(self):
        caller = methodcaller("upper")
        self.assertEqual(caller("hello"), "HELLO")
        caller = methodcaller("lower")
        self.assertEqual(caller("WORLD"), "world")

    def test_methodcaller_with_args(self):
        caller = methodcaller("split", ",")
        self.assertEqual(caller("a,b,c"), ["a", "b", "c"])
        caller = methodcaller("join", ["a", "b", "c"])
        self.assertEqual(caller("-"), "a-b-c")

    def test_methodcaller_with_kwargs(self):
        class Greeter:
            def greet(self, name, greeting="Hello"):
                return f"{greeting}, {name}!"
        caller = methodcaller("greet", "Alice", greeting="Hi")
        self.assertEqual(caller(Greeter()), "Hi, Alice!")

    def test_methodcaller_rejects_non_string(self):
        with self.assertRaises(TypeError):
            methodcaller(123)


class TestMembership(unittest.TestCase):
    def test_contains_true(self):
        self.assertTrue(contains([1, 2, 3], 2))
        self.assertTrue(contains("banana", "a"))

    def test_contains_false(self):
        self.assertFalse(contains([1, 2, 3], 5))
        self.assertFalse(contains("banana", "z"))

    def test_contains_unsupported_container(self):
        with self.assertRaises(TypeError):
            contains(123, 2)

    def test_count_of(self):
        self.assertEqual(countOf([1, 2, 2, 3], 2), 2)
        self.assertEqual(countOf("banana", "a"), 3)
        self.assertEqual(countOf((1, 2, 3), 4), 0)

    def test_count_of_unsupported_container(self):
        with self.assertRaises(TypeError):
            countOf({1, 2, 3}, 2)

    def test_index_of(self):
        self.assertEqual(indexOf([1, 2, 3, 2], 2), 1)
        self.assertEqual(indexOf("banana", "a"), 1)
        self.assertEqual(indexOf((1, 2, 3), 3), 2)

    def test_index_of_not_found(self):
        with self.assertRaises(ValueError):
            indexOf([1, 2, 3], 5)

    def test_index_of_unsupported_container(self):
        with self.assertRaises(TypeError):
            indexOf({1, 2, 3}, 2)


    def test_concat(self):
        self.assertEqual(concat([1, 2], [3, 4]), [1, 2, 3, 4])
        self.assertEqual(concat("ab", "cd"), "abcd")

    def test_concat_unsupported(self):
        with self.assertRaises(TypeError):
            concat([1, 2], 3)

    def test_is(self):
        self.assertTrue(is_(None, None))
        x = [1, 2]
        self.assertTrue(is_(x, x))
        self.assertFalse(is_([1, 2], [1, 2]))

    def test_is_not(self):
        self.assertTrue(is_not(None, 0))
        x = [1, 2]
        self.assertFalse(is_not(x, x))

    def test_length_hint(self):
        self.assertEqual(length_hint([1, 2, 3]), 3)
        self.assertEqual(length_hint("abc"), 3)
        self.assertEqual(length_hint(object(), 5), 5)

    def test_getitem(self):
        self.assertEqual(getitem([10, 20, 30], 1), 20)
        self.assertEqual(getitem({"a": 1}, "a"), 1)

    def test_setitem(self):
        d = {"a": 1}
        setitem(d, "a", 2)
        self.assertEqual(d, {"a": 2})
        lst = [1, 2, 3]
        setitem(lst, 1, 9)
        self.assertEqual(lst, [1, 9, 3])

    def test_setitem_unsupported(self):
        with self.assertRaises(TypeError):
            setitem(5, 0, 1)

    def test_delitem(self):
        d = {"a": 1, "b": 2}
        delitem(d, "a")
        self.assertEqual(d, {"b": 2})
        lst = [1, 2, 3]
        delitem(lst, 1)
        self.assertEqual(lst, [1, 3])

    def test_delitem_unsupported(self):
        with self.assertRaises(TypeError):
            delitem(5, 0)

    def test_matmul(self):
        class M:
            def __init__(self, v):
                self.v = v

            def __matmul__(self, other):
                return M(self.v * other.v)

        self.assertEqual(matmul(M(3), M(4)).v, 12)

    def test_matmul_unsupported(self):
        with self.assertRaises(TypeError):
            matmul([1, 2], 3)

    def test_index(self):
        self.assertEqual(index(5), 5)
        self.assertEqual(index(True), 1)
        self.assertEqual(index(-3), -3)

    def test_index_invalid(self):
        with self.assertRaises(TypeError):
            index("x")
        with self.assertRaises(TypeError):
            index(1.5)

    def test_call(self):
        self.assertEqual(call(pow, 2, 3), 8)
        self.assertEqual(call(sorted, [3, 1, 2]), [1, 2, 3])
        self.assertEqual(call(dict, a=1, b=2), {"a": 1, "b": 2})

    def test_call_not_callable(self):
        with self.assertRaises(TypeError):
            call(5)


class TestInPlaceOperators(unittest.TestCase):
    def test_iadd(self):
        self.assertEqual(iadd(2, 3), 5)
        self.assertEqual(iadd(1.5, 2.5), 4.0)

    def test_iadd_rejects_nan_inf(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(ValueError):
                iadd(bad, 1)
            with self.assertRaises(ValueError):
                iadd(1, bad)

    def test_iadd_rejects_non_number(self):
        with self.assertRaises(TypeError):
            iadd("2", 3)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            iadd(2, True)
        with self.assertRaises(TypeError):
            iadd(None, 3)  # type: ignore[arg-type]

    def test_isub(self):
        self.assertEqual(isub(5, 2), 3)
        self.assertEqual(isub(4.5, 1.5), 3.0)

    def test_isub_rejects_nan_inf(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(ValueError):
                isub(bad, 1)
            with self.assertRaises(ValueError):
                isub(1, bad)

    def test_imul(self):
        self.assertEqual(imul(2, 3), 6)
        self.assertEqual(imul(1.5, 2), 3.0)

    def test_imul_rejects_nan_inf(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(ValueError):
                imul(bad, 1)
            with self.assertRaises(ValueError):
                imul(1, bad)

    def test_itruediv(self):
        self.assertEqual(itruediv(10, 2), 5.0)

    def test_itruediv_rejects_nan_inf(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(ValueError):
                itruediv(bad, 1)
            with self.assertRaises(ValueError):
                itruediv(1, bad)

    def test_itruediv_zero_division(self):
        with self.assertRaises(ZeroDivisionError):
            itruediv(1, 0)

    def test_ifloordiv(self):
        self.assertEqual(ifloordiv(10, 3), 3)
        self.assertEqual(ifloordiv(-10, 3), -4)

    def test_ifloordiv_rejects_nan_inf(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(ValueError):
                ifloordiv(bad, 3)
            with self.assertRaises(ValueError):
                ifloordiv(10, bad)

    def test_ifloordiv_zero_division(self):
        with self.assertRaises(ZeroDivisionError):
            ifloordiv(1, 0)

    def test_ipow(self):
        self.assertEqual(ipow(2, 3), 8)
        self.assertEqual(ipow(4, 0.5), 2.0)

    def test_ipow_rejects_nan_inf(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(ValueError):
                ipow(bad, 2)
            with self.assertRaises(ValueError):
                ipow(2, bad)

    def test_imod(self):
        self.assertEqual(imod(10, 3), 1)
        self.assertEqual(imod(-10, 3), 2)

    def test_imod_rejects_nan_inf(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(ValueError):
                imod(bad, 3)
            with self.assertRaises(ValueError):
                imod(10, bad)

    def test_imod_zero_division(self):
        with self.assertRaises(ZeroDivisionError):
            imod(1, 0)


class TestInPlaceBitwiseOperators(unittest.TestCase):
    def test_iand(self):
        self.assertEqual(iand(6, 3), 2)
        self.assertEqual(iand(0xFF, 0x0F), 15)

    def test_iand_rejects_non_integer(self):
        with self.assertRaises(TypeError):
            iand(1.5, 2)
        with self.assertRaises(TypeError):
            iand(1, "2")
        with self.assertRaises(TypeError):
            iand(True, 1)

    def test_ior(self):
        self.assertEqual(ior(6, 3), 7)
        self.assertEqual(ior(0xF0, 0x0F), 255)

    def test_ior_rejects_non_integer(self):
        with self.assertRaises(TypeError):
            ior(1.5, 2)
        with self.assertRaises(TypeError):
            ior(1, "2")
        with self.assertRaises(TypeError):
            ior(True, 1)

    def test_ixor(self):
        self.assertEqual(ixor(6, 3), 5)
        self.assertEqual(ixor(0xFF, 0x0F), 240)

    def test_ixor_rejects_non_integer(self):
        with self.assertRaises(TypeError):
            ixor(1.5, 2)
        with self.assertRaises(TypeError):
            ixor(1, "2")
        with self.assertRaises(TypeError):
            ixor(True, 1)

    def test_ilshift(self):
        self.assertEqual(ilshift(1, 1), 2)
        self.assertEqual(ilshift(3, 2), 12)
        self.assertEqual(ilshift(1, 0), 1)

    def test_ilshift_rejects_negative(self):
        with self.assertRaises(ValueError):
            ilshift(1, -1)

    def test_ilshift_rejects_non_integer(self):
        with self.assertRaises(TypeError):
            ilshift(1.5, 1)
        with self.assertRaises(TypeError):
            ilshift(1, "1")
        with self.assertRaises(TypeError):
            ilshift(True, 1)

    def test_irshift(self):
        self.assertEqual(irshift(4, 1), 2)
        self.assertEqual(irshift(12, 2), 3)
        self.assertEqual(irshift(1, 0), 1)

    def test_irshift_rejects_negative(self):
        with self.assertRaises(ValueError):
            irshift(4, -1)

    def test_irshift_rejects_non_integer(self):
        with self.assertRaises(TypeError):
            irshift(4.5, 1)
        with self.assertRaises(TypeError):
            irshift(4, "1")
        with self.assertRaises(TypeError):
            irshift(True, 1)

    def test_imatmul(self):
        class M:
            def __init__(self, v):
                self.v = v

            def __imatmul__(self, other):
                return M(self.v * other.v)

        self.assertEqual(imatmul(M(3), M(4)).v, 12)

    def test_imatmul_unsupported(self):
        with self.assertRaises(TypeError):
            imatmul([1, 2], 3)

    def test_iconcat(self):
        self.assertEqual(iconcat([1, 2], [3, 4]), [1, 2, 3, 4])
        self.assertEqual(iconcat("ab", "cd"), "abcd")

    def test_iconcat_unsupported(self):
        with self.assertRaises(TypeError):
            iconcat([1, 2], 3)


if __name__ == "__main__":
    unittest.main()
