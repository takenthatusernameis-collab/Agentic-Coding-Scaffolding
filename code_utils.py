"""Utilities for Python interactive console support (wrapping :mod:`code`)."""

import code as _code
import contextlib
import io

__all__ = [
    "compile_command",
    "console_class",
    "interact",
    "interpreter_class",
    "is_complete",
    "run_source",
]


def interact(banner=None, readfunc=None, local=None, exitmsg=None):
    """Run an interactive console (wrapping ``code.interact``)."""
    return _code.interact(banner=banner, readfunc=readfunc, local=local, exitmsg=exitmsg)


def compile_command(source, filename="<input>", symbol="single"):
    """Compile a command (wrapping ``code.compile_command``)."""
    if not isinstance(source, str):
        raise TypeError("source must be a str")
    if not isinstance(filename, str):
        raise TypeError("filename must be a str")
    if symbol not in ("single", "exec", "eval"):
        raise ValueError("symbol must be one of 'single', 'exec', 'eval'")
    return _code.compile_command(source, filename=filename, symbol=symbol)


def console_class():
    """Return the ``InteractiveConsole`` class."""
    return _code.InteractiveConsole


def interpreter_class():
    """Return the ``InteractiveInterpreter`` class."""
    return _code.InteractiveInterpreter


def is_complete(source):
    """Return ``True`` if *source* is a complete Python command."""
    if not isinstance(source, str):
        raise TypeError("source must be a str")
    try:
        return _code.compile_command(source) is not None
    except (SyntaxError, OverflowError):
        return False


def run_source(source, locals=None, filename="<input>"):
    """Execute *source* in an :class:`code.InteractiveConsole` and capture stdout.

    Wraps :class:`code.InteractiveConsole` so callers can run a snippet of
    Python source in an isolated namespace and capture whatever it prints to
    stdout without starting an interactive session. The console's ``locals``
    default to an empty namespace unless *locals* is provided.

    Args:
        source: The Python source to execute.
        locals: Optional local namespace in which to execute *source*.
        filename: The filename attributed to *source* in tracebacks.

    Returns:
        A tuple ``(output, more)`` where *output* is the text printed to
        stdout while running *source*, and *more`` is ``True`` when *source*
        is incomplete and more input is needed.

    Raises:
        TypeError: If *source* is not a str.

    Examples:
        >>> output, more = run_source("print(42)")
        >>> output.strip()
        '42'
        >>> more
        False
        >>> ns = {}
        >>> output, more = run_source("x = 1", ns)
        >>> output
        ''
        >>> ns["x"]
        1
    """
    if not isinstance(source, str):
        raise TypeError("source must be a str")
    namespace = locals if locals is not None else {}
    console = _code.InteractiveConsole(locals=namespace)
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        more = console.runsource(source, filename=filename)
    return buffer.getvalue(), more
