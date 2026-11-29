"""Utilities for tracing Python memory allocations (wrapping :mod:`tracemalloc`)."""

import tracemalloc as _tracemalloc

__all__ = [
    "clear_traces",
    "get_traceback_limit",
    "get_traced_memory",
    "is_tracing",
    "start",
    "stop",
]


def is_tracing():
    """Return whether tracemalloc is currently tracing allocations."""
    return _tracemalloc.is_tracing()


def get_traced_memory():
    """Return current and peak traced memory as a tuple."""
    return _tracemalloc.get_traced_memory()


def get_traceback_limit():
    """Return the traceback limit used for traces."""
    return _tracemalloc.get_traceback_limit()


def start(nframes: int = 1) -> None:
    """Start tracing allocations with the given frame depth.

    Args:
        nframes: The number of frames to record in each trace. Must be an
            integer in the range [1, 65535] (booleans are rejected).

    Raises:
        TypeError: If *nframes* is not an integer or is a boolean.
        ValueError: If *nframes* is outside the range [1, 65535].
    """
    if isinstance(nframes, bool) or not isinstance(nframes, int):
        raise TypeError("nframes must be an integer, got "
                        f"{type(nframes).__name__}")
    if nframes < 1 or nframes > 65535:
        raise ValueError("nframes must be in the range [1, 65535], got "
                         f"{nframes}")
    _tracemalloc.start(nframes)


def stop():
    """Stop tracing allocations."""
    _tracemalloc.stop()


def clear_traces():
    """Clear all recorded traces."""
    _tracemalloc.clear_traces()
