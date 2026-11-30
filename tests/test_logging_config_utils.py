"""Tests for logging_config_utils."""

import logging
from pathlib import Path

import pytest

from logging_config_utils import (
    DEFAULT_LOGGING_CONFIG_PORT,
    BaseConfigurator,
    ConvertingDict,
    ConvertingList,
    ConvertingMixin,
    ConvertingTuple,
    DictConfigurator,
    configure_from_dict,
    configure_from_file,
    dictConfig,
    fileConfig,
    is_valid_identifier,
    listen,
    stop_config_listener,
    stopListening,
    valid_ident,
)

_CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,
    "loggers": {"test_logging_config": {"level": "DEBUG"}},
}

_INI = """[loggers]
keys=root

[handlers]
keys=null

[formatters]
keys=

[logger_root]
level=WARNING
handlers=null

[handler_null]
class=NullHandler
level=WARNING
formatter=
"""


def test_reexport_identity():
    import logging_config_utils as mod

    assert mod.DEFAULT_LOGGING_CONFIG_PORT == DEFAULT_LOGGING_CONFIG_PORT
    assert mod.BaseConfigurator is BaseConfigurator
    assert mod.ConvertingDict is ConvertingDict
    assert mod.ConvertingList is ConvertingList
    assert mod.ConvertingMixin is ConvertingMixin
    assert mod.ConvertingTuple is ConvertingTuple
    assert mod.DictConfigurator is DictConfigurator
    assert mod.dictConfig is dictConfig
    assert mod.fileConfig is fileConfig
    assert mod.listen is listen
    assert mod.stopListening is stopListening
    assert mod.valid_ident is valid_ident


def test_configure_from_dict_sets_level():
    configure_from_dict(_CONFIG)
    assert logging.getLogger("test_logging_config").level == logging.DEBUG


def test_configure_from_dict_rejects_non_mapping():
    with pytest.raises(TypeError):
        configure_from_dict(123)  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        configure_from_dict([("version", 1)])  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        configure_from_dict("version")  # type: ignore[arg-type]


def test_configure_from_file_sets_root_level(tmp_path: Path):
    path = tmp_path / "logging.ini"
    path.write_text(_INI)
    configure_from_file(path, disable_existing_loggers=False)
    assert logging.getLogger().level == logging.WARNING


def test_configure_from_file_accepts_str_path(tmp_path: Path):
    path = tmp_path / "logging.ini"
    path.write_text(_INI)
    configure_from_file(str(path), disable_existing_loggers=False)
    assert logging.getLogger().level == logging.WARNING


def test_configure_from_file_rejects_bad_path():
    with pytest.raises(TypeError):
        configure_from_file(123)  # type: ignore[arg-type]


def test_configure_from_file_rejects_bad_defaults(tmp_path: Path):
    path = tmp_path / "logging.ini"
    path.write_text(_INI)
    with pytest.raises(TypeError):
        configure_from_file(path, defaults=[("a", "b")])  # type: ignore[arg-type]


def test_configure_from_file_rejects_bad_disable_flag(tmp_path: Path):
    path = tmp_path / "logging.ini"
    path.write_text(_INI)
    with pytest.raises(TypeError):
        configure_from_file(path, disable_existing_loggers="yes")  # type: ignore[arg-type]


def test_is_valid_identifier_true():
    assert is_valid_identifier("my_logger") is True
    assert is_valid_identifier("root") is True


def test_is_valid_identifier_false():
    assert is_valid_identifier("not valid") is False
    assert is_valid_identifier("1abc") is False
    assert is_valid_identifier("") is False
    assert is_valid_identifier("my.logger") is False


def test_is_valid_identifier_rejects_non_string():
    with pytest.raises(TypeError):
        is_valid_identifier(123)  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        is_valid_identifier(None)  # type: ignore[arg-type]


def test_stop_config_listener_is_safe_without_listener():
    stop_config_listener()
    stop_config_listener()
