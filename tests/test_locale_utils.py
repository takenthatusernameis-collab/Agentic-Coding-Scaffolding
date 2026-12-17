"""Tests for locale_utils module."""

from unittest import mock

import locale_utils


def test_normalize_locale():
    assert locale_utils.normalize_locale("en-us") == "en_US"
    assert locale_utils.normalize_locale("EN_us") == "en_US"
    assert locale_utils.normalize_locale("fr") == "fr"


def test_normalize_locale_empty_parts():
    # Regression test for empty parts from double separators
    assert locale_utils.normalize_locale("en--US") == "en_US"
    assert locale_utils.normalize_locale("en__US") == "en_US"
    assert locale_utils.normalize_locale("en-_US") == "en_US"
    assert locale_utils.normalize_locale("en_-US") == "en_US"


def test_language_code():
    assert locale_utils.language_code("en-US") == "en"
    assert locale_utils.language_code("zh_Hans") == "zh"


def test_region_code():
    assert locale_utils.region_code("en-US") == "US"
    assert locale_utils.region_code("fr") == ""


def test_is_valid_locale():
    assert locale_utils.is_valid_locale("en-US") is True
    assert locale_utils.is_valid_locale("fr") is True
    assert locale_utils.is_valid_locale("123") is False


def test_type_errors():
    for fn in (locale_utils.normalize_locale, locale_utils.language_code, locale_utils.region_code):
        try:
            fn(123)
        except TypeError:
            pass
        else:
            raise AssertionError("expected TypeError")
    assert locale_utils.is_valid_locale(123) is False


def test_getdefaultlocale_delegates():
    with mock.patch.object(
        locale_utils.locale, "getdefaultlocale", return_value=("en_US", "UTF-8")
    ):
        assert locale_utils.getdefaultlocale() == ("en_US", "UTF-8")


def test_getdefaultlocale_none():
    with mock.patch.object(
        locale_utils.locale, "getdefaultlocale", return_value=(None, None)
    ):
        assert locale_utils.getdefaultlocale() == (None, None)


def test_normalize_delegates():
    with mock.patch.object(locale_utils.locale, "normalize", return_value="en_US.UTF-8"):
        assert locale_utils.normalize("en_US") == "en_US.UTF-8"


def test_normalize_type_error():
    try:
        locale_utils.normalize(123)
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")


def test_strcoll_delegates():
    with mock.patch.object(locale_utils.locale, "strcoll", return_value=-1):
        assert locale_utils.strcoll("abc", "abd") == -1


def test_strcoll_type_error():
    for args in ((123, "abc"), ("abc", 123)):
        try:
            locale_utils.strcoll(*args)
        except TypeError:
            pass
        else:
            raise AssertionError("expected TypeError")


def test_strxfrm_delegates():
    with mock.patch.object(locale_utils.locale, "strxfrm", return_value="ABC"):
        assert locale_utils.strxfrm("abc") == "ABC"


def test_strxfrm_type_error():
    try:
        locale_utils.strxfrm(123)
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")


def test_format_string_delegates():
    with mock.patch.object(locale_utils.locale, "format_string", return_value="1,234.56"):
        assert locale_utils.format_string("%f", 1234.56, grouping=True) == "1,234.56"


def test_format_string_type_error():
    try:
        locale_utils.format_string(123, 1.0)
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")


def test_currency_delegates():
    with mock.patch.object(locale_utils.locale, "currency", return_value="$1,234.56"):
        assert locale_utils.currency(1234.56) == "$1,234.56"


def test_currency_symbol_grouping_international_type_error():
    for name in ("symbol", "grouping", "international"):
        try:
            locale_utils.currency(1.0, **{name: "yes"})
        except TypeError:
            pass
        else:
            raise AssertionError(f"expected TypeError for {name}")


def test_atof_delegates():
    with mock.patch.object(locale_utils.locale, "atof", return_value=1234.56):
        assert locale_utils.atof("1,234.56") == 1234.56


def test_atof_type_error():
    try:
        locale_utils.atof(123)
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")


def test_atoi_delegates():
    with mock.patch.object(locale_utils.locale, "atoi", return_value=1234):
        assert locale_utils.atoi("1,234") == 1234


def test_atoi_type_error():
    try:
        locale_utils.atoi(123)
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")


def test_delocalize_delegates():
    with mock.patch.object(locale_utils.locale, "delocalize", return_value="1234.56"):
        assert locale_utils.delocalize("1,234.56") == "1234.56"


def test_delocalize_type_error():
    try:
        locale_utils.delocalize(123)
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")


def test_localeconv_returns_dict():
    assert isinstance(locale_utils.localeconv(), dict)


def test_localeconv_delegates():
    with mock.patch.object(locale_utils.locale, "localeconv", return_value={"decimal_point": "."}):
        assert locale_utils.localeconv() == {"decimal_point": "."}


def test_nl_langinfo_returns_str():
    assert isinstance(locale_utils.nl_langinfo(locale_utils.locale.CODESET), str)


def test_nl_langinfo_delegates():
    with mock.patch.object(
        locale_utils.locale, "nl_langinfo", return_value="UTF-8"
    ) as fake:
        assert locale_utils.nl_langinfo(locale_utils.locale.CODESET) == "UTF-8"
    fake.assert_called_once_with(locale_utils.locale.CODESET)


def test_nl_langinfo_type_error():
    try:
        locale_utils.nl_langinfo("codeset")  # type: ignore[arg-type]
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")


def test_nl_langinfo_rejects_bool():
    try:
        locale_utils.nl_langinfo(True)  # type: ignore[arg-type]
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")


def test_setlocale_returns_str():
    assert isinstance(locale_utils.setlocale(locale_utils.locale.LC_CTYPE), str)


def test_setlocale_delegates():
    with mock.patch.object(
        locale_utils.locale, "setlocale", return_value="en_US.UTF-8"
    ) as fake:
        assert (
            locale_utils.setlocale(locale_utils.locale.LC_CTYPE, "en_US.UTF-8")
            == "en_US.UTF-8"
        )
    fake.assert_called_once_with(locale_utils.locale.LC_CTYPE, "en_US.UTF-8")


def test_setlocale_none_locale_queries():
    with mock.patch.object(
        locale_utils.locale, "setlocale", return_value="en_US.UTF-8"
    ) as fake:
        assert locale_utils.setlocale(locale_utils.locale.LC_CTYPE) == "en_US.UTF-8"
    fake.assert_called_once_with(locale_utils.locale.LC_CTYPE, None)


def test_setlocale_locale_tuple():
    with mock.patch.object(
        locale_utils.locale, "setlocale", return_value="en_US.UTF-8"
    ) as fake:
        assert (
            locale_utils.setlocale(locale_utils.locale.LC_CTYPE, ("en_US", "UTF-8"))
            == "en_US.UTF-8"
        )
    fake.assert_called_once_with(locale_utils.locale.LC_CTYPE, ("en_US", "UTF-8"))


def test_setlocale_category_type_error():
    try:
        locale_utils.setlocale("LC_CTYPE")  # type: ignore[arg-type]
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")


def test_setlocale_category_rejects_bool():
    try:
        locale_utils.setlocale(True)  # type: ignore[arg-type]
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")


def test_setlocale_locale_type_error():
    try:
        locale_utils.setlocale(locale_utils.locale.LC_CTYPE, 123)  # type: ignore[arg-type]
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")


def test_setlocale_locale_tuple_non_str_element_type_error():
    try:
        locale_utils.setlocale(locale_utils.locale.LC_CTYPE, ("en_US", 123))  # type: ignore[list-item]
    except TypeError:
        pass
    else:
        raise AssertionError("expected TypeError")
