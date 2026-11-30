"""Tests for urllib_robotparser_utils."""

import pytest

from urllib_robotparser_utils import (
    RobotFileParser,
    can_fetch,
    create_parser,
    crawl_delay,
    mark_modified,
    parse_robots,
    parser_mtime,
    request_rate,
    set_parser_url,
    site_maps,
)


def test_reexport_identity():
    import urllib_robotparser_utils as mod

    assert mod.RobotFileParser is RobotFileParser


def test_create_parser_no_url():
    parser = create_parser(None)
    assert isinstance(parser, RobotFileParser)


def test_create_parser_with_url():
    parser = create_parser("https://example.com/robots.txt")
    assert parser.url == "https://example.com/robots.txt"


def test_create_parser_rejects_non_string():
    with pytest.raises(TypeError):
        create_parser(123)  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        create_parser(b"bytes")  # type: ignore[arg-type]


def test_set_parser_url():
    parser = create_parser()
    set_parser_url(parser, "https://example.com/robots.txt")
    assert parser.url == "https://example.com/robots.txt"


def test_set_parser_url_rejects_bad_inputs():
    with pytest.raises(TypeError):
        set_parser_url("not a parser", "https://example.com/robots.txt")  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        set_parser_url(create_parser(), 123)  # type: ignore[arg-type]


def test_can_fetch_allowed():
    parser = create_parser()
    parse_robots(parser, ["User-agent: *", "Disallow: /private/"])
    assert can_fetch(parser, "*", "https://example.com/public/page.html") is True


def test_can_fetch_disallowed():
    parser = create_parser()
    parse_robots(parser, ["User-agent: *", "Disallow: /private/"])
    assert can_fetch(parser, "*", "https://example.com/private/data.html") is False


def test_can_fetch_rejects_bad_inputs():
    parser = create_parser()
    with pytest.raises(TypeError):
        can_fetch("not a parser", "*", "https://example.com/")  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        can_fetch(parser, 123, "https://example.com/")  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        can_fetch(parser, "*", 123)  # type: ignore[arg-type]


def test_parse_robots():
    parser = create_parser()
    parse_robots(parser, ["User-agent: *", "Disallow: /tmp/"])
    assert can_fetch(parser, "*", "https://example.com/tmp/secret") is False


def test_parse_robots_rejects_bad_inputs():
    parser = create_parser()
    with pytest.raises(TypeError):
        parse_robots("not a parser", ["User-agent: *"])  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        parse_robots(parser, "not a list")  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        parse_robots(parser, ["User-agent: *", 123])  # type: ignore[arg-type]


def test_crawl_delay():
    parser = create_parser()
    parse_robots(parser, ["User-agent: *", "Crawl-delay: 10"])
    assert crawl_delay(parser, "*") == 10.0


def test_crawl_delay_none():
    parser = create_parser()
    assert crawl_delay(parser, "*") is None


def test_crawl_delay_rejects_bad_inputs():
    parser = create_parser()
    with pytest.raises(TypeError):
        crawl_delay("not a parser", "*")  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        crawl_delay(parser, 123)  # type: ignore[arg-type]


def test_request_rate():
    parser = create_parser()
    parse_robots(parser, ["User-agent: *", "Request-rate: 1/60"])
    assert request_rate(parser, "*") == (1, 60)


def test_request_rate_none():
    parser = create_parser()
    assert request_rate(parser, "*") is None


def test_request_rate_rejects_bad_inputs():
    parser = create_parser()
    with pytest.raises(TypeError):
        request_rate("not a parser", "*")  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        request_rate(parser, 123)  # type: ignore[arg-type]


def test_site_maps():
    parser = create_parser()
    parse_robots(parser, ["Sitemap: https://example.com/sitemap.xml"])
    assert site_maps(parser) == ["https://example.com/sitemap.xml"]


def test_site_maps_none():
    parser = create_parser()
    assert site_maps(parser) is None


def test_site_maps_rejects_bad_inputs():
    with pytest.raises(TypeError):
        site_maps("not a parser")  # type: ignore[arg-type]


def test_parser_mtime_none_before_fetch():
    parser = create_parser()
    assert parser_mtime(parser) is None


def test_parser_mtime_after_mark_modified():
    parser = create_parser()
    mark_modified(parser)
    result = parser_mtime(parser)
    assert result is None or isinstance(result, float)


def test_parser_mtime_rejects_bad_inputs():
    with pytest.raises(TypeError):
        parser_mtime("not a parser")  # type: ignore[arg-type]


def test_mark_modified_sets_mtime():
    parser = create_parser()
    mark_modified(parser)
    assert parser_mtime(parser) is not None


def test_mark_modified_rejects_bad_inputs():
    with pytest.raises(TypeError):
        mark_modified("not a parser")  # type: ignore[arg-type]
