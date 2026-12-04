"""Unit tests for base64_utils module."""

import unittest

from base64_utils import (
    base32_decode,
    base32_encode,
    base32hex_decode,
    base32hex_encode,
    base64_decode,
    base64_decode_bytes,
    base64_encode,
    base64_encode_bytes,
    base85_decode,
    base85_encode,
    hex_decode,
    hex_encode,
    is_valid_base32,
    is_valid_base64,
    is_valid_base85,
    is_valid_hex,
)


class TestBase64Encode(unittest.TestCase):
    def test_base64_encode_string(self):
        self.assertEqual(base64_encode("hello"), "aGVsbG8=")

    def test_base64_encode_bytes(self):
        self.assertEqual(base64_encode(b"hello"), "aGVsbG8=")

    def test_base64_encode_empty(self):
        self.assertEqual(base64_encode(""), "")

    def test_base64_encode_urlsafe(self):
        self.assertEqual(base64_encode("hello", urlsafe=True), "aGVsbG8=")

    def test_base64_encode_type_error(self):
        with self.assertRaises(TypeError):
            base64_encode(123)  # type: ignore[arg-type]


class TestBase64Decode(unittest.TestCase):
    def test_base64_decode_basic(self):
        self.assertEqual(base64_decode("aGVsbG8="), "hello")

    def test_base64_decode_roundtrip(self):
        self.assertEqual(base64_decode(base64_encode("hello")), "hello")

    def test_base64_decode_invalid(self):
        with self.assertRaises(ValueError):
            base64_decode("not valid base64!!!")

    def test_base64_decode_type_error(self):
        with self.assertRaises(TypeError):
            base64_decode(123)  # type: ignore[arg-type]


class TestBase64EncodeBytes(unittest.TestCase):
    def test_base64_encode_bytes_basic(self):
        self.assertEqual(base64_encode_bytes("hello"), b"aGVsbG8=")

    def test_base64_encode_bytes_type_error(self):
        with self.assertRaises(TypeError):
            base64_encode_bytes(123)  # type: ignore[arg-type]


class TestBase64DecodeBytes(unittest.TestCase):
    def test_base64_decode_bytes_basic(self):
        self.assertEqual(base64_decode_bytes("aGVsbG8="), b"hello")

    def test_base64_decode_bytes_roundtrip(self):
        self.assertEqual(base64_decode_bytes(base64_encode("hello")), b"hello")

    def test_base64_decode_bytes_invalid(self):
        with self.assertRaises(ValueError):
            base64_decode_bytes("not valid base64!!!")

    def test_base64_decode_bytes_type_error(self):
        with self.assertRaises(TypeError):
            base64_decode_bytes(123)  # type: ignore[arg-type]


class TestBase32Encode(unittest.TestCase):
    def test_base32_encode_string(self):
        self.assertEqual(base32_encode("hello"), "NBSWY3DP")

    def test_base32_encode_bytes(self):
        self.assertEqual(base32_encode(b"hello"), "NBSWY3DP")

    def test_base32_encode_empty(self):
        self.assertEqual(base32_encode(""), "")

    def test_base32_encode_type_error(self):
        with self.assertRaises(TypeError):
            base32_encode(123)  # type: ignore[arg-type]


class TestBase32Decode(unittest.TestCase):
    def test_base32_decode_basic(self):
        self.assertEqual(base32_decode("NBSWY3DP"), "hello")

    def test_base32_decode_roundtrip(self):
        self.assertEqual(base32_decode(base32_encode("hello")), "hello")

    def test_base32_decode_invalid(self):
        with self.assertRaises(ValueError):
            base32_decode("not valid base32!!!")

    def test_base32_decode_type_error(self):
        with self.assertRaises(TypeError):
            base32_decode(123)  # type: ignore[arg-type]


class TestBase32HexEncode(unittest.TestCase):
    def test_base32hex_encode_string(self):
        self.assertEqual(base32hex_encode("hello"), "D1IMOR3F")

    def test_base32hex_encode_bytes(self):
        self.assertEqual(base32hex_encode(b"hello"), "D1IMOR3F")

    def test_base32hex_encode_empty(self):
        self.assertEqual(base32hex_encode(""), "")

    def test_base32hex_encode_type_error(self):
        with self.assertRaises(TypeError):
            base32hex_encode(123)  # type: ignore[arg-type]


class TestBase32HexDecode(unittest.TestCase):
    def test_base32hex_decode_basic(self):
        self.assertEqual(base32hex_decode("D1IMOR3F"), "hello")

    def test_base32hex_decode_roundtrip(self):
        self.assertEqual(base32hex_decode(base32hex_encode("hello")), "hello")

    def test_base32hex_decode_invalid(self):
        with self.assertRaises(ValueError):
            base32hex_decode("not valid base32hex!!!")

    def test_base32hex_decode_type_error(self):
        with self.assertRaises(TypeError):
            base32hex_decode(123)  # type: ignore[arg-type]


class TestBase85Encode(unittest.TestCase):
    def test_base85_encode_string(self):
        self.assertEqual(base85_encode("hello"), "Xk~0{Zv")

    def test_base85_encode_bytes(self):
        self.assertEqual(base85_encode(b"hello"), "Xk~0{Zv")

    def test_base85_encode_empty(self):
        self.assertEqual(base85_encode(""), "")

    def test_base85_encode_type_error(self):
        with self.assertRaises(TypeError):
            base85_encode(123)  # type: ignore[arg-type]


class TestBase85Decode(unittest.TestCase):
    def test_base85_decode_basic(self):
        self.assertEqual(base85_decode("Xk~0{Zv"), "hello")

    def test_base85_decode_bytes_input(self):
        self.assertEqual(base85_decode(b"Xk~0{Zv"), "hello")

    def test_base85_decode_roundtrip(self):
        self.assertEqual(base85_decode(base85_encode("hello")), "hello")

    def test_base85_decode_type_error(self):
        with self.assertRaises(TypeError):
            base85_decode(123)  # type: ignore[arg-type]


class TestIsValidBase32(unittest.TestCase):
    def test_is_valid_base32_true(self):
        self.assertTrue(is_valid_base32("NBSWY3DP"))

    def test_is_valid_base32_false(self):
        self.assertFalse(is_valid_base32("not valid base32!!!"))

    def test_is_valid_base32_type_error_returns_false(self):
        self.assertFalse(is_valid_base32(123))  # type: ignore[arg-type]

    def test_is_valid_base32_rejects_non_alphabet(self):
        self.assertFalse(is_valid_base32("!!!!"))


class TestIsValidBase85(unittest.TestCase):
    def test_is_valid_base85_true(self):
        self.assertTrue(is_valid_base85("Xk~0{Zv"))

    def test_is_valid_base85_false(self):
        self.assertFalse(is_valid_base85("not valid base85!!!"))

    def test_is_valid_base85_type_error_returns_false(self):
        self.assertFalse(is_valid_base85(123))  # type: ignore[arg-type]


class TestHexEncode(unittest.TestCase):
    def test_hex_encode_string(self):
        self.assertEqual(hex_encode("hello"), "68656c6c6f")

    def test_hex_encode_bytes(self):
        self.assertEqual(hex_encode(b"hello"), "68656c6c6f")

    def test_hex_encode_empty(self):
        self.assertEqual(hex_encode(""), "")

    def test_hex_encode_type_error(self):
        with self.assertRaises(TypeError):
            hex_encode(123)  # type: ignore[arg-type]


class TestHexDecode(unittest.TestCase):
    def test_hex_decode_basic(self):
        self.assertEqual(hex_decode("68656c6c6f"), "hello")

    def test_hex_decode_roundtrip(self):
        self.assertEqual(hex_decode(hex_encode("hello")), "hello")

    def test_hex_decode_invalid(self):
        with self.assertRaises(ValueError):
            hex_decode("zzzz")

    def test_hex_decode_type_error(self):
        with self.assertRaises(TypeError):
            hex_decode(123)  # type: ignore[arg-type]


class TestIsValidBase64(unittest.TestCase):
    def test_is_valid_base64_true(self):
        self.assertTrue(is_valid_base64("aGVsbG8="))

    def test_is_valid_base64_false(self):
        self.assertFalse(is_valid_base64("not valid base64!!!"))

    def test_is_valid_base64_type_error_returns_false(self):
        self.assertFalse(is_valid_base64(123))  # type: ignore[arg-type]

    def test_is_valid_base64_rejects_non_alphabet(self):
        self.assertFalse(is_valid_base64("!!!!"))
        self.assertFalse(is_valid_base64("aGVsbG8=!!!!"))

    def test_is_valid_base64_rejects_data_after_padding(self):
        self.assertFalse(is_valid_base64("aGVsbG8=extra"))

    def test_is_valid_base64_rejects_excess_padding(self):
        self.assertFalse(is_valid_base64("aGVsbG8===="))

    def test_is_valid_base64_rejects_whitespace(self):
        self.assertFalse(is_valid_base64("aGVsbG8=\n"))
        self.assertFalse(is_valid_base64("aGVsbG8= "))

    def test_is_valid_base64_urlsafe_alphabet(self):
        self.assertTrue(is_valid_base64("-_8=", urlsafe=True))
        self.assertFalse(is_valid_base64("-_8=", urlsafe=False))


class TestIsValidHex(unittest.TestCase):
    def test_is_valid_hex_true(self):
        self.assertTrue(is_valid_hex("68656c6c6f"))

    def test_is_valid_hex_false(self):
        self.assertFalse(is_valid_hex("zzzz"))

    def test_is_valid_hex_type_error_returns_false(self):
        self.assertFalse(is_valid_hex(123))  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()
