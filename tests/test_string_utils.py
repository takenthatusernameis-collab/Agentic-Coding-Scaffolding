"""Tests for string_utils module."""

import unittest

from string_utils import (
    camel_to_snake,
    center,
    cosine_distance,
    cosine_similarity,
    count,
    count_words,
    damerau_levenshtein_distance,
    dedent_text,
    endswith,
    find,
    hamming_distance,
    has_words,
    indent_text,
    is_anagram,
    is_isogram,
    is_palindrome,
    is_pangram,
    isalnum,
    isalpha,
    isdigit,
    islower,
    isspace,
    istitle,
    isupper,
    jaccard_distance,
    jaccard_similarity,
    jaro_distance,
    jaro_similarity,
    jaro_winkler_distance,
    jaro_winkler_similarity,
    join,
    levenshtein_distance,
    levenshtein_similarity,
    ljust,
    lstrip,
    pluralize,
    remove_blank_lines,
    remove_extra_whitespace,
    remove_punctuation,
    remove_vowels,
    removeprefix,
    removesuffix,
    replace,
    reverse_words,
    rjust,
    rstrip,
    slugify,
    snake_to_camel,
    split,
    split_paragraphs,
    startswith,
    strip,
    title_case,
    truncate,
    truncate_words,
    wrap_text,
    wrap_words,
    zfill,
)


class TestSlugify(unittest.TestCase):
    def test_basic_slugify(self):
        self.assertEqual(slugify("Hello World"), "hello-world")

    def test_multiple_spaces(self):
        self.assertEqual(slugify("  Python   is   Great!  "), "python-is-great")

    def test_underscores(self):
        self.assertEqual(slugify("foo_bar_baz"), "foo-bar-baz")

    def test_already_slug(self):
        self.assertEqual(slugify("already-a-slug"), "already-a-slug")

    def test_empty(self):
        self.assertEqual(slugify(""), "")

    def test_whitespace_only(self):
        self.assertEqual(slugify("   "), "")

    def test_unicode_characters(self):
        self.assertEqual(slugify("café & naïve"), "café-naïve")

    def test_consecutive_hyphens(self):
        self.assertEqual(slugify("hello---world"), "hello-world")

    def test_non_string(self):
        with self.assertRaises(TypeError):
            slugify(123)


class TestCamelToSnake(unittest.TestCase):
    def test_camel_case(self):
        self.assertEqual(camel_to_snake("helloWorld"), "hello_world")

    def test_pascal_case(self):
        self.assertEqual(camel_to_snake("HelloWorld"), "hello_world")

    def test_acronym(self):
        self.assertEqual(camel_to_snake("XMLParser"), "xml_parser")

    def test_already_snake(self):
        self.assertEqual(camel_to_snake("already_snake"), "already_snake")

    def test_hyphens(self):
        self.assertEqual(camel_to_snake("hello-world"), "hello_world")

    def test_non_string(self):
        with self.assertRaises(TypeError):
            camel_to_snake(None)


class TestSnakeToCamel(unittest.TestCase):
    def test_snake_case(self):
        self.assertEqual(snake_to_camel("hello_world"), "helloWorld")

    def test_acronym(self):
        self.assertEqual(snake_to_camel("xml_parser"), "xmlParser")

    def test_already_camel(self):
        self.assertEqual(snake_to_camel("alreadyCamel"), "alreadyCamel")

    def test_empty(self):
        self.assertEqual(snake_to_camel(""), "")

    def test_non_string(self):
        with self.assertRaises(TypeError):
            snake_to_camel(42)


class TestPluralize(unittest.TestCase):
    def test_regular(self):
        self.assertEqual(pluralize("cat"), "cats")

    def test_count_one(self):
        self.assertEqual(pluralize("cat", 1), "cat")

    def test_count_two(self):
        self.assertEqual(pluralize("cat", 2), "cats")

    def test_s_x_z(self):
        self.assertEqual(pluralize("bus"), "buses")
        self.assertEqual(pluralize("box"), "boxes")
        self.assertEqual(pluralize("buzz"), "buzzes")

    def test_ch_sh(self):
        self.assertEqual(pluralize("church"), "churches")
        self.assertEqual(pluralize("brush"), "brushes")

    def test_consonant_y(self):
        self.assertEqual(pluralize("baby"), "babies")

    def test_non_string(self):
        with self.assertRaises(TypeError):
            pluralize(1)


class TestTruncate(unittest.TestCase):
    def test_truncate_with_suffix(self):
        self.assertEqual(truncate("Hello, world!", 5), "He...")

    def test_no_truncation(self):
        self.assertEqual(truncate("Hi", 10), "Hi")

    def test_empty_suffix(self):
        self.assertEqual(truncate("Hello, world!", 8, suffix=""), "Hello, w")

    def test_shorter_than_suffix(self):
        # Text fits within length, so it is returned unchanged even though the
        # suffix alone would not fit.
        self.assertEqual(truncate("hi", 2, suffix="..."), "hi")

    def test_negative_length(self):
        with self.assertRaises(ValueError):
            truncate("hello", -1)

    def test_non_string_text(self):
        with self.assertRaises(TypeError):
            truncate(123, 5)  # type: ignore[arg-type]

    def test_non_string_suffix(self):
        with self.assertRaises(TypeError):
            truncate("hello", 5, suffix=123)  # type: ignore[arg-type]

    def test_empty_string(self):
        self.assertEqual(truncate("", 5), "")

    def test_single_char(self):
        self.assertEqual(truncate("a", 1), "a")
        self.assertEqual(truncate("a", 0, suffix="..."), "")

    def test_length_less_than_suffix_truncation_case(self):
        # When text needs truncation and length < len(suffix)
        self.assertEqual(truncate("hello", 2, suffix="..."), "..")


class TestWrapText(unittest.TestCase):
    def test_wrap(self):
        self.assertEqual(wrap_text("hello world", 5), "hello\nworld")

    def test_default_width(self):
        result = wrap_text("a b c d e f g h i j k l m n o p")
        self.assertLessEqual(max(len(line) for line in result.split("\n")), 70)

    def test_non_string(self):
        with self.assertRaises(TypeError):
            wrap_text(None)

    def test_non_positive_width(self):
        with self.assertRaises(ValueError):
            wrap_text("hello", 0)
        with self.assertRaises(ValueError):
            wrap_text("hello", -3)


class TestIndentText(unittest.TestCase):
    def test_indent(self):
        self.assertEqual(indent_text("line1\nline2", "  "), "  line1\n  line2")

    def test_default_prefix(self):
        result = indent_text("a\nb")
        self.assertEqual(result, "    a\n    b")

    def test_empty_string(self):
        self.assertEqual(indent_text("", "  "), "  ")

    def test_non_string(self):
        with self.assertRaises(TypeError):
            indent_text(123)


class TestRemoveExtraWhitespace(unittest.TestCase):
    def test_collapse_spaces(self):
        self.assertEqual(remove_extra_whitespace("  hello   world  "), "hello world")

    def test_tabs_and_newlines(self):
        self.assertEqual(remove_extra_whitespace("a\n\tb"), "a b")

    def test_empty(self):
        self.assertEqual(remove_extra_whitespace(""), "")

    def test_non_string(self):
        with self.assertRaises(TypeError):
            remove_extra_whitespace(7)


class TestRemoveBlankLines(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(remove_blank_lines("a\n\nb\n\n\nc"), "a\nb\nc")

    def test_no_blanks(self):
        self.assertEqual(remove_blank_lines("a\nb\nc"), "a\nb\nc")

    def test_empty(self):
        self.assertEqual(remove_blank_lines(""), "")

    def test_whitespace_only_lines(self):
        self.assertEqual(remove_blank_lines("a\n   \n\tb\n"), "a\n\tb")

    def test_type_error(self):
        with self.assertRaises(TypeError):
            remove_blank_lines(123)  # type: ignore[arg-type]


class TestTruncateWords(unittest.TestCase):
    def test_truncate_with_default_suffix(self):
        self.assertEqual(truncate_words("the quick brown fox", 2), "the quick...")

    def test_custom_suffix(self):
        self.assertEqual(truncate_words("the quick brown fox", 1, suffix="…"), "the…")

    def test_no_truncation(self):
        self.assertEqual(truncate_words("hi", 5), "hi")

    def test_exact_word_count(self):
        self.assertEqual(truncate_words("hi there", 2), "hi there")

    def test_empty_text(self):
        self.assertEqual(truncate_words("", 3), "")

    def test_max_words_zero(self):
        self.assertEqual(truncate_words("hi there", 0), "...")

    def test_collapses_extra_whitespace(self):
        self.assertEqual(truncate_words("  the   quick\tbrown  ", 2), "the quick...")

    def test_single_word_kept_when_max_one(self):
        self.assertEqual(truncate_words("hello", 1), "hello")

    def test_negative_max_words(self):
        with self.assertRaises(ValueError):
            truncate_words("hello", -1)

    def test_boolean_max_words_raises(self):
        with self.assertRaises(TypeError):
            truncate_words("hello", True)  # type: ignore[arg-type]

    def test_non_string_text(self):
        with self.assertRaises(TypeError):
            truncate_words(123, 2)  # type: ignore[arg-type]

    def test_non_string_suffix(self):
        with self.assertRaises(TypeError):
            truncate_words("hello world", 1, suffix=5)  # type: ignore[arg-type]


class TestTitleCase(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(title_case("hello world"), "Hello World")

    def test_small_words_lowercase(self):
        self.assertEqual(title_case("the quick brown fox"), "The Quick Brown Fox")

    def test_small_words_middle(self):
        self.assertEqual(title_case("war and peace"), "War and Peace")

    def test_first_and_last_capitalized(self):
        self.assertEqual(title_case("the man"), "The Man")

    def test_empty(self):
        self.assertEqual(title_case(""), "")

    def test_custom_small_words(self):
        self.assertEqual(
            title_case("hello world of python", small_words=["of"]),
            "Hello World of Python",
        )

    def test_non_string(self):
        with self.assertRaises(TypeError):
            title_case(True)


class TestWrapWords(unittest.TestCase):
    def test_default_width(self):
        text = "a b c d e f g h i j k l m n o p"
        result = wrap_words(text)
        self.assertLessEqual(max(len(line) for line in result.split("\n")), 70)

    def test_custom_width(self):
        self.assertEqual(wrap_words("hello world", 5), "hello\nworld")

    def test_long_word_break(self):
        self.assertEqual(wrap_words("abcdefghij", 4), "abcd\nefgh\nij")

    def test_no_break(self):
        self.assertEqual(wrap_words("abcdefghij", 4, False), "abcdefghij")

    def test_empty_string(self):
        self.assertEqual(wrap_words(""), "")

    def test_single_word(self):
        self.assertEqual(wrap_words("hello", 10), "hello")

    def test_type_error_text(self):
        with self.assertRaises(TypeError):
            wrap_words(123)  # type: ignore[arg-type]

    def test_type_error_width(self):
        with self.assertRaises(TypeError):
            wrap_words("hello", True)  # type: ignore[arg-type]

    def test_value_error_width(self):
        with self.assertRaises(ValueError):
            wrap_words("hello", 0)

    def test_type_error_break_flag(self):
        with self.assertRaises(TypeError):
            wrap_words("hello", 5, "yes")  # type: ignore[arg-type]


class TestIsAnagram(unittest.TestCase):
    def test_anagrams(self):
        self.assertTrue(is_anagram("listen", "silent"))
        self.assertTrue(is_anagram("dormitory", "dirty room"))
        self.assertTrue(is_anagram("astronomer", "moon starer"))

    def test_case_insensitive(self):
        self.assertTrue(is_anagram("Hello", "hello"))
        self.assertTrue(is_anagram("Listen", "Silent"))

    def test_ignores_whitespace(self):
        self.assertTrue(is_anagram("a b", "ab"))
        self.assertTrue(is_anagram("  hello world  ", "worldhello"))

    def test_not_anagrams(self):
        self.assertFalse(is_anagram("hello", "world"))
        self.assertFalse(is_anagram("listen", "silentt"))
        self.assertFalse(is_anagram("a", "ab"))

    def test_empty_strings(self):
        self.assertTrue(is_anagram("", ""))
        self.assertFalse(is_anagram("", "a"))
        self.assertFalse(is_anagram("a", ""))

    def test_single_character(self):
        self.assertTrue(is_anagram("a", "a"))
        self.assertFalse(is_anagram("a", "b"))

    def test_type_error_text1(self):
        with self.assertRaises(TypeError):
            is_anagram(123, "abc")  # type: ignore[arg-type]

    def test_type_error_text2(self):
        with self.assertRaises(TypeError):
            is_anagram("abc", 123)  # type: ignore[arg-type]

    def test_type_error_both(self):
        with self.assertRaises(TypeError):
            is_anagram(None, None)  # type: ignore[arg-type]


class TestIsPalindrome(unittest.TestCase):
    def test_basic_palindrome(self):
        self.assertTrue(is_palindrome("madam"))

    def test_case_insensitive(self):
        self.assertTrue(is_palindrome("Madam"))
        self.assertTrue(is_palindrome("Aba"))

    def test_phrase_with_punctuation_and_spaces(self):
        self.assertTrue(is_palindrome("A man a plan a canal Panama"))

    def test_not_palindrome(self):
        self.assertFalse(is_palindrome("hello"))
        self.assertFalse(is_palindrome("world"))

    def test_empty_string(self):
        self.assertTrue(is_palindrome(""))

    def test_single_character(self):
        self.assertTrue(is_palindrome("a"))

    def test_with_numbers(self):
        self.assertTrue(is_palindrome("12321"))

    def test_type_error(self):
        with self.assertRaises(TypeError):
            is_palindrome(123)  # type: ignore[arg-type]


class TestSlugifyBoundary(unittest.TestCase):
    def test_very_long_string(self):
        text = "a " * 5000
        result = slugify(text)
        self.assertTrue(result)
        self.assertRegex(result, r"^[a-z0-9-]+$")

    def test_only_punctuation(self):
        self.assertEqual(slugify("!@#$%^&*()"), "")

    def test_slashes_and_dots(self):
        self.assertEqual(slugify("a/b.c d"), "abc-d")

    def test_no_leading_trailing_or_consecutive_hyphens(self):
        result = slugify("  Hello   World  ")
        self.assertFalse(result.startswith("-"))
        self.assertFalse(result.endswith("-"))
        self.assertNotIn("--", result)

    def test_unicode_slug_preserved(self):
        self.assertEqual(slugify("café & naïve"), "café-naïve")

    def test_non_string_types(self):
        for value in (None, 123, 3.14, ["a"], {"a": 1}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    slugify(value)  # type: ignore[arg-type]


class TestCamelToSnakeBoundary(unittest.TestCase):
    def test_consecutive_underscores(self):
        self.assertEqual(camel_to_snake("hello__world"), "hello__world")

    def test_leading_and_trailing_underscores(self):
        self.assertEqual(camel_to_snake("_hello_world_"), "_hello_world_")

    def test_single_char(self):
        self.assertEqual(camel_to_snake("a"), "a")
        self.assertEqual(camel_to_snake("A"), "a")

    def test_very_long_string(self):
        text = "A" + "b" * 10000
        self.assertEqual(camel_to_snake(text), "a" + "b" * 10000)

    def test_non_string_types(self):
        for value in (None, 123, 3.14, ["a"], {"a": 1}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    camel_to_snake(value)  # type: ignore[arg-type]


class TestSnakeToCamelBoundary(unittest.TestCase):
    def test_consecutive_underscores(self):
        self.assertEqual(snake_to_camel("hello__world"), "helloWorld")

    def test_leading_and_trailing_underscores(self):
        self.assertEqual(snake_to_camel("_hello_world_"), "HelloWorld")

    def test_single_char(self):
        self.assertEqual(snake_to_camel("a"), "a")

    def test_very_long_string(self):
        text = "a_" + "b" * 10000
        self.assertEqual(snake_to_camel(text), "a" + "B" + "b" * 9999)

    def test_non_string_types(self):
        for value in (None, 123, 3.14, ["a"], {"a": 1}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    snake_to_camel(value)  # type: ignore[arg-type]


class TestPluralizeBoundary(unittest.TestCase):
    def test_empty_string(self):
        self.assertEqual(pluralize(""), "s")

    def test_single_char(self):
        self.assertEqual(pluralize("a"), "as")

    def test_unicode_word(self):
        self.assertEqual(pluralize("café"), "cafés")

    def test_count_zero_returns_plural(self):
        self.assertEqual(pluralize("cat", 0), "cats")

    def test_standalone_c_takes_s_not_es(self):
        # A word ending in a standalone "c" (not "ch") takes -s, not -es.
        # The "[chsh]$" character class must not match a lone "c".
        self.assertEqual(pluralize("sync"), "syncs")
        self.assertEqual(pluralize("tic"), "tics")
        self.assertEqual(pluralize("epic"), "epics")
        self.assertEqual(pluralize("arc"), "arcs")
        # "ch" and "sh" still take -es.
        self.assertEqual(pluralize("church"), "churches")
        self.assertEqual(pluralize("brush"), "brushes")

    def test_non_string_types(self):
        for value in (None, 123, 3.14, ["a"], {"a": 1}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    pluralize(value)  # type: ignore[arg-type]


class TestTruncateBoundary(unittest.TestCase):
    def test_length_zero_with_empty_suffix(self):
        self.assertEqual(truncate("hello", 0, suffix=""), "")

    def test_length_zero_with_nonempty_suffix(self):
        self.assertEqual(truncate("hello", 0), "")

    def test_very_long_suffix(self):
        self.assertEqual(truncate("hello", 10, suffix="x" * 100), "hello")

    def test_length_equals_text_length(self):
        self.assertEqual(truncate("hello", 5), "hello")

    def test_unicode_text(self):
        self.assertEqual(truncate("café au lait", 7), "café...")

    def test_non_string_types(self):
        with self.assertRaises(TypeError):
            truncate(None, 5)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            truncate("hello", 5, suffix=None)  # type: ignore[arg-type]


class TestWrapTextBoundary(unittest.TestCase):
    def test_width_one(self):
        self.assertEqual(wrap_text("a b c", 1), "a\nb\nc")

    def test_whitespace_only(self):
        self.assertEqual(wrap_text("   ", 5), "")

    def test_very_long_text(self):
        text = "word " * 1000
        result = wrap_text(text, 10)
        self.assertLessEqual(max(len(line) for line in result.split("\n")), 10)

    def test_unicode_text(self):
        self.assertEqual(wrap_text("café naïve", 5), "café\nnaïve")


class TestWrapWordsBoundary(unittest.TestCase):
    def test_width_one(self):
        self.assertEqual(wrap_words("a b c", 1), "a\nb\nc")

    def test_word_exactly_width(self):
        self.assertEqual(wrap_words("abcd efgh", 4), "abcd\nefgh")

    def test_whitespace_only(self):
        self.assertEqual(wrap_words("   \t  ", 5), "")

    def test_single_char_words(self):
        self.assertEqual(wrap_words("a b c d e", 3), "a b\nc d\ne")

    def test_very_long_text(self):
        text = "word " * 1000
        result = wrap_words(text, 10)
        self.assertLessEqual(max(len(line) for line in result.split("\n")), 10)

    def test_width_equals_text_length(self):
        self.assertEqual(wrap_words("hello world", 11), "hello world")


class TestIndentTextBoundary(unittest.TestCase):
    def test_empty_prefix(self):
        self.assertEqual(indent_text("a\nb", ""), "a\nb")

    def test_very_long_prefix(self):
        self.assertEqual(indent_text("a", "-" * 100), "-" * 100 + "a")

    def test_single_line(self):
        self.assertEqual(indent_text("hello", "  "), "  hello")

    def test_non_string_types(self):
        with self.assertRaises(TypeError):
            indent_text(None, "  ")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            indent_text("a", None)  # type: ignore[arg-type]


class TestRemoveExtraWhitespaceBoundary(unittest.TestCase):
    def test_unicode_whitespace(self):
        self.assertEqual(remove_extra_whitespace("a\u00a0b"), "a b")

    def test_very_long_string(self):
        text = "a   b" * 10000
        self.assertEqual(remove_extra_whitespace(text), "a b" * 10000)

    def test_non_string_types(self):
        for value in (None, 123, 3.14, ["a"], {"a": 1}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    remove_extra_whitespace(value)  # type: ignore[arg-type]


class TestRemoveBlankLinesBoundary(unittest.TestCase):
    def test_all_blank_lines(self):
        self.assertEqual(remove_blank_lines("\n\n   \n\t\n"), "")

    def test_very_long_text(self):
        text = "\n".join(["line"] * 1000 + [""] * 1000)
        result = remove_blank_lines(text)
        self.assertEqual(result.count("line"), 1000)

    def test_non_string_types(self):
        for value in (None, 123, 3.14, ["a"], {"a": 1}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    remove_blank_lines(value)  # type: ignore[arg-type]


class TestTitleCaseBoundary(unittest.TestCase):
    def test_whitespace_only(self):
        self.assertEqual(title_case("   "), "   ")

    def test_single_char(self):
        self.assertEqual(title_case("a"), "A")

    def test_unicode_text(self):
        self.assertEqual(title_case("café au lait"), "Café Au Lait")

    def test_very_long_text(self):
        text = "word " * 10000
        result = title_case(text)
        self.assertEqual(result.count("Word"), 10000)

    def test_all_small_words(self):
        self.assertEqual(
            title_case("the and of", small_words=["the", "and", "of"]),
            "The and Of",
        )

    def test_non_string_types(self):
        for value in (None, 123, 3.14, ["a"], {"a": 1}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    title_case(value)  # type: ignore[arg-type]


class TestSlugifyCrossCheck(unittest.TestCase):
    def test_ascii_slug_invariant(self):
        for text in (
            "Hello World",
            "a/b.c d",
            "   ",
            "!@#$",
            "XMLParser2",
            "already-a-slug",
        ):
            result = slugify(text)
            self.assertRegex(result, r"^[a-z0-9-]*$")
            self.assertFalse(result.startswith("-"))
            self.assertFalse(result.endswith("-"))
            self.assertNotIn("--", result)

    def test_unicode_slug_no_bad_hyphens(self):
        result = slugify("café & naïve")
        self.assertEqual(result, "café-naïve")
        self.assertFalse(result.startswith("-"))
        self.assertFalse(result.endswith("-"))
        self.assertNotIn("--", result)


class TestStringUtilsBoundary(unittest.TestCase):
    def test_wrap_words_width_one_break(self):
        self.assertEqual(wrap_words("abc", 1), "a\nb\nc")
        self.assertEqual(wrap_words("a b c", 1), "a\nb\nc")

    def test_wrap_words_width_one_no_break(self):
        self.assertEqual(wrap_words("abc", 1, False), "abc")

    def test_wrap_words_multiple_spaces(self):
        self.assertEqual(wrap_words("hello   world", 5), "hello\nworld")

    def test_wrap_words_tabs(self):
        self.assertEqual(wrap_words("hello\tworld", 5), "hello\nworld")

    def test_wrap_words_whitespace_only(self):
        self.assertEqual(wrap_words("   \t\n  ", 10), "")

    def test_wrap_words_very_long_string(self):
        text = "word " * 2000
        result = wrap_words(text.rstrip(), 10)
        lines = result.split("\n")
        self.assertTrue(all(len(line) <= 10 for line in lines))

    def test_is_isogram_whitespace_only_all_blank(self):
        self.assertTrue(is_isogram("   "))
        self.assertTrue(is_isogram("\t\n\r"))

    def test_is_isogram_unicode_mixed_case(self):
        self.assertTrue(is_isogram("Subdermatoglyphic"))
        self.assertTrue(is_isogram("uncopyrightable"))

    def test_is_isogram_very_long_isogram(self):
        text = "abcdefghijklmnopqrstuvwxyz"
        self.assertTrue(is_isogram(text))
        text2 = "abcdefghijklmnopqrstuvwxyz" * 2  # has repeats
        self.assertFalse(is_isogram(text2))

    def test_is_isogram_punctuation_heavy(self):
        self.assertTrue(is_isogram("a.b,c!d?e;f:g"))
        self.assertFalse(is_isogram("a.b,a!c?d;e:f"))

    def test_lines_respect_width(self):
        text = "The quick brown fox jumps over the lazy dog"
        for width in (1, 5, 10, 20, 70):
            result = wrap_words(text, width)
            for line in result.split("\n"):
                self.assertLessEqual(len(line), width)

    def test_words_preserved_in_order(self):
        text = "one two three four five"
        result = wrap_words(text, 10, break_long_words=False)
        words = result.replace("\n", " ").split()
        self.assertEqual(words, ["one", "two", "three", "four", "five"])


class TestTitleCaseCrossCheck(unittest.TestCase):
    def test_first_and_last_capitalized(self):
        result = title_case("the quick brown fox")
        self.assertEqual(result[0], "T")
        self.assertTrue(result.endswith("Fox"))

    def test_small_words_lowercased_in_middle(self):
        result = title_case("war and peace")
        self.assertIn("and", result)


class TestPluralizeCrossCheck(unittest.TestCase):
    def test_count_one_returns_input(self):
        for word in ("cat", "bus", "baby", "church", "café"):
            self.assertEqual(pluralize(word, 1), word)


class TestIsIsogram(unittest.TestCase):
    def test_isogram(self):
        self.assertTrue(is_isogram("abc"))
        self.assertTrue(is_isogram("abcdefghijklmnopqrstuvwxyz"))
        self.assertTrue(is_isogram("Emily Jung Schwartzkopf"))

    def test_not_isogram(self):
        self.assertFalse(is_isogram("hello"))
        self.assertFalse(is_isogram("bookkeeper"))
        self.assertFalse(is_isogram("aabbcc"))

    def test_case_insensitive(self):
        self.assertFalse(is_isogram("Hh"))
        self.assertFalse(is_isogram("Aa"))
        self.assertTrue(is_isogram("AbC"))

    def test_empty_string(self):
        self.assertTrue(is_isogram(""))

    def test_single_char(self):
        self.assertTrue(is_isogram("a"))
        self.assertTrue(is_isogram("Z"))

    def test_ignores_non_letters(self):
        self.assertTrue(is_isogram("a-b-c"))
        self.assertTrue(is_isogram("a1b2c3"))
        self.assertTrue(is_isogram("a b c"))

    def test_unicode_letters(self):
        self.assertTrue(is_isogram("café"))
        self.assertFalse(is_isogram("caféfé"))

    def test_whitespace_only(self):
        self.assertTrue(is_isogram("   "))
        self.assertTrue(is_isogram("\t\n"))

    def test_non_string(self):
        with self.assertRaises(TypeError):
            is_isogram(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_isogram(None)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_isogram(["a"])  # type: ignore[arg-type]

    def test_very_long_string(self):
        text = "".join(chr(97 + i % 26) for i in range(1000))
        self.assertFalse(is_isogram(text))


class TestDedentText(unittest.TestCase):
    def test_basic_dedent(self):
        self.assertEqual(dedent_text("    hello\n      world"), "hello\n  world")

    def test_blank_lines_untouched(self):
        self.assertEqual(
            dedent_text("\n    hello\n\n    world\n"),
            "\nhello\n\nworld\n",
        )

    def test_no_indent(self):
        self.assertEqual(dedent_text("no indent"), "no indent")

    def test_empty_string(self):
        self.assertEqual(dedent_text(""), "")

    def test_tabs_count_as_four(self):
        # The common indent is 2 (from "  world"); the leading tab on the
        # first line counts as 4, so it is fully consumed by the 2-space strip.
        self.assertEqual(dedent_text("\thello\n  world"), "hello\nworld")

    def test_single_line(self):
        self.assertEqual(dedent_text("    hello"), "hello")

    def test_uneven_indent_keeps_relative(self):
        self.assertEqual(
            dedent_text("  a\n    b\n      c"),
            "a\n  b\n    c",
        )

    def test_invariant_round_trip(self):
        text = "line one\nline two\nline three"
        indented = indent_text(text, "    ")
        self.assertEqual(dedent_text(indented), text)

    def test_non_string_types(self):
        for value in (None, 123, 3.14, ["a"], {"a": 1}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    dedent_text(value)  # type: ignore[arg-type]


class TestReverseWords(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(reverse_words("hello world"), "world hello")

    def test_multiple(self):
        self.assertEqual(reverse_words("a b c"), "c b a")

    def test_empty(self):
        self.assertEqual(reverse_words(""), "")

    def test_single_word(self):
        self.assertEqual(reverse_words("hello"), "hello")

    def test_non_string_types(self):
        for value in (None, 123, 3.14, ["a"], {"a": 1}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    reverse_words(value)  # type: ignore[arg-type]


class TestSplitParagraphs(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(split_paragraphs("Hello\n\nWorld"), ["Hello", "World"])

    def test_preserve_internal_line_breaks(self):
        self.assertEqual(split_paragraphs("A\nB\n\nC"), ["A\nB", "C"])

    def test_multiple_blank_lines(self):
        self.assertEqual(split_paragraphs("Hello\n\n\n\nWorld"), ["Hello", "World"])

    def test_crlf(self):
        self.assertEqual(split_paragraphs("Hello\r\n\r\nWorld"), ["Hello", "World"])

    def test_leading_trailing_blank_lines(self):
        self.assertEqual(split_paragraphs("\n\nHello\n\nWorld\n\n"), ["Hello", "World"])

    def test_empty_string(self):
        self.assertEqual(split_paragraphs(""), [])

    def test_whitespace_only_paragraphs(self):
        self.assertEqual(split_paragraphs("   \n\n\t\n\n   "), [])

    def test_single_paragraph(self):
        self.assertEqual(split_paragraphs("hello world"), ["hello world"])

    def test_single_paragraph_with_newlines(self):
        self.assertEqual(split_paragraphs("line1\nline2"), ["line1\nline2"])

    def test_non_string_types(self):
        for value in (None, 123, 3.14, ["a"], {"a": 1}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    split_paragraphs(value)  # type: ignore[arg-type]


class TestCountWords(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(count_words("hello world"), 2)

    def test_extra_whitespace(self):
        self.assertEqual(count_words("  a   b  c "), 3)

    def test_empty(self):
        self.assertEqual(count_words(""), 0)

    def test_non_string_types(self):
        for value in (None, 123, 3.14, ["a"], {"a": 1}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    count_words(value)  # type: ignore[arg-type]


class TestHasWords(unittest.TestCase):
    def test_single_word(self):
        self.assertTrue(has_words("hello"))

    def test_multiple_words(self):
        self.assertTrue(has_words("hello world"))

    def test_empty(self):
        self.assertFalse(has_words(""))

    def test_whitespace_only(self):
        self.assertFalse(has_words("   "))

    def test_leading_trailing_whitespace(self):
        self.assertTrue(has_words("  hello  "))

    def test_multiple_spaces_between_words(self):
        self.assertTrue(has_words("a   b   c"))

    def test_unicode_words(self):
        self.assertTrue(has_words("héllo wörld"))

    def test_consistency_with_count_words(self):
        for text in ("", "   ", "hello", "hello world", "  a  b  ", "héllo"):
            with self.subTest(text=repr(text)):
                self.assertEqual(has_words(text), count_words(text) > 0)

    def test_non_string_types(self):
        for value in (None, 123, 3.14, ["a"], {"a": 1}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    has_words(value)  # type: ignore[arg-type]


class TestLevenshteinDistance(unittest.TestCase):
    def test_classic_example(self):
        self.assertEqual(levenshtein_distance("kitten", "sitting"), 3)

    def test_identical(self):
        self.assertEqual(levenshtein_distance("abc", "abc"), 0)

    def test_empty_strings(self):
        self.assertEqual(levenshtein_distance("", ""), 0)

    def test_one_empty(self):
        self.assertEqual(levenshtein_distance("abc", ""), 3)
        self.assertEqual(levenshtein_distance("", "xyz"), 3)

    def test_substitution_only(self):
        self.assertEqual(levenshtein_distance("cat", "car"), 1)

    def test_insertion_and_deletion(self):
        self.assertEqual(levenshtein_distance("flaw", "lawn"), 2)

    def test_case_sensitive(self):
        self.assertEqual(levenshtein_distance("Abc", "abc"), 1)

    def test_whitespace_preserved(self):
        self.assertEqual(levenshtein_distance("a b", "ab"), 1)

    def test_unicode(self):
        self.assertEqual(levenshtein_distance("café", "cafe"), 1)

    def test_symmetric(self):
        self.assertEqual(
            levenshtein_distance("intention", "execution"),
            levenshtein_distance("execution", "intention"),
        )

    def test_known_distance(self):
        # "sunday" -> "saturday" requires 3 edits.
        self.assertEqual(levenshtein_distance("sunday", "saturday"), 3)

    def test_non_string_first_arg(self):
        for value in (None, 123, 3.14, ["a"], {"a": 1}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    levenshtein_distance(value, "b")  # type: ignore[arg-type]

    def test_non_string_second_arg(self):
        for value in (None, 123, 3.14, ["a"], {"a": 1}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    levenshtein_distance("a", value)  # type: ignore[arg-type]


class TestLevenshteinSimilarity(unittest.TestCase):
    def test_identical(self):
        self.assertAlmostEqual(levenshtein_similarity("abc", "abc"), 1.0)

    def test_empty_strings(self):
        self.assertAlmostEqual(levenshtein_similarity("", ""), 1.0)

    def test_one_empty(self):
        self.assertAlmostEqual(levenshtein_similarity("abc", ""), 0.0)

    def test_known(self):
        self.assertAlmostEqual(levenshtein_similarity("kitten", "sitting"), 1 - 3 / 7, places=6)

    def test_validation(self):
        with self.assertRaises(TypeError):
            levenshtein_similarity(1, "b")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            levenshtein_similarity("a", None)  # type: ignore[arg-type]


class TestHammingDistance(unittest.TestCase):
    def test_classic_example(self):
        self.assertEqual(hamming_distance("karolin", "kathrin"), 3)

    def test_binary_strings(self):
        self.assertEqual(hamming_distance("1011101", "1001001"), 2)

    def test_identical(self):
        self.assertEqual(hamming_distance("abc", "abc"), 0)

    def test_single_difference(self):
        self.assertEqual(hamming_distance("abc", "adc"), 1)

    def test_case_sensitive(self):
        self.assertEqual(hamming_distance("Abc", "abc"), 1)

    def test_empty_strings(self):
        self.assertEqual(hamming_distance("", ""), 0)

    def test_different_lengths(self):
        with self.assertRaises(ValueError):
            hamming_distance("abc", "ab")
        with self.assertRaises(ValueError):
            hamming_distance("ab", "abc")

    def test_non_string_first_arg(self):
        for value in (None, 123, 3.14, ["a"], {"a": 1}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    hamming_distance(value, "b")  # type: ignore[arg-type]

    def test_non_string_second_arg(self):
        for value in (None, 123, 3.14, ["a"], {"a": 1}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    hamming_distance("a", value)  # type: ignore[arg-type]


class TestDamerauLevenshteinDistance(unittest.TestCase):
    def test_transposition(self):
        self.assertEqual(damerau_levenshtein_distance("ab", "ba"), 1)

    def test_classic_example(self):
        self.assertEqual(damerau_levenshtein_distance("ca", "ac"), 1)

    def test_identical(self):
        self.assertEqual(damerau_levenshtein_distance("abc", "abc"), 0)

    def test_empty_strings(self):
        self.assertEqual(damerau_levenshtein_distance("", ""), 0)

    def test_one_empty(self):
        self.assertEqual(damerau_levenshtein_distance("abc", ""), 3)
        self.assertEqual(damerau_levenshtein_distance("", "xyz"), 3)

    def test_substitution_only(self):
        self.assertEqual(damerau_levenshtein_distance("cat", "car"), 1)

    def test_insertion_and_deletion(self):
        self.assertEqual(damerau_levenshtein_distance("flaw", "lawn"), 2)

    def test_case_sensitive(self):
        self.assertEqual(damerau_levenshtein_distance("Abc", "abc"), 1)

    def test_whitespace_preserved(self):
        self.assertEqual(damerau_levenshtein_distance("a b", "ab"), 1)

    def test_unicode(self):
        self.assertEqual(damerau_levenshtein_distance("café", "cafe"), 1)

    def test_symmetric(self):
        self.assertEqual(
            damerau_levenshtein_distance("intention", "execution"),
            damerau_levenshtein_distance("execution", "intention"),
        )

    def test_non_string_first_arg(self):
        for value in (None, 123, 3.14, ["a"], {"a": 1}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    damerau_levenshtein_distance(value, "b")  # type: ignore[arg-type]

    def test_non_string_second_arg(self):
        for value in (None, 123, 3.14, ["a"], {"a": 1}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    damerau_levenshtein_distance("a", value)  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()


class TestJaroSimilarity(unittest.TestCase):
    def test_identical(self):
        self.assertAlmostEqual(jaro_similarity("hello", "hello"), 1.0)

    def test_empty_strings(self):
        self.assertAlmostEqual(jaro_similarity("", ""), 1.0)

    def test_one_empty(self):
        self.assertAlmostEqual(jaro_similarity("abc", ""), 0.0)
        self.assertAlmostEqual(jaro_similarity("", "xyz"), 0.0)

    def test_single_char(self):
        self.assertAlmostEqual(jaro_similarity("a", "a"), 1.0)
        self.assertAlmostEqual(jaro_similarity("a", "b"), 0.0)

    def test_martha_marcus(self):
        self.assertAlmostEqual(jaro_similarity("MARTHA", "MARCUZ"), 0.6666667, places=6)

    def test_dixon_dicksonx(self):
        self.assertAlmostEqual(jaro_similarity("DIXON", "DICKSONX"), 0.7666667, places=6)

    def test_non_string_first_arg(self):
        for value in (None, 123, 3.14, ["a"], {"a": 1}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    jaro_similarity(value, "b")  # type: ignore[arg-type]

    def test_non_string_second_arg(self):
        for value in (None, 123, 3.14, ["a"], {"a": 1}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    jaro_similarity("a", value)  # type: ignore[arg-type]


class TestJaroWinklerSimilarity(unittest.TestCase):
    def test_identical(self):
        self.assertAlmostEqual(jaro_winkler_similarity("hello", "hello"), 1.0)

    def test_empty_strings(self):
        self.assertAlmostEqual(jaro_winkler_similarity("", ""), 1.0)

    def test_one_empty(self):
        self.assertAlmostEqual(jaro_winkler_similarity("abc", ""), 0.0)
        self.assertAlmostEqual(jaro_winkler_similarity("", "xyz"), 0.0)

    def test_martha_marcus(self):
        self.assertAlmostEqual(jaro_winkler_similarity("MARTHA", "MARCUZ"), 0.7666667, places=6)

    def test_dixon_dicksonx(self):
        self.assertAlmostEqual(jaro_winkler_similarity("DIXON", "DICKSONX"), 0.8133333, places=6)

    def test_custom_scaling(self):
        self.assertAlmostEqual(
            jaro_winkler_similarity("MARTHA", "MARCUZ", scaling=0.05), 0.7166667, places=6
        )

    def test_scaling_validation(self):
        with self.assertRaises(ValueError):
            jaro_winkler_similarity("a", "b", scaling=0.3)
        with self.assertRaises(ValueError):
            jaro_winkler_similarity("a", "b", scaling=-0.1)
        with self.assertRaises(ValueError):
            jaro_winkler_similarity("a", "b", scaling=float("nan"))
        with self.assertRaises(ValueError):
            jaro_winkler_similarity("a", "b", scaling=float("inf"))
        with self.assertRaises(ValueError):
            jaro_winkler_similarity("a", "b", scaling=float("-inf"))
        with self.assertRaises(TypeError):
            jaro_winkler_similarity("a", "b", scaling="x")  # type: ignore[arg-type]

    def test_non_string_first_arg(self):
        for value in (None, 123, 3.14, ["a"], {"a": 1}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    jaro_winkler_similarity(value, "b")  # type: ignore[arg-type]

    def test_jaro_distance_basic(self):
        self.assertAlmostEqual(jaro_distance("hello", "hello"), 0.0)
        self.assertAlmostEqual(jaro_distance("", ""), 0.0)
        self.assertAlmostEqual(jaro_distance("abc", ""), 1.0)
        self.assertAlmostEqual(jaro_distance("", "xyz"), 1.0)
        self.assertAlmostEqual(jaro_distance("MARTHA", "MARCUZ"), 0.3333333, places=6)

    def test_jaro_distance_validation(self):
        with self.assertRaises(TypeError):
            jaro_distance(1, "b")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            jaro_distance("a", None)  # type: ignore[arg-type]

    def test_jaro_winkler_distance_basic(self):
        self.assertAlmostEqual(jaro_winkler_distance("hello", "hello"), 0.0)
        self.assertAlmostEqual(jaro_winkler_distance("", ""), 0.0)
        self.assertAlmostEqual(jaro_winkler_distance("abc", ""), 1.0)
        self.assertAlmostEqual(jaro_winkler_distance("", "xyz"), 1.0)
        self.assertAlmostEqual(jaro_winkler_distance("MARTHA", "MARCUZ"), 0.2333333, places=6)

    def test_jaro_winkler_distance_scaling(self):
        self.assertAlmostEqual(
            jaro_winkler_distance("MARTHA", "MARCUZ", scaling=0.05), 0.2833333, places=6
        )

    def test_jaro_winkler_distance_validation(self):
        with self.assertRaises(ValueError):
            jaro_winkler_distance("a", "b", scaling=0.3)
        with self.assertRaises(ValueError):
            jaro_winkler_distance("a", "b", scaling=-0.1)
        with self.assertRaises(TypeError):
            jaro_winkler_distance("a", "b", scaling="x")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            jaro_winkler_distance(1, "b")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            jaro_winkler_distance("a", None)  # type: ignore[arg-type]


class TestCosineDistance(unittest.TestCase):
    def test_identical(self):
        self.assertAlmostEqual(cosine_distance("hello", "hello"), 0.0)

    def test_both_empty(self):
        self.assertAlmostEqual(cosine_distance("", ""), 0.0)

    def test_one_empty(self):
        self.assertAlmostEqual(cosine_distance("abc", ""), 1.0)
        self.assertAlmostEqual(cosine_distance("", "xyz"), 1.0)

    def test_completely_different(self):
        self.assertAlmostEqual(cosine_distance("ab", "cd"), 1.0)

    def test_type_errors(self):
        for value in (None, 123, 3.14, ["a"], {"a": 1}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    cosine_distance(value, "b")  # type: ignore[arg-type]
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    cosine_distance("a", value)  # type: ignore[arg-type]


class TestCosineSimilarity(unittest.TestCase):
    def test_identical(self):
        self.assertAlmostEqual(cosine_similarity("hello", "hello"), 1.0)

    def test_both_empty(self):
        self.assertAlmostEqual(cosine_similarity("", ""), 1.0)

    def test_one_empty(self):
        self.assertAlmostEqual(cosine_similarity("abc", ""), 0.0)
        self.assertAlmostEqual(cosine_similarity("", "xyz"), 0.0)

    def test_single_char_identical(self):
        self.assertAlmostEqual(cosine_similarity("a", "a"), 1.0)
        self.assertAlmostEqual(cosine_similarity("z", "z"), 1.0)

    def test_single_char_different(self):
        self.assertAlmostEqual(cosine_similarity("a", "b"), 0.0)

    def test_completely_different(self):
        self.assertAlmostEqual(cosine_similarity("ab", "cd"), 0.0)

    def test_type_errors(self):
        for value in (None, 123, 3.14, ["a"], {"a": 1}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    cosine_similarity(value, "b")  # type: ignore[arg-type]
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    cosine_similarity("a", value)  # type: ignore[arg-type]


class TestJaccardSimilarity(unittest.TestCase):
    def test_identical(self):
        self.assertAlmostEqual(jaccard_similarity("hello", "hello"), 1.0)

    def test_both_empty(self):
        self.assertAlmostEqual(jaccard_similarity("", ""), 1.0)

    def test_one_empty(self):
        self.assertAlmostEqual(jaccard_similarity("abc", ""), 0.0)
        self.assertAlmostEqual(jaccard_similarity("", "xyz"), 0.0)

    def test_single_char_identical(self):
        self.assertAlmostEqual(jaccard_similarity("a", "a"), 1.0)
        self.assertAlmostEqual(jaccard_similarity("z", "z"), 1.0)

    def test_single_char_different(self):
        self.assertAlmostEqual(jaccard_similarity("a", "b"), 0.0)

    def test_completely_different(self):
        self.assertAlmostEqual(jaccard_similarity("ab", "cd"), 0.0)

    def test_type_errors(self):
        for value in (None, 123, 3.14, ["a"], {"a": 1}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    jaccard_similarity(value, "b")  # type: ignore[arg-type]
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    jaccard_similarity("a", value)  # type: ignore[arg-type]


class TestJaccardDistance(unittest.TestCase):
    def test_identical(self):
        self.assertAlmostEqual(jaccard_distance("hello", "hello"), 0.0)

    def test_both_empty(self):
        self.assertAlmostEqual(jaccard_distance("", ""), 0.0)

    def test_one_empty(self):
        self.assertAlmostEqual(jaccard_distance("abc", ""), 1.0)
        self.assertAlmostEqual(jaccard_distance("", "xyz"), 1.0)

    def test_completely_different(self):
        self.assertAlmostEqual(jaccard_distance("ab", "cd"), 1.0)

    def test_type_errors(self):
        for value in (None, 123, 3.14, ["a"], {"a": 1}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    jaccard_distance(value, "b")  # type: ignore[arg-type]
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    jaccard_distance("a", value)  # type: ignore[arg-type]


class TestIsPangram(unittest.TestCase):
    def test_pangram(self):
        self.assertTrue(is_pangram("The quick brown fox jumps over the lazy dog"))

    def test_pangram_another(self):
        self.assertTrue(is_pangram("Pack my box with five dozen liquor jugs"))

    def test_pangram_case_insensitive(self):
        self.assertTrue(is_pangram("THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG"))
        self.assertTrue(is_pangram("the quick brown fox jumps over the lazy dog"))

    def test_not_pangram_missing_letters(self):
        self.assertFalse(is_pangram("Hello world"))
        self.assertFalse(is_pangram("abcdefghijklmnopqrstuvwxy"))

    def test_empty_not_pangram(self):
        self.assertFalse(is_pangram(""))

    def test_pangram_ignores_non_alphabetic(self):
        self.assertTrue(is_pangram("The quick brown fox jumps over the lazy dog!"))
        self.assertTrue(is_pangram("The1quick2brown3fox4jumps5over6the7lazy8dog9"))

    def test_non_string_raises(self):
        for value in (None, 123, 3.14, ["a"], {"a": 1}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    is_pangram(value)  # type: ignore[arg-type]


class TestRemoveVowels(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(remove_vowels("hello"), "hll")
        self.assertEqual(remove_vowels("Python"), "Pythn")

    def test_all_vowels(self):
        self.assertEqual(remove_vowels("AEIOU"), "")

    def test_no_vowels(self):
        self.assertEqual(remove_vowels("rhythm"), "rhythm")

    def test_non_string_raises(self):
        for value in (None, 123, 3.14, ["a"], {"a": 1}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    remove_vowels(value)  # type: ignore[arg-type]


class TestRemovePunctuation(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(remove_punctuation("Hello, world!"), "Hello world")

    def test_no_punctuation(self):
        self.assertEqual(remove_punctuation("No punctuation here"), "No punctuation here")

    def test_empty(self):
        self.assertEqual(remove_punctuation(""), "")

    def test_type_error(self):
        with self.assertRaises(TypeError):
            remove_punctuation(123)


class TestStrip(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(strip("  hello  "), "hello")
        self.assertEqual(strip("\thello\n"), "hello")

    def test_no_whitespace(self):
        self.assertEqual(strip("hello"), "hello")

    def test_empty(self):
        self.assertEqual(strip(""), "")

    def test_whitespace_only(self):
        self.assertEqual(strip("   \t\n"), "")

    def test_chars(self):
        self.assertEqual(strip("...hello...", "."), "hello")
        self.assertEqual(strip("xyhelloyx", "xy"), "hello")

    def test_chars_type_error(self):
        with self.assertRaises(TypeError):
            strip("hello", 123)  # type: ignore[arg-type]

    def test_non_string_raises(self):
        for value in (None, 123, 3.14, ["a"], {"a": 1}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    strip(value)  # type: ignore[arg-type]


class TestLstrip(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(lstrip("  hello"), "hello")
        self.assertEqual(lstrip("\thello\n"), "hello\n")

    def test_no_whitespace(self):
        self.assertEqual(lstrip("hello"), "hello")

    def test_empty(self):
        self.assertEqual(lstrip(""), "")

    def test_chars(self):
        self.assertEqual(lstrip("xxxhello", "x"), "hello")
        self.assertEqual(lstrip("xyhello", "xy"), "hello")

    def test_chars_type_error(self):
        with self.assertRaises(TypeError):
            lstrip("hello", 123)  # type: ignore[arg-type]

    def test_non_string_raises(self):
        for value in (None, 123, 3.14, ["a"], {"a": 1}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    lstrip(value)  # type: ignore[arg-type]


class TestRstrip(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(rstrip("hello  "), "hello")
        self.assertEqual(rstrip("hello\n\t"), "hello")

    def test_no_whitespace(self):
        self.assertEqual(rstrip("hello"), "hello")

    def test_empty(self):
        self.assertEqual(rstrip(""), "")

    def test_chars(self):
        self.assertEqual(rstrip("hello...", "."), "hello")
        self.assertEqual(rstrip("helloyx", "xy"), "hello")

    def test_chars_type_error(self):
        with self.assertRaises(TypeError):
            rstrip("hello", 123)  # type: ignore[arg-type]

    def test_non_string_raises(self):
        for value in (None, 123, 3.14, ["a"], {"a": 1}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    rstrip(value)  # type: ignore[arg-type]


class TestSplit(unittest.TestCase):
    def test_default_whitespace(self):
        self.assertEqual(split("a b c"), ["a", "b", "c"])
        self.assertEqual(split("a   b\tc\n"), ["a", "b", "c"])

    def test_custom_separator(self):
        self.assertEqual(split("a,b,c", ","), ["a", "b", "c"])
        self.assertEqual(split("a::b::c", "::"), ["a", "b", "c"])

    def test_maxsplit(self):
        self.assertEqual(split("a,b,c", ",", 1), ["a", "b,c"])
        self.assertEqual(split("a b c d", " ", 2), ["a", "b", "c d"])

    def test_empty_string(self):
        self.assertEqual(split(""), [])
        self.assertEqual(split("", ","), [""])

    def test_trailing_separator(self):
        self.assertEqual(split("a,b,", ","), ["a", "b", ""])

    def test_type_error_text(self):
        with self.assertRaises(TypeError):
            split(123)  # type: ignore[arg-type]

    def test_type_error_sep(self):
        with self.assertRaises(TypeError):
            split("a,b", 123)  # type: ignore[arg-type]

    def test_type_error_maxsplit(self):
        with self.assertRaises(TypeError):
            split("a,b", ",", "x")  # type: ignore[arg-type]

    def test_value_error_maxsplit(self):
        with self.assertRaises(ValueError):
            split("a,b", ",", -2)


class TestStartswith(unittest.TestCase):
    def test_basic(self):
        self.assertTrue(startswith("hello world", "hello"))
        self.assertFalse(startswith("hello world", "world"))

    def test_with_start(self):
        self.assertTrue(startswith("hello world", "world", 6))
        self.assertFalse(startswith("hello world", "hello", 6))

    def test_with_end(self):
        self.assertTrue(startswith("hello world", "hello", 0, 5))
        self.assertFalse(startswith("hello world", "world", 0, 5))

    def test_empty_prefix(self):
        self.assertTrue(startswith("hello", ""))
        self.assertTrue(startswith("", ""))

    def test_type_error_text(self):
        with self.assertRaises(TypeError):
            startswith(123, "hello")  # type: ignore[arg-type]

    def test_type_error_prefix(self):
        with self.assertRaises(TypeError):
            startswith("hello", 123)  # type: ignore[arg-type]

    def test_type_error_start(self):
        with self.assertRaises(TypeError):
            startswith("hello", "he", "x")  # type: ignore[arg-type]

    def test_type_error_end(self):
        with self.assertRaises(TypeError):
            startswith("hello", "he", 0, "x")  # type: ignore[arg-type]


class TestEndswith(unittest.TestCase):
    def test_basic(self):
        self.assertTrue(endswith("hello world", "world"))
        self.assertFalse(endswith("hello world", "hello"))

    def test_with_start(self):
        self.assertTrue(endswith("hello world", "world", 6))
        self.assertFalse(endswith("hello world", "hello", 6))

    def test_with_end(self):
        self.assertTrue(endswith("hello world", "hello", 0, 5))
        self.assertFalse(endswith("hello world", "world", 0, 5))

    def test_empty_suffix(self):
        self.assertTrue(endswith("hello", ""))
        self.assertTrue(endswith("", ""))

    def test_type_error_text(self):
        with self.assertRaises(TypeError):
            endswith(123, "world")  # type: ignore[arg-type]

    def test_type_error_suffix(self):
        with self.assertRaises(TypeError):
            endswith("hello", 123)  # type: ignore[arg-type]

    def test_type_error_start(self):
        with self.assertRaises(TypeError):
            endswith("hello", "lo", "x")  # type: ignore[arg-type]

    def test_type_error_end(self):
        with self.assertRaises(TypeError):
            endswith("hello", "lo", 0, "x")  # type: ignore[arg-type]


class TestReplace(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(replace("hello world", "world", "Python"), "hello Python")

    def test_multiple_occurrences(self):
        self.assertEqual(replace("aaa", "a", "b"), "bbb")

    def test_count(self):
        self.assertEqual(replace("aaa", "a", "b", 2), "bba")

    def test_no_match(self):
        self.assertEqual(replace("hello", "x", "y"), "hello")

    def test_empty_old(self):
        self.assertEqual(replace("abc", "", "-"), "-a-b-c-")

    def test_type_error_text(self):
        with self.assertRaises(TypeError):
            replace(123, "a", "b")  # type: ignore[arg-type]

    def test_type_error_old(self):
        with self.assertRaises(TypeError):
            replace("hello", 123, "b")  # type: ignore[arg-type]

    def test_type_error_new(self):
        with self.assertRaises(TypeError):
            replace("hello", "a", 123)  # type: ignore[arg-type]

    def test_type_error_count(self):
        with self.assertRaises(TypeError):
            replace("hello", "a", "b", "x")  # type: ignore[arg-type]


class TestCount(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(count("hello world", "l"), 3)

    def test_overlapping_not_counted(self):
        self.assertEqual(count("aaa", "aa"), 1)

    def test_with_start_end(self):
        self.assertEqual(count("hello world", "l", 0, 5), 2)
        self.assertEqual(count("hello world", "l", 6), 1)

    def test_empty_sub(self):
        self.assertEqual(count("abc", ""), 4)

    def test_type_error_text(self):
        with self.assertRaises(TypeError):
            count(123, "a")  # type: ignore[arg-type]

    def test_type_error_sub(self):
        with self.assertRaises(TypeError):
            count("hello", 123)  # type: ignore[arg-type]

    def test_type_error_start(self):
        with self.assertRaises(TypeError):
            count("hello", "l", "x")  # type: ignore[arg-type]

    def test_type_error_end(self):
        with self.assertRaises(TypeError):
            count("hello", "l", 0, "x")  # type: ignore[arg-type]


class TestFind(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(find("hello world", "world"), 6)

    def test_not_found(self):
        self.assertEqual(find("hello world", "xyz"), -1)

    def test_with_start(self):
        self.assertEqual(find("hello world", "o", 5), 7)

    def test_with_end(self):
        self.assertEqual(find("hello world", "o", 0, 5), 4)

    def test_empty_sub(self):
        self.assertEqual(find("hello", ""), 0)
        self.assertEqual(find("hello", "", 3), 3)

    def test_type_error_text(self):
        with self.assertRaises(TypeError):
            find(123, "a")  # type: ignore[arg-type]

    def test_type_error_sub(self):
        with self.assertRaises(TypeError):
            find("hello", 123)  # type: ignore[arg-type]

    def test_type_error_start(self):
        with self.assertRaises(TypeError):
            find("hello", "l", "x")  # type: ignore[arg-type]

    def test_type_error_end(self):
        with self.assertRaises(TypeError):
            find("hello", "l", 0, "x")  # type: ignore[arg-type]


class TestIsalnum(unittest.TestCase):
    def test_alnum(self):
        self.assertTrue(isalnum("hello123"))
        self.assertTrue(isalnum("abc"))
        self.assertTrue(isalnum("123"))

    def test_not_alnum(self):
        self.assertFalse(isalnum("hello world"))
        self.assertFalse(isalnum("hello!"))
        self.assertFalse(isalnum(""))

    def test_unicode(self):
        self.assertTrue(isalnum("café123"))
        self.assertFalse(isalnum("café!"))

    def test_type_error(self):
        for value in (None, 123, 3.14, ["a"], {"a": 1}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    isalnum(value)  # type: ignore[arg-type]


class TestIsalpha(unittest.TestCase):
    def test_alpha(self):
        self.assertTrue(isalpha("hello"))
        self.assertTrue(isalpha("ABC"))

    def test_not_alpha(self):
        self.assertFalse(isalpha("hello123"))
        self.assertFalse(isalpha("hello world"))
        self.assertFalse(isalpha(""))

    def test_unicode(self):
        self.assertTrue(isalpha("café"))
        self.assertFalse(isalpha("café123"))

    def test_type_error(self):
        for value in (None, 123, 3.14, ["a"], {"a": 1}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    isalpha(value)  # type: ignore[arg-type]


class TestIsdigit(unittest.TestCase):
    def test_digit(self):
        self.assertTrue(isdigit("12345"))
        self.assertTrue(isdigit("0"))

    def test_not_digit(self):
        self.assertFalse(isdigit("123abc"))
        self.assertFalse(isdigit("-123"))
        self.assertFalse(isdigit(""))
        self.assertFalse(isdigit("12.3"))

    def test_unicode_digits(self):
        self.assertTrue(isdigit("１２３"))

    def test_type_error(self):
        for value in (None, 123, 3.14, ["a"], {"a": 1}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    isdigit(value)  # type: ignore[arg-type]


class TestIslower(unittest.TestCase):
    def test_lower(self):
        self.assertTrue(islower("hello"))
        self.assertTrue(islower("hello world"))

    def test_not_lower(self):
        self.assertFalse(islower("Hello"))
        self.assertFalse(islower("HELLO"))
        self.assertFalse(islower("123"))
        self.assertFalse(islower(""))

    def test_no_cased_chars(self):
        self.assertFalse(islower("123"))
        self.assertFalse(islower("!@#"))

    def test_unicode(self):
        self.assertTrue(islower("café"))
        self.assertFalse(islower("CAFÉ"))

    def test_type_error(self):
        for value in (None, 123, 3.14, ["a"], {"a": 1}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    islower(value)  # type: ignore[arg-type]


class TestIsupper(unittest.TestCase):
    def test_upper(self):
        self.assertTrue(isupper("HELLO"))
        self.assertTrue(isupper("HELLO WORLD"))

    def test_not_upper(self):
        self.assertFalse(isupper("Hello"))
        self.assertFalse(isupper("hello"))
        self.assertFalse(isupper("123"))
        self.assertFalse(isupper(""))

    def test_no_cased_chars(self):
        self.assertFalse(isupper("123"))
        self.assertFalse(isupper("!@#"))

    def test_unicode(self):
        self.assertTrue(isupper("CAFÉ"))
        self.assertFalse(isupper("café"))

    def test_type_error(self):
        for value in (None, 123, 3.14, ["a"], {"a": 1}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    isupper(value)  # type: ignore[arg-type]


class TestIsspace(unittest.TestCase):
    def test_space(self):
        self.assertTrue(isspace(" "))
        self.assertTrue(isspace("\t\n\r"))

    def test_not_space(self):
        self.assertFalse(isspace("hello"))
        self.assertFalse(isspace(""))
        self.assertFalse(isspace(" hello "))

    def test_type_error(self):
        for value in (None, 123, 3.14, ["a"], {"a": 1}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    isspace(value)  # type: ignore[arg-type]


class TestIstitle(unittest.TestCase):
    def test_title(self):
        self.assertTrue(istitle("Hello World"))
        self.assertTrue(istitle("Hello"))

    def test_not_title(self):
        self.assertFalse(istitle("hello world"))
        self.assertFalse(istitle("Hello world"))
        self.assertFalse(istitle(""))
        self.assertFalse(istitle("HELLO WORLD"))

    def test_type_error(self):
        for value in (None, 123, 3.14, ["a"], {"a": 1}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    istitle(value)  # type: ignore[arg-type]


class TestJoin(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(join(", ", ["a", "b", "c"]), "a, b, c")

    def test_empty_separator(self):
        self.assertEqual(join("", ["hello", "world"]), "helloworld")

    def test_empty_iterable(self):
        self.assertEqual(join(", ", []), "")

    def test_single_element(self):
        self.assertEqual(join(", ", ["single"]), "single")

    def test_type_error_text(self):
        with self.assertRaises(TypeError):
            join(123, ["a", "b"])  # type: ignore[arg-type]

    def test_type_error_iterable(self):
        with self.assertRaises(TypeError):
            join(", ", ["a", 123])  # type: ignore[arg-type]


class TestZfill(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(zfill("42", 5), "00042")

    def test_negative_number(self):
        self.assertEqual(zfill("-42", 5), "-0042")

    def test_width_less_than_length(self):
        self.assertEqual(zfill("hello", 3), "hello")

    def test_zero_width(self):
        self.assertEqual(zfill("42", 0), "42")

    def test_type_error_text(self):
        with self.assertRaises(TypeError):
            zfill(123, 5)  # type: ignore[arg-type]

    def test_type_error_width(self):
        with self.assertRaises(TypeError):
            zfill("42", "x")  # type: ignore[arg-type]


class TestCenter(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(center("hello", 10), "  hello   ")

    def test_custom_fillchar(self):
        self.assertEqual(center("hello", 10, "-"), "--hello---")

    def test_width_less_than_length(self):
        self.assertEqual(center("hello", 3), "hello")

    def test_odd_padding(self):
        self.assertEqual(center("hi", 5), "  hi ")

    def test_type_error_text(self):
        with self.assertRaises(TypeError):
            center(123, 5)  # type: ignore[arg-type]

    def test_type_error_width(self):
        with self.assertRaises(TypeError):
            center("hello", "x")  # type: ignore[arg-type]

    def test_type_error_fillchar(self):
        with self.assertRaises(TypeError):
            center("hello", 5, 123)  # type: ignore[arg-type]

    def test_value_error_fillchar(self):
        with self.assertRaises(ValueError):
            center("hello", 5, "ab")


class TestLjust(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(ljust("hello", 10), "hello     ")

    def test_custom_fillchar(self):
        self.assertEqual(ljust("hello", 10, "-"), "hello-----")

    def test_width_less_than_length(self):
        self.assertEqual(ljust("hello", 3), "hello")

    def test_type_error_text(self):
        with self.assertRaises(TypeError):
            ljust(123, 5)  # type: ignore[arg-type]

    def test_type_error_width(self):
        with self.assertRaises(TypeError):
            ljust("hello", "x")  # type: ignore[arg-type]

    def test_type_error_fillchar(self):
        with self.assertRaises(TypeError):
            ljust("hello", 5, 123)  # type: ignore[arg-type]

    def test_value_error_fillchar(self):
        with self.assertRaises(ValueError):
            ljust("hello", 5, "ab")


class TestRjust(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(rjust("hello", 10), "     hello")

    def test_custom_fillchar(self):
        self.assertEqual(rjust("hello", 10, "-"), "-----hello")

    def test_width_less_than_length(self):
        self.assertEqual(rjust("hello", 3), "hello")

    def test_type_error_text(self):
        with self.assertRaises(TypeError):
            rjust(123, 5)  # type: ignore[arg-type]

    def test_type_error_width(self):
        with self.assertRaises(TypeError):
            rjust("hello", "x")  # type: ignore[arg-type]

    def test_type_error_fillchar(self):
        with self.assertRaises(TypeError):
            rjust("hello", 5, 123)  # type: ignore[arg-type]

    def test_value_error_fillchar(self):
        with self.assertRaises(ValueError):
            rjust("hello", 5, "ab")


class TestRemoveprefix(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(removeprefix("hello world", "hello "), "world")

    def test_prefix_not_present(self):
        self.assertEqual(removeprefix("hello world", "hi "), "hello world")

    def test_empty_prefix(self):
        self.assertEqual(removeprefix("hello", ""), "hello")

    def test_empty_text(self):
        self.assertEqual(removeprefix("", "prefix"), "")

    def test_exact_match(self):
        self.assertEqual(removeprefix("hello", "hello"), "")

    def test_unicode(self):
        self.assertEqual(removeprefix("café au lait", "café "), "au lait")

    def test_type_error_text(self):
        with self.assertRaises(TypeError):
            removeprefix(123, "hello")  # type: ignore[arg-type]

    def test_type_error_prefix(self):
        with self.assertRaises(TypeError):
            removeprefix("hello", 123)  # type: ignore[arg-type]

    def test_non_string_types(self):
        for value in (None, 3.14, ["a"], {"a": 1}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    removeprefix(value, "hello")  # type: ignore[arg-type]
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    removeprefix("hello", value)  # type: ignore[arg-type]


class TestRemovesuffix(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(removesuffix("hello world", " world"), "hello")

    def test_suffix_not_present(self):
        self.assertEqual(removesuffix("hello world", " suffix"), "hello world")

    def test_empty_suffix(self):
        self.assertEqual(removesuffix("hello", ""), "hello")

    def test_empty_text(self):
        self.assertEqual(removesuffix("", "suffix"), "")

    def test_exact_match(self):
        self.assertEqual(removesuffix("hello", "hello"), "")

    def test_unicode(self):
        self.assertEqual(removesuffix("café au lait", " au lait"), "café")

    def test_type_error_text(self):
        with self.assertRaises(TypeError):
            removesuffix(123, "world")  # type: ignore[arg-type]

    def test_type_error_suffix(self):
        with self.assertRaises(TypeError):
            removesuffix("hello", 123)  # type: ignore[arg-type]

    def test_non_string_types(self):
        for value in (None, 3.14, ["a"], {"a": 1}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    removesuffix(value, "world")  # type: ignore[arg-type]
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    removesuffix("hello", value)  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()
