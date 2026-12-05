import unittest
from datetime import datetime, timezone

from http_utils import (
    HTTP_CLIENT_ERROR,
    HTTP_INFORMATIONAL,
    HTTP_REDIRECTION,
    HTTP_SERVER_ERROR,
    HTTP_SUCCESS,
    format_status_line,
    is_client_error,
    is_error,
    is_informational,
    is_redirection,
    is_server_error,
    is_success,
    parse_accept,
    parse_accept_ranges,
    parse_cache_control,
    parse_connection,
    parse_content_disposition,
    parse_content_encoding,
    parse_content_language,
    parse_content_range,
    parse_content_type,
    parse_forwarded,
    parse_range,
    parse_retry_after,
    status_code_category,
    status_message,
)


class TestStatusCodeCategory(unittest.TestCase):
    def test_informational(self):
        self.assertEqual(status_code_category(100), HTTP_INFORMATIONAL)
        self.assertEqual(status_code_category(199), HTTP_INFORMATIONAL)

    def test_success(self):
        self.assertEqual(status_code_category(200), HTTP_SUCCESS)
        self.assertEqual(status_code_category(299), HTTP_SUCCESS)

    def test_redirection(self):
        self.assertEqual(status_code_category(300), HTTP_REDIRECTION)
        self.assertEqual(status_code_category(399), HTTP_REDIRECTION)

    def test_client_error(self):
        self.assertEqual(status_code_category(400), HTTP_CLIENT_ERROR)
        self.assertEqual(status_code_category(499), HTTP_CLIENT_ERROR)

    def test_server_error(self):
        self.assertEqual(status_code_category(500), HTTP_SERVER_ERROR)
        self.assertEqual(status_code_category(599), HTTP_SERVER_ERROR)


class TestStatusMessage(unittest.TestCase):
    def test_known_codes(self):
        self.assertEqual(status_message(200), "OK")
        self.assertEqual(status_message(201), "Created")
        self.assertEqual(status_message(404), "Not Found")
        self.assertEqual(status_message(500), "Internal Server Error")
        self.assertEqual(status_message(418), "I'm a teapot")

    def test_unknown_code_returns_none(self):
        # Use valid codes that are not in STATUS_CODES
        self.assertIsNone(status_message(103))
        self.assertIsNone(status_message(208))
        self.assertIsNone(status_message(306))


class TestBooleanChecks(unittest.TestCase):
    def test_is_informational(self):
        self.assertTrue(is_informational(100))
        self.assertFalse(is_informational(200))

    def test_is_success(self):
        self.assertTrue(is_success(200))
        self.assertTrue(is_success(204))
        self.assertFalse(is_success(300))

    def test_is_redirection(self):
        self.assertTrue(is_redirection(301))
        self.assertTrue(is_redirection(308))
        self.assertFalse(is_redirection(200))

    def test_is_client_error(self):
        self.assertTrue(is_client_error(400))
        self.assertTrue(is_client_error(404))
        self.assertFalse(is_client_error(500))

    def test_is_server_error(self):
        self.assertTrue(is_server_error(500))
        self.assertTrue(is_server_error(503))
        self.assertFalse(is_server_error(400))

    def test_is_error(self):
        self.assertTrue(is_error(400))
        self.assertTrue(is_error(500))
        self.assertFalse(is_error(200))
        self.assertFalse(is_error(300))


class TestInputValidation(unittest.TestCase):
    def test_status_code_category_rejects_bool(self):
        with self.assertRaises(TypeError):
            status_code_category(True)
        with self.assertRaises(TypeError):
            status_code_category(False)

    def test_status_code_category_rejects_float(self):
        with self.assertRaises(TypeError):
            status_code_category(200.0)
        with self.assertRaises(TypeError):
            status_code_category(200.5)

    def test_status_code_category_rejects_string(self):
        with self.assertRaises(TypeError):
            status_code_category("200")

    def test_status_code_category_rejects_nan(self):
        with self.assertRaises(TypeError):
            status_code_category(float("nan"))

    def test_status_code_category_rejects_infinity(self):
        with self.assertRaises(TypeError):
            status_code_category(float("inf"))
        with self.assertRaises(TypeError):
            status_code_category(float("-inf"))

    def test_status_code_category_rejects_negative(self):
        with self.assertRaises(ValueError):
            status_code_category(-1)

    def test_status_code_category_rejects_too_large(self):
        with self.assertRaises(ValueError):
            status_code_category(600)
        with self.assertRaises(ValueError):
            status_code_category(1000)

    def test_all_functions_reject_invalid_inputs(self):
        invalid_inputs = [True, False, 200.0, "200", float("nan"), float("inf"), -1, 600]
        for invalid in invalid_inputs:
            with self.subTest(invalid=invalid):
                for func in [
                    status_code_category,
                    status_message,
                    is_informational,
                    is_success,
                    is_redirection,
                    is_client_error,
                    is_server_error,
                    is_error,
                ]:
                    with self.assertRaises((TypeError, ValueError)):
                        func(invalid)


class TestFormatStatusLine(unittest.TestCase):
    def test_known_codes(self):
        self.assertEqual(format_status_line(200), "200 OK")
        self.assertEqual(format_status_line(404), "404 Not Found")
        self.assertEqual(format_status_line(418), "418 I'm a teapot")

    def test_unknown_code_uses_unknown(self):
        self.assertEqual(format_status_line(103), "103 Unknown")
        self.assertEqual(format_status_line(208), "208 Unknown")

    def test_validation(self):
        for invalid in [True, False, 200.0, "200", -1, 600]:
            with self.subTest(invalid=invalid):
                with self.assertRaises((TypeError, ValueError)):
                    format_status_line(invalid)


class TestParseRetryAfter(unittest.TestCase):
    def test_integer_seconds(self):
        self.assertEqual(parse_retry_after("120"), 120)
        self.assertEqual(parse_retry_after("0"), 0)
        self.assertEqual(parse_retry_after("  30  "), 30)

    def test_http_date_future(self):
        now = datetime(2015, 10, 21, 7, 27, 0, tzinfo=timezone.utc)
        self.assertEqual(
            parse_retry_after("Wed, 21 Oct 2015 07:28:00 GMT", now=now), 60
        )

    def test_http_date_past_clamped_to_zero(self):
        now = datetime(2015, 10, 21, 8, 0, 0, tzinfo=timezone.utc)
        self.assertEqual(
            parse_retry_after("Wed, 21 Oct 2015 07:28:00 GMT", now=now), 0
        )

    def test_http_date_naive_reference_treated_as_utc(self):
        now = datetime(2015, 10, 21, 7, 27, 0)
        self.assertEqual(
            parse_retry_after("Wed, 21 Oct 2015 07:28:00 GMT", now=now), 60
        )

    def test_naive_http_date_treated_as_utc(self):
        now = datetime(2015, 10, 21, 7, 27, 0, tzinfo=timezone.utc)
        self.assertEqual(
            parse_retry_after("Wed, 21 Oct 2015 07:28:00", now=now), 60
        )

    def test_default_now_is_current_time(self):
        self.assertIsInstance(parse_retry_after("5"), int)

    def test_type_errors(self):
        for invalid in [None, 120, 1.5, b"120"]:
            with self.subTest(invalid=invalid):
                with self.assertRaises(TypeError):
                    parse_retry_after(invalid)
        with self.assertRaises(TypeError):
            parse_retry_after("120", now="2015-10-21")

    def test_value_errors(self):
        for invalid in ["", "   ", "-5", "not-a-date", "1.5"]:
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    parse_retry_after(invalid)


class TestParseContentDisposition(unittest.TestCase):
    def test_type_only(self):
        self.assertEqual(parse_content_disposition("attachment"), {"type": "attachment"})
        self.assertEqual(parse_content_disposition("inline"), {"type": "inline"})

    def test_type_and_parameter(self):
        self.assertEqual(
            parse_content_disposition('attachment; filename="example.txt"'),
            {"type": "attachment", "filename": "example.txt"},
        )

    def test_unquoted_parameter(self):
        self.assertEqual(
            parse_content_disposition("inline; filename=report.pdf"),
            {"type": "inline", "filename": "report.pdf"},
        )

    def test_multiple_parameters(self):
        self.assertEqual(
            parse_content_disposition(
                'attachment; filename="a.txt"; size=1234'
            ),
            {"type": "attachment", "filename": "a.txt", "size": "1234"},
        )

    def test_semicolon_inside_quotes(self):
        self.assertEqual(
            parse_content_disposition('attachment; filename="a;b.txt"'),
            {"type": "attachment", "filename": "a;b.txt"},
        )

    def test_escaped_quote_inside_quotes(self):
        self.assertEqual(
            parse_content_disposition('attachment; filename="a\\"b.txt"'),
            {"type": "attachment", "filename": 'a"b.txt'},
        )

    def test_case_normalization(self):
        self.assertEqual(
            parse_content_disposition('ATTACHMENT; FileName="X.TXT"'),
            {"type": "attachment", "filename": "X.TXT"},
        )

    def test_whitespace_tolerance(self):
        self.assertEqual(
            parse_content_disposition("  attachment ;  filename = a.txt  "),
            {"type": "attachment", "filename": "a.txt"},
        )

    def test_trailing_semicolon_ignored(self):
        self.assertEqual(
            parse_content_disposition("attachment;"),
            {"type": "attachment"},
        )

    def test_type_errors(self):
        for invalid in [None, 123, 1.5, b"attachment"]:
            with self.subTest(invalid=invalid):
                with self.assertRaises(TypeError):
                    parse_content_disposition(invalid)

    def test_value_errors(self):
        for invalid in ["", "   ", "; filename=a.txt", "attachment; =a.txt", "attachment; broken"]:
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    parse_content_disposition(invalid)


class TestParseContentType(unittest.TestCase):
    def test_type_only(self):
        self.assertEqual(parse_content_type("text/html"), {"type": "text/html"})
        self.assertEqual(
            parse_content_type("application/json"), {"type": "application/json"}
        )

    def test_type_and_parameter(self):
        self.assertEqual(
            parse_content_type("text/html; charset=utf-8"),
            {"type": "text/html", "charset": "utf-8"},
        )

    def test_quoted_parameter(self):
        self.assertEqual(
            parse_content_type('text/html; charset="utf-8"'),
            {"type": "text/html", "charset": "utf-8"},
        )

    def test_multiple_parameters(self):
        self.assertEqual(
            parse_content_type('multipart/form-data; boundary="a;b"; charset=utf-8'),
            {
                "type": "multipart/form-data",
                "boundary": "a;b",
                "charset": "utf-8",
            },
        )

    def test_case_normalization(self):
        self.assertEqual(
            parse_content_type('TEXT/HTML; Charset="UTF-8"'),
            {"type": "text/html", "charset": "UTF-8"},
        )

    def test_whitespace_tolerance(self):
        self.assertEqual(
            parse_content_type("  text/html ;  charset = utf-8  "),
            {"type": "text/html", "charset": "utf-8"},
        )

    def test_trailing_semicolon_ignored(self):
        self.assertEqual(parse_content_type("text/html;"), {"type": "text/html"})

    def test_type_errors(self):
        for invalid in [None, 123, 1.5, b"text/html"]:
            with self.subTest(invalid=invalid):
                with self.assertRaises(TypeError):
                    parse_content_type(invalid)

    def test_value_errors(self):
        for invalid in [
            "",
            "   ",
            "text",
            "/html",
            "text/",
            "text/html; =utf-8",
            "text/html; broken",
        ]:
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    parse_content_type(invalid)


class TestParseContentLanguage(unittest.TestCase):
    def test_single_tag(self):
        self.assertEqual(parse_content_language("en-US"), ["en-US"])

    def test_multiple_tags(self):
        self.assertEqual(
            parse_content_language("en-US, fr, de"), ["en-US", "fr", "de"]
        )

    def test_no_whitespace(self):
        self.assertEqual(parse_content_language("en-US,fr,de"), ["en-US", "fr", "de"])

    def test_empty_elements_dropped(self):
        self.assertEqual(
            parse_content_language("en-US,,fr, ,de"), ["en-US", "fr", "de"]
        )

    def test_trailing_comma_dropped(self):
        self.assertEqual(parse_content_language("en-US, fr,"), ["en-US", "fr"])

    def test_whitespace_tolerance(self):
        self.assertEqual(
            parse_content_language("  en-US ,  fr  "), ["en-US", "fr"]
        )

    def test_case_preserved(self):
        self.assertEqual(parse_content_language("EN-us, FR"), ["EN-us", "FR"])

    def test_type_errors(self):
        for invalid in [None, 123, 1.5, b"en-US"]:
            with self.subTest(invalid=invalid):
                with self.assertRaises(TypeError):
                    parse_content_language(invalid)

    def test_value_errors(self):
        for invalid in ["", "   ", ",", ", ,", " , "]:
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    parse_content_language(invalid)


class TestParseForwarded(unittest.TestCase):
    def test_single_parameter(self):
        self.assertEqual(parse_forwarded("for=192.0.2.60"), {"for": "192.0.2.60"})

    def test_multiple_parameters(self):
        self.assertEqual(
            parse_forwarded("for=192.0.2.60;proto=http;by=203.0.113.60"),
            {"for": "192.0.2.60", "proto": "http", "by": "203.0.113.60"},
        )

    def test_quoted_value(self):
        self.assertEqual(
            parse_forwarded('for="_:1"; host="example.com"'),
            {"for": "_:1", "host": "example.com"},
        )

    def test_semicolon_inside_quotes(self):
        self.assertEqual(
            parse_forwarded('for="a;b"; proto=http'),
            {"for": "a;b", "proto": "http"},
        )

    def test_case_normalization(self):
        self.assertEqual(
            parse_forwarded('FOR="192.0.2.60"; Proto="HTTP"'),
            {"for": "192.0.2.60", "proto": "HTTP"},
        )

    def test_whitespace_tolerance(self):
        self.assertEqual(
            parse_forwarded("  for = 192.0.2.60 ;  proto = http  "),
            {"for": "192.0.2.60", "proto": "http"},
        )

    def test_trailing_semicolon_ignored(self):
        self.assertEqual(parse_forwarded("for=192.0.2.60;"), {"for": "192.0.2.60"})

    def test_type_errors(self):
        for invalid in [None, 123, 1.5, b"for=192.0.2.60"]:
            with self.subTest(invalid=invalid):
                with self.assertRaises(TypeError):
                    parse_forwarded(invalid)

    def test_value_errors(self):
        for invalid in ["", "   ", "for192.0.2.60", "=192.0.2.60", "for=; broken"]:
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    parse_forwarded(invalid)


class TestParseCacheControl(unittest.TestCase):
    def test_bare_directive(self):
        self.assertEqual(parse_cache_control("no-store"), {"no-store": None})

    def test_value_directive(self):
        self.assertEqual(parse_cache_control("max-age=3600"), {"max-age": "3600"})

    def test_mixed_directives(self):
        self.assertEqual(
            parse_cache_control("max-age=3600; private"),
            {"max-age": "3600", "private": None},
        )

    def test_quoted_value(self):
        self.assertEqual(
            parse_cache_control('no-cache; foo="a;b"'),
            {"no-cache": None, "foo": "a;b"},
        )

    def test_case_normalization(self):
        self.assertEqual(
            parse_cache_control("MAX-AGE=60; No-Transform"),
            {"max-age": "60", "no-transform": None},
        )

    def test_whitespace_tolerance(self):
        self.assertEqual(
            parse_cache_control("  max-age = 60 ;  no-transform "),
            {"max-age": "60", "no-transform": None},
        )

    def test_trailing_semicolon_ignored(self):
        self.assertEqual(parse_cache_control("no-store;"), {"no-store": None})

    def test_semicolon_inside_quotes(self):
        self.assertEqual(
            parse_cache_control('foo="x;y"; bar'),
            {"foo": "x;y", "bar": None},
        )

    def test_type_errors(self):
        for invalid in [None, 123, 1.5, b"no-store"]:
            with self.subTest(invalid=invalid):
                with self.assertRaises(TypeError):
                    parse_cache_control(invalid)

    def test_value_errors(self):
        for invalid in ["", "   ", "=3600", "max-age=60; =x"]:
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    parse_cache_control(invalid)


class TestParseAcceptRanges(unittest.TestCase):
    def test_bytes(self):
        self.assertEqual(parse_accept_ranges("bytes"), "bytes")

    def test_none_returns_none(self):
        self.assertIsNone(parse_accept_ranges("none"))

    def test_case_and_whitespace_normalised(self):
        self.assertEqual(parse_accept_ranges("  Bytes  "), "bytes")

    def test_custom_unit(self):
        self.assertEqual(parse_accept_ranges("items"), "items")

    def test_type_errors(self):
        for invalid in [None, 123, 1.5, b"bytes"]:
            with self.subTest(invalid=invalid):
                with self.assertRaises(TypeError):
                    parse_accept_ranges(invalid)

    def test_value_errors(self):
        for invalid in ["", "   "]:
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    parse_accept_ranges(invalid)


class TestParseContentEncoding(unittest.TestCase):
    def test_single_coding(self):
        self.assertEqual(parse_content_encoding("gzip"), ["gzip"])

    def test_multiple_codings(self):
        self.assertEqual(parse_content_encoding("gzip, br"), ["gzip", "br"])

    def test_empty_elements_dropped(self):
        self.assertEqual(parse_content_encoding("gzip,,br"), ["gzip", "br"])

    def test_whitespace_stripped(self):
        self.assertEqual(parse_content_encoding("  gzip ,  br  "), ["gzip", "br"])

    def test_casing_preserved(self):
        self.assertEqual(parse_content_encoding("GZip, BR"), ["GZip", "BR"])

    def test_trailing_comma_ignored(self):
        self.assertEqual(parse_content_encoding("gzip,"), ["gzip"])

    def test_type_errors(self):
        for invalid in [None, 123, 1.5, b"gzip"]:
            with self.subTest(invalid=invalid):
                with self.assertRaises(TypeError):
                    parse_content_encoding(invalid)

    def test_value_errors(self):
        for invalid in ["", "   ", ",", ", ,"]:
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    parse_content_encoding(invalid)


class TestParseContentRange(unittest.TestCase):
    def test_byte_range(self):
        self.assertEqual(
            parse_content_range("bytes 0-499/1234"),
            {"unit": "bytes", "start": 0, "end": 499, "length": 1234},
        )

    def test_unsatisfiable_range(self):
        self.assertEqual(
            parse_content_range("bytes */1234"),
            {"unit": "bytes", "start": None, "end": None, "length": 1234},
        )

    def test_unknown_length(self):
        self.assertEqual(
            parse_content_range("bytes 0-499/*"),
            {"unit": "bytes", "start": 0, "end": 499, "length": None},
        )

    def test_whitespace_tolerance(self):
        self.assertEqual(
            parse_content_range("  bytes 0-499/1234  "),
            {"unit": "bytes", "start": 0, "end": 499, "length": 1234},
        )

    def test_single_byte_range(self):
        self.assertEqual(
            parse_content_range("bytes 5-5/100"),
            {"unit": "bytes", "start": 5, "end": 5, "length": 100},
        )

    def test_type_errors(self):
        for invalid in [None, 123, 1.5, b"bytes 0-499/1234"]:
            with self.subTest(invalid=invalid):
                with self.assertRaises(TypeError):
                    parse_content_range(invalid)

    def test_value_errors(self):
        for invalid in [
            "",
            "   ",
            "bytes",
            "bytes 0-499",
            "bytes abc-def/1234",
            "bytes 0-499/abc",
            "bytes 499-0/1234",
            "bytes -1-5/1234",
            "garbage",
        ]:
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    parse_content_range(invalid)


class TestParseRange(unittest.TestCase):
    def test_single_range(self):
        self.assertEqual(parse_range("bytes=0-499"), {"unit": "bytes", "ranges": [(0, 499)]})

    def test_open_ended(self):
        self.assertEqual(parse_range("bytes=500-"), {"unit": "bytes", "ranges": [(500, None)]})

    def test_suffix(self):
        self.assertEqual(parse_range("bytes=-500"), {"unit": "bytes", "ranges": [(None, 500)]})

    def test_multiple(self):
        expected = {"unit": "bytes", "ranges": [(0, 1), (2, 3)]}
        self.assertEqual(parse_range("bytes=0-1, 2-3"), expected)

    def test_type_error(self):
        with self.assertRaises(TypeError):
            parse_range(123)  # type: ignore[arg-type]

    def test_value_error_empty(self):
        with self.assertRaises(ValueError):
            parse_range("")

    def test_value_error_malformed(self):
        with self.assertRaises(ValueError):
            parse_range("bytes")


class TestParseAccept(unittest.TestCase):
    def test_single_media_type(self):
        self.assertEqual(
            parse_accept("text/html"),
            [{"type": "text", "subtype": "html", "quality": 1.0, "params": {}}],
        )

    def test_wildcard(self):
        self.assertEqual(
            parse_accept("*/*"),
            [{"type": "*", "subtype": "*", "quality": 1.0, "params": {}}],
        )

    def test_type_wildcard(self):
        self.assertEqual(
            parse_accept("text/*"),
            [{"type": "text", "subtype": "*", "quality": 1.0, "params": {}}],
        )

    def test_multiple_sorted_by_quality(self):
        self.assertEqual(
            parse_accept("text/html, application/json;q=0.9, */*;q=0.1"),
            [
                {"type": "text", "subtype": "html", "quality": 1.0, "params": {}},
                {"type": "application", "subtype": "json", "quality": 0.9, "params": {}},
                {"type": "*", "subtype": "*", "quality": 0.1, "params": {}},
            ],
        )

    def test_quality_zero_and_whitespace(self):
        self.assertEqual(
            parse_accept("text/*;q=0.5, text/html"),
            [
                {"type": "text", "subtype": "html", "quality": 1.0, "params": {}},
                {"type": "text", "subtype": "*", "quality": 0.5, "params": {}},
            ],
        )

    def test_accept_extensions(self):
        self.assertEqual(
            parse_accept("text/html; level=1; q=0.8"),
            [
                {
                    "type": "text",
                    "subtype": "html",
                    "quality": 0.8,
                    "params": {"level": "1"},
                }
            ],
        )

    def test_type_error(self):
        with self.assertRaises(TypeError):
            parse_accept(123)  # type: ignore[arg-type]

    def test_value_error_empty(self):
        with self.assertRaises(ValueError):
            parse_accept("")

    def test_value_error_malformed(self):
        for invalid in ["text", "text/", "/html", "text/html;q=abc", "text/html;q=1.5"]:
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    parse_accept(invalid)


class TestParseConnection(unittest.TestCase):
    def test_single_token(self):
        self.assertEqual(parse_connection("keep-alive"), ["keep-alive"])

    def test_multiple_tokens(self):
        self.assertEqual(
            parse_connection("keep-alive, upgrade"), ["keep-alive", "upgrade"]
        )

    def test_case_normalised(self):
        self.assertEqual(parse_connection("  CLOSE ,  Keep-Alive  "), ["close", "keep-alive"])

    def test_empty_tokens_dropped(self):
        self.assertEqual(parse_connection("close,,keep-alive"), ["close", "keep-alive"])

    def test_type_errors(self):
        for invalid in [None, 123, 1.5, b"keep-alive"]:
            with self.subTest(invalid=invalid):
                with self.assertRaises(TypeError):
                    parse_connection(invalid)

    def test_value_errors(self):
        for invalid in ["", "   ", ",", ", ,", " , "]:
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    parse_connection(invalid)


if __name__ == "__main__":
    unittest.main()
