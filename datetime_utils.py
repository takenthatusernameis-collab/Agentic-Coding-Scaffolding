"""Date and time utility functions."""

import calendar
from datetime import datetime, timedelta
from typing import Union

DateTimeLike = Union[str, datetime]
__all__ = [
    "add_days",
    "add_hours",
    "add_minutes",
    "add_months",
    "add_seconds",
    "add_weeks",
    "add_years",
    "days_between",
    "end_of_day",
    "end_of_month",
    "end_of_year",
    "format_date",
    "format_datetime",
    "get_weekday_name",
    "is_leap_year",
     "is_same_day",
     "is_same_hour",
     "is_same_month",

    "is_same_quarter",
    "is_same_week",
    "is_same_year",
    "parse_date",
    "parse_datetime",
    "start_of_day",
    "start_of_month",
    "start_of_year",
]


def parse_datetime(value: str, fmt: str = "%Y-%m-%d %H:%M:%S") -> datetime:
    """Parse a string into a datetime object.

    Args:
        value: The string to parse.
        fmt: The expected format string. Defaults to ``%Y-%m-%d %H:%M:%S``.

    Returns:
        The parsed datetime object.

        Raises:
        TypeError: If *value* is not a string.
        ValueError: If the string does not match the format.  # audit-ignore: ValueError
    """
    if not isinstance(value, str):
        raise TypeError("value must be a string")
    return datetime.strptime(value, fmt)


def format_datetime(dt: datetime, fmt: str = "%Y-%m-%d %H:%M:%S") -> str:
    """Format a datetime object as a string.

    Args:
        dt: The datetime to format.
        fmt: The desired format string. Defaults to ``%Y-%m-%d %H:%M:%S``.

    Returns:
        The formatted string.

    Raises:
        TypeError: If *dt* is not a datetime.
    """
    if not isinstance(dt, datetime):
        raise TypeError("dt must be a datetime")
    return dt.strftime(fmt)


def parse_date(value: str, fmt: str = "%Y-%m-%d") -> datetime:
    """Parse a string into a datetime object (date only).

    Args:
        value: The string to parse.
        fmt: The expected format string. Defaults to ``%Y-%m-%d``.

    Returns:
        The parsed datetime object.

    Raises:
        TypeError: If *value* is not a string.
        ValueError: If the string does not match the format.  # audit-ignore: ValueError

    Examples:
        >>> parse_date("2024-03-15")
        datetime.datetime(2024, 3, 15, 0, 0)
        >>> parse_date("15/03/2024", "%d/%m/%Y")
        datetime.datetime(2024, 3, 15, 0, 0)
    """
    if not isinstance(value, str):
        raise TypeError("value must be a string")
    return datetime.strptime(value, fmt)


def format_date(dt: datetime, fmt: str = "%Y-%m-%d") -> str:
    """Format a datetime object as a date string.

    Args:
        dt: The datetime to format.
        fmt: The desired format string. Defaults to ``%Y-%m-%d``.

    Returns:
        The formatted string.

    Raises:
        TypeError: If *dt* is not a datetime.

    Examples:
        >>> format_date(datetime(2024, 3, 15, 10, 30, 0))
        '2024-03-15'
        >>> format_date(datetime(2024, 3, 15), "%d/%m/%Y")
        '15/03/2024'
    """
    if not isinstance(dt, datetime):
        raise TypeError("dt must be a datetime")
    return dt.strftime(fmt)


def days_between(start: DateTimeLike, end: DateTimeLike) -> int:
    """Return the absolute number of whole days between two dates.

    Args:
        start: A datetime or parseable string (format ``%Y-%m-%d``).
        end: A datetime or parseable string (format ``%Y-%m-%d``).

    Returns:
        The absolute difference in days.

    Raises:
        ValueError: If a string argument cannot be parsed.
    """
    start_dt = _coerce_datetime(start, "%Y-%m-%d")
    end_dt = _coerce_datetime(end, "%Y-%m-%d")
    delta = end_dt - start_dt
    return abs(delta.days)


def is_leap_year(year: int) -> bool:
    """Return True if *year* is a leap year.

    Args:
        year: The year to check.

    Returns:
        True if the year is a leap year, False otherwise.

    Raises:
        TypeError: If *year* is not an int (including booleans).
        ValueError: If year is less than 1.
    """
    if isinstance(year, bool) or not isinstance(year, int):
        raise TypeError("year must be an int")
    if year < 1:
        raise ValueError("Year must be a positive integer.")
    return (year % 4 == 0 and year % 100 != 0) or (year % 400 == 0)


def add_days(dt: DateTimeLike, days: int) -> datetime:
    """Add (or subtract, if negative) a number of days to a datetime.

    Args:
        dt: A datetime or a string parseable with ``%Y-%m-%d``/``%Y-%m-%d %H:%M:%S``.
        days: The number of days to add. May be negative.

    Returns:
        A new datetime shifted by the given number of days.

    Raises:
        TypeError: If *days* is not an int.
        ValueError: If a string argument cannot be parsed.
        OverflowError: If the resulting datetime exceeds the supported range
            (e.g. ``datetime.max`` plus a positive offset).
            # audit-ignore: OverflowError
    """
    if isinstance(days, bool) or not isinstance(days, int):
        raise TypeError("days must be an int")
    dt_val = _coerce_datetime(dt, "%Y-%m-%d", "%Y-%m-%d %H:%M:%S")
    return dt_val + timedelta(days=days)


def add_hours(dt: DateTimeLike, hours: int) -> datetime:
    """Add (or subtract, if negative) a number of hours to a datetime.

    A companion to :func:`add_days` that shifts *dt* forward by *hours*
    hours (or backward when *hours* is negative).

    Args:
        dt: A datetime or a string parseable with ``%Y-%m-%d`` or
            ``%Y-%m-%d %H:%M:%S``.
        hours: The number of hours to add. May be negative.

    Returns:
        A new datetime shifted by the given number of hours.

    Raises:
        TypeError: If *hours* is not an int.
        ValueError: If a string argument cannot be parsed.
        OverflowError: If the resulting datetime exceeds the supported range
            (e.g. ``datetime.max`` plus a positive offset).
            # audit-ignore: OverflowError

    Examples:
        >>> add_hours("2024-01-01", 1)
        datetime.datetime(2024, 1, 1, 1, 0)
        >>> add_hours("2024-01-01", 0)
        datetime.datetime(2024, 1, 1, 0, 0)
        >>> add_hours("2024-01-01", -1)
        datetime.datetime(2023, 12, 31, 23, 0)
    """
    if isinstance(hours, bool) or not isinstance(hours, int):
        raise TypeError("hours must be an int")
    dt_val = _coerce_datetime(dt, "%Y-%m-%d", "%Y-%m-%d %H:%M:%S")
    return dt_val + timedelta(hours=hours)


def add_minutes(dt: DateTimeLike, minutes: int) -> datetime:
    """Add (or subtract, if negative) a number of minutes to a datetime.

    A companion to :func:`add_hours` that shifts *dt* forward by *minutes*
    minutes (or backward when *minutes* is negative).

    Args:
        dt: A datetime or a string parseable with ``%Y-%m-%d`` or
            ``%Y-%m-%d %H:%M:%S``.
        minutes: The number of minutes to add. May be negative.

    Returns:
        A new datetime shifted by the given number of minutes.

    Raises:
        TypeError: If *minutes* is not an int.
        ValueError: If a string argument cannot be parsed.
        OverflowError: If the resulting datetime exceeds the supported range
            (e.g. ``datetime.max`` plus a positive offset).
            # audit-ignore: OverflowError

    Examples:
        >>> add_minutes("2024-01-01", 1)
        datetime.datetime(2024, 1, 1, 0, 1)
        >>> add_minutes("2024-01-01", 0)
        datetime.datetime(2024, 1, 1, 0, 0)
        >>> add_minutes("2024-01-01", -1)
        datetime.datetime(2023, 12, 31, 23, 59)
    """
    if isinstance(minutes, bool) or not isinstance(minutes, int):
        raise TypeError("minutes must be an int")
    dt_val = _coerce_datetime(dt, "%Y-%m-%d", "%Y-%m-%d %H:%M:%S")
    return dt_val + timedelta(minutes=minutes)


def add_seconds(dt: DateTimeLike, seconds: int) -> datetime:
    """Add (or subtract, if negative) a number of seconds to a datetime.

    A companion to :func:`add_minutes` that shifts *dt* forward by *seconds*
    seconds (or backward when *seconds* is negative).

    Args:
        dt: A datetime or a string parseable with ``%Y-%m-%d`` or
            ``%Y-%m-%d %H:%M:%S``.
        seconds: The number of seconds to add. May be negative.

    Returns:
        A new datetime shifted by the given number of seconds.

    Raises:
        TypeError: If *seconds* is not an int.
        ValueError: If a string argument cannot be parsed.
        OverflowError: If the resulting datetime exceeds the supported range
            (e.g. ``datetime.max`` plus a positive offset).
            # audit-ignore: OverflowError

    Examples:
        >>> add_seconds("2024-01-01", 1)
        datetime.datetime(2024, 1, 1, 0, 0, 1)
        >>> add_seconds("2024-01-01", 0)
        datetime.datetime(2024, 1, 1, 0, 0)
        >>> add_seconds("2024-01-01", -1)
        datetime.datetime(2023, 12, 31, 23, 59, 59)
    """
    if isinstance(seconds, bool) or not isinstance(seconds, int):
        raise TypeError("seconds must be an int")
    dt_val = _coerce_datetime(dt, "%Y-%m-%d", "%Y-%m-%d %H:%M:%S")
    return dt_val + timedelta(seconds=seconds)


def add_weeks(dt: DateTimeLike, weeks: int) -> datetime:
    """Add (or subtract, if negative) a number of weeks to a datetime.

    A companion to :func:`add_days` that shifts *dt* forward by *weeks*
    weeks (or backward when *weeks* is negative).

    Args:
        dt: A datetime or a string parseable with ``%Y-%m-%d`` or
            ``%Y-%m-%d %H:%M:%S``.
        weeks: The number of weeks to add. May be negative.

    Returns:
        A new datetime shifted by the given number of weeks.

    Raises:
        TypeError: If *weeks* is not an int.
        ValueError: If a string argument cannot be parsed.
        OverflowError: If the resulting datetime exceeds the supported range
            (e.g. ``datetime.max`` plus a positive offset).
            # audit-ignore: OverflowError

    Examples:
        >>> add_weeks("2024-01-01", 1)
        datetime.datetime(2024, 1, 8, 0, 0)
        >>> add_weeks("2024-01-01", 0)
        datetime.datetime(2024, 1, 1, 0, 0)
        >>> add_weeks("2024-01-01", -1)
        datetime.datetime(2023, 12, 25, 0, 0)
    """
    if isinstance(weeks, bool) or not isinstance(weeks, int):
        raise TypeError("weeks must be an int")
    return add_days(dt, weeks * 7)


def add_months(dt: DateTimeLike, months: int) -> datetime:
    """Add (or subtract, if negative) a number of calendar months to a datetime.

    Unlike :func:`add_days`, this is calendar-aware: the day-of-month is
    clamped to the last valid day of the target month, so adding one month to
    ``2024-01-31`` yields ``2024-02-29`` (or ``2024-02-28`` in a non-leap
    year). The time-of-day component is preserved.

    Args:
        dt: A datetime or a string parseable with ``%Y-%m-%d`` or
            ``%Y-%m-%d %H:%M:%S``.
        months: The number of months to add. May be negative.

    Returns:
        A new datetime shifted by the given number of calendar months.

    Raises:
        TypeError: If *months* is not an int.
        ValueError: If a string argument cannot be parsed, or the resulting
            year is outside the supported range (``1``..``9999``).

    Examples:
        >>> add_months("2024-01-31", 1)
        datetime.datetime(2024, 2, 29, 0, 0)
        >>> add_months("2024-01-31 12:30:00", 1)
        datetime.datetime(2024, 2, 29, 12, 30)
        >>> add_months("2024-03-15", -1)
        datetime.datetime(2024, 2, 15, 0, 0)
        >>> add_months("2024-12-15", 1)
        datetime.datetime(2025, 1, 15, 0, 0)
    """
    if isinstance(months, bool) or not isinstance(months, int):
        raise TypeError("months must be an int")
    dt_val = _coerce_datetime(dt, "%Y-%m-%d", "%Y-%m-%d %H:%M:%S")
    total = dt_val.month - 1 + months
    year = dt_val.year + total // 12
    month = total % 12 + 1
    day = min(dt_val.day, _days_in_month(year, month))
    return dt_val.replace(year=year, month=month, day=day)


def add_years(dt: DateTimeLike, years: int) -> datetime:
    """Add (or subtract, if negative) a number of calendar years to a datetime.

    Calendar-aware in the same way as :func:`add_months`: the day-of-month is
    clamped to the last valid day of the target month, so adding one year to
    the leap day ``2024-02-29`` yields ``2025-02-28``. The month and
    time-of-day components are preserved.

    Args:
        dt: A datetime or a string parseable with ``%Y-%m-%d`` or
            ``%Y-%m-%d %H:%M:%S``.
        years: The number of years to add. May be negative.

    Returns:
        A new datetime shifted by the given number of calendar years.

    Raises:
        TypeError: If *years* is not an int.
        ValueError: If a string argument cannot be parsed, or the resulting
            year is outside the supported range (``1``..``9999``).

    Examples:
        >>> add_years("2024-02-29", 1)
        datetime.datetime(2025, 2, 28, 0, 0)
        >>> add_years("2024-02-29 06:45:00", 1)
        datetime.datetime(2025, 2, 28, 6, 45)
        >>> add_years("2024-03-15", -1)
        datetime.datetime(2023, 3, 15, 0, 0)
    """
    if isinstance(years, bool) or not isinstance(years, int):
        raise TypeError("years must be an int")
    dt_val = _coerce_datetime(dt, "%Y-%m-%d", "%Y-%m-%d %H:%M:%S")
    year = dt_val.year + years
    day = min(dt_val.day, _days_in_month(year, dt_val.month))
    return dt_val.replace(year=year, day=day)


def _days_in_month(year: int, month: int) -> int:
    """Return the number of days in *month* of *year* (1 <= month <= 12)."""
    return calendar.monthrange(year, month)[1]


def get_weekday_name(dt: DateTimeLike) -> str:
    """Return the full weekday name for a given date.

    Args:
        dt: A datetime or a string parseable with ``%Y-%m-%d``.

    Returns:
        The weekday name (e.g. ``Monday``).

    Raises:
        ValueError: If a string argument cannot be parsed.
    """
    dt_val = _coerce_datetime(dt, "%Y-%m-%d")
    return dt_val.strftime("%A")


def _coerce_datetime(value: DateTimeLike, *formats: str) -> datetime:
    """Coerce a value into a datetime, trying multiple formats if needed.

    Args:
        value: A datetime (returned as-is) or a string to parse.
        *formats: Format strings to try when parsing.

    Returns:
        The resulting datetime.

    Raises:
        TypeError: If value is neither a string nor a datetime.
        ValueError: If value is a string that matches none of the formats.
    """
    if not isinstance(value, (str, datetime)):
        raise TypeError("value must be a string or datetime")
    if isinstance(value, datetime):
        return value
    for fmt in formats:
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            continue
    raise ValueError(f"Could not parse '{value}'. Expected formats: {list(formats)}")


def start_of_month(dt: DateTimeLike) -> datetime:
    """Return the first day of the month containing *dt* at midnight.

    Args:
        dt: A datetime or a string parseable with ``%Y-%m-%d`` or
            ``%Y-%m-%d %H:%M:%S``.

    Returns:
        A datetime representing midnight on the first day of the month.

    Raises:
        ValueError: If a string argument cannot be parsed.

    Examples:
        >>> start_of_month("2024-02-15")
        datetime.datetime(2024, 2, 1, 0, 0)
        >>> start_of_month("2024-01-01 12:30:00")
        datetime.datetime(2024, 1, 1, 0, 0)
    """
    dt_val = _coerce_datetime(dt, "%Y-%m-%d", "%Y-%m-%d %H:%M:%S")
    return dt_val.replace(day=1, hour=0, minute=0, second=0, microsecond=0)


def end_of_month(dt: DateTimeLike) -> datetime:
    """Return the last moment of the month containing *dt*.

    The result is the last day of the month at ``23:59:59.999999`` (the final
    representable microsecond), complementing :func:`start_of_month`. This is
    convenient for building inclusive date-range bounds.

    Args:
        dt: A datetime or a string parseable with ``%Y-%m-%d`` or
            ``%Y-%m-%d %H:%M:%S``.

    Returns:
        A datetime representing the final microsecond of the last day of the
        month.

    Raises:
        ValueError: If a string argument cannot be parsed.

    Examples:
        >>> end_of_month("2024-02-15")
        datetime.datetime(2024, 2, 29, 23, 59, 59, 999999)
        >>> end_of_month("2024-01-01 12:30:00")
        datetime.datetime(2024, 1, 31, 23, 59, 59, 999999)
    """
    dt_val = _coerce_datetime(dt, "%Y-%m-%d", "%Y-%m-%d %H:%M:%S")
    last_day = _days_in_month(dt_val.year, dt_val.month)
    return dt_val.replace(
        day=last_day, hour=23, minute=59, second=59, microsecond=999999
    )


def start_of_year(dt: DateTimeLike) -> datetime:
    """Return the first day of the year containing *dt* at midnight.

    The result is the first moment of the year (``January 1,
    00:00:00.000000``), complementing :func:`end_of_year`. Convenient for
    building inclusive date-range bounds at year granularity.

    Args:
        dt: A datetime or a string parseable with ``%Y-%m-%d`` or
            ``%Y-%m-%d %H:%M:%S``.

    Returns:
        A datetime representing midnight on January 1 of the year containing
        *dt*.

    Raises:
        ValueError: If a string argument cannot be parsed.

    Examples:
        >>> start_of_year("2024-06-15")
        datetime.datetime(2024, 1, 1, 0, 0)
        >>> start_of_year("2024-12-31 23:59:59")
        datetime.datetime(2024, 1, 1, 0, 0)
    """
    dt_val = _coerce_datetime(dt, "%Y-%m-%d", "%Y-%m-%d %H:%M:%S")
    return dt_val.replace(
        month=1, day=1, hour=0, minute=0, second=0, microsecond=0
    )


def end_of_year(dt: DateTimeLike) -> datetime:
    """Return the last moment of the year containing *dt*.

    The result is December 31 at ``23:59:59.999999`` (the final representable
    microsecond), complementing :func:`start_of_year`. Convenient for building
    inclusive date-range bounds at year granularity.

    Args:
        dt: A datetime or a string parseable with ``%Y-%m-%d`` or
            ``%Y-%m-%d %H:%M:%S``.

    Returns:
        A datetime representing the final microsecond of December 31 of the
        year containing *dt*.

    Raises:
        ValueError: If a string argument cannot be parsed.

    Examples:
        >>> end_of_year("2024-06-15")
        datetime.datetime(2024, 12, 31, 23, 59, 59, 999999)
        >>> end_of_year("2024-01-01")
        datetime.datetime(2024, 12, 31, 23, 59, 59, 999999)
    """
    dt_val = _coerce_datetime(dt, "%Y-%m-%d", "%Y-%m-%d %H:%M:%S")
    return dt_val.replace(
        month=12, day=31, hour=23, minute=59, second=59, microsecond=999999
    )


def start_of_day(dt: DateTimeLike) -> datetime:
    """Return midnight of the day containing *dt*.

    The result is the first moment of the day (``00:00:00.000000``),
    complementing :func:`end_of_day`. Convenient for building inclusive
    date-range bounds at day granularity.

    Args:
        dt: A datetime or a string parseable with ``%Y-%m-%d`` or
            ``%Y-%m-%d %H:%M:%S``.

    Returns:
        A datetime representing midnight on the day containing *dt*.

    Raises:
        ValueError: If a string argument cannot be parsed.

    Examples:
        >>> start_of_day("2024-02-15 12:30:00")
        datetime.datetime(2024, 2, 15, 0, 0)
        >>> start_of_day("2024-01-01")
        datetime.datetime(2024, 1, 1, 0, 0)
    """
    dt_val = _coerce_datetime(dt, "%Y-%m-%d", "%Y-%m-%d %H:%M:%S")
    return dt_val.replace(hour=0, minute=0, second=0, microsecond=0)


def end_of_day(dt: DateTimeLike) -> datetime:
    """Return the last moment of the day containing *dt*.

    The result is the last representable microsecond of the day
    (``23:59:59.999999``), complementing :func:`start_of_day`. Convenient for
    building inclusive date-range bounds at day granularity.

    Args:
        dt: A datetime or a string parseable with ``%Y-%m-%d`` or
            ``%Y-%m-%d %H:%M:%S``.

    Returns:
        A datetime representing the final microsecond of the day containing *dt*.

    Raises:
        ValueError: If a string argument cannot be parsed.

    Examples:
        >>> end_of_day("2024-02-15 12:30:00")
        datetime.datetime(2024, 2, 15, 23, 59, 59, 999999)
        >>> end_of_day("2024-01-01")
        datetime.datetime(2024, 1, 1, 23, 59, 59, 999999)
    """
    dt_val = _coerce_datetime(dt, "%Y-%m-%d", "%Y-%m-%d %H:%M:%S")
    return dt_val.replace(
        hour=23, minute=59, second=59, microsecond=999999
    )


def is_same_day(a: DateTimeLike, b: DateTimeLike) -> bool:
    """Return True if *a* and *b* fall on the same calendar day.

    Only the date portion is compared; the time components are ignored, so
    ``"2024-02-15 09:00"`` and ``"2024-02-15 23:59"`` are the same day while
    ``"2024-02-15"`` and ``"2024-02-16 00:00"`` are not. Both arguments are
    coerced with :func:`_coerce_datetime`, so a string is parsed with
    ``%Y-%m-%d`` or ``%Y-%m-%d %H:%M:%S``.

    Args:
        a: A datetime or a string parseable with ``%Y-%m-%d`` or
            ``%Y-%m-%d %H:%M:%S``.
        b: A datetime or a string parseable with ``%Y-%m-%d`` or
            ``%Y-%m-%d %H:%M:%S``.

    Returns:
        True if both arguments represent the same calendar day, False otherwise.

    Raises:
        TypeError: If either argument is neither a string nor a datetime.
        ValueError: If a string argument cannot be parsed.

    Examples:
        >>> is_same_day("2024-02-15 09:00:00", "2024-02-15 23:59:59")
        True
        >>> is_same_day("2024-02-15", "2024-02-16 00:00:00")
        False
        >>> is_same_day("2024-02-15 12:30:00", "2024-02-15")
        True
        >>> is_same_day("2024-02-15", "2024-02-15 00:00:00")
        True
    """
    a_val = _coerce_datetime(a, "%Y-%m-%d", "%Y-%m-%d %H:%M:%S")
    b_val = _coerce_datetime(b, "%Y-%m-%d", "%Y-%m-%d %H:%M:%S")
    return a_val.date() == b_val.date()


def is_same_hour(a: DateTimeLike, b: DateTimeLike) -> bool:
    """Return True if *a* and *b* fall in the same calendar hour.

    Only the year, month, day, and hour are compared; the minute, second, and
    microsecond components are ignored, so ``"2024-02-15 09:30:00"`` and
    ``"2024-02-15 09:59:59"`` are the same hour while ``"2024-02-15 09:59:59"``
    and ``"2024-02-15 10:00:00"`` are not. Both arguments are coerced with
    :func:`_coerce_datetime`, so a string is parsed with ``%Y-%m-%d`` or
    ``%Y-%m-%d %H:%M:%S``.

    Args:
        a: A datetime or a string parseable with ``%Y-%m-%d`` or
            ``%Y-%m-%d %H:%M:%S``.
        b: A datetime or a string parseable with ``%Y-%m-%d`` or
            ``%Y-%m-%d %H:%M:%S``.

    Returns:
        True if both arguments represent the same calendar hour, False otherwise.

    Raises:
        TypeError: If either argument is neither a string nor a datetime.
        ValueError: If a string argument cannot be parsed.

    Examples:
        >>> is_same_hour("2024-02-15 09:30:00", "2024-02-15 09:59:59")
        True
        >>> is_same_hour("2024-02-15 09:00:00", "2024-02-15 10:00:00")
        False
        >>> is_same_hour("2024-02-15", "2024-02-15 00:30:00")
        True
    """
    a_val = _coerce_datetime(a, "%Y-%m-%d", "%Y-%m-%d %H:%M:%S")
    b_val = _coerce_datetime(b, "%Y-%m-%d", "%Y-%m-%d %H:%M:%S")
    return (
        a_val.year == b_val.year
        and a_val.month == b_val.month
        and a_val.day == b_val.day
        and a_val.hour == b_val.hour
    )


def is_same_month(a: DateTimeLike, b: DateTimeLike) -> bool:
    """Return True if *a* and *b* fall on the same calendar month.

    Only the year and month are compared; the day and time components are
    ignored, so ``"2024-02-15"`` and ``"2024-02-28"`` are the same month while
    ``"2024-02-15"`` and ``"2024-03-01"`` are not. Both arguments are coerced
    with :func:`_coerce_datetime`, so a string is parsed with
    ``%Y-%m-%d`` or ``%Y-%m-%d %H:%M:%S``.

    Args:
        a: A datetime or a string parseable with ``%Y-%m-%d`` or
            ``%Y-%m-%d %H:%M:%S``.
        b: A datetime or a string parseable with ``%Y-%m-%d`` or
            ``%Y-%m-%d %H:%M:%S``.

    Returns:
        True if both arguments represent the same calendar month, False otherwise.

    Raises:
        TypeError: If either argument is neither a string nor a datetime.
        ValueError: If a string argument cannot be parsed.

    Examples:
        >>> is_same_month("2024-02-15 09:00:00", "2024-02-28 23:59:59")
        True
        >>> is_same_month("2024-02-15", "2024-02-01")
        True
        >>> is_same_month("2024-02-15", "2024-03-01")
        False
        >>> is_same_month("2024-01-15", "2024-02-15")
        False
        >>> is_same_month("2024-02-15", "2025-02-15")
        False
    """
    a_val = _coerce_datetime(a, "%Y-%m-%d", "%Y-%m-%d %H:%M:%S")
    b_val = _coerce_datetime(b, "%Y-%m-%d", "%Y-%m-%d %H:%M:%S")
    return a_val.year == b_val.year and a_val.month == b_val.month


def is_same_quarter(a: DateTimeLike, b: DateTimeLike) -> bool:
    """Return True if *a* and *b* fall in the same calendar quarter.

    Only the year and quarter (three-month period) are compared; the month,
    day, and time components are ignored, so ``"2024-01-15"`` and
    ``"2024-03-31"`` are the same quarter while ``"2024-03-31"`` and
    ``"2024-04-01"`` are not. Both arguments are coerced with
    :func:`_coerce_datetime`, so a string is parsed with ``%Y-%m-%d`` or
    ``%Y-%m-%d %H:%M:%S``.

    Args:
        a: A datetime or a string parseable with ``%Y-%m-%d`` or
            ``%Y-%m-%d %H:%M:%S``.
        b: A datetime or a string parseable with ``%Y-%m-%d`` or
            ``%Y-%m-%d %H:%M:%S``.

    Returns:
        True if both arguments represent the same calendar quarter, False
        otherwise.

    Raises:
        TypeError: If either argument is neither a string nor a datetime.
        ValueError: If a string argument cannot be parsed.

    Examples:
        >>> is_same_quarter("2024-01-15 09:00:00", "2024-03-31 23:59:59")
        True
        >>> is_same_quarter("2024-02-15", "2024-03-01")
        True
        >>> is_same_quarter("2024-03-31", "2024-04-01")
        False
        >>> is_same_quarter("2024-01-15", "2024-07-15")
        False
        >>> is_same_quarter("2024-04-15", "2025-04-15")
        False
    """
    a_val = _coerce_datetime(a, "%Y-%m-%d", "%Y-%m-%d %H:%M:%S")
    b_val = _coerce_datetime(b, "%Y-%m-%d", "%Y-%m-%d %H:%M:%S")
    a_quarter = (a_val.month - 1) // 3
    b_quarter = (b_val.month - 1) // 3
    return a_val.year == b_val.year and a_quarter == b_quarter


def is_same_week(a: DateTimeLike, b: DateTimeLike) -> bool:
    """Return True if *a* and *b* fall in the same ISO calendar week.

    The comparison uses the ISO week date system, so the week runs Monday
    through Sunday and the week number (and ISO year) are compared rather
    than the calendar year alone. This means a late-December date and an
    early-January date can belong to the same week when they straddle a
    year boundary (e.g. ``"2024-12-30"`` and ``"2025-01-05"`` are both in
    ISO week 1 of 2025), while two consecutive days can fall in different
    weeks when one is a Sunday and the next is a Monday (e.g.
    ``"2024-12-29"`` and ``"2024-12-30"`` are not). Both arguments are
    coerced with :func:`_coerce_datetime`, so a string is parsed with
    ``%Y-%m-%d`` or ``%Y-%m-%d %H:%M:%S``.

    Args:
        a: A datetime or a string parseable with ``%Y-%m-%d`` or
            ``%Y-%m-%d %H:%M:%S``.
        b: A datetime or a string parseable with ``%Y-%m-%d`` or
            ``%Y-%m-%d %H:%M:%S``.

    Returns:
        True if both arguments represent the same ISO calendar week, False
        otherwise.

    Raises:
        TypeError: If either argument is neither a string nor a datetime.
        ValueError: If a string argument cannot be parsed.

    Examples:
        >>> is_same_week("2024-02-15 09:00:00", "2024-02-17 23:59:59")
        True
        >>> is_same_week("2024-02-15", "2024-02-19")
        False
        >>> is_same_week("2024-02-15 12:30:00", "2024-02-16")
        True
        >>> is_same_week("2024-12-29", "2024-12-30")
        False
        >>> is_same_week("2024-12-30", "2025-01-05")
        True
    """
    a_val = _coerce_datetime(a, "%Y-%m-%d", "%Y-%m-%d %H:%M:%S")
    b_val = _coerce_datetime(b, "%Y-%m-%d", "%Y-%m-%d %H:%M:%S")
    a_iso = a_val.isocalendar()
    b_iso = b_val.isocalendar()
    return a_iso.year == b_iso.year and a_iso.week == b_iso.week


def is_same_year(a: DateTimeLike, b: DateTimeLike) -> bool:
    """Return True if *a* and *b* fall on the same calendar year.

    Only the year is compared; the month, day, and time components are
    ignored, so ``"2024-01-15"`` and ``"2024-12-31 23:59:59"`` are the same
    year while ``"2024-12-31"`` and ``"2025-01-01"`` are not. Both arguments
    are coerced with :func:`_coerce_datetime`, so a string is parsed with
    ``%Y-%m-%d`` or ``%Y-%m-%d %H:%M:%S``.

    Args:
        a: A datetime or a string parseable with ``%Y-%m-%d`` or
            ``%Y-%m-%d %H:%M:%S``.
        b: A datetime or a string parseable with ``%Y-%m-%d`` or
            ``%Y-%m-%d %H:%M:%S``.

    Returns:
        True if both arguments represent the same calendar year, False otherwise.

    Raises:
        TypeError: If either argument is neither a string nor a datetime.
        ValueError: If a string argument cannot be parsed.

    Examples:
        >>> is_same_year("2024-01-15 09:00:00", "2024-12-31 23:59:59")
        True
        >>> is_same_year("2024-02-15", "2025-02-15")
        False
        >>> is_same_year("2024-02-15 12:30:00", "2024-03-01")
        True
        >>> is_same_year("2024-12-31", "2025-01-01 00:00:00")
        False
    """
    a_val = _coerce_datetime(a, "%Y-%m-%d", "%Y-%m-%d %H:%M:%S")
    b_val = _coerce_datetime(b, "%Y-%m-%d", "%Y-%m-%d %H:%M:%S")
    return a_val.year == b_val.year
