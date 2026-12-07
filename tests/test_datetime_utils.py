"""Tests for datetime_utils module."""

import unittest
from datetime import datetime

from datetime_utils import (
    add_days,
    add_hours,
    add_minutes,
    add_months,
    add_seconds,
    add_weeks,
    add_years,
    days_between,
    end_of_day,
    end_of_month,
    end_of_year,
    format_date,
    format_datetime,
    get_weekday_name,
    is_leap_year,
    is_same_day,
    is_same_hour,
    is_same_month,
    is_same_quarter,
    is_same_week,
    is_same_year,
    parse_date,
    parse_datetime,
    start_of_day,
    start_of_month,
    start_of_year,
)


class TestParseDatetime(unittest.TestCase):
    def test_parse_default_format(self) -> None:
        result = parse_datetime("2024-03-15 10:30:00")
        self.assertEqual(result, datetime(2024, 3, 15, 10, 30, 0))

    def test_parse_custom_format(self) -> None:
        result = parse_datetime("15/03/2024", "%d/%m/%Y")
        self.assertEqual(result, datetime(2024, 3, 15))

    def test_parse_invalid_string_raises(self) -> None:
        with self.assertRaises(ValueError):
            parse_datetime("not-a-date")

    def test_parse_rejects_non_string(self) -> None:
        with self.assertRaises(TypeError):
            parse_datetime(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            parse_datetime(None)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            parse_datetime(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            parse_datetime(datetime(2024, 1, 1))  # type: ignore[arg-type]


class TestFormatDatetime(unittest.TestCase):
    def test_format_default(self) -> None:
        dt = datetime(2024, 3, 15, 10, 30, 0)
        self.assertEqual(format_datetime(dt), "2024-03-15 10:30:00")

    def test_format_custom(self) -> None:
        dt = datetime(2024, 3, 15, 10, 30, 0)
        self.assertEqual(format_datetime(dt, "%Y-%m-%d"), "2024-03-15")

    def test_format_iso(self) -> None:
        dt = datetime(2024, 3, 15, 10, 30, 0)
        self.assertEqual(format_datetime(dt, "%Y%m%dT%H%M%S"), "20240315T103000")

    def test_format_rejects_non_datetime(self) -> None:
        with self.assertRaises(TypeError):
            format_datetime("2024-01-01")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            format_datetime(None)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            format_datetime(123)  # type: ignore[arg-type]


class TestParseDate(unittest.TestCase):
    def test_parse_default_format(self) -> None:
        result = parse_date("2024-03-15")
        self.assertEqual(result, datetime(2024, 3, 15))

    def test_parse_custom_format(self) -> None:
        result = parse_date("15/03/2024", "%d/%m/%Y")
        self.assertEqual(result, datetime(2024, 3, 15))

    def test_parse_invalid_string_raises(self) -> None:
        with self.assertRaises(ValueError):
            parse_date("not-a-date")

    def test_parse_rejects_non_string(self) -> None:
        with self.assertRaises(TypeError):
            parse_date(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            parse_date(None)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            parse_date(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            parse_date(datetime(2024, 1, 1))  # type: ignore[arg-type]


class TestFormatDate(unittest.TestCase):
    def test_format_default(self) -> None:
        dt = datetime(2024, 3, 15, 10, 30, 0)
        self.assertEqual(format_date(dt), "2024-03-15")

    def test_format_custom(self) -> None:
        dt = datetime(2024, 3, 15, 10, 30, 0)
        self.assertEqual(format_date(dt, "%d/%m/%Y"), "15/03/2024")

    def test_format_compact(self) -> None:
        dt = datetime(2024, 3, 15, 10, 30, 0)
        self.assertEqual(format_date(dt, "%Y%m%d"), "20240315")

    def test_format_rejects_non_datetime(self) -> None:
        with self.assertRaises(TypeError):
            format_date("2024-01-01")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            format_date(None)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            format_date(123)  # type: ignore[arg-type]


class TestDaysBetween(unittest.TestCase):
    def test_days_between_basic(self) -> None:
        self.assertEqual(days_between("2024-01-01", "2024-01-10"), 9)

    def test_days_between_negative(self) -> None:
        self.assertEqual(days_between("2024-01-10", "2024-01-01"), 9)

    def test_days_between_same_day(self) -> None:
        self.assertEqual(days_between("2024-01-01", "2024-01-01"), 0)

    def test_days_between_different_months(self) -> None:
        self.assertEqual(days_between("2024-02-01", "2024-03-01"), 29)

    def test_days_between_with_datetime_objects(self) -> None:
        d1 = datetime(2024, 1, 1)
        d2 = datetime(2024, 1, 10)
        self.assertEqual(days_between(d1, d2), 9)

    def test_days_between_invalid_string_raises(self) -> None:
        with self.assertRaises(ValueError):
            days_between("not-a-date", "2024-01-01")

    def test_days_between_rejects_non_datetime_like(self) -> None:
        with self.assertRaises(TypeError):
            days_between(123, "2024-01-01")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            days_between("2024-01-01", None)  # type: ignore[arg-type]


class TestIsLeapYear(unittest.TestCase):
    def test_leap_year_divisible_by_4(self) -> None:
        self.assertTrue(is_leap_year(2024))
        self.assertTrue(is_leap_year(2020))

    def test_leap_year_divisible_by_100_not_400(self) -> None:
        self.assertFalse(is_leap_year(1900))
        self.assertFalse(is_leap_year(2100))

    def test_leap_year_divisible_by_400(self) -> None:
        self.assertTrue(is_leap_year(2000))
        self.assertTrue(is_leap_year(2400))

    def test_non_leap_year(self) -> None:
        self.assertFalse(is_leap_year(2023))
        self.assertFalse(is_leap_year(2025))

    def test_invalid_year_raises(self) -> None:
        with self.assertRaises(ValueError):
            is_leap_year(0)
        with self.assertRaises(ValueError):
            is_leap_year(-1)

    def test_is_leap_year_rejects_bool(self) -> None:
        with self.assertRaises(TypeError):
            is_leap_year(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_leap_year(False)  # type: ignore[arg-type]

    def test_is_leap_year_rejects_float(self) -> None:
        with self.assertRaises(TypeError):
            is_leap_year(2024.0)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_leap_year(2024.5)  # type: ignore[arg-type]

    def test_is_leap_year_rejects_string(self) -> None:
        with self.assertRaises(TypeError):
            is_leap_year("2024")  # type: ignore[arg-type]

    def test_is_leap_year_rejects_none(self) -> None:
        with self.assertRaises(TypeError):
            is_leap_year(None)  # type: ignore[arg-type]


class TestAddDays(unittest.TestCase):
    def test_add_positive_days(self) -> None:
        result = add_days("2024-01-01", 10)
        self.assertEqual(result, datetime(2024, 1, 11))

    def test_add_negative_days(self) -> None:
        result = add_days("2024-01-10", -5)
        self.assertEqual(result, datetime(2024, 1, 5))

    def test_add_zero_days(self) -> None:
        result = add_days("2024-01-01", 0)
        self.assertEqual(result, datetime(2024, 1, 1))

    def test_add_with_datetime_object(self) -> None:
        dt = datetime(2024, 1, 1, 12, 0, 0)
        result = add_days(dt, 15)
        self.assertEqual(result, datetime(2024, 1, 16, 12, 0, 0))

    def test_add_crosses_month_boundary(self) -> None:
        result = add_days("2024-01-25", 10)
        self.assertEqual(result, datetime(2024, 2, 4))

    def test_add_crosses_year_boundary(self) -> None:
        result = add_days("2024-12-25", 10)
        self.assertEqual(result, datetime(2025, 1, 4))

    def test_add_invalid_string_raises(self) -> None:
        with self.assertRaises(ValueError):
            add_days("not-a-date", 5)

    def test_add_rejects_non_int_days(self) -> None:
        with self.assertRaises(TypeError):
            add_days("2024-01-01", 1.5)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            add_days("2024-01-01", True)
        with self.assertRaises(TypeError):
            add_days("2024-01-01", "1")  # type: ignore[arg-type]


class TestAddWeeks(unittest.TestCase):
    def test_add_positive_weeks(self) -> None:
        result = add_weeks("2024-01-01", 1)
        self.assertEqual(result, datetime(2024, 1, 8))

    def test_add_negative_weeks(self) -> None:
        result = add_weeks("2024-01-08", -1)
        self.assertEqual(result, datetime(2024, 1, 1))

    def test_add_zero_weeks(self) -> None:
        result = add_weeks("2024-01-01", 0)
        self.assertEqual(result, datetime(2024, 1, 1))

    def test_add_with_datetime_object(self) -> None:
        dt = datetime(2024, 1, 1, 12, 0, 0)
        result = add_weeks(dt, 2)
        self.assertEqual(result, datetime(2024, 1, 15, 12, 0, 0))

    def test_add_crosses_month_boundary(self) -> None:
        result = add_weeks("2024-01-25", 1)
        self.assertEqual(result, datetime(2024, 2, 1))

    def test_add_crosses_year_boundary(self) -> None:
        result = add_weeks("2024-12-25", 2)
        self.assertEqual(result, datetime(2025, 1, 8))

    def test_add_invalid_string_raises(self) -> None:
        with self.assertRaises(ValueError):
            add_weeks("not-a-date", 1)

    def test_add_rejects_non_int_weeks(self) -> None:
        with self.assertRaises(TypeError):
            add_weeks("2024-01-01", 1.5)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            add_weeks("2024-01-01", True)
        with self.assertRaises(TypeError):
            add_weeks("2024-01-01", "1")  # type: ignore[arg-type]


class TestAddHours(unittest.TestCase):
    def test_add_positive_hours(self) -> None:
        result = add_hours("2024-01-01", 1)
        self.assertEqual(result, datetime(2024, 1, 1, 1))

    def test_add_negative_hours(self) -> None:
        result = add_hours("2024-01-01", -1)
        self.assertEqual(result, datetime(2023, 12, 31, 23))

    def test_add_zero_hours(self) -> None:
        result = add_hours("2024-01-01", 0)
        self.assertEqual(result, datetime(2024, 1, 1))

    def test_add_with_datetime_object(self) -> None:
        dt = datetime(2024, 1, 1, 12, 0, 0)
        result = add_hours(dt, 3)
        self.assertEqual(result, datetime(2024, 1, 1, 15, 0, 0))

    def test_add_crosses_day_boundary(self) -> None:
        result = add_hours("2024-01-01", 25)
        self.assertEqual(result, datetime(2024, 1, 2, 1))

    def test_add_invalid_string_raises(self) -> None:
        with self.assertRaises(ValueError):
            add_hours("not-a-date", 1)

    def test_add_rejects_non_int_hours(self) -> None:
        with self.assertRaises(TypeError):
            add_hours("2024-01-01", 1.5)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            add_hours("2024-01-01", True)
        with self.assertRaises(TypeError):
            add_hours("2024-01-01", "1")  # type: ignore[arg-type]


class TestAddMinutes(unittest.TestCase):
    def test_add_positive_minutes(self) -> None:
        result = add_minutes("2024-01-01", 1)
        self.assertEqual(result, datetime(2024, 1, 1, 0, 1))

    def test_add_negative_minutes(self) -> None:
        result = add_minutes("2024-01-01", -1)
        self.assertEqual(result, datetime(2023, 12, 31, 23, 59))

    def test_add_zero_minutes(self) -> None:
        result = add_minutes("2024-01-01", 0)
        self.assertEqual(result, datetime(2024, 1, 1))

    def test_add_with_datetime_object(self) -> None:
        dt = datetime(2024, 1, 1, 12, 0, 0)
        result = add_minutes(dt, 30)
        self.assertEqual(result, datetime(2024, 1, 1, 12, 30))

    def test_add_crosses_hour_boundary(self) -> None:
        result = add_minutes("2024-01-01", 61)
        self.assertEqual(result, datetime(2024, 1, 1, 1, 1))

    def test_add_invalid_string_raises(self) -> None:
        with self.assertRaises(ValueError):
            add_minutes("not-a-date", 1)

    def test_add_rejects_non_int_minutes(self) -> None:
        with self.assertRaises(TypeError):
            add_minutes("2024-01-01", 1.5)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            add_minutes("2024-01-01", True)
        with self.assertRaises(TypeError):
            add_minutes("2024-01-01", "1")  # type: ignore[arg-type]


class TestAddSeconds(unittest.TestCase):
    def test_add_positive_seconds(self) -> None:
        result = add_seconds("2024-01-01", 1)
        self.assertEqual(result, datetime(2024, 1, 1, 0, 0, 1))

    def test_add_negative_seconds(self) -> None:
        result = add_seconds("2024-01-01", -1)
        self.assertEqual(result, datetime(2023, 12, 31, 23, 59, 59))

    def test_add_zero_seconds(self) -> None:
        result = add_seconds("2024-01-01", 0)
        self.assertEqual(result, datetime(2024, 1, 1))

    def test_add_with_datetime_object(self) -> None:
        dt = datetime(2024, 1, 1, 12, 0, 0)
        result = add_seconds(dt, 30)
        self.assertEqual(result, datetime(2024, 1, 1, 12, 0, 30))

    def test_add_crosses_day_boundary(self) -> None:
        result = add_seconds("2024-01-01 23:59:30", 60)
        self.assertEqual(result, datetime(2024, 1, 2, 0, 0, 30))

    def test_add_invalid_string_raises(self) -> None:
        with self.assertRaises(ValueError):
            add_seconds("not-a-date", 1)

    def test_add_rejects_non_int_seconds(self) -> None:
        with self.assertRaises(TypeError):
            add_seconds("2024-01-01", 1.5)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            add_seconds("2024-01-01", True)
        with self.assertRaises(TypeError):
            add_seconds("2024-01-01", "1")  # type: ignore[arg-type]


class TestStartOfMonth(unittest.TestCase):
    def test_start_of_month_mid_month(self) -> None:
        result = start_of_month("2024-02-15")
        self.assertEqual(result, datetime(2024, 2, 1))

    def test_start_of_month_with_time(self) -> None:
        result = start_of_month("2024-01-01 12:30:00")
        self.assertEqual(result, datetime(2024, 1, 1))

    def test_start_of_month_first_day(self) -> None:
        result = start_of_month("2024-03-01")
        self.assertEqual(result, datetime(2024, 3, 1))

    def test_start_of_month_with_datetime_object(self) -> None:
        dt = datetime(2024, 12, 31, 23, 59, 59)
        result = start_of_month(dt)
        self.assertEqual(result, datetime(2024, 12, 1))

    def test_start_of_month_invalid_string_raises(self) -> None:
        with self.assertRaises(ValueError):
            start_of_month("not-a-date")

    def test_start_of_month_rejects_non_datetime_like(self) -> None:
        with self.assertRaises(TypeError):
            start_of_month(12345)  # type: ignore[arg-type]


class TestEndOfMonth(unittest.TestCase):
    def test_end_of_month_mid_month(self) -> None:
        result = end_of_month("2024-02-15")
        self.assertEqual(result, datetime(2024, 2, 29, 23, 59, 59, 999999))

    def test_end_of_month_non_leap_february(self) -> None:
        result = end_of_month("2023-02-10")
        self.assertEqual(result, datetime(2023, 2, 28, 23, 59, 59, 999999))

    def test_end_of_month_with_time(self) -> None:
        result = end_of_month("2024-01-01 12:30:00")
        self.assertEqual(result, datetime(2024, 1, 31, 23, 59, 59, 999999))

    def test_end_of_month_december(self) -> None:
        result = end_of_month("2024-12-25")
        self.assertEqual(result, datetime(2024, 12, 31, 23, 59, 59, 999999))

    def test_end_of_month_with_datetime_object(self) -> None:
        dt = datetime(2024, 6, 15, 8, 0, 0)
        result = end_of_month(dt)
        self.assertEqual(result, datetime(2024, 6, 30, 23, 59, 59, 999999))

    def test_end_of_month_is_after_start_of_month(self) -> None:
        start = start_of_month("2024-03-10")
        end = end_of_month("2024-03-10")
        self.assertGreater(end, start)

    def test_end_of_month_invalid_string_raises(self) -> None:
        with self.assertRaises(ValueError):
            end_of_month("not-a-date")

    def test_end_of_month_rejects_non_datetime_like(self) -> None:
        with self.assertRaises(TypeError):
            end_of_month(12345)  # type: ignore[arg-type]


class TestStartOfDay(unittest.TestCase):
    def test_start_of_day_mid_day(self) -> None:
        result = start_of_day("2024-02-15 12:30:00")
        self.assertEqual(result, datetime(2024, 2, 15))

    def test_start_of_day_first_moment(self) -> None:
        result = start_of_day("2024-01-01")
        self.assertEqual(result, datetime(2024, 1, 1, 0, 0, 0, 0))

    def test_start_of_day_with_datetime_object(self) -> None:
        dt = datetime(2024, 12, 31, 23, 59, 59)
        result = start_of_day(dt)
        self.assertEqual(result, datetime(2024, 12, 31))

    def test_start_of_day_invalid_string_raises(self) -> None:
        with self.assertRaises(ValueError):
            start_of_day("not-a-date")

    def test_start_of_day_rejects_non_datetime_like(self) -> None:
        with self.assertRaises(TypeError):
            start_of_day(12345)  # type: ignore[arg-type]


class TestEndOfDay(unittest.TestCase):
    def test_end_of_day_mid_day(self) -> None:
        result = end_of_day("2024-02-15 12:30:00")
        self.assertEqual(result, datetime(2024, 2, 15, 23, 59, 59, 999999))

    def test_end_of_day_last_moment(self) -> None:
        result = end_of_day("2024-01-01")
        self.assertEqual(result, datetime(2024, 1, 1, 23, 59, 59, 999999))

    def test_end_of_day_with_datetime_object(self) -> None:
        dt = datetime(2024, 6, 15, 8, 0, 0)
        result = end_of_day(dt)
        self.assertEqual(result, datetime(2024, 6, 15, 23, 59, 59, 999999))

    def test_end_of_day_invalid_string_raises(self) -> None:
        with self.assertRaises(ValueError):
            end_of_day("not-a-date")

    def test_end_of_day_rejects_non_datetime_like(self) -> None:
        with self.assertRaises(TypeError):
            end_of_day(12345)  # type: ignore[arg-type]

    def test_end_of_day_is_after_start_of_day(self) -> None:
        start = start_of_day("2024-03-10 09:00:00")
        end = end_of_day("2024-03-10 09:00:00")
        self.assertGreater(end, start)


class TestStartOfYear(unittest.TestCase):
    def test_start_of_year_mid_year(self) -> None:
        result = start_of_year("2024-06-15")
        self.assertEqual(result, datetime(2024, 1, 1))

    def test_start_of_year_with_time(self) -> None:
        result = start_of_year("2024-12-31 23:59:59")
        self.assertEqual(result, datetime(2024, 1, 1))

    def test_start_of_year_january_first(self) -> None:
        result = start_of_year("2024-01-01")
        self.assertEqual(result, datetime(2024, 1, 1))

    def test_start_of_year_with_datetime_object(self) -> None:
        dt = datetime(2024, 7, 4, 12, 0, 0)
        result = start_of_year(dt)
        self.assertEqual(result, datetime(2024, 1, 1))

    def test_start_of_year_invalid_string_raises(self) -> None:
        with self.assertRaises(ValueError):
            start_of_year("not-a-date")

    def test_start_of_year_rejects_non_datetime_like(self) -> None:
        with self.assertRaises(TypeError):
            start_of_year(12345)  # type: ignore[arg-type]


class TestEndOfYear(unittest.TestCase):
    def test_end_of_year_mid_year(self) -> None:
        result = end_of_year("2024-06-15")
        self.assertEqual(result, datetime(2024, 12, 31, 23, 59, 59, 999999))

    def test_end_of_year_leap_year(self) -> None:
        result = end_of_year("2024-02-29")
        self.assertEqual(result, datetime(2024, 12, 31, 23, 59, 59, 999999))

    def test_end_of_year_with_time(self) -> None:
        result = end_of_year("2024-01-01 12:30:00")
        self.assertEqual(result, datetime(2024, 12, 31, 23, 59, 59, 999999))

    def test_end_of_year_with_datetime_object(self) -> None:
        dt = datetime(2024, 6, 15, 8, 0, 0)
        result = end_of_year(dt)
        self.assertEqual(result, datetime(2024, 12, 31, 23, 59, 59, 999999))

    def test_end_of_year_is_after_start_of_year(self) -> None:
        start = start_of_year("2024-03-10")
        end = end_of_year("2024-03-10")
        self.assertGreater(end, start)

    def test_end_of_year_invalid_string_raises(self) -> None:
        with self.assertRaises(ValueError):
            end_of_year("not-a-date")

    def test_end_of_year_rejects_non_datetime_like(self) -> None:
        with self.assertRaises(TypeError):
            end_of_year(12345)  # type: ignore[arg-type]


class TestIsSameDay(unittest.TestCase):
    def test_same_day_different_times(self) -> None:
        self.assertTrue(is_same_day("2024-02-15 09:00:00", "2024-02-15 23:59:59"))

    def test_same_day_date_only_and_datetime(self) -> None:
        self.assertTrue(is_same_day("2024-02-15", "2024-02-15 00:00:00"))

    def test_same_day_with_datetime_objects(self) -> None:
        self.assertTrue(
            is_same_day(datetime(2024, 2, 15, 12, 30), datetime(2024, 2, 15, 8, 0))
        )

    def test_different_days(self) -> None:
        self.assertFalse(is_same_day("2024-02-15", "2024-02-16 00:00:00"))

    def test_different_days_across_month_boundary(self) -> None:
        self.assertFalse(is_same_day("2024-01-31", "2024-02-01"))

    def test_invalid_string_raises(self) -> None:
        with self.assertRaises(ValueError):
            is_same_day("not-a-date", "2024-02-15")

    def test_rejects_non_datetime_like(self) -> None:
        with self.assertRaises(TypeError):
            is_same_day(12345, "2024-02-15")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_same_day("2024-02-15", None)  # type: ignore[arg-type]


class TestIsSameHour(unittest.TestCase):
    def test_same_hour(self) -> None:
        self.assertTrue(is_same_hour("2024-02-15 09:30:00", "2024-02-15 09:59:59"))

    def test_different_hour(self) -> None:
        self.assertFalse(is_same_hour("2024-02-15 09:59:59", "2024-02-15 10:00:00"))


class TestIsSameMonth(unittest.TestCase):
    def test_same_month_different_days(self) -> None:
        self.assertTrue(is_same_month("2024-02-15 09:00:00", "2024-02-28 23:59:59"))

    def test_same_month_date_only_and_datetime(self) -> None:
        self.assertTrue(is_same_month("2024-02-15", "2024-02-01 00:00:00"))

    def test_same_month_with_datetime_objects(self) -> None:
        self.assertTrue(
            is_same_month(datetime(2024, 2, 15, 12, 30), datetime(2024, 2, 28, 8, 0))
        )

    def test_different_months(self) -> None:
        self.assertFalse(is_same_month("2024-02-15", "2024-03-01"))

    def test_different_months_across_year_boundary(self) -> None:
        self.assertFalse(is_same_month("2024-12-31", "2025-01-01"))

    def test_different_months_same_day_different_year(self) -> None:
        self.assertFalse(is_same_month("2024-02-15", "2025-02-15"))

    def test_invalid_string_raises(self) -> None:
        with self.assertRaises(ValueError):
            is_same_month("not-a-date", "2024-02-15")

    def test_rejects_non_datetime_like(self) -> None:
        with self.assertRaises(TypeError):
            is_same_month(12345, "2024-02-15")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_same_month("2024-02-15", None)  # type: ignore[arg-type]


class TestIsSameQuarter(unittest.TestCase):
    def test_same_quarter_different_months(self) -> None:
        self.assertTrue(is_same_quarter("2024-01-15 09:00:00", "2024-03-31 23:59:59"))

    def test_same_quarter_date_only_and_datetime(self) -> None:
        self.assertTrue(is_same_quarter("2024-02-15", "2024-03-01 00:00:00"))

    def test_same_quarter_with_datetime_objects(self) -> None:
        self.assertTrue(
            is_same_quarter(datetime(2024, 4, 1, 12, 30), datetime(2024, 6, 30, 8, 0))
        )

    def test_different_quarters(self) -> None:
        self.assertFalse(is_same_quarter("2024-03-31", "2024-04-01"))

    def test_different_quarters_across_year_boundary(self) -> None:
        self.assertFalse(is_same_quarter("2024-12-31", "2025-01-01"))

    def test_different_quarters_same_day_different_year(self) -> None:
        self.assertFalse(is_same_quarter("2024-01-15", "2025-01-15"))

    def test_invalid_string_raises(self) -> None:
        with self.assertRaises(ValueError):
            is_same_quarter("not-a-date", "2024-01-15")

    def test_rejects_non_datetime_like(self) -> None:
        with self.assertRaises(TypeError):
            is_same_quarter(12345, "2024-01-15")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_same_quarter("2024-01-15", None)  # type: ignore[arg-type]


class TestIsSameYear(unittest.TestCase):
    def test_same_year_different_months(self) -> None:
        self.assertTrue(is_same_year("2024-01-15 09:00:00", "2024-12-31 23:59:59"))

    def test_same_year_date_only_and_datetime(self) -> None:
        self.assertTrue(is_same_year("2024-02-15", "2024-03-01 00:00:00"))

    def test_same_year_with_datetime_objects(self) -> None:
        self.assertTrue(
            is_same_year(datetime(2024, 2, 15, 12, 30), datetime(2024, 12, 31, 8, 0))
        )

    def test_different_years(self) -> None:
        self.assertFalse(is_same_year("2024-12-31", "2025-01-01"))

    def test_different_years_across_year_boundary(self) -> None:
        self.assertFalse(is_same_year("2024-12-31 23:59:59", "2025-01-01 00:00:00"))

    def test_different_years_same_month_day(self) -> None:
        self.assertFalse(is_same_year("2024-02-15", "2025-02-15"))

    def test_invalid_string_raises(self) -> None:
        with self.assertRaises(ValueError):
            is_same_year("not-a-date", "2024-02-15")

    def test_rejects_non_datetime_like(self) -> None:
        with self.assertRaises(TypeError):
            is_same_year(12345, "2024-02-15")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_same_year("2024-02-15", None)  # type: ignore[arg-type]


class TestIsSameWeek(unittest.TestCase):
    def test_same_week_different_days(self) -> None:
        self.assertTrue(is_same_week("2024-02-15 09:00:00", "2024-02-17 23:59:59"))

    def test_same_week_date_only_and_datetime(self) -> None:
        self.assertTrue(is_same_week("2024-02-15", "2024-02-16 00:00:00"))

    def test_same_week_with_datetime_objects(self) -> None:
        self.assertTrue(
            is_same_week(datetime(2024, 2, 15, 12, 30), datetime(2024, 2, 16, 8, 0))
        )

    def test_different_weeks(self) -> None:
        self.assertFalse(is_same_week("2024-02-15", "2024-02-19"))

    def test_different_weeks_across_week_boundary(self) -> None:
        self.assertFalse(is_same_week("2024-02-18 23:59:59", "2024-02-19 00:00:00"))

    def test_same_week_across_year_boundary(self) -> None:
        self.assertTrue(is_same_week("2024-12-30", "2025-01-05"))

    def test_different_weeks_across_year_boundary(self) -> None:
        self.assertFalse(is_same_week("2024-12-29", "2024-12-30"))

    def test_invalid_string_raises(self) -> None:
        with self.assertRaises(ValueError):
            is_same_week("not-a-date", "2024-02-15")

    def test_rejects_non_datetime_like(self) -> None:
        with self.assertRaises(TypeError):
            is_same_week(12345, "2024-02-15")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            is_same_week("2024-02-15", None)  # type: ignore[arg-type]


class TestGetWeekdayName(unittest.TestCase):
    def test_weekday_name_monday(self) -> None:
        result = get_weekday_name("2024-03-11")
        self.assertEqual(result, "Monday")

    def test_weekday_name_friday(self) -> None:
        result = get_weekday_name("2024-03-15")
        self.assertEqual(result, "Friday")

    def test_weekday_name_with_datetime_object(self) -> None:
        dt = datetime(2024, 3, 15)
        result = get_weekday_name(dt)
        self.assertEqual(result, "Friday")

    def test_weekday_name_invalid_string_raises(self) -> None:
        with self.assertRaises(ValueError):
            get_weekday_name("not-a-date")


class TestAddOverflow(unittest.TestCase):
    def test_add_days_overflow_raises(self) -> None:
        with self.assertRaises(OverflowError):
            add_days(datetime.max, 1)

    def test_add_hours_overflow_raises(self) -> None:
        with self.assertRaises(OverflowError):
            add_hours(datetime.max, 1)

    def test_add_minutes_overflow_raises(self) -> None:
        with self.assertRaises(OverflowError):
            add_minutes(datetime.max, 1)

    def test_add_weeks_overflow_raises(self) -> None:
        with self.assertRaises(OverflowError):
            add_weeks(datetime.max, 1)

    def test_add_days_underflow_raises(self) -> None:
        with self.assertRaises(OverflowError):
            add_days(datetime.min, -1)


class TestAddMonths(unittest.TestCase):
    def test_add_positive_months(self) -> None:
        result = add_months("2024-01-15", 2)
        self.assertEqual(result, datetime(2024, 3, 15))

    def test_add_negative_months(self) -> None:
        result = add_months("2024-03-15", -1)
        self.assertEqual(result, datetime(2024, 2, 15))

    def test_add_zero_months(self) -> None:
        result = add_months("2024-01-15", 0)
        self.assertEqual(result, datetime(2024, 1, 15))

    def test_add_clamps_to_leap_day(self) -> None:
        result = add_months("2024-01-31", 1)
        self.assertEqual(result, datetime(2024, 2, 29))

    def test_add_clamps_to_non_leap_day(self) -> None:
        result = add_months("2023-01-31", 1)
        self.assertEqual(result, datetime(2023, 2, 28))

    def test_add_crosses_year_boundary(self) -> None:
        result = add_months("2024-12-15", 1)
        self.assertEqual(result, datetime(2025, 1, 15))

    def test_add_preserves_time(self) -> None:
        result = add_months("2024-01-31 12:30:45", 1)
        self.assertEqual(result, datetime(2024, 2, 29, 12, 30, 45))

    def test_add_with_datetime_object(self) -> None:
        dt = datetime(2024, 5, 20, 8, 0, 0)
        result = add_months(dt, 8)
        self.assertEqual(result, datetime(2025, 1, 20, 8, 0, 0))

    def test_add_invalid_string_raises(self) -> None:
        with self.assertRaises(ValueError):
            add_months("not-a-date", 1)

    def test_add_rejects_non_int_months(self) -> None:
        with self.assertRaises(TypeError):
            add_months("2024-01-01", 1.5)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            add_months("2024-01-01", True)
        with self.assertRaises(TypeError):
            add_months("2024-01-01", "1")  # type: ignore[arg-type]

    def test_add_out_of_range_year_raises(self) -> None:
        with self.assertRaises(ValueError):
            add_months(datetime.max, 1)


class TestAddYears(unittest.TestCase):
    def test_add_positive_years(self) -> None:
        result = add_years("2024-03-15", 2)
        self.assertEqual(result, datetime(2026, 3, 15))

    def test_add_negative_years(self) -> None:
        result = add_years("2024-03-15", -1)
        self.assertEqual(result, datetime(2023, 3, 15))

    def test_add_zero_years(self) -> None:
        result = add_years("2024-03-15", 0)
        self.assertEqual(result, datetime(2024, 3, 15))

    def test_add_clamps_leap_day(self) -> None:
        result = add_years("2024-02-29", 1)
        self.assertEqual(result, datetime(2025, 2, 28))

    def test_add_preserves_time(self) -> None:
        result = add_years("2024-02-29 06:45:00", 1)
        self.assertEqual(result, datetime(2025, 2, 28, 6, 45))

    def test_add_with_datetime_object(self) -> None:
        dt = datetime(2020, 7, 4, 0, 0, 0)
        result = add_years(dt, 4)
        self.assertEqual(result, datetime(2024, 7, 4))

    def test_add_invalid_string_raises(self) -> None:
        with self.assertRaises(ValueError):
            add_years("not-a-date", 1)

    def test_add_rejects_non_int_years(self) -> None:
        with self.assertRaises(TypeError):
            add_years("2024-01-01", 1.5)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            add_years("2024-01-01", True)
        with self.assertRaises(TypeError):
            add_years("2024-01-01", "1")  # type: ignore[arg-type]

    def test_add_out_of_range_year_raises(self) -> None:
        with self.assertRaises(ValueError):
            add_years(datetime.max, 1)


if __name__ == "__main__":
    unittest.main()
