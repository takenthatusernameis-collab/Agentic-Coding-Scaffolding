"""Interval utilities.

This module provides utilities for working with closed numeric intervals
of the form ``(low, high)`` where ``low <= high``. It supports
normalization, containment, overlap, intersection, union/merge, length,
and validation operations.
"""

from __future__ import annotations

import math
from typing import Optional, Tuple

Interval = Tuple[float, float]

__all__ = [
    "Interval",
    "normalize_interval",
    "is_valid_interval",
    "interval_contains",
    "interval_overlaps",
    "interval_intersection",
    "interval_union",
    "merge_intervals",
    "interval_length",
    "interval_midpoint",
    "interval_distance",
    "interval_adjacent",
    "interval_is_subset",
    "intervals_equal",
    "interval_clamp",
    "interval_shift",
    "interval_symmetric_difference",
    "interval_is_degenerate",
    "interval_complement",
    "interval_intersection_all",
]


def _is_number(value: object) -> bool:
    """Return True if *value* is a real int or float (excluding booleans)."""
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _is_nan(value: object) -> bool:
    """Return True if *value* is a float NaN.

    Only floats can be NaN; integers are always finite, so this avoids the
    ``OverflowError`` that :func:`math.isnan` raises for integers too large to
    convert to a float.
    """
    return isinstance(value, float) and math.isnan(value)


def normalize_interval(low: float, high: float) -> Interval:
    """Return ``(low, high)`` with ``low <= high``.

    The two endpoints are swapped when necessary so the result is always a
    valid, ordered interval.

    Args:
        low: One endpoint of the interval.
        high: The other endpoint of the interval.

    Returns:
        A tuple ``(min, max)`` representing the normalized interval.

    Raises:
        TypeError: If either endpoint is not a real number.
        ValueError: If either endpoint is NaN.
    """
    if not _is_number(low):
        raise TypeError(f"low must be a real number, got {type(low).__name__}")
    if not _is_number(high):
        raise TypeError(f"high must be a real number, got {type(high).__name__}")
    if _is_nan(low) or _is_nan(high):
        raise ValueError("interval endpoints must not be NaN")
    return (min(low, high), max(low, high))


def is_valid_interval(interval: object) -> bool:
    """Return True if *interval* is a well-formed ``(low, high)`` interval.

    A valid interval is a two-element tuple/list of real numbers with
    ``low <= high``.
    """
    if not isinstance(interval, (tuple, list)) or len(interval) != 2:
        return False
    low, high = interval
    if not _is_number(low) or not _is_number(high):
        return False
    if _is_nan(low) or _is_nan(high):
        return False
    return bool(low <= high)


def interval_contains(interval: Interval, value: float) -> bool:
    """Return True if *value* lies within the closed interval *interval*.

    Args:
        interval: A ``(low, high)`` interval.
        value: The value to test.

    Returns:
        True if ``low <= value <= high``.

    Raises:
        TypeError: If *interval* is malformed or *value* is not a real number.
        ValueError: If *interval* is not valid (``low > high``), or if
            *value* is NaN.
    """
    if not is_valid_interval(interval):
        raise ValueError(f"invalid interval: {interval!r}")
    if not _is_number(value):
        raise TypeError(f"value must be a real number, got {type(value).__name__}")
    if _is_nan(value):
        raise ValueError("value must not be NaN")
    low, high = interval
    return low <= value <= high


def interval_overlaps(a: Interval, b: Interval) -> bool:
    """Return True if intervals *a* and *b* share at least one point.

    Args:
        a: A ``(low, high)`` interval.
        b: A ``(low, high)`` interval.

    Returns:
        True if the intervals overlap (including touching at an endpoint).

    Raises:
        ValueError: If either interval is not valid.
    """
    if not is_valid_interval(a) or not is_valid_interval(b):
        raise ValueError(f"invalid interval: {a!r} or {b!r}")
    return max(a[0], b[0]) <= min(a[1], b[1])


def interval_intersection(a: Interval, b: Interval) -> Optional[Interval]:
    """Return the overlapping portion of intervals *a* and *b*.

    Args:
        a: A ``(low, high)`` interval.
        b: A ``(low, high)`` interval.

    Returns:
        The intersection interval, or ``None`` if the intervals are disjoint.

    Raises:
        ValueError: If either interval is not valid.
    """
    if not is_valid_interval(a) or not is_valid_interval(b):
        raise ValueError(f"invalid interval: {a!r} or {b!r}")
    low = max(a[0], b[0])
    high = min(a[1], b[1])
    if low > high:
        return None
    return (low, high)


def interval_union(a: Interval, b: Interval) -> Optional[Interval]:
    """Return the smallest interval covering both *a* and *b*.

    The union is only defined when the intervals overlap or touch; disjoint
    intervals return ``None``.

    Args:
        a: A ``(low, high)`` interval.
        b: A ``(low, high)`` interval.

    Returns:
        The merged interval, or ``None`` if the intervals are disjoint.

    Raises:
        ValueError: If either interval is not valid.
    """
    if not is_valid_interval(a) or not is_valid_interval(b):
        raise ValueError(f"invalid interval: {a!r} or {b!r}")
    if not interval_overlaps(a, b):
        return None
    return (min(a[0], b[0]), max(a[1], b[1]))


def merge_intervals(intervals: list[Interval]) -> list[Interval]:
    """Merge overlapping intervals into a sorted list of disjoint intervals.

    Args:
        intervals: An iterable of ``(low, high)`` intervals.

    Returns:
        A list of disjoint, sorted intervals covering the same points.

    Raises:
        TypeError: If *intervals* is not a list.
        ValueError: If any interval is not valid.
    """
    if not isinstance(intervals, list):
        raise TypeError(f"intervals must be a list, got {type(intervals).__name__}")
    for interval in intervals:
        if not is_valid_interval(interval):
            raise ValueError(f"invalid interval: {interval!r}")
    sorted_intervals = sorted(intervals, key=lambda item: (item[0], item[1]))
    merged: list[Interval] = []
    for interval in sorted_intervals:
        if merged and interval_overlaps(merged[-1], interval):
            low = merged[-1][0]
            high = max(merged[-1][1], interval[1])
            merged[-1] = (low, high)
        else:
            merged.append(interval)
    return merged


def interval_length(interval: Interval) -> float:
    """Return the length ``high - low`` of *interval*.

    Args:
        interval: A ``(low, high)`` interval.

    Returns:
        The length of the interval as a float.

    Raises:
        ValueError: If *interval* is not valid, or if the length is too large
            to represent as a finite float.
    """
    if not is_valid_interval(interval):
        raise ValueError(f"invalid interval: {interval!r}")
    try:
        return float(interval[1] - interval[0])
    except OverflowError:
        raise ValueError("result is too large to represent as a finite float") from None


def interval_midpoint(interval: Interval) -> float:
    """Return the midpoint ``(low + high) / 2`` of *interval*.

    Args:
        interval: A ``(low, high)`` interval.

    Returns:
        The midpoint of the interval as a float.

    Raises:
        ValueError: If *interval* is not valid, or if the midpoint is too large
            to represent as a finite float.
    """
    if not is_valid_interval(interval):
        raise ValueError(f"invalid interval: {interval!r}")
    try:
        return (interval[0] + interval[1]) / 2.0
    except OverflowError:
        raise ValueError("result is too large to represent as a finite float") from None


def interval_distance(a: Interval, b: Interval) -> float:
    """Return the gap between two intervals.

    For overlapping or touching intervals the distance is ``0.0``. For
    disjoint intervals it is the distance between the closest endpoints.
    """
    if not is_valid_interval(a) or not is_valid_interval(b):
        raise ValueError(f"invalid interval: {a!r} or {b!r}")
    if interval_overlaps(a, b):
        return 0.0
    if a[1] < b[0]:
        gap = b[0] - a[1]
        try:
            return float(gap)
        except OverflowError:
            raise ValueError("result is too large to represent as a finite float") from None
    if b[1] < a[0]:
        gap = a[0] - b[1]
        try:
            return float(gap)
        except OverflowError:
            raise ValueError("result is too large to represent as a finite float") from None
    return 0.0


def interval_adjacent(a: Interval, b: Interval) -> bool:
    """Return True if intervals *a* and *b* touch back-to-back.

    Two intervals are adjacent when one ends exactly where the other begins
    (``a[1] == b[0]`` or ``b[1] == a[0]``). They share exactly one endpoint
    and their interiors do not overlap. This is distinct from
    :func:`interval_overlaps`, which is also true when the intervals share an
    interior segment.

    Args:
        a: A ``(low, high)`` interval.
        b: A ``(low, high)`` interval.

    Returns:
        True if the intervals touch at a single shared endpoint, False
        otherwise.

    Raises:
        ValueError: If either interval is not valid.

    Examples:
        >>> interval_adjacent((1, 5), (5, 8))
        True
        >>> interval_adjacent((5, 8), (1, 5))
        True
        >>> interval_adjacent((1, 5), (4, 8))
        False
        >>> interval_adjacent((1, 5), (8, 10))
        False
        >>> interval_adjacent((1, 5), (1, 5))
        False
    """
    if not is_valid_interval(a) or not is_valid_interval(b):
        raise ValueError(f"invalid interval: {a!r} or {b!r}")
    return a[1] == b[0] or b[1] == a[0]


def interval_is_subset(a: Interval, b: Interval) -> bool:
    """Return True if *a* is entirely contained within *b*.

    Args:
        a: A ``(low, high)`` interval.
        b: A ``(low, high)`` interval.

    Returns:
        True if ``b[0] <= a[0]`` and ``a[1] <= b[1]``.

    Raises:
        ValueError: If either interval is not valid.
    """
    if not is_valid_interval(a) or not is_valid_interval(b):
        raise ValueError(f"invalid interval: {a!r} or {b!r}")
    return b[0] <= a[0] and a[1] <= b[1]


def intervals_equal(a: Interval, b: Interval) -> bool:
    """Return True if *a* and *b* have identical endpoints.

    Args:
        a: A ``(low, high)`` interval.
        b: A ``(low, high)`` interval.

    Returns:
        True if ``a[0] == b[0]`` and ``a[1] == b[1]``.

    Raises:
        ValueError: If either interval is not valid.
    """
    if not is_valid_interval(a) or not is_valid_interval(b):
        raise ValueError(f"invalid interval: {a!r} or {b!r}")
    return a[0] == b[0] and a[1] == b[1]


def interval_shift(interval: Interval, delta: float) -> Interval:
    """Return *interval* translated by *delta*.

    Args:
        interval: A ``(low, high)`` interval.
        delta: The amount to add to both endpoints.

    Returns:
        A new ``(low + delta, high + delta)`` interval.

    Raises:
        TypeError: If *delta* is not a real number.
        ValueError: If *interval* is not valid, if *delta* is NaN or infinite,
            or if the shifted endpoints are too large to represent as finite
            floats.
    """
    if not is_valid_interval(interval):
        raise ValueError(f"invalid interval: {interval!r}")
    if not _is_number(delta):
        raise TypeError(f"delta must be a real number, got {type(delta).__name__}")
    if isinstance(delta, float) and not math.isfinite(delta):
        raise ValueError("delta must be finite")
    try:
        return (interval[0] + delta, interval[1] + delta)
    except OverflowError:
        raise ValueError("result is too large to represent as a finite float") from None


def interval_symmetric_difference(a: Interval, b: Interval) -> list[Interval]:
    """Return the portions of *a* and *b* that are not shared.

    The result is a sorted list of up to two disjoint intervals covering the
    points that belong to exactly one of the two input intervals. Overlapping
    or touching intervals may produce an empty list when they are identical.

    Args:
        a: A ``(low, high)`` interval.
        b: A ``(low, high)`` interval.

    Returns:
        A list of disjoint intervals (possibly empty) representing the
        symmetric difference.

    Raises:
        ValueError: If either interval is not valid.
    """
    if not is_valid_interval(a) or not is_valid_interval(b):
        raise ValueError(f"invalid interval: {a!r} or {b!r}")
    difference: list[Interval] = []
    intersection = interval_intersection(a, b)
    if intersection is None:
        # Disjoint intervals: the symmetric difference is both of them.
        difference.extend((a, b))
    else:
        low, high = intersection
        # When the intersection is a single point (low == high), the intervals
        # touch at that point. To make the result intervals truly disjoint,
        # we exclude the shared point by using the next representable float.
        if low == high:
            # Intersection is a single point; adjust endpoints to exclude it.
            next_after_low = math.nextafter(low, math.inf)
            prev_before_high = math.nextafter(high, -math.inf)
            if a[0] < low:
                difference.append((a[0], prev_before_high))
            if a[1] > high:
                difference.append((next_after_low, a[1]))
            if b[0] < low:
                difference.append((b[0], prev_before_high))
            if b[1] > high:
                difference.append((next_after_low, b[1]))
        else:
            # Normal overlapping case: intersection has non-zero length.
            if a[0] < low:
                difference.append((a[0], low))
            if a[1] > high:
                difference.append((high, a[1]))
            if b[0] < low:
                difference.append((b[0], low))
            if b[1] > high:
                difference.append((high, b[1]))
    # Drop degenerate intervals (a shared endpoint produces zero-length slivers).
    result = [interval for interval in difference if interval[0] < interval[1]]
    return sorted(result, key=lambda item: (item[0], item[1]))


def interval_clamp(value: float, interval: Interval) -> float:
    """Clamp *value* to lie within the closed *interval*.

    Args:
        value: The value to clamp.
        interval: A ``(low, high)`` interval.

    Returns:
        ``low`` if *value* < low, ``high`` if *value* > high, otherwise *value*.

    Raises:
        TypeError: If *value* is not a real number.
        ValueError: If *interval* is not valid, or if *value* is NaN.
    """
    if not _is_number(value):
        raise TypeError(f"value must be a real number, got {type(value).__name__}")
    if _is_nan(value):
        raise ValueError("value must not be NaN")
    if not is_valid_interval(interval):
        raise ValueError(f"invalid interval: {interval!r}")
    low, high = interval
    if value < low:
        return low
    if value > high:
        return high
    return value


def interval_is_degenerate(interval: Interval) -> bool:
    """Return True if *interval* is a degenerate (zero-length) interval.

    Args:
        interval: A ``(low, high)`` interval.

    Returns:
        True if ``low == high``.

    Raises:
        ValueError: If *interval* is not valid.
    """
    if not is_valid_interval(interval):
        raise ValueError(f"invalid interval: {interval!r}")
    low, high = interval
    return low == high


def interval_complement(interval: Interval, other: Interval) -> list[Interval]:
    """Return the portions of *interval* that are not covered by *other*.

    The result is a sorted list of zero, one, or two disjoint intervals
    covering the points that belong to *interval* but not to *other*. When
    *other* covers *interval* entirely the result is empty; when the two are
    disjoint the result is ``[interval]``.

    Args:
        interval: A ``(low, high)`` interval.
        other: A ``(low, high)`` interval to subtract.

    Returns:
        A list of disjoint intervals (possibly empty) representing the
        set difference ``interval \\ other``.

    Raises:
        ValueError: If either interval is not valid.

    Examples:
        >>> interval_complement((0, 10), (3, 7))
        [(0, 3), (7, 10)]
        >>> interval_complement((0, 10), (0, 10))
        []
        >>> interval_complement((0, 10), (20, 30))
        [(0, 10)]
        >>> interval_complement((0, 10), (-5, 3))
        [(3, 10)]
    """
    if not is_valid_interval(interval) or not is_valid_interval(other):
        raise ValueError(f"invalid interval: {interval!r} or {other!r}")
    result: list[Interval] = []
    low, high = interval
    other_low, other_high = other
    if other_high < low or other_low > high:
        return [interval]
    if other_low > low:
        result.append((low, min(other_low, high)))
    if other_high < high:
        result.append((max(other_high, low), high))
    return [piece for piece in result if piece[0] < piece[1]]


def interval_intersection_all(intervals: list[Interval]) -> Optional[Interval]:
    """Return the common intersection of a list of intervals.

    The result is the interval covering the points that belong to *every*
    interval in *intervals*. It is the variadic counterpart of
    :func:`interval_intersection` (which combines exactly two intervals) and
    the intersection analogue of :func:`merge_intervals` (which merges a list
    into their union).

    Args:
        intervals: A list of ``(low, high)`` intervals.

    Returns:
        The intersection interval, or ``None`` when the intervals have no
        common point. An empty list also yields ``None``.

    Raises:
        TypeError: If *intervals* is not a list.
        ValueError: If any interval is not valid.

    Examples:
        >>> interval_intersection_all([(0, 10), (2, 8), (3, 12)])
        (3, 8)
        >>> interval_intersection_all([(0, 10), (2, 4)]) == (2, 4)
        True
        >>> interval_intersection_all([(0, 10), (20, 30)]) is None
        True
        >>> interval_intersection_all([]) is None
        True
    """
    if not isinstance(intervals, list):
        raise TypeError(f"intervals must be a list, got {type(intervals).__name__}")
    for interval in intervals:
        if not is_valid_interval(interval):
            raise ValueError(f"invalid interval: {interval!r}")
    if not intervals:
        return None
    low = max(interval[0] for interval in intervals)
    high = min(interval[1] for interval in intervals)
    if low > high:
        return None
    return (low, high)
