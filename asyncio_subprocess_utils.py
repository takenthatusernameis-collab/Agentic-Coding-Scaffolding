"""Utilities wrapping the standard library :mod:`asyncio.subprocess` module.

:mod:`asyncio.subprocess` lets programs spawn and communicate with child
processes asynchronously. This module re-exports the process building blocks
(:class:`~asyncio.subprocess.Process`, :data:`~asyncio.subprocess.PIPE`,
:data:`~asyncio.subprocess.STDOUT`, :data:`~asyncio.subprocess.DEVNULL`) and
adds validated helpers for the common "run a command and capture its output"
idiom, so mistakes fail fast with a clear :class:`TypeError` or
:class:`ValueError` instead of deep inside the standard library.

The convenience helpers :func:`run_subprocess`, :func:`run_shell`, and
:func:`read_subprocess_output` are synchronous: each runs an
:mod:`asyncio.subprocess` coroutine through :func:`asyncio.run`, so they can be
called from plain (non-async) code. The lower-level :func:`create_subprocess_exec`
and :func:`create_subprocess_shell` are asynchronous and return a live
:class:`~asyncio.subprocess.Process`.
"""

from __future__ import annotations

import asyncio
import math
from asyncio.subprocess import (
    DEVNULL,
    PIPE,
    STDOUT,
    Process,
)
from asyncio.subprocess import (
    create_subprocess_exec as _create_subprocess_exec,
)
from asyncio.subprocess import (
    create_subprocess_shell as _create_subprocess_shell,
)
from typing import Iterable, cast

__all__ = [
    "DEVNULL",
    "PIPE",
    "Process",
    "STDOUT",
    "create_subprocess_exec",
    "create_subprocess_shell",
    "read_subprocess_output",
    "run_shell",
    "run_subprocess",
]


def _require_str(name: str, value: object) -> str:
    """Return *value* as a ``str`` or raise :class:`TypeError`."""
    if not isinstance(value, str):
        raise TypeError(f"{name} must be a string")
    return value


def _require_non_empty_str(name: str, value: object) -> str:
    """Return *value* as a non-empty ``str`` or raise :class:`TypeError`/`ValueError`."""
    result = _require_str(name, value)
    if not result:
        raise ValueError(f"{name} must not be empty")
    return result


def _require_command(name: str, value: object) -> list[str]:
    """Return *value* as a non-empty list of argument strings.

    A bare ``str`` is rejected: a command is a sequence of arguments, not a
    shell command line. Use :func:`run_shell` for shell command lines.
    """
    if isinstance(value, str):
        raise TypeError(f"{name} must be a list of argument strings, not a bare string")
    try:
        args = list(cast(Iterable[str], value))
    except TypeError:
        raise TypeError(f"{name} must be a list of argument strings")
    for index, arg in enumerate(args):
        if not isinstance(arg, str):
            raise TypeError(f"{name}[{index}] must be a string")
    if not args:
        raise ValueError(f"{name} must not be empty")
    return args


def _require_optional_timeout(name: str, value: object) -> float | None:
    """Return *value* as a finite non-negative number or ``None``."""
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be a number or None")
    if not math.isfinite(value):
        raise ValueError(f"{name} must be finite")
    if value < 0:
        raise ValueError(f"{name} must be non-negative")
    return float(value)


async def _run(command_or_args: object, shell: bool, timeout: float | None) -> tuple[int, str, str]:
    """Run *command_or_args* and return ``(returncode, stdout, stderr)`` as text."""
    if shell:
        proc = await _create_subprocess_shell(
            cast(str, command_or_args),
            stdin=PIPE,
            stdout=PIPE,
            stderr=PIPE,
        )
    else:
        proc = await _create_subprocess_exec(
            *cast(Iterable[str], command_or_args),
            stdin=PIPE,
            stdout=PIPE,
            stderr=PIPE,
        )
    try:
        stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=timeout)
    except asyncio.TimeoutError:
        proc.kill()
        await proc.wait()
        raise
    return cast(int, proc.returncode), stdout.decode(), stderr.decode()


def run_subprocess(
    command: Iterable[str], *, timeout: float | None = None
) -> tuple[int, str, str]:
    """Run *command* and return ``(returncode, stdout, stderr)`` as text.

    *command* is a non-empty list of argument strings; a bare string is
    rejected (use :func:`run_shell` for shell command lines). *timeout*,
    when given, is a finite non-negative number of seconds; exceeding it kills
    the process and raises :class:`~asyncio.TimeoutError`.

    >>> code, out, err = run_subprocess(["true"])
    >>> code
    0
    >>> out
    ''
    >>> err
    ''
    >>> code, out, err = run_subprocess(["echo", "hello"])
    >>> code
    0
    >>> out.strip()
    'hello'
    >>> err
    ''
    """
    args = _require_command("command", command)
    timeout = _require_optional_timeout("timeout", timeout)
    return asyncio.run(_run(args, shell=False, timeout=timeout))


def run_shell(command: str, *, timeout: float | None = None) -> tuple[int, str, str]:
    """Run *command* through the shell and return ``(returncode, stdout, stderr)``.

    >>> code, out, err = run_shell("true")
    >>> code
    0
    >>> out
    ''
    >>> err
    ''
    """
    _require_non_empty_str("command", command)
    timeout = _require_optional_timeout("timeout", timeout)
    return asyncio.run(_run(command, shell=True, timeout=timeout))


def read_subprocess_output(
    command: Iterable[str], *, timeout: float | None = None
) -> str:
    """Run *command* and return its stdout as text.

    >>> read_subprocess_output(["echo", "hello"]).strip()
    'hello'
    >>> read_subprocess_output(["true"])
    ''
    """
    _code, out, _err = run_subprocess(command, timeout=timeout)
    return out


async def create_subprocess_exec(
    *args: str,
    stdin: int = PIPE,
    stdout: int = PIPE,
    stderr: int = PIPE,
) -> Process:
    """Spawn *args* as a subprocess and return its :class:`~asyncio.subprocess.Process`.

    Each positional argument is validated to be a string before the standard
    library is reached; at least one argument is required.
    """
    for index, arg in enumerate(args):
        if not isinstance(arg, str):
            raise TypeError(f"args[{index}] must be a string")
    if not args:
        raise ValueError("at least one program argument is required")
    return await _create_subprocess_exec(*args, stdin=stdin, stdout=stdout, stderr=stderr)


async def create_subprocess_shell(
    command: str,
    stdin: int = PIPE,
    stdout: int = PIPE,
    stderr: int = PIPE,
) -> Process:
    """Spawn *command* through the shell and return its :class:`~asyncio.subprocess.Process`.

    *command* must be a non-empty string.
    """
    _require_non_empty_str("command", command)
    return await _create_subprocess_shell(command, stdin=stdin, stdout=stdout, stderr=stderr)


if __name__ == "__main__":
    import doctest

    doctest.testmod()
