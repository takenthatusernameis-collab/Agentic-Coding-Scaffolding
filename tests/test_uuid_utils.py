"""Unit tests for uuid_utils module."""

import unittest
from uuid import NAMESPACE_DNS, NAMESPACE_URL, UUID

from uuid_utils import (
    generate_uuid,
    generate_uuid1,
    generate_uuid3,
    generate_uuid4,
    generate_uuid5,
    get_time,
    get_version,
    getnode,
    is_valid_uuid,
    parse_uuid,
)


class TestGenerateUUID(unittest.TestCase):
    def test_generate_uuid_default(self):
        result = generate_uuid()
        self.assertTrue(is_valid_uuid(result))
        self.assertEqual(len(result), 36)

    def test_generate_uuid4(self):
        result = generate_uuid(version=4)
        self.assertTrue(is_valid_uuid(result, version=4))

    def test_generate_uuid1(self):
        result = generate_uuid(version=1)
        self.assertTrue(is_valid_uuid(result, version=1))

    def test_generate_uuid_invalid_version(self):
        with self.assertRaises(ValueError):
            generate_uuid(version=2)

    def test_generate_uuid_rejects_bool_version(self):
        with self.assertRaises(ValueError):
            generate_uuid(version=True)
        with self.assertRaises(ValueError):
            generate_uuid(version=False)

    def test_is_valid_uuid_rejects_bool_version(self):
        with self.assertRaises(TypeError):
            is_valid_uuid("f47ac10b-58cc-4372-a567-0e02b2c3d479", version=True)
        with self.assertRaises(TypeError):
            is_valid_uuid("f47ac10b-58cc-4372-a567-0e02b2c3d479", version=False)


class TestGenerateUUID4(unittest.TestCase):
    def test_generate_uuid4_returns_valid(self):
        result = generate_uuid4()
        self.assertTrue(is_valid_uuid(result))
        self.assertEqual(UUID(result).version, 4)


class TestGenerateUUID1(unittest.TestCase):
    def test_generate_uuid1_returns_valid(self):
        result = generate_uuid1()
        self.assertTrue(is_valid_uuid(result))
        self.assertEqual(UUID(result).version, 1)


class TestIsValidUUID(unittest.TestCase):
    def test_valid_uuid4(self):
        self.assertTrue(is_valid_uuid("f47ac10b-58cc-4372-a567-0e02b2c3d479"))

    def test_valid_uuid4_with_version(self):
        self.assertTrue(is_valid_uuid("f47ac10b-58cc-4372-a567-0e02b2c3d479", version=4))

    def test_invalid_uuid4_version_mismatch(self):
        # This is a UUID4 format-wise
        self.assertFalse(is_valid_uuid("f47ac10b-58cc-4372-a567-0e02b2c3d479", version=1))

    def test_invalid_uuid_string(self):
        self.assertFalse(is_valid_uuid("not-a-uuid"))
        self.assertFalse(is_valid_uuid(""))
        self.assertFalse(is_valid_uuid("12345"))
        self.assertFalse(is_valid_uuid(None))  # type: ignore

    def test_invalid_uuid_types(self):
        self.assertFalse(is_valid_uuid(123))  # type: ignore
        self.assertFalse(is_valid_uuid([]))  # type: ignore


class TestGenerateUUID3(unittest.TestCase):
    def test_returns_valid_v3(self):
        result = generate_uuid3(NAMESPACE_DNS, "example.com")
        self.assertTrue(is_valid_uuid(result, version=3))
        self.assertEqual(UUID(result).version, 3)

    def test_deterministic(self):
        self.assertEqual(
            generate_uuid3(NAMESPACE_DNS, "example.com"),
            generate_uuid3(NAMESPACE_DNS, "example.com"),
        )

    def test_name_matters(self):
        self.assertNotEqual(
            generate_uuid3(NAMESPACE_DNS, "a.example"),
            generate_uuid3(NAMESPACE_DNS, "b.example"),
        )

    def test_namespace_matters(self):
        self.assertNotEqual(
            generate_uuid3(NAMESPACE_DNS, "example.com"),
            generate_uuid3(NAMESPACE_URL, "example.com"),
        )

    def test_accepts_string_namespace(self):
        self.assertEqual(
            generate_uuid3(str(NAMESPACE_DNS), "example.com"),
            generate_uuid3(NAMESPACE_DNS, "example.com"),
        )

    def test_rejects_non_str_name(self):
        with self.assertRaises(TypeError):
            generate_uuid3(NAMESPACE_DNS, 123)  # type: ignore[arg-type]

    def test_rejects_bad_namespace_type(self):
        with self.assertRaises(TypeError):
            generate_uuid3(123, "example.com")  # type: ignore[arg-type]

    def test_rejects_invalid_namespace_string(self):
        with self.assertRaises(ValueError):
            generate_uuid3("not-a-uuid", "example.com")


class TestGenerateUUID5(unittest.TestCase):
    def test_returns_valid_v5(self):
        result = generate_uuid5(NAMESPACE_DNS, "example.com")
        self.assertTrue(is_valid_uuid(result, version=5))
        self.assertEqual(UUID(result).version, 5)

    def test_deterministic(self):
        self.assertEqual(
            generate_uuid5(NAMESPACE_URL, "https://example.com"),
            generate_uuid5(NAMESPACE_URL, "https://example.com"),
        )

    def test_differs_from_v3(self):
        self.assertNotEqual(
            generate_uuid5(NAMESPACE_DNS, "example.com"),
            generate_uuid3(NAMESPACE_DNS, "example.com"),
        )

    def test_accepts_string_namespace(self):
        self.assertEqual(
            generate_uuid5(str(NAMESPACE_DNS), "example.com"),
            generate_uuid5(NAMESPACE_DNS, "example.com"),
        )

    def test_rejects_non_str_name(self):
        with self.assertRaises(TypeError):
            generate_uuid5(NAMESPACE_DNS, None)  # type: ignore[arg-type]

    def test_rejects_bad_namespace_type(self):
        with self.assertRaises(TypeError):
            generate_uuid5(1.5, "example.com")  # type: ignore[arg-type]

    def test_rejects_invalid_namespace_string(self):
        with self.assertRaises(ValueError):
            generate_uuid5("12345", "example.com")


class TestParseUUID(unittest.TestCase):
    def test_parse_valid_uuid(self):
        uuid_str = "f47ac10b-58cc-4372-a567-0e02b2c3d479"
        result = parse_uuid(uuid_str)
        self.assertIsInstance(result, UUID)
        self.assertEqual(str(result), uuid_str)

    def test_parse_invalid_uuid(self):
        with self.assertRaises(ValueError):
            parse_uuid("not-a-uuid")


class TestGetnode(unittest.TestCase):
    def test_getnode_returns_int(self):
        result = getnode()
        self.assertIsInstance(result, int)
        self.assertGreaterEqual(result, 0)

    def test_getnode_consistent(self):
        # Multiple calls should return the same value
        self.assertEqual(getnode(), getnode())


class TestGetTime(unittest.TestCase):
    def test_get_time_valid_uuid1(self):
        # Use a known UUID1 string
        uuid1_str = "f47ac10b-58cc-11d4-a567-0e02b2c3d479"
        result = get_time(uuid1_str)
        self.assertIsInstance(result, int)
        self.assertGreater(result, 0)

    def test_get_time_rejects_non_string(self):
        with self.assertRaises(TypeError):
            get_time(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            get_time(None)  # type: ignore[arg-type]

    def test_get_time_rejects_invalid_uuid(self):
        with self.assertRaises(ValueError):
            get_time("not-a-uuid")


    def test_get_version_valid_uuid4(self):
        self.assertEqual(get_version("f47ac10b-58cc-4372-a567-0e02b2c3d479"), 4)

    def test_get_version_generated(self):
        self.assertEqual(get_version(generate_uuid1()), 1)

    def test_get_version_rejects_non_string(self):
        with self.assertRaises(TypeError):
            get_version(123)  # type: ignore[arg-type]

    def test_get_version_rejects_invalid_uuid(self):
        with self.assertRaises(ValueError):
            get_version("not-a-uuid")


if __name__ == "__main__":
    unittest.main()
