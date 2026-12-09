import unittest

from shlex_utils import Shlex, join, quote, split


class TestShlexUtils(unittest.TestCase):
    def test_split(self):
        self.assertEqual(split("foo bar 'baz qux'"), ["foo", "bar", "baz qux"])

    def test_split_type_error(self):
        with self.assertRaises(TypeError):
            split(123)

    def test_quote(self):
        self.assertEqual(quote("foo bar"), "'foo bar'")

    def test_quote_type_error(self):
        with self.assertRaises(TypeError):
            quote(1)

    def test_join_type_error(self):
        with self.assertRaises(TypeError):
            join("not a list")

    def test_join_item_type_error(self):
        with self.assertRaises(TypeError):
            join(["foo", 1])


class TestShlexClass(unittest.TestCase):
    def test_shlex_is_class(self):
        self.assertTrue(callable(Shlex))
        lexer = Shlex("echo hello")
        self.assertEqual(lexer.get_token(), "echo")
