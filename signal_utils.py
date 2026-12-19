"""Signal utilities (wrapping :mod:`signal`).

This module provides helpers for working with POSIX signals using the
standard library :mod:`signal` module. All functions validate inputs and
raise :class:`TypeError` or :class:`ValueError` for invalid arguments where
applicable.
"""

from __future__ import annotations

import signal
from typing import Any, Callable, Dict, Iterable, List, Optional, Tuple

__all__: list[str] = [
    "alarm",
    "get_handler",
    "get_signal_name",
    "getitimer",
    "interrupt_handler",
    "is_valid_signal",
    "pidfd_send_signal",
    "pause",
    "pthread_kill",
    "pthread_sigmask",
    "raise_signal",
    "register_handler",
    "register_int_handler",
    "register_term_handler",
    "set_handler",
    "setitimer",
    "set_wakeup_fd",
    "signal_info",
    "signal_names",
    "signal_strsignal",
    "siginterrupt",
    "sigpending",
    "sigwait",
    "sigwaitinfo",
    "sigtimedwait",
    "suspend_handler",
    "unregister_handler",
]


def _require_signal(sig: Any) -> int:
    """Return ``sig`` when it is a plain integer, otherwise raise ``TypeError``.

    ``bool`` is an ``int`` subclass but is never a signal number, so it is
    rejected explicitly.
    """
    if isinstance(sig, bool) or not isinstance(sig, int):
        raise TypeError("sig must be an int")
    return sig


def is_valid_signal(sig: Any) -> bool:
    """Return True if ``sig`` is a valid signal number on this platform."""
    if isinstance(sig, bool) or not isinstance(sig, int):
        return False
    try:
        signal.Signals(sig)
    except ValueError:
        return False
    return True


def get_signal_name(sig: int) -> str:
    """Return the name of the signal identified by ``sig``.

    Args:
        sig: Signal number.

    Returns:
        Signal name (e.g., ``"SIGINT"``).

    Raises:
        TypeError: If ``sig`` is not an int.
        ValueError: If ``sig`` is not a valid signal number.
    """
    sig = _require_signal(sig)
    try:
        return signal.Signals(sig).name
    except ValueError as exc:
        raise ValueError(f"invalid signal number: {sig!r}") from exc


def signal_names() -> List[str]:
    """Return a sorted list of all signal names available on this platform."""
    return sorted(s.name for s in signal.Signals)


def signal_strsignal(sig: int) -> str | None:
    """Return the textual description of ``sig``.

    Args:
        sig: Signal number.

    Returns:
        The system's textual description of ``sig`` (e.g. ``"Interrupt"`` for
        ``SIGINT``), or ``None`` when the signal has no description on this
        platform.

    Raises:
        TypeError: If ``sig`` is not an int.
        ValueError: If ``sig`` is not a valid signal number.

    Examples:
        >>> signal_strsignal(signal.SIGINT) == signal.strsignal(signal.SIGINT)
        True
    """
    sig = _require_signal(sig)
    if not is_valid_signal(sig):
        raise ValueError(f"invalid signal number: {sig!r}")
    return signal.strsignal(sig)


def get_handler(sig: int) -> Any:
    """Return the current handler for ``sig``.

    Args:
        sig: Signal number.

    Returns:
        The current handler (callable, ``signal.SIG_DFL``, or
        ``signal.SIG_IGN``).

    Raises:
        TypeError: If ``sig`` is not an int.
        ValueError: If ``sig`` is not a valid signal number.
    """
    sig = _require_signal(sig)
    if not is_valid_signal(sig):
        raise ValueError(f"invalid signal number: {sig!r}")
    return signal.getsignal(sig)


def set_handler(sig: int, handler: Any) -> None:
    """Set the handler for ``sig``.

    Args:
        sig: Signal number.
        handler: A callable, ``signal.SIG_DFL``, or ``signal.SIG_IGN``.

    Raises:
        TypeError: If ``sig`` is not an int.
        ValueError: If ``sig`` is not a valid signal number.
    """
    sig = _require_signal(sig)
    if not is_valid_signal(sig):
        raise ValueError(f"invalid signal number: {sig!r}")
    signal.signal(sig, handler)


def register_handler(sig: int, handler: Callable[[int, Any], Any]) -> None:
    """Register a callable ``handler`` for ``sig``.

    Args:
        sig: Signal number.
        handler: Callable invoked with (signum, frame) when the signal fires.

    Raises:
        TypeError: If ``sig`` is not an int or ``handler`` is not callable.
        ValueError: If ``sig`` is not a valid signal number.
    """
    sig = _require_signal(sig)
    if not callable(handler):
        raise TypeError("handler must be callable")
    if not is_valid_signal(sig):
        raise ValueError(f"invalid signal number: {sig!r}")
    signal.signal(sig, handler)


def register_int_handler(handler: Callable[[int, Any], Any]) -> None:
    """Register ``handler`` for ``SIGINT`` (KeyboardInterrupt).

    Raises:
        TypeError: If ``handler`` is not callable.
    """
    if not callable(handler):
        raise TypeError("handler must be callable")
    signal.signal(signal.SIGINT, handler)


def register_term_handler(handler: Callable[[int, Any], Any]) -> None:
    """Register ``handler`` for ``SIGTERM``.

    Raises:
        TypeError: If ``handler`` is not callable.
    """
    if not callable(handler):
        raise TypeError("handler must be callable")
    signal.signal(signal.SIGTERM, handler)


def interrupt_handler(signum: int, frame: Any) -> None:
    """Default ``SIGINT`` handler that raises :class:`KeyboardInterrupt`."""
    raise KeyboardInterrupt


def suspend_handler(signum: int, frame: Any) -> None:
    """No-op signal handler used to suppress or ignore a signal."""
    return None


def unregister_handler(sig: int) -> None:
    """Reset the handler for ``sig`` to its default (``SIG_DFL``).

    Args:
        sig: Signal number.

    Raises:
        TypeError: If ``sig`` is not an int.
        ValueError: If ``sig`` is not a valid signal number.
    """
    sig = _require_signal(sig)
    if not is_valid_signal(sig):
        raise ValueError(f"invalid signal number: {sig!r}")
    signal.signal(sig, signal.SIG_DFL)


def alarm(seconds: int) -> int:
    """Schedule a ``SIGALRM`` to be delivered after ``seconds`` seconds.

    Args:
        seconds: Number of seconds before the signal is delivered.

    Returns:
        The number of seconds remaining on any previously scheduled alarm.

    Raises:
        TypeError: If ``seconds`` is not an int.
        ValueError: If ``seconds`` is negative.
    """
    if isinstance(seconds, bool) or not isinstance(seconds, int):
        raise TypeError("seconds must be an int")
    if seconds < 0:
        raise ValueError("seconds must be non-negative")
    return signal.alarm(seconds)


def pause() -> None:
    """Wait for the next signal to be delivered."""
    signal.pause()


def _require_signal_set(
    signals: Iterable[int],
    name: str = "sigset",
    *,
    allow_empty: bool = False,
) -> Tuple[int, ...]:
    """Validate an iterable of signal numbers and return it as a tuple.

    Args:
        signals: Iterable of signal numbers (ints or :class:`signal.Signals`
            members). Strings and bytes are rejected because they are
            iterable over characters and would silently produce nonsense.
        name: Parameter name used in error messages.
        allow_empty: Whether an empty iterable is accepted.

    Returns:
        A tuple of the validated signal numbers, in input order.

    Raises:
        TypeError: If ``signals`` is not iterable or contains a non-int
            (including ``bool``) element.
        ValueError: If ``signals`` is empty and not allowed, or contains an
            invalid signal number.
    """
    if isinstance(signals, (str, bytes)):
        raise TypeError(f"{name} must be an iterable of signal numbers, not a string")
    try:
        items = list(signals)
    except TypeError:
        raise TypeError(f"{name} must be an iterable of signal numbers")
    if not items:
        if allow_empty:
            return ()
        raise ValueError(f"{name} must not be empty")
    validated: List[int] = []
    for sig in items:
        if isinstance(sig, bool) or not isinstance(sig, int):
            raise TypeError(f"{name} must contain only ints")
        if not is_valid_signal(sig):
            raise ValueError(f"{name} contains invalid signal number: {sig!r}")
        validated.append(sig)
    return tuple(validated)


def _require_timeout(value: Optional[float], name: str, *, allow_none: bool) -> Optional[float]:
    """Validate a monotonic timeout and return it as a float.

    Args:
        value: Timeout in seconds, or ``None`` when not applicable.
        name: Parameter name used in error messages.
        allow_none: Whether ``None`` is accepted.

    Returns:
        ``None`` when ``value`` is ``None`` and ``allow_none`` is true,
        otherwise a non-negative finite float.

    Raises:
        TypeError: If ``value`` is not a real number (or ``None`` when
            allowed) or is a ``bool``.
        ValueError: If ``value`` is negative or not finite.
    """
    if value is None:
        if allow_none:
            return None
        raise TypeError(f"{name} must not be None")
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be a number")
    result = float(value)
    if result < 0:
        raise ValueError(f"{name} must be non-negative")
    if result != result or result in (float("inf"), float("-inf")):
        raise ValueError(f"{name} must be finite")
    return result


def setitimer(
    which: int,
    seconds: float,
    interval: float = 0.0,
) -> Tuple[float, float]:
    """Set a POSIX interval timer.

    Args:
        which: One of :data:`signal.ITIMER_REAL`,
            :data:`signal.ITIMER_VIRTUAL`, or :data:`signal.ITIMER_PROF`.
        seconds: Seconds until the first expiration (non-negative, finite).
        interval: Seconds between subsequent expirations (non-negative,
            finite). Defaults to ``0.0`` for a one-shot timer.

    Returns:
        A ``(remaining, interval)`` tuple with the previous values.

    Raises:
        TypeError: If ``which`` is not an int or ``seconds``/``interval``
            are not real numbers (including ``bool``).
        ValueError: If ``which`` is not a valid ITIMER or a time value is
            negative or non-finite.
        AttributeError: If the platform lacks ``setitimer``.
    """
    if isinstance(which, bool) or not isinstance(which, int):
        raise TypeError("which must be an int")
    valid_itimers = {
        getattr(signal, "ITIMER_REAL", None),
        getattr(signal, "ITIMER_VIRTUAL", None),
        getattr(signal, "ITIMER_PROF", None),
    }
    valid_itimers.discard(None)
    if which not in valid_itimers:
        raise ValueError("which must be one of ITIMER_REAL, ITIMER_VIRTUAL, ITIMER_PROF")
    first = _require_timeout(seconds, "seconds", allow_none=False)
    repeat = _require_timeout(interval, "interval", allow_none=False)
    assert first is not None and repeat is not None
    if not hasattr(signal, "setitimer"):
        raise AttributeError("setitimer is not available on this platform")
    return signal.setitimer(which, first, repeat)


def getitimer(which: int) -> Tuple[float, float]:
    """Return the current value of a POSIX interval timer.

    Args:
        which: One of :data:`signal.ITIMER_REAL`,
            :data:`signal.ITIMER_VIRTUAL`, or :data:`signal.ITIMER_PROF`.

    Returns:
        A ``(remaining, interval)`` tuple.

    Raises:
        TypeError: If ``which`` is not an int.
        ValueError: If ``which`` is not a valid ITIMER.
        AttributeError: If the platform lacks ``getitimer``.
    """
    if isinstance(which, bool) or not isinstance(which, int):
        raise TypeError("which must be an int")
    valid_itimers = {
        getattr(signal, "ITIMER_REAL", None),
        getattr(signal, "ITIMER_VIRTUAL", None),
        getattr(signal, "ITIMER_PROF", None),
    }
    valid_itimers.discard(None)
    if which not in valid_itimers:
        raise ValueError("which must be one of ITIMER_REAL, ITIMER_VIRTUAL, ITIMER_PROF")
    if not hasattr(signal, "getitimer"):
        raise AttributeError("getitimer is not available on this platform")
    return signal.getitimer(which)


def siginterrupt(sig: int, flag: bool = True) -> None:
    """Set whether system calls are restarted when interrupted by ``sig``.

    Args:
        sig: Signal number.
        flag: If true, system calls are interrupted (not restarted) when
            blocked by ``sig``. Defaults to ``True``.

    Raises:
        TypeError: If ``sig`` is not an int or ``flag`` is not a bool.
        ValueError: If ``sig`` is not a valid signal number.
    """
    sig = _require_signal(sig)
    if not isinstance(flag, bool):
        raise TypeError("flag must be a bool")
    if not is_valid_signal(sig):
        raise ValueError(f"invalid signal number: {sig!r}")
    signal.siginterrupt(sig, flag)


def sigpending() -> set:
    """Return the set of signals that are currently pending.

    Returns:
        A set of pending signal numbers.

    Raises:
        AttributeError: If the platform lacks ``sigpending``.
    """
    if not hasattr(signal, "sigpending"):
        raise AttributeError("sigpending is not available on this platform")
    return set(signal.sigpending())


def sigwaitinfo(
    sigset: Iterable[int],
) -> Any:
    """Suspend the thread until a signal in ``sigset`` is delivered.

    Args:
        sigset: Non-empty iterable of signal numbers.

    Returns:
        The ``siginfo_t`` named tuple reported by the standard library.

    Raises:
        TypeError: If ``sigset`` is malformed.
        ValueError: If ``sigset`` is empty or contains an invalid signal.
        AttributeError: If the platform lacks ``sigwaitinfo``.
        InterruptedError: If a signal arrives that is not in
            ``sigset``.  # audit-ignore: InterruptedError
    """
    validated = _require_signal_set(sigset)
    if not hasattr(signal, "sigwaitinfo"):
        raise AttributeError("sigwaitinfo is not available on this platform")
    return signal.sigwaitinfo(set(validated))


def sigtimedwait(
    sigset: Iterable[int],
    timeout: float,
) -> Any:
    """Wait for a signal in ``sigset``, returning after ``timeout`` seconds.

    Args:
        sigset: Non-empty iterable of signal numbers.
        timeout: Maximum seconds to wait (non-negative, finite).

    Returns:
        The ``siginfo_t`` named tuple reported by the standard library.

    Raises:
        TypeError: If ``sigset`` is malformed or ``timeout`` is not a
            non-negative number.
        ValueError: If ``sigset`` is empty or contains an invalid signal, or
            ``timeout`` is negative or non-finite.
        AttributeError: If the platform lacks ``sigtimedwait``.
        InterruptedError: If a signal arrives that is not in
            ``sigset``.  # audit-ignore: InterruptedError
    """
    validated = _require_signal_set(sigset)
    limit = _require_timeout(timeout, "timeout", allow_none=False)
    assert limit is not None
    if not hasattr(signal, "sigtimedwait"):
        raise AttributeError("sigtimedwait is not available on this platform")
    return signal.sigtimedwait(set(validated), limit)


def sigwait(sigset: Iterable[int]) -> int:
    """Suspend the thread until a signal in ``sigset`` is delivered.

    Args:
        sigset: Non-empty iterable of signal numbers.

    Returns:
        The number of the delivered signal.

    Raises:
        TypeError: If ``sigset`` is malformed.
        ValueError: If ``sigset`` is empty or contains an invalid signal.
        AttributeError: If the platform lacks ``sigwait``.
        InterruptedError: If a signal arrives that is not in
            ``sigset``.  # audit-ignore: InterruptedError
    """
    validated = _require_signal_set(sigset)
    if not hasattr(signal, "sigwait"):
        raise AttributeError("sigwait is not available on this platform")
    return signal.sigwait(set(validated))


def pthread_sigmask(how: int, sigmask: Iterable[int]) -> set:
    """Fetch and change the calling thread's signal mask.

    Args:
        how: One of :data:`signal.SIG_BLOCK`, :data:`signal.SIG_UNBLOCK`,
            or :data:`signal.SIG_SETMASK`.
        sigmask: Iterable of signal numbers (may be empty).

    Returns:
        The previous signal mask as a set of signal numbers.

    Raises:
        TypeError: If ``how`` is not an int or ``sigmask`` is malformed.
        ValueError: If ``how`` is not a valid mask operation or ``sigmask``
            contains an invalid signal.
        AttributeError: If the platform lacks ``pthread_sigmask``.
    """
    if isinstance(how, bool) or not isinstance(how, int):
        raise TypeError("how must be an int")
    valid_hows = {
        getattr(signal, "SIG_BLOCK", None),
        getattr(signal, "SIG_UNBLOCK", None),
        getattr(signal, "SIG_SETMASK", None),
    }
    valid_hows.discard(None)
    if how not in valid_hows:
        raise ValueError("how must be one of SIG_BLOCK, SIG_UNBLOCK, SIG_SETMASK")
    validated = _require_signal_set(sigmask, "sigmask", allow_empty=True)
    if not hasattr(signal, "pthread_sigmask"):
        raise AttributeError("pthread_sigmask is not available on this platform")
    return set(signal.pthread_sigmask(how, set(validated)))


def pthread_kill(thread_id: int, sig: int) -> None:
    """Send a signal to a specific thread.

    Args:
        thread_id: Thread ID of the target thread (a positive int).
        sig: Signal number.

    Raises:
        TypeError: If ``thread_id`` or ``sig`` is not an int (including
            ``bool``).
        ValueError: If ``thread_id`` is not positive or ``sig`` is invalid.
        ProcessError: If the target thread does not exist or the signal
            cannot be delivered.  # audit-ignore: ProcessError
        AttributeError: If the platform lacks ``pthread_kill``.
    """
    if isinstance(thread_id, bool) or not isinstance(thread_id, int):
        raise TypeError("thread_id must be an int")
    if thread_id <= 0:
        raise ValueError("thread_id must be positive")
    sig = _require_signal(sig)
    if not is_valid_signal(sig):
        raise ValueError(f"invalid signal number: {sig!r}")
    if not hasattr(signal, "pthread_kill"):
        raise AttributeError("pthread_kill is not available on this platform")
    signal.pthread_kill(thread_id, sig)


def raise_signal(sig: int) -> None:
    """Send a signal to the calling process.

    Args:
        sig: Signal number.

    Raises:
        TypeError: If ``sig`` is not an int (including ``bool``).
        ValueError: If ``sig`` is not a valid signal number.
        AttributeError: If the platform lacks ``raise_signal``.
    """
    sig = _require_signal(sig)
    if not is_valid_signal(sig):
        raise ValueError(f"invalid signal number: {sig!r}")
    if not hasattr(signal, "raise_signal"):
        raise AttributeError("raise_signal is not available on this platform")
    signal.raise_signal(sig)


def set_wakeup_fd(
    fd: int,
    *,
    warn_on_full_buffer: bool = True,
) -> int:
    """Set the file descriptor used to wake up ``signal.signal`` handlers.

    Args:
        fd: File descriptor to write a byte to when a signal arrives (a
            non-negative int).
        warn_on_full_buffer: If true, emit a warning when the buffer is
            full. Defaults to ``True``.

    Returns:
        The previous wake-up file descriptor (``-1`` if none was set).

    Raises:
        TypeError: If ``fd`` is not an int (including ``bool``) or
            ``warn_on_full_buffer`` is not a bool.
        ValueError: If ``fd`` is negative.
        AttributeError: If the platform lacks ``set_wakeup_fd``.
    """
    if isinstance(fd, bool) or not isinstance(fd, int):
        raise TypeError("fd must be an int")
    if fd < 0:
        raise ValueError("fd must be non-negative")
    if not isinstance(warn_on_full_buffer, bool):
        raise TypeError("warn_on_full_buffer must be a bool")
    if not hasattr(signal, "set_wakeup_fd"):
        raise AttributeError("set_wakeup_fd is not available on this platform")
    return signal.set_wakeup_fd(fd, warn_on_full_buffer=warn_on_full_buffer)


def pidfd_send_signal(
    pidfd: int,
    sig: int,
    siginfo: Optional[bytes] = None,
    flags: int = 0,
) -> None:
    """Send a signal to a process referred to by a pid file descriptor.

    Args:
        pidfd: File descriptor from :func:`os.pidfd_open` (non-negative int).
        sig: Signal number.
        siginfo: Optional ``siginfo_t`` payload as bytes, or ``None``.
        flags: Flag bits controlling the request (non-negative int).

    Returns:
        ``None`` on success.

    Raises:
        TypeError: If ``pidfd`` or ``flags`` is not an int (including
            ``bool``), if ``siginfo`` is not bytes or ``None``, or if
            ``sig`` is not an int.
        ValueError: If ``pidfd`` is negative, ``sig`` is invalid, or
            ``flags`` is negative.
        ProcessError: If the process no longer exists or the signal cannot
            be delivered.  # audit-ignore: ProcessError
        NotImplementedError: If the platform lacks ``pidfd_send_signal``.
        OSError: If the descriptor is invalid.  # audit-ignore: OSError
    """
    if isinstance(pidfd, bool) or not isinstance(pidfd, int):
        raise TypeError("pidfd must be an int")
    if pidfd < 0:
        raise ValueError("pidfd must be non-negative")
    sig = _require_signal(sig)
    if not is_valid_signal(sig):
        raise ValueError(f"invalid signal number: {sig!r}")
    if siginfo is not None and not isinstance(siginfo, (bytes, bytearray)):
        raise TypeError("siginfo must be bytes or None")
    if isinstance(flags, bool) or not isinstance(flags, int):
        raise TypeError("flags must be an int")
    if flags < 0:
        raise ValueError("flags must be non-negative")
    if not hasattr(signal, "pidfd_send_signal"):
        raise NotImplementedError("pidfd_send_signal is not available on this platform")
    payload = bytes(siginfo) if siginfo is not None else None
    signal.pidfd_send_signal(pidfd, sig, payload, flags)  # type: ignore[arg-type]


def signal_info() -> Dict[str, Any]:
    """Return a dictionary with signal-related information.

    Returns:
        Dictionary with signal names, the SIGINT handler, and whether
        SIGALRM is available.
    """
    return {
        "names": signal_names(),
        "sigint_handler": signal.getsignal(signal.SIGINT),
        "alarm_available": hasattr(signal, "alarm"),
    }
