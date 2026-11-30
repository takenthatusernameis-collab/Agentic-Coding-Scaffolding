"""Tests for email_parser_utils."""

import unittest

from email_parser_utils import parse_email, parse_email_bytes


class TestParseEmail(unittest.TestCase):
    def test_parse_string(self):
        msg = parse_email("Subject: hi\n\nbody")
        self.assertEqual(msg.get("Subject"), "hi")
        self.assertEqual(msg.get_payload(), "body")

    def test_type_error(self):
        with self.assertRaises(TypeError):
            parse_email(123)

    def test_parse_bytes(self):
        msg = parse_email_bytes(b"Subject: hi\n\nbody")
        self.assertEqual(msg.get("Subject"), "hi")

    def test_bytes_type_error(self):
        with self.assertRaises(TypeError):
            parse_email_bytes("x")


if __name__ == "__main__":
    unittest.main()
