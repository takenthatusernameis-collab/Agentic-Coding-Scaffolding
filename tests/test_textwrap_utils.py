import textwrap

import textwrap_utils


def test_wrap_text():
    lines = textwrap_utils.wrap_text("hello world", width=5)
    assert lines == textwrap.wrap("hello world", width=5)


def test_wrap_text_break_long_words():
    result = textwrap_utils.wrap_text("superlongword", width=5, break_long_words=False)
    assert result == ["superlongword"]


def test_wrap_text_break_long_words_type_error():
    try:
        textwrap_utils.wrap_text("hello", width=5, break_long_words="x")
    except TypeError:
        pass
    else:
        raise AssertionError("TypeError expected")


def test_wrap_text_break_on_hyphens_type_error():
    try:
        textwrap_utils.wrap_text("hello", width=5, break_on_hyphens="x")
    except TypeError:
        pass
    else:
        raise AssertionError("TypeError expected")
    assert textwrap_utils.shorten_text("hello world", width=8) == "hello..."


def test_dedent_text():
    assert textwrap_utils.dedent_text("    a\n    b") == "a\nb"


def test_indent_text():
    assert textwrap_utils.indent_text("a\nb", "> ") == "> a\n> b"


def test_fill_text():
    assert textwrap_utils.fill_text("hello world", width=5) == textwrap.fill("hello world", width=5)


def test_wrap_preserving_breaks():
    assert textwrap_utils.wrap_preserving_breaks("hello world", 5) == "hello\nworld"


def test_wrap_preserving_breaks_keeps_blank_lines():
    assert textwrap_utils.wrap_preserving_breaks("a\n\nb", 5) == "a\n\nb"


def test_wrap_preserving_breaks_keeps_whitespace_only_lines():
    assert textwrap_utils.wrap_preserving_breaks("  \nx", 5) == "  \nx"


def test_wrap_preserving_breaks_wraps_each_line():
    assert textwrap_utils.wrap_preserving_breaks("one two three", 7) == "one two\nthree"


def test_wrap_preserving_breaks_type_error():
    for bad in (123, None, b"bytes"):
        try:
            textwrap_utils.wrap_preserving_breaks(bad, 5)
        except TypeError:
            pass
        else:
            raise AssertionError("TypeError expected")


def test_wrap_preserving_breaks_width_type_error():
    for bad in (True, 5.0, "5"):
        try:
            textwrap_utils.wrap_preserving_breaks("hello", bad)
        except TypeError:
            pass
        else:
            raise AssertionError("TypeError expected")


def test_wrap_preserving_breaks_width_value_error():
    try:
        textwrap_utils.wrap_preserving_breaks("hello", 0)
    except ValueError:
        pass
    else:
        raise AssertionError("ValueError expected")


def test_validation():
    for f in (textwrap_utils.wrap_text, textwrap_utils.fill_text):
        try:
            f(123)
        except TypeError:
            pass
        else:
            raise AssertionError("TypeError expected")


def test_fill_text_initial_indent():
    result = textwrap_utils.fill_text(
        "one two three four", width=7, initial_indent="->"
    )
    assert result == "->one\ntwo\nthree\nfour"


def test_fill_text_subsequent_indent():
    result = textwrap_utils.fill_text(
        "one two three four", width=7, subsequent_indent=".."
    )
    assert result == "one two\n..three\n..four"


def test_fill_text_initial_indent_type_error():
    try:
        textwrap_utils.fill_text("hello world", width=5, initial_indent=5)
    except TypeError:
        pass
    else:
        raise AssertionError("TypeError expected")


def test_fill_text_subsequent_indent_type_error():
    try:
        textwrap_utils.fill_text("hello world", width=5, subsequent_indent=5)
    except TypeError:
        pass
    else:
        raise AssertionError("TypeError expected")
