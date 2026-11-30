"""HTTP utility functions for status codes and response handling."""

from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from typing import Dict, Optional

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
