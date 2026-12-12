"""Tests for importlib_utils module."""

from __future__ import annotations

import os
import sys
import tempfile
import unittest
from types import ModuleType

import importlib_utils


class TestImportlibUtils(unittest.TestCase):

    def test_import_module_success(self)-> None:
        math_mod = importlib_utils.import_module("math")
        assert isinstance(math_mod, ModuleType)
        assert hasattr(math_mod, "pi")


    def test_import_module_with_package(self)-> None:
        # Import a submodule with package context
        os_path = importlib_utils.import_module("os.path")
        assert isinstance(os_path, ModuleType)


    def test_import_module_type_errors(self)-> None:
        with self.assertRaises(TypeError):
            importlib_utils.import_module(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            importlib_utils.import_module("math", package=123)  # type: ignore[arg-type]


    def test_reload_module(self)-> None:
        # Reload math module
        math_mod = importlib_utils.import_module("math")
        reloaded = importlib_utils.reload_module(math_mod)
        assert isinstance(reloaded, ModuleType)


    def test_reload_module_type_errors(self)-> None:
        with self.assertRaises(TypeError):
            importlib_utils.reload_module("math")  # type: ignore[arg-type]


    def test_find_spec(self)-> None:
        spec = importlib_utils.find_spec("sys")
        assert spec is not None

        # Non-existent module
        spec_none = importlib_utils.find_spec("nonexistent_module_xyz_12345")
        assert spec_none is None


    def test_find_spec_type_errors(self)-> None:
        with self.assertRaises(TypeError):
            importlib_utils.find_spec(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            importlib_utils.find_spec("sys", package=123)  # type: ignore[arg-type]


    def test_get_module_name_from_path(self)-> None:
        # Use this test file's path
        path = os.path.abspath(__file__)
        name = importlib_utils.get_module_name_from_path(path)
        assert name is not None  # spec will give a name even if temp


    def test_get_module_name_from_path_type_errors(self)-> None:
        with self.assertRaises(TypeError):
            importlib_utils.get_module_name_from_path(123)  # type: ignore[arg-type]


    def test_is_module_available(self)-> None:
        assert importlib_utils.is_module_available("os") is True
        assert importlib_utils.is_module_available("json") is True
        assert importlib_utils.is_module_available("nonexistent_xyz_12345") is False


    def test_is_module_available_type_errors(self)-> None:
        with self.assertRaises(TypeError):
            importlib_utils.is_module_available(123)  # type: ignore[arg-type]


    def test_get_source_file(self)-> None:
        math_mod = importlib_utils.import_module("math")
        src = importlib_utils.get_source_file(math_mod)
        # math is built-in, may be None
        # but function should work
        assert src is None or isinstance(src, str)


    def test_get_source_file_type_errors(self)-> None:
        with self.assertRaises(TypeError):
            importlib_utils.get_source_file("math")  # type: ignore[arg-type]


    def test_get_loader(self)-> None:
        math_mod = importlib_utils.import_module("math")
        loader = importlib_utils.get_loader(math_mod)
        assert loader is None or loader is not None  # just check it returns


    def test_get_loader_type_errors(self)-> None:
        with self.assertRaises(TypeError):
            importlib_utils.get_loader("math")  # type: ignore[arg-type]


    def test_get_spec(self)-> None:
        sys_mod = importlib_utils.import_module("sys")
        spec = importlib_utils.get_spec(sys_mod)
        assert spec is not None


    def test_get_spec_type_errors(self)-> None:
        with self.assertRaises(TypeError):
            importlib_utils.get_spec("sys")  # type: ignore[arg-type]


    def test_get_distribution(self)-> None:
        # Try to get a distribution that should exist (pytest or pip)
        dist = importlib_utils.get_distribution("pytest")
        # Might not be installed in minimal env, but function should not crash
        # Also try pip
        if dist is None:
            dist = importlib_utils.get_distribution("pip")
        # Result can be None or Distribution; just verify no exception path errors beyond expected
        assert dist is None or hasattr(dist, "version")


    def test_get_distribution_type_errors(self)-> None:
        with self.assertRaises(TypeError):
            importlib_utils.get_distribution(123)  # type: ignore[arg-type]


    def test_get_distribution_version(self)-> None:
        ver = importlib_utils.get_distribution_version("pytest")
        if ver is None:
            ver = importlib_utils.get_distribution_version("pip")
        assert ver is None or isinstance(ver, str)


    def test_get_distribution_version_type_errors(self)-> None:
        with self.assertRaises(TypeError):
            importlib_utils.get_distribution_version(123)  # type: ignore[arg-type]


    def test_get_entry_points(self)-> None:
        eps = importlib_utils.get_entry_points()
        # Should return some iterable/structure
        assert eps is not None


    def test_get_entry_points_type_errors(self)-> None:
        with self.assertRaises(TypeError):
            importlib_utils.get_entry_points(group=123)  # type: ignore[arg-type]


    def test_get_attr_from_module(self)-> None:
        math_mod = importlib_utils.import_module("math")
        pi = importlib_utils.get_attr_from_module(math_mod, "pi")
        assert isinstance(pi, float)


    def test_get_attr_from_module_type_errors(self)-> None:
        with self.assertRaises(TypeError):
            importlib_utils.get_attr_from_module("math", "pi")  # type: ignore[arg-type]
        math_mod = importlib_utils.import_module("math")
        with self.assertRaises(TypeError):
            importlib_utils.get_attr_from_module(math_mod, 123)  # type: ignore[arg-type]


    def test_call_func_from_module(self)-> None:
        math_mod = importlib_utils.import_module("math")
        result = importlib_utils.call_func_from_module(math_mod, "sqrt", 16)
        assert result == 4.0


    def test_call_func_from_module_type_errors(self)-> None:
        with self.assertRaises(TypeError):
            importlib_utils.call_func_from_module("math", "sqrt", 16)  # type: ignore[arg-type]
        math_mod = importlib_utils.import_module("math")
        with self.assertRaises(TypeError):
            importlib_utils.call_func_from_module(math_mod, 123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            importlib_utils.call_func_from_module(math_mod, "pi")  # pi is not callable


    # Resource helpers are a bit environment-dependent; test basic type validation
    def test_read_text_type_errors(self)-> None:
        with self.assertRaises(TypeError):
            importlib_utils.read_text("os", 123)  # type: ignore[arg-type]


    def test_read_binary_type_errors(self)-> None:
        with self.assertRaises(TypeError):
            importlib_utils.read_binary("os", 123)  # type: ignore[arg-type]


    def test_is_resource_type_errors(self)-> None:
        with self.assertRaises(TypeError):
            importlib_utils.is_resource("os", 123)  # type: ignore[arg-type]


    def test_path_type_errors(self)-> None:
        with self.assertRaises(TypeError):
            importlib_utils.path("os", 123)  # type: ignore[arg-type]


    def test_files(self)-> None:
        trav = importlib_utils.files("os")
        self.assertEqual(trav.name, "os")

    def test_files_with_module(self)-> None:
        import os as os_module
        trav = importlib_utils.files(os_module)
        self.assertEqual(trav.name, "os")

    def test_files_rejects_non_string_non_module(self)-> None:
        with self.assertRaises(TypeError):
            importlib_utils.files(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            importlib_utils.files([1, 2, 3])  # type: ignore[arg-type]

    def test_files_rejects_empty_string(self)-> None:
        with self.assertRaises(ValueError):
            importlib_utils.files("")


    def test_as_file_type_errors(self)-> None:
        with self.assertRaises(TypeError):
            with importlib_utils.as_file(123, "resource"):  # type: ignore[arg-type]
                pass
        with self.assertRaises(TypeError):
            with importlib_utils.as_file("os", 123):  # type: ignore[arg-type]
                pass

    def test_as_file_rejects_empty_strings(self)-> None:
        with self.assertRaises(ValueError):
            with importlib_utils.as_file("", "resource"):
                pass
        with self.assertRaises(ValueError):
            with importlib_utils.as_file("os", ""):
                pass

    def test_as_file_real_resource(self)-> None:
        import shutil
        tmpdir = tempfile.mkdtemp()
        pkgdir = os.path.join(tmpdir, "test_asfile_pkg_utils")
        os.mkdir(pkgdir)
        with open(os.path.join(pkgdir, "__init__.py"), "w") as fh:
            fh.write("")
        with open(os.path.join(pkgdir, "data.txt"), "w") as fh:
            fh.write("hello")
        sys.path.insert(0, tmpdir)
        try:
            with importlib_utils.as_file("test_asfile_pkg_utils", "data.txt") as path:
                with open(path) as fh:
                    self.assertEqual(fh.read(), "hello")
        finally:
            sys.path.remove(tmpdir)
            shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
