"""Tests for pathlib_extensions_utils."""

import json
import tomllib

from pathlib_extensions_utils import (
    append_text,
    clear_file,
    copy,
    ensure_file,
    file_size,
    list_dirs,
    list_files,
    move,
    prepend_text,
    read_json,
    read_toml,
    replace_text,
    walk_files,
    write_json,
)


def test_ensure_file_creates_file_and_parents(tmp_path):
    p = ensure_file(tmp_path / "nested" / "new.txt", "hello")
    assert p == tmp_path / "nested" / "new.txt"
    assert p.is_file()
    assert p.read_text(encoding="utf-8") == "hello"


def test_ensure_file_default_content(tmp_path):
    p = ensure_file(tmp_path / "empty.txt")
    assert p.is_file()
    assert p.read_text(encoding="utf-8") == ""


def test_ensure_file_leaves_existing_untouched(tmp_path):
    p = tmp_path / "existing.txt"
    p.write_text("keep", encoding="utf-8")
    ensure_file(p, "overwrite")
    assert p.read_text(encoding="utf-8") == "keep"


def test_append_text_creates_and_appends(tmp_path):
    p = tmp_path / "nested" / "log.txt"
    n = append_text(p, "first line\n")
    assert n == len("first line\n")
    assert p.read_text(encoding="utf-8") == "first line\n"
    n = append_text(p, "second line\n")
    assert n == len("second line\n")
    assert p.read_text(encoding="utf-8") == "first line\nsecond line\n"


def test_append_text_type_error(tmp_path):
    p = tmp_path / "log.txt"
    try:
        append_text(p, 123)
        assert False, "Expected TypeError"
    except TypeError:
        pass


def test_prepend_text(tmp_path):
    p = tmp_path / "note.txt"
    p.write_text("world\n", encoding="utf-8")
    n = prepend_text(p, "hello ")
    assert n == len("hello world\n")
    assert p.read_text(encoding="utf-8") == "hello world\n"


def test_prepend_text_missing_file(tmp_path):
    p = tmp_path / "missing.txt"
    try:
        prepend_text(p, "x")
        assert False, "Expected FileNotFoundError"
    except FileNotFoundError:
        pass


def test_replace_text(tmp_path):
    p = tmp_path / "edit.txt"
    p.write_text("foo bar foo", encoding="utf-8")
    count = replace_text(p, "foo", "baz")
    assert count == 2
    assert p.read_text(encoding="utf-8") == "baz bar baz"


def test_replace_text_type_error(tmp_path):
    p = tmp_path / "edit.txt"
    p.write_text("data", encoding="utf-8")
    try:
        replace_text(p, 1, "b")
        assert False, "Expected TypeError"
    except TypeError:
        pass
    try:
        replace_text(p, "a", 2)
        assert False, "Expected TypeError"
    except TypeError:
        pass


def test_replace_text_missing_file(tmp_path):
    p = tmp_path / "missing.txt"
    try:
        replace_text(p, "a", "b")
        assert False, "Expected FileNotFoundError"
    except FileNotFoundError:
        pass


def test_clear_file(tmp_path):
    p = tmp_path / "junk.txt"
    p.write_text("stale data", encoding="utf-8")
    clear_file(p)
    assert p.read_text(encoding="utf-8") == ""
    clear_file(tmp_path / "nested" / "new.txt")
    assert (tmp_path / "nested" / "new.txt").is_file()


def test_file_size(tmp_path):
    p = tmp_path / "size.txt"
    p.write_text("12345", encoding="utf-8")
    assert file_size(p) == 5


def test_file_size_type_error(tmp_path):
    try:
        file_size(123)
        assert False, "Expected TypeError"
    except TypeError:
        pass


def test_file_size_missing_file(tmp_path):
    try:
        file_size(tmp_path / "missing.txt")
        assert False, "Expected FileNotFoundError"
    except FileNotFoundError:
        pass


def test_list_files(tmp_path):
    (tmp_path / "a.txt").write_text("x", encoding="utf-8")
    (tmp_path / "b.txt").write_text("y", encoding="utf-8")
    (tmp_path / "sub").mkdir()
    names = [p.name for p in list_files(tmp_path)]
    assert names == ["a.txt", "b.txt"]


def test_list_files_type_error(tmp_path):
    try:
        list_files(123)
        assert False, "Expected TypeError"
    except TypeError:
        pass


def test_list_files_not_a_directory(tmp_path):
    p = tmp_path / "a.txt"
    p.write_text("x", encoding="utf-8")
    try:
        list_files(p)
        assert False, "Expected NotADirectoryError"
    except NotADirectoryError:
        pass


def test_list_dirs(tmp_path):
    (tmp_path / "a.txt").write_text("x", encoding="utf-8")
    (tmp_path / "sub").mkdir()
    (tmp_path / "deep").mkdir()
    names = [p.name for p in list_dirs(tmp_path)]
    assert names == ["deep", "sub"]


def test_list_dirs_type_error(tmp_path):
    try:
        list_dirs(123)
        assert False, "Expected TypeError"
    except TypeError:
        pass


def test_walk_files(tmp_path):
    (tmp_path / "a.txt").write_text("x", encoding="utf-8")
    (tmp_path / "sub").mkdir()
    (tmp_path / "sub" / "b.txt").write_text("y", encoding="utf-8")
    names = sorted(p.name for p in walk_files(tmp_path))
    assert names == ["a.txt", "b.txt"]


def test_walk_files_type_error(tmp_path):
    try:
        walk_files(123)
        assert False, "Expected TypeError"
    except TypeError:
        pass


def test_walk_files_not_a_directory(tmp_path):
    p = tmp_path / "a.txt"
    p.write_text("x", encoding="utf-8")
    assert walk_files(p) == []


def test_copy(tmp_path):
    src = tmp_path / "src.txt"
    src.write_text("data", encoding="utf-8")
    dst = copy(src, tmp_path / "nested" / "dst.txt")
    assert dst == tmp_path / "nested" / "dst.txt"
    assert dst.read_text(encoding="utf-8") == "data"


def test_copy_type_error(tmp_path):
    try:
        copy(123, tmp_path / "dst.txt")
        assert False, "Expected TypeError"
    except TypeError:
        pass


def test_copy_missing_source(tmp_path):
    try:
        copy(tmp_path / "missing.txt", tmp_path / "dst.txt")
        assert False, "Expected FileNotFoundError"
    except FileNotFoundError:
        pass


def test_move(tmp_path):
    src = tmp_path / "src.txt"
    src.write_text("data", encoding="utf-8")
    dst = move(src, tmp_path / "nested" / "dst.txt")
    assert dst == tmp_path / "nested" / "dst.txt"
    assert dst.read_text(encoding="utf-8") == "data"
    assert not src.exists()


def test_move_type_error(tmp_path):
    try:
        move(123, tmp_path / "dst.txt")
        assert False, "Expected TypeError"
    except TypeError:
        pass


def test_move_missing_source(tmp_path):
    try:
        move(tmp_path / "missing.txt", tmp_path / "dst.txt")
        assert False, "Expected FileNotFoundError"
    except FileNotFoundError:
        pass


def test_read_json(tmp_path):
    p = tmp_path / "data.json"
    p.write_text(json.dumps({"a": 1}), encoding="utf-8")
    assert read_json(p) == {"a": 1}


def test_read_json_errors(tmp_path):
    p = tmp_path / "data.json"
    p.write_text("{not json", encoding="utf-8")
    try:
        read_json(p)
        assert False, "Expected json.JSONDecodeError"
    except json.JSONDecodeError:
        pass
    try:
        read_json(tmp_path / "missing.json")
        assert False, "Expected FileNotFoundError"
    except FileNotFoundError:
        pass


def test_write_json(tmp_path):
    p = tmp_path / "out.json"
    n = write_json(p, {"a": 1, "b": [1, 2]})
    assert n == len(json.dumps({"a": 1, "b": [1, 2]}))
    assert json.loads(p.read_text(encoding="utf-8")) == {"a": 1, "b": [1, 2]}


def test_write_json_indent(tmp_path):
    p = tmp_path / "out.json"
    write_json(p, {"a": 1}, indent=2)
    assert json.loads(p.read_text(encoding="utf-8")) == {"a": 1}


def test_write_json_type_error(tmp_path):
    p = tmp_path / "out.json"
    try:
        write_json(p, {1, 2, 3})
        assert False, "Expected TypeError"
    except TypeError:
        pass


def test_read_toml(tmp_path):
    p = tmp_path / "config.toml"
    p.write_text('title = "example"\n', encoding="utf-8")
    assert read_toml(p) == {"title": "example"}


def test_read_toml_errors(tmp_path):
    p = tmp_path / "config.toml"
    p.write_text("= bad\n", encoding="utf-8")
    try:
        read_toml(p)
        assert False, "Expected tomllib.TOMLDecodeError"
    except tomllib.TOMLDecodeError:
        pass
    try:
        read_toml(tmp_path / "missing.toml")
        assert False, "Expected FileNotFoundError"
    except FileNotFoundError:
        pass
