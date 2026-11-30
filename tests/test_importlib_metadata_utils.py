"""Tests for importlib_metadata_utils."""

import pytest

from importlib_metadata_utils import (
    Distribution,
    PackageNotFoundError,
    distribution,
    entry_points,
    get_distribution_files,
    get_distribution_requires,
    get_distribution_version,
    is_package_installed,
    read_distribution_text,
    requires,
    version,
)


def test_reexport_identity():
    import importlib_metadata_utils as mod

    assert mod.Distribution is Distribution
    assert mod.PackageNotFoundError is PackageNotFoundError
    assert mod.distribution is distribution
    assert mod.entry_points is entry_points
    assert mod.requires is requires
    assert mod.version is version


def test_get_distribution_version_installed():
    assert get_distribution_version("agentic-coding-scaffolding") == "0.1.0"


def test_get_distribution_version_not_installed():
    assert get_distribution_version("nonexistent-package-xyz-12345") is None


def test_get_distribution_version_rejects_non_string():
    with pytest.raises(TypeError):
        get_distribution_version(123)  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        get_distribution_version(b"bytes")  # type: ignore[arg-type]


def test_is_package_installed_true():
    assert is_package_installed("agentic-coding-scaffolding") is True


def test_is_package_installed_false():
    assert is_package_installed("nonexistent-package-xyz-12345") is False


def test_is_package_installed_rejects_non_string():
    with pytest.raises(TypeError):
        is_package_installed(123)  # type: ignore[arg-type]


def test_get_distribution_requires_not_installed():
    assert get_distribution_requires("nonexistent-package-xyz-12345") is None


def test_get_distribution_requires_rejects_non_string():
    with pytest.raises(TypeError):
        get_distribution_requires(123)  # type: ignore[arg-type]


def test_get_distribution_files_not_installed():
    assert get_distribution_files("nonexistent-package-xyz-12345") is None


def test_get_distribution_files_rejects_non_string():
    with pytest.raises(TypeError):
        get_distribution_files(123)  # type: ignore[arg-type]


def test_read_distribution_text_not_installed():
    assert (
        read_distribution_text("nonexistent-package-xyz-12345", "anything") is None
    )


def test_read_distribution_text_rejects_non_string():
    with pytest.raises(TypeError):
        read_distribution_text(123, "anything")  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        read_distribution_text("agentic-coding-scaffolding", 123)  # type: ignore[arg-type]
