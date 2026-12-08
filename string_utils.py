"""Advanced string manipulation utilities."""

import math
import re
import string
import textwrap
from typing import List, Optional

__all__: List[str] = [
    "slugify",
    "camel_to_snake",
    "snake_to_camel",
    "is_isogram",
    "is_anagram",
    "is_palindrome",
    "is_pangram",
    "pluralize",
    "truncate",
    "wrap_text",
    "indent_text",
    "remove_extra_whitespace",
    "remove_blank_lines",
    "truncate_words",
    "wrap_words",
    "title_case",
    "dedent_text",
    "reverse_words",
    "remove_vowels",
    "split_paragraphs",
    "cosine_similarity",
    "count_words",
    "has_words",
    "levenshtein_distance",
    "levenshtein_similarity",
    "hamming_distance",
    "damerau_levenshtein_distance",
    "jaro_similarity",
    "jaro_winkler_similarity",
    "jaro_distance",
    "jaro_winkler_distance",
    "jaccard_similarity",
    "jaccard_distance",
    "cosine_distance",
    "remove_punctuation",
    "lstrip",
    "rstrip",
    "strip",
    "split",
    "startswith",
    "endswith",
    "replace",
    "count",
    "find",
    "isalnum",
    "isalpha",
    "isdigit",
    "islower",
    "isupper",
    "isspace",
    "istitle",
    "join",
    "zfill",
    "center",
    "ljust",
    "rjust",
    "removeprefix",
    "removesuffix",
]

_SMALL_WORDS = {
    "a",
    "an",
    "and",
    "as",
    "at",
    "but",
    "by",
    "en",
    "for",
    "if",
    "in",
    "nor",
    "of",
    "on",
    "or",
    "per",
    "the",
    "to",
    "via",
    "vs",
}


def _require_string(value: str, name: str) -> str:
    """Validate that ``value`` is a string, raising ``TypeError`` otherwise.

    Args:
        value: The value to validate.
        name: The argument name used in error messages.

    Returns:
        The validated string.

    Raises:
        TypeError: If ``value`` is not a string.
    """
    if not isinstance(value, str):
        raise TypeError(f"{name} must be a string")
    return value


def slugify(text: str) -> str:
    """Convert a string to a URL-friendly slug.

    Lowercases the text, replaces whitespace and underscores with hyphens,
    removes non-alphanumeric characters (except hyphens), and collapses
    consecutive hyphens.

    Args:
        text: The string to slugify.

    Returns:
        A URL-friendly slug.

    Raises:
        TypeError: If ``text`` is not a string.

    Examples:
        >>> slugify("Hello World")
        'hello-world'
        >>> slugify("  Python   is   Great!  ")
        'python-is-great'
        >>> slugify("already-a-slug")
        'already-a-slug'
    """
    _require_string(text, "text")
    slug = text.lower()
    slug = re.sub(r"[^\w\s-]", "", slug)
    slug = re.sub(r"[\s_]+", "-", slug).strip("-")
    slug = re.sub(r"-{2,}", "-", slug)
    return slug


def camel_to_snake(text: str) -> str:
    """Convert a camelCase or PascalCase string to snake_case.

    Args:
        text: The camelCase or PascalCase string to convert.

    Returns:
        The snake_case equivalent.

    Raises:
        TypeError: If ``text`` is not a string.

    Examples:
        >>> camel_to_snake("helloWorld")
        'hello_world'
        >>> camel_to_snake("XMLParser")
        'xml_parser'
        >>> camel_to_snake("already_snake")
        'already_snake'
    """
    _require_string(text, "text")
    snake = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", text)
    snake = re.sub(r"([a-z\d])([A-Z])", r"\1_\2", snake)
    snake = snake.replace("-", "_").lower()
    return snake


def snake_to_camel(text: str) -> str:
    """Convert a snake_case string to camelCase.

    Args:
        text: The snake_case string to convert.

    Returns:
        The camelCase equivalent.

    Raises:
        TypeError: If ``text`` is not a string.

    Examples:
        >>> snake_to_camel("hello_world")
        'helloWorld'
        >>> snake_to_camel("xml_parser")
        'xmlParser'
        >>> snake_to_camel("alreadyCamel")
        'alreadyCamel'
    """
    _require_string(text, "text")
    if "_" not in text:
        return text
    parts = text.split("_")
    camel = parts[0].lower()
    for part in parts[1:]:
        camel += part[:1].upper() + part[1:].lower() if part else ""
    return camel


def pluralize(word: str, count: Optional[int] = None) -> str:
    """Return the plural form of an English word.

    Applies simple inflection rules: words ending in ``s``, ``x``, ``z``,
    ``ch``, or ``sh`` take ``-es``; words ending in a consonant plus ``y``
    take ``-ies``; all others take ``-s``. When ``count`` is ``1`` (or not
    given), the singular form is returned.

    Args:
        word: The singular word to pluralize.
        count: Optional count. When ``1``, returns the singular form.

    Returns:
        The plural (or singular when count is 1) form of the word.

    Raises:
        TypeError: If ``word`` is not a string.

    Examples:
        >>> pluralize("cat")
        'cats'
        >>> pluralize("cat", 2)
        'cats'
        >>> pluralize("cat", 1)
        'cat'
        >>> pluralize("bus")
        'buses'
        >>> pluralize("baby")
        'babies'
    """
    _require_string(word, "word")
    if count == 1:
        return word
    if re.search(r"[sxz]$", word) or re.search(r"(?:ch|sh)$", word):
        return word + "es"
    if re.search(r"[^aeiou]y$", word):
        return word[:-1] + "ies"
    return word + "s"


def truncate(text: str, length: int, suffix: str = "...") -> str:
    """Truncate a string to the given length, appending a suffix.

    If the string is shorter than or equal to ``length``, it is returned
    unchanged. The suffix is included within the length limit.

    Args:
        text: The string to truncate.
        length: Maximum length of the result including the suffix.
        suffix: Suffix appended when truncation occurs (default: "...").

    Returns:
        The truncated string.

    Raises:
        TypeError: If ``text`` or ``suffix`` is not a string.
        ValueError: If ``length`` is negative.

    Examples:
        >>> truncate("Hello, world!", 5)
        'He...'
        >>> truncate("Hi", 10)
        'Hi'
        >>> truncate("Hello, world!", 8, suffix="")
        'Hello, w'
    """
    _require_string(text, "text")
    _require_string(suffix, "suffix")
    if length < 0:
        raise ValueError("length must be non-negative")
    if len(text) <= length:
        return text
    if length < len(suffix):
        return suffix[:length]
    return text[: length - len(suffix)] + suffix


def wrap_text(text: str, width: int = 70) -> str:
    """Wrap a string to the specified line width.

    Args:
        text: The string to wrap.
        width: Maximum line width (default: 70).

    Returns:
        The wrapped string with newlines inserted.

    Raises:
        TypeError: If ``text`` is not a string.
        ValueError: If ``width`` is not positive.

    Examples:
        >>> wrap_text("hello world", 5)
        'hello\\nworld'
    """
    _require_string(text, "text")
    if width <= 0:
        raise ValueError("width must be positive")
    return textwrap.fill(text, width=width)


def wrap_words(text: str, width: int = 70, break_long_words: bool = True) -> str:
    """Wrap *text* into lines of at most *width* characters.

    Words are split on whitespace and greedily packed into lines. A word
    that does not fit on the current line starts a new line. When
    *break_long_words* is True, words longer than *width* are broken into
    chunks of at most *width* characters.

    Args:
        text: The string to wrap.
        width: Maximum line width (default: 70).
        break_long_words: Whether to break words longer than *width*.

    Returns:
        The wrapped string with newlines inserted.

    Raises:
        TypeError: If ``text`` is not a string, ``width`` is not an int,
            or ``break_long_words`` is not a bool.
        ValueError: If ``width`` is not positive.

    Examples:
        >>> wrap_words("hello world", 5)
        'hello\\nworld'
        >>> wrap_words("abcdefghij", 4, False)
        'abcdefghij'
    """
    _require_string(text, "text")
    if not isinstance(width, int) or isinstance(width, bool):
        raise TypeError("width must be an integer")
    if width <= 0:
        raise ValueError("width must be positive")
    if not isinstance(break_long_words, bool):
        raise TypeError("break_long_words must be a bool")

    tokens = []
    for word in text.split():
        if break_long_words and len(word) > width:
            for i in range(0, len(word), width):
                tokens.append(word[i : i + width])
        else:
            tokens.append(word)

    lines: List[str] = []
    current = ""
    for token in tokens:
        if not current:
            current = token
        elif len(current) + 1 + len(token) <= width:
            current += " " + token
        else:
            lines.append(current)
            current = token
    if current:
        lines.append(current)
    return "\n".join(lines)


def indent_text(text: str, prefix: str = "    ") -> str:
    """Indent every line of a string with the given prefix.

    Args:
        text: The string to indent.
        prefix: The prefix to prepend to each line (default: four spaces).

    Returns:
        The indented string.

    Raises:
        TypeError: If ``text`` or ``prefix`` is not a string.

    Examples:
        >>> indent_text("line1\\nline2", "  ")
        '  line1\\n  line2'
    """
    _require_string(text, "text")
    _require_string(prefix, "prefix")
    lines = text.split("\n")
    return "\n".join(prefix + line for line in lines)


def dedent_text(text: str) -> str:
    """Remove the common leading whitespace from every line in *text*.

    This is the inverse of :func:`indent_text`: it finds the minimum
    indentation (spaces or tabs) among non-blank lines and strips that
    much whitespace from the start of every line. Blank lines are left
    untouched. When the common indentation is zero (or there are no
    non-blank lines), *text* is returned unchanged.

    Args:
        text: The string to dedent.

    Returns:
        The dedented string.

    Raises:
        TypeError: If ``text`` is not a string.

    Examples:
        >>> dedent_text("    hello\\n      world")
        'hello\\n  world'
        >>> dedent_text("\\n    hello\\n\\n    world\\n")
        '\\nhello\\n\\nworld\\n'
        >>> dedent_text("no indent")
        'no indent'
    """
    _require_string(text, "text")
    if not text:
        return text
    lines = text.split("\n")
    min_indent: Optional[int] = None
    for line in lines:
        if line.strip() == "":
            continue
        indent = 0
        for ch in line:
            if ch == " ":
                indent += 1
            elif ch == "\t":
                indent += 4  # treat tabs as 4 spaces
            else:
                break
        if min_indent is None or indent < min_indent:
            min_indent = indent
    if not min_indent:
        return text
    result: List[str] = []
    for line in lines:
        if line.strip() == "":
            result.append(line)
            continue
        # Strip min_indent worth of leading whitespace (tabs count as 4)
        chars = list(line)
        j = 0
        stripped = 0
        while j < len(chars) and stripped < min_indent:
            if chars[j] == " ":
                stripped += 1
                j += 1
            elif chars[j] == "\t":
                stripped += 4
                j += 1
            else:
                break
        result.append("".join(chars[j:]))
    return "\n".join(result)


def remove_extra_whitespace(text: str) -> str:
    """Collapse runs of whitespace into single spaces and strip edges.

    Args:
        text: The string to clean.

    Returns:
        The string with normalized whitespace.

    Raises:
        TypeError: If ``text`` is not a string.

    Examples:
        >>> remove_extra_whitespace("  hello   world  ")
        'hello world'
        >>> remove_extra_whitespace("a\\n\\tb")
        'a b'
    """
    _require_string(text, "text")
    return " ".join(text.split())


def remove_blank_lines(text: str) -> str:
    """Remove blank (whitespace-only) lines from *text*.

    Args:
        text: The text to filter.

    Returns:
        *text* with every blank line removed, preserving order of the
        remaining lines and the original newline structure otherwise.

    Raises:
        TypeError: If *text* is not a string.

    Examples:
        >>> remove_blank_lines("a\\n\\nb\\n\\n\\nc")
        'a\\nb\\nc'
        >>> remove_blank_lines("")
        ''
    """
    _require_string(text, "text")
    if not text:
        return text
    lines = text.split("\n")
    result = [line for line in lines if line.strip() != ""]
    return "\n".join(result)


def truncate_words(text: str, max_words: int, suffix: str = "...") -> str:
    """Truncate a string to at most *max_words* words, appending *suffix*.

    Words are runs of non-whitespace characters separated by whitespace.
    If the number of words is less than or equal to *max_words*, *text* is
    returned unchanged. When truncation occurs, *suffix* is appended after
    a single space following the last kept word.

    Args:
        text: The string to truncate.
        max_words: Maximum number of words to keep.
        suffix: Suffix appended when truncation occurs (default: "...").

    Returns:
        The truncated string.

    Raises:
        TypeError: If *text* or *suffix* is not a string.
        ValueError: If *max_words* is negative.

    Examples:
        >>> truncate_words("the quick brown fox", 2)
        'the quick...'
        >>> truncate_words("hi", 5)
        'hi'
        >>> truncate_words("hi", 2)
        'hi'
    """
    _require_string(text, "text")
    _require_string(suffix, "suffix")
    if not isinstance(max_words, int) or isinstance(max_words, bool):
        raise TypeError("max_words must be an integer")
    if max_words < 0:
        raise ValueError("max_words must be non-negative")
    words = text.split()
    if len(words) <= max_words:
        return text
    return " ".join(words[:max_words]) + suffix


def title_case(text: str, small_words: Optional[List[str]] = None) -> str:
    """Convert a string to title case.

    Major words are capitalized; small words (articles, conjunctions,
    prepositions) are lowercased unless they are the first or last word.

    Args:
        text: The string to convert.
        small_words: Optional list of words to keep lowercase. Defaults to a
            standard set of English small words.

    Returns:
        The title-cased string.

    Raises:
        TypeError: If ``text`` is not a string.

    Examples:
        >>> title_case("hello world")
        'Hello World'
        >>> title_case("the quick brown fox")
        'The Quick Brown Fox'
        >>> title_case("war and peace")
        'War and Peace'
    """
    _require_string(text, "text")
    if small_words is None:
        small = _SMALL_WORDS
    else:
        small = {w.lower() for w in small_words}
    words = text.split()
    if not words:
        return text
    result: List[str] = []
    for i, word in enumerate(words):
        if i == 0 or i == len(words) - 1 or word.lower() not in small:
            result.append(word.capitalize())
        else:
            result.append(word.lower())
    return " ".join(result)


def is_isogram(text: str) -> bool:
    """Return True if *text* is an isogram (no repeating letters).

    An isogram is a word or phrase in which no letter appears more than
    once. The check is case-insensitive and ignores non-letter characters.

    Args:
        text: The string to check.

    Returns:
        True if *text* is an isogram, False otherwise. The empty string
        is considered an isogram.

    Raises:
        TypeError: If ``text`` is not a string.

    Examples:
        >>> is_isogram("abc")
        True
        >>> is_isogram("hello")
        False
        >>> is_isogram("")
        True
        >>> is_isogram("Emily Jung Schwartzkopf")
        True
    """
    _require_string(text, "text")
    seen: set[str] = set()
    for ch in text.lower():
        if ch.isalpha():
            if ch in seen:
                return False
            seen.add(ch)
    return True


def is_anagram(text1: str, text2: str) -> bool:
    """Return True if *text1* and *text2* are anagrams of each other.

    Two strings are anagrams when they contain the same characters in the
    same quantities, ignoring case and whitespace. The empty string is an
    anagram of itself.

    Args:
        text1: The first string to compare.
        text2: The second string to compare.

    Returns:
        True if *text1* and *text2* are anagrams, False otherwise.

    Raises:
        TypeError: If either *text1* or *text2* is not a string.

    Examples:
        >>> is_anagram("listen", "silent")
        True
        >>> is_anagram("Hello", "hello")
        True
        >>> is_anagram("dormitory", "dirty room")
        True
        >>> is_anagram("hello", "world")
        False
        >>> is_anagram("", "")
        True
    """
    _require_string(text1, "text1")
    _require_string(text2, "text2")
    normalized1 = sorted(text1.lower().replace(" ", ""))
    normalized2 = sorted(text2.lower().replace(" ", ""))
    return normalized1 == normalized2


def is_palindrome(text: str) -> bool:
    """Return True if *text* is a palindrome.

    A palindrome reads the same forward and backward. The check is
    case-insensitive and ignores whitespace and non-letter characters.

    Args:
        text: The string to check.

    Returns:
        True if *text* is a palindrome, False otherwise. The empty string
        is considered a palindrome.

    Raises:
        TypeError: If *text* is not a string.

    Examples:
        >>> is_palindrome("madam")
        True
        >>> is_palindrome("A man a plan a canal Panama")
        True
        >>> is_palindrome("hello")
        False
        >>> is_palindrome("")
        True
    """
    _require_string(text, "text")
    normalized = ""
    for ch in text.lower():
        if ch.isalnum():
            normalized += ch
    return normalized == normalized[::-1]


def reverse_words(text: str) -> str:
    """Reverse the order of words in a string.

    Args:
        text: The string whose words should be reversed.

    Returns:
        A string with the words in reverse order.

    Raises:
        TypeError: If ``text`` is not a string.

    Examples:
        >>> reverse_words("hello world")
        'world hello'
        >>> reverse_words("a b c")
        'c b a'
    """
    _require_string(text, "text")
    return " ".join(text.split()[::-1])


def remove_vowels(text: str) -> str:
    """Remove all vowels from *text*.

    Args:
        text: The string to process.

    Returns:
        A copy of *text* with all vowels removed. Case-insensitive.

    Raises:
        TypeError: If *text* is not a string.

    Examples:
        >>> remove_vowels("hello")
        'hll'
        >>> remove_vowels("AEIOU")
        ''
        >>> remove_vowels("Python")
        'Pythn'
    """
    _require_string(text, "text")
    return "".join(ch for ch in text if ch.lower() not in "aeiou")


def split_paragraphs(text: str) -> List[str]:
    """Split *text* into paragraphs separated by blank lines.

    Paragraphs are separated by one or more blank lines (lines containing
    only whitespace). Leading and trailing blank lines are ignored, and
    line endings are normalized.

    Args:
        text: The text to split into paragraphs.

    Returns:
        A list of paragraph strings with internal line breaks preserved.

    Raises:
        TypeError: If *text* is not a string.

    Examples:
        >>> split_paragraphs("Hello\\n\\nWorld")
        ['Hello', 'World']
        >>> split_paragraphs("A\\nB\\n\\nC")
        ['A\\nB', 'C']
        >>> split_paragraphs("")
        []
        >>> split_paragraphs("   \\n\\n   ")
        []
    """
    _require_string(text, "text")
    if not text:
        return []
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    paragraphs = re.split(r"\n[ \t]*\n+", normalized)
    result: List[str] = []
    for para in paragraphs:
        stripped = para.strip()
        if stripped == "":
            continue
        result.append(stripped)
    return result


def count_words(text: str) -> int:
    """Count the whitespace-separated words in *text*.

    Args:
        text: The string whose words should be counted.

    Returns:
        The number of words in *text*.

    Raises:
        TypeError: If *text* is not a string.

    Examples:
        >>> count_words("hello world")
        2
        >>> count_words("  a   b  c ")
        3
        >>> count_words("")
        0
    """
    _require_string(text, "text")
    return len(text.split())


def has_words(text: str) -> bool:
    """Return True if *text* contains at least one whitespace-delimited word.

    This is a boolean companion to :func:`count_words`; it returns ``True``
    when *text* contains one or more whitespace-delimited words and ``False``
    otherwise (including empty or whitespace-only text).

    Args:
        text: The string to inspect.

    Returns:
        ``True`` if *text* contains at least one word, ``False`` otherwise.

    Raises:
        TypeError: If *text* is not a string.

    Examples:
        >>> has_words("Hello world")
        True
        >>> has_words("")
        False
        >>> has_words("   ")
        False
    """
    _require_string(text, "text")
    return count_words(text) > 0


def levenshtein_distance(text1: str, text2: str) -> int:
    """Return the Levenshtein edit distance between two strings.

    The edit distance is the minimum number of single-character edits
    (insertions, deletions, or substitutions) required to transform
    *text1* into *text2*. The computation is case-sensitive and uses the
    classic dynamic-programming algorithm with O(len(text1) * len(text2))
    time and O(min(len(text1), len(text2))) space.

    Args:
        text1: The first string to compare.
        text2: The second string to compare.

    Returns:
        The integer edit distance between *text1* and *text2*. Zero means
        the strings are identical.

    Raises:
        TypeError: If either *text1* or *text2* is not a string.

    Examples:
        >>> levenshtein_distance("kitten", "sitting")
        3
        >>> levenshtein_distance("", "")
        0
        >>> levenshtein_distance("abc", "abc")
        0
        >>> levenshtein_distance("flaw", "lawn")
        2
    """
    _require_string(text1, "text1")
    _require_string(text2, "text2")

    # Keep the shorter string as the inner loop dimension to minimize memory.
    if len(text1) < len(text2):
        text1, text2 = text2, text1

    previous = list(range(len(text2) + 1))
    for i, char1 in enumerate(text1, start=1):
        current = [i]
        for j, char2 in enumerate(text2, start=1):
            cost = 0 if char1 == char2 else 1
            current.append(
                min(
                    current[j - 1] + 1,  # insertion
                    previous[j] + 1,  # deletion
                    previous[j - 1] + cost,  # substitution
                )
            )
        previous = current
    return previous[-1]


def levenshtein_similarity(text1: str, text2: str) -> float:
    """Return the normalized Levenshtein similarity of two strings.

    The result is in [0, 1] where 1 means the strings are identical.

    Args:
        text1: The first string to compare.
        text2: The second string to compare.

    Returns:
        The normalized similarity as a float between 0 and 1.

    Raises:
        TypeError: If either *text1* or *text2* is not a string.
    """
    _require_string(text1, "text1")
    _require_string(text2, "text2")
    max_len = max(len(text1), len(text2))
    if max_len == 0:
        return 1.0
    return 1.0 - levenshtein_distance(text1, text2) / max_len


def hamming_distance(text1: str, text2: str) -> int:
    """Compute the Hamming distance between two strings of equal length.

    Args:
        text1: The first string.
        text2: The second string.

    Returns:
        The number of positions at which the corresponding characters differ.

    Raises:
        TypeError: If either argument is not a string.
        ValueError: If the strings have different lengths.

    Examples:
        >>> hamming_distance("karolin", "kathrin")
        3
        >>> hamming_distance("1011101", "1001001")
        2
        >>> hamming_distance("abc", "abc")
        0
    """
    _require_string(text1, "text1")
    _require_string(text2, "text2")
    if len(text1) != len(text2):
        raise ValueError("strings must have equal length")
    distance = 0
    for c1, c2 in zip(text1, text2):
        if c1 != c2:
            distance += 1
    return distance


def damerau_levenshtein_distance(text1: str, text2: str) -> int:
    """Return the Damerau-Levenshtein distance between two strings.

    The distance is the minimum number of single-character edits
    (insertions, deletions, substitutions, or transpositions of two
    adjacent characters) required to transform *text1* into *text2*.
    A transposition counts as a single edit, unlike the plain Levenshtein
    distance where it counts as two. This implementation uses the
    optimal-string-alignment (restricted edit-distance) algorithm, where
    no substring is edited more than once, and runs in O(len(text1) *
    len(text2)) time with O(min(len(text1), len(text2))) space. The
    computation is case-sensitive.

    Args:
        text1: The first string to compare.
        text2: The second string to compare.

    Returns:
        The integer edit distance between *text1* and *text2*. Zero means
        the strings are identical.

    Raises:
        TypeError: If either *text1* or *text2* is not a string.

    Examples:
        >>> damerau_levenshtein_distance("ca", "ac")
        1
        >>> damerau_levenshtein_distance("abc", "abc")
        0
        >>> damerau_levenshtein_distance("", "")
        0
        >>> damerau_levenshtein_distance("kitten", "sitting")
        3
    """
    _require_string(text1, "text1")
    _require_string(text2, "text2")

    # Keep the longer string as the rows to minimize the column width.
    if len(text1) < len(text2):
        text1, text2 = text2, text1

    n = len(text1)
    m = len(text2)

    # row_minus1 holds the previous row (i - 1); row_minus2 holds the row
    # before that (i - 2), needed for the transposition term.
    row_minus2 = list(range(m + 1))
    row_minus1 = list(range(m + 1))
    for i in range(1, n + 1):
        row = [i]
        char1 = text1[i - 1]
        for j in range(1, m + 1):
            cost = 0 if char1 == text2[j - 1] else 1
            best = min(
                row[j - 1] + 1,  # insertion
                row_minus1[j] + 1,  # deletion
                row_minus1[j - 1] + cost,  # substitution
            )
            if i > 1 and j > 1 and char1 == text2[j - 2] and text1[i - 2] == text2[j - 1]:
                best = min(best, row_minus2[j - 2] + cost)  # transposition
            row.append(best)
        row_minus2 = row_minus1
        row_minus1 = row
    return row_minus1[-1]


def jaro_similarity(text1: str, text2: str) -> float:
    """Return the Jaro similarity between two strings.

    The Jaro similarity is a measure of similarity between two strings,
    returning a value in [0, 1] where 1 means the strings are identical.

    Args:
        text1: The first string to compare.
        text2: The second string to compare.

    Returns:
        The Jaro similarity as a float between 0 and 1.

    Raises:
        TypeError: If either *text1* or *text2* is not a string.
    """
    _require_string(text1, "text1")
    _require_string(text2, "text2")

    if text1 == text2:
        return 1.0
    if not text1 or not text2:
        return 0.0

    len1 = len(text1)
    len2 = len(text2)
    match_distance = max(len1, len2) // 2 - 1
    if match_distance < 0:
        match_distance = 0

    text1_matches = [False] * len1
    text2_matches = [False] * len2

    matches = 0
    for i in range(len1):
        start = max(0, i - match_distance)
        end = min(i + match_distance + 1, len2)
        for j in range(start, end):
            if text2_matches[j] or text1[i] != text2[j]:
                continue
            text1_matches[i] = True
            text2_matches[j] = True
            matches += 1
            break

    if matches == 0:
        return 0.0

    k = 0
    transpositions = 0
    for i in range(len1):
        if not text1_matches[i]:
            continue
        while not text2_matches[k]:
            k += 1
        if text1[i] != text2[k]:
            transpositions += 1
        k += 1

    jaro = (matches / len1 + matches / len2 + (matches - transpositions / 2) / matches) / 3.0
    return jaro


def jaro_winkler_similarity(text1: str, text2: str, scaling: float = 0.1) -> float:
    """Return the Jaro-Winkler similarity between two strings.

    This is the Jaro similarity with a prefix bonus. The result is in [0, 1]
    where 1 means the strings are identical.

    Args:
        text1: The first string to compare.
        text2: The second string to compare.
        scaling: Scaling factor for the common prefix bonus (default: 0.1).

    Returns:
        The Jaro-Winkler similarity as a float between 0 and 1.

    Raises:
        TypeError: If either *text1* or *text2* is not a string.
        ValueError: If *scaling* is not between 0 and 0.25.
    """
    _require_string(text1, "text1")
    _require_string(text2, "text2")
    if not isinstance(scaling, (int, float)) or isinstance(scaling, bool):
        raise TypeError("scaling must be a number")
    if not math.isfinite(scaling) or scaling < 0 or scaling > 0.25:
        raise ValueError("scaling must be between 0 and 0.25")

    jaro_sim = jaro_similarity(text1, text2)
    prefix = 0
    max_prefix = min(len(text1), len(text2), 4)
    for i in range(max_prefix):
        if text1[i] == text2[i]:
            prefix += 1
        else:
            break
    return jaro_sim + prefix * scaling * (1 - jaro_sim)


def jaro_distance(text1: str, text2: str) -> float:
    """Return the Jaro distance between two strings.

    Jaro distance is defined as ``1 - jaro_similarity(text1, text2)``.
    The result is in [0, 1] where 0 means the strings are identical.

    Args:
        text1: The first string to compare.
        text2: The second string to compare.

    Returns:
        The Jaro distance as a float between 0 and 1.

    Raises:
        TypeError: If either *text1* or *text2* is not a string.
    """
    _require_string(text1, "text1")
    _require_string(text2, "text2")
    return 1.0 - jaro_similarity(text1, text2)


def jaro_winkler_distance(text1: str, text2: str, scaling: float = 0.1) -> float:
    """Return the Jaro-Winkler distance between two strings.

    Jaro-Winkler distance is defined as ``1 - jaro_winkler_similarity(...)``.
    The result is in [0, 1] where 0 means the strings are identical.

    Args:
        text1: The first string to compare.
        text2: The second string to compare.
        scaling: The scaling factor for the common prefix (default: 0.1).
            Must be between 0 and 0.25.

    Returns:
        The Jaro-Winkler distance as a float between 0 and 1.

    Raises:
        TypeError: If either *text1* or *text2* is not a string.
        ValueError: If *scaling* is not between 0 and 0.25.
    """
    _require_string(text1, "text1")
    _require_string(text2, "text2")
    return 1.0 - jaro_winkler_similarity(text1, text2, scaling=scaling)


def cosine_similarity(text1: str, text2: str) -> float:
    """Return the cosine similarity of two strings using character bigrams.

    The result is in [0, 1] where 1 means the strings are identical.

    Args:
        text1: The first string to compare.
        text2: The second string to compare.

    Returns:
        The cosine similarity as a float between 0 and 1.

    Raises:
        TypeError: If either *text1* or *text2* is not a string.
    """
    _require_string(text1, "text1")
    _require_string(text2, "text2")

    # Handle strings too short for bigrams (length < 2)
    if text1 == text2:
        return 1.0
    if len(text1) < 2 or len(text2) < 2:
        return 0.0

    def bigrams(text: str) -> dict[str, int]:
        counts: dict[str, int] = {}
        for i in range(len(text) - 1):
            bg = text[i : i + 2]
            counts[bg] = counts.get(bg, 0) + 1
        return counts

    v1 = bigrams(text1)
    v2 = bigrams(text2)

    dot = sum(v1.get(k, 0) * v2.get(k, 0) for k in set(v1) | set(v2))
    n1: float = sum(v * v for v in v1.values()) ** 0.5
    n2: float = sum(v * v for v in v2.values()) ** 0.5
    if n1 == 0 or n2 == 0:
        return 0.0
    return dot / (n1 * n2)


def cosine_distance(text1: str, text2: str) -> float:
    """Return the cosine distance of two strings using character bigrams.

    The result is in [0, 1] where 0 means the strings are identical.

    Args:
        text1: The first string to compare.
        text2: The second string to compare.

    Returns:
        The cosine distance as a float between 0 and 1.

    Raises:
        TypeError: If either *text1* or *text2* is not a string.
    """
    _require_string(text1, "text1")
    _require_string(text2, "text2")
    return 1.0 - cosine_similarity(text1, text2)


def jaccard_similarity(text1: str, text2: str) -> float:
    """Return the Jaccard similarity of two strings using character bigrams.

    The result is in [0, 1] where 1 means the strings are identical.

    Args:
        text1: The first string to compare.
        text2: The second string to compare.

    Returns:
        The Jaccard similarity as a float between 0 and 1.

    Raises:
        TypeError: If either *text1* or *text2* is not a string.
    """
    _require_string(text1, "text1")
    _require_string(text2, "text2")

    # Handle strings too short for bigrams (length < 2)
    if text1 == text2:
        return 1.0
    if len(text1) < 2 or len(text2) < 2:
        return 0.0

    def bigrams(text: str) -> set:
        return {text[i : i + 2] for i in range(len(text) - 1)}

    s1 = bigrams(text1)
    s2 = bigrams(text2)

    union = s1 | s2
    if not union:
        return 1.0
    return len(s1 & s2) / len(union)


def jaccard_distance(text1: str, text2: str) -> float:
    """Return the Jaccard distance of two strings using character bigrams.

    The result is in [0, 1] where 0 means the strings are identical.

    Args:
        text1: The first string to compare.
        text2: The second string to compare.

    Returns:
        The Jaccard distance as a float between 0 and 1.

    Raises:
        TypeError: If either *text1* or *text2* is not a string.
    """
    _require_string(text1, "text1")
    _require_string(text2, "text2")
    return 1.0 - jaccard_similarity(text1, text2)


def is_pangram(text: str) -> bool:
    """Return True if *text* is a pangram (contains every English letter).

    A pangram uses every letter of the English alphabet at least once.
    The check is case-insensitive and ignores non-alphabetic characters.
    The empty string is not a pangram.

    Args:
        text: The string to check.

    Returns:
        True if *text* contains every letter of the English alphabet at
        least once, False otherwise.

    Raises:
        TypeError: If *text* is not a string.

    Examples:
        >>> is_pangram("The quick brown fox jumps over the lazy dog")
        True
        >>> is_pangram("Pack my box with five dozen liquor jugs")
        True
        >>> is_pangram("Hello world")
        False
        >>> is_pangram("")
        False
    """
    _require_string(text, "text")
    alphabet = set(string.ascii_lowercase)
    letters = {ch.lower() for ch in text if ch.isalpha()}
    return alphabet.issubset(letters)


def remove_punctuation(text: str) -> str:
    """Return *text* with all punctuation characters removed.

    Args:
        text: The string to process.

    Returns:
        A new string with punctuation removed.

    Raises:
        TypeError: If *text* is not a string.

    Examples:
        >>> remove_punctuation("Hello, world!")
        'Hello world'
        >>> remove_punctuation("No punctuation here")
        'No punctuation here'
        >>> remove_punctuation("")
        ''
    """
    _require_string(text, "text")
    return text.translate(str.maketrans("", "", string.punctuation))


def lstrip(text: str, chars: Optional[str] = None) -> str:
    """Return *text* with leading characters removed.

    Delegates to :meth:`str.lstrip`, removing leading whitespace by default or
    the characters in *chars* when provided. *chars* is treated as a set of
    characters to strip, not a prefix.

    Args:
        text: The string to strip.
        chars: Optional set of leading characters to remove.

    Returns:
        A copy of *text* with leading characters removed.

    Raises:
        TypeError: If *text* is not a string, or *chars* is not a string or
            ``None``.

    Examples:
        >>> lstrip("  hello")
        'hello'
        >>> lstrip("xxxhello", "x")
        'hello'
        >>> lstrip("")
        ''
    """
    _require_string(text, "text")
    if chars is not None:
        _require_string(chars, "chars")
    return text.lstrip(chars)


def rstrip(text: str, chars: Optional[str] = None) -> str:
    """Return *text* with trailing characters removed.

    Delegates to :meth:`str.rstrip`, removing trailing whitespace by default or
    the characters in *chars* when provided. *chars* is treated as a set of
    characters to strip, not a suffix.

    Args:
        text: The string to strip.
        chars: Optional set of trailing characters to remove.

    Returns:
        A copy of *text* with trailing characters removed.

    Raises:
        TypeError: If *text* is not a string, or *chars* is not a string or
            ``None``.

    Examples:
        >>> rstrip("hello  ")
        'hello'
        >>> rstrip("hello...", ".")
        'hello'
        >>> rstrip("")
        ''
    """
    _require_string(text, "text")
    if chars is not None:
        _require_string(chars, "chars")
    return text.rstrip(chars)


def strip(text: str, chars: Optional[str] = None) -> str:
    """Return *text* with leading and trailing characters removed.

    Delegates to :meth:`str.strip`, removing leading and trailing whitespace by
    default or the characters in *chars* when provided. *chars* is treated as a
    set of characters to strip from both ends, not an affix.

    Args:
        text: The string to strip.
        chars: Optional set of leading/trailing characters to remove.

    Returns:
        A copy of *text* with leading and trailing characters removed.

    Raises:
        TypeError: If *text* is not a string, or *chars* is not a string or
            ``None``.

    Examples:
        >>> strip("  hello  ")
        'hello'
        >>> strip("...hello...", ".")
        'hello'
        >>> strip("xyhelloyx", "xy")
        'hello'
        >>> strip("")
        ''
    """
    _require_string(text, "text")
    if chars is not None:
        _require_string(chars, "chars")
    return text.strip(chars)


def _require_string_or_none(value: Optional[str], name: str) -> Optional[str]:
    """Validate that ``value`` is a string or ``None``, raising ``TypeError`` otherwise.

    Args:
        value: The value to validate.
        name: The argument name used in error messages.

    Returns:
        The validated value (string or ``None``).

    Raises:
        TypeError: If ``value`` is not a string or ``None``.
    """
    if value is not None and not isinstance(value, str):
        raise TypeError(f"{name} must be a string or None")
    return value


def split(text: str, sep: Optional[str] = None, maxsplit: int = -1) -> List[str]:
    """Split *text* into a list of substrings using *sep* as the delimiter.

    Delegates to :meth:`str.split`. When *sep* is ``None`` (the default),
    splitting occurs on runs of whitespace.

    Args:
        text: The string to split.
        sep: Optional delimiter string. ``None`` means split on whitespace.
        maxsplit: Maximum number of splits to perform (default: -1, no limit).

    Returns:
        A list of substrings.

    Raises:
        TypeError: If *text* is not a string, *sep* is not a string or ``None``,
            or *maxsplit* is not an int.
        ValueError: If *maxsplit* is negative and not -1.

    Examples:
        >>> split("a,b,c", ",")
        ['a', 'b', 'c']
        >>> split("a b c")
        ['a', 'b', 'c']
        >>> split("a,b,c", ",", 1)
        ['a', 'b,c']
    """
    _require_string(text, "text")
    _require_string_or_none(sep, "sep")
    if not isinstance(maxsplit, int) or isinstance(maxsplit, bool):
        raise TypeError("maxsplit must be an integer")
    if maxsplit < -1:
        raise ValueError("maxsplit must be -1 or non-negative")
    return text.split(sep, maxsplit)


def startswith(text: str, prefix: str, start: int = 0, end: Optional[int] = None) -> bool:
    """Return ``True`` if *text* starts with *prefix*.

    Delegates to :meth:`str.startswith`.

    Args:
        text: The string to check.
        prefix: The prefix to search for.
        start: Optional start index for the search.
        end: Optional end index for the search.

    Returns:
        ``True`` if *text* starts with *prefix* within the given bounds.

    Raises:
        TypeError: If *text* or *prefix* is not a string, or *start* / *end*
            are not integers or ``None``.

    Examples:
        >>> startswith("hello world", "hello")
        True
        >>> startswith("hello world", "world")
        False
        >>> startswith("hello world", "world", 6)
        True
    """
    _require_string(text, "text")
    _require_string(prefix, "prefix")
    if not isinstance(start, int) or isinstance(start, bool):
        raise TypeError("start must be an integer")
    if end is not None and not isinstance(end, int):
        raise TypeError("end must be an integer or None")
    return text.startswith(prefix, start, end)


def endswith(text: str, suffix: str, start: int = 0, end: Optional[int] = None) -> bool:
    """Return ``True`` if *text* ends with *suffix*.

    Delegates to :meth:`str.endswith`.

    Args:
        text: The string to check.
        suffix: The suffix to search for.
        start: Optional start index for the search.
        end: Optional end index for the search.

    Returns:
        ``True`` if *text* ends with *suffix* within the given bounds.

    Raises:
        TypeError: If *text* or *suffix* is not a string, or *start* / *end*
            are not integers or ``None``.

    Examples:
        >>> endswith("hello world", "world")
        True
        >>> endswith("hello world", "hello")
        False
        >>> endswith("hello world", "hello", 0, 5)
        True
    """
    _require_string(text, "text")
    _require_string(suffix, "suffix")
    if not isinstance(start, int) or isinstance(start, bool):
        raise TypeError("start must be an integer")
    if end is not None and not isinstance(end, int):
        raise TypeError("end must be an integer or None")
    return text.endswith(suffix, start, end)


def replace(text: str, old: str, new: str, count: int = -1) -> str:
    """Return a copy of *text* with all occurrences of *old* replaced by *new*.

    Delegates to :meth:`str.replace`.

    Args:
        text: The string to process.
        old: The substring to replace.
        new: The replacement substring.
        count: Maximum number of replacements (default: -1, replace all).

    Returns:
        A new string with the replacements made.

    Raises:
        TypeError: If *text*, *old*, or *new* is not a string, or *count* is
            not an int.

    Examples:
        >>> replace("hello world", "world", "Python")
        'hello Python'
        >>> replace("aaa", "a", "b", 2)
        'bba'
    """
    _require_string(text, "text")
    _require_string(old, "old")
    _require_string(new, "new")
    if not isinstance(count, int) or isinstance(count, bool):
        raise TypeError("count must be an integer")
    return text.replace(old, new, count)


def count(text: str, sub: str, start: int = 0, end: Optional[int] = None) -> int:
    """Return the number of non-overlapping occurrences of *sub* in *text*.

    Delegates to :meth:`str.count`.

    Args:
        text: The string to search.
        sub: The substring to count.
        start: Optional start index for the search.
        end: Optional end index for the search.

    Returns:
        The integer count of non-overlapping occurrences.

    Raises:
        TypeError: If *text* or *sub* is not a string, or *start* / *end*
            are not integers or ``None``.

    Examples:
        >>> count("hello world", "l")
        3
        >>> count("hello world", "lo", 0, 5)
        1
    """
    _require_string(text, "text")
    _require_string(sub, "sub")
    if not isinstance(start, int) or isinstance(start, bool):
        raise TypeError("start must be an integer")
    if end is not None and not isinstance(end, int):
        raise TypeError("end must be an integer or None")
    return text.count(sub, start, end)


def find(text: str, sub: str, start: int = 0, end: Optional[int] = None) -> int:
    """Return the lowest index where *sub* is found in *text*, or -1 if not found.

    Delegates to :meth:`str.find`.

    Args:
        text: The string to search.
        sub: The substring to find.
        start: Optional start index for the search.
        end: Optional end index for the search.

    Returns:
        The index of the first occurrence of *sub*, or -1 if not found.

    Raises:
        TypeError: If *text* or *sub* is not a string, or *start* / *end*
            are not integers or ``None``.

    Examples:
        >>> find("hello world", "world")
        6
        >>> find("hello world", "xyz")
        -1
        >>> find("hello world", "o", 5)
        7
    """
    _require_string(text, "text")
    _require_string(sub, "sub")
    if not isinstance(start, int) or isinstance(start, bool):
        raise TypeError("start must be an integer")
    if end is not None and not isinstance(end, int):
        raise TypeError("end must be an integer or None")
    return text.find(sub, start, end)


def isalnum(text: str) -> bool:
    """Return ``True`` if all characters in *text* are alphanumeric and there is
    at least one character.

    Delegates to :meth:`str.isalnum`.

    Args:
        text: The string to check.

    Returns:
        ``True`` if *text* is alphanumeric and non-empty, ``False`` otherwise.

    Raises:
        TypeError: If *text* is not a string.

    Examples:
        >>> isalnum("hello123")
        True
        >>> isalnum("hello world")
        False
        >>> isalnum("")
        False
    """
    _require_string(text, "text")
    return text.isalnum()


def isalpha(text: str) -> bool:
    """Return ``True`` if all characters in *text* are alphabetic and there is
    at least one character.

    Delegates to :meth:`str.isalpha`.

    Args:
        text: The string to check.

    Returns:
        ``True`` if *text* is alphabetic and non-empty, ``False`` otherwise.

    Raises:
        TypeError: If *text* is not a string.

    Examples:
        >>> isalpha("hello")
        True
        >>> isalpha("hello123")
        False
        >>> isalpha("")
        False
    """
    _require_string(text, "text")
    return text.isalpha()


def isdigit(text: str) -> bool:
    """Return ``True`` if all characters in *text* are digits and there is
    at least one character.

    Delegates to :meth:`str.isdigit`.

    Args:
        text: The string to check.

    Returns:
        ``True`` if *text* consists only of digits and is non-empty,
        ``False`` otherwise.

    Raises:
        TypeError: If *text* is not a string.

    Examples:
        >>> isdigit("12345")
        True
        >>> isdigit("123abc")
        False
        >>> isdigit("")
        False
    """
    _require_string(text, "text")
    return text.isdigit()


def islower(text: str) -> bool:
    """Return ``True`` if all cased characters in *text* are lowercase and
    there is at least one cased character.

    Delegates to :meth:`str.islower`.

    Args:
        text: The string to check.

    Returns:
        ``True`` if *text* is lowercase and has at least one cased character,
        ``False`` otherwise.

    Raises:
        TypeError: If *text* is not a string.

    Examples:
        >>> islower("hello")
        True
        >>> islower("Hello")
        False
        >>> islower("123")
        False
    """
    _require_string(text, "text")
    return text.islower()


def isupper(text: str) -> bool:
    """Return ``True`` if all cased characters in *text* are uppercase and
    there is at least one cased character.

    Delegates to :meth:`str.isupper`.

    Args:
        text: The string to check.

    Returns:
        ``True`` if *text* is uppercase and has at least one cased character,
        ``False`` otherwise.

    Raises:
        TypeError: If *text* is not a string.

    Examples:
        >>> isupper("HELLO")
        True
        >>> isupper("Hello")
        False
        >>> isupper("123")
        False
    """
    _require_string(text, "text")
    return text.isupper()


def isspace(text: str) -> bool:
    """Return ``True`` if all characters in *text* are whitespace and there is
    at least one character.

    Delegates to :meth:`str.isspace`.

    Args:
        text: The string to check.

    Returns:
        ``True`` if *text* consists only of whitespace and is non-empty,
        ``False`` otherwise.

    Raises:
        TypeError: If *text* is not a string.

    Examples:
        >>> isspace("   ")
        True
        >>> isspace("hello")
        False
        >>> isspace("")
        False
    """
    _require_string(text, "text")
    return text.isspace()


def istitle(text: str) -> bool:
    """Return ``True`` if *text* is a titlecased string and there is at least
    one character.

    Delegates to :meth:`str.istitle`.

    Args:
        text: The string to check.

    Returns:
        ``True`` if *text* is titlecased and non-empty, ``False`` otherwise.

    Raises:
        TypeError: If *text* is not a string.

    Examples:
        >>> istitle("Hello World")
        True
        >>> istitle("Hello world")
        False
        >>> istitle("")
        False
    """
    _require_string(text, "text")
    return text.istitle()


def join(text: str, iterable) -> str:
    """Concatenate the strings in *iterable* using *text* as the separator.

    Delegates to :meth:`str.join`.

    Args:
        text: The separator string.
        iterable: An iterable of strings to join.

    Returns:
        The concatenated string.

    Raises:
        TypeError: If *text* is not a string, or *iterable* contains non-strings.

    Examples:
        >>> join(", ", ["a", "b", "c"])
        'a, b, c'
        >>> join("", ["hello", "world"])
        'helloworld'
    """
    _require_string(text, "text")
    return text.join(iterable)


def zfill(text: str, width: int) -> str:
    """Return *text* left-padded with zeros to length *width*.

    Delegates to :meth:`str.zfill`. The original string is returned if
    *width* is less than or equal to ``len(text)``. Sign prefixes are
    handled correctly.

    Args:
        text: The string to pad.
        width: The target width.

    Returns:
        The zero-padded string.

    Raises:
        TypeError: If *text* is not a string or *width* is not an int.

    Examples:
        >>> zfill("42", 5)
        '00042'
        >>> zfill("-42", 5)
        '-0042'
        >>> zfill("hello", 3)
        'hello'
    """
    _require_string(text, "text")
    if not isinstance(width, int) or isinstance(width, bool):
        raise TypeError("width must be an integer")
    return text.zfill(width)


def center(text: str, width: int, fillchar: str = " ") -> str:
    """Return *text* centered in a string of length *width*.

    Delegates to :meth:`str.center`. Padding is done using *fillchar*
    (default: space).

    Args:
        text: The string to center.
        width: The target width.
        fillchar: The padding character (default: space).

    Returns:
        The centered string.

    Raises:
        TypeError: If *text* or *fillchar* is not a string, or *width* is
            not an int.

    Examples:
        >>> center("hello", 10)
        '  hello   '
        >>> center("hello", 10, "-")
        '--hello---'
    """
    _require_string(text, "text")
    _require_string(fillchar, "fillchar")
    if not isinstance(width, int) or isinstance(width, bool):
        raise TypeError("width must be an integer")
    if len(fillchar) != 1:
        raise ValueError("fillchar must be a single character")
    return text.center(width, fillchar)


def ljust(text: str, width: int, fillchar: str = " ") -> str:
    """Return *text* left-justified in a string of length *width*.

    Delegates to :meth:`str.ljust`. Padding is done using *fillchar*
    (default: space).

    Args:
        text: The string to justify.
        width: The target width.
        fillchar: The padding character (default: space).

    Returns:
        The left-justified string.

    Raises:
        TypeError: If *text* or *fillchar* is not a string, or *width* is
            not an int.

    Examples:
        >>> ljust("hello", 10)
        'hello     '
        >>> ljust("hello", 10, "-")
        'hello-----'
    """
    _require_string(text, "text")
    _require_string(fillchar, "fillchar")
    if not isinstance(width, int) or isinstance(width, bool):
        raise TypeError("width must be an integer")
    if len(fillchar) != 1:
        raise ValueError("fillchar must be a single character")
    return text.ljust(width, fillchar)


def rjust(text: str, width: int, fillchar: str = " ") -> str:
    """Return *text* right-justified in a string of length *width*.

    Delegates to :meth:`str.rjust`. Padding is done using *fillchar*
    (default: space).

    Args:
        text: The string to justify.
        width: The target width.
        fillchar: The padding character (default: space).

    Returns:
        The right-justified string.

    Raises:
        TypeError: If *text* or *fillchar* is not a string, or *width* is
            not an int.

    Examples:
        >>> rjust("hello", 10)
        '     hello'
        >>> rjust("hello", 10, "-")
        '-----hello'
    """
    _require_string(text, "text")
    _require_string(fillchar, "fillchar")
    if not isinstance(width, int) or isinstance(width, bool):
        raise TypeError("width must be an integer")
    if len(fillchar) != 1:
        raise ValueError("fillchar must be a single character")
    return text.rjust(width, fillchar)


def removeprefix(text: str, prefix: str) -> str:
    """Return *text* with *prefix* removed if present.

    Delegates to :meth:`str.removeprefix`. If *text* does not start with
    *prefix*, *text* is returned unchanged.

    Args:
        text: The string to process.
        prefix: The prefix to remove.

    Returns:
        A copy of *text* with *prefix* removed if present, otherwise *text*.

    Raises:
        TypeError: If *text* or *prefix* is not a string.

    Examples:
        >>> removeprefix("hello world", "hello ")
        'world'
        >>> removeprefix("hello world", "hi ")
        'hello world'
        >>> removeprefix("", "prefix")
        ''
    """
    _require_string(text, "text")
    _require_string(prefix, "prefix")
    return text.removeprefix(prefix)


def removesuffix(text: str, suffix: str) -> str:
    """Return *text* with *suffix* removed if present.

    Delegates to :meth:`str.removesuffix`. If *text* does not end with
    *suffix*, *text* is returned unchanged.

    Args:
        text: The string to process.
        suffix: The suffix to remove.

    Returns:
        A copy of *text* with *suffix* removed if present, otherwise *text*.

    Raises:
        TypeError: If *text* or *suffix* is not a string.

    Examples:
        >>> removesuffix("hello world", " world")
        'hello'
        >>> removesuffix("hello world", " suffix")
        'hello world'
        >>> removesuffix("", "suffix")
        ''
    """
    _require_string(text, "text")
    _require_string(suffix, "suffix")
    return text.removesuffix(suffix)
