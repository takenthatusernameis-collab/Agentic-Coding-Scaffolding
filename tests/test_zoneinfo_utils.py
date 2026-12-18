"""Tests for zoneinfo_utils."""

import os
import subprocess
import sys
import unittest
from zoneinfo import ZoneInfo

from zoneinfo_utils import (
    zoneinfo_available_timezones,
    zoneinfo_get,
    zoneinfo_reset_tzpath,
)


class TestZoneinfoGet(unittest.TestCase):
    def test_get_utc(self) -> None:
        z = zoneinfo_get("UTC")
        self.assertIsInstance(z, ZoneInfo)
        self.assertEqual(z.key, "UTC")

    def test_get_valid_timezone(self) -> None:
        z = zoneinfo_get("America/New_York")
        self.assertIsInstance(z, ZoneInfo)

    def test_non_str_raises_type_error(self) -> None:
        with self.assertRaises(TypeError):
            zoneinfo_get(123)  # type: ignore[arg-type]

    def test_invalid_timezone_raises(self) -> None:
        from zoneinfo import ZoneInfoNotFoundError

        with self.assertRaises(ZoneInfoNotFoundError):
            zoneinfo_get("Not/A/Real/Zone")


class TestZoneinfoAvailableTimezones(unittest.TestCase):
    def test_returns_set(self) -> None:
        tzs = zoneinfo_available_timezones()
        self.assertIsInstance(tzs, set)
        self.assertIn("UTC", tzs)


class TestZoneinfoResetTzpath(unittest.TestCase):
    def test_string_path_rejected(self) -> None:
        with self.assertRaises(TypeError):
            zoneinfo_reset_tzpath("/usr/share/zoneinfo")

    def test_non_string_entries_rejected(self) -> None:
        with self.assertRaises(TypeError):
            zoneinfo_reset_tzpath(["/usr/share/zoneinfo", 123])  # type: ignore[list-item]

    def test_non_iterable_rejected(self) -> None:
        with self.assertRaises(TypeError):
            zoneinfo_reset_tzpath(123)  # type: ignore[arg-type]

    def test_custom_path_then_default_restores_lookup(self) -> None:
        code = (
            "import sys\n"
            f"sys.path.insert(0, {os.getcwd()!r})\n"
            "from zoneinfo import ZoneInfo, ZoneInfoNotFoundError\n"
            "from zoneinfo_utils import zoneinfo_reset_tzpath\n"
            "zoneinfo_reset_tzpath(['/nonexistent/path'])\n"
            "try:\n"
            "    ZoneInfo('UTC')\n"
            "except ZoneInfoNotFoundError:\n"
            "    pass\n"
            "else:\n"
            "    raise SystemExit('UTC still available with custom path')\n"
            "zoneinfo_reset_tzpath()\n"
            "assert ZoneInfo('UTC').key == 'UTC'\n"
        )
        subprocess.run(
            [sys.executable, "-c", code],
            check=True,
            capture_output=True,
            text=True,
        )
