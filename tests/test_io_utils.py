"""Tests for io_utils module."""

import tempfile
import unittest
from pathlib import Path

from io_utils import (
    append_bytes,
    append_text,
    atomic_write_text,
    count_lines,
    has_lines,
    iter_lines,
    read_bytes,
    read_lines,
    read_text,
    stream_copy,
    write_bytes,
    write_lines,
    write_text,
)


class TestReadWriteLines(unittest.TestCase):
    def test_write_and_read_lines(self):
        lines = ["alpha", "beta", "gamma"]
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            path = f.name
        try:
            write_lines(path, lines)
            self.assertEqual(read_lines(path), lines)
        finally:
            Path(path).unlink()

    def test_write_lines_creates_directories(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "nested" / "lines.txt"
            write_lines(path, ["a", "b"])
            self.assertTrue(path.exists())
            self.assertEqual(read_lines(path), ["a", "b"])

    def test_write_lines_invalid_type(self):
        with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as f:
            path = f.name
        try:
            with self.assertRaises(TypeError):
                write_lines(path, ["ok", 1])
        finally:
            Path(path).unlink()

    def test_append_text(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write("first\n")
            path = f.name
        try:
            append_text(path, "second\n")
            self.assertEqual(read_lines(path), ["first", "second"])
        finally:
            Path(path).unlink()

    def test_append_text_creates_file(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "new.txt"
            append_text(path, "hello\n")
            self.assertEqual(read_lines(path), ["hello"])

    def test_append_text_invalid_type(self):
        with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as f:
            path = f.name
        try:
            with self.assertRaises(TypeError):
                append_text(path, 123)
        finally:
            Path(path).unlink()


class TestAtomicWriteText(unittest.TestCase):
    def test_atomic_write_roundtrip(self):
        content = "atomic content"
        with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as f:
            path = f.name
        try:
            atomic_write_text(path, content)
            self.assertEqual(Path(path).read_text(encoding="utf-8"), content)
            siblings = list(Path(path).parent.glob(Path(path).name + ".*.tmp"))
            self.assertEqual(siblings, [])
        finally:
            Path(path).unlink()

    def test_atomic_write_creates_directories(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "nested" / "atomic.txt"
            atomic_write_text(path, "data")
            self.assertTrue(path.exists())
            self.assertEqual(path.read_text(encoding="utf-8"), "data")

    def test_atomic_write_invalid_type(self):
        with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as f:
            path = f.name
        try:
            with self.assertRaises(TypeError):
                atomic_write_text(path, 123)
        finally:
            Path(path).unlink()


class TestStreamCopy(unittest.TestCase):
    def test_stream_copy(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            src = Path(tmp_dir) / "src.bin"
            dst = Path(tmp_dir) / "dst.bin"
            data = bytes(range(256)) * 4
            src.write_bytes(data)
            copied = stream_copy(src, dst)
            self.assertEqual(copied, len(data))
            self.assertEqual(dst.read_bytes(), data)

    def test_stream_copy_creates_directories(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            src = Path(tmp_dir) / "src.bin"
            dst = Path(tmp_dir) / "nested" / "dst.bin"
            src.write_bytes(b"hello")
            stream_copy(src, dst)
            self.assertTrue(dst.exists())
            self.assertEqual(dst.read_bytes(), b"hello")

    def test_stream_copy_rejects_non_positive_chunk_size(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            src = Path(tmp_dir) / "src.bin"
            dst = Path(tmp_dir) / "dst.bin"
            src.write_bytes(b"hello")
            with self.assertRaises(ValueError):
                stream_copy(src, dst, chunk_size=0)
            with self.assertRaises(ValueError):
                stream_copy(src, dst, chunk_size=-1)
            with self.assertRaises(ValueError):
                stream_copy(src, dst, chunk_size=-100)


class TestCountLines(unittest.TestCase):
    def test_count_lines(self):
        content = "one\ntwo\nthree\n"
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write(content)
            path = f.name
        try:
            self.assertEqual(count_lines(path), 3)
        finally:
            Path(path).unlink()

    def test_count_lines_no_trailing_newline(self):
        content = "one\ntwo\nthree"
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write(content)
            path = f.name
        try:
            self.assertEqual(count_lines(path), 3)
        finally:
            Path(path).unlink()


class TestIterLines(unittest.TestCase):
    def test_iter_lines(self):
        lines = ["x", "y", "z"]
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write("\n".join(lines))
            path = f.name
        try:
            self.assertEqual(list(iter_lines(path)), lines)
        finally:
            Path(path).unlink()


class TestHasLines(unittest.TestCase):
    def test_has_lines_multiple(self):
        content = "one\ntwo\nthree\n"
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write(content)
            path = f.name
        try:
            self.assertTrue(has_lines(path))
        finally:
            Path(path).unlink()

    def test_has_lines_no_trailing_newline(self):
        content = "one\ntwo\nthree"
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write(content)
            path = f.name
        try:
            self.assertTrue(has_lines(path))
        finally:
            Path(path).unlink()

    def test_has_lines_empty_file(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            path = f.name
        try:
            self.assertFalse(has_lines(path))
        finally:
            Path(path).unlink()

    def test_has_lines_single_line(self):
        content = "only one line"
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write(content)
            path = f.name
        try:
            self.assertTrue(has_lines(path))
        finally:
            Path(path).unlink()

    def test_has_lines_consistency_with_count_lines(self):
        content = "a\nb\nc\n"
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write(content)
            path = f.name
        try:
            self.assertEqual(has_lines(path), count_lines(path) > 0)
        finally:
            Path(path).unlink()

    def test_has_lines_invalid_type(self):
        with self.assertRaises(TypeError):
            has_lines(123)


class TestReadWriteBytes(unittest.TestCase):
    def test_write_and_read_bytes(self):
        data = b"\x00\x01\x02binary\xff"
        with tempfile.NamedTemporaryFile(suffix=".bin", delete=False) as f:
            path = f.name
        try:
            write_bytes(path, data)
            self.assertEqual(read_bytes(path), data)
        finally:
            Path(path).unlink()

    def test_write_bytes_creates_directories(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "nested" / "data.bin"
            write_bytes(path, b"hello")
            self.assertTrue(path.exists())
            self.assertEqual(read_bytes(path), b"hello")

    def test_write_bytes_invalid_type(self):
        with tempfile.NamedTemporaryFile(suffix=".bin", delete=False) as f:
            path = f.name
        try:
            with self.assertRaises(TypeError):
                write_bytes(path, "not bytes")
        finally:
            Path(path).unlink()

    def test_write_bytes_invalid_path_type(self):
        with self.assertRaises(TypeError):
            write_bytes(123, b"data")

    def test_read_bytes_file_not_found(self):
        with self.assertRaises(FileNotFoundError):
            read_bytes("/nonexistent/path/file.bin")

    def test_read_bytes_invalid_type(self):
        with self.assertRaises(TypeError):
            read_bytes(123)


class TestReadWriteText(unittest.TestCase):
    def test_write_and_read_text(self):
        content = "hello\nworld\n"
        with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as f:
            path = f.name
        try:
            write_text(path, content)
            self.assertEqual(read_text(path), content)
        finally:
            Path(path).unlink()

    def test_write_text_creates_directories(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "nested" / "notes.txt"
            write_text(path, "nested note")
            self.assertTrue(path.exists())
            self.assertEqual(read_text(path), "nested note")

    def test_write_text_custom_encoding(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "utf16.txt"
            write_text(path, "héllo", encoding="utf-16")
            self.assertEqual(read_text(path, encoding="utf-16"), "héllo")

    def test_write_text_invalid_content_type(self):
        with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as f:
            path = f.name
        try:
            with self.assertRaises(TypeError):
                write_text(path, 123)  # type: ignore[arg-type]
        finally:
            Path(path).unlink()

    def test_write_text_invalid_path_type(self):
        with self.assertRaises(TypeError):
            write_text(123, "data")  # type: ignore[arg-type]

    def test_read_text_file_not_found(self):
        with self.assertRaises(FileNotFoundError):
            read_text("/nonexistent/path/file.txt")

    def test_read_text_invalid_type(self):
        with self.assertRaises(TypeError):
            read_text(123)  # type: ignore[arg-type]


class TestAppendBytes(unittest.TestCase):
    def test_append_bytes_roundtrip(self):
        data = b"first\n"
        with tempfile.NamedTemporaryFile(suffix=".bin", delete=False) as f:
            f.write(data)
            path = f.name
        try:
            append_bytes(path, b"second\n")
            self.assertEqual(read_bytes(path), b"first\nsecond\n")
        finally:
            Path(path).unlink()

    def test_append_bytes_creates_file(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "nested" / "data.bin"
            append_bytes(path, b"hello")
            self.assertTrue(path.exists())
            self.assertEqual(read_bytes(path), b"hello")

    def test_append_bytes_invalid_data_type(self):
        with tempfile.NamedTemporaryFile(suffix=".bin", delete=False) as f:
            path = f.name
        try:
            with self.assertRaises(TypeError):
                append_bytes(path, "not bytes")  # type: ignore[arg-type]
        finally:
            Path(path).unlink()

    def test_append_bytes_invalid_path_type(self):
        with self.assertRaises(TypeError):
            append_bytes(123, b"data")  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()
