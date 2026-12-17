import os
import pathlib
import shutil
import tempfile
import unittest
import zipfile

from zipfile_utils import (
    create_archive,
    extract_all,
    extract_member,
    is_zipfile,
    list_names,
    read_member,
)


class TestZipfileUtils(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.mkdtemp(prefix="zipfile-utils-test-")
        self.src = os.path.join(self.tmpdir, "a.txt")
        with open(self.src, "w", encoding="utf-8") as handle:
            handle.write("hello")
        self.archive = os.path.join(self.tmpdir, "out.zip")

    def tearDown(self) -> None:
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def test_create_and_list(self):
        create_archive(self.archive, [self.src])
        self.assertTrue(is_zipfile(self.archive))
        names = list_names(self.archive)
        self.assertEqual(len(names), 1)
        self.assertTrue(names[0].endswith("a.txt"))

    def test_create_archive_returns_path(self):
        result = create_archive(self.archive, [self.src])
        self.assertEqual(result, self.archive)

    def test_extract_all_content(self):
        create_archive(self.archive, [self.src])
        dest = os.path.join(self.tmpdir, "extracted")
        os.mkdir(dest)
        extract_all(self.archive, dest)
        found = False
        for root, _, files in os.walk(dest):
            for filename in files:
                if filename == "a.txt":
                    with open(os.path.join(root, filename), "r", encoding="utf-8") as handle:
                        self.assertEqual(handle.read(), "hello")
                    found = True
        self.assertTrue(found)

    def test_extract_all(self):
        create_archive(self.archive, [self.src])
        dest = os.path.join(self.tmpdir, "extracted")
        os.mkdir(dest)
        extract_all(self.archive, dest)
        found = False
        for root, _, files in os.walk(dest):
            if files:
                found = True
        self.assertTrue(found)

    def test_type_errors(self):
        with self.assertRaises(TypeError):
            create_archive(123, [self.src])  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            create_archive("", [self.src])
        with self.assertRaises(ValueError):
            create_archive(self.archive, [])


class TestListNamesBoundary(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.mkdtemp(prefix="zipfile-utils-test-")
        self.src = os.path.join(self.tmpdir, "a.txt")
        with open(self.src, "w", encoding="utf-8") as handle:
            handle.write("hello")
        self.archive = os.path.join(self.tmpdir, "out.zip")
        create_archive(self.archive, [self.src])

    def tearDown(self) -> None:
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def test_list_names_type_errors(self):
        with self.assertRaises(TypeError):
            list_names(123)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            list_names("")


class TestExtractAllBoundary(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.mkdtemp(prefix="zipfile-utils-test-")
        self.src = os.path.join(self.tmpdir, "a.txt")
        with open(self.src, "w", encoding="utf-8") as handle:
            handle.write("hello")
        self.archive = os.path.join(self.tmpdir, "out.zip")
        create_archive(self.archive, [self.src])

    def tearDown(self) -> None:
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def test_extract_all_type_errors(self):
        with self.assertRaises(TypeError):
            extract_all(123, self.tmpdir)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            extract_all(self.archive, 123)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            extract_all("", self.tmpdir)
        with self.assertRaises(ValueError):
            extract_all(self.archive, "")


class TestIsZipfileBoundary(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.mkdtemp(prefix="zipfile-utils-test-")
        self.src = os.path.join(self.tmpdir, "a.txt")
        with open(self.src, "w", encoding="utf-8") as handle:
            handle.write("hello")
        self.archive = os.path.join(self.tmpdir, "out.zip")
        create_archive(self.archive, [self.src])

    def tearDown(self) -> None:
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def test_is_zipfile_type_errors(self):
        with self.assertRaises(TypeError):
            is_zipfile(123)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            is_zipfile("")

    def test_is_zipfile_true_for_archive(self):
        self.assertTrue(is_zipfile(self.archive))

    def test_is_zipfile_false_for_non_zip(self):
        self.assertFalse(is_zipfile(self.src))

    def test_is_zipfile_false_for_non_zip_path(self):
        self.assertFalse(is_zipfile(pathlib.Path(self.src)))


class TestZipfileUtilsBoundary(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.mkdtemp(prefix="zipfile-utils-test-")
        self.src = os.path.join(self.tmpdir, "a.txt")
        with open(self.src, "w", encoding="utf-8") as handle:
            handle.write("hello")
        self.archive = os.path.join(self.tmpdir, "out.zip")

    def tearDown(self) -> None:
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def test_path_accepts_path_objects(self):
        p_archive = pathlib.Path(self.archive)
        p_src = pathlib.Path(self.src)
        create_archive(p_archive, [p_src])
        self.assertTrue(is_zipfile(p_archive))
        self.assertEqual(len(list_names(p_archive)), 1)
        dest = pathlib.Path(self.tmpdir) / "ex"
        dest.mkdir()
        extract_all(p_archive, dest)
        self.assertTrue((dest / "a.txt").exists() or any(dest.rglob("a.txt")))

    def test_create_archive_accepts_any_iterable(self):
        # The signature documents ``files`` as an Iterable, so any non-string
        # iterable (tuple, generator, ...) must be accepted, not just a list.
        p_archive = pathlib.Path(self.archive)
        create_archive(p_archive, (self.src,))
        self.assertTrue(is_zipfile(p_archive))
        self.assertEqual(len(list_names(p_archive)), 1)
        create_archive(p_archive, (path for path in [self.src]))
        self.assertTrue(is_zipfile(p_archive))
        self.assertEqual(len(list_names(p_archive)), 1)

    def test_create_archive_type_errors(self):
        with self.assertRaises(TypeError):
            create_archive(123, [self.src])  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            create_archive(self.archive, "nope")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            create_archive(self.archive, [123])  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            create_archive(None, [self.src])  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            create_archive("", [self.src])
        with self.assertRaises(ValueError):
            create_archive(self.archive, [])
        with self.assertRaises(ValueError):
            create_archive(self.archive, [""])  # type: ignore[list-item]
        with self.assertRaises(ValueError):
            create_archive(self.archive, [pathlib.Path("")])

    def test_list_names_type_errors(self):
        with self.assertRaises(TypeError):
            list_names(None)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            list_names(123)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            list_names("")
        with self.assertRaises(ValueError):
            list_names(pathlib.Path(""))

    def test_extract_all_type_errors(self):
        with self.assertRaises(TypeError):
            extract_all(123, self.tmpdir)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            extract_all(self.archive, 123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            extract_all(None, self.tmpdir)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            extract_all(self.archive, None)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            extract_all("", self.tmpdir)
        with self.assertRaises(ValueError):
            extract_all(self.archive, "")
        with self.assertRaises(ValueError):
            extract_all(pathlib.Path(""), self.tmpdir)
        with self.assertRaises(ValueError):
            extract_all(self.archive, pathlib.Path(""))

    def test_is_zipfile_type_errors(self):
        with self.assertRaises(TypeError):
            is_zipfile(None)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_zipfile(123)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            is_zipfile("")
        with self.assertRaises(ValueError):
            is_zipfile(pathlib.Path(""))


    def test_read_member(self):
        create_archive(self.archive, [self.src])
        names = list_names(self.archive)
        data = read_member(self.archive, names[0])
        self.assertEqual(data, b"hello")

    def test_read_member_type_errors(self):
        with self.assertRaises(TypeError):
            read_member(123, "a")
        with self.assertRaises(TypeError):
            read_member(self.archive, 123)
        with self.assertRaises(ValueError):
            read_member(self.archive, "")


class TestExtractMember(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.mkdtemp(prefix="zipfile-utils-test-")
        self.archive = os.path.join(self.tmpdir, "out.zip")
        with zipfile.ZipFile(self.archive, "w") as zf:
            zf.writestr("hello.txt", "hi")
            zf.writestr("dir/world.txt", "world")

    def tearDown(self) -> None:
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def _dest(self) -> str:
        dest = os.path.join(self.tmpdir, "out")
        os.mkdir(dest)
        return dest

    def test_extract_member_writes_member(self):
        dest = self._dest()
        result = extract_member(self.archive, "hello.txt", dest)
        self.assertIsNone(result)
        with open(os.path.join(dest, "hello.txt"), encoding="utf-8") as handle:
            self.assertEqual(handle.read(), "hi")

    def test_extract_member_nested_path(self):
        dest = self._dest()
        extract_member(self.archive, "dir/world.txt", dest)
        with open(os.path.join(dest, "dir", "world.txt"), encoding="utf-8") as handle:
            self.assertEqual(handle.read(), "world")

    def test_extract_member_accepts_path_objects(self):
        dest = self._dest()
        extract_member(pathlib.Path(self.archive), "hello.txt", pathlib.Path(dest))
        with open(os.path.join(dest, "hello.txt"), encoding="utf-8") as handle:
            self.assertEqual(handle.read(), "hi")

    def test_extract_member_type_errors(self):
        with self.assertRaises(TypeError):
            extract_member(123, "hello.txt", self.tmpdir)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            extract_member(self.archive, 123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            extract_member(self.archive, "hello.txt", 123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            extract_member(None, "hello.txt", self.tmpdir)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            extract_member(self.archive, "hello.txt", None)  # type: ignore[arg-type]

    def test_extract_member_value_errors(self):
        with self.assertRaises(ValueError):
            extract_member("", "hello.txt", self.tmpdir)
        with self.assertRaises(ValueError):
            extract_member(self.archive, "")
        with self.assertRaises(ValueError):
            extract_member(self.archive, "hello.txt", "")
        with self.assertRaises(ValueError):
            extract_member(pathlib.Path(""), "hello.txt", self.tmpdir)
        with self.assertRaises(ValueError):
            extract_member(self.archive, "hello.txt", pathlib.Path(""))

    def test_extract_member_missing_member_raises_keyerror(self):
        dest = self._dest()
        with self.assertRaises(KeyError):
            extract_member(self.archive, "missing.txt", dest)

    def test_extract_member_not_a_zip_raises_badzipfile(self):
        plain = os.path.join(self.tmpdir, "plain.txt")
        with open(plain, "w", encoding="utf-8") as handle:
            handle.write("not a zip")
        dest = self._dest()
        with self.assertRaises(zipfile.BadZipFile):
            extract_member(plain, "hello.txt", dest)


if __name__ == "__main__":
    unittest.main()
