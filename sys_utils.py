"""Python runtime and system information utilities.

This module provides helpers for inspecting the Python interpreter and
runtime environment using only the standard library ``sys`` module.
It complements :mod:`os_utils`, which covers operating-system-level
information.
"""

from __future__ import annotations

import sys
from typing import Any, Callable, Dict, List, Optional

__all__: list[str] = [
    "exc_info",
    "get_argv",
    "get_executable",
    "get_frame_info",
    "get_path",
    "get_platform",
    "get_python_version",
    "get_python_version_string",
    "get_recursion_limit",
    "get_refcount",
    "getsizeof",
    "get_stderr_encoding",
    "get_stdin_encoding",
    "get_stdout_encoding",
    "getdefaultencoding",
    "getallocatedblocks",
    "get_int_max_str_digits",
    "set_int_max_str_digits",
    "getfilesystemencoding",
    "getfilesystemencodeerrors",
    "getprofile",
    "gettrace",
    "getswitchinterval",
    "is_finalizing",
    "is_interactive",
    "set_recursion_limit",
    "setswitchinterval",
    "settrace",
    "setprofile",
]


def get_python_version() -> Dict[str, Any]:
    """Return the Python interpreter version as a dictionary.

    Returns:
        Dictionary with keys ``major``, ``minor``, ``micro``,
        ``releaselevel``, and ``serial``.
    """
    version_info = sys.version_info
    return {
        "major": version_info.major,
        "minor": version_info.minor,
        "micro": version_info.micro,
        "releaselevel": version_info.releaselevel,
        "serial": version_info.serial,
    }


def get_python_version_string() -> str:
    """Return the full Python version string.

    Returns:
        The version string (e.g. ``"3.11.0 (main, ...)"``).
    """
    return sys.version


def get_executable() -> str:
    """Return the absolute path of the Python executable.

    Returns:
        The path to the running Python interpreter executable.
    """
    return sys.executable


def get_argv() -> List[str]:
    """Return the command-line arguments passed to the script.

    Returns:
        A list of command-line arguments. The first element is the
        script name (or empty when run interactively).
    """
    return list(sys.argv)


def get_platform() -> str:
    """Return the platform identifier.

    Returns:
        The platform string (e.g. ``"linux"``, ``"darwin"``,
        ``"win32"``).
    """
    return sys.platform


def get_path() -> List[str]:
    """Return a copy of the module search path.

    Returns:
        A list of directory strings searched when importing modules.
    """
    return list(sys.path)


def get_recursion_limit() -> int:
    """Return the current maximum recursion depth.

    Returns:
        The current recursion limit as an integer.
    """
    return sys.getrecursionlimit()


def set_recursion_limit(limit: int) -> None:
    """Set the maximum recursion depth.

    Args:
        limit: The new recursion limit. Must be a positive integer.

    Raises:
        TypeError: If ``limit`` is not an integer.
        ValueError: If ``limit`` is less than or equal to 0.
    """
    if not isinstance(limit, int) or isinstance(limit, bool):
        raise TypeError("limit must be an integer")
    if limit <= 0:
        raise ValueError("limit must be greater than 0")
    sys.setrecursionlimit(limit)


def get_stdout_encoding() -> Optional[str]:
    """Return the encoding of the standard output stream.

    Returns:
        The encoding name (e.g. ``"utf-8"``), or ``None`` if unavailable.
    """
    stdout = getattr(sys, "stdout", None)
    if stdout is None:
        return None
    return getattr(stdout, "encoding", None)


def get_stderr_encoding() -> Optional[str]:
    """Return the encoding of the standard error stream.

    Returns:
        The encoding name (e.g. ``"utf-8"``), or ``None`` if unavailable.
    """
    stderr = getattr(sys, "stderr", None)
    if stderr is None:
        return None
    return getattr(stderr, "encoding", None)


def get_stdin_encoding() -> Optional[str]:
    """Return the encoding of the standard input stream.

    Returns:
        The encoding name (e.g. ``"utf-8"``), or ``None`` if unavailable.
    """
    stdin = getattr(sys, "stdin", None)
    if stdin is None:
        return None
    return getattr(stdin, "encoding", None)


def getfilesystemencoding() -> str:
    """Return the encoding used to convert Unicode filenames to and from bytes.

    Delegates to :func:`sys.getfilesystemencoding`. This is the encoding Python
    uses to encode and decode filesystem paths and environment variables on the
    current platform.

    Returns:
        The filesystem encoding name (e.g. ``"utf-8"``).

    Examples:
        >>> encoding = getfilesystemencoding()
        >>> isinstance(encoding, str)
        True
        >>> len(encoding) > 0
        True
    """
    return sys.getfilesystemencoding()


def getfilesystemencodeerrors() -> str:
    """Return the error handler used for filesystem encoding conversions.

    Delegates to :func:`sys.getfilesystemencodeerrors`. This is the error
    handler applied when a filename cannot be decoded or encoded using the
    filesystem encoding returned by :func:`getfilesystemencoding`.

    Returns:
        The error handler name (e.g. ``"surrogateescape"``).

    Examples:
        >>> handler = getfilesystemencodeerrors()
        >>> isinstance(handler, str)
        True
        >>> len(handler) > 0
        True
    """
    return sys.getfilesystemencodeerrors()


def getdefaultencoding() -> str:
    """Return the default string encoding used by the Unicode implementation.

    Delegates to :func:`sys.getdefaultencoding`.

    Returns:
        The default encoding name (e.g. ``"utf-8"``).

    Examples:
        >>> encoding = getdefaultencoding()
        >>> isinstance(encoding, str)
        True
        >>> len(encoding) > 0
        True
    """
    return sys.getdefaultencoding()


def getallocatedblocks() -> int:
    """Return the number of currently allocated memory blocks.

    Delegates to :func:`sys.getallocatedblocks`.

    Returns:
        The number of currently allocated memory blocks.

    Examples:
        >>> blocks = getallocatedblocks()
        >>> isinstance(blocks, int)
        True
        >>> blocks >= 0
        True
    """
    return sys.getallocatedblocks()


def get_int_max_str_digits() -> int:
    """Return the maximum number of digits allowed in int-to-str conversion.

    Delegates to :func:`sys.get_int_max_str_digits`.

    Returns:
        The current limit (``0`` means unlimited).

    Examples:
        >>> limit = get_int_max_str_digits()
        >>> isinstance(limit, int)
        True
        >>> limit >= 0
        True
    """
    return sys.get_int_max_str_digits()


def set_int_max_str_digits(maxdigits: int) -> None:
    """Set the maximum number of digits allowed in int-to-str conversion.

    Delegates to :func:`sys.set_int_max_str_digits`. A value of ``0`` means
    unlimited. This is the inverse of :func:`get_int_max_str_digits`.

    Args:
        maxdigits: The new limit. Must be a non-negative integer (``0`` means
            unlimited).

    Returns:
        None.

    Raises:
        TypeError: If *maxdigits* is not an integer.
        ValueError: If *maxdigits* is negative.

    Examples:
        >>> original = get_int_max_str_digits()
        >>> try:
        ...     set_int_max_str_digits(1000)
        ...     limited = get_int_max_str_digits() == 1000
        ... finally:
        ...     set_int_max_str_digits(original)
        >>> limited
        True
    """
    if not isinstance(maxdigits, int) or isinstance(maxdigits, bool):
        raise TypeError("maxdigits must be an integer")
    if maxdigits < 0:
        raise ValueError("maxdigits must be non-negative")
    sys.set_int_max_str_digits(maxdigits)


def is_interactive() -> bool:
    """Return whether the interpreter is running in interactive mode.

    Returns:
        ``True`` when running in an interactive session, ``False``
        otherwise.
    """
    return hasattr(sys, "ps1") or hasattr(sys, "ps2")


def get_frame_info(depth: int = 0) -> Dict[str, Any]:
    """Return information about a stack frame.

    Args:
        depth: The number of frames to go back from the caller of this
            function. ``0`` refers to the caller of ``get_frame_info``.

    Returns:
        Dictionary with keys ``filename``, ``lineno``, ``function``,
        ``code_context``, and ``index``.

    Raises:
        TypeError: If ``depth`` is not an integer.
        ValueError: If ``depth`` is negative or beyond the available call
            stack.
    """
    if not isinstance(depth, int) or isinstance(depth, bool):
        raise TypeError("depth must be an integer")
    if depth < 0:
        raise ValueError("depth must be non-negative")

    frame = sys._getframe(depth + 1)
    try:
        return {
            "filename": frame.f_code.co_filename,
            "lineno": frame.f_lineno,
            "function": frame.f_code.co_name,
            "code_context": None,
            "index": None,
        }
    finally:
        del frame


def get_refcount(obj: Any) -> int:
    """Return the reference count of an object.

    Args:
        obj: The object whose reference count should be retrieved.

    Returns:
        The reference count as an integer. Note that the count returned
        includes the temporary reference created by the call itself.
    """
    return sys.getrefcount(obj)


def getsizeof(obj: Any, default: Optional[int] = 0) -> int:
    """Return the size of an object in bytes.

    Delegates to :func:`sys.getsizeof`, returning the memory footprint of
    *obj* in bytes. When *obj* does not support ``__sizeof__``, *default*
    is returned instead.

    Args:
        obj: The object whose size should be measured.
        default: Value returned when *obj* has no ``__sizeof__`` method
            (default: 0). Must be an integer or ``None``.

    Returns:
        The size of *obj* in bytes, or *default* when unsupported.

    Raises:
        TypeError: If *default* is not an integer or ``None``.

    Examples:
        >>> import sys
        >>> isinstance(getsizeof(42), int)
        True
        >>> getsizeof(42) >= 0
        True
        >>> getsizeof(42) == sys.getsizeof(42)
        True
        >>> isinstance(getsizeof("hello"), int)
        True
        >>> getsizeof("hello") == sys.getsizeof("hello")
        True
        >>> isinstance(getsizeof([1, 2, 3]), int)
        True
        >>> getsizeof([1, 2, 3]) == sys.getsizeof([1, 2, 3])
        True
        >>> getsizeof(object(), default=-1) == sys.getsizeof(object(), -1)
        True
    """
    if default is not None and (not isinstance(default, int) or isinstance(default, bool)):
        raise TypeError("default must be an int or None")
    return sys.getsizeof(obj, default)  # type: ignore[arg-type]


def exc_info() -> Optional[tuple]:
    """Return the exception information for the current exception.

    Delegates to :func:`sys.exc_info`. When no exception is being handled,
    returns ``(None, None, None)``.

    Returns:
        A tuple ``(type, value, traceback)`` describing the exception being
        handled, or ``(None, None, None)`` when no exception is active.

    Examples:
        >>> exc_info() == (None, None, None)
        True
        >>> try:
        ...     1 / 0
        ... except ZeroDivisionError:
        ...     exc_type, exc_value, _tb = exc_info()
        ...     issubclass(exc_type, ZeroDivisionError)
        True
        >>> exc_info() == (None, None, None)
        True
    """
    return sys.exc_info()


def settrace(func: Optional[Callable[..., Any]]) -> Optional[Callable[..., Any]]:
    """Set the system trace function and return the previous one.

    Delegates to :func:`sys.settrace`. When *func* is ``None`` tracing is
    disabled. The previously installed trace function is returned so callers
    can restore it later.

    Args:
        func: The trace function to install, or ``None`` to disable tracing.
            Must be callable or ``None``.

    Returns:
        The previous trace function, or ``None`` when none was installed.

    Raises:
        TypeError: If *func* is not callable and not ``None``.

    Examples:
        >>> def tracer(frame, event, arg):
        ...     return tracer
        >>> previous = gettrace()
        >>> try:
        ...     settrace(tracer)
        ...     installed = gettrace() is tracer
        ...     removed = settrace(None) is tracer
        ... finally:
        ...     settrace(previous)
        >>> installed
        True
        >>> removed
        True
        >>> gettrace() is previous
        True
    """
    if func is not None and not callable(func):
        raise TypeError("func must be callable or None")
    previous = sys.gettrace()
    sys.settrace(func)  # type: ignore[arg-type]
    return previous


def gettrace() -> Optional[Callable[..., Any]]:
    """Return the current system trace function.

    Delegates to :func:`sys.gettrace`.

    Returns:
        The installed trace function, or ``None`` when tracing is disabled.

    Examples:
        >>> gettrace() is None or callable(gettrace())
        True
    """
    return sys.gettrace()  # type: ignore[return-value]


def setprofile(func: Optional[Callable[..., Any]]) -> Optional[Callable[..., Any]]:
    """Set the system profile function and return the previous one.

    Delegates to :func:`sys.setprofile`. When *func* is ``None`` profiling is
    disabled. The previously installed profile function is returned so callers
    can restore it later.

    Args:
        func: The profile function to install, or ``None`` to disable
            profiling. Must be callable or ``None``.

    Returns:
        The previous profile function, or ``None`` when none was installed.

    Raises:
        TypeError: If *func* is not callable and not ``None``.
    """
    if func is not None and not callable(func):
        raise TypeError("func must be callable or None")
    previous = sys.getprofile()
    sys.setprofile(func)  # type: ignore[arg-type]
    return previous


def getprofile() -> Optional[Callable[..., Any]]:
    """Return the current system profile function.

    Delegates to :func:`sys.getprofile`.

    Returns:
        The installed profile function, or ``None`` when profiling is disabled.

    Examples:
        >>> getprofile() is None or callable(getprofile())
        True
    """
    return sys.getprofile()  # type: ignore[return-value]


def getswitchinterval() -> float:
    """Return the thread switch interval in seconds.

    Delegates to :func:`sys.getswitchinterval`. This is the ideal time slice
    allocated to each thread before the interpreter switches to another thread.

    Returns:
        The switch interval in seconds (typically 0.005, i.e. 5 ms).

    Examples:
        >>> interval = getswitchinterval()
        >>> isinstance(interval, float)
        True
        >>> interval > 0
        True
    """
    return sys.getswitchinterval()


def setswitchinterval(interval: float) -> None:
    """Set the thread switch interval in seconds.

    Delegates to :func:`sys.setswitchinterval`. The new interval applies to
    subsequent thread scheduling decisions.

    Args:
        interval: The desired switch interval in seconds. Must be a
            positive number (int or float).

    Raises:
        TypeError: If *interval* is not a number.
        ValueError: If *interval* is less than or equal to 0.

    Examples:
        >>> original = getswitchinterval()
        >>> try:
        ...     setswitchinterval(0.01)
        ...     changed = getswitchinterval() == 0.01
        ... finally:
        ...     setswitchinterval(original)
        >>> changed
        True
    """
    if not isinstance(interval, (int, float)) or isinstance(interval, bool):
        raise TypeError("interval must be a number")
    if interval <= 0:
        raise ValueError("interval must be greater than 0")
    sys.setswitchinterval(interval)


def is_finalizing() -> bool:
    """Return whether the Python interpreter is shutting down.

    Delegates to :func:`sys.is_finalizing`. This is useful for code in
    ``__del__`` methods or ``atexit`` handlers to detect if they are running
    during interpreter finalization, where some modules may already be
    unavailable.

    Returns:
        ``True`` if the interpreter is in the finalization phase, ``False``
        otherwise.

    Examples:
        >>> is_finalizing() in (True, False)
        True
    """
    return sys.is_finalizing()
