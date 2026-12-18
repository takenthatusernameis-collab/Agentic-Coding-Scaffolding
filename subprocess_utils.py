"""Subprocess utility functions.

This module provides helpers for running shell commands safely and
conveniently using the standard library ``subprocess`` module.
"""

from __future__ import annotations

import math
import subprocess
from typing import Any

__all__: list[str] = [
    "run_command",
    "check_output",
    "check_call",
    "call",
    "getoutput",
    "getstatusoutput",
    "list2cmdline",
]


def _require_timeout(value: object) -> float | None:
    """Return *value* when it is a finite number or None, else raise."""
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("timeout must be a number or None")
    if not math.isfinite(value):
        raise ValueError("timeout must be finite")
    return float(value)


def run_command(
    cmd: list[str] | str,
    *,
    capture_output: bool = False,
    text: bool = True,
    check: bool = False,
    timeout: float | None = None,
    **kwargs: Any,
) -> subprocess.CompletedProcess[Any]:
    """Run a command using ``subprocess.run``.

    Args:
        cmd: Command to execute as a list of strings or a shell command string.
        capture_output: Whether to capture stdout/stderr.
        text: Whether to return output as text (str) or bytes.
        check: Whether to raise CalledProcessError on non-zero exit.
        timeout: Optional timeout in seconds.
        **kwargs: Additional arguments passed to subprocess.run.

    Returns:
        A CompletedProcess instance.

    Raises:
        subprocess.CalledProcessError: If check=True and return code is non-zero.
        subprocess.TimeoutExpired: If the command times out.
        TypeError: If cmd is not a string or list, or timeout is not a number or None.
        ValueError: If timeout is finite but too large for the platform to
            represent (a finite value such as ``1e300`` would otherwise leak an
            opaque ``OverflowError`` from the C layer).
    """
    if not isinstance(cmd, (str, list)):
        raise TypeError("cmd must be a string or list of strings")
    validated_timeout = _require_timeout(timeout)
    try:
        return subprocess.run(
            cmd,
            capture_output=capture_output,
            text=text,
            check=check,
            timeout=validated_timeout,
            **kwargs,
        )
    except OverflowError as exc:
        raise ValueError("timeout is too large to represent as a timeout") from exc


def check_output(
    cmd: list[str] | str,
    *,
    text: bool = True,
    timeout: float | None = None,
    **kwargs: Any,
) -> Any:
    """Run a command and return its stdout.

    Args:
        cmd: Command to execute.
        text: Whether to return output as text (str) or bytes.
        timeout: Optional timeout in seconds.
        **kwargs: Additional arguments passed to subprocess.check_output.

    Returns:
        The command's stdout.

    Raises:
        subprocess.CalledProcessError: If return code is non-zero.
        subprocess.TimeoutExpired: If the command times out.
        TypeError: If cmd is not a string or list, or timeout is not a number or None.
        ValueError: If timeout is finite but too large for the platform to
            represent (a finite value such as ``1e300`` would otherwise leak an
            opaque ``OverflowError`` from the C layer).
    """
    if not isinstance(cmd, (str, list)):
        raise TypeError("cmd must be a string or list of strings")
    validated_timeout = _require_timeout(timeout)
    try:
        return subprocess.check_output(cmd, text=text, timeout=validated_timeout, **kwargs)
    except OverflowError as exc:
        raise ValueError("timeout is too large to represent as a timeout") from exc


def check_call(
    cmd: list[str] | str,
    *,
    timeout: float | None = None,
    **kwargs: Any,
) -> int:
    """Run a command and return the exit code (0 on success).

    Args:
        cmd: Command to execute.
        timeout: Optional timeout in seconds.
        **kwargs: Additional arguments passed to subprocess.check_call.

    Returns:
        The exit code of the command.

    Raises:
        subprocess.CalledProcessError: If return code is non-zero.
        subprocess.TimeoutExpired: If the command times out.
        TypeError: If cmd is not a string or list, or timeout is not a number or None.
        ValueError: If timeout is finite but too large for the platform to
            represent (a finite value such as ``1e300`` would otherwise leak an
            opaque ``OverflowError`` from the C layer).
    """
    if not isinstance(cmd, (str, list)):
        raise TypeError("cmd must be a string or list of strings")
    validated_timeout = _require_timeout(timeout)
    try:
        return subprocess.check_call(cmd, timeout=validated_timeout, **kwargs)
    except OverflowError as exc:
        raise ValueError("timeout is too large to represent as a timeout") from exc


def call(
    cmd: list[str] | str,
    *,
    timeout: float | None = None,
    **kwargs: Any,
) -> int:
    """Run a command and return the exit code.

    Delegates to :func:`subprocess.call`. Unlike :func:`check_call`, this does
    not raise an exception on non-zero exit codes.

    Args:
        cmd: Command to execute as a list of strings or a shell command string.
        timeout: Optional timeout in seconds.
        **kwargs: Additional arguments passed to subprocess.call.

    Returns:
        The exit code of the command.

    Raises:
        subprocess.TimeoutExpired: If the command times out.
        TypeError: If cmd is not a string or list, or timeout is not a number or None.
        ValueError: If timeout is finite but too large for the platform to
            represent.

    Examples:
        >>> call(["true"])
        0
        >>> call(["false"])
        1
        >>> call(123)  # type: ignore[arg-type]
        Traceback (most recent call last):
        ...
        TypeError: cmd must be a string or list of strings
    """
    if not isinstance(cmd, (str, list)):
        raise TypeError("cmd must be a string or list of strings")
    validated_timeout = _require_timeout(timeout)
    try:
        return subprocess.call(cmd, timeout=validated_timeout, **kwargs)
    except OverflowError as exc:
        raise ValueError("timeout is too large to represent as a timeout") from exc


def getoutput(cmd: str) -> str:
    """Run a shell command and return its stdout as a string.

    Delegates to :func:`subprocess.getoutput`. This runs the command through
    the shell and returns the captured stdout (trailing newline stripped).
    stderr is redirected to stdout.

    Args:
        cmd: The shell command to execute.

    Returns:
        The command's stdout as a string (trailing newline removed).

    Raises:
        TypeError: If cmd is not a string.

    Examples:
        >>> getoutput("echo hello")
        'hello'
        >>> getoutput(123)  # type: ignore[arg-type]
        Traceback (most recent call last):
        ...
        TypeError: cmd must be a string
    """
    if not isinstance(cmd, str):
        raise TypeError("cmd must be a string")
    return subprocess.getoutput(cmd)


def getstatusoutput(cmd: str) -> tuple[int, str]:
    """Run a shell command and return ``(exit_code, stdout)``.

    Delegates to :func:`subprocess.getstatusoutput`. This runs the command
    through the shell and returns a tuple of the exit code and the captured
    stdout (trailing newline stripped). stderr is redirected to stdout.

    Args:
        cmd: The shell command to execute.

    Returns:
        A tuple of ``(exit_code, stdout)`` where stdout has its trailing
        newline removed.

    Raises:
        TypeError: If cmd is not a string.

    Examples:
        >>> code, out = getstatusoutput("echo hello")
        >>> code
        0
        >>> out
        'hello'
        >>> getstatusoutput(123)  # type: ignore[arg-type]
        Traceback (most recent call last):
        ...
        TypeError: cmd must be a string
    """
    if not isinstance(cmd, str):
        raise TypeError("cmd must be a string")
    return subprocess.getstatusoutput(cmd)


def list2cmdline(seq: list[str]) -> str:
    """Convert a sequence of arguments into a Windows command line string.

    Delegates to :func:`subprocess.list2cmdline`. This implements the
    Microsoft C runtime command line quoting rules, which are used by
    :func:`subprocess.Popen` on Windows when the command is a sequence.

    Args:
        seq: A sequence of strings representing command arguments.

    Returns:
        A single string suitable for use as a Windows command line.

    Raises:
        TypeError: If seq is not a list, or any element is not a string.

    Examples:
        >>> list2cmdline(["echo", "hello world"])
        'echo "hello world"'
        >>> list2cmdline(["simple"])
        'simple'
        >>> list2cmdline(123)  # type: ignore[arg-type]
        Traceback (most recent call last):
        ...
        TypeError: seq must be a list of strings
        >>> list2cmdline(["a", 1])  # type: ignore[list-item]
        Traceback (most recent call last):
        ...
        TypeError: seq must be a list of strings
    """
    if not isinstance(seq, list):
        raise TypeError("seq must be a list of strings")
    for item in seq:
        if not isinstance(item, str):
            raise TypeError("seq must be a list of strings")
    return subprocess.list2cmdline(seq)
