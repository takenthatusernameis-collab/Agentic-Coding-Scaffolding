"""Tests for mock_utils."""

import unittest

from mock_utils import (
    ANY,
    DEFAULT,
    AsyncMock,
    MagicMock,
    Mock,
    NonCallableMock,
    PropertyMock,
    assert_called_once_with,
    call,
    call_count,
    create_autospec,
    is_mock,
    make_mock,
    mock_open,
    patch,
    reset_mocks,
    seal,
    sentinel,
)


class TestReexports(unittest.TestCase):
    def test_reexports_are_the_stdlib_objects(self) -> None:
        import unittest.mock as stdlib_mock

        self.assertIs(Mock, stdlib_mock.Mock)
        self.assertIs(MagicMock, stdlib_mock.MagicMock)
        self.assertIs(AsyncMock, stdlib_mock.AsyncMock)
        self.assertIs(NonCallableMock, stdlib_mock.NonCallableMock)
        self.assertIs(PropertyMock, stdlib_mock.PropertyMock)
        self.assertIs(ANY, stdlib_mock.ANY)
        self.assertIs(DEFAULT, stdlib_mock.DEFAULT)
        self.assertIs(call, stdlib_mock.call)
        self.assertIs(create_autospec, stdlib_mock.create_autospec)
        self.assertIs(mock_open, stdlib_mock.mock_open)
        self.assertIs(patch, stdlib_mock.patch)
        self.assertIs(seal, stdlib_mock.seal)
        self.assertIs(sentinel, stdlib_mock.sentinel)


class TestIsMock(unittest.TestCase):
    def test_true_for_mocks(self) -> None:
        self.assertTrue(is_mock(Mock()))
        self.assertTrue(is_mock(MagicMock()))
        self.assertTrue(is_mock(AsyncMock()))
        self.assertTrue(is_mock(NonCallableMock()))

    def test_false_for_plain_objects(self) -> None:
        self.assertFalse(is_mock(object()))
        self.assertFalse(is_mock(42))
        self.assertFalse(is_mock(None))
        self.assertFalse(is_mock(lambda: None))


class TestMakeMock(unittest.TestCase):
    def test_plain_mock(self) -> None:
        m = make_mock()
        self.assertIsInstance(m, Mock)
        self.assertEqual(m(), m.return_value)

    def test_return_value(self) -> None:
        m = make_mock(return_value=7)
        self.assertEqual(m(1, 2, k=3), 7)
        self.assertEqual(m.call_count, 1)

    def test_side_effect_list(self) -> None:
        m = make_mock(side_effect=[1, 2, 3])
        self.assertEqual([m(), m(), m()], [1, 2, 3])

    def test_name(self) -> None:
        m = make_mock("greeter")
        self.assertEqual(m._mock_name, "greeter")

    def test_spec(self) -> None:
        class Widget:
            def spin(self) -> int:
                return 1

        m = make_mock(spec=Widget)
        with self.assertRaises(AttributeError):
            m.no_such_attribute  # type: ignore[attr-defined]

    def test_name_type_error(self) -> None:
        with self.assertRaises(TypeError):
            make_mock(123)  # type: ignore[arg-type]

    def test_return_value_none_is_respected(self) -> None:
        m = make_mock(return_value=None)
        self.assertIsNone(m())


class TestAssertCalledOnceWith(unittest.TestCase):
    def test_matching_call(self) -> None:
        m = make_mock()
        m(1, 2)
        assert_called_once_with(m, 1, 2)

    def test_wrong_args_raise(self) -> None:
        m = make_mock()
        m(1, 2)
        with self.assertRaises(AssertionError):
            assert_called_once_with(m, 1, 3)

    def test_multiple_calls_raise(self) -> None:
        m = make_mock()
        m(1)
        m(1)
        with self.assertRaises(AssertionError):
            assert_called_once_with(m, 1)

    def test_non_mock_type_error(self) -> None:
        with self.assertRaises(TypeError):
            assert_called_once_with(object(), 1)


class TestCallCount(unittest.TestCase):
    def test_counts(self) -> None:
        m = make_mock()
        self.assertEqual(call_count(m), 0)
        m()
        m()
        self.assertEqual(call_count(m), 2)

    def test_non_mock_type_error(self) -> None:
        with self.assertRaises(TypeError):
            call_count(42)


class TestResetMocks(unittest.TestCase):
    def test_resets_all(self) -> None:
        m = make_mock()
        n = make_mock()
        m()
        n()
        reset_mocks(m, n)
        self.assertEqual(call_count(m), 0)
        self.assertEqual(call_count(n), 0)

    def test_non_mock_type_error(self) -> None:
        with self.assertRaises(TypeError):
            reset_mocks(Mock(), object())


if __name__ == "__main__":
    unittest.main()
