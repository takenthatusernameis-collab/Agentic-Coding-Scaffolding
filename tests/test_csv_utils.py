"""Tests for csv_utils module."""

import csv
import os
import tempfile
import unittest

from csv_utils import (
    append_csv_row,
    detect_delimiter,
    field_size_limit,
    get_dialect,
    list_dialects,
    read_csv,
    read_csv_as_lists,
    register_dialect,
    unregister_dialect,
    write_csv,
    write_csv_from_lists,
)


class TestReadWriteCSV(unittest.TestCase):
    def test_read_write_csv_dicts(self) -> None:
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".csv") as f:
            path = f.name

        try:
            rows = [
                {"name": "Alice", "age": "30"},
                {"name": "Bob", "age": "25"},
            ]
            write_csv(path, rows)
            loaded = read_csv(path)
            self.assertEqual(len(loaded), 2)
            self.assertEqual(loaded[0]["name"], "Alice")
        finally:
            if os.path.exists(path):
                os.unlink(path)

    def test_write_csv_empty_rows(self) -> None:
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".csv") as f:
            path = f.name

        try:
            os.unlink(path)
            write_csv(path, [])
            self.assertFalse(os.path.exists(path))
        finally:
            if os.path.exists(path):
                os.unlink(path)

    def test_write_csv_empty_rows_with_fieldnames_writes_header(self) -> None:
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".csv") as f:
            path = f.name

        try:
            # remove the temp file so we can verify write_csv creates it
            os.unlink(path)
            write_csv(path, [], fieldnames=["a", "b"])
            self.assertTrue(os.path.exists(path))
            with open(path, encoding="utf-8") as f:
                self.assertEqual(f.read(), "a,b\n")
        finally:
            if os.path.exists(path):
                os.unlink(path)

    def test_read_write_csv_lists(self) -> None:
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".csv") as f:
            path = f.name

        try:
            rows = [["name", "age"], ["Alice", "30"], ["Bob", "25"]]
            write_csv_from_lists(path, rows)
            loaded = read_csv_as_lists(path)
            self.assertEqual(loaded, rows)
        finally:
            if os.path.exists(path):
                os.unlink(path)

    def test_read_csv_with_custom_delimiter(self) -> None:
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".csv") as f:
            path = f.name

        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write("name;age\nAlice;30\n")
            loaded = read_csv(path, delimiter=";")
            self.assertEqual(loaded[0]["name"], "Alice")
        finally:
            if os.path.exists(path):
                os.unlink(path)

    def test_read_csv_missing_file_raises_file_not_found(self) -> None:
        """``read_csv`` propagates ``FileNotFoundError`` for a missing path.

        Genuine stdlib ``open()`` delegation, documented with ``# audit-ignore: FileNotFoundError``.
        """
        with self.assertRaises(FileNotFoundError):
            read_csv("/nonexistent/dir/missing.csv")

    def test_write_csv_missing_dir_raises_file_not_found(self) -> None:
        """``write_csv`` propagates ``FileNotFoundError`` for a missing parent dir."""
        with self.assertRaises(FileNotFoundError):
            write_csv("/nonexistent/dir/out.csv", [{"a": "1"}])

    def test_append_csv_row_missing_dir_raises_file_not_found(self) -> None:
        """``append_csv_row`` propagates ``FileNotFoundError`` for a missing parent dir."""
        with self.assertRaises(FileNotFoundError):
            append_csv_row("/nonexistent/dir/out.csv", {"a": "1"})

    def test_append_csv_row(self) -> None:
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".csv") as f:
            path = f.name

        try:
            append_csv_row(path, {"name": "Alice", "age": "30"})
            append_csv_row(path, {"name": "Bob", "age": "25"})
            loaded = read_csv(path)
            self.assertEqual(len(loaded), 2)
        finally:
            if os.path.exists(path):
                os.unlink(path)

    def test_append_csv_row_respects_delimiter(self) -> None:
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".csv") as f:
            path = f.name

        try:
            write_csv(path, [{"name": "Alice", "age": "30"}], delimiter=";")
            append_csv_row(
                path,
                {"name": "Bob", "age": "25"},
                fieldnames=["name", "age"],
                delimiter=";",
            )
            with open(path, encoding="utf-8") as f:
                content = f.read()
            self.assertIn("Alice;30", content)
            self.assertIn("Bob;25", content)
            self.assertNotIn("Bob,25", content)
            loaded = read_csv(path, delimiter=";")
            self.assertEqual(len(loaded), 2)
            self.assertEqual(loaded[1], {"name": "Bob", "age": "25"})
        finally:
            if os.path.exists(path):
                os.unlink(path)

    def test_read_csv_with_dialect_name(self) -> None:
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".csv") as f:
            path = f.name

        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write("name\tage\nAlice\t30\n")
            loaded = read_csv(path, dialect="excel-tab")
            self.assertEqual(loaded[0]["name"], "Alice")
            self.assertEqual(loaded[0]["age"], "30")
        finally:
            if os.path.exists(path):
                os.unlink(path)

    def test_read_csv_as_lists_with_dialect_name(self) -> None:
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".csv") as f:
            path = f.name

        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write("name\tage\nAlice\t30\n")
            loaded = read_csv_as_lists(path, dialect="excel-tab")
            self.assertEqual(loaded, [["name", "age"], ["Alice", "30"]])
        finally:
            if os.path.exists(path):
                os.unlink(path)

    def test_write_csv_with_dialect_name(self) -> None:
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".csv") as f:
            path = f.name

        try:
            rows = [{"name": "Alice", "age": "30"}, {"name": "Bob", "age": "25"}]
            write_csv(path, rows, dialect="excel-tab")
            with open(path, encoding="utf-8") as f:
                content = f.read()
            self.assertIn("Alice\t30", content)
            self.assertIn("Bob\t25", content)
            loaded = read_csv(path, dialect="excel-tab")
            self.assertEqual(len(loaded), 2)
        finally:
            if os.path.exists(path):
                os.unlink(path)

    def test_write_csv_from_lists_with_dialect_name(self) -> None:
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".csv") as f:
            path = f.name

        try:
            rows = [["name", "age"], ["Alice", "30"], ["Bob", "25"]]
            write_csv_from_lists(path, rows, dialect="excel-tab")
            with open(path, encoding="utf-8") as f:
                content = f.read()
            self.assertIn("Alice\t30", content)
            loaded = read_csv_as_lists(path, dialect="excel-tab")
            self.assertEqual(len(loaded), 3)
        finally:
            if os.path.exists(path):
                os.unlink(path)

    def test_append_csv_row_with_dialect_name(self) -> None:
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".csv") as f:
            path = f.name

        try:
            write_csv(path, [{"name": "Alice", "age": "30"}], dialect="excel-tab")
            append_csv_row(
                path,
                {"name": "Bob", "age": "25"},
                fieldnames=["name", "age"],
                dialect="excel-tab",
            )
            with open(path, encoding="utf-8") as f:
                content = f.read()
            self.assertIn("Alice\t30", content)
            self.assertIn("Bob\t25", content)
            loaded = read_csv(path, dialect="excel-tab")
            self.assertEqual(len(loaded), 2)
            self.assertEqual(loaded[1], {"name": "Bob", "age": "25"})
        finally:
            if os.path.exists(path):
                os.unlink(path)

    def test_read_csv_with_dialect_subclass(self) -> None:
        class CustomDialect(csv.Dialect):
            delimiter = "|"
            quotechar = '"'
            escapechar = None
            doublequote = True
            lineterminator = "\n"
            quoting = csv.QUOTE_MINIMAL
            skipinitialspace = False

        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".csv") as tmp:
            path = tmp.name

        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write("name|age\nAlice|30\n")
            loaded = read_csv(path, dialect=CustomDialect)
            self.assertEqual(loaded[0]["name"], "Alice")
            self.assertEqual(loaded[0]["age"], "30")
        finally:
            if os.path.exists(path):
                os.unlink(path)

    def test_write_csv_with_dialect_subclass(self) -> None:
        class CustomDialect(csv.Dialect):
            delimiter = "|"
            quotechar = '"'
            escapechar = None
            doublequote = True
            lineterminator = "\n"
            quoting = csv.QUOTE_MINIMAL
            skipinitialspace = False

        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".csv") as tmp:
            path = tmp.name

        try:
            rows = [{"name": "Alice", "age": "30"}]
            write_csv(path, rows, dialect=CustomDialect)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            self.assertIn("Alice|30", content)
        finally:
            if os.path.exists(path):
                os.unlink(path)

    def test_read_csv_rejects_invalid_dialect_type(self) -> None:
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".csv") as f:
            path = f.name

        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write("name,age\nAlice,30\n")
            with self.assertRaises(TypeError):
                read_csv(path, dialect=5)  # type: ignore[arg-type]
        finally:
            if os.path.exists(path):
                os.unlink(path)

    def test_write_csv_rejects_invalid_dialect_type(self) -> None:
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".csv") as f:
            path = f.name

        try:
            with self.assertRaises(TypeError):
                write_csv(path, [{"a": "1"}], dialect=5)  # type: ignore[arg-type]
        finally:
            if os.path.exists(path):
                os.unlink(path)

    def test_read_csv_unknown_dialect_raises_value_error(self) -> None:
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".csv") as f:
            path = f.name

        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write("name,age\nAlice,30\n")
            with self.assertRaises(ValueError):
                read_csv(path, dialect="not_a_dialect")
        finally:
            if os.path.exists(path):
                os.unlink(path)

    def test_write_csv_unknown_dialect_raises_value_error(self) -> None:
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".csv") as f:
            path = f.name

        try:
            with self.assertRaises(ValueError):
                write_csv(path, [{"a": "1"}], dialect="not_a_dialect")
        finally:
            if os.path.exists(path):
                os.unlink(path)


class TestDetectDelimiter(unittest.TestCase):
    def test_detects_comma(self) -> None:
        self.assertEqual(detect_delimiter("name,age\nAlice,30\n"), ",")

    def test_detects_semicolon(self) -> None:
        self.assertEqual(detect_delimiter("name;age\nAlice;30\n"), ";")

    def test_detects_tab(self) -> None:
        self.assertEqual(detect_delimiter("name\tage\nAlice\t30\n"), "\t")

    def test_detects_pipe(self) -> None:
        self.assertEqual(detect_delimiter("name|age\nAlice|30\n"), "|")

    def test_respects_delimiters_argument(self) -> None:
        self.assertEqual(
            detect_delimiter("a,b,c\n1,2,3\n", delimiters=",;"),
            ",",
        )
        self.assertEqual(
            detect_delimiter("a;b;c\n1;2;3\n", delimiters=";"),
            ";",
        )

    def test_rejects_non_string_sample(self) -> None:
        with self.assertRaises(TypeError):
            detect_delimiter(["a,b\n", "1,2\n"])  # type: ignore[arg-type]

    def test_rejects_empty_sample(self) -> None:
        with self.assertRaises(ValueError):
            detect_delimiter("")

    def test_rejects_non_string_delimiters(self) -> None:
        with self.assertRaises(TypeError):
            detect_delimiter("a,b\n", delimiters=5)  # type: ignore[arg-type]

    def test_unsniffable_sample_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            detect_delimiter("aaaa\nbbbb\n")


class TestFieldSizeLimit(unittest.TestCase):
    def test_getter_returns_positive_int(self) -> None:
        limit = field_size_limit()
        self.assertIsInstance(limit, int)
        self.assertGreater(limit, 0)

    def test_setter_returns_previous_limit(self) -> None:
        previous = field_size_limit()
        try:
            self.assertEqual(field_size_limit(1024), previous)
            self.assertEqual(field_size_limit(), 1024)
        finally:
            field_size_limit(previous)

    def test_setter_rejects_bool(self) -> None:
        with self.assertRaises(TypeError):
            field_size_limit(True)  # type: ignore[arg-type]

    def test_setter_rejects_non_int(self) -> None:
        with self.assertRaises(TypeError):
            field_size_limit("1024")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            field_size_limit(1024.0)  # type: ignore[arg-type]

    def test_setter_rejects_non_positive(self) -> None:
        with self.assertRaises(ValueError):
            field_size_limit(0)
        with self.assertRaises(ValueError):
            field_size_limit(-1)


class TestListDialects(unittest.TestCase):
    def test_returns_list(self) -> None:
        dialects = list_dialects()
        self.assertIsInstance(dialects, list)
        for name in dialects:
            self.assertIsInstance(name, str)


class TestGetDialect(unittest.TestCase):
    def test_returns_excel_dialect(self) -> None:
        dialect = get_dialect("excel")
        self.assertEqual(dialect.delimiter, ",")

    def test_returns_excel_tab_dialect(self) -> None:
        dialect = get_dialect("excel-tab")
        self.assertEqual(dialect.delimiter, "\t")

    def test_returns_unix_dialect(self) -> None:
        dialect = get_dialect("unix")
        self.assertEqual(dialect.delimiter, ",")

    def test_rejects_non_string_name(self) -> None:
        with self.assertRaises(TypeError):
            get_dialect(5)  # type: ignore[arg-type]

    def test_unknown_dialect_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            get_dialect("not_a_dialect")


class TestRegisterDialect(unittest.TestCase):
    def test_register_and_get_roundtrip(self) -> None:
        name = "csv_utils_roundtrip"
        try:
            unregister_dialect(name)
        except ValueError:
            pass
        try:
            register_dialect(name, delimiter="|", quotechar="'")
            dialect = get_dialect(name)
            self.assertEqual(dialect.delimiter, "|")
            self.assertEqual(dialect.quotechar, "'")
        finally:
            unregister_dialect(name)

    def test_register_dialect_subclass(self) -> None:
        name = "csv_utils_subclass"

        class CustomDialect(csv.Dialect):
            delimiter = ","
            quotechar = '"'
            escapechar = None
            doublequote = True
            lineterminator = "\r\n"
            quoting = csv.QUOTE_MINIMAL
            skipinitialspace = False

        try:
            unregister_dialect(name)
        except ValueError:
            pass
        try:
            register_dialect(name, CustomDialect)
            self.assertEqual(get_dialect(name).delimiter, ",")
        finally:
            unregister_dialect(name)

    def test_register_rejects_non_string_name(self) -> None:
        with self.assertRaises(TypeError):
            register_dialect(5)  # type: ignore[arg-type]

    def test_register_rejects_invalid_dialect(self) -> None:
        with self.assertRaises(TypeError):
            register_dialect("csv_utils_bad", 5)  # type: ignore[arg-type]

    def test_register_overwrites_existing(self) -> None:
        name = "csv_utils_dup"
        try:
            unregister_dialect(name)
        except ValueError:
            pass
        try:
            register_dialect(name, delimiter=",")
            self.assertEqual(get_dialect(name).delimiter, ",")
            register_dialect(name, delimiter=";")
            self.assertEqual(get_dialect(name).delimiter, ";")
        finally:
            unregister_dialect(name)


class TestUnregisterDialect(unittest.TestCase):
    def test_unregister_roundtrip(self) -> None:
        name = "csv_utils_unreg"
        try:
            unregister_dialect(name)
        except ValueError:
            pass
        try:
            register_dialect(name, delimiter=",")
            unregister_dialect(name)
            with self.assertRaises(ValueError):
                get_dialect(name)
        finally:
            try:
                unregister_dialect(name)
            except ValueError:
                pass

    def test_unregister_unknown_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            unregister_dialect("csv_utils_does_not_exist")

    def test_unregister_rejects_non_string_name(self) -> None:
        with self.assertRaises(TypeError):
            unregister_dialect(5)  # type: ignore[arg-type]
