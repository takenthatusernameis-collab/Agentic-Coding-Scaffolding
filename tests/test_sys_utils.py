"""Unit tests for sys_utils module."""

import sys
import unittest

from sys_utils import (
    exc_info,
    get_argv,
    get_executable,
    get_frame_info,
    get_int_max_str_digits,
    get_path,
    get_platform,
    get_python_version,
    get_python_version_string,
    get_recursion_limit,
    get_refcount,
    get_stderr_encoding,
    get_stdin_encoding,
    get_stdout_encoding,
    getallocatedblocks,
    getdefaultencoding,
    getfilesystemencodeerrors,
    getfilesystemencoding,
    getprofile,
    getsizeof,
    getswitchinterval,
    gettrace,
    is_finalizing,
    is_interactive,
    set_int_max_str_digits,
    set_recursion_limit,
    setprofile,
    setswitchinterval,
    settrace,
)


class TestGetPythonVersion(unittest.TestCase):
    def test_get_python_version(self):
        version = get_python_version()
        self.assertIsInstance(version, dict)
        for key in ("major", "minor", "micro", "releaselevel", "serial"):
            self.assertIn(key, version)
        self.assertEqual(version["major"], sys.version_info.major)
        self.assertEqual(version["minor"], sys.version_info.minor)
        self.assertEqual(version["micro"], sys.version_info.micro)
        self.assertIsInstance(version["releaselevel"], str)
        self.assertIsInstance(version["serial"], int)


class TestGetPythonVersionString(unittest.TestCase):
    def test_get_python_version_string(self):
        version_string = get_python_version_string()
        self.assertIsInstance(version_string, str)
        self.assertTrue(version_string.startswith(sys.version.split(" ")[0]))


class TestGetExecutable(unittest.TestCase):
    def test_get_executable(self):
        executable = get_executable()
        self.assertIsInstance(executable, str)
        self.assertEqual(executable, sys.executable)


class TestGetArgv(unittest.TestCase):
    def test_get_argv(self):
        argv = get_argv()
        self.assertIsInstance(argv, list)
        for arg in argv:
            self.assertIsInstance(arg, str)
        self.assertEqual(argv, sys.argv)
        # Return a copy, not the live list
        self.assertIsNot(argv, sys.argv)


class TestGetPlatform(unittest.TestCase):
    def test_get_platform(self):
        platform = get_platform()
        self.assertIsInstance(platform, str)
        self.assertEqual(platform, sys.platform)


class TestGetPath(unittest.TestCase):
    def test_get_path(self):
        path = get_path()
        self.assertIsInstance(path, list)
        for entry in path:
            self.assertIsInstance(entry, str)
        self.assertEqual(path, sys.path)
        self.assertIsNot(path, sys.path)


class TestGetRecursionLimit(unittest.TestCase):
    def test_get_recursion_limit(self):
        limit = get_recursion_limit()
        self.assertIsInstance(limit, int)
        self.assertGreaterEqual(limit, 1)
        self.assertEqual(limit, sys.getrecursionlimit())


class TestSetRecursionLimit(unittest.TestCase):
    def test_set_recursion_limit(self):
        original = sys.getrecursionlimit()
        try:
            set_recursion_limit(100)
            self.assertEqual(sys.getrecursionlimit(), 100)
            self.assertEqual(get_recursion_limit(), 100)
        finally:
            sys.setrecursionlimit(original)

    def test_set_recursion_limit_invalid_type(self):
        with self.assertRaises(TypeError):
            set_recursion_limit("100")
        with self.assertRaises(TypeError):
            set_recursion_limit(100.0)
        with self.assertRaises(TypeError):
            set_recursion_limit(True)

    def test_set_recursion_limit_invalid_value(self):
        with self.assertRaises(ValueError):
            set_recursion_limit(0)
        with self.assertRaises(ValueError):
            set_recursion_limit(-1)


class TestGetStdoutEncoding(unittest.TestCase):
    def test_get_stdout_encoding(self):
        encoding = get_stdout_encoding()
        self.assertTrue(encoding is None or isinstance(encoding, str))


class TestGetStderrEncoding(unittest.TestCase):
    def test_get_stderr_encoding(self):
        encoding = get_stderr_encoding()
        self.assertTrue(encoding is None or isinstance(encoding, str))


class TestGetStdinEncoding(unittest.TestCase):
    def test_get_stdin_encoding(self):
        encoding = get_stdin_encoding()
        self.assertTrue(encoding is None or isinstance(encoding, str))


class TestIsInteractive(unittest.TestCase):
    def test_is_interactive(self):
        result = is_interactive()
        self.assertIsInstance(result, bool)


class TestGetFrameInfo(unittest.TestCase):
    def test_get_frame_info(self):
        def inner():
            return get_frame_info(0)

        info = inner()
        self.assertIsInstance(info, dict)
        for key in ("filename", "lineno", "function", "code_context", "index"):
            self.assertIn(key, info)
        self.assertEqual(info["function"], "inner")
        self.assertIsInstance(info["filename"], str)
        self.assertIsInstance(info["lineno"], int)

    def test_get_frame_info_invalid_type(self):
        with self.assertRaises(TypeError):
            get_frame_info("0")
        with self.assertRaises(TypeError):
            get_frame_info(True)

    def test_get_frame_info_negative_depth(self):
        with self.assertRaises(ValueError):
            get_frame_info(-1)

    def test_get_frame_info_deep_depth_raises_value_error(self):
        # The docstring documents IndexError, but sys._getframe raises
        # ValueError when the requested depth exceeds the call stack.
        with self.assertRaises(ValueError):
            get_frame_info(10000)


class TestGetRefcount(unittest.TestCase):
    def test_get_refcount(self):
        obj = object()
        count = get_refcount(obj)
        self.assertIsInstance(count, int)
        self.assertGreaterEqual(count, 1)


class TestGetSizeof(unittest.TestCase):
    def test_getsizeof_int(self):
        size = getsizeof(42)
        self.assertIsInstance(size, int)
        self.assertGreaterEqual(size, 0)
        self.assertEqual(size, sys.getsizeof(42))

    def test_getsizeof_str(self):
        size = getsizeof("hello")
        self.assertIsInstance(size, int)
        self.assertGreaterEqual(size, 0)
        self.assertEqual(size, sys.getsizeof("hello"))

    def test_getsizeof_list(self):
        size = getsizeof([1, 2, 3])
        self.assertIsInstance(size, int)
        self.assertGreaterEqual(size, 0)
        self.assertEqual(size, sys.getsizeof([1, 2, 3]))

    def test_getsizeof_dict(self):
        size = getsizeof({"a": 1})
        self.assertIsInstance(size, int)
        self.assertGreaterEqual(size, 0)
        self.assertEqual(size, sys.getsizeof({"a": 1}))

    def test_getsizeof_default_passed_through(self):
        self.assertEqual(getsizeof(object(), default=-1), sys.getsizeof(object(), -1))
        self.assertEqual(getsizeof(object(), default=0), sys.getsizeof(object(), 0))

    def test_getsizeof_default_none(self):
        size = getsizeof(42, default=None)
        self.assertIsInstance(size, int)
        self.assertGreaterEqual(size, 0)

    def test_getsizeof_invalid_default_type(self):
        with self.assertRaises(TypeError):
            getsizeof(42, default="not an int")
        with self.assertRaises(TypeError):
            getsizeof(42, default=True)
        with self.assertRaises(TypeError):
            getsizeof(42, default=3.14)


class TestGetFilesystemEncoding(unittest.TestCase):
    def test_getfilesystemencoding(self):
        encoding = getfilesystemencoding()
        self.assertIsInstance(encoding, str)
        self.assertGreater(len(encoding), 0)
        self.assertEqual(encoding, sys.getfilesystemencoding())

    def test_getfilesystemencodeerrors(self):
        handler = getfilesystemencodeerrors()
        self.assertIsInstance(handler, str)
        self.assertGreater(len(handler), 0)
        self.assertEqual(handler, sys.getfilesystemencodeerrors())

class TestGetDefaultEncoding(unittest.TestCase):
    def test_getdefaultencoding(self):
        encoding = getdefaultencoding()
        self.assertIsInstance(encoding, str)
        self.assertGreater(len(encoding), 0)
        self.assertEqual(encoding, sys.getdefaultencoding())


class TestGetAllocatedBlocks(unittest.TestCase):
    def test_getallocatedblocks(self):
        blocks = getallocatedblocks()
        self.assertIsInstance(blocks, int)
        self.assertGreaterEqual(blocks, 0)


class TestGetIntMaxStrDigits(unittest.TestCase):
    def test_get_int_max_str_digits(self):
        limit = get_int_max_str_digits()
        self.assertIsInstance(limit, int)
        self.assertGreaterEqual(limit, 0)
        self.assertEqual(limit, sys.get_int_max_str_digits())


class TestSetIntMaxStrDigits(unittest.TestCase):
    def test_set_int_max_str_digits(self):
        original = get_int_max_str_digits()
        try:
            set_int_max_str_digits(1000)
            self.assertEqual(get_int_max_str_digits(), 1000)
            self.assertEqual(get_int_max_str_digits(), sys.get_int_max_str_digits())
        finally:
            set_int_max_str_digits(original)

    def test_set_int_max_str_digits_validation(self):
        with self.assertRaises(TypeError):
            set_int_max_str_digits("1000")  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            set_int_max_str_digits(-1)


class TestExcInfo(unittest.TestCase):
    def test_exc_info_no_exception(self):
        self.assertEqual(exc_info(), (None, None, None))

    def test_exc_info_during_exception(self):
        try:
            1 / 0
        except ZeroDivisionError:
            exc_type, exc_value, tb = exc_info()
            self.assertIs(exc_type, ZeroDivisionError)
            self.assertIsInstance(exc_value, ZeroDivisionError)
        self.assertEqual(exc_info(), (None, None, None))


class TestSettraceGettrace(unittest.TestCase):
    def setUp(self):
        self.original = sys.gettrace()
        sys.settrace(None)

    def tearDown(self):
        sys.settrace(self.original)

    def test_settrace_and_gettrace(self):
        def tracer(frame, event, arg):
            return tracer

        self.assertIs(settrace(tracer), None)
        self.assertIs(gettrace(), tracer)
        # Returning the previous trace function restores it.
        self.assertIs(settrace(None), tracer)
        self.assertIs(gettrace(), None)

    def test_settrace_invalid_type(self):
        with self.assertRaises(TypeError):
            settrace("not callable")
        with self.assertRaises(TypeError):
            settrace(42)
        with self.assertRaises(TypeError):
            settrace(True)
        # None and callables are accepted.
        settrace(None)


class TestSetprofileGetprofile(unittest.TestCase):
    def setUp(self):
        self.original = sys.getprofile()
        sys.setprofile(None)

    def tearDown(self):
        sys.setprofile(self.original)

    def test_setprofile_and_getprofile(self):
        def profiler(frame, event, arg):
            return profiler

        self.assertIs(setprofile(profiler), None)
        self.assertIs(getprofile(), profiler)
        self.assertIs(setprofile(None), profiler)
        self.assertIs(getprofile(), None)

    def test_setprofile_invalid_type(self):
        with self.assertRaises(TypeError):
            setprofile("not callable")
        with self.assertRaises(TypeError):
            setprofile(3.14)
        with self.assertRaises(TypeError):
            setprofile(False)
        setprofile(None)


class TestGetSwitchInterval(unittest.TestCase):
    def test_getswitchinterval(self):
        interval = getswitchinterval()
        self.assertIsInstance(interval, float)
        self.assertGreater(interval, 0)
        self.assertEqual(interval, sys.getswitchinterval())


class TestSetSwitchInterval(unittest.TestCase):
    def setUp(self):
        self.original = sys.getswitchinterval()

    def tearDown(self):
        sys.setswitchinterval(self.original)

    def test_setswitchinterval(self):
        setswitchinterval(0.01)
        self.assertEqual(getswitchinterval(), 0.01)
        self.assertEqual(sys.getswitchinterval(), 0.01)

    def test_setswitchinterval_invalid_type(self):
        with self.assertRaises(TypeError):
            setswitchinterval("0.01")
        with self.assertRaises(TypeError):
            setswitchinterval(True)

    def test_setswitchinterval_invalid_value(self):
        with self.assertRaises(ValueError):
            setswitchinterval(0)
        with self.assertRaises(ValueError):
            setswitchinterval(-0.01)


class TestIsFinalizing(unittest.TestCase):
    def test_is_finalizing(self):
        result = is_finalizing()
        self.assertIsInstance(result, bool)
        self.assertEqual(result, sys.is_finalizing())


if __name__ == "__main__":
    unittest.main()
