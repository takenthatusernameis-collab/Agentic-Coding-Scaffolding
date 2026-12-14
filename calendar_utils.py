"""Calendar utilities for date and month calculations using stdlib calendar."""

from __future__ import annotations

import calendar
from datetime import date, timedelta
from typing import List

__all__ = [
    "add_months",
    "day_abbr",
    "day_name",
    "days_between",
    "days_in_month",
    "first_day_of_month",
    "is_leap_year",
    "is_weekday",
    "is_weekend",
    "leapdays",
    "month",
    "month_abbr",
    "month_calendar",
    "month_name",
    "quarter",
    "timegm",
    "weekday",
    "weekdays_between",
    "weekdays_in_month",
    "weekend_days_in_month",
    "weeks_between",
    "months_between",
]


def is_leap_year(year: int) -> bool:
    if not isinstance(year, int) or isinstance(year, bool):
        raise TypeError("year must be an int")
    return calendar.isleap(year)


def leapdays(year1: int, year2: int) -> int:
    """Return the number of leap years in the range ``[year1, year2)``.

    This is a validated wrapper around :func:`calendar.leapdays`. Unlike the
    stdlib function, which silently returns a nonsensical (possibly negative)
    result when ``year1 > year2``, this helper rejects an inverted range.

    Args:
        year1: The first year of the range (inclusive).
        year2: The end of the range (exclusive); must be ``>= year1``.

    Returns:
        The count of leap years in ``[year1, year2)``.

    Raises:
        TypeError: If either argument is not an int.
        ValueError: If ``year1`` is greater than ``year2``.

    Examples:
        >>> leapdays(2000, 2024)
        6
        >>> leapdays(2019, 2020)
        0
        >>> leapdays(2020, 2021)
        1
        >>> leapdays(2024, 2024)
        0
    """
    if not isinstance(year1, int) or isinstance(year1, bool):
        raise TypeError("year1 must be an int")
    if not isinstance(year2, int) or isinstance(year2, bool):
        raise TypeError("year2 must be an int")
    if year1 > year2:
        raise ValueError("year1 must be less than or equal to year2")
    return calendar.leapdays(year1, year2)


def month(year: int, month: int, w: int = 0, column_spacing: int = 0) -> str:
    """Return a month's calendar as a multi-line string.

    This is a validated wrapper around :func:`calendar.month`. It renders the
    calendar for the given month and year as a string with a header row and
    one row per week. The optional *w* sets the width of each date column and
    *column_spacing* sets the number of spaces between columns.

    Args:
        year: The year (e.g., 2024).
        month: The month number (1 = January through 12 = December).
        w: The width of each date column (default ``0``).
        column_spacing: The number of spaces between date columns (default ``0``).

    Returns:
        A multi-line string rendering the month's calendar.

    Raises:
        TypeError: If *year* or *month* is not an int.
        ValueError: If *month* is not between 1 and 12.

    Examples:
        >>> print(month(2024, 1))
            January 2024
        Mo Tu We Th Fr Sa Su
         1  2  3  4  5  6  7
         8  9 10 11 12 13 14
        15 16 17 18 19 20 21
        22 23 24 25 26 27 28
        29 30 31
        <BLANKLINE>
        >>> month(2024, 2).startswith("   February 2024")
        True
    """
    if not isinstance(year, int) or isinstance(year, bool):
        raise TypeError("year must be an int")
    if not isinstance(month, int) or isinstance(month, bool):
        raise TypeError("month must be an int")
    if month < 1 or month > 12:
        raise ValueError("month must be between 1 and 12")
    return calendar.month(year, month, w, column_spacing)


def days_in_month(year: int, month: int) -> int:
    if (not isinstance(year, int) or isinstance(year, bool)
            or not isinstance(month, int) or isinstance(month, bool)):
        raise TypeError("year and month must be ints")
    if month < 1 or month > 12:
        raise ValueError("month must be between 1 and 12")
    return calendar.monthrange(year, month)[1]


def first_day_of_month(year: int, month: int) -> int:
    if (not isinstance(year, int) or isinstance(year, bool)
            or not isinstance(month, int) or isinstance(month, bool)):
        raise TypeError("year and month must be ints")
    if month < 1 or month > 12:
        raise ValueError("month must be between 1 and 12")
    return calendar.monthrange(year, month)[0]


def month_name(month: int) -> str:
    if not isinstance(month, int) or isinstance(month, bool):
        raise TypeError("month must be an int")
    if month < 1 or month > 12:
        raise ValueError("month must be between 1 and 12")
    return calendar.month_name[month]


def month_abbr(month: int) -> str:
    """Return the abbreviated name of a month.

    Args:
        month: The month number (1 = January through 12 = December).

    Returns:
        The abbreviated month name, e.g. ``"Jan"`` for ``1``.

    Raises:
        TypeError: If ``month`` is not an int.
        ValueError: If ``month`` is not between 1 and 12.

    Examples:
        >>> month_abbr(1)
        'Jan'
        >>> month_abbr(12)
        'Dec'
    """
    if not isinstance(month, int) or isinstance(month, bool):
        raise TypeError("month must be an int")
    if month < 1 or month > 12:
        raise ValueError("month must be between 1 and 12")
    return calendar.month_abbr[month]


def day_name(weekday: int) -> str:
    if not isinstance(weekday, int) or isinstance(weekday, bool):
        raise TypeError("weekday must be an int")
    if weekday < 0 or weekday > 6:
        raise ValueError("weekday must be between 0 and 6")
    return calendar.day_name[weekday]


def day_abbr(weekday: int) -> str:
    """Return the abbreviated name of a weekday.

    Args:
        weekday: The weekday number (0 = Monday through 6 = Sunday).

    Returns:
        The abbreviated weekday name, e.g. ``"Mon"`` for ``0``.

    Raises:
        TypeError: If ``weekday`` is not an int.
        ValueError: If ``weekday`` is not between 0 and 6.

    Examples:
        >>> day_abbr(0)
        'Mon'
        >>> day_abbr(6)
        'Sun'
    """
    if not isinstance(weekday, int) or isinstance(weekday, bool):
        raise TypeError("weekday must be an int")
    if weekday < 0 or weekday > 6:
        raise ValueError("weekday must be between 0 and 6")
    return calendar.day_abbr[weekday]


def weekday(year: int, month: int, day: int) -> int:
    """Return the day of the week for a given date.

    Args:
        year: The year (e.g., 2024).
        month: The month number (1 = January through 12 = December).
        day: The day of the month (1-31).

    Returns:
        An integer where 0 = Monday, ..., 6 = Sunday.

    Raises:
        TypeError: If any argument is not an int.
        ValueError: If the date is invalid (e.g., month out of range,
            or day out of range for the given month/year).

    Examples:
        >>> weekday(2024, 1, 1)  # Monday
        0
        >>> weekday(2024, 12, 25)  # Wednesday
        2
        >>> weekday(2023, 1, 1)  # Sunday
        6
    """
    if not isinstance(year, int) or isinstance(year, bool):
        raise TypeError("year must be an int")
    if not isinstance(month, int) or isinstance(month, bool):
        raise TypeError("month must be an int")
    if not isinstance(day, int) or isinstance(day, bool):
        raise TypeError("day must be an int")
    if month < 1 or month > 12:
        raise ValueError("month must be between 1 and 12")
    if day < 1 or day > days_in_month(year, month):
        raise ValueError("day out of range for month")
    return int(calendar.weekday(year, month, day))



def month_calendar(year: int, month: int) -> List[List[int]]:
    if (not isinstance(year, int) or isinstance(year, bool)
            or not isinstance(month, int) or isinstance(month, bool)):
        raise TypeError("year and month must be ints")
    if month < 1 or month > 12:
        raise ValueError("month must be between 1 and 12")
    return calendar.monthcalendar(year, month)


def weekdays_in_month(year: int, month: int) -> int:
    if (not isinstance(year, int) or isinstance(year, bool)
            or not isinstance(month, int) or isinstance(month, bool)):
        raise TypeError("year and month must be ints")
    if month < 1 or month > 12:
        raise ValueError("month must be between 1 and 12")
    cal = calendar.monthcalendar(year, month)
    count = 0
    for week in cal:
        for day in week[:5]:
            if day != 0:
                count += 1
    return count


def weekend_days_in_month(year: int, month: int) -> int:
    if (not isinstance(year, int) or isinstance(year, bool)
            or not isinstance(month, int) or isinstance(month, bool)):
        raise TypeError("year and month must be ints")
    if month < 1 or month > 12:
        raise ValueError("month must be between 1 and 12")
    cal = calendar.monthcalendar(year, month)
    count = 0
    for week in cal:
        for day in week[5:]:
            if day != 0:
                count += 1
    return count


def is_weekend(d) -> bool:
    if not hasattr(d, "weekday"):
        raise TypeError("d must be a date or datetime")
    return bool(d.weekday() >= 5)


def is_weekday(d) -> bool:
    """Return ``True`` when *d* falls on a weekday (Monday through Friday).

    This is the complement of :func:`is_weekend`: it returns ``True`` exactly
    when :func:`is_weekend` returns ``False``.

    Args:
        d: A :class:`~datetime.date` or :class:`~datetime.datetime`.

    Returns:
        ``True`` when the weekday is Monday (0) through Friday (4), ``False``
        for Saturday (5) and Sunday (6).

    Raises:
        TypeError: If *d* is not a date or datetime.

    Examples:
        >>> is_weekday(date(2024, 1, 1))
        True
        >>> is_weekday(date(2024, 1, 6))
        False
    """
    if not hasattr(d, "weekday"):
        raise TypeError("d must be a date or datetime")
    return bool(d.weekday() < 5)


def add_months(d, months: int):
    if not hasattr(d, "year") or not hasattr(d, "month") or not hasattr(d, "day"):
        raise TypeError("d must be a date or datetime")
    if not isinstance(months, int) or isinstance(months, bool):
        raise TypeError("months must be an int")
    year = d.year + (d.month - 1 + months) // 12
    month = (d.month - 1 + months) % 12 + 1
    day = min(d.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)


def days_between(date1, date2) -> int:
    """Return the number of days from *date1* to *date2*.

    Args:
        date1: The start date (a :class:`~datetime.date` or :class:`~datetime.datetime`).
        date2: The end date (a :class:`~datetime.date` or :class:`~datetime.datetime`).

    Returns:
        The number of days between the two dates, positive when *date2* is after
        *date1*, negative when *date2* is before *date1*, and zero when they are
        the same day. Time components are ignored.

    Raises:
        TypeError: If either argument is not a date or datetime.

    Examples:
        >>> days_between(date(2024, 1, 1), date(2024, 1, 10))
        9
        >>> days_between(date(2024, 12, 31), date(2024, 1, 1))
        -365
        >>> days_between(date(2024, 3, 1), date(2024, 3, 1))
        0
    """
    for value, name in ((date1, "date1"), (date2, "date2")):
        if not (hasattr(value, "year") and hasattr(value, "month") and hasattr(value, "day")):
            raise TypeError(f"{name} must be a date or datetime")
    start = date(date1.year, date1.month, date1.day)
    end = date(date2.year, date2.month, date2.day)
    return (end - start).days


def weekdays_between(date1, date2) -> int:
    """Return the number of weekdays (Monday through Friday) in ``[date1, date2)``.

    Counts every weekday from *date1* (inclusive) up to *date2* (exclusive),
    ignoring Saturdays and Sundays. When *date2* is before *date1* the result is
    the negation of the count for the reversed range, so the sign matches
    :func:`days_between`. Time components are ignored.

    Args:
        date1: The start date (a :class:`~datetime.date` or :class:`~datetime.datetime`).
        date2: The end date (a :class:`~datetime.date` or :class:`~datetime.datetime`).

    Returns:
        The number of weekdays in ``[date1, date2)``, positive when *date2* is
        after *date1* and negative when it is before.

    Raises:
        TypeError: If either argument is not a date or datetime.

    Examples:
        >>> weekdays_between(date(2024, 1, 1), date(2024, 1, 8))
        5
        >>> weekdays_between(date(2024, 1, 6), date(2024, 1, 8))
        0
        >>> weekdays_between(date(2024, 1, 8), date(2024, 1, 1))
        -5
    """
    for value, name in ((date1, "date1"), (date2, "date2")):
        if not (hasattr(value, "year") and hasattr(value, "month") and hasattr(value, "day")):
            raise TypeError(f"{name} must be a date or datetime")
    start = date(date1.year, date1.month, date1.day)
    end = date(date2.year, date2.month, date2.day)
    if end < start:
        return -weekdays_between(end, start)
    count = 0
    current = start
    while current < end:
        if current.weekday() < 5:
            count += 1
        current += timedelta(days=1)
    return count


def weeks_between(date1, date2) -> int:
    """Return the number of complete weeks in ``[date1, date2)``.

    Counts every full seven-day span from *date1* (inclusive) up to *date2*
    (exclusive), ignoring any partial week at the end. When *date2* is before
    *date1* the result is the negation of the count for the reversed range, so
    the sign matches :func:`days_between`. Time components are ignored.

    Args:
        date1: The start date (a :class:`~datetime.date` or :class:`~datetime.datetime`).
        date2: The end date (a :class:`~datetime.date` or :class:`~datetime.datetime`).

    Returns:
        The number of complete weeks in ``[date1, date2)``, positive when
        *date2* is after *date1* and negative when it is before.

    Raises:
        TypeError: If either argument is not a date or datetime.

    Examples:
        >>> weeks_between(date(2024, 1, 1), date(2024, 1, 8))
        1
        >>> weeks_between(date(2024, 1, 8), date(2024, 1, 1))
        -1
        >>> weeks_between(date(2024, 1, 1), date(2024, 1, 1))
        0
        >>> weeks_between(date(2024, 1, 1), date(2024, 1, 15))
        2
    """
    for value, name in ((date1, "date1"), (date2, "date2")):
        if not (hasattr(value, "year") and hasattr(value, "month") and hasattr(value, "day")):
            raise TypeError(f"{name} must be a date or datetime")
    start = date(date1.year, date1.month, date1.day)
    end = date(date2.year, date2.month, date2.day)
    if end < start:
        return -weeks_between(end, start)
    return (end - start).days // 7


def months_between(date1, date2) -> int:
    """Return the number of complete months in ``[date1, date2)``.

    Counts every full calendar month from *date1* (inclusive) up to *date2*
    (exclusive), advancing one month at a time. A month is complete when the
    same day of the following month still falls before *date2*. When *date2*
    is before *date1* the result is the negation of the count for the reversed
    range, so the sign matches :func:`days_between`. Time components are
    ignored.

    Args:
        date1: The start date (a :class:`~datetime.date` or :class:`~datetime.datetime`).
        date2: The end date (a :class:`~datetime.date` or :class:`~datetime.datetime`).

    Returns:
        The number of complete months in ``[date1, date2)``, positive when
        *date2* is after *date1* and negative when it is before.

    Raises:
        TypeError: If either argument is not a date or datetime.

    Examples:
        >>> months_between(date(2024, 1, 1), date(2024, 2, 1))
        1
        >>> months_between(date(2024, 1, 1), date(2024, 3, 1))
        2
        >>> months_between(date(2024, 3, 1), date(2024, 1, 1))
        -2
        >>> months_between(date(2024, 1, 1), date(2024, 1, 1))
        0
        >>> months_between(date(2024, 1, 31), date(2024, 3, 1))
        1
    """
    for value, name in ((date1, "date1"), (date2, "date2")):
        if not (hasattr(value, "year") and hasattr(value, "month") and hasattr(value, "day")):
            raise TypeError(f"{name} must be a date or datetime")
    start = date(date1.year, date1.month, date1.day)
    end = date(date2.year, date2.month, date2.day)
    if end < start:
        return -months_between(end, start)
    count = 0
    current = start
    while True:
        next_month = add_months(current, 1)
        if next_month > end:
            break
        current = next_month
        count += 1
    return count


def quarter(month: int) -> int:
    """Return the calendar quarter (1-4) for a given month.

    Args:
        month: Month number (1-12).

    Returns:
        The quarter number in which the month falls.

    Raises:
        TypeError: If month is not an int.
        ValueError: If month is out of range.

    Examples:
        >>> quarter(1)
        1
        >>> quarter(4)
        2
        >>> quarter(9)
        3
        >>> quarter(12)
        4
    """
    if isinstance(month, bool) or not isinstance(month, int):
        raise TypeError("month must be an int")
    if month < 1 or month > 12:
        raise ValueError("month must be between 1 and 12")
    return (month - 1) // 3 + 1


def timegm(time_tuple: tuple[int, ...]) -> int:
    """Return the POSIX timestamp for *time_tuple* (in UTC).

    This is a validated wrapper around :func:`calendar.timegm`, the inverse of
    :func:`time.gmtime`: it takes a time tuple such as
    ``(year, month, day, hour, minute, second)`` and returns the corresponding
    Unix timestamp.

    Args:
        time_tuple: A time tuple with at least six elements
            ``(year, month, day, hour, minute, second)``. All elements must be
            integers.

    Returns:
        The POSIX timestamp as an integer.

    Raises:
        TypeError: If *time_tuple* is not a tuple or list, has fewer than six
            elements, or any element is not an integer.

    Examples:
        >>> timegm((1970, 1, 1, 0, 0, 0))
        0
        >>> import time
        >>> now = time.gmtime()
        >>> ts = timegm(now)
        >>> isinstance(ts, int)
        True
        >>> time.gmtime(ts)[:6] == now[:6]
        True
    """
    if not isinstance(time_tuple, (tuple, list)):
        raise TypeError("time_tuple must be a tuple or list")
    if len(time_tuple) < 6:
        raise TypeError("time_tuple must have at least six elements")
    for i, value in enumerate(time_tuple[:6]):
        if not isinstance(value, int) or isinstance(value, bool):
            raise TypeError(f"time_tuple element {i} must be an integer")
    return calendar.timegm(time_tuple)
