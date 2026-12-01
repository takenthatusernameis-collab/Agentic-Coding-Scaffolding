"""Tests for shutil_utils module."""

import stat
import tempfile
import unittest
from pathlib import Path

from shutil_utils import (
    copy_file,
    copy_tree,
    copystat,
    disk_usage,
    get_archive_formats,
    get_unpack_formats,
    make_archive,
    move,
    remove_tree,
    samefile,
    unpack_archive,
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
