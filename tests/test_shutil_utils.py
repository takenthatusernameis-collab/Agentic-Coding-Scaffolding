"""Tests for shutil_utils module."""

import io
import os
import stat
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from shutil_utils import (
    chown,
    copy,
    copy2,
    copy_file,
    copy_tree,
    copyfile,
    copyfileobj,
    copymode,
    copystat,
    disk_usage,
    get_archive_formats,
    get_terminal_size,
    get_unpack_formats,
    ignore_patterns,
    make_archive,
    move,
    register_archive_format,
    register_unpack_format,
    remove_tree,
    samefile,
    unpack_archive,
    unregister_archive_format,
    unregister_unpack_format,
    which,
)


class TestShutilUtils(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.mkdtemp()
        self.src = Path(self.temp_dir) / "src"
        self.dst = Path(self.temp_dir) / "dst"
        self.src.mkdir()
        self.dst.mkdir()

    def tearDown(self) -> None:
        import shutil

        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_copy_file(self) -> None:
        (self.src / "a.txt").write_text("hello")
        result = copy_file(self.src / "a.txt", self.dst / "a.txt")
        self.assertTrue(Path(result).exists())
        self.assertEqual(Path(result).read_text(), "hello")

    def test_copy(self) -> None:
        (self.src / "a.txt").write_text("hello")
        result = copy(self.src / "a.txt", self.dst / "a.txt")
        self.assertTrue(Path(result).exists())
        self.assertEqual(Path(result).read_text(), "hello")

    def test_copy2(self) -> None:
        (self.src / "a.txt").write_text("hello")
        result = copy2(self.src / "a.txt", self.dst / "a.txt")
        self.assertTrue(Path(result).exists())
        self.assertEqual(Path(result).read_text(), "hello")

    def test_copyfile(self) -> None:
        (self.src / "a.txt").write_text("hello")
        result = copyfile(self.src / "a.txt", self.dst / "a.txt")
        self.assertTrue(Path(result).exists())
        self.assertEqual(Path(result).read_text(), "hello")

    def test_copy_tree(self) -> None:
        (self.src / "a.txt").write_text("hello")
        result = copy_tree(self.src, self.dst)
        self.assertTrue(Path(result).exists())
        self.assertTrue((self.dst / "a.txt").exists())

    def test_move(self) -> None:
        (self.src / "a.txt").write_text("hello")
        result = move(self.src / "a.txt", self.dst / "a.txt")
        self.assertTrue(Path(result).exists())
        self.assertFalse((self.src / "a.txt").exists())

    def test_remove_tree(self) -> None:
        d = Path(self.temp_dir) / "removeme"
        d.mkdir()
        (d / "f.txt").write_text("x")
        remove_tree(d)
        self.assertFalse(d.exists())

    def test_disk_usage(self) -> None:
        usage = disk_usage(self.temp_dir)
        self.assertTrue(hasattr(usage, "total"))

    def test_make_unpack_archive(self) -> None:
        (self.src / "a.txt").write_text("hello")
        base = Path(self.temp_dir) / "archive"
        path = make_archive(base, "zip", self.src)
        self.assertTrue(Path(path).exists())
        extract = Path(self.temp_dir) / "extracted"
        extract.mkdir()
        unpack_archive(path, extract)
        self.assertTrue((extract / "a.txt").exists())

    def test_which(self) -> None:
        self.assertIsNotNone(which("python3"))
        self.assertIsNone(which("definitely-not-a-command-xyz"))

    def test_samefile(self) -> None:
        f = self.src / "a.txt"
        f.write_text("hello")
        self.assertTrue(samefile(f, self.src / "a.txt"))
        other = self.src / "b.txt"
        other.write_text("world")
        self.assertFalse(samefile(f, other))

    def test_samefile_type_errors(self) -> None:
        f = self.src / "a.txt"
        f.write_text("hello")
        with self.assertRaises(TypeError):
            samefile(123, f)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            samefile(f, 123)  # type: ignore[arg-type]

    def test_samefile_missing(self) -> None:
        f = self.src / "a.txt"
        f.write_text("hello")
        with self.assertRaises(FileNotFoundError):
            samefile(f, self.src / "missing.txt")

    def test_get_archive_formats(self) -> None:
        formats = get_archive_formats()
        names = [name for name, _ in formats]
        self.assertIn("zip", names)
        for name, description in formats:
            self.assertIsInstance(name, str)
            self.assertIsInstance(description, str)

    def test_get_unpack_formats(self) -> None:
        formats = get_unpack_formats()
        names = [name for name, _, _ in formats]
        self.assertIn("zip", names)
        for name, extensions, description in formats:
            self.assertIsInstance(name, str)
            self.assertIsInstance(extensions, list)
            self.assertIsInstance(description, str)

    def test_copystat(self) -> None:
        src = self.src / "src.txt"
        dst = self.dst / "dst.txt"
        src.write_text("source")
        dst.write_text("destination")
        src.chmod(0o600)
        copystat(src, dst)
        self.assertEqual(stat.S_IMODE(src.stat().st_mode), stat.S_IMODE(dst.stat().st_mode))
        # Contents are left untouched.
        self.assertEqual(dst.read_text(), "destination")

    def test_copystat_type_errors(self) -> None:
        src = self.src / "src.txt"
        src.write_text("x")
        with self.assertRaises(TypeError):
            copystat(123, self.dst / "dst.txt")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            copystat(src, 123)  # type: ignore[arg-type]

    def test_copystat_missing_source(self) -> None:
        with self.assertRaises(FileNotFoundError):
            copystat(self.src / "missing.txt", self.dst / "dst.txt")

    def test_copymode(self) -> None:
        src = self.src / "src.txt"
        dst = self.dst / "dst.txt"
        src.write_text("source")
        dst.write_text("destination")
        src.chmod(0o600)
        dst.chmod(0o644)
        copymode(src, dst)
        # Only the permission bits are copied; contents are left untouched.
        self.assertEqual(stat.S_IMODE(dst.stat().st_mode), stat.S_IMODE(src.stat().st_mode))
        self.assertEqual(dst.read_text(), "destination")

    def test_copymode_type_errors(self) -> None:
        src = self.src / "src.txt"
        src.write_text("x")
        with self.assertRaises(TypeError):
            copymode(123, self.dst / "dst.txt")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            copymode(src, 123)  # type: ignore[arg-type]

    def test_copymode_missing_source(self) -> None:
        with self.assertRaises(FileNotFoundError):
            copymode(self.src / "missing.txt", self.dst / "dst.txt")

    def test_copyfileobj(self) -> None:
        src = io.BytesIO(b"hello world")
        dst = io.BytesIO()
        copyfileobj(src, dst)
        self.assertEqual(dst.getvalue(), b"hello world")

    def test_copyfileobj_with_length(self) -> None:
        src = io.BytesIO(b"0123456789")
        dst = io.BytesIO()
        copyfileobj(src, dst, length=3)
        self.assertEqual(dst.getvalue(), b"0123456789")

    def test_copyfileobj_type_errors(self) -> None:
        src = io.BytesIO(b"x")
        dst = io.BytesIO()
        with self.assertRaises(TypeError):
            copyfileobj(object(), dst)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            copyfileobj(src, object())  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            copyfileobj(src, dst, length="3")  # type: ignore[arg-type]

    def test_copyfileobj_negative_length(self) -> None:
        src = io.BytesIO(b"x")
        dst = io.BytesIO()
        with self.assertRaises(ValueError):
            copyfileobj(src, dst, length=-1)

    def test_chown_noop_raises(self) -> None:
        f = self.src / "owned.txt"
        f.write_text("x")
        # shutil.chown requires at least one of user/group to be set.
        with self.assertRaises(ValueError):
            chown(f)
        self.assertTrue(f.exists())

    def test_chown_type_errors(self) -> None:
        f = self.src / "owned.txt"
        f.write_text("x")
        with self.assertRaises(TypeError):
            chown(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            chown(f, user=1.5)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            chown(f, group=1.5)  # type: ignore[arg-type]

    def test_chown_missing_path(self) -> None:
        with self.assertRaises(FileNotFoundError):
            chown(self.src / "missing.txt")

    def test_ignore_patterns_callable_matches(self) -> None:
        ignore = ignore_patterns("*.tmp", "__pycache__")
        matched = ignore(str(self.src), ["keep.txt", "drop.tmp", "__pycache__"])
        self.assertEqual(matched, {"drop.tmp", "__pycache__"})

    def test_ignore_patterns_type_error(self) -> None:
        with self.assertRaises(TypeError):
            ignore_patterns("*.tmp", 123)  # type: ignore[arg-type]

    def test_ignore_patterns_with_copy_tree(self) -> None:
        (self.src / "keep.txt").write_text("x")
        (self.src / "drop.tmp").write_text("x")
        copy_tree(self.src, self.dst, ignore=ignore_patterns("*.tmp"))
        self.assertTrue((self.dst / "keep.txt").exists())
        self.assertFalse((self.dst / "drop.tmp").exists())


class TestGetTerminalSize(unittest.TestCase):
    def test_returns_terminal_size(self):
        size = get_terminal_size()
        self.assertIsInstance(size, os.terminal_size)
        self.assertGreater(size.columns, 0)
        self.assertGreater(size.lines, 0)

    def test_uses_fallback_when_not_a_tty(self):
        with mock.patch("shutil.get_terminal_size", return_value=os.terminal_size((100, 40))):
            size = get_terminal_size()
            self.assertEqual(size.columns, 100)
            self.assertEqual(size.lines, 40)

    def test_explicit_fallback_passed_through(self):
        with mock.patch(
            "shutil.get_terminal_size",
            return_value=os.terminal_size((132, 50)),
        ) as mocked:
            size = get_terminal_size((132, 50))
            mocked.assert_called_once_with(fallback=(132, 50))
            self.assertEqual(size.columns, 132)
            self.assertEqual(size.lines, 50)

    def test_type_error_bad_fallback(self):
        with self.assertRaises(TypeError):
            get_terminal_size("80x24")  # type: ignore[arg-type]

    def test_type_error_short_fallback(self):
        with self.assertRaises(TypeError):
            get_terminal_size((80,))  # type: ignore[arg-type]

    def test_type_error_bool_fallback(self):
        with self.assertRaises(TypeError):
            get_terminal_size((True, 24))  # type: ignore[arg-type]


class TestArchiveFormatRegistration(unittest.TestCase):
    def tearDown(self) -> None:
        # Leave the archive registry clean even if a test fails mid-registration.
        for name in ("kilo_test_reg", "kilo_test_reg2"):
            try:
                unregister_archive_format(name)
            except KeyError:
                pass

    def test_register_and_unregister_round_trip(self):
        def make_kilo_archive(base_name, root_dir, **kwargs):
            path = base_name + ".kilo"
            with open(path, "w") as f:
                f.write("kilo archive")
            return path

        register_archive_format("kilo_test_reg", make_kilo_archive,
                                description="Kilo test archive")
        try:
            self.assertTrue(
                any(name == "kilo_test_reg" for name, _ in get_archive_formats())
            )
            unregister_archive_format("kilo_test_reg")
        finally:
            try:
                unregister_archive_format("kilo_test_reg")
            except KeyError:
                pass
        self.assertFalse(
            any(name == "kilo_test_reg" for name, _ in get_archive_formats())
        )

    def test_register_type_errors(self):
        def make_kilo_archive(base_name, root_dir, **kwargs):
            return base_name + ".kilo"

        with self.assertRaises(TypeError):
            register_archive_format(123, make_kilo_archive)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            register_archive_format("", make_kilo_archive)
        with self.assertRaises(TypeError):
            register_archive_format("kilo_test_reg", 123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            register_archive_format("kilo_test_reg", make_kilo_archive,
                                    extra_args="not-a-sequence")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            register_archive_format("kilo_test_reg", make_kilo_archive,
                                    extra_args=[("a", 1), "not-a-pair"])
        with self.assertRaises(TypeError):
            register_archive_format("kilo_test_reg", make_kilo_archive,
                                    description=123)  # type: ignore[arg-type]

    def test_register_extra_args_validation(self):
        def make_kilo_archive(base_name, root_dir, **kwargs):
            return base_name + ".kilo"

        # Valid extra_args forms are accepted.
        register_archive_format("kilo_test_reg", make_kilo_archive,
                                extra_args=[("compression", 9)])
        try:
            self.assertTrue(
                any(name == "kilo_test_reg" for name, _ in get_archive_formats())
            )
        finally:
            try:
                unregister_archive_format("kilo_test_reg")
            except KeyError:
                pass
        self.assertFalse(
            any(name == "kilo_test_reg" for name, _ in get_archive_formats())
        )

    def test_unregister_type_error(self):
        with self.assertRaises(TypeError):
            unregister_archive_format(123)  # type: ignore[arg-type]

    def test_unregister_unknown_raises_key_error(self):
        with self.assertRaises(KeyError):
            unregister_archive_format("definitely-not-a-kilo-format")


class TestUnpackFormatRegistration(unittest.TestCase):
    def tearDown(self) -> None:
        # Leave the unpack registry clean even if a test fails mid-registration.
        for name in ("kilo_test_unpack", "kilo_test_unpack2"):
            try:
                unregister_unpack_format(name)
            except KeyError:
                pass

    def test_register_and_unregister_round_trip(self):
        def unpack_kilo_archive(filename, extract_dir, **kwargs):
            path = Path(extract_dir) / "unpacked.txt"
            _ = path.write_text("kilo unpacked")

        register_unpack_format("kilo_test_unpack", [".kilo"], unpack_kilo_archive,
                               description="Kilo test unpack")
        try:
            self.assertTrue(
                any(name == "kilo_test_unpack" for name, _, _ in get_unpack_formats())
            )
            unregister_unpack_format("kilo_test_unpack")
        finally:
            try:
                unregister_unpack_format("kilo_test_unpack")
            except KeyError:
                pass
        self.assertFalse(
            any(name == "kilo_test_unpack" for name, _, _ in get_unpack_formats())
        )

    def test_register_type_errors(self):
        def unpack_kilo_archive(filename, extract_dir, **kwargs):
            return None

        with self.assertRaises(TypeError):
            register_unpack_format(123, [".kilo"], unpack_kilo_archive)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            register_unpack_format("", [".kilo"], unpack_kilo_archive)
        with self.assertRaises(TypeError):
            register_unpack_format("kilo_test_unpack", "not-a-sequence", unpack_kilo_archive)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            register_unpack_format("kilo_test_unpack", [123], unpack_kilo_archive)
        with self.assertRaises(TypeError):
            register_unpack_format("kilo_test_unpack", [".kilo"], 123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            register_unpack_format("kilo_test_unpack", [".kilo"], unpack_kilo_archive,
                                   extra_args="not-a-sequence")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            register_unpack_format("kilo_test_unpack", [".kilo"], unpack_kilo_archive,
                                   extra_args=[("a", 1), "not-a-pair"])
        with self.assertRaises(TypeError):
            register_unpack_format("kilo_test_unpack", [".kilo"], unpack_kilo_archive,
                                   description=123)  # type: ignore[arg-type]

    def test_register_extra_args_validation(self):
        def unpack_kilo_archive(filename, extract_dir, **kwargs):
            return None

        # Valid extra_args forms are accepted.
        register_unpack_format("kilo_test_unpack", [".kilo"], unpack_kilo_archive,
                               extra_args=[("compression", 9)])
        try:
            self.assertTrue(
                any(name == "kilo_test_unpack" for name, _, _ in get_unpack_formats())
            )
        finally:
            try:
                unregister_unpack_format("kilo_test_unpack")
            except KeyError:
                pass
        self.assertFalse(
            any(name == "kilo_test_unpack" for name, _, _ in get_unpack_formats())
        )

    def test_unregister_type_error(self):
        with self.assertRaises(TypeError):
            unregister_unpack_format(123)  # type: ignore[arg-type]

    def test_unregister_unknown_raises_key_error(self):
        with self.assertRaises(KeyError):
            unregister_unpack_format("definitely-not-a-kilo-unpack-format")
