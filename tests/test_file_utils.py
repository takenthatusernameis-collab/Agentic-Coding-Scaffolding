"""Tests for file_utils module."""

import tempfile
import unittest
from pathlib import Path

from file_utils import (
    append_text,
    copy_file,
    delete_file,
    ensure_dir,
    file_exists,
    get_file_atime,
    get_file_ctime,
    get_file_mtime,
    get_file_size,
    list_files,
    move_file,
    read_bytes,
    read_json,
    read_lines,
    read_text,
    write_bytes,
    write_json,
    write_lines,
    write_text,
)


class TestFileUtils(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self) -> None:
        import shutil

        shutil.rmtree(self.temp_dir)

    def test_read_write_text(self) -> None:
        file_path = Path(self.temp_dir) / "test.txt"
        content = "Hello, World!"
        write_text(file_path, content)
        self.assertTrue(file_path.exists())
        self.assertEqual(read_text(file_path), content)

    def test_read_write_json(self) -> None:
        file_path = Path(self.temp_dir) / "test.json"
        data = {"name": "test", "value": 42}
        write_json(file_path, data)
        self.assertTrue(file_path.exists())
        result = read_json(file_path)
        self.assertEqual(result, data)

    def test_ensure_dir(self) -> None:
        dir_path = Path(self.temp_dir) / "nested" / "dir"
        result = ensure_dir(dir_path)
        self.assertTrue(dir_path.exists())
        self.assertTrue(dir_path.is_dir())
        self.assertEqual(result, dir_path)

    def test_list_files(self) -> None:
        temp_path = Path(self.temp_dir)
        (temp_path / "file1.txt").write_text("1")
        (temp_path / "file2.py").write_text("2")
        (temp_path / "subdir").mkdir()
        (temp_path / "subdir" / "file3.txt").write_text("3")

        files = list_files(temp_path)
        self.assertEqual(len(files), 2)

        txt_files = list_files(temp_path, pattern="*.txt")
        self.assertEqual(len(txt_files), 1)

        all_files = list_files(temp_path, recursive=True)
        self.assertEqual(len(all_files), 3)

    def test_copy_file(self) -> None:
        src = Path(self.temp_dir) / "src.txt"
        dst = Path(self.temp_dir) / "copy" / "dst.txt"
        src.write_text("hello")
        copy_file(src, dst)
        self.assertTrue(dst.exists())
        self.assertEqual(dst.read_text(), "hello")

    def test_move_file(self) -> None:
        src = Path(self.temp_dir) / "src.txt"
        dst = Path(self.temp_dir) / "move" / "dst.txt"
        src.write_text("moved content")
        move_file(src, dst)
        self.assertTrue(dst.exists())
        self.assertEqual(dst.read_text(), "moved content")
        self.assertFalse(src.exists())

    def test_delete_file(self) -> None:
        file_path = Path(self.temp_dir) / "to_delete.txt"
        file_path.write_text("delete me")
        self.assertTrue(file_path.exists())
        delete_file(file_path)
        self.assertFalse(file_path.exists())
        # Should not raise when deleting non-existent file
        delete_file(file_path)

    def test_file_exists(self) -> None:
        file_path = Path(self.temp_dir) / "exists.txt"
        self.assertFalse(file_exists(file_path))
        file_path.write_text("x")
        self.assertTrue(file_exists(file_path))
        # Accepts str paths too
        self.assertTrue(file_exists(str(file_path)))
        # Directories report as existing
        self.assertTrue(file_exists(self.temp_dir))

    def test_get_file_size(self) -> None:
        file_path = Path(self.temp_dir) / "sized.txt"
        file_path.write_text("12345")
        self.assertEqual(get_file_size(file_path), 5)
        # Empty file has size 0
        empty = Path(self.temp_dir) / "empty.txt"
        empty.write_text("")
        self.assertEqual(get_file_size(empty), 0)

    def test_append_text(self) -> None:
        file_path = Path(self.temp_dir) / "append.txt"
        append_text(file_path, "one")
        append_text(file_path, "two")
        self.assertEqual(read_text(file_path), "onetwo")
        # Accepts str paths too.
        str_path = str(Path(self.temp_dir) / "append_str.txt")
        append_text(str_path, "x")
        append_text(str_path, "y")
        self.assertEqual(read_text(str_path), "xy")

    def test_append_text_creates_parent_dirs(self) -> None:
        file_path = Path(self.temp_dir) / "nested" / "dir" / "append.txt"
        append_text(file_path, "content")
        self.assertTrue(file_path.exists())
        self.assertEqual(read_text(file_path), "content")

    def test_read_write_lines(self) -> None:
        file_path = Path(self.temp_dir) / "lines.txt"
        write_lines(file_path, ["first", "second", "third"])
        self.assertTrue(file_path.exists())
        self.assertEqual(read_lines(file_path), ["first", "second", "third"])
        # Accepts str paths too.
        str_path = str(Path(self.temp_dir) / "lines_str.txt")
        write_lines(str_path, ["x", "y"])
        self.assertEqual(read_lines(str_path), ["x", "y"])
        # Empty list yields an empty file.
        empty = Path(self.temp_dir) / "empty.txt"
        write_lines(empty, [])
        self.assertEqual(read_lines(empty), [])

    def test_read_write_lines_creates_parent_dirs(self) -> None:
        file_path = Path(self.temp_dir) / "nested" / "dir" / "lines.txt"
        write_lines(file_path, ["nested line"])
        self.assertTrue(file_path.exists())
        self.assertEqual(read_lines(file_path), ["nested line"])

    def test_read_write_bytes(self) -> None:
        file_path = Path(self.temp_dir) / "data.bin"
        data = b"\x00\x01\x02binary"
        write_bytes(file_path, data)
        self.assertTrue(file_path.exists())
        self.assertEqual(read_bytes(file_path), data)
        # Accepts str paths too.
        str_path = str(Path(self.temp_dir) / "data_str.bin")
        write_bytes(str_path, b"bytes")
        self.assertEqual(read_bytes(str_path), b"bytes")

    def test_write_bytes_creates_parent_dirs(self) -> None:
        file_path = Path(self.temp_dir) / "nested" / "dir" / "data.bin"
        write_bytes(file_path, b"nested bytes")
        self.assertTrue(file_path.exists())
        self.assertEqual(read_bytes(file_path), b"nested bytes")

    def test_get_file_mtime(self) -> None:
        import time

        file_path = Path(self.temp_dir) / "mtime.txt"
        file_path.write_text("hello")
        mtime = get_file_mtime(file_path)
        self.assertIsInstance(mtime, float)
        # A freshly written file's mtime is within a minute of now.
        self.assertLess(abs(mtime - time.time()), 60)
        # Accepts str paths too.
        self.assertEqual(get_file_mtime(str(file_path)), mtime)

    def test_get_file_atime(self) -> None:
        import time

        file_path = Path(self.temp_dir) / "atime.txt"
        file_path.write_text("hello")
        atime = get_file_atime(file_path)
        self.assertIsInstance(atime, float)
        # A freshly written file's atime is within a minute of now.
        self.assertLess(abs(atime - time.time()), 60)
        # Accepts str paths too.
        self.assertEqual(get_file_atime(str(file_path)), atime)

    def test_get_file_ctime(self) -> None:
        import time

        file_path = Path(self.temp_dir) / "ctime.txt"
        file_path.write_text("hello")
        ctime = get_file_ctime(file_path)
        self.assertIsInstance(ctime, float)
        # A freshly written file's ctime is within a minute of now.
        self.assertLess(abs(ctime - time.time()), 60)
        # Accepts str paths too.
        self.assertEqual(get_file_ctime(str(file_path)), ctime)


class TestFileUtilsBoundary(unittest.TestCase):
    """Boundary and TypeError coverage for file_utils."""

    def setUp(self) -> None:
        import tempfile

        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self) -> None:
        import shutil

        shutil.rmtree(self.temp_dir)

    def test_read_text_missing_file(self) -> None:
        with self.assertRaises(FileNotFoundError):
            read_text(Path(self.temp_dir) / "missing.txt")

    def test_read_text_directory_raises(self) -> None:
        with self.assertRaises((IsADirectoryError, OSError)):
            read_text(self.temp_dir)

    def test_read_text_non_string_raises_typeerror(self) -> None:
        with self.assertRaises(TypeError):
            read_text(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            read_text(None)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            read_text([])  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            read_text({})  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            read_text(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            read_text(b"bytes")  # type: ignore[arg-type]

    def test_write_text_creates_nested_path(self) -> None:
        nested = Path(self.temp_dir) / "a" / "b" / "c.txt"
        write_text(nested, "deep")
        self.assertEqual(nested.read_text(), "deep")
        # Accepts Path objects as well
        nested2 = Path(self.temp_dir) / "x" / "y" / "z.txt"
        write_text(nested2, "")
        self.assertEqual(nested2.read_text(), "")

    def test_write_text_non_string_raises_typeerror(self) -> None:
        with self.assertRaises(TypeError):
            write_text(123, "x")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            write_text(None, "x")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            write_text([], "x")  # type: ignore[arg-type]

    def test_read_bytes_missing_file(self) -> None:
        with self.assertRaises(FileNotFoundError):
            read_bytes(Path(self.temp_dir) / "missing.bin")

    def test_read_bytes_non_string_raises_typeerror(self) -> None:
        with self.assertRaises(TypeError):
            read_bytes(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            read_bytes(None)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            read_bytes([])  # type: ignore[arg-type]

    def test_write_bytes_non_string_raises_typeerror(self) -> None:
        with self.assertRaises(TypeError):
            write_bytes(123, b"x")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            write_bytes(None, b"x")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            write_bytes([], b"x")  # type: ignore[arg-type]

    def test_write_bytes_non_bytes_raises_typeerror(self) -> None:
        with self.assertRaises(TypeError):
            write_bytes(Path(self.temp_dir) / "x.bin", "not bytes")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            write_bytes(Path(self.temp_dir) / "x.bin", 123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            write_bytes(Path(self.temp_dir) / "x.bin", None)  # type: ignore[arg-type]

    def test_append_text_non_string_raises_typeerror(self) -> None:
        with self.assertRaises(TypeError):
            append_text(123, "x")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            append_text(None, "x")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            append_text([], "x")  # type: ignore[arg-type]

    def test_read_lines_missing_file(self) -> None:
        with self.assertRaises(FileNotFoundError):
            read_lines(Path(self.temp_dir) / "missing.txt")

    def test_read_lines_non_string_raises_typeerror(self) -> None:
        with self.assertRaises(TypeError):
            read_lines(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            read_lines(None)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            read_lines([])  # type: ignore[arg-type]

    def test_write_lines_non_string_raises_typeerror(self) -> None:
        with self.assertRaises(TypeError):
            write_lines(123, ["x"])  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            write_lines(None, ["x"])  # type: ignore[arg-type]

    def test_write_lines_non_list_raises_typeerror(self) -> None:
        with self.assertRaises(TypeError):
            write_lines(Path(self.temp_dir) / "x.txt", "not a list")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            write_lines(Path(self.temp_dir) / "x.txt", None)  # type: ignore[arg-type]

    def test_write_lines_non_string_element_raises_typeerror(self) -> None:
        with self.assertRaises(TypeError):
            write_lines(Path(self.temp_dir) / "x.txt", ["ok", 1])  # type: ignore[list-item]
        with self.assertRaises(TypeError):
            write_lines(Path(self.temp_dir) / "x.txt", ["ok", None])  # type: ignore[list-item]

    def test_read_json_missing_file(self) -> None:
        with self.assertRaises(FileNotFoundError):
            read_json(Path(self.temp_dir) / "missing.json")

    def test_read_json_invalid_json(self) -> None:
        import json

        bad = Path(self.temp_dir) / "bad.json"
        bad.write_text("{not json")
        with self.assertRaises(json.JSONDecodeError):
            read_json(bad)

    def test_read_json_non_string_raises_typeerror(self) -> None:
        with self.assertRaises(TypeError):
            read_json(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            read_json(None)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            read_json({})  # type: ignore[arg-type]

    def test_write_json_non_string_raises_typeerror(self) -> None:
        with self.assertRaises(TypeError):
            write_json(123, {})  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            write_json(None, {})  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            write_json([], {})  # type: ignore[arg-type]

    def test_write_json_round_trip(self) -> None:
        path = Path(self.temp_dir) / "data.json"
        data = {"unicode": "héllo", "list": [1, 2, 3]}
        write_json(path, data)
        self.assertEqual(read_json(path), data)
        # Write empty dict
        path2 = Path(self.temp_dir) / "empty.json"
        write_json(path2, {})
        self.assertEqual(read_json(path2), {})
        # Write list
        path3 = Path(self.temp_dir) / "list.json"
        write_json(path3, [1, "a", None])
        self.assertEqual(read_json(path3), [1, "a", None])

    def test_ensure_dir_existing(self) -> None:
        result = ensure_dir(self.temp_dir)
        self.assertEqual(result, Path(self.temp_dir))
        # Already exists nested dir
        existing = Path(self.temp_dir) / "exists"
        existing.mkdir()
        result2 = ensure_dir(existing)
        self.assertTrue(result2.is_dir())

    def test_ensure_dir_non_string_raises_typeerror(self) -> None:
        with self.assertRaises(TypeError):
            ensure_dir(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            ensure_dir(None)  # type: ignore[arg-type]

    def test_list_files_missing_dir(self) -> None:
        with self.assertRaises(FileNotFoundError):
            list_files(Path(self.temp_dir) / "nope")

    def test_list_files_not_a_dir(self) -> None:
        file_path = Path(self.temp_dir) / "file.txt"
        file_path.write_text("x")
        with self.assertRaises(ValueError):
            list_files(file_path)

    def test_list_files_non_string_raises_typeerror(self) -> None:
        with self.assertRaises(TypeError):
            list_files(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            list_files(None)  # type: ignore[arg-type]

    def test_list_files_pattern_recursive(self) -> None:
        root = Path(self.temp_dir)
        (root / "a.txt").write_text("1")
        (root / "sub").mkdir()
        (root / "sub" / "b.txt").write_text("2")
        (root / "sub" / "c.py").write_text("3")

        self.assertEqual(len(list_files(root, recursive=True)), 3)
        self.assertEqual(len(list_files(root, "*.txt", recursive=True)), 2)
        self.assertEqual(len(list_files(root, "*.py", recursive=True)), 1)
        self.assertEqual(len(list_files(root, "*.py")), 0)

    def test_list_files_empty_dir(self) -> None:
        self.assertEqual(list_files(self.temp_dir), [])
        # With pattern
        self.assertEqual(list_files(self.temp_dir, pattern="*.txt"), [])

    def test_copy_file_missing_src(self) -> None:
        with self.assertRaises(FileNotFoundError):
            copy_file(Path(self.temp_dir) / "missing.txt", "dst.txt")

    def test_copy_file_non_string_raises_typeerror(self) -> None:
        with self.assertRaises(TypeError):
            copy_file(123, "x")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            copy_file("x", 123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            copy_file(None, "x")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            copy_file("x", None)  # type: ignore[arg-type]

    def test_copy_file_overwrites(self) -> None:
        src = Path(self.temp_dir) / "src.txt"
        dst = Path(self.temp_dir) / "dst.txt"
        src.write_text("original")
        copy_file(src, dst)
        dst.write_text("changed")
        copy_file(src, dst)
        self.assertEqual(dst.read_text(), "original")

    def test_move_file_missing_src(self) -> None:
        with self.assertRaises(FileNotFoundError):
            move_file(Path(self.temp_dir) / "missing.txt", "dst.txt")

    def test_move_file_non_string_raises_typeerror(self) -> None:
        with self.assertRaises(TypeError):
            move_file(123, "x")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            move_file("x", 123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            move_file(None, "x")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            move_file("x", None)  # type: ignore[arg-type]

    def test_delete_file_non_string_raises_typeerror(self) -> None:
        with self.assertRaises(TypeError):
            delete_file(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            delete_file(None)  # type: ignore[arg-type]

    def test_file_exists_non_string_raises_typeerror(self) -> None:
        with self.assertRaises(TypeError):
            file_exists(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            file_exists(None)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            file_exists([])  # type: ignore[arg-type]

    def test_get_file_size_missing_file(self) -> None:
        with self.assertRaises(FileNotFoundError):
            get_file_size(Path(self.temp_dir) / "missing.txt")

    def test_get_file_size_non_string_raises_typeerror(self) -> None:
        with self.assertRaises(TypeError):
            get_file_size(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            get_file_size(None)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            get_file_size({})  # type: ignore[arg-type]

    def test_get_file_mtime_missing_file(self) -> None:
        with self.assertRaises(FileNotFoundError):
            get_file_mtime(Path(self.temp_dir) / "missing.txt")

    def test_get_file_mtime_non_string_raises_typeerror(self) -> None:
        with self.assertRaises(TypeError):
            get_file_mtime(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            get_file_mtime(None)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            get_file_mtime([])  # type: ignore[arg-type]

    def test_get_file_mtime_reflects_rewrite(self) -> None:
        import time

        file_path = Path(self.temp_dir) / "rewrite.txt"
        file_path.write_text("first")
        first = get_file_mtime(file_path)
        # Force a distinct mtime on filesystems with coarse timestamp resolution.
        time.sleep(0.01)
        file_path.write_text("second")
        second = get_file_mtime(file_path)
        self.assertGreaterEqual(second, first)

    def test_get_file_atime_missing_file(self) -> None:
        with self.assertRaises(FileNotFoundError):
            get_file_atime(Path(self.temp_dir) / "missing.txt")

    def test_get_file_ctime_missing_file(self) -> None:
        with self.assertRaises(FileNotFoundError):
            get_file_ctime(Path(self.temp_dir) / "missing.txt")

    def test_get_file_atime_non_string_raises_typeerror(self) -> None:
        with self.assertRaises(TypeError):
            get_file_atime(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            get_file_atime(None)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            get_file_atime([])  # type: ignore[arg-type]

    def test_get_file_ctime_non_string_raises_typeerror(self) -> None:
        with self.assertRaises(TypeError):
            get_file_ctime(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            get_file_ctime(None)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            get_file_ctime({})  # type: ignore[arg-type]

    def test_delete_file_directory_is_noop(self) -> None:
        # delete_file only unlinks regular files; directories are left alone.
        sub = Path(self.temp_dir) / "subdir"
        sub.mkdir()
        delete_file(sub)
        self.assertTrue(sub.exists())

    def test_read_text_binary_roundtrip_text_mode(self) -> None:
        # utf-8 text with unicode
        p = Path(self.temp_dir) / "uni.txt"
        write_text(p, "café\n日本語")
        self.assertEqual(read_text(p), "café\n日本語")

    def test_write_text_empty_content(self) -> None:
        p = Path(self.temp_dir) / "empty.txt"
        write_text(p, "")
        self.assertEqual(p.read_text(encoding="utf-8"), "")
        self.assertEqual(read_text(p), "")

    def test_empty_string_path_behaviour(self) -> None:
        # Empty string path is not a valid path to a file/dir in expected cases
        with self.assertRaises((FileNotFoundError, IsADirectoryError, OSError, ValueError)):
            read_text("")
        # list_files("") resolves to current directory in this implementation
        res = list_files("")
        self.assertIsInstance(res, list)

    def test_list_files_accepts_path_object(self) -> None:
        root = Path(self.temp_dir)
        (root / "x.txt").write_text("x")
        files = list_files(root)
        self.assertEqual(len(files), 1)
        files2 = list_files(str(root))
        self.assertEqual(len(files2), 1)


if __name__ == "__main__":
    unittest.main()
