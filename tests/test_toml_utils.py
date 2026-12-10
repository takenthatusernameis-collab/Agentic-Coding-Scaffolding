"""Tests for toml_utils module."""

import math
import os
import tempfile
import tomllib
import unittest
from datetime import date, datetime, time, timezone

from toml_utils import (
    dumps_toml,
    get_toml_value,
    is_valid_toml_data,
    merge_toml_configs,
    set_toml_value,
    update_toml_file,
    write_toml,
)


def _round_trip(data):
    """Serialize *data* with dumps_toml and parse it back with tomllib."""
    return tomllib.loads(dumps_toml(data))


def _remove_if_exists(path: str) -> None:
    if os.path.exists(path):
        os.unlink(path)


class TestDumpsToml(unittest.TestCase):
    def test_scalars(self) -> None:
        text = dumps_toml({"title": "example", "count": 2, "enabled": True, "ratio": 1.5})
        self.assertEqual(
            text, 'title = "example"\ncount = 2\nenabled = true\nratio = 1.5\n'
        )
        self.assertEqual(
            _round_trip({"title": "example", "count": 2, "enabled": True, "ratio": 1.5}),
            {"title": "example", "count": 2, "enabled": True, "ratio": 1.5},
        )

    def test_scalars_precede_subtables(self) -> None:
        """Plain pairs must be emitted before any table header captures them."""
        data = {"server": {"host": "localhost"}, "title": "example"}
        text = dumps_toml(data)
        self.assertLess(text.index("title"), text.index("[server]"))
        self.assertEqual(_round_trip(data), data)

    def test_nested_tables(self) -> None:
        data = {"a": {"b": {"c": 1}}}
        self.assertEqual(dumps_toml(data), "[a]\n\n[a.b]\nc = 1\n")
        self.assertEqual(_round_trip(data), data)

    def test_array_of_tables(self) -> None:
        data = {"products": [{"name": "Hammer"}, {"name": "Nail", "sku": 738594937}]}
        text = dumps_toml(data)
        self.assertIn("[[products]]", text)
        self.assertEqual(_round_trip(data), data)

    def test_array_of_tables_with_subtables(self) -> None:
        data = {
            "products": [
                {"name": "a", "meta": {"x": 1}},
                {"name": "b", "meta": {"x": 2}},
            ]
        }
        self.assertEqual(_round_trip(data), data)

    def test_deeply_nested_array_of_tables(self) -> None:
        data = {"a": [{"b": [{"c": {"d": 1}}]}, {"b": [{"c": {"d": 2}}]}]}
        self.assertEqual(_round_trip(data), data)

    def test_inline_arrays(self) -> None:
        data = {"tags": ["a", "b"], "ports": [8000, 8001], "empty": []}
        self.assertEqual(_round_trip(data), data)
        self.assertIn("empty = []", dumps_toml(data))

    def test_mixed_array_with_inline_table(self) -> None:
        data = {"mixed": [1, "two", True, {"k": 1}]}
        self.assertEqual(_round_trip(data), data)

    def test_tuple_is_serialized_as_array(self) -> None:
        self.assertEqual(_round_trip({"pair": (1, 2)}), {"pair": [1, 2]})

    def test_string_escaping(self) -> None:
        data = {"s": 'quote " and newline\nand ünïcode'}
        self.assertEqual(_round_trip(data), data)

    def test_quoted_keys(self) -> None:
        """Keys that are not bare keys are quoted and round-trip as one key."""
        data = {"a b": 1, "a.b": 2, "": 3}
        self.assertEqual(_round_trip(data), data)

    def test_empty_dict(self) -> None:
        self.assertEqual(dumps_toml({}), "")
        self.assertEqual(_round_trip({}), {})

    def test_nested_empty_dict(self) -> None:
        data = {"empty": {}, "a": 1}
        self.assertEqual(_round_trip(data), data)

    def test_datetime_values(self) -> None:
        data = {
            "when": datetime(2024, 1, 2, 3, 4, 5, tzinfo=timezone.utc),
            "day": date(2024, 1, 2),
            "clock": time(3, 4, 5),
        }
        self.assertEqual(_round_trip(data), data)

    def test_float_special_values(self) -> None:
        parsed = _round_trip({"pos": math.inf, "neg": -math.inf, "nan": math.nan})
        self.assertEqual(parsed["pos"], math.inf)
        self.assertEqual(parsed["neg"], -math.inf)
        self.assertTrue(math.isnan(parsed["nan"]))

    def test_rejects_non_dict(self) -> None:
        for bad in ([1, 2], "a = 1", None, 42):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    dumps_toml(bad)  # type: ignore[arg-type]

    def test_rejects_non_string_key(self) -> None:
        with self.assertRaises(TypeError):
            dumps_toml({1: "x"})
        with self.assertRaises(TypeError):
            dumps_toml({"a": {2: "x"}})
        with self.assertRaises(TypeError):
            dumps_toml({"a": [{3: "x"}]})

    def test_rejects_unsupported_value(self) -> None:
        with self.assertRaises(TypeError):
            dumps_toml({"a": object()})
        with self.assertRaises(TypeError):
            dumps_toml({"a": {"b": {1, 2}}})
        with self.assertRaises(TypeError):
            dumps_toml({"a": [b"bytes"]})


class TestWriteToml(unittest.TestCase):
    def _temp_path(self) -> str:
        fd, path = tempfile.mkstemp(suffix=".toml")
        os.close(fd)
        self.addCleanup(_remove_if_exists, path)
        return path

    def test_write_and_read_back(self) -> None:
        path = self._temp_path()
        data = {"title": "example", "server": {"port": 8080}}
        write_toml(path, data)
        with open(path, "rb") as handle:
            self.assertEqual(tomllib.load(handle), data)

    def test_rejects_non_string_path(self) -> None:
        with self.assertRaises(TypeError):
            write_toml(123, {"a": 1})  # type: ignore[arg-type]

    def test_rejects_non_dict_data(self) -> None:
        with self.assertRaises(TypeError):
            write_toml(self._temp_path(), [1, 2])  # type: ignore[arg-type]

    def test_invalid_data_leaves_existing_file_untouched(self) -> None:
        """Serialization happens before opening, so failures never truncate."""
        path = self._temp_path()
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("sentinel = 1\n")
        with self.assertRaises(TypeError):
            write_toml(path, {"a": object()})
        with open(path, encoding="utf-8") as handle:
            self.assertEqual(handle.read(), "sentinel = 1\n")

    def test_missing_parent_directory_raises(self) -> None:
        with self.assertRaises(OSError):
            write_toml("/nonexistent-dir-xyz/config.toml", {"a": 1})


class TestGetTomlValue(unittest.TestCase):
    def test_nested_hit(self) -> None:
        data = {"server": {"host": "localhost", "port": 8080}}
        self.assertEqual(get_toml_value(data, "server.host"), "localhost")
        self.assertEqual(get_toml_value(data, "server.port"), 8080)

    def test_top_level_hit(self) -> None:
        self.assertEqual(get_toml_value({"a": 1}, "a"), 1)

    def test_missing_returns_default(self) -> None:
        self.assertIsNone(get_toml_value({"a": 1}, "b"))
        self.assertEqual(get_toml_value({"a": 1}, "b", default=42), 42)

    def test_intermediate_non_dict_returns_default(self) -> None:
        self.assertEqual(get_toml_value({"a": 1}, "a.b", default="x"), "x")

    def test_rejects_non_dict_data(self) -> None:
        with self.assertRaises(TypeError):
            get_toml_value([1, 2], "a")  # type: ignore[arg-type]

    def test_rejects_non_string_key_path(self) -> None:
        with self.assertRaises(TypeError):
            get_toml_value({"a": 1}, 123)  # type: ignore[arg-type]

    def test_rejects_empty_key_path(self) -> None:
        with self.assertRaises(ValueError):
            get_toml_value({"a": 1}, "")


class TestSetTomlValue(unittest.TestCase):
    def test_sets_new_nested_path(self) -> None:
        self.assertEqual(
            set_toml_value({}, "server.host", "localhost"),
            {"server": {"host": "localhost"}},
        )

    def test_overwrites_existing_value(self) -> None:
        self.assertEqual(set_toml_value({"a": 1}, "a", 2), {"a": 2})

    def test_input_is_not_mutated(self) -> None:
        data = {"a": {"b": 1}, "lst": [1]}
        result = set_toml_value(data, "a.c", 2)
        self.assertEqual(data, {"a": {"b": 1}, "lst": [1]})
        result["lst"].append(99)
        self.assertEqual(data["lst"], [1])

    def test_rejects_non_dict_data(self) -> None:
        with self.assertRaises(TypeError):
            set_toml_value([1], "a", 1)  # type: ignore[arg-type]

    def test_rejects_non_string_key_path(self) -> None:
        with self.assertRaises(TypeError):
            set_toml_value({}, None, 1)  # type: ignore[arg-type]

    def test_rejects_empty_key_path(self) -> None:
        with self.assertRaises(ValueError):
            set_toml_value({}, "", 1)

    def test_rejects_empty_segments(self) -> None:
        for bad in ("a..b", ".a", "a."):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    set_toml_value({}, bad, 1)

    def test_rejects_traversal_through_non_dict(self) -> None:
        with self.assertRaises(ValueError):
            set_toml_value({"a": 1}, "a.b", 2)


class TestMergeTomlConfigs(unittest.TestCase):
    def test_deep_merge(self) -> None:
        base = {"a": 1, "b": {"c": 2, "d": 3}}
        override = {"b": {"c": 99}, "e": 4}
        self.assertEqual(
            merge_toml_configs(base, override),
            {"a": 1, "b": {"c": 99, "d": 3}, "e": 4},
        )

    def test_override_replaces_lists_and_scalars(self) -> None:
        self.assertEqual(merge_toml_configs({"a": [1, 2]}, {"a": [3]}), {"a": [3]})
        self.assertEqual(merge_toml_configs({"a": {"b": 1}}, {"a": 5}), {"a": 5})
        self.assertEqual(merge_toml_configs({"a": 5}, {"a": {"b": 1}}), {"a": {"b": 1}})

    def test_inputs_are_not_mutated(self) -> None:
        base = {"a": {"lst": [1]}}
        override = {"a": {"x": [2]}}
        result = merge_toml_configs(base, override)
        result["a"]["lst"].append(99)
        result["a"]["x"].append(99)
        self.assertEqual(base, {"a": {"lst": [1]}})
        self.assertEqual(override, {"a": {"x": [2]}})
        self.assertIsNot(result, base)

    def test_rejects_non_dict_arguments(self) -> None:
        with self.assertRaises(TypeError):
            merge_toml_configs([1], {})  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            merge_toml_configs({}, "x")  # type: ignore[arg-type]


class TestIsValidTomlData(unittest.TestCase):
    def test_valid_data(self) -> None:
        self.assertTrue(is_valid_toml_data({"a": 1, "b": {"c": "x", "d": [True]}}))
        self.assertTrue(is_valid_toml_data({}))

    def test_invalid_values(self) -> None:
        self.assertFalse(is_valid_toml_data({"a": object()}))
        self.assertFalse(is_valid_toml_data({"a": {"b": {1, 2}}}))
        self.assertFalse(is_valid_toml_data({1: "x"}))

    def test_non_dict_input_is_invalid_not_an_error(self) -> None:
        self.assertFalse(is_valid_toml_data(None))
        self.assertFalse(is_valid_toml_data([1, 2]))
        self.assertFalse(is_valid_toml_data("a = 1"))
        self.assertFalse(is_valid_toml_data(42))


class TestUpdateTomlFile(unittest.TestCase):
    def _temp_path(self, text: str = "") -> str:
        fd, path = tempfile.mkstemp(suffix=".toml")
        os.close(fd)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(text)
        self.addCleanup(_remove_if_exists, path)
        return path

    def test_merges_and_rewrites(self) -> None:
        path = self._temp_path('a = 1\n[b]\nc = 2\n')
        merged = update_toml_file(path, {"b": {"d": 3}, "e": 4})
        self.assertEqual(merged, {"a": 1, "b": {"c": 2, "d": 3}, "e": 4})
        with open(path, "rb") as handle:
            self.assertEqual(tomllib.load(handle), merged)

    def test_missing_file_raises(self) -> None:
        with self.assertRaises(FileNotFoundError):
            update_toml_file("/nonexistent/path.toml", {"a": 1})

    def test_invalid_toml_file_raises_value_error(self) -> None:
        path = self._temp_path("key =\n")
        with self.assertRaises(ValueError):
            update_toml_file(path, {"a": 1})

    def test_rejects_non_string_path(self) -> None:
        with self.assertRaises(TypeError):
            update_toml_file(123, {"a": 1})  # type: ignore[arg-type]

    def test_rejects_non_dict_updates_and_leaves_file_untouched(self) -> None:
        path = self._temp_path("a = 1\n")
        with self.assertRaises(TypeError):
            update_toml_file(path, [1, 2])  # type: ignore[arg-type]
        with open(path, encoding="utf-8") as handle:
            self.assertEqual(handle.read(), "a = 1\n")

    def test_unsupported_update_leaves_file_untouched(self) -> None:
        path = self._temp_path("a = 1\n")
        with self.assertRaises(TypeError):
            update_toml_file(path, {"b": object()})
        with open(path, encoding="utf-8") as handle:
            self.assertEqual(handle.read(), "a = 1\n")


if __name__ == "__main__":
    unittest.main()
