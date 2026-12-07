"""Backoff strategy utilities for retry and resilience patterns.

This module provides backoff delay calculators used by retry decorators,
circuit breakers, and other resilience mechanisms. Each strategy computes
the delay before the next attempt given the current attempt number.

The standard library does not include a unified backoff API; this module
fills that gap with type-safe, validated helpers that work independently
or compose with :mod:`retry_utils` and :mod:`circuit_breaker_utils`.
"""

from __future__ import annotations

import math
import random
from typing import Literal

__all__ = [
    "backoff_delay",
    "constant_backoff",
    "exponential_backoff",
    "full_jitter_backoff",
    "jittered_backoff",
    "linear_backoff",
]


def constant_backoff(delay: float, *, attempt: int = 1) -> float:
    """Return a fixed backoff delay regardless of attempt number.

    Args:
        delay: The fixed delay in seconds. Must be non-negative.
        attempt: The current attempt number (1-indexed). Ignored but accepted
            for API compatibility with other backoff strategies.

    Returns:
        The delay to wait before the next attempt.

    Raises:
        TypeError: If *delay* is not a number.
        ValueError: If *delay* is negative or non-finite.

    Examples:
        >>> constant_backoff(1.0)
        1.0
        >>> constant_backoff(0.5, attempt=3)
        0.5
        >>> constant_backoff(-1.0)
        Traceback (most recent call last):
        ...
        ValueError: delay must be non-negative
    """
    if isinstance(delay, bool) or not isinstance(delay, (int, float)):
        raise TypeError("delay must be a number")
    if not math.isfinite(delay):
        raise ValueError("delay must be finite")
    if delay < 0:
        raise ValueError("delay must be non-negative")
    try:
        return float(delay)
    except OverflowError as exc:
        raise ValueError("delay is too large to represent as a float") from exc


def exponential_backoff(
    initial: float, factor: float, max_delay: float, *, attempt: int = 1
) -> float:
    """Return an exponentially growing backoff delay for the given attempt.

    The delay grows as ``initial * factor ** attempt`` and is capped at
    ``max_delay``.

    Args:
        initial: The starting delay in seconds. Must be non-negative.
        factor: The multiplier applied each attempt. Must be >= 1.
        max_delay: The maximum delay in seconds. Must be non-negative.
        attempt: The current attempt number (1-indexed). The first retry
            uses attempt=1, giving ``initial * factor``.

    Returns:
        The delay to wait before the next attempt, capped at ``max_delay``.

    Raises:
        TypeError: If any argument is not a number.
        ValueError: If *initial*, *factor*, or *max_delay* is non-finite,
            if *initial* or *max_delay* is negative, if *factor* < 1, or if
            *attempt* < 1.

    Examples:
        >>> exponential_backoff(1.0, 2.0, 100.0, attempt=1)
        2.0
        >>> exponential_backoff(1.0, 2.0, 100.0, attempt=2)
        4.0
        >>> exponential_backoff(1.0, 2.0, 100.0, attempt=3)
        8.0
        >>> exponential_backoff(10.0, 2.0, 15.0, attempt=1)
        15.0
        >>> exponential_backoff(-1.0, 2.0, 100.0)
        Traceback (most recent call last):
        ...
        ValueError: initial must be non-negative
        >>> exponential_backoff(1.0, 0.5, 100.0)
        Traceback (most recent call last):
        ...
        ValueError: factor must be >= 1
    """
    if isinstance(initial, bool) or not isinstance(initial, (int, float)):
        raise TypeError("initial must be a number")
    if isinstance(factor, bool) or not isinstance(factor, (int, float)):
        raise TypeError("factor must be a number")
    if isinstance(max_delay, bool) or not isinstance(max_delay, (int, float)):
        raise TypeError("max_delay must be a number")
    if isinstance(attempt, bool) or not isinstance(attempt, int):
        raise TypeError("attempt must be an integer")
    if not math.isfinite(initial):
        raise ValueError("initial must be finite")
    if not math.isfinite(factor):
        raise ValueError("factor must be finite")
    try:
        if not math.isfinite(max_delay):
            raise ValueError("max_delay must be finite")
    except OverflowError as exc:
        raise ValueError("max_delay is too large to represent as a float") from exc
    if initial < 0:
        raise ValueError("initial must be non-negative")
    if max_delay < 0:
        raise ValueError("max_delay must be non-negative")
    try:
        max_delay = float(max_delay)
    except OverflowError as exc:
        raise ValueError("max_delay is too large to represent as a float") from exc
    if factor < 1:
        raise ValueError("factor must be >= 1")
    if attempt < 1:
        raise ValueError("attempt must be >= 1")
    try:
        delay = initial * (factor ** attempt)
    except OverflowError:
        # ``factor ** attempt`` (or the int-to-float conversion of a huge
        # integer power) overflowed the float range. The uncapped delay is
        # normally astronomically larger than ``max_delay`` and is therefore
        # capped, but a tiny ``initial`` can scale the huge power back below
        # ``max_delay``; resolve that case in log space so the overflow is
        # never materialised.
        if initial == 0 or max_delay == 0:
            return 0.0
        log_delay = math.log(initial) + attempt * math.log(factor)
        if log_delay >= math.log(max_delay):
            return max_delay
        return math.exp(log_delay)
    return min(delay, max_delay)


def linear_backoff(
    base: float, increment: float, max_delay: float, *, attempt: int = 1
) -> float:
    """Return a linearly growing backoff delay for the given attempt.

    The delay grows as ``base + increment * attempt`` and is capped at
    ``max_delay``. This is the classic linear backoff strategy, useful when a
    steady (rather than exponential) increase in delay is desired.

    Args:
        base: The starting delay in seconds. Must be non-negative.
        increment: The delay added per attempt. Must be non-negative.
        max_delay: The maximum delay in seconds. Must be non-negative.
        attempt: The current attempt number (1-indexed). The first retry uses
            attempt=1, giving ``base + increment``.

    Returns:
        The delay to wait before the next attempt, capped at ``max_delay``.

    Raises:
        TypeError: If any argument is not a number or *attempt* is not an int.
        ValueError: If *base*, *increment*, or *max_delay* is negative or
            non-finite, or if *attempt* < 1.

    Examples:
        >>> linear_backoff(1.0, 2.0, 100.0, attempt=1)
        3.0
        >>> linear_backoff(1.0, 2.0, 100.0, attempt=2)
        5.0
        >>> linear_backoff(1.0, 2.0, 4.0, attempt=2)
        4.0
        >>> linear_backoff(-1.0, 2.0, 100.0)
        Traceback (most recent call last):
        ...
        ValueError: base must be non-negative
    """
    if isinstance(base, bool) or not isinstance(base, (int, float)):
        raise TypeError("base must be a number")
    if isinstance(increment, bool) or not isinstance(increment, (int, float)):
        raise TypeError("increment must be a number")
    if isinstance(max_delay, bool) or not isinstance(max_delay, (int, float)):
        raise TypeError("max_delay must be a number")
    if isinstance(attempt, bool) or not isinstance(attempt, int):
        raise TypeError("attempt must be an integer")
    if not math.isfinite(base):
        raise ValueError("base must be finite")
    if not math.isfinite(increment):
        raise ValueError("increment must be finite")
    try:
        if not math.isfinite(max_delay):
            raise ValueError("max_delay must be finite")
    except OverflowError as exc:
        raise ValueError("max_delay is too large to represent as a float") from exc
    if base < 0:
        raise ValueError("base must be non-negative")
    if increment < 0:
        raise ValueError("increment must be non-negative")
    if max_delay < 0:
        raise ValueError("max_delay must be non-negative")
    if attempt < 1:
        raise ValueError("attempt must be >= 1")
    try:
        delay = base + increment * attempt
    except OverflowError as exc:
        raise ValueError("delay is too large to represent as a float") from exc
    return min(delay, max_delay)


def full_jitter_backoff(delay: float, max_delay: float | None = None) -> float:
    """Return a fully jittered backoff delay.

    The delay is uniformly distributed in ``[0, delay]`` (full jitter), capped
    at ``max_delay`` when supplied. Full jitter spreads retries across the
    entire interval, which is effective at reducing retry storms.

    Args:
        delay: The maximum delay in seconds. Must be non-negative.
        max_delay: An optional absolute cap in seconds. Must be non-negative or
            ``None``.

    Returns:
        A jittered delay in seconds.

    Raises:
        TypeError: If *delay* is not a number, or *max_delay* is not a number
            or ``None``.
        ValueError: If *delay* is negative or non-finite, or *max_delay* is
            negative or non-finite.

    Examples:
        >>> 0.0 <= full_jitter_backoff(10.0) <= 10.0
        True
        >>> full_jitter_backoff(0.0)
        0.0
        >>> full_jitter_backoff(-1.0)
        Traceback (most recent call last):
        ...
        ValueError: delay must be non-negative
    """
    if isinstance(delay, bool) or not isinstance(delay, (int, float)):
        raise TypeError("delay must be a number")
    if max_delay is not None and (
        isinstance(max_delay, bool) or not isinstance(max_delay, (int, float))
    ):
        raise TypeError("max_delay must be a number or None")
    if not math.isfinite(delay):
        raise ValueError("delay must be finite")
    if delay < 0:
        raise ValueError("delay must be non-negative")
    if max_delay is not None:
        if not math.isfinite(max_delay):
            raise ValueError("max_delay must be finite")
        if max_delay < 0:
            raise ValueError("max_delay must be non-negative")
    upper = float(delay) if max_delay is None else min(float(delay), float(max_delay))
    return random.uniform(0.0, upper)


def backoff_delay(
    *,
    strategy: Literal["constant", "exponential"] = "constant",
    attempt: int = 1,
    **kwargs: float,
) -> float:
    """Return a backoff delay for the named strategy and attempt.

    Args:
        strategy: Either "constant", "exponential", "linear", or "full_jitter".
        attempt: The current attempt number (1-indexed).
        kwargs: Strategy-specific parameters:
            - "constant": ``delay``
            - "exponential": ``initial``, ``factor``, ``max_delay``
            - "linear": ``base``, ``increment``, ``max_delay``
            - "full_jitter": ``delay`` (and optional ``max_delay``)

    Returns:
        The delay to wait before the next attempt.

    Raises:
        TypeError: If *attempt* is not an integer.
        ValueError: If *strategy* is unknown or required parameters are missing.

    Examples:
        >>> backoff_delay(strategy="constant", delay=2.5)
        2.5
        >>> call = dict(initial=1.0, factor=2.0, max_delay=50.0, attempt=1)
        >>> backoff_delay(strategy="exponential", **call)
        2.0
        >>> call = dict(base=1.0, increment=2.0, max_delay=100.0, attempt=1)
        >>> backoff_delay(strategy="linear", **call)
        3.0
        >>> 0.0 <= backoff_delay(strategy="full_jitter", delay=10.0) <= 10.0
        True
        >>> backoff_delay(strategy="nonexistent", delay=1.0)
        Traceback (most recent call last):
        ...
        ValueError: unknown backoff strategy: 'nonexistent'
    """
    if isinstance(attempt, bool) or not isinstance(attempt, int):
        raise TypeError("attempt must be an integer")
    if attempt < 1:
        raise ValueError("attempt must be >= 1")
    if strategy == "constant":
        if "delay" not in kwargs:
            raise ValueError("constant strategy requires 'delay' parameter")
        return constant_backoff(kwargs["delay"], attempt=attempt)
    if strategy == "exponential":
        for param in ("initial", "factor", "max_delay"):
            if param not in kwargs:
                raise ValueError(f"exponential strategy requires '{param}' parameter")
        return exponential_backoff(
            kwargs["initial"], kwargs["factor"], kwargs["max_delay"], attempt=attempt
        )
    if strategy == "linear":
        for param in ("base", "increment", "max_delay"):
            if param not in kwargs:
                raise ValueError(f"linear strategy requires '{param}' parameter")
        return linear_backoff(
            kwargs["base"], kwargs["increment"], kwargs["max_delay"], attempt=attempt
        )
    if strategy == "full_jitter":
        if "delay" not in kwargs:
            raise ValueError("full_jitter strategy requires 'delay' parameter")
        return full_jitter_backoff(kwargs["delay"], max_delay=kwargs.get("max_delay"))
    raise ValueError(f"unknown backoff strategy: {strategy!r}")


def jittered_backoff(delay: float, jitter: float = 0.1) -> float:
    """Return a backoff delay multiplied by a random jitter factor.

    The returned delay is uniformly distributed in
    ``[delay * (1 - jitter), delay * (1 + jitter)]``.

    Args:
        delay: The base delay in seconds. Must be non-negative.
        jitter: The maximum relative jitter in [0, 1]. Defaults to 0.1 (10%).

    Returns:
        A jittered delay in seconds.

    Raises:
        TypeError: When *delay* or *jitter* is not a number.
        ValueError: When *delay* is negative or non-finite, or *jitter* is
            non-finite or out of range.

    Examples:
        >>> jittered_backoff(10.0, 0.0)
        10.0
        >>> 8.0 <= jittered_backoff(10.0, 0.2) <= 12.0
        True
        >>> jittered_backoff(-1.0)
        Traceback (most recent call last):
        ...
        ValueError: delay must be non-negative
        >>> jittered_backoff(1.0, 1.5)
        Traceback (most recent call last):
        ...
        ValueError: jitter must be between 0 and 1
    """
    if isinstance(delay, bool) or not isinstance(delay, (int, float)):
        raise TypeError("delay must be a number")
    if isinstance(jitter, bool) or not isinstance(jitter, (int, float)):
        raise TypeError("jitter must be a number")
    if not math.isfinite(delay):
        raise ValueError("delay must be finite")
    if not math.isfinite(jitter):
        raise ValueError("jitter must be finite")
    if delay < 0:
        raise ValueError("delay must be non-negative")
    if jitter < 0 or jitter > 1:
        raise ValueError("jitter must be between 0 and 1")
    factor = random.uniform(1 - jitter, 1 + jitter)
    return delay * factor


if __name__ == "__main__":
    import doctest

    doctest.testmod()
