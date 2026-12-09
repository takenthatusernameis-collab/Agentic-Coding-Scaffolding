import unittest
from unittest import mock

import code_utils


class TestCodeUtils(unittest.TestCase):
    def test_compile_command(self):
        self.assertIsNotNone(code_utils.compile_command("x = 1"))

    def test_compile_command_invalid(self):
        self.assertIsNone(code_utils.compile_command("def foo("))

    def test_compile_command_type_error(self):
        with self.assertRaises(TypeError):
            code_utils.compile_command(123)

    def test_console_class(self):
        self.assertTrue(callable(code_utils.console_class()))

    def test_interpreter_class(self):
        self.assertTrue(callable(code_utils.interpreter_class()))

    def test_interact(self):
        with mock.patch("code.interact", return_value="ok") as mocked:
            result = code_utils.interact(banner="hi", local={"x": 1})
        self.assertEqual(result, "ok")
        mocked.assert_called_once_with(
            banner="hi", readfunc=None, local={"x": 1}, exitmsg=None
        )

    def test_is_complete(self):
        self.assertTrue(code_utils.is_complete("x = 1"))

    def test_is_complete_incomplete(self):
        self.assertFalse(code_utils.is_complete("def foo("))

    def test_is_complete_invalid(self):
        self.assertFalse(code_utils.is_complete("def foo(:"))

    def test_is_complete_type_error(self):
        with self.assertRaises(TypeError):
            code_utils.is_complete(123)


class TestRunSource(unittest.TestCase):
    def test_captures_printed_output(self):
        output, more = code_utils.run_source("print(42)")
        self.assertEqual(output, "42\n")
        self.assertFalse(more)

    def test_returns_empty_output_when_nothing_printed(self):
        output, more = code_utils.run_source("x = 1")
        self.assertEqual(output, "")
        self.assertFalse(more)

    def test_writes_to_provided_namespace(self):
        ns = {}
        output, more = code_utils.run_source("total = 2 + 2", ns)
        self.assertEqual(output, "")
        self.assertFalse(more)
        self.assertEqual(ns["total"], 4)

    def test_reports_incomplete_source(self):
        output, more = code_utils.run_source("def foo(")
        self.assertEqual(output, "")
        self.assertTrue(more)

    def test_type_error_for_non_str_source(self):
        with self.assertRaises(TypeError):
            code_utils.run_source(123)  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()
