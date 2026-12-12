"""Tests for importlib_resources_utils module."""

from __future__ import annotations

import os
import shutil
import sys
import tempfile
import unittest
import warnings

import importlib_resources_utils


class TestImportlibResourcesUtils(unittest.TestCase):

    def test_read_text_type_errors(self) -> None:
        with self.assertRaises(TypeError):
            importlib_resources_utils.read_text(123, "resource")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            importlib_resources_utils.read_text("os", 123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            importlib_resources_utils.read_text("os", "resource", encoding=123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            importlib_resources_utils.read_text("os", "resource", errors=123)  # type: ignore[arg-type]

    def test_read_text_rejects_empty_strings(self) -> None:
        with self.assertRaises(ValueError):
            importlib_resources_utils.read_text("", "resource")
        with self.assertRaises(ValueError):
            importlib_resources_utils.read_text("os", "")

    def test_read_binary_type_errors(self) -> None:
        with self.assertRaises(TypeError):
            importlib_resources_utils.read_binary(123, "resource")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            importlib_resources_utils.read_binary("os", 123)  # type: ignore[arg-type]

    def test_read_binary_rejects_empty_strings(self) -> None:
        with self.assertRaises(ValueError):
            importlib_resources_utils.read_binary("", "resource")
        with self.assertRaises(ValueError):
            importlib_resources_utils.read_binary("os", "")

    def test_open_text_type_errors(self) -> None:
        with self.assertRaises(TypeError):
            importlib_resources_utils.open_text(123, "resource")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            importlib_resources_utils.open_text("os", 123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            importlib_resources_utils.open_text("os", "resource", encoding=123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            importlib_resources_utils.open_text("os", "resource", errors=123)  # type: ignore[arg-type]

    def test_open_text_rejects_empty_strings(self) -> None:
        with self.assertRaises(ValueError):
            importlib_resources_utils.open_text("", "resource")
        with self.assertRaises(ValueError):
            importlib_resources_utils.open_text("os", "")

    def test_open_binary_type_errors(self) -> None:
        with self.assertRaises(TypeError):
            importlib_resources_utils.open_binary(123, "resource")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            importlib_resources_utils.open_binary("os", 123)  # type: ignore[arg-type]

    def test_open_binary_rejects_empty_strings(self) -> None:
        with self.assertRaises(ValueError):
            importlib_resources_utils.open_binary("", "resource")
        with self.assertRaises(ValueError):
            importlib_resources_utils.open_binary("os", "")

    def test_is_resource_type_errors(self) -> None:
        with self.assertRaises(TypeError):
            importlib_resources_utils.is_resource(123, "resource")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            importlib_resources_utils.is_resource("os", 123)  # type: ignore[arg-type]

    def test_is_resource_rejects_empty_strings(self) -> None:
        with self.assertRaises(ValueError):
            importlib_resources_utils.is_resource("", "resource")
        with self.assertRaises(ValueError):
            importlib_resources_utils.is_resource("os", "")

    def test_is_resource_returns_bool(self) -> None:
        # Test with a real package that has resources
        # Use the test package we create
        tmpdir = tempfile.mkdtemp()
        pkgdir = os.path.join(tmpdir, "test_isresource_pkg")
        os.mkdir(pkgdir)
        with open(os.path.join(pkgdir, "__init__.py"), "w") as fh:
            fh.write("")
        with open(os.path.join(pkgdir, "data.txt"), "w") as fh:
            fh.write("hello")
        sys.path.insert(0, tmpdir)
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", DeprecationWarning)
                self.assertTrue(
                    importlib_resources_utils.is_resource("test_isresource_pkg", "data.txt")
                )
                self.assertFalse(
                    importlib_resources_utils.is_resource(
                        "test_isresource_pkg", "nonexistent.txt"
                    )
                )
        finally:
            sys.path.remove(tmpdir)
            shutil.rmtree(tmpdir, ignore_errors=True)

    def test_contents_type_errors(self) -> None:
        with self.assertRaises(TypeError):
            importlib_resources_utils.contents(123)  # type: ignore[arg-type]

    def test_contents_rejects_empty_string(self) -> None:
        with self.assertRaises(ValueError):
            importlib_resources_utils.contents("")

    def test_contents_real(self) -> None:
        tmpdir = tempfile.mkdtemp()
        pkgdir = os.path.join(tmpdir, "test_contents_pkg")
        os.mkdir(pkgdir)
        with open(os.path.join(pkgdir, "__init__.py"), "w") as fh:
            fh.write("")
        with open(os.path.join(pkgdir, "data.txt"), "w") as fh:
            fh.write("hello")
        with open(os.path.join(pkgdir, "other.txt"), "w") as fh:
            fh.write("world")
        sys.path.insert(0, tmpdir)
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", DeprecationWarning)
                res = importlib_resources_utils.contents("test_contents_pkg")
            self.assertIsInstance(res, list)
            self.assertIn("data.txt", res)
            self.assertIn("other.txt", res)
        finally:
            sys.path.remove(tmpdir)
            shutil.rmtree(tmpdir, ignore_errors=True)

    def test_path_type_errors(self) -> None:
        with self.assertRaises(TypeError):
            with importlib_resources_utils.path(123, "resource"):  # type: ignore[arg-type]
                pass
        with self.assertRaises(TypeError):
            with importlib_resources_utils.path("os", 123):  # type: ignore[arg-type]
                pass

    def test_path_rejects_empty_strings(self) -> None:
        with self.assertRaises(ValueError):
            with importlib_resources_utils.path("", "resource"):
                pass
        with self.assertRaises(ValueError):
            with importlib_resources_utils.path("os", ""):
                pass

    def test_path_real(self) -> None:
        tmpdir = tempfile.mkdtemp()
        pkgdir = os.path.join(tmpdir, "test_path_pkg")
        os.mkdir(pkgdir)
        with open(os.path.join(pkgdir, "__init__.py"), "w") as fh:
            fh.write("")
        with open(os.path.join(pkgdir, "data.txt"), "w") as fh:
            fh.write("hello")
        sys.path.insert(0, tmpdir)
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", DeprecationWarning)
                with importlib_resources_utils.path("test_path_pkg", "data.txt") as p:
                    self.assertTrue(str(p).endswith("data.txt"))
                    self.assertTrue(p.exists())
                    self.assertEqual(p.read_text(), "hello")
        finally:
            sys.path.remove(tmpdir)
            shutil.rmtree(tmpdir, ignore_errors=True)

    def test_files(self) -> None:
        trav = importlib_resources_utils.files("os")
        self.assertEqual(trav.name, "os")

    def test_files_with_module(self) -> None:
        import os as os_module
        trav = importlib_resources_utils.files(os_module)
        self.assertEqual(trav.name, "os")

    def test_files_rejects_non_string_non_module(self) -> None:
        with self.assertRaises(TypeError):
            importlib_resources_utils.files(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            importlib_resources_utils.files([1, 2, 3])  # type: ignore[arg-type]

    def test_files_rejects_empty_string(self) -> None:
        with self.assertRaises(ValueError):
            importlib_resources_utils.files("")

    def test_as_file_type_errors(self) -> None:
        with self.assertRaises(TypeError):
            with importlib_resources_utils.as_file(123, "resource"):  # type: ignore[arg-type]
                pass
        with self.assertRaises(TypeError):
            with importlib_resources_utils.as_file("os", 123):  # type: ignore[arg-type]
                pass

    def test_as_file_rejects_empty_strings(self) -> None:
        with self.assertRaises(ValueError):
            with importlib_resources_utils.as_file("", "resource"):
                pass
        with self.assertRaises(ValueError):
            with importlib_resources_utils.as_file("os", ""):
                pass

    def test_as_file_real_resource(self) -> None:
        tmpdir = tempfile.mkdtemp()
        pkgdir = os.path.join(tmpdir, "test_asfile_pkg_resources")
        os.mkdir(pkgdir)
        with open(os.path.join(pkgdir, "__init__.py"), "w") as fh:
            fh.write("")
        with open(os.path.join(pkgdir, "data.txt"), "w") as fh:
            fh.write("hello")
        sys.path.insert(0, tmpdir)
        try:
            with importlib_resources_utils.as_file("test_asfile_pkg_resources", "data.txt") as p:
                self.assertEqual(p.read_text(), "hello")
        finally:
            sys.path.remove(tmpdir)
            shutil.rmtree(tmpdir, ignore_errors=True)

    def test_exports(self) -> None:
        expected = {
            "read_text",
            "read_binary",
            "open_text",
            "open_binary",
            "is_resource",
            "contents",
            "path",
            "files",
            "as_file",
            "ResourceReader",
            "Traversable",
            "TraversableResources",
        }
        self.assertEqual(set(importlib_resources_utils.__all__), expected)

    def test_all_is_sorted_and_unique(self) -> None:
        all_list = importlib_resources_utils.__all__
        self.assertEqual(all_list, sorted(all_list))
        self.assertEqual(len(all_list), len(set(all_list)))


if __name__ == "__main__":
    unittest.main()
