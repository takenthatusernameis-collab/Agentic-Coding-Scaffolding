"""Utilities wrapping the standard library :mod:`urllib.robotparser` module.

:mod:`urllib.robotparser` provides the :class:`~urllib.robotparser.RobotFileParser`
class for reading, parsing, and answering questions about a single ``robots.txt``
file -- for example, deciding whether a given user agent may fetch a given URL.
This module re-exports that class and adds validated helpers for the common
"build a parser", "parse robots.txt text", and "check fetch permission" idioms,
so mistakes fail fast with a clear :class:`TypeError` or :class:`ValueError`
instead of an opaque error from deep inside the standard library.
"""

from __future__ import annotations

from typing import cast
from urllib.robotparser import RobotFileParser

__all__ = [
    "RobotFileParser",
    "create_parser",
    "set_parser_url",
    "can_fetch",
    "parse_robots",
    "crawl_delay",
    "request_rate",
    "site_maps",
    "parser_mtime",
    "mark_modified",
]


def _require_str(name: str, value: object) -> str:
    """Return *value* as a ``str`` or raise :class:`TypeError`."""
    if not isinstance(value, str):
        raise TypeError(f"{name} must be a string")
    return value


def _require_robot_file_parser(name: str, value: object) -> RobotFileParser:
    """Return *value* as a :class:`RobotFileParser` or raise :class:`TypeError`."""
    if not isinstance(value, RobotFileParser):
        raise TypeError(f"{name} must be a RobotFileParser")
    return value


def create_parser(url: str | None = None) -> RobotFileParser:
    """Create a :class:`~urllib.robotparser.RobotFileParser` for a *url*.

    *url* must be a :class:`str` or ``None``; when given it is passed to
    :meth:`RobotFileParser.set_url` so the parser knows which ``robots.txt`` to
    read. Invalid types raise :class:`TypeError`.

    >>> isinstance(create_parser(None), RobotFileParser)
    True
    >>> create_parser("https://example.com/robots.txt").url
    'https://example.com/robots.txt'
    """
    parser = RobotFileParser()
    if url is not None:
        _require_str("url", url)
        parser.set_url(url)
    return parser


def set_parser_url(parser: RobotFileParser, url: str) -> None:
    """Set the ``robots.txt`` URL on *parser* to *url*.

    *parser* must be a :class:`RobotFileParser` and *url* a :class:`str`;
    invalid types raise :class:`TypeError`.

    >>> parser = create_parser()
    >>> set_parser_url(parser, "https://example.com/robots.txt")
    >>> parser.url
    'https://example.com/robots.txt'
    """
    _require_robot_file_parser("parser", parser)
    _require_str("url", url)
    parser.set_url(url)


def can_fetch(parser: RobotFileParser, useragent: str, url: str) -> bool:
    """Return ``True`` when *useragent* may fetch *url* per *parser*.

    *parser* must be a :class:`RobotFileParser`; *useragent* and *url* must be
    :class:`str`; invalid types raise :class:`TypeError`. Delegates to
    :meth:`RobotFileParser.can_fetch`.

    >>> parser = create_parser()
    >>> parse_robots(parser, ["User-agent: *", "Disallow: /private/"])
    >>> can_fetch(parser, "*", "https://example.com/public/page.html")
    True
    >>> can_fetch(parser, "*", "https://example.com/private/data.html")
    False
    """
    _require_robot_file_parser("parser", parser)
    _require_str("useragent", useragent)
    _require_str("url", url)
    return parser.can_fetch(useragent, url)


def parse_robots(parser: RobotFileParser, lines: list[str]) -> None:
    """Feed *lines* of ``robots.txt`` text into *parser*.

    *parser* must be a :class:`RobotFileParser` and *lines* a list of :class:`str`;
    invalid types raise :class:`TypeError`. Delegates to
    :meth:`RobotFileParser.parse`.

    >>> parser = create_parser()
    >>> parse_robots(parser, ["User-agent: *", "Disallow: /tmp/"])
    >>> can_fetch(parser, "*", "https://example.com/tmp/secret")
    False
    """
    _require_robot_file_parser("parser", parser)
    if not isinstance(lines, list):
        raise TypeError("lines must be a list of strings")
    for line in lines:
        if not isinstance(line, str):
            raise TypeError("every line must be a string")
    parser.parse(lines)


def crawl_delay(parser: RobotFileParser, useragent: str) -> float | None:
    """Return the crawl delay for *useragent* per *parser*, or ``None``.

    *parser* must be a :class:`RobotFileParser` and *useragent* a :class:`str`;
    invalid types raise :class:`TypeError`. Delegates to
    :meth:`RobotFileParser.crawl_delay`.

    >>> parser = create_parser()
    >>> parse_robots(parser, ["User-agent: *", "Crawl-delay: 10"])
    >>> crawl_delay(parser, "*")
    10
    """
    _require_robot_file_parser("parser", parser)
    _require_str("useragent", useragent)
    return cast("float | None", parser.crawl_delay(useragent))


def request_rate(parser: RobotFileParser, useragent: str) -> tuple[int, int] | None:
    """Return the request rate for *useragent* per *parser*, or ``None``.

    *parser* must be a :class:`RobotFileParser` and *useragent* a :class:`str`;
    invalid types raise :class:`TypeError`. Delegates to
    :meth:`RobotFileParser.request_rate`.

    >>> parser = create_parser()
    >>> parse_robots(parser, ["User-agent: *", "Request-rate: 1/60"])
    >>> request_rate(parser, "*")
    RequestRate(requests=1, seconds=60)
    """
    _require_robot_file_parser("parser", parser)
    _require_str("useragent", useragent)
    return parser.request_rate(useragent)


def site_maps(parser: RobotFileParser) -> list[str] | None:
    """Return the sitemap URLs declared in *parser*, or ``None``.

    *parser* must be a :class:`RobotFileParser`; invalid types raise
    :class:`TypeError`. Delegates to :meth:`RobotFileParser.site_maps`.

    >>> parser = create_parser()
    >>> parse_robots(parser, ["Sitemap: https://example.com/sitemap.xml"])
    >>> site_maps(parser)
    ['https://example.com/sitemap.xml']
    """
    _require_robot_file_parser("parser", parser)
    return parser.site_maps()


def parser_mtime(parser: RobotFileParser) -> float | None:
    """Return the time *parser*'s ``robots.txt`` was last fetched.

    The value is ``0`` before the first fetch and a ``time.time()`` timestamp
    afterwards, matching :meth:`RobotFileParser.mtime`.

    *parser* must be a :class:`RobotFileParser`; invalid types raise
    :class:`TypeError`. Delegates to :meth:`RobotFileParser.mtime`.

    >>> parser = create_parser()
    >>> result = parser_mtime(parser)
    >>> result is None or isinstance(result, (int, float))
    True
    """
    _require_robot_file_parser("parser", parser)
    return parser.mtime()


def mark_modified(parser: RobotFileParser) -> None:
    """Mark *parser*'s ``robots.txt`` as fetched at the current time.

    *parser* must be a :class:`RobotFileParser`; invalid types raise
    :class:`TypeError`. Delegates to :meth:`RobotFileParser.modified`.

    >>> parser = create_parser()
    >>> mark_modified(parser)
    >>> parser_mtime(parser) is not None
    True
    """
    _require_robot_file_parser("parser", parser)
    parser.modified()


if __name__ == "__main__":
    import doctest

    doctest.testmod()
