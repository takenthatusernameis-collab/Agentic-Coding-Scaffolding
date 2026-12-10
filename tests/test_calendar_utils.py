import calendar
import datetime
import unittest

import calendar_utils as m


class TestDaysBetween(unittest.TestCase):
    def test_positive_span(self):
        self.assertEqual(m.days_between(datetime.date(2024, 1, 1), datetime.date(2024, 1, 10)), 9)

    def test_negative_span(self):
        self.assertEqual(
            m.days_between(datetime.date(2024, 12, 31), datetime.date(2024, 1, 1)), -365
        )  # noqa: E501

    def test_same_day(self):
        self.assertEqual(m.days_between(datetime.date(2024, 3, 1), datetime.date(2024, 3, 1)), 0)

    def test_leap_year_span(self):
        self.assertEqual(m.days_between(datetime.date(2024, 2, 1), datetime.date(2024, 3, 1)), 29)

    def test_datetime_inputs(self):
        start = datetime.datetime(2024, 1, 1, 12, 0, 0)
        end = datetime.datetime(2024, 1, 3, 8, 0, 0)
        self.assertEqual(m.days_between(start, end), 2)

    def test_type_error_date1(self):
        with self.assertRaises(TypeError):
            m.days_between("2024-01-01", datetime.date(2024, 1, 10))  # type: ignore[arg-type]

    def test_type_error_date2(self):
        with self.assertRaises(TypeError):
            m.days_between(datetime.date(2024, 1, 1), None)  # type: ignore[arg-type]


def test_is_leap_year():
    assert m.is_leap_year(2024) is True
    assert m.is_leap_year(2023) is False


def test_days_in_month():
    assert m.days_in_month(2024, 2) == 29
    assert m.days_in_month(2023, 2) == 28


def test_first_day():
    assert m.first_day_of_month(2024, 1) == calendar.monthrange(2024, 1)[0]


def test_month_name():
    assert m.month_name(1) == "January"


def test_month_abbr():
    assert m.month_abbr(1) == "Jan"
    assert m.month_abbr(12) == "Dec"


def test_month_abbr_matches_stdlib():
    for month in range(1, 13):
        assert m.month_abbr(month) == calendar.month_abbr[month]


def test_month_abbr_type_error():
    try:
        m.month_abbr("1")  # type: ignore[arg-type]
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")


def test_month_abbr_value_error():
    try:
        m.month_abbr(13)
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError")


def test_day_name():
    assert m.day_name(0) == "Monday"


def test_day_abbr():
    assert m.day_abbr(0) == "Mon"
    assert m.day_abbr(6) == "Sun"


def test_day_abbr_matches_stdlib():
    for weekday in range(0, 7):
        assert m.day_abbr(weekday) == calendar.day_abbr[weekday]


def test_day_abbr_type_error():
    try:
        m.day_abbr("0")  # type: ignore[arg-type]
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")


def test_day_abbr_value_error():
    try:
        m.day_abbr(7)
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError")


class TestWeekday(unittest.TestCase):
    def test_monday(self):
        self.assertEqual(m.weekday(2024, 1, 1), 0)

    def test_tuesday(self):
        self.assertEqual(m.weekday(2024, 1, 2), 1)

    def test_wednesday(self):
        self.assertEqual(m.weekday(2024, 12, 25), 2)

    def test_sunday(self):
        self.assertEqual(m.weekday(2023, 1, 1), 6)

    def test_leap_day(self):
        self.assertEqual(m.weekday(2024, 2, 29), 3)  # Thursday

    def test_matches_stdlib(self):
        for year in range(2020, 2025):
            for month in range(1, 13):
                for day in range(1, calendar.monthrange(year, month)[1] + 1):
                    expected = calendar.weekday(year, month, day)
                    self.assertEqual(m.weekday(year, month, day), expected)

    def test_type_error_year(self):
        with self.assertRaises(TypeError):
            m.weekday("2024", 1, 1)

    def test_type_error_month(self):
        with self.assertRaises(TypeError):
            m.weekday(2024, "1", 1)

    def test_type_error_day(self):
        with self.assertRaises(TypeError):
            m.weekday(2024, 1, "1")

    def test_rejects_bool_year(self):
        with self.assertRaises(TypeError):
            m.weekday(True, 1, 1)

    def test_rejects_bool_month(self):
        with self.assertRaises(TypeError):
            m.weekday(2024, False, 1)

    def test_rejects_bool_day(self):
        with self.assertRaises(TypeError):
            m.weekday(2024, 1, True)

    def test_value_error_invalid_month(self):
        with self.assertRaises(ValueError):
            m.weekday(2024, 13, 1)

    def test_value_error_invalid_day(self):
        with self.assertRaises(ValueError):
            m.weekday(2024, 2, 30)

    def test_consistent_with_day_name(self):
        for year in range(2020, 2025):
            for month in range(1, 13):
                for day in range(1, calendar.monthrange(year, month)[1] + 1):
                    wd = m.weekday(year, month, day)
                    self.assertEqual(m.day_name(wd), calendar.day_name[wd])
                    self.assertEqual(m.day_abbr(wd), calendar.day_abbr[wd])


def test_weekend():
    assert m.is_weekend(datetime.date(2024, 10, 12)) is True


def test_is_weekday():
    assert m.is_weekday(datetime.date(2024, 1, 1)) is True
    assert m.is_weekday(datetime.date(2024, 1, 5)) is True
    assert m.is_weekday(datetime.date(2024, 1, 6)) is False
    assert m.is_weekday(datetime.date(2024, 1, 7)) is False


def test_is_weekday_type_error():
    try:
        m.is_weekday("x")
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")


def test_is_weekday_complement_of_weekend():
    for day in range(1, 29):
        d = datetime.date(2024, 1, day)
        assert m.is_weekday(d) is (not m.is_weekend(d))


class TestWeekdaysBetween(unittest.TestCase):
    def test_full_week(self):
        self.assertEqual(
            m.weekdays_between(datetime.date(2024, 1, 1), datetime.date(2024, 1, 8)),
            5,
        )

    def test_weekend_only_span(self):
        self.assertEqual(
            m.weekdays_between(datetime.date(2024, 1, 6), datetime.date(2024, 1, 8)),
            0,
        )

    def test_negative_when_reversed(self):
        self.assertEqual(
            m.weekdays_between(datetime.date(2024, 1, 8), datetime.date(2024, 1, 1)),
            -5,
        )

    def test_same_day(self):
        self.assertEqual(
            m.weekdays_between(datetime.date(2024, 1, 1), datetime.date(2024, 1, 1)),
            0,
        )

    def test_datetime_inputs(self):
        self.assertEqual(
            m.weekdays_between(
                datetime.datetime(2024, 1, 1, 12, 0),
                datetime.datetime(2024, 1, 8, 9, 30),
            ),
            5,
        )

    def test_type_error_date1(self):
        with self.assertRaises(TypeError):
            m.weekdays_between("x", datetime.date(2024, 1, 8))

    def test_type_error_date2(self):
        with self.assertRaises(TypeError):
            m.weekdays_between(datetime.date(2024, 1, 1), "x")


class TestWeeksBetween(unittest.TestCase):
    def test_full_week(self):
        self.assertEqual(
            m.weeks_between(datetime.date(2024, 1, 1), datetime.date(2024, 1, 8)),
            1,
        )

    def test_two_weeks(self):
        self.assertEqual(
            m.weeks_between(datetime.date(2024, 1, 1), datetime.date(2024, 1, 15)),
            2,
        )

    def test_partial_week_not_counted(self):
        self.assertEqual(
            m.weeks_between(datetime.date(2024, 1, 1), datetime.date(2024, 1, 9)),
            1,
        )

    def test_negative_when_reversed(self):
        self.assertEqual(
            m.weeks_between(datetime.date(2024, 1, 8), datetime.date(2024, 1, 1)),
            -1,
        )

    def test_same_day(self):
        self.assertEqual(
            m.weeks_between(datetime.date(2024, 1, 1), datetime.date(2024, 1, 1)),
            0,
        )

    def test_datetime_inputs(self):
        self.assertEqual(
            m.weeks_between(
                datetime.datetime(2024, 1, 1, 12, 0),
                datetime.datetime(2024, 1, 8, 9, 30),
            ),
            1,
        )

    def test_type_error_date1(self):
        with self.assertRaises(TypeError):
            m.weeks_between("x", datetime.date(2024, 1, 8))

    def test_type_error_date2(self):
        with self.assertRaises(TypeError):
            m.weeks_between(datetime.date(2024, 1, 1), "x")


class TestMonthsBetween(unittest.TestCase):
    def test_single_month(self):
        self.assertEqual(
            m.months_between(datetime.date(2024, 1, 1), datetime.date(2024, 2, 1)),
            1,
        )

    def test_two_months(self):
        self.assertEqual(
            m.months_between(datetime.date(2024, 1, 1), datetime.date(2024, 3, 1)),
            2,
        )

    def test_partial_month_not_counted(self):
        self.assertEqual(
            m.months_between(datetime.date(2024, 1, 1), datetime.date(2024, 2, 15)),
            1,
        )

    def test_no_complete_month(self):
        self.assertEqual(
            m.months_between(datetime.date(2024, 1, 1), datetime.date(2024, 1, 15)),
            0,
        )

    def test_negative_when_reversed(self):
        self.assertEqual(
            m.months_between(datetime.date(2024, 3, 1), datetime.date(2024, 1, 1)),
            -2,
        )

    def test_same_day(self):
        self.assertEqual(
            m.months_between(datetime.date(2024, 1, 1), datetime.date(2024, 1, 1)),
            0,
        )

    def test_datetime_inputs(self):
        self.assertEqual(
            m.months_between(
                datetime.datetime(2024, 1, 1, 12, 0),
                datetime.datetime(2024, 3, 1, 9, 30),
            ),
            2,
        )

    def test_month_end_day_clamped(self):
        # Jan 31 -> Feb 29 (leap year) -> Mar 29; only Jan->Feb is complete before Mar 1
        self.assertEqual(
            m.months_between(datetime.date(2024, 1, 31), datetime.date(2024, 3, 1)),
            1,
        )

    def test_type_error_date1(self):
        with self.assertRaises(TypeError):
            m.months_between("x", datetime.date(2024, 2, 1))

    def test_type_error_date2(self):
        with self.assertRaises(TypeError):
            m.months_between(datetime.date(2024, 1, 1), "x")


def test_add_months():
    assert m.add_months(datetime.date(2024, 1, 31), 1) == datetime.date(2024, 2, 29)


def test_type_errors():
    try:
        m.is_leap_year("x")
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")


class TestLeapDays(unittest.TestCase):
    def test_typical_range(self):
        self.assertEqual(m.leapdays(2000, 2024), 6)

    def test_empty_range(self):
        self.assertEqual(m.leapdays(2024, 2024), 0)

    def test_single_leap_year(self):
        self.assertEqual(m.leapdays(2020, 2021), 1)

    def test_single_common_year(self):
        self.assertEqual(m.leapdays(2019, 2020), 0)

    def test_century_non_leap(self):
        # 1900 is not a leap year (divisible by 100 but not 400).
        self.assertEqual(m.leapdays(1896, 1901), 1)

    def test_four_hundred_year_leap(self):
        # 2000 is a leap year (divisible by 400).
        self.assertEqual(m.leapdays(1896, 1905), 2)

    def test_matches_stdlib(self):
        for year1 in range(1990, 2000):
            for year2 in range(year1, 2000):
                self.assertEqual(m.leapdays(year1, year2), calendar.leapdays(year1, year2))

    def test_type_error_year1(self):
        with self.assertRaises(TypeError):
            m.leapdays("2000", 2024)  # type: ignore[arg-type]

    def test_type_error_year2(self):
        with self.assertRaises(TypeError):
            m.leapdays(2000, 2024.0)  # type: ignore[arg-type]

    def test_value_error_inverted_range(self):
        with self.assertRaises(ValueError):
            m.leapdays(2024, 2000)

    def test_rejects_bool_year1(self):
        with self.assertRaises(TypeError):
            m.leapdays(True, 2024)  # type: ignore[arg-type]

    def test_rejects_bool_year2(self):
        with self.assertRaises(TypeError):
            m.leapdays(2000, False)  # type: ignore[arg-type]


class TestBoolRejection(unittest.TestCase):
    def test_is_leap_year_rejects_bool(self):
        with self.assertRaises(TypeError):
            m.is_leap_year(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            m.is_leap_year(False)  # type: ignore[arg-type]

    def test_days_in_month_rejects_bool_year(self):
        with self.assertRaises(TypeError):
            m.days_in_month(True, 2)  # type: ignore[arg-type]

    def test_days_in_month_rejects_bool_month(self):
        with self.assertRaises(TypeError):
            m.days_in_month(2024, True)  # type: ignore[arg-type]

    def test_first_day_of_month_rejects_bool_year(self):
        with self.assertRaises(TypeError):
            m.first_day_of_month(True, 1)  # type: ignore[arg-type]

    def test_first_day_of_month_rejects_bool_month(self):
        with self.assertRaises(TypeError):
            m.first_day_of_month(2024, False)  # type: ignore[arg-type]

    def test_month_name_rejects_bool(self):
        with self.assertRaises(TypeError):
            m.month_name(True)  # type: ignore[arg-type]

    def test_month_abbr_rejects_bool(self):
        with self.assertRaises(TypeError):
            m.month_abbr(True)  # type: ignore[arg-type]

    def test_day_name_rejects_bool(self):
        with self.assertRaises(TypeError):
            m.day_name(True)  # type: ignore[arg-type]

    def test_day_abbr_rejects_bool(self):
        with self.assertRaises(TypeError):
            m.day_abbr(True)  # type: ignore[arg-type]

    def test_month_calendar_rejects_bool_year(self):
        with self.assertRaises(TypeError):
            m.month_calendar(True, 1)  # type: ignore[arg-type]

    def test_month_calendar_rejects_bool_month(self):
        with self.assertRaises(TypeError):
            m.month_calendar(2024, False)  # type: ignore[arg-type]

    def test_weekdays_in_month_rejects_bool_year(self):
        with self.assertRaises(TypeError):
            m.weekdays_in_month(True, 1)  # type: ignore[arg-type]

    def test_weekdays_in_month_rejects_bool_month(self):
        with self.assertRaises(TypeError):
            m.weekdays_in_month(2024, True)  # type: ignore[arg-type]

    def test_weekend_days_in_month_rejects_bool_year(self):
        with self.assertRaises(TypeError):
            m.weekend_days_in_month(True, 1)  # type: ignore[arg-type]

    def test_weekend_days_in_month_rejects_bool_month(self):
        with self.assertRaises(TypeError):
            m.weekend_days_in_month(2024, False)  # type: ignore[arg-type]

    def test_add_months_rejects_bool_months(self):
        with self.assertRaises(TypeError):
            m.add_months(datetime.date(2024, 1, 1), True)  # type: ignore[arg-type]


class TestMonthCalendar(unittest.TestCase):
    def test_basic_grid(self):
        self.assertEqual(
            m.month_calendar(2024, 2),
            calendar.monthcalendar(2024, 2),
        )

    def test_matches_stdlib(self):
        for year, month in [(2024, 1), (2023, 2), (2025, 12)]:
            self.assertEqual(m.month_calendar(year, month), calendar.monthcalendar(year, month))

    def test_type_error(self):
        with self.assertRaises(TypeError):
            m.month_calendar("2024", 1)  # type: ignore[arg-type]

    def test_value_error(self):
        with self.assertRaises(ValueError):
            m.month_calendar(2024, 13)


class TestWeekdaysInMonth(unittest.TestCase):
    def test_full_weekday_month(self):
        # January 2024: 1st is Monday, 31 days -> 23 weekdays
        self.assertEqual(m.weekdays_in_month(2024, 1), 23)

    def test_matches_manual_count(self):
        cal = calendar.monthcalendar(2024, 3)
        expected = sum(1 for week in cal for day in week[:5] if day != 0)
        self.assertEqual(m.weekdays_in_month(2024, 3), expected)

    def test_type_error(self):
        with self.assertRaises(TypeError):
            m.weekdays_in_month(2024, "1")  # type: ignore[arg-type]

    def test_value_error(self):
        with self.assertRaises(ValueError):
            m.weekdays_in_month(2024, 0)


class TestWeekendDaysInMonth(unittest.TestCase):
    def test_full_weekend_month(self):
        # January 2024: 31 days, 23 weekdays -> 8 weekend days
        self.assertEqual(m.weekend_days_in_month(2024, 1), 8)

    def test_matches_manual_count(self):
        cal = calendar.monthcalendar(2024, 3)
        expected = sum(1 for week in cal for day in week[5:] if day != 0)
        self.assertEqual(m.weekend_days_in_month(2024, 3), expected)

    def test_sum_equals_days_in_month(self):
        for month in range(1, 13):
            self.assertEqual(
                m.weekdays_in_month(2024, month) + m.weekend_days_in_month(2024, month),
                m.days_in_month(2024, month),
            )

    def test_type_error(self):
        with self.assertRaises(TypeError):
            m.weekend_days_in_month(2024, "1")  # type: ignore[arg-type]

    def test_value_error(self):
        with self.assertRaises(ValueError):
            m.weekend_days_in_month(2024, 13)


def test_quarter():
    assert m.quarter(1) == 1
    assert m.quarter(3) == 1
    assert m.quarter(4) == 2
    assert m.quarter(6) == 2
    assert m.quarter(7) == 3
    assert m.quarter(9) == 3
    assert m.quarter(10) == 4
    assert m.quarter(12) == 4


def test_quarter_type_error():
    try:
        m.quarter(True)
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")
    try:
        m.quarter("1")
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")


def test_quarter_value_error():
    try:
        m.quarter(0)
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError")
    try:
        m.quarter(13)
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError")


def test_month_renders_header_and_days():
    lines = m.month(2024, 1).splitlines()
    assert lines[0] == "    January 2024"
    assert lines[1] == "Mo Tu We Th Fr Sa Su"
    assert "29 30 31" in lines[-1]


def test_month_matches_stdlib():
    assert m.month(2024, 1) == calendar.month(2024, 1)
    assert m.month(2023, 12) == calendar.month(2023, 12)
    assert m.month(2024, 2, w=3, column_spacing=2) == calendar.month(2024, 2, 3, 2)


def test_month_type_error():
    try:
        m.month("2024", 1)  # type: ignore[arg-type]
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")
    try:
        m.month(2024, "1")  # type: ignore[arg-type]
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")


def test_month_bool_rejected():
    try:
        m.month(True, 1)  # type: ignore[arg-type]
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")
    try:
        m.month(2024, False)  # type: ignore[arg-type]
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")


def test_month_value_error():
    try:
        m.month(2024, 0)
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError")
    try:
        m.month(2024, 13)
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError")


class TestTimegm(unittest.TestCase):
    def test_timegm_epoch(self):
        self.assertEqual(m.timegm((1970, 1, 1, 0, 0, 0)), 0)

    def test_timegm_matches_stdlib(self):
        stamp = (2024, 6, 15, 12, 30, 45)
        self.assertEqual(m.timegm(stamp), calendar.timegm(stamp))

    def test_timegm_list_input(self):
        self.assertEqual(m.timegm([1970, 1, 1, 0, 0, 0]), 0)

    def test_timegm_type_error_not_tuple(self):
        with self.assertRaises(TypeError):
            m.timegm("1970-01-01")  # type: ignore[arg-type]

    def test_timegm_type_error_short_tuple(self):
        with self.assertRaises(TypeError):
            m.timegm((1970, 1, 1))  # type: ignore[arg-type]

    def test_timegm_type_error_non_int_element(self):
        with self.assertRaises(TypeError):
            m.timegm((1970, 1, 1, 0, 0, "0"))  # type: ignore[arg-type]

    def test_timegm_type_error_bool_element(self):
        with self.assertRaises(TypeError):
            m.timegm((1970, 1, 1, 0, 0, True))  # type: ignore[arg-type]
