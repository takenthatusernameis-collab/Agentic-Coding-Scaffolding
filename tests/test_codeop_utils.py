import unittest

from codeop_utils import CommandCompiler, compile_command, is_incomplete


class TestCodeopUtils(unittest.TestCase):
    def test_compile_command_complete(self):
        code = compile_command("1 + 2")
        self.assertIsNotNone(code)

    def test_compile_command_incomplete(self):
        code = compile_command("def f():")
        self.assertIsNone(code)

    def test_compile_command_syntax_error(self):
        with self.assertRaises(SyntaxError):
            compile_command("def f()")

    def test_command_compiler(self):
        cc = CommandCompiler()
        code = cc("x = 1")
        self.assertIsNotNone(code)

    def test_compile_command_type_error_source(self):
        with self.assertRaises(TypeError):
            compile_command(123)

    def test_compile_command_type_error_filename(self):
        with self.assertRaises(TypeError):
            compile_command("1 + 2", filename=5)

    def test_compile_command_value_error_symbol(self):
        with self.assertRaises(ValueError):
            compile_command("1 + 2", symbol="bad")

    def test_is_incomplete_type_error(self):
        with self.assertRaises(TypeError):
            is_incomplete(123)


if __name__ == "__main__":
    unittest.main()
