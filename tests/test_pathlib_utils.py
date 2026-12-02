"""Tests for pathlib_utils."""

from pathlib import Path

from pathlib_utils import (
    ensure_dir,
    exists,
    glob,
    is_dir,
    is_file,
    is_relative_to,
    iterdir,
    join,
    mkdir,
    parent,
    read_bytes,
    read_text,
    relative_to,
    resolve,
    rglob,
    stem,
    suffix,
    touch,
    unlink,
    with_name,
    with_stem,
    with_suffix,
    write_bytes,
    write_text,
)


def test_write_read_bytes(tmp_path):
    p = tmp_path / "f.bin"
    n = write_bytes(p, b"hello")
    assert n == 5
    assert read_bytes(p) == b"hello"


def test_join(tmp_path):
    assert join(tmp_path, "a", "b.txt") == tmp_path / "a" / "b.txt"


def test_ensure_dir(tmp_path):
    d = ensure_dir(tmp_path / "nested" / "dir")
    assert d.is_dir()
    assert is_dir(d)


def test_write_read_text(tmp_path):
    p = tmp_path / "f.txt"
    n = write_text(p, "hello")
    assert n == 5
    assert read_text(p) == "hello"
    assert exists(p)
    assert is_file(p)


def test_glob_rglob(tmp_path):
    (tmp_path / "a.txt").write_text("x")
    (tmp_path / "sub").mkdir()
    (tmp_path / "sub" / "b.txt").write_text("y")
    assert [p.name for p in glob(tmp_path, "*.txt")] == ["a.txt"]
    assert sorted(p.name for p in rglob(tmp_path, "*.txt")) == ["a.txt", "b.txt"]


def test_suffix_stem_parent(tmp_path):
    p = tmp_path / "foo.bar.txt"
    assert suffix(p) == ".txt"
    assert stem(p) == "foo.bar"
    assert parent(p) == tmp_path


def test_mkdir(tmp_path):
    d = mkdir(tmp_path / "nested" / "dir")
    assert d.is_dir()
    assert is_dir(d)


def test_touch(tmp_path):
    f = touch(tmp_path / "newfile.txt")
    assert f.is_file()
    assert exists(f)


def test_unlink(tmp_path):
    f = touch(tmp_path / "to_delete.txt")
    assert exists(f)
    unlink(f)
    assert not exists(f)
    # missing_ok=True means no error for missing file
    unlink(tmp_path / "nonexistent.txt")


def test_resolve(tmp_path):
    r = resolve(tmp_path)
    assert r.is_absolute()
    assert r == tmp_path.resolve()


def test_iterdir(tmp_path):
    (tmp_path / "a.txt").write_text("x")
    (tmp_path / "b.txt").write_text("y")
    (tmp_path / "subdir").mkdir()
    entries = iterdir(tmp_path)
    names = sorted(p.name for p in entries)
    assert names == ["a.txt", "b.txt", "subdir"]


def test_with_name(tmp_path):
    p = tmp_path / "original.txt"
    p.write_text("content")
    new_p = with_name(p, "renamed.txt")
    assert new_p == tmp_path / "renamed.txt"
    # with_name returns a new path; it does not copy the file
    assert not new_p.exists()
    # with_name works on directories too
    d = tmp_path / "subdir"
    d.mkdir()
    new_d = with_name(d, "otherdir")
    assert new_d == tmp_path / "otherdir"


def test_with_suffix(tmp_path):
    p = tmp_path / "file.txt"
    p.write_text("content")
    new_p = with_suffix(p, ".json")
    assert new_p == tmp_path / "file.json"
    # empty suffix removes it
    no_suffix = with_suffix(p, "")
    assert no_suffix == tmp_path / "file"
    # suffix must start with a dot
    with_dot = with_suffix(p, ".md")
    assert with_dot == tmp_path / "file.md"


def test_with_stem(tmp_path):
    p = tmp_path / "file.txt"
    p.write_text("content")
    new_p = with_stem(p, "renamed")
    assert new_p == tmp_path / "renamed.txt"
    # stem change preserves suffix; for "archive.tar.gz", stem is "archive.tar", suffix is ".gz"
    multi = tmp_path / "archive.tar.gz"
    new_multi = with_stem(multi, "backup")
    assert new_multi == tmp_path / "backup.gz"


def test_relative_to(tmp_path):
    p = tmp_path / "docs" / "file.txt"
    p.parent.mkdir()
    p.write_text("content")
    # Single base
    rel = relative_to(p, tmp_path)
    assert rel == Path("docs/file.txt")
    # Multiple bases - matches first
    rel = relative_to(p, "/nonexistent", tmp_path)
    assert rel == Path("docs/file.txt")
    # ValueError when not relative to any base
    try:
        relative_to(p, "/nonexistent1", "/nonexistent2")
        assert False, "Expected ValueError"
    except ValueError:
        pass
    # TypeError for invalid types
    try:
        relative_to(123, tmp_path)
        assert False, "Expected TypeError"
    except TypeError:
        pass
    try:
        relative_to(p, 123)
        assert False, "Expected TypeError"
    except TypeError:
        pass


def test_is_relative_to(tmp_path):
    p = tmp_path / "docs" / "file.txt"
    p.parent.mkdir()
    p.write_text("content")
    # True when relative
    assert is_relative_to(p, tmp_path) is True
    # False when not relative
    assert is_relative_to(p, "/nonexistent") is False
    # True if any base matches
    assert is_relative_to(p, "/nonexistent", tmp_path) is True
    # TypeError for invalid types
    try:
        is_relative_to(123, tmp_path)
        assert False, "Expected TypeError"
    except TypeError:
        pass
    try:
        is_relative_to(p, 123)
        assert False, "Expected TypeError"
    except TypeError:
        pass
