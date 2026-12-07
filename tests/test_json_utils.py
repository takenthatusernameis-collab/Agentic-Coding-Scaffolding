"""Tests for json_utils module."""

import json
import os
import tempfile
import unittest

from json_utils import (
    compact_json,
    deep_merge_json,
    dump_json_string,
    flatten_json,
    is_valid_json,
    iter_jsonl,
    load_json_string,
    merge_json_file,
    pretty_print_json,
    read_json,
    read_json_safe,
    read_jsonl,
    unflatten_json,
    write_json,
    write_jsonl,
)


class TestReadWriteJson(unittest.TestCase):
    def test_read_write_json_basic(self) -> None:
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".json") as f:
            path = f.name

        try:
            data = {"name": "test", "value": 42}
            write_json(path, data)
            loaded = read_json(path)
            self.assertEqual(data, loaded)
        finally:
            if os.path.exists(path):
                os.unlink(path)

    def test_read_json_file_not_found(self) -> None:
        with self.assertRaises(FileNotFoundError):
            read_json("/nonexistent/path.json")

    def test_write_json_with_indent(self) -> None:
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".json") as f:
            path = f.name

        try:
            data = {"a": 1, "b": 2}
            write_json(path, data, indent=2)
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            self.assertIn("  ", content)  # indentation
        finally:
            if os.path.exists(path):
                os.unlink(path)

    def test_write_json_overwrite(self) -> None:
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".json") as f:
            path = f.name

        try:
            write_json(path, {"a": 1})
            write_json(path, {"b": 2})
            loaded = read_json(path)
            self.assertEqual({"b": 2}, loaded)
        finally:
            if os.path.exists(path):
                os.unlink(path)


class TestJsonStrings(unittest.TestCase):
    def test_load_json_string(self) -> None:
        s = '{"key": "value", "num": 123}'
        result = load_json_string(s)
        self.assertEqual(result, {"key": "value", "num": 123})

    def test_load_json_string_invalid(self) -> None:
        with self.assertRaises(json.JSONDecodeError):
            load_json_string("{invalid json}")

    def test_dump_json_string(self) -> None:
        data = {"key": "value", "num": 123}
        result = dump_json_string(data)
        # Should be valid JSON
        self.assertTrue(is_valid_json(result))
        self.assertEqual(load_json_string(result), data)

    def test_dump_json_string_compact(self) -> None:
        data = {"a": 1, "b": 2}
        result = dump_json_string(data, indent=0)
        self.assertTrue(is_valid_json(result))

    def test_dump_json_string_ensure_ascii(self) -> None:
        data = {"text": "café"}
        result = dump_json_string(data, ensure_ascii=True)
        self.assertTrue(is_valid_json(result))


class TestIsValidJson(unittest.TestCase):
    def test_is_valid_json_true(self) -> None:
        self.assertTrue(is_valid_json('{"a": 1}'))
        self.assertTrue(is_valid_json("[]"))
        self.assertTrue(is_valid_json('"string"'))
        self.assertTrue(is_valid_json("123"))
        self.assertTrue(is_valid_json("true"))
        self.assertTrue(is_valid_json("null"))

    def test_is_valid_json_false(self) -> None:
        self.assertFalse(is_valid_json("{"))
        self.assertFalse(is_valid_json("}"))
        self.assertFalse(is_valid_json("{'a': 1}"))  # single quotes
        self.assertFalse(is_valid_json("undefined"))
        self.assertFalse(is_valid_json(""))
        self.assertFalse(is_valid_json(None))  # type: ignore[arg-type]


class TestPrettyPrintJson(unittest.TestCase):
    def test_pretty_print_json_basic(self) -> None:
        data = {"a": 1, "b": [2, 3]}
        result = pretty_print_json(data)
        self.assertTrue(is_valid_json(result))
        self.assertIn("\n", result)  # formatted

    def test_pretty_print_json_custom_indent(self) -> None:
        data = {"a": 1}
        result = pretty_print_json(data, indent=2)
        self.assertTrue(is_valid_json(result))


class TestCompactJson(unittest.TestCase):
    def test_compact_json_basic(self) -> None:
        data = {"a": 1, "b": [2, 3]}
        result = compact_json(data)
        self.assertTrue(is_valid_json(result))
        self.assertNotIn("\n", result)
        self.assertNotIn(" ", result)
        self.assertEqual(load_json_string(result), data)

    def test_compact_json_ensure_ascii(self) -> None:
        data = {"text": "café"}
        result = compact_json(data, ensure_ascii=True)
        self.assertTrue(is_valid_json(result))
        self.assertIn("\\u", result)


class TestFlattenJson(unittest.TestCase):
    def test_flatten_nested_dicts(self) -> None:
        data = {"a": 1, "b": {"c": 2, "d": {"e": 3}}}
        self.assertEqual(
            flatten_json(data),
            {"a": 1, "b.c": 2, "b.d.e": 3},
        )
        self.assertEqual(data, {"a": 1, "b": {"c": 2, "d": {"e": 3}}})

    def test_flatten_treats_lists_as_leaves(self) -> None:
        self.assertEqual(flatten_json({"a": [1, 2]}), {"a": [1, 2]})

    def test_flatten_custom_separator(self) -> None:
        self.assertEqual(
            flatten_json({"a": {"b": 1}}, separator="/"),
            {"a/b": 1},
        )

    def test_flatten_prefix(self) -> None:
        self.assertEqual(flatten_json({"a": 1}, prefix="root"), {"root.a": 1})

    def test_flatten_empty_dict(self) -> None:
        self.assertEqual(flatten_json({}), {})

    def test_flatten_non_string_separator_raises(self) -> None:
        with self.assertRaises(TypeError):
            flatten_json({"a": 1}, separator=5)  # type: ignore[arg-type]

    def test_flatten_non_string_prefix_raises(self) -> None:
        with self.assertRaises(TypeError):
            flatten_json({"a": 1}, prefix=5)  # type: ignore[arg-type]


class TestDeepMergeJson(unittest.TestCase):
    def test_deep_merge_basic(self) -> None:
        base = {"a": 1, "b": {"x": 10, "y": 20}}
        override = {"b": {"y": 99}, "c": 3}
        result = deep_merge_json(base, override)
        self.assertEqual(result, {"a": 1, "b": {"x": 10, "y": 99}, "c": 3})
        self.assertEqual(base, {"a": 1, "b": {"x": 10, "y": 20}})

    def test_deep_merge_override_scalar(self) -> None:
        self.assertEqual(deep_merge_json({"a": 1}, {"a": 2}), {"a": 2})

    def test_deep_merge_lists_replace(self) -> None:
        self.assertEqual(deep_merge_json({"a": [1, 2]}, {"a": [3]}), {"a": [3]})


class TestMergeJsonFile(unittest.TestCase):
    def test_merges_into_existing_document(self) -> None:
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".json") as handle:
            path = handle.name
        try:
            write_json(path, {"a": 1, "b": {"x": 10}})
            result = merge_json_file(path, {"b": {"y": 20}, "c": 3})
            self.assertEqual(result, {"a": 1, "b": {"x": 10, "y": 20}, "c": 3})
            self.assertEqual(read_json(path), {"a": 1, "b": {"x": 10, "y": 20}, "c": 3})
        finally:
            if os.path.exists(path):
                os.unlink(path)

    def test_scalar_update_replaces_existing_value(self) -> None:
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".json") as handle:
            path = handle.name
        try:
            write_json(path, {"a": 1})
            result = merge_json_file(path, {"a": 2})
            self.assertEqual(result, {"a": 2})
        finally:
            if os.path.exists(path):
                os.unlink(path)

    def test_missing_path_raises_file_not_found(self) -> None:
        with self.assertRaises(FileNotFoundError):
            merge_json_file("/nonexistent/merge_json_file.json", {"a": 1})

    def test_non_string_path_raises_type_error(self) -> None:
        with self.assertRaises(TypeError):
            merge_json_file(123, {"a": 1})  # type: ignore[arg-type]

    def test_non_dict_updates_raises_type_error(self) -> None:
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".json") as handle:
            path = handle.name
        try:
            write_json(path, {"a": 1})
            with self.assertRaises(TypeError):
                merge_json_file(path, [1, 2])  # type: ignore[arg-type]
        finally:
            if os.path.exists(path):
                os.unlink(path)

    def test_invalid_json_raises_value_error(self) -> None:
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".json") as handle:
            path = handle.name
        try:
            with open(path, "w", encoding="utf-8") as raw:
                raw.write("{invalid json")
            with self.assertRaises(ValueError):
                merge_json_file(path, {"a": 1})
        finally:
            if os.path.exists(path):
                os.unlink(path)


class TestUnflattenJson(unittest.TestCase):
    def test_unflatten_nested(self) -> None:
        self.assertEqual(
            unflatten_json({"a": 1, "b.c": 2, "b.d.e": 3}),
            {"a": 1, "b": {"c": 2, "d": {"e": 3}}},
        )

    def test_unflatten_empty(self) -> None:
        self.assertEqual(unflatten_json({}), {})

    def test_unflatten_custom_separator(self) -> None:
        self.assertEqual(
            unflatten_json({"a/b": 1}, separator="/"),
            {"a": {"b": 1}},
        )

    def test_unflatten_non_dict_raises(self) -> None:
        with self.assertRaises(TypeError):
            unflatten_json("x")  # type: ignore[arg-type]

    def test_unflatten_non_string_separator_raises(self) -> None:
        with self.assertRaises(TypeError):
            unflatten_json({"a": 1}, separator=5)  # type: ignore[arg-type]


class TestJsonlRoundtrip(unittest.TestCase):
    def test_write_then_read_jsonl(self) -> None:
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".jsonl") as handle:
            path = handle.name
        try:
            records = [{"a": 1}, {"b": 2, "c": [3, 4]}, {"d": "e"}]
            write_jsonl(path, records)
            self.assertEqual(read_jsonl(path), records)
        finally:
            if os.path.exists(path):
                os.unlink(path)

    def test_write_jsonl_creates_one_line_per_record(self) -> None:
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".jsonl") as handle:
            path = handle.name
        try:
            write_jsonl(path, [{"x": 1}, {"y": 2}])
            with open(path, encoding="utf-8") as raw:
                lines = [line for line in raw.read().splitlines() if line]
            self.assertEqual(len(lines), 2)
            self.assertEqual(json.loads(lines[0]), {"x": 1})
            self.assertEqual(json.loads(lines[1]), {"y": 2})
        finally:
            if os.path.exists(path):
                os.unlink(path)

    def test_iter_jsonl_yields_records_in_order(self) -> None:
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".jsonl") as handle:
            path = handle.name
        try:
            write_jsonl(path, [{"n": 1}, {"n": 2}, {"n": 3}])
            self.assertEqual(list(iter_jsonl(path)), [{"n": 1}, {"n": 2}, {"n": 3}])
        finally:
            if os.path.exists(path):
                os.unlink(path)

    def test_read_jsonl_skips_blank_lines(self) -> None:
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".jsonl") as handle:
            path = handle.name
        try:
            with open(path, "w", encoding="utf-8") as raw:
                raw.write('{"a": 1}\n\n{"b": 2}\n   \n{"c": 3}\n')
            self.assertEqual(read_jsonl(path), [{"a": 1}, {"b": 2}, {"c": 3}])
        finally:
            if os.path.exists(path):
                os.unlink(path)

    def test_read_jsonl_invalid_line_raises_value_error(self) -> None:
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".jsonl") as handle:
            path = handle.name
        try:
            with open(path, "w", encoding="utf-8") as raw:
                raw.write('{"a": 1}\n{not valid json}\n')
            with self.assertRaises(ValueError):
                read_jsonl(path)
        finally:
            if os.path.exists(path):
                os.unlink(path)

    def test_iter_jsonl_invalid_line_raises_value_error(self) -> None:
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".jsonl") as handle:
            path = handle.name
        try:
            with open(path, "w", encoding="utf-8") as raw:
                raw.write('{"a": 1}\n{not valid json}\n')
            iterator = iter_jsonl(path)
            next(iterator)  # first valid line
            with self.assertRaises(ValueError):
                next(iterator)
        finally:
            if os.path.exists(path):
                os.unlink(path)

    def test_write_jsonl_non_serializable_record_raises(self) -> None:
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".jsonl") as handle:
            path = handle.name
        try:
            with self.assertRaises(ValueError):
                write_jsonl(path, [{"a": 1}, {object()}])  # type: ignore[list-item]
        finally:
            if os.path.exists(path):
                os.unlink(path)

    def test_write_jsonl_type_errors(self) -> None:
        with self.assertRaises(TypeError):
            write_jsonl(123, [{"a": 1}])  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            write_jsonl("/tmp/kilo_jsonl_type_err.jsonl", "not a list")  # type: ignore[arg-type]

    def test_read_jsonl_type_error(self) -> None:
        with self.assertRaises(TypeError):
            read_jsonl(123)  # type: ignore[arg-type]

    def test_iter_jsonl_type_error(self) -> None:
        with self.assertRaises(TypeError):
            next(iter(iter_jsonl(123)))  # type: ignore[arg-type]

    def test_read_jsonl_file_not_found(self) -> None:
        with self.assertRaises(FileNotFoundError):
            read_jsonl("/nonexistent/kilo_jsonl_read.jsonl")

    def test_iter_jsonl_file_not_found(self) -> None:
        with self.assertRaises(FileNotFoundError):
            next(iter(iter_jsonl("/nonexistent/kilo_jsonl_iter.jsonl")))


class TestReadJsonSafe(unittest.TestCase):
    def test_read_json_safe_missing(self) -> None:
        self.assertEqual(read_json_safe("/nonexistent/path.json", default=[]), [])

    def test_read_json_safe_valid(self) -> None:
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".json") as f:
            path = f.name
        try:
            write_json(path, {"a": 1})
            self.assertEqual(read_json_safe(path), {"a": 1})
        finally:
            if os.path.exists(path):
                os.unlink(path)

    def test_read_json_safe_invalid(self) -> None:
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".json") as f:
            f.write("{bad")
            path = f.name
        try:
            self.assertIsNone(read_json_safe(path))
        finally:
            if os.path.exists(path):
                os.unlink(path)
