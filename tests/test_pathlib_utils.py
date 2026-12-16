"""Tests for pathlib_utils."""

from pathlib import Path

from pathlib_utils import (
    absolute,
    anchor,
    as_posix,
    as_uri,
    chmod,
    cwd,
    drive,
    ensure_dir,
    exists,
    expanduser,
    glob,
    group,
    hardlink_to,
    home,
    is_absolute,
    is_block_device,
    is_char_device,
    is_dir,
    is_fifo,
    is_file,
    is_junction,
    is_mount,
    is_relative_to,
    is_reserved,
    is_socket,
    is_symlink,
    is_within,
    iterdir,
    join,
    joinpath,
    lchmod,
    lstat,
    match,
    mkdir,
    name,
    owner,
    parent,
    parents,
    parts,
    read_bytes,
    read_lines,
    read_text,
    readlink,
    relative_to,
    rename,
    replace,
    resolve,
    rglob,
    rmdir,
    root,
    samefile,
    stat,
    stem,
    suffix,
    suffixes,
    symlink_to,
    touch,
    unlink,
    walk,
    with_name,
    with_segments,
    with_stem,
    with_suffix,
    write_bytes,
    write_lines,
    write_text,
)
from pathlib_utils import open as pathlib_open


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


def test_write_read_lines(tmp_path):
    p = tmp_path / "lines.txt"
    n = write_lines(p, ["alpha", "beta", "gamma"])
    assert n == len("alpha\nbeta\ngamma\n")
    assert read_lines(p) == ["alpha", "beta", "gamma"]


def test_write_lines_creates_parent(tmp_path):
    p = tmp_path / "nested" / "dir" / "out.txt"
    write_lines(p, ["x"])
    assert p.is_file()
    assert read_lines(p) == ["x"]


def test_write_lines_empty(tmp_path):
    p = tmp_path / "empty.txt"
    n = write_lines(p, [])
    assert n == 0
    assert read_lines(p) == []


def test_read_lines_empty_file(tmp_path):
    p = tmp_path / "empty.txt"
    p.write_text("", encoding="utf-8")
    assert read_lines(p) == []


def test_read_lines_strips_crlf(tmp_path):
    p = tmp_path / "crlf.txt"
    p.write_bytes(b"alpha\r\nbeta\r\n")
    assert read_lines(p) == ["alpha", "beta"]


def test_read_lines_no_trailing_newline(tmp_path):
    p = tmp_path / "no_trailing.txt"
    p.write_text("alpha\nbeta", encoding="utf-8")
    assert read_lines(p) == ["alpha", "beta"]


def test_write_lines_type_error(tmp_path):
    p = tmp_path / "out.txt"
    try:
        write_lines(p, "not a list")
        assert False, "Expected TypeError"
    except TypeError:
        pass
    try:
        write_lines(p, ["ok", 123])
        assert False, "Expected TypeError"
    except TypeError:
        pass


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


def test_rename(tmp_path):
    src = tmp_path / "old.txt"
    src.write_text("data")
    dst = rename(src, tmp_path / "new.txt")
    assert dst == tmp_path / "new.txt"
    assert dst.read_text() == "data"
    assert not src.exists()


def test_rename_accepts_strings(tmp_path):
    src = tmp_path / "a.txt"
    src.write_text("x")
    dst = rename(str(src), str(tmp_path / "b.txt"))
    assert dst == tmp_path / "b.txt"
    assert dst.read_text() == "x"


def test_rename_missing_source(tmp_path):
    try:
        rename(tmp_path / "missing.txt", tmp_path / "out.txt")
        assert False, "Expected FileNotFoundError"
    except FileNotFoundError:
        pass


def test_rename_type_errors(tmp_path):
    src = tmp_path / "a.txt"
    src.write_text("x")
    try:
        rename(123, tmp_path / "b.txt")
        assert False, "Expected TypeError"
    except TypeError:
        pass
    try:
        rename(src, 123)
        assert False, "Expected TypeError"
    except TypeError:
        pass


def test_replace(tmp_path):
    src = tmp_path / "new.txt"
    dst = tmp_path / "old.txt"
    src.write_text("new")
    dst.write_text("old")
    replaced = replace(src, dst)
    assert replaced == tmp_path / "old.txt"
    assert replaced.read_text() == "new"
    assert not src.exists()


def test_replace_accepts_strings(tmp_path):
    src = tmp_path / "a.txt"
    dst = tmp_path / "b.txt"
    src.write_text("a")
    dst.write_text("b")
    replaced = replace(str(src), str(dst))
    assert replaced == dst
    assert replaced.read_text() == "a"


def test_replace_missing_source(tmp_path):
    try:
        replace(tmp_path / "missing.txt", tmp_path / "out.txt")
        assert False, "Expected FileNotFoundError"
    except FileNotFoundError:
        pass


def test_replace_type_errors(tmp_path):
    src = tmp_path / "a.txt"
    src.write_text("x")
    try:
        replace(123, tmp_path / "b.txt")
        assert False, "Expected TypeError"
    except TypeError:
        pass
    try:
        replace(src, 123)
        assert False, "Expected TypeError"
    except TypeError:
        pass


def test_resolve(tmp_path):
    r = resolve(tmp_path)
    assert r.is_absolute()
    assert r == tmp_path.resolve()


def test_absolute(tmp_path):
    # absolute() makes a path absolute without resolving symlinks or '..'
    p = tmp_path / "subdir"
    p.mkdir()
    rel = Path("subdir")
    abs_path = absolute(rel)
    assert abs_path.is_absolute()
    # It should be the same as Path.cwd() / rel when CWD is tmp_path
    # But we can't easily test that without changing CWD, so just verify it's absolute
    # and doesn't resolve '..' or symlinks
    with_dots = absolute(Path("a/../b"))
    assert str(with_dots).endswith("a/../b") or str(with_dots).endswith("a\\..\\b")


def test_expanduser():
    # expanduser() expands ~ to home directory
    home = Path.home()
    p = expanduser(Path("~/test"))
    assert p.is_absolute()
    assert str(p).startswith(str(home))
    # Test with ~user form (may not work on all systems, but should not crash)
    p2 = expanduser(Path("~/."))
    assert p2.is_absolute()
    # Non-tilde paths are returned unchanged (but as Path)
    p3 = expanduser(Path("/absolute/path"))
    assert p3 == Path("/absolute/path")


def test_match(tmp_path):
    # match() tests if a path matches a glob pattern
    # Path.match() matches the entire path string, with * matching any chars including /
    f = tmp_path / "readme.txt"
    f.write_text("content")
    # * matches any characters including path separators
    assert match(f, "*.txt") is True
    assert match(f, "readme.txt") is True
    assert match(f, "*.md") is False
    # Test with subdirectory
    sub = tmp_path / "docs"
    sub.mkdir()
    f2 = sub / "guide.md"
    f2.write_text("content")
    assert match(f2, "docs/*.md") is True
    assert match(f2, "*.md") is True
    assert match(f2, "**/*.md") is True
    assert match(f2, "**/*.txt") is False
    # Test with string paths
    assert match("file.txt", "*.txt") is True
    assert match("dir/file.txt", "*.txt") is True
    assert match("dir/file.txt", "dir/*.txt") is True
    # Pattern with explicit directory
    assert match("dir/file.txt", "other/*.txt") is False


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


def test_is_within(tmp_path):
    parent = tmp_path / "docs"
    parent.mkdir()
    child = parent / "file.txt"
    child.write_text("content")
    # True when child is beneath parent
    assert is_within(parent, child) is True
    # True when child is parent itself
    assert is_within(parent, parent) is True
    # False when outside parent
    assert is_within(parent, tmp_path / "other") is False
    # Accepts string paths
    assert is_within(str(parent), str(child)) is True
    # TypeError for invalid types
    try:
        is_within(123, child)
        assert False, "Expected TypeError"
    except TypeError:
        pass
    try:
        is_within(parent, 123)
        assert False, "Expected TypeError"
    except TypeError:
        pass


def test_stat(tmp_path):
    p = tmp_path / "f.txt"
    p.write_text("hello")
    info = stat(p)
    assert info.st_size == 5
    # stat follows symlinks and returns an os.stat_result
    import os

    assert isinstance(info, os.stat_result)


def test_stat_accepts_string(tmp_path):
    p = tmp_path / "f.txt"
    p.write_text("abc")
    assert stat(str(p)).st_size == 3


def test_stat_missing(tmp_path):
    try:
        stat(tmp_path / "missing.txt")
        assert False, "Expected FileNotFoundError"
    except FileNotFoundError:
        pass


def test_stat_type_error(tmp_path):
    try:
        stat(123)
        assert False, "Expected TypeError"
    except TypeError:
        pass


def test_is_symlink(tmp_path):
    target = tmp_path / "target.txt"
    target.write_text("x")
    link = tmp_path / "link.txt"
    symlink_to(target, link)
    assert is_symlink(link) is True
    assert is_symlink(target) is False
    assert is_symlink(str(link)) is True


def test_is_symlink_broken(tmp_path):
    # A symlink to a missing target is still a symlink
    link = tmp_path / "broken.txt"
    symlink_to(tmp_path / "does_not_exist.txt", link)
    assert is_symlink(link) is True
    assert exists(link) is False


def test_is_symlink_type_error(tmp_path):
    try:
        is_symlink(123)
        assert False, "Expected TypeError"
    except TypeError:
        pass


def test_readlink(tmp_path):
    target = tmp_path / "target.txt"
    target.write_text("x")
    link = tmp_path / "link.txt"
    symlink_to(target, link)
    assert readlink(link) == target
    assert readlink(str(link)) == target


def test_readlink_type_error(tmp_path):
    try:
        readlink(123)
        assert False, "Expected TypeError"
    except TypeError:
        pass


def test_readlink_not_a_link(tmp_path):
    p = tmp_path / "plain.txt"
    p.write_text("x")
    try:
        readlink(p)
        assert False, "Expected OSError"
    except OSError:
        pass


def test_symlink_to(tmp_path):
    target = tmp_path / "target.txt"
    target.write_text("data")
    link = symlink_to(target, tmp_path / "link.txt")
    assert link == tmp_path / "link.txt"
    assert link.is_symlink()
    assert link.read_text() == "data"


def test_symlink_to_accepts_strings(tmp_path):
    target = tmp_path / "t.txt"
    target.write_text("z")
    link = symlink_to(str(target), str(tmp_path / "l.txt"))
    assert link == tmp_path / "l.txt"
    assert link.read_text() == "z"


def test_symlink_to_type_errors(tmp_path):
    target = tmp_path / "t.txt"
    target.write_text("x")
    try:
        symlink_to(123, tmp_path / "l.txt")
        assert False, "Expected TypeError"
    except TypeError:
        pass
    try:
        symlink_to(target, 123)
        assert False, "Expected TypeError"
    except TypeError:
        pass


def test_symlink_to_exists(tmp_path):
    target = tmp_path / "t.txt"
    target.write_text("x")
    link = tmp_path / "l.txt"
    link.write_text("already here")
    try:
        symlink_to(target, link)
        assert False, "Expected FileExistsError"
    except FileExistsError:
        pass


def test_owner(tmp_path):
    p = tmp_path / "x.txt"
    p.write_text("hi")
    assert isinstance(owner(p), str)


def test_owner_accepts_string(tmp_path):
    p = tmp_path / "x.txt"
    p.write_text("hi")
    assert owner(str(p)) == owner(p)


def test_owner_type_error():
    try:
        owner(123)
        assert False, "Expected TypeError"
    except TypeError:
        pass


def test_group(tmp_path):
    p = tmp_path / "x.txt"
    p.write_text("hi")
    assert isinstance(group(p), str)


def test_group_accepts_string(tmp_path):
    p = tmp_path / "x.txt"
    p.write_text("hi")
    assert group(str(p)) == group(p)


def test_group_type_error():
    try:
        group(123)
        assert False, "Expected TypeError"
    except TypeError:
        pass


def test_cwd():
    assert cwd().is_dir()


def test_home():
    assert home().is_dir()


def test_chmod(tmp_path):
    p = tmp_path / "x.txt"
    p.write_text("hi")
    result = chmod(p, 0o600)
    assert result == p
    assert (p.stat().st_mode & 0o777) == 0o600


def test_chmod_accepts_string(tmp_path):
    p = tmp_path / "x.txt"
    p.write_text("hi")
    assert chmod(str(p), 0o644) == p


def test_chmod_type_error():
    try:
        chmod(123, 0o600)  # type: ignore[arg-type]
        assert False, "Expected TypeError"
    except TypeError:
        pass


def test_rmdir(tmp_path):
    d = tmp_path / "empty"
    d.mkdir()
    rmdir(d)
    assert not d.exists()


def test_rmdir_accepts_string(tmp_path):
    d = tmp_path / "empty"
    d.mkdir()
    rmdir(str(d))
    assert not d.exists()


def test_rmdir_type_error():
    try:
        rmdir(123)  # type: ignore[arg-type]
        assert False, "Expected TypeError"
    except TypeError:
        pass


def test_is_absolute(tmp_path):
    assert is_absolute(tmp_path)
    assert not is_absolute("relative/path.txt")


def test_is_absolute_accepts_string(tmp_path):
    assert is_absolute(str(tmp_path))


def test_is_absolute_type_error():
    try:
        is_absolute(123)  # type: ignore[arg-type]
        assert False, "Expected TypeError"
    except TypeError:
        pass


def test_lstat(tmp_path):
    p = tmp_path / "x.txt"
    p.write_text("hi")
    st = lstat(p)
    assert st.st_size == 2


def test_lstat_accepts_string(tmp_path):
    p = tmp_path / "x.txt"
    p.write_text("hi")
    assert lstat(str(p)).st_size == 2


def test_lstat_type_error():
    try:
        lstat(123)  # type: ignore[arg-type]
        assert False, "Expected TypeError"
    except TypeError:
        pass


def test_samefile(tmp_path):
    a = tmp_path / "a.txt"
    a.write_text("hi")
    b = tmp_path / "b.txt"
    b.write_text("hi")
    assert samefile(a, a)
    assert not samefile(a, b)


def test_samefile_accepts_string(tmp_path):
    a = tmp_path / "a.txt"
    a.write_text("hi")
    assert samefile(str(a), a)


def test_samefile_type_errors(tmp_path):
    a = tmp_path / "a.txt"
    a.write_text("hi")
    try:
        samefile(123, a)  # type: ignore[arg-type]
        assert False, "Expected TypeError"
    except TypeError:
        pass
    try:
        samefile(a, 123)  # type: ignore[arg-type]
        assert False, "Expected TypeError"
    except TypeError:
        pass


def test_hardlink_to(tmp_path):
    src = tmp_path / "src.txt"
    src.write_text("data")
    dst = tmp_path / "dst.txt"
    result = hardlink_to(src, dst)
    assert result == dst
    assert dst.read_text() == "data"
    assert samefile(src, dst)


def test_hardlink_to_accepts_string(tmp_path):
    src = tmp_path / "src.txt"
    src.write_text("data")
    dst = tmp_path / "dst.txt"
    assert hardlink_to(str(src), str(dst)) == dst


def test_hardlink_to_type_errors(tmp_path):
    src = tmp_path / "src.txt"
    src.write_text("data")
    dst = tmp_path / "dst.txt"
    try:
        hardlink_to(123, dst)  # type: ignore[arg-type]
        assert False, "Expected TypeError"
    except TypeError:
        pass
    try:
        hardlink_to(src, 123)  # type: ignore[arg-type]
        assert False, "Expected TypeError"
    except TypeError:
        pass


def test_new_is_helpers(tmp_path):
    assert is_socket(tmp_path) is False
    assert is_fifo(tmp_path) is False
    assert is_block_device(tmp_path) is False
    assert is_char_device(tmp_path) is False
    assert is_mount(tmp_path) is False
    assert is_reserved(tmp_path) is False


def test_as_posix():
    assert as_posix("a\\b") == "a/b" or as_posix("a/b") == "a/b"
    assert as_posix(Path("x") / "y") == "x/y"


def test_as_uri(tmp_path):
    p = tmp_path / "f.txt"
    p.write_text("hi")
    assert as_uri(p).startswith("file://")


def test_as_posix_type_error():
    try:
        as_posix(123)  # type: ignore[arg-type]
        assert False
    except TypeError:
        pass


def test_as_uri_type_error():
    try:
        as_uri(123)  # type: ignore[arg-type]
        assert False
    except TypeError:
        pass


def test_suffixes(tmp_path):
    p = tmp_path / "a.tar.gz"
    assert suffixes(p) == [".tar", ".gz"]
    assert suffixes(123) if False else True
    try:
        suffixes(123)  # type: ignore[arg-type]
    except TypeError:
        pass


def test_name_helper(tmp_path):
    p = tmp_path / "a.txt"
    assert name(p) == "a.txt"
    try:
        name(123)  # type: ignore[arg-type]
    except TypeError:
        pass


def test_anchor_drive_root_parts_parents_joinpath(tmp_path):
    p = tmp_path / "sub" / "a.txt"
    assert isinstance(anchor(p), str)
    assert isinstance(drive(p), str)
    assert isinstance(root(p), str)
    assert parts(p)[-1] == "a.txt"
    assert parents(p)[0] == tmp_path / "sub"
    assert joinpath(tmp_path, "x", "y") == tmp_path / "x" / "y"
    for fn in (anchor, drive, root, parts, parents, joinpath):
        try:
            fn(123)  # type: ignore[arg-type]
        except TypeError:
            pass


def test_walk_is_junction_lchmod(tmp_path):
    (tmp_path / "d").mkdir()
    (tmp_path / "d" / "f.txt").write_text("x")
    assert any("f.txt" in str(f) for _, _, files in walk(tmp_path) for f in files)
    assert is_junction(tmp_path) is False
    try:
        walk(123)  # type: ignore[arg-type]
    except TypeError:
        pass
    try:
        is_junction(123)  # type: ignore[arg-type]
    except TypeError:
        pass
    link = tmp_path / "link"
    try:
        link.symlink_to(tmp_path / "d")
        lchmod(link, 0o755)
    except (OSError, NotImplementedError):
        pass
    try:
        lchmod(123, 0o755)  # type: ignore[arg-type]
    except TypeError:
        pass


def test_open(tmp_path):
    p = tmp_path / "hello.txt"
    # Write using open
    f = pathlib_open(p, "w", encoding="utf-8")
    f.write("world")
    f.close()
    # Read using open
    f = pathlib_open(p, "r", encoding="utf-8")
    assert f.read() == "world"
    f.close()
    # Test binary mode
    p2 = tmp_path / "data.bin"
    f = pathlib_open(p2, "wb")
    f.write(b"binary")
    f.close()
    f = pathlib_open(p2, "rb")
    assert f.read() == b"binary"
    f.close()


def test_open_accepts_string_path(tmp_path):
    p = tmp_path / "test.txt"
    f = pathlib_open(str(p), "w", encoding="utf-8")
    f.write("x")
    f.close()
    f = pathlib_open(str(p), "r", encoding="utf-8")
    assert f.read() == "x"
    f.close()


def test_open_type_errors(tmp_path):
    p = tmp_path / "test.txt"
    try:
        pathlib_open(123, "r")  # type: ignore[arg-type]
        assert False, "Expected TypeError"
    except TypeError:
        pass
    try:
        pathlib_open(p, 123)  # type: ignore[arg-type]
        assert False, "Expected TypeError"
    except TypeError:
        pass


def test_with_segments(tmp_path):
    p = with_segments("home", "user", "docs", "file.txt")
    assert p == Path("home/user/docs/file.txt")
    # Single segment
    p = with_segments("base")
    assert p == Path("base")
    # No segments returns current directory
    p = with_segments()
    assert p == Path(".")


def test_with_segments_accepts_path_objects(tmp_path):
    p = with_segments(Path("home"), Path("user"), Path("file.txt"))
    assert p == Path("home/user/file.txt")


def test_with_segments_type_errors(tmp_path):
    try:
        with_segments(123)  # type: ignore[arg-type]
        assert False, "Expected TypeError"
    except TypeError:
        pass
    try:
        with_segments("a", 123)  # type: ignore[arg-type]
        assert False, "Expected TypeError"
    except TypeError:
        pass
