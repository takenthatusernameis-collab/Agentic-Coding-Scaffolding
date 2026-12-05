"""HTTP utility functions for status codes and response handling."""

from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from typing import Dict, Optional, cast

# HTTP status code category prefixes (1xx through 5xx)
HTTP_INFORMATIONAL = 1
HTTP_SUCCESS = 2
HTTP_REDIRECTION = 3
HTTP_CLIENT_ERROR = 4
HTTP_SERVER_ERROR = 5

# Valid HTTP status code range
HTTP_STATUS_MIN = 100
HTTP_STATUS_MAX = 599


STATUS_CODES: Dict[int, str] = {
    # 1xx Informational
    100: "Continue",
    101: "Switching Protocols",
    102: "Processing",
    # 2xx Success
    200: "OK",
    201: "Created",
    202: "Accepted",
    203: "Non-Authoritative Information",
    204: "No Content",
    205: "Reset Content",
    206: "Partial Content",
    207: "Multi-Status",
    # 3xx Redirection
    300: "Multiple Choices",
    301: "Moved Permanently",
    302: "Found",
    303: "See Other",
    304: "Not Modified",
    305: "Use Proxy",
    307: "Temporary Redirect",
    308: "Permanent Redirect",
    # 4xx Client Error
    400: "Bad Request",
    401: "Unauthorized",
    402: "Payment Required",
    403: "Forbidden",
    404: "Not Found",
    405: "Method Not Allowed",
    406: "Not Acceptable",
    407: "Proxy Authentication Required",
    408: "Request Timeout",
    409: "Conflict",
    410: "Gone",
    411: "Length Required",
    412: "Precondition Failed",
    413: "Payload Too Large",
    414: "URI Too Long",
    415: "Unsupported Media Type",
    416: "Range Not Satisfiable",
    417: "Expectation Failed",
    418: "I'm a teapot",
    421: "Misdirected Request",
    422: "Unprocessable Entity",
    423: "Locked",
    424: "Failed Dependency",
    425: "Too Early",
    426: "Upgrade Required",
    428: "Precondition Required",
    429: "Too Many Requests",
    431: "Request Header Fields Too Large",
    451: "Unavailable For Legal Reasons",
    # 5xx Server Error
    500: "Internal Server Error",
    501: "Not Implemented",
    502: "Bad Gateway",
    503: "Service Unavailable",
    504: "Gateway Timeout",
    505: "HTTP Version Not Supported",
    506: "Variant Also Negotiates",
    507: "Insufficient Storage",
    508: "Loop Detected",
    510: "Not Extended",
    511: "Network Authentication Required",
}
__all__ = [
    "format_status_line",
    "is_client_error",
    "is_error",
    "is_informational",
    "is_redirection",
    "is_server_error",
    "is_success",
    "parse_accept",
    "parse_accept_ranges",
    "parse_cache_control",
    "parse_connection",
    "parse_content_disposition",
    "parse_content_encoding",
    "parse_content_language",
    "parse_content_range",
    "parse_range",
    "parse_content_type",
    "parse_forwarded",
    "parse_retry_after",
    "status_code_category",
    "status_message",
]


def _validate_status_code(code: int) -> int:
    """Validate that *code* is a valid HTTP status code.

    Args:
        code: The HTTP status code to validate.

    Returns:
        The validated status code.

    Raises:
        TypeError: If *code* is not an int (including bool).
        ValueError: If *code* is outside the valid range 100-599.
    """
    if isinstance(code, bool) or not isinstance(code, int):
        raise TypeError(f"code must be an int, got {type(code).__name__}")
    if code < HTTP_STATUS_MIN or code > HTTP_STATUS_MAX:
        raise ValueError(
            f"code must be between {HTTP_STATUS_MIN} and {HTTP_STATUS_MAX}, got {code}"
        )
    return code


def status_code_category(code: int) -> int:
    """Return the HTTP status code category (1-5) for a given code.

    Args:
        code: The HTTP status code. Must be an integer between 100 and 599.

    Returns:
        The leading digit of the status code (1 through 5).

    Raises:
        TypeError: If *code* is not an int.
        ValueError: If *code* is outside the valid range 100-599.
    """
    _validate_status_code(code)
    return code // 100


def status_message(code: int) -> Optional[str]:
    """Return the standard reason phrase for an HTTP status code.

    Args:
        code: The HTTP status code. Must be an integer between 100 and 599.

    Returns:
        The standard reason phrase, or ``None`` if the code is unknown.

    Raises:
        TypeError: If *code* is not an int.
        ValueError: If *code* is outside the valid range 100-599.
    """
    _validate_status_code(code)
    return STATUS_CODES.get(code)


def is_informational(code: int) -> bool:
    """Return ``True`` if the status code is a 1xx informational response.

    Args:
        code: The HTTP status code. Must be an integer between 100 and 599.

    Raises:
        TypeError: If *code* is not an int.
        ValueError: If *code* is outside the valid range 100-599.
    """
    _validate_status_code(code)
    return status_code_category(code) == HTTP_INFORMATIONAL


def is_success(code: int) -> bool:
    """Return ``True`` if the status code is a 2xx success response.

    Args:
        code: The HTTP status code. Must be an integer between 100 and 599.

    Raises:
        TypeError: If *code* is not an int.
        ValueError: If *code* is outside the valid range 100-599.
    """
    _validate_status_code(code)
    return status_code_category(code) == HTTP_SUCCESS


def is_redirection(code: int) -> bool:
    """Return ``True`` if the status code is a 3xx redirection response.

    Args:
        code: The HTTP status code. Must be an integer between 100 and 599.

    Raises:
        TypeError: If *code* is not an int.
        ValueError: If *code* is outside the valid range 100-599.
    """
    _validate_status_code(code)
    return status_code_category(code) == HTTP_REDIRECTION


def is_client_error(code: int) -> bool:
    """Return ``True`` if the status code is a 4xx client error response.

    Args:
        code: The HTTP status code. Must be an integer between 100 and 599.

    Raises:
        TypeError: If *code* is not an int.
        ValueError: If *code* is outside the valid range 100-599.
    """
    _validate_status_code(code)
    return status_code_category(code) == HTTP_CLIENT_ERROR


def is_server_error(code: int) -> bool:
    """Return ``True`` if the status code is a 5xx server error response.

    Args:
        code: The HTTP status code. Must be an integer between 100 and 599.

    Raises:
        TypeError: If *code* is not an int.
        ValueError: If *code* is outside the valid range 100-599.
    """
    _validate_status_code(code)
    return status_code_category(code) == HTTP_SERVER_ERROR


def is_error(code: int) -> bool:
    """Return ``True`` if the status code is a 4xx or 5xx error response.

    Args:
        code: The HTTP status code. Must be an integer between 100 and 599.

    Raises:
        TypeError: If *code* is not an int.
        ValueError: If *code* is outside the valid range 100-599.
    """
    _validate_status_code(code)
    category = status_code_category(code)
    return category in (HTTP_CLIENT_ERROR, HTTP_SERVER_ERROR)


def format_status_line(code: int) -> str:
    """Return a formatted HTTP status line for *code*.

    Args:
        code: The HTTP status code. Must be an integer between 100 and 599.

    Returns:
        A string of the form ``"<code> <reason>"`` where *reason* is the
        standard reason phrase, or ``"<code> Unknown"`` when no phrase is
        registered for the code.

    Raises:
        TypeError: If *code* is not an int.
        ValueError: If *code* is outside the valid range 100-599.
    """
    _validate_status_code(code)
    message = status_message(code)
    reason = message if message is not None else "Unknown"
    return f"{code} {reason}"


def parse_content_disposition(value: str) -> Dict[str, str]:
    """Parse a ``Content-Disposition`` header value into a mapping.

    The ``Content-Disposition`` header (RFC 6266, RFC 2183) is a disposition
    type (``inline`` or ``attachment``) followed by zero or more
    ``;``-separated ``name=value`` parameters. Quoted-string parameter values
    are unquoted and backslash escapes are resolved; parameter names and the
    disposition type are lower-cased. Semicolons inside a quoted string do not
    split parameters.

    Args:
        value: The header value, e.g. ``'attachment; filename="a.txt"'``.

    Returns:
        A dict whose ``"type"`` key holds the disposition type and whose
        remaining keys hold the parameters, e.g.
        ``{"type": "attachment", "filename": "a.txt"}``.

    Raises:
        TypeError: If *value* is not a string.
        ValueError: If *value* is empty, has no disposition type, or contains
            a malformed parameter.
            # audit-ignore: ValueError

    Examples:
        >>> parse_content_disposition("attachment")
        {'type': 'attachment'}
        >>> parse_content_disposition('attachment; filename="example.txt"')
        {'type': 'attachment', 'filename': 'example.txt'}
        >>> parse_content_disposition("inline; filename=report.pdf")
        {'type': 'inline', 'filename': 'report.pdf'}
        >>> parse_content_disposition('attachment; filename="a;b.txt"')
        {'type': 'attachment', 'filename': 'a;b.txt'}
    """
    if not isinstance(value, str):
        raise TypeError("value must be a string")
    stripped = value.strip()
    if not stripped:
        raise ValueError("value must not be empty")
    parts = _split_header_params(stripped)
    disposition_type = parts[0].strip().lower()
    if not disposition_type:
        raise ValueError("value must start with a disposition type")
    result: Dict[str, str] = {"type": disposition_type}
    for part in parts[1:]:
        part = part.strip()
        if not part:
            continue
        if "=" not in part:
            raise ValueError(f"Malformed Content-Disposition parameter: {part!r}")
        name, _, raw = part.partition("=")
        name = name.strip().lower()
        if not name:
            raise ValueError(f"Malformed Content-Disposition parameter: {part!r}")
        raw = raw.strip()
        if len(raw) >= 2 and raw.startswith('"') and raw.endswith('"'):
            raw = _unquote_header_string(raw[1:-1])
        result[name] = raw
    return result


def parse_content_type(value: str) -> Dict[str, str]:
    """Parse a ``Content-Type`` header value into a mapping.

    The ``Content-Type`` header (RFC 9110 section 8.3) is a media type of the
    form ``type/subtype`` followed by zero or more ``;``-separated
    ``name=value`` parameters, e.g. ``text/html; charset=utf-8``. The media
    type and parameter names are lower-cased; quoted-string parameter values
    are unquoted and backslash escapes are resolved. Semicolons inside a quoted
    string do not split parameters.

    Args:
        value: The header value, e.g. ``'text/html; charset="utf-8"'``.

    Returns:
        A dict whose ``"type"`` key holds the lower-cased media type and whose
        remaining keys hold the parameters, e.g.
        ``{"type": "text/html", "charset": "utf-8"}``.

    Raises:
        TypeError: If *value* is not a string.
        ValueError: If *value* is empty, has no ``type/subtype`` media type, or
            contains a malformed parameter.
            # audit-ignore: ValueError

    Examples:
        >>> parse_content_type("text/html")
        {'type': 'text/html'}
        >>> parse_content_type("Text/HTML; charset=utf-8")
        {'type': 'text/html', 'charset': 'utf-8'}
        >>> parse_content_type('application/json; charset="utf-8"')
        {'type': 'application/json', 'charset': 'utf-8'}
        >>> parse_content_type("multipart/form-data; boundary=abc")
        {'type': 'multipart/form-data', 'boundary': 'abc'}
    """
    if not isinstance(value, str):
        raise TypeError("value must be a string")
    stripped = value.strip()
    if not stripped:
        raise ValueError("value must not be empty")
    parts = _split_header_params(stripped)
    media_type = parts[0].strip().lower()
    main_type, sep, sub_type = media_type.partition("/")
    if not sep or not main_type or not sub_type:
        raise ValueError(f"Missing type/subtype media type in Content-Type: {value!r}")
    result: Dict[str, str] = {"type": media_type}
    for part in parts[1:]:
        part = part.strip()
        if not part:
            continue
        if "=" not in part:
            raise ValueError(f"Malformed Content-Type parameter: {part!r}")
        name, _, raw = part.partition("=")
        name = name.strip().lower()
        if not name:
            raise ValueError(f"Malformed Content-Type parameter: {part!r}")
        raw = raw.strip()
        if len(raw) >= 2 and raw.startswith('"') and raw.endswith('"'):
            raw = _unquote_header_string(raw[1:-1])
        result[name] = raw
    return result


def parse_accept(value: str) -> list[dict[str, object]]:
    """Parse an ``Accept`` header value into a list of media ranges.

    The ``Accept`` header (RFC 9110 section 12.2.1) is a comma-separated list
    of media ranges. Each media range is of the form ``type/subtype``,
    ``type/*``, or ``*/*`` and may carry a quality weight (``q``) parameter
    plus additional accept-extension parameters. Results are sorted by
    descending quality weight (ties preserve input order).

    Args:
        value: The header value, e.g.
            ``'text/html, application/json;q=0.9, */*;q=0.1'``.

    Returns:
        A list of dicts, each with keys ``"type"``, ``"subtype"``,
        ``"quality"`` (a float in ``[0, 1]``), and ``"params"`` (a dict of
        accept-extension parameters excluding ``q``), sorted by descending
        quality.

    Raises:
        TypeError: If *value* is not a string.
        ValueError: If *value* is empty or malformed, or if a ``q`` value is
            outside ``[0, 1]``.
            # audit-ignore: ValueError

    Examples:
        >>> parse_accept("text/html")
        [{'type': 'text', 'subtype': 'html', 'quality': 1.0, 'params': {}}]
        >>> parse_accept("*/*")
        [{'type': '*', 'subtype': '*', 'quality': 1.0, 'params': {}}]
        >>> parse_accept("text/*;q=0.5")
        [{'type': 'text', 'subtype': '*', 'quality': 0.5, 'params': {}}]
    """
    if not isinstance(value, str):
        raise TypeError("value must be a string")
    stripped = value.strip()
    if not stripped:
        raise ValueError("value must not be empty")
    results: list[dict[str, object]] = []
    for range_part in stripped.split(","):
        range_part = range_part.strip()
        if not range_part:
            raise ValueError(f"malformed Accept header: {value!r}")
        media_range, _, params_str = range_part.partition(";")
        media_range = media_range.strip()
        if not media_range:
            raise ValueError(f"malformed Accept header: {value!r}")
        main_type, sep, sub_type = media_range.partition("/")
        if not sep or not main_type or not sub_type:
            raise ValueError(f"malformed Accept header: {value!r}")
        quality = 1.0
        params: dict[str, str] = {}
        if params_str:
            for param in params_str.split(";"):
                param = param.strip()
                if not param:
                    continue
                if "=" not in param:
                    raise ValueError(f"malformed Accept header: {value!r}")
                name, _, raw = param.partition("=")
                name = name.strip().lower()
                raw = raw.strip()
                if not name:
                    raise ValueError(f"malformed Accept header: {value!r}")
                if name == "q":
                    try:
                        quality = float(raw)
                    except ValueError:
                        raise ValueError(f"malformed Accept header: {value!r}")
                    if quality < 0.0 or quality > 1.0:
                        raise ValueError(f"malformed Accept header: {value!r}")
                else:
                    params[name] = raw
        results.append(
            {
                "type": main_type.lower(),
                "subtype": sub_type.lower(),
                "quality": quality,
                "params": params,
            }
        )
    results.sort(key=lambda item: cast(float, item["quality"]), reverse=True)
    return results


def parse_accept_ranges(value: str) -> Optional[str]:
    """Parse an ``Accept-Ranges`` header value.

    The ``Accept-Ranges`` header (RFC 9110 section 14.2) indicates which
    range units the server supports. A value of ``"none"`` means ranges are
    not supported. Other values name a range unit (typically ``"bytes"``).

    Args:
        value: The header value, e.g. ``"bytes"`` or ``"none"``.

    Returns:
        The (lower-cased) range unit, or ``None`` when the value is ``"none"``.

    Raises:
        TypeError: If *value* is not a string.
        ValueError: If *value* is empty.
            # audit-ignore: ValueError

    Examples:
        >>> parse_accept_ranges("bytes")
        'bytes'
        >>> parse_accept_ranges("none")
        >>> parse_accept_ranges("  Bytes  ")
        'bytes'
    """
    if not isinstance(value, str):
        raise TypeError("value must be a string")
    stripped = value.strip().lower()
    if not stripped:
        raise ValueError("value must not be empty")
    if stripped == "none":
        return None
    return stripped


def parse_cache_control(value: str) -> Dict[str, Optional[str]]:
    """Parse a ``Cache-Control`` header value into a directive mapping.

    The ``Cache-Control`` header (RFC 9111 section 5.2) is a ``;``-separated
    list of directives. A directive is either a bare token (e.g. ``no-store``)
    or a ``name=value`` pair (e.g. ``max-age=3600``). Directive names are
    lower-cased; quoted-string values are unquoted and backslash escapes are
    resolved. Semicolons inside a quoted string do not split directives.

    Args:
        value: The header value, e.g. ``'max-age=3600; private'``.

    Returns:
        A dict whose keys are the lower-cased directive names. Bare directives
        map to ``None``; ``name=value`` directives map to the (unquoted) value
        string, e.g. ``{"max-age": "3600", "private": None}``.

    Raises:
        TypeError: If *value* is not a string.
        ValueError: If *value* is empty or contains a malformed directive.
            # audit-ignore: ValueError

    Examples:
        >>> parse_cache_control("no-store")
        {'no-store': None}
        >>> parse_cache_control("max-age=3600; private")
        {'max-age': '3600', 'private': None}
        >>> parse_cache_control('no-cache; foo="a;b"')
        {'no-cache': None, 'foo': 'a;b'}
        >>> parse_cache_control("  MAX-AGE = 60 ;  no-transform ")
        {'max-age': '60', 'no-transform': None}
    """
    if not isinstance(value, str):
        raise TypeError("value must be a string")
    stripped = value.strip()
    if not stripped:
        raise ValueError("value must not be empty")
    parts = _split_header_params(stripped)
    result: Dict[str, Optional[str]] = {}
    for part in parts:
        part = part.strip()
        if not part:
            continue
        if "=" in part:
            name, _, raw = part.partition("=")
            name = name.strip().lower()
            if not name:
                raise ValueError(f"Malformed Cache-Control directive: {part!r}")
            raw = raw.strip()
            if len(raw) >= 2 and raw.startswith('"') and raw.endswith('"'):
                raw = _unquote_header_string(raw[1:-1])
            result[name] = raw
        else:
            name = part.lower()
            result[name] = None
    if not result:
        raise ValueError("value must contain at least one directive")
    return result


def parse_connection(value: str) -> list[str]:
    """Parse a ``Connection`` header value into a list of connection tokens.

    The ``Connection`` header (RFC 9110 section 7.6.1) lists the control
    options the sender desires for the current connection, e.g. ``keep-alive``,
    ``close``, or ``upgrade``. It is a comma-separated list of tokens; each
    token is stripped of surrounding whitespace and lower-cased, and empty
    elements (from stray or trailing commas) are dropped.

    Args:
        value: The header value, e.g. ``'keep-alive, upgrade'``.

    Returns:
        A list of lower-cased connection tokens, e.g.
        ``["keep-alive", "upgrade"]``.

    Raises:
        TypeError: If *value* is not a string.
        ValueError: If *value* is empty or contains no connection tokens.

    Examples:
        >>> parse_connection("keep-alive")
        ['keep-alive']
        >>> parse_connection("keep-alive, upgrade")
        ['keep-alive', 'upgrade']
        >>> parse_connection("  CLOSE ,  keep-alive  ")
        ['close', 'keep-alive']
        >>> parse_connection("close,,keep-alive")
        ['close', 'keep-alive']
    """
    if not isinstance(value, str):
        raise TypeError("value must be a string")
    stripped = value.strip()
    if not stripped:
        raise ValueError("value must not be empty")
    tokens = [token.strip().lower() for token in stripped.split(",")]
    tokens = [token for token in tokens if token]
    if not tokens:
        raise ValueError("value must contain at least one connection token")
    return tokens


def parse_content_encoding(value: str) -> list[str]:
    """Parse a ``Content-Encoding`` header value into a list of codings.

    The ``Content-Encoding`` header (RFC 9110 section 8.4) is a
    comma-separated list of codings applied to the representation, e.g.
    ``"gzip, br"``. Each coding is stripped of surrounding whitespace and
    empty elements (from stray or trailing commas) are dropped. The original
    casing of each coding is preserved.

    Args:
        value: The header value, e.g. ``"gzip, br"``.

    Returns:
        A list of codings, e.g. ``["gzip", "br"]``.

    Raises:
        TypeError: If *value* is not a string.
        ValueError: If *value* is empty or contains no codings.
            # audit-ignore: ValueError

    Examples:
        >>> parse_content_encoding("gzip")
        ['gzip']
        >>> parse_content_encoding("gzip, br")
        ['gzip', 'br']
        >>> parse_content_encoding("gzip,,br")
        ['gzip', 'br']
        >>> parse_content_encoding("  gzip ,  br  ")
        ['gzip', 'br']
    """
    if not isinstance(value, str):
        raise TypeError("value must be a string")
    stripped = value.strip()
    if not stripped:
        raise ValueError("value must not be empty")
    codings = [c.strip() for c in stripped.split(",")]
    codings = [c for c in codings if c]
    if not codings:
        raise ValueError("value must contain at least one coding")
    return codings


def parse_content_language(value: str) -> list[str]:
    """Parse a ``Content-Language`` header value into a list of language tags.

    The ``Content-Language`` header (RFC 9110 section 8.5) is a
    comma-separated list of language tags (RFC 5646), e.g. ``"en-US, fr"``.
    Each tag is stripped of surrounding whitespace and empty list elements
    (produced by stray or trailing commas) are dropped. The original casing of
    each tag is preserved.

    Args:
        value: The header value, e.g. ``"en-US, fr, de"``.

    Returns:
        A list of language tags, e.g. ``["en-US", "fr", "de"]``.

    Raises:
        TypeError: If *value* is not a string.
        ValueError: If *value* is empty or contains no language tags.
            # audit-ignore: ValueError

    Examples:
        >>> parse_content_language("en-US")
        ['en-US']
        >>> parse_content_language("en-US, fr, de")
        ['en-US', 'fr', 'de']
        >>> parse_content_language("en-US,fr,,de")
        ['en-US', 'fr', 'de']
        >>> parse_content_language("  en-US ,  fr  ")
        ['en-US', 'fr']
    """
    if not isinstance(value, str):
        raise TypeError("value must be a string")
    stripped = value.strip()
    if not stripped:
        raise ValueError("value must not be empty")
    tags = [tag.strip() for tag in stripped.split(",")]
    tags = [tag for tag in tags if tag]
    if not tags:
        raise ValueError("value must contain at least one language tag")
    return tags


def parse_content_range(value: str) -> Dict[str, object]:
    """Parse a ``Content-Range`` header value into a mapping.

    The ``Content-Range`` header (RFC 9110 section 14.2) indicates where in a
    partial entity body a fragment belongs, or that a range request cannot be
    satisfied. It has the form ``<unit> <start>-<end>/<length>`` for a byte
    range, ``<unit> */<length>`` when the range is unsatisfiable, or
    ``<unit> <start>-<end>/*`` when the instance length is unknown.

    Args:
        value: The header value, e.g. ``"bytes 0-499/1234"``.

    Returns:
        A dict with keys ``"unit"``, ``"start"``, ``"end"``, and ``"length"``.
        For an unsatisfiable range (``*/<length>``) ``start`` and ``end`` are
        ``None``; when the instance length is unknown (``<start>-<end>/*``)
        ``length`` is ``None``.

    Raises:
        TypeError: If *value* is not a string.
        ValueError: If *value* is empty or malformed.
            # audit-ignore: ValueError

    Examples:
        >>> parse_content_range("bytes 0-499/1234")
        {'unit': 'bytes', 'start': 0, 'end': 499, 'length': 1234}
        >>> parse_content_range("bytes */1234")
        {'unit': 'bytes', 'start': None, 'end': None, 'length': 1234}
        >>> parse_content_range("bytes 0-499/*")
        {'unit': 'bytes', 'start': 0, 'end': 499, 'length': None}
    """
    if not isinstance(value, str):
        raise TypeError("value must be a string")
    stripped = value.strip()
    if not stripped:
        raise ValueError("value must not be empty")
    parts = stripped.split()
    if len(parts) != 2:
        raise ValueError(f"malformed Content-Range value: {value!r}")
    unit = parts[0]
    range_spec = parts[1]
    if "/" not in range_spec:
        raise ValueError(f"malformed Content-Range value: {value!r}")
    range_part, _, length_part = range_spec.partition("/")
    if length_part == "*":
        length: Optional[int] = None
    else:
        try:
            length = int(length_part)
        except ValueError:
            raise ValueError(f"malformed Content-Range value: {value!r}")
        if length < 0:
            raise ValueError(f"malformed Content-Range value: {value!r}")
    if range_part == "*":
        start: Optional[int] = None
        end: Optional[int] = None
    else:
        if "-" not in range_part:
            raise ValueError(f"malformed Content-Range value: {value!r}")
        start_part, _, end_part = range_part.partition("-")
        try:
            start = int(start_part)
        except ValueError:
            raise ValueError(f"malformed Content-Range value: {value!r}")
        try:
            end = int(end_part)
        except ValueError:
            raise ValueError(f"malformed Content-Range value: {value!r}")
        if start < 0 or end < 0 or start > end:
            raise ValueError(f"malformed Content-Range value: {value!r}")
    return {"unit": unit, "start": start, "end": end, "length": length}


def parse_range(value: str) -> Dict[str, object]:
    """Parse a ``Range`` request header value (RFC 9110 section 14.1.2).

    Supports byte ranges of the form ``bytes=start-end``, ``bytes=start-``
    (open-ended), and ``bytes=-suffix`` (suffix range). Multiple ranges may be
    separated by commas.

    Args:
        value: The header value, e.g. ``"bytes=0-499"``.

    Returns:
        A dict with keys ``"unit"`` (the range unit, lower-cased) and
        ``"ranges"`` (a list of ``(start, end)`` tuples where either bound may
        be ``None`` for an open-ended or suffix range).

    Raises:
        TypeError: If *value* is not a string.
        ValueError: If *value* is empty or malformed.

    Examples:
        >>> parse_range("bytes=0-499")
        {'unit': 'bytes', 'ranges': [(0, 499)]}
        >>> parse_range("bytes=500-")
        {'unit': 'bytes', 'ranges': [(500, None)]}
        >>> parse_range("bytes=-500")
        {'unit': 'bytes', 'ranges': [(None, 500)]}
    """
    if not isinstance(value, str):
        raise TypeError("value must be a string")
    stripped = value.strip()
    if not stripped:
        raise ValueError("value must not be empty")
    if "=" not in stripped:
        raise ValueError(f"Malformed Range header: {value!r}")
    unit, _, spec = stripped.partition("=")
    unit = unit.strip().lower()
    if not unit:
        raise ValueError(f"Malformed Range header: {value!r}")
    ranges: list[tuple[Optional[int], Optional[int]]] = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            raise ValueError(f"Malformed Range header: {value!r}")
        if "-" not in part:
            raise ValueError(f"Malformed Range header: {value!r}")
        left, _, right = part.partition("-")
        left = left.strip()
        right = right.strip()
        if not left and not right:
            raise ValueError(f"Malformed Range header: {value!r}")
        start = int(left) if left else None
        end = int(right) if right else None
        ranges.append((start, end))
    return {"unit": unit, "ranges": ranges}


def parse_forwarded(value: str) -> Dict[str, str]:
    """Parse a single ``Forwarded`` header element into a mapping.

    The ``Forwarded`` header (RFC 7239) is a ``;``-separated list of
    ``name=value`` forwarded parameters (``for``, ``by``, ``host``, ``proto``,
    plus any extension parameters). Parameter names are lower-cased;
    quoted-string values are unquoted and backslash escapes are resolved.
    Semicolons inside a quoted string do not split parameters.

    Args:
        value: A single Forwarded header element, e.g.
            ``'for=192.0.2.60;proto=http;by=203.0.113.60'``.

    Returns:
        A dict whose keys are the lower-cased parameter names and whose values
        are the unquoted parameter values, e.g.
        ``{"for": "192.0.2.60", "proto": "http", "by": "203.0.113.60"}``.

    Raises:
        TypeError: If *value* is not a string.
        ValueError: If *value* is empty or contains a malformed parameter.
            # audit-ignore: ValueError

    Examples:
        >>> parse_forwarded("for=192.0.2.60")
        {'for': '192.0.2.60'}
        >>> parse_forwarded("for=192.0.2.60;proto=http;by=203.0.113.60")
        {'for': '192.0.2.60', 'proto': 'http', 'by': '203.0.113.60'}
        >>> parse_forwarded('for="_:1"; host="example.com"')
        {'for': '_:1', 'host': 'example.com'}
        >>> parse_forwarded("for=192.0.2.60; by=203.0.113.60")
        {'for': '192.0.2.60', 'by': '203.0.113.60'}
        >>> parse_forwarded("for=192.0.2.60;")
        {'for': '192.0.2.60'}
    """
    if not isinstance(value, str):
        raise TypeError("value must be a string")
    stripped = value.strip()
    if not stripped:
        raise ValueError("value must not be empty")
    parts = _split_header_params(stripped)
    result: Dict[str, str] = {}
    for part in parts:
        part = part.strip()
        if not part:
            continue
        if "=" not in part:
            raise ValueError(f"Malformed Forwarded parameter: {part!r}")
        name, _, raw = part.partition("=")
        name = name.strip().lower()
        if not name:
            raise ValueError(f"Malformed Forwarded parameter: {part!r}")
        raw = raw.strip()
        if len(raw) >= 2 and raw.startswith('"') and raw.endswith('"'):
            raw = _unquote_header_string(raw[1:-1])
        result[name] = raw
    return result


def parse_retry_after(value: str, *, now: Optional[datetime] = None) -> int:
    """Parse an HTTP ``Retry-After`` header value into a number of seconds.

    The ``Retry-After`` header (RFC 9110 section 10.2.3) is either a
    non-negative integer count of seconds or an HTTP-date. This helper accepts
    both forms and returns the number of seconds to wait.

    Args:
        value: The header value. Either a non-negative integer string
            (e.g. ``"120"``) or an HTTP-date (e.g.
            ``"Wed, 21 Oct 2015 07:28:00 GMT"``).
        now: The reference time used to resolve an HTTP-date. Defaults to the
            current UTC time. Ignored when *value* is an integer count.

    Returns:
        The number of seconds to wait. Never negative; HTTP-dates in the past
        yield ``0``.

    Raises:
        TypeError: If *value* is not a string, or *now* is neither a datetime
            nor ``None``.
        ValueError: If *value* is empty, negative, or neither a valid
            non-negative integer nor a parseable HTTP-date.
            # audit-ignore: ValueError

    Examples:
        >>> parse_retry_after("120")
        120
        >>> parse_retry_after("0")
        0
        >>> parse_retry_after(
        ...     "Wed, 21 Oct 2015 07:28:00 GMT",
        ...     now=datetime(2015, 10, 21, 7, 27, 0, tzinfo=timezone.utc),
        ... )
        60
        >>> parse_retry_after(
        ...     "Wed, 21 Oct 2015 07:28:00 GMT",
        ...     now=datetime(2015, 10, 21, 8, 0, 0, tzinfo=timezone.utc),
        ... )
        0
    """
    if not isinstance(value, str):
        raise TypeError("value must be a string")
    if now is not None and not isinstance(now, datetime):
        raise TypeError("now must be a datetime or None")
    stripped = value.strip()
    if not stripped:
        raise ValueError("value must not be empty")
    if stripped.isdigit():
        return int(stripped)
    try:
        retry_at = parsedate_to_datetime(stripped)
    except (TypeError, ValueError):
        raise ValueError(f"Could not parse Retry-After value: {value!r}")
    if retry_at is None:
        raise ValueError(f"Could not parse Retry-After value: {value!r}")
    if retry_at.tzinfo is None:
        retry_at = retry_at.replace(tzinfo=timezone.utc)
    reference = now if now is not None else datetime.now(timezone.utc)
    if reference.tzinfo is None:
        reference = reference.replace(tzinfo=timezone.utc)
    seconds = int((retry_at - reference).total_seconds())
    return max(seconds, 0)


def _split_header_params(value: str) -> list[str]:
    """Split a header value on ``;`` separators outside quoted strings."""
    parts: list[str] = []
    current: list[str] = []
    in_quotes = False
    escaped = False
    for ch in value:
        if escaped:
            current.append(ch)
            escaped = False
        elif ch == "\\" and in_quotes:
            current.append(ch)
            escaped = True
        elif ch == '"':
            in_quotes = not in_quotes
            current.append(ch)
        elif ch == ";" and not in_quotes:
            parts.append("".join(current))
            current = []
        else:
            current.append(ch)
    parts.append("".join(current))
    return parts


def _unquote_header_string(text: str) -> str:
    """Resolve backslash escapes in a quoted-string body."""
    out: list[str] = []
    escaped = False
    for ch in text:
        if escaped:
            out.append(ch)
            escaped = False
        elif ch == "\\":
            escaped = True
        else:
            out.append(ch)
    if escaped:
        out.append("\\")
    return "".join(out)
