"""Tests for time_utils module."""

import time
from datetime import datetime
from unittest.mock import patch

import time_utils


def test_now_epoch_is_int():
    assert isinstance(time_utils.now_epoch(), int)


def test_now_iso_parseable():
    value = time_utils.now_iso()
    dt = datetime.fromisoformat(value)
    assert dt.tzinfo is not None


def test_epoch_roundtrip():
    ts = 1700000000
    iso = time_utils.epoch_to_iso(ts)
    assert time_utils.iso_to_epoch(iso) == ts


def test_iso_to_epoch_invalid():
    assert time_utils.iso_to_epoch("not-a-date") is None


def test_format_duration_zero():
    assert time_utils.format_duration(0) == "0s"


def test_format_duration_seconds():
    assert time_utils.format_duration(45) == "45s"


def test_format_duration_minutes():
    assert time_utils.format_duration(65) == "1m 5s"


def test_parse_duration_zero():
    assert time_utils.parse_duration("0s") == 0


def test_parse_duration_roundtrip():
    for s in [0, 45, 65, 3661, 7200]:
        assert time_utils.parse_duration(time_utils.format_duration(s)) == s


def test_parse_duration_type_error():
    try:
        time_utils.parse_duration(123)
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")


def test_parse_duration_value_error():
    try:
        time_utils.parse_duration("garbage")
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError")
    assert time_utils.format_duration(3661) == "1h 1m 1s"


def test_parse_duration_rejects_trailing_garbage():
    for bad in ["1h 30", "1h garbage", "1h 2m 3s extra", "1h30"]:
        try:
            time_utils.parse_duration(bad)
        except ValueError:
            pass
        else:
            raise AssertionError(f"expected ValueError for {bad!r}")


def test_parse_duration_accepts_whitespace_variants():
    assert time_utils.parse_duration(" 1h 2m 3s ") == 3723
    assert time_utils.parse_duration("1h2m3s") == 3723


def test_format_duration_type_error():
    try:
        time_utils.format_duration("x")
    except TypeError:
        return
    raise AssertionError("expected TypeError")


def test_format_duration_value_error():
    try:
        time_utils.format_duration(-1)
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def test_monotonic_returns_float():
    assert isinstance(time_utils.monotonic(), float)


def test_perf_counter_returns_float():
    assert isinstance(time_utils.perf_counter(), float)


def test_time_ns_returns_int():
    assert isinstance(time_utils.time_ns(), int)
    assert time_utils.time_ns() > 0


def test_perf_counter_ns_returns_int():
    assert isinstance(time_utils.perf_counter_ns(), int)
    assert time_utils.perf_counter_ns() > 0


def test_monotonic_ns_returns_int():
    assert isinstance(time_utils.monotonic_ns(), int)
    assert time_utils.monotonic_ns() > 0


def test_process_time_returns_float():
    assert isinstance(time_utils.process_time(), float)
    assert time_utils.process_time() >= 0


def test_process_time_ns_returns_int():
    assert isinstance(time_utils.process_time_ns(), int)
    assert time_utils.process_time_ns() >= 0


def test_thread_time_returns_float():
    assert isinstance(time_utils.thread_time(), float)
    assert time_utils.thread_time() >= 0


def test_thread_time_ns_returns_int():
    assert isinstance(time_utils.thread_time_ns(), int)
    assert time_utils.thread_time_ns() >= 0


def test_time_ns_monotonic_increases():
    """Test that time_ns and monotonic_ns increase between calls."""
    t1 = time_utils.time_ns()
    t2 = time_utils.time_ns()
    assert t2 >= t1
    m1 = time_utils.monotonic_ns()
    m2 = time_utils.monotonic_ns()
    assert m2 >= m1


def test_gmtime_returns_struct_time():
    result = time_utils.gmtime(0)
    assert isinstance(result, time.struct_time)
    assert result.tm_year == 1970
    assert result.tm_mon == 1
    assert result.tm_mday == 1


def test_gmtime_matches_stdlib():
    ts = 1700000000
    assert time_utils.gmtime(ts) == time.gmtime(ts)


def test_gmtime_type_error():
    try:
        time_utils.gmtime("not a number")  # type: ignore[arg-type]
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")


def test_gmtime_rejects_bool():
    try:
        time_utils.gmtime(True)  # type: ignore[arg-type]
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")


def test_gmtime_rejects_non_finite():
    for bad in (float("nan"), float("inf"), float("-inf")):
        try:
            time_utils.gmtime(bad)
        except ValueError:
            pass
        else:
            raise AssertionError(f"expected ValueError for {bad!r}")


def test_localtime_returns_struct_time():
    result = time_utils.localtime(0)
    assert isinstance(result, time.struct_time)


def test_localtime_matches_stdlib():
    ts = 1700000000
    assert time_utils.localtime(ts) == time.localtime(ts)


def test_localtime_type_error():
    try:
        time_utils.localtime("not a number")  # type: ignore[arg-type]
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")


def test_localtime_rejects_bool():
    try:
        time_utils.localtime(True)  # type: ignore[arg-type]
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")


def test_localtime_rejects_non_finite():
    for bad in (float("nan"), float("inf"), float("-inf")):
        try:
            time_utils.localtime(bad)
        except ValueError:
            pass
        else:
            raise AssertionError(f"expected ValueError for {bad!r}")


def test_strftime_returns_str():
    result = time_utils.strftime("%Y", time.struct_time((2020, 1, 1, 0, 0, 0, 0, 0, 0)))
    assert result == "2020"


def test_strftime_type_error():
    try:
        time_utils.strftime(123)  # type: ignore[arg-type]
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")


def test_strptime_returns_struct_time():
    result = time_utils.strptime("2020-01-01", "%Y-%m-%d")
    assert isinstance(result, time.struct_time)
    assert result.tm_year == 2020
    assert result.tm_mon == 1
    assert result.tm_mday == 1


def test_strptime_matches_stdlib():
    value = "17:45:30"
    assert time_utils.strptime(value, "%H:%M:%S") == time.strptime(value, "%H:%M:%S")


def test_strptime_string_type_error():
    try:
        time_utils.strptime(123, "%Y-%m-%d")  # type: ignore[arg-type]
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")


def test_strptime_string_rejects_bool():
    try:
        time_utils.strptime(True, "%Y-%m-%d")  # type: ignore[arg-type]
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")


def test_strptime_format_type_error():
    try:
        time_utils.strptime("2020-01-01", 123)  # type: ignore[arg-type]
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")


def test_strptime_format_rejects_bool():
    try:
        time_utils.strptime("2020-01-01", True)  # type: ignore[arg-type]
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")


def test_strptime_value_error():
    try:
        time_utils.strptime("not-a-date", "%Y-%m-%d")
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError")


def test_asctime():
    t = time.struct_time((2020, 1, 1, 0, 0, 0, 2, 1, -1))
    assert time_utils.asctime(t) == time.asctime(t)


def test_asctime_default():
    assert isinstance(time_utils.asctime(), str)


def test_asctime_type_error():
    try:
        time_utils.asctime("x")
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")


def test_ctime():
    assert time_utils.ctime(0) == time.ctime(0)


def test_ctime_default():
    assert isinstance(time_utils.ctime(), str)


def test_ctime_type_error():
    try:
        time_utils.ctime("x")
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")


def test_mktime_returns_float():
    result = time_utils.mktime(time.struct_time((2020, 1, 1, 0, 0, 0, 2, 1, -1)))
    assert isinstance(result, float)
    assert result > 0


def test_mktime_matches_stdlib():
    t = time.struct_time((2020, 6, 15, 12, 30, 0, 0, 167, -1))
    assert time_utils.mktime(t) == time.mktime(t)


def test_mktime_type_error():
    try:
        time_utils.mktime("x")  # type: ignore[arg-type]
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")


def test_sleep_zero():
    import time

    start = time.monotonic()
    time_utils.sleep(0)
    assert time.monotonic() - start < 1


def test_sleep_type_error():
    try:
        time_utils.sleep(True)
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")
    try:
        time_utils.sleep("1")
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")


def test_sleep_value_error():
    try:
        time_utils.sleep(-1)
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError")


def test_clock_gettime_returns_float():
    assert isinstance(time_utils.clock_gettime(time.CLOCK_REALTIME), float)


def test_clock_gettime_matches_stdlib():
    with patch("time.clock_gettime", return_value=123.456) as fake:
        assert time_utils.clock_gettime(time.CLOCK_MONOTONIC) == 123.456
    fake.assert_called_once_with(time.CLOCK_MONOTONIC)


def test_clock_gettime_type_error():
    try:
        time_utils.clock_gettime("realtime")  # type: ignore[arg-type]
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")


def test_clock_gettime_rejects_bool():
    try:
        time_utils.clock_gettime(True)  # type: ignore[arg-type]
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")


def test_clock_gettime_invalid_clock_id():
    try:
        time_utils.clock_gettime(-1)
    except (ValueError, OSError):
        pass
    else:
        raise AssertionError("expected ValueError or OSError")


def test_clock_gettime_ns_returns_int():
    value = time_utils.clock_gettime_ns(time.CLOCK_REALTIME)
    assert isinstance(value, int)
    assert value > 0


def test_clock_gettime_ns_matches_stdlib():
    with patch("time.clock_gettime_ns", return_value=123456789) as fake:
        assert time_utils.clock_gettime_ns(time.CLOCK_MONOTONIC) == 123456789
    fake.assert_called_once_with(time.CLOCK_MONOTONIC)


def test_clock_gettime_ns_type_error():
    try:
        time_utils.clock_gettime_ns(1.5)  # type: ignore[arg-type]
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")


def test_clock_gettime_ns_rejects_bool():
    try:
        time_utils.clock_gettime_ns(True)  # type: ignore[arg-type]
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")


def test_clock_getres_returns_float():
    value = time_utils.clock_getres(time.CLOCK_MONOTONIC)
    assert isinstance(value, float)
    assert value > 0


def test_clock_getres_matches_stdlib():
    assert time_utils.clock_getres(time.CLOCK_MONOTONIC) == time.clock_getres(
        time.CLOCK_MONOTONIC
    )


def test_clock_getres_type_error():
    try:
        time_utils.clock_getres(None)  # type: ignore[arg-type]
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")


def test_clock_getres_rejects_bool():
    try:
        time_utils.clock_getres(True)  # type: ignore[arg-type]
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")


def test_get_clock_info_returns_info():
    info = time_utils.get_clock_info("monotonic")
    assert info.monotonic is True
    assert isinstance(info.resolution, float)


def test_get_clock_info_matches_stdlib():
    assert time_utils.get_clock_info("monotonic") == time.get_clock_info("monotonic")


def test_get_clock_info_type_error():
    try:
        time_utils.get_clock_info(123)  # type: ignore[arg-type]
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")


def test_get_clock_info_rejects_bool():
    try:
        time_utils.get_clock_info(True)  # type: ignore[arg-type]
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")


def test_get_clock_info_unknown_name():
    try:
        time_utils.get_clock_info("not-a-clock")
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError")


def test_tzset_returns_none():
    assert time_utils.tzset() is None
