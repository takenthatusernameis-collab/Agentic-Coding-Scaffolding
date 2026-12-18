"""Tests for subprocess_utils module."""

from __future__ import annotations

import subprocess
import unittest

from subprocess_utils import (
    call,
    check_call,
    check_output,
    getoutput,
    getstatusoutput,
    list2cmdline,
    run_command,
)


class TestRunCommand(unittest.TestCase):
    def test_run_command_echo(self) -> None:
        result = run_command(["echo", "hello"], capture_output=True)
        self.assertEqual(result.returncode, 0)
        self.assertTrue(hasattr(result.stdout, "strip"))
        if isinstance(result.stdout, str):
            self.assertEqual(result.stdout.strip(), "hello")

    def test_run_command_check_true_success(self) -> None:
        result = run_command(["true"], check=True)
        self.assertEqual(result.returncode, 0)

    def test_run_command_check_true_failure(self) -> None:
        with self.assertRaises(subprocess.CalledProcessError):
            run_command(["false"], check=True)

    def test_run_command_invalid_type(self) -> None:
        with self.assertRaises(TypeError):
            run_command(123)  # type: ignore[arg-type]

    def test_run_command_rejects_bool_timeout(self) -> None:
        with self.assertRaises(TypeError):
            run_command(["true"], timeout=True)  # type: ignore[arg-type]

    def test_run_command_rejects_non_finite_timeout(self) -> None:
        with self.assertRaises(ValueError):
            run_command(["true"], timeout=float("nan"))  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            run_command(["true"], timeout=float("inf"))  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            run_command(["true"], timeout=float("-inf"))  # type: ignore[arg-type]


class TestCheckOutput(unittest.TestCase):
    def test_check_output_echo(self) -> None:
        output = check_output(["echo", "test"], text=True)
        if isinstance(output, str):
            self.assertEqual(output.strip(), "test")

    def test_check_output_failure(self) -> None:
        with self.assertRaises(subprocess.CalledProcessError):
            check_output(["false"])

    def test_check_output_invalid_type(self) -> None:
        with self.assertRaises(TypeError):
            check_output(123)  # type: ignore[arg-type]

    def test_check_output_rejects_bool_timeout(self) -> None:
        with self.assertRaises(TypeError):
            check_output(["true"], timeout=True)  # type: ignore[arg-type]

    def test_check_output_rejects_non_finite_timeout(self) -> None:
        with self.assertRaises(ValueError):
            check_output(["true"], timeout=float("nan"))  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            check_output(["true"], timeout=float("inf"))  # type: ignore[arg-type]


class TestCheckCall(unittest.TestCase):
    def test_check_call_success(self) -> None:
        returncode = check_call(["true"])
        self.assertEqual(returncode, 0)

    def test_check_call_failure(self) -> None:
        with self.assertRaises(subprocess.CalledProcessError):
            check_call(["false"])

    def test_check_call_invalid_type(self) -> None:
        with self.assertRaises(TypeError):
            check_call(123)  # type: ignore[arg-type]

    def test_check_call_rejects_bool_timeout(self) -> None:
        with self.assertRaises(TypeError):
            check_call(["true"], timeout=True)  # type: ignore[arg-type]

    def test_check_call_rejects_non_finite_timeout(self) -> None:
        with self.assertRaises(ValueError):
            check_call(["true"], timeout=float("nan"))  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            check_call(["true"], timeout=float("-inf"))  # type: ignore[arg-type]


class TestCall(unittest.TestCase):
    def test_call_success(self) -> None:
        returncode = call(["true"])
        self.assertEqual(returncode, 0)

    def test_call_failure(self) -> None:
        returncode = call(["false"])
        self.assertEqual(returncode, 1)

    def test_call_invalid_type(self) -> None:
        with self.assertRaises(TypeError):
            call(123)  # type: ignore[arg-type]

    def test_call_rejects_bool_timeout(self) -> None:
        with self.assertRaises(TypeError):
            call(["true"], timeout=True)  # type: ignore[arg-type]

    def test_call_rejects_non_finite_timeout(self) -> None:
        with self.assertRaises(ValueError):
            call(["true"], timeout=float("nan"))  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            call(["true"], timeout=float("inf"))  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            call(["true"], timeout=float("-inf"))  # type: ignore[arg-type]


class TestGetOutput(unittest.TestCase):
    def test_getoutput_basic(self) -> None:
        output = getoutput("echo hello")
        self.assertEqual(output, "hello")

    def test_getoutput_invalid_type(self) -> None:
        with self.assertRaises(TypeError):
            getoutput(123)  # type: ignore[arg-type]


class TestGetStatusOutput(unittest.TestCase):
    def test_getstatusoutput_success(self) -> None:
        code, output = getstatusoutput("echo hello")
        self.assertEqual(code, 0)
        self.assertEqual(output, "hello")

    def test_getstatusoutput_failure(self) -> None:
        code, output = getstatusoutput("false")
        self.assertEqual(code, 1)
        self.assertEqual(output, "")

    def test_getstatusoutput_invalid_type(self) -> None:
        with self.assertRaises(TypeError):
            getstatusoutput(123)  # type: ignore[arg-type]


class TestList2Cmdline(unittest.TestCase):
    def test_list2cmdline_simple(self) -> None:
        self.assertEqual(list2cmdline(["echo", "hello world"]), 'echo "hello world"')

    def test_list2cmdline_single(self) -> None:
        self.assertEqual(list2cmdline(["simple"]), "simple")

    def test_list2cmdline_invalid_type(self) -> None:
        with self.assertRaises(TypeError):
            list2cmdline(123)  # type: ignore[arg-type]

    def test_list2cmdline_invalid_item_type(self) -> None:
        with self.assertRaises(TypeError):
            list2cmdline(["a", 1])  # type: ignore[list-item]


class TestTimeoutRange(unittest.TestCase):
    """A finite but too-large timeout must raise a clear ValueError.

    A value such as ``1e300`` is finite and positive, so it passes the
    finiteness check, but it is too large for the platform C time type.  When
    the call captures output (the pipe path) the value reaches the C layer and
    raises an opaque ``OverflowError``; the wrappers convert it to ValueError.
    """

    def test_run_command_rejects_too_large_finite_timeout(self) -> None:
        with self.assertRaises(ValueError):
            run_command(["true"], capture_output=True, timeout=1e300)  # type: ignore[arg-type]

    def test_check_output_rejects_too_large_finite_timeout(self) -> None:
        with self.assertRaises(ValueError):
            check_output(["true"], timeout=1e300)  # type: ignore[arg-type]

    def test_check_call_too_large_finite_timeout_does_not_overflow(self) -> None:
        # check_call uses the no-pipe wait() path, which does not overflow; a
        # huge finite timeout simply behaves as no timeout and the command runs.
        returncode = check_call(["true"], timeout=1e300)  # type: ignore[arg-type]
        self.assertEqual(returncode, 0)


if __name__ == "__main__":
    unittest.main()
