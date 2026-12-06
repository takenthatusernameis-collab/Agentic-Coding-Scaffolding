"""Statistical utility functions for data analysis."""

from __future__ import annotations

import math
from bisect import bisect_left, bisect_right
from collections import namedtuple
from typing import List, Tuple, TypeVar

T = TypeVar("T", int, float)

LinearRegression = namedtuple("LinearRegression", ["slope", "intercept"])

__all__ = [
    "LinearRegression",
    "NormalDist",
    "T",
    "correlation",
    "covariance",
    "fmean",
    "geometric_mean",
    "harmonic_mean",
    "linear_regression",
    "mean",
    "median",
    "median_even",
    "median_grouped",
    "median_high",
    "median_low",
    "mode",
    "multimode",
    "normalize",
    "pstdev",
    "pvariance",
    "percentile",
    "quantiles",
    "stdev",
    "sumprod",
    "variance",
    "z_score",
]


def mean(numbers: List[T | float]) -> float:
    """Return the arithmetic mean of a list of numbers.

    Args:
        numbers: A list of numeric values.

    Returns:
        The arithmetic mean (sum divided by count).

    Raises:
        ValueError: If the list is empty or contains non-finite values.

    Examples:
        >>> mean([1, 2, 3, 4, 5])
        3.0
        >>> mean([10])
        10.0
        >>> mean([1.5, 2.5, 3.0])
        2.3333333333333335
    """
    if not numbers:
        raise ValueError("Cannot calculate mean of empty list")
    if any(isinstance(x, float) and (math.isnan(x) or math.isinf(x)) for x in numbers):
        raise ValueError("numbers must not contain NaN or infinite values")
    return sum(numbers) / len(numbers)


def fmean(
    numbers: List[T | float],
    weights: List[T | float] | None = None,
) -> float:
    """Return the arithmetic mean of *numbers* as a float.

    Unlike :func:`mean`, the result is always a :class:`float` and the
    summation is performed with :func:`math.fsum` for improved accuracy
    with large or mixed-magnitude inputs. This mirrors
    :func:`statistics.fmean`.

    Args:
        numbers: A list of numeric values.
        weights: An optional list of non-negative weights, one per value.
            When given, the result is the weighted arithmetic mean.

    Returns:
        The (weighted) arithmetic mean as a float.

    Raises:
        TypeError: If *numbers* or *weights* is not a list, or contains a
            non-numeric entry.
        ValueError: If *numbers* is empty or contains NaN/inf, *weights*
            has a different length than *numbers*, contains a negative or
            non-finite value, or the weights sum to zero.

    Examples:
        >>> fmean([1, 2, 3, 4, 5])
        3.0
        >>> fmean([1, 2, 3], weights=[3, 1, 1])
        1.6
        >>> fmean([2.5, 3.5])
        3.0
    """
    if not isinstance(numbers, list):
        raise TypeError("numbers must be a list")
    if not numbers:
        raise ValueError("Cannot calculate fmean of empty list")
    for x in numbers:
        if isinstance(x, bool) or not isinstance(x, (int, float)):
            raise TypeError("numbers must contain only int or float values")
        if isinstance(x, float) and (math.isnan(x) or math.isinf(x)):
            raise ValueError("numbers must not contain NaN or infinite values")
    if weights is None:
        try:
            return float(math.fsum(numbers) / len(numbers))
        except OverflowError:
            raise ValueError("result is too large to represent as a finite float")
    if not isinstance(weights, list):
        raise TypeError("weights must be a list")
    if len(weights) != len(numbers):
        raise ValueError("weights must have the same length as numbers")
    for w in weights:
        if isinstance(w, bool) or not isinstance(w, (int, float)):
            raise TypeError("weights must contain only int or float values")
        if isinstance(w, float) and (math.isnan(w) or math.isinf(w)):
            raise ValueError("weights must not contain NaN or infinite values")
        if w < 0:
            raise ValueError("weights must not be negative")
    total_weight = math.fsum(weights)
    if total_weight == 0:
        raise ValueError("weights must sum to a positive value")
    weighted_sum = math.fsum(x * w for x, w in zip(numbers, weights))
    try:
        return float(weighted_sum / total_weight)
    except OverflowError:
        raise ValueError("result is too large to represent as a finite float")


def median(numbers: List[T | float]) -> float:
    """Return the median (middle value) of a list of numbers.

    For an odd-length list, returns the middle element after sorting.
    For an even-length list, returns the arithmetic mean of the two middle elements.

    Args:
        numbers: A list of numeric values.

    Returns:
        The median value.

    Raises:
        ValueError: If the list is empty or contains non-finite values.

    Examples:
        >>> median([1, 2, 3, 4, 5])
        3.0
        >>> median([1, 2, 3, 4])
        2.5
        >>> median([5])
        5.0
    """
    if not numbers:
        raise ValueError("Cannot calculate median of empty list")
    if any(isinstance(x, float) and (math.isnan(x) or math.isinf(x)) for x in numbers):
        raise ValueError("numbers must not contain NaN or infinite values")
    sorted_nums = sorted(numbers)
    n = len(sorted_nums)
    mid = n // 2
    if n % 2 == 0:
        try:
            return (float(sorted_nums[mid - 1]) + float(sorted_nums[mid])) / 2.0
        except OverflowError:
            raise ValueError("result is too large to represent as a finite float")
    else:
        try:
            return float(sorted_nums[mid])
        except OverflowError:
            raise ValueError("result is too large to represent as a finite float")


def harmonic_mean(numbers: List[T | float]) -> float:
    """Return the harmonic mean of a list of numbers.

    The harmonic mean is the reciprocal of the arithmetic mean of the reciprocals.

    Args:
        numbers: A list of numeric values.

    Returns:
        The harmonic mean.

    Raises:
        ValueError: If the list is empty or contains zero.

    Examples:
        >>> harmonic_mean([1, 2, 4])
        1.7142857142857142
        >>> harmonic_mean([1, 1, 1])
        1.0
    """
    if not numbers:
        raise ValueError("Cannot calculate harmonic mean of empty list")
    # Check for zeros
    if any(x == 0 for x in numbers):
        raise ValueError("Harmonic mean is undefined for values equal to zero")
    if any(isinstance(x, float) and (math.isnan(x) or math.isinf(x)) for x in numbers):
        raise ValueError("numbers must not contain NaN or infinite values")
    # Scale by the smallest magnitude so every reciprocal stays at or below 1;
    # otherwise a tiny input (e.g. 1e-320) overflows ``1.0 / x`` to ``inf`` and
    # the mean collapses to ``0.0``.
    scale = min(abs(x) for x in numbers)
    scaled_reciprocal_sum = math.fsum(scale / x for x in numbers)
    try:
        return float(len(numbers) * scale / scaled_reciprocal_sum)
    except OverflowError:
        raise ValueError("result is too large to represent as a finite float")


def geometric_mean(numbers: List[T | float]) -> float:
    """Return the geometric mean of a list of numbers.

    The geometric mean is the nth root of the product of the numbers.

    Args:
        numbers: A list of numeric values.

    Returns:
        The geometric mean.

    Raises:
        ValueError: If the list is empty or contains negative values.
        ValueError: If the result is too large to represent as a finite float.

    Examples:
        >>> geometric_mean([1, 2, 3, 4, 5])
        2.6051710846973517
        >>> geometric_mean([1, 1, 1])
        1.0
    """
    if not numbers:
        raise ValueError("Cannot calculate geometric mean of empty list")
    if any(isinstance(x, float) and (math.isnan(x) or math.isinf(x)) for x in numbers):
        raise ValueError("numbers must not contain NaN or infinite values")
    # Check for negatives
    if any(x < 0 for x in numbers):
        raise ValueError("Geometric mean is undefined for negative numbers")
    if any(x == 0 for x in numbers):
        return 0.0
    # Use log-space computation to avoid overflow with large integers.
    # For any positive x, log(geometric_mean) = mean(log(x)).
    try:
        return float(math.exp(math.fsum(math.log(float(x)) for x in numbers) / len(numbers)))
    except OverflowError:
        raise ValueError("result is too large to represent as a finite float")


def median_even(numbers: List[T | float]) -> Tuple[float, float]:
    """Return the two middle values of a sorted list (for even-length lists).

    For odd-length lists, returns the same value twice (the median).

    Args:
        numbers: A list of numeric values.

    Returns:
        A tuple (lower_middle, upper_middle) where:
        - For even length: the two middle values after sorting.
        - For odd length: (median, median).

    Raises:
        ValueError: If the list is empty.

    Examples:
        >>> median_even([1, 2, 3, 4])
        (2.0, 3.0)
        >>> median_even([1, 2, 3])
        (2.0, 2.0)
    """
    if not numbers:
        raise ValueError("Cannot calculate median_even of empty list")
    if any(isinstance(x, float) and (math.isnan(x) or math.isinf(x)) for x in numbers):
        raise ValueError("numbers must not contain NaN or infinite values")
    sorted_nums = sorted(numbers)
    n = len(sorted_nums)
    if n % 2 == 0:
        lower = sorted_nums[n // 2 - 1]
        upper = sorted_nums[n // 2]
        try:
            return (float(lower), float(upper))
        except OverflowError:
            raise ValueError("result is too large to represent as a finite float")
    else:
        try:
            median_val = float(sorted_nums[n // 2])
        except OverflowError:
            raise ValueError("result is too large to represent as a finite float")
        return (median_val, median_val)


def median_grouped(numbers: List[T | float], interval: float = 1.0) -> float:
    """Return the median of grouped continuous data, calculated as the 50th
    percentile using interpolation.

    Each data point is treated as the midpoint of a bin of width *interval*.
    The median is estimated by locating the bin that contains the middle
    position and interpolating within it. This mirrors
    :func:`statistics.median_grouped`.

    Args:
        numbers: A list of numeric values.
        interval: The width of each bin (must be a positive number).

    Returns:
        The interpolated median as a float.

    Raises:
        ValueError: If *numbers* is empty, contains non-finite values,
                    or *interval* is not positive.
        TypeError: If *interval* is not a real number.

    Examples:
        >>> median_grouped([1, 2, 3, 4, 5])
        3.0
        >>> median_grouped([1, 2, 3, 4, 5], interval=2)
        3.0
        >>> median_grouped([6])
        6.0
        >>> median_grouped([1, 2, 3, 4])
        2.5
    """
    if not numbers:
        raise ValueError("Cannot calculate median_grouped of empty list")
    if any(isinstance(x, float) and (math.isnan(x) or math.isinf(x)) for x in numbers):
        raise ValueError("numbers must not contain NaN or infinite values")
    if isinstance(interval, bool) or not isinstance(interval, (int, float)):
        raise TypeError("interval must be a real number")
    if interval <= 0:
        raise ValueError("interval must be positive")

    data = sorted(numbers)
    n = len(data)
    x = data[n // 2]

    # Using O(log n) bisection, find where all the x values occur in the data.
    # All x will lie within data[i:j].
    i = bisect_left(data, x)
    j = bisect_right(data, x, lo=i)

    # Coerce to floats, raising a TypeError if not possible
    try:
        interval = float(interval)
        x = float(x)
    except (TypeError, ValueError):
        raise TypeError("Value cannot be converted to a float")

    # Interpolate the median using the formula for grouped data.
    L = x - interval / 2.0  # Lower limit of the median interval
    cf = i  # Cumulative frequency of the preceding interval
    f = j - i  # Number of elements in the median interval
    return L + interval * (n / 2 - cf) / f


def median_low(numbers: List[T | float]) -> float:
    """Return the low median of a list of numbers.

    For an odd-length list, returns the middle element after sorting.
    For an even-length list, returns the smaller of the two middle elements.

    Args:
        numbers: A list of numeric values.

    Returns:
        The low median value.

    Raises:
        ValueError: If the list is empty or contains non-finite values.

    Examples:
        >>> median_low([1, 2, 3, 4, 5])
        3.0
        >>> median_low([1, 2, 3, 4])
        2.0
        >>> median_low([5])
        5.0
    """
    if not numbers:
        raise ValueError("Cannot calculate median_low of empty list")
    if any(isinstance(x, float) and (math.isnan(x) or math.isinf(x)) for x in numbers):
        raise ValueError("numbers must not contain NaN or infinite values")
    sorted_nums = sorted(numbers)
    n = len(sorted_nums)
    mid = n // 2
    if n % 2 == 0:
        return float(sorted_nums[mid - 1])
    return float(sorted_nums[mid])


def median_high(numbers: List[T | float]) -> float:
    """Return the high median of a list of numbers.

    For an odd-length list, returns the middle element after sorting.
    For an even-length list, returns the larger of the two middle elements.

    Args:
        numbers: A list of numeric values.

    Returns:
        The high median value.

    Raises:
        ValueError: If the list is empty or contains non-finite values.

    Examples:
        >>> median_high([1, 2, 3, 4, 5])
        3.0
        >>> median_high([1, 2, 3, 4])
        3.0
        >>> median_high([5])
        5.0
    """
    if not numbers:
        raise ValueError("Cannot calculate median_high of empty list")
    if any(isinstance(x, float) and (math.isnan(x) or math.isinf(x)) for x in numbers):
        raise ValueError("numbers must not contain NaN or infinite values")
    sorted_nums = sorted(numbers)
    n = len(sorted_nums)
    mid = n // 2
    if n % 2 == 0:
        return float(sorted_nums[mid])
    return float(sorted_nums[mid])


def percentile(numbers: List[T | float], p: float) -> float:
    """Return the p-th percentile of a list of numbers.

    Uses linear interpolation between closest ranks method similar to numpy's
    percentile with method='linear'.

    Args:
        numbers: A list of numeric values.
        p: Percentile to compute (0 <= p <= 100).

    Returns:
        The p-th percentile value.

    Raises:
        ValueError: If the list is empty or p is out of range.

    Examples:
        >>> percentile([1, 2, 3, 4, 5], 50)
        3.0
        >>> percentile([1, 2, 3, 4, 5], 0)
        1.0
        >>> percentile([1, 2, 3, 4, 5], 100)
        5.0
    """
    if not numbers:
        raise ValueError("Cannot calculate percentile of empty list")
    if any(isinstance(x, float) and (math.isnan(x) or math.isinf(x)) for x in numbers):
        raise ValueError("numbers must not contain NaN or infinite values")
    if not 0 <= p <= 100:
        raise ValueError("Percentile must be between 0 and 100 inclusive")
    sorted_nums = sorted(numbers)
    n = len(sorted_nums)
    # Method: linear interpolation between closest ranks
    # Compute the rank: r = p/100 * (n - 1) + 1
    # Then split into integer part and fraction
    if n == 1:
        try:
            return float(sorted_nums[0])
        except OverflowError:
            raise ValueError("result is too large to represent as a finite float")
    rank = (p / 100.0) * (n - 1) + 1
    lower_idx = int(math.floor(rank) - 1)  # zero-indexed
    upper_idx = int(math.ceil(rank) - 1)
    weight = rank - math.floor(rank)
    if lower_idx == upper_idx:
        try:
            return float(sorted_nums[lower_idx])
        except OverflowError:
            raise ValueError("result is too large to represent as a finite float")
    try:
        lower_val = float(sorted_nums[lower_idx])
        upper_val = float(sorted_nums[upper_idx])
    except OverflowError:
        raise ValueError("result is too large to represent as a finite float")
    return lower_val + weight * (upper_val - lower_val)


def quantiles(numbers: List[T | float], n: int = 4) -> List[float]:
    """Return the ``n - 1`` cut points dividing *numbers* into *n* equal intervals.

    The cut points are the ``100 * i / n`` percentiles for ``i`` in
    ``1 .. n - 1``, computed with the same linear interpolation as
    :func:`percentile`. This is the quantile counterpart of :func:`percentile`,
    which returns a single cut point: ``quantiles(data, 4)`` returns the three
    quartiles, ``quantiles(data, 10)`` the nine deciles, and so on. With
    ``n == 1`` there are no interior cut points and an empty list is returned.

    Args:
        numbers: A list of numeric values.
        n: The number of equal-probability intervals (at least one).

    Returns:
        A list of ``n - 1`` cut points in ascending order.

    Raises:
        ValueError: If the list is empty, contains non-finite values, or ``n``
            is less than one.
        TypeError: If ``n`` is not an int.

    Examples:
        >>> quantiles([1, 2, 3, 4, 5], 4)
        [2.0, 3.0, 4.0]
        >>> quantiles([1, 2, 3, 4], 2)
        [2.5]
        >>> quantiles([1, 2, 3, 4, 5], 1)
        []
    """
    if not numbers:
        raise ValueError("Cannot calculate quantiles of empty list")
    if any(isinstance(x, float) and (math.isnan(x) or math.isinf(x)) for x in numbers):
        raise ValueError("numbers must not contain NaN or infinite values")
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("n must be an int")
    if n < 1:
        raise ValueError("n must be at least one")
    return [percentile(numbers, 100.0 * i / n) for i in range(1, n)]


def covariance(x: List[T | float], y: List[T | float]) -> float:
    """Return the sample covariance of two lists of numbers.

    Args:
        x: First list of numeric values.
        y: Second list of numeric values.

    Returns:
        The sample covariance.

    Raises:
        ValueError: If the lists are empty, have different lengths,
                    or have fewer than 2 elements.

    Examples:
        >>> covariance([1, 2, 3, 4, 5], [5, 4, 3, 2, 1])
        -2.5
        >>> covariance([1, 2, 3], [1, 2, 3])
        1.0
    """
    if not x or not y:
        raise ValueError("Cannot calculate covariance of empty list")
    if len(x) != len(y):
        raise ValueError("Both lists must have the same length")
    if len(x) < 2:
        raise ValueError("Covariance requires at least two elements")
    if any(isinstance(v, float) and (math.isnan(v) or math.isinf(v)) for v in (*x, *y)):
        raise ValueError("numbers must not contain NaN or infinite values")
    try:
        mean_x = sum(x) / len(x)
        mean_y = sum(y) / len(y)
        cov = sum((xi - mean_x) * (yi - mean_y) for xi, yi in zip(x, y))
        return cov / (len(x) - 1)
    except OverflowError:
        raise ValueError("result is too large to represent as a finite float")


def correlation(x: List[T | float], y: List[T | float]) -> float:
    """Return the Pearson correlation coefficient of two lists.

    The computation scales deviations by their peak magnitude before squaring,
    so large but finite inputs (around ``1e155`` and above) do not overflow the
    intermediate sum of squares; the result stays within ``[-1, 1]``.

    Args:
        x: First list of numeric values.
        y: Second list of numeric values.

    Returns:
        The correlation coefficient between -1 and 1.

    Raises:
        ValueError: If the lists are empty, have different lengths,
                    have fewer than 2 elements, or have zero variance.
        ValueError: If the result is too large to represent as a finite float.

    Examples:
        >>> correlation([1, 2, 3, 4, 5], [5, 4, 3, 2, 1])
        -1.0
        >>> correlation([1, 2, 3], [1, 2, 3])
        1.0
    """
    if not x or not y:
        raise ValueError("Cannot calculate correlation of empty list")
    if len(x) != len(y):
        raise ValueError("Both lists must have the same length")
    if len(x) < 2:
        raise ValueError("Correlation requires at least two elements")
    if any(isinstance(v, float) and (math.isnan(v) or math.isinf(v)) for v in (*x, *y)):
        raise ValueError("numbers must not contain NaN or infinite values")
    try:
        mean_x = sum(x) / len(x)
        mean_y = sum(y) / len(y)
        # Compute covariance and variances on deviations scaled by their peak
        # magnitude. Squaring raw deviations around ``1e155`` overflows the
        # finite float range even though the correlation is bounded to
        # ``[-1, 1]``; scaling first keeps every intermediate finite.
        dx = [xi - mean_x for xi in x]
        dy = [yi - mean_y for yi in y]
        scale_x = max(abs(v) for v in dx)
        scale_y = max(abs(v) for v in dy)
        if scale_x == 0 or scale_y == 0:
            raise ValueError("Correlation is undefined when variance is zero")
        sx = [v / scale_x for v in dx]
        sy = [v / scale_y for v in dy]
        cov = sum(a * b for a, b in zip(sx, sy))
        var_x = sum(a * a for a in sx)
        var_y = sum(b * b for b in sy)
        return cov / math.sqrt(var_x * var_y)
    except OverflowError:
        raise ValueError("result is too large to represent as a finite float")


def z_score(numbers: List[T | float]) -> List[float]:
    """Return the z-scores (standard scores) of a list of numbers.

    Each z-score is (x - mean) / population standard deviation.

    The standard deviation is computed on deviations scaled by their peak
    magnitude, so large but finite inputs (around ``1e155`` and above) do not
    overflow the intermediate variance.

    Args:
        numbers: A list of numeric values.

    Returns:
        A list of z-scores corresponding to each input number.

    Raises:
        ValueError: If the list is empty or if the standard deviation is zero
                    (e.g., all values are identical).
        ValueError: If the result is too large to represent as a finite float.

    Examples:
        >>> z_score([1, 2, 3, 4, 5])
        [-1.414213562373095, -0.7071067811865475, 0.0, 0.7071067811865475, 1.414213562373095]
    """
    if not numbers:
        raise ValueError("Cannot calculate z-scores of empty list")
    if any(isinstance(x, float) and (math.isnan(x) or math.isinf(x)) for x in numbers):
        raise ValueError("numbers must not contain NaN or infinite values")
    try:
        mean_val = sum(numbers) / len(numbers)
        # Population standard deviation, computed on deviations scaled by their
        # peak magnitude. Squaring raw deviations around ``1e155`` overflows the
        # finite float range even though the z-scores are finite; scaling first
        # keeps every intermediate finite.
        deviations = [x - mean_val for x in numbers]
        scale = max(abs(v) for v in deviations)
        if scale == 0:
            raise ValueError("Standard deviation is zero; cannot compute z-scores")
        scaled = [v / scale for v in deviations]
        variance = sum(s * s for s in scaled) / len(numbers)
        std_dev = math.sqrt(variance)
        return [s / std_dev for s in scaled]
    except OverflowError:
        raise ValueError("result is too large to represent as a finite float")


def normalize(numbers: List[T | float]) -> List[float]:
    """Normalize a list of numbers to the range [0, 1] using min-max scaling.

    Args:
        numbers: A list of numeric values.

    Returns:
        A list of normalized values where min maps to 0 and max maps to 1.
        If all values are equal, returns a list of 0.0.

    Raises:
        ValueError: If the list is empty or contains non-finite values
            (NaN or infinity).

    Examples:
        >>> normalize([1, 2, 3, 4, 5])
        [0.0, 0.25, 0.5, 0.75, 1.0]
        >>> normalize([5, 5, 5])
        [0.0, 0.0, 0.0]
    """
    if not numbers:
        raise ValueError("Cannot normalize empty list")
    if any(isinstance(x, float) and (math.isnan(x) or math.isinf(x)) for x in numbers):
        raise ValueError("numbers must not contain NaN or infinite values")
    min_val = min(numbers)
    max_val = max(numbers)
    if min_val == max_val:
        return [0.0 for _ in numbers]
    scale = max_val - min_val
    return [(x - min_val) / scale for x in numbers]


def mode(numbers: List[T | float]) -> T | float:
    """Return the most common value in a list of numbers.

    Args:
        numbers: A list of numeric values.

    Returns:
        The most common value. When several values tie for most common,
        the first one encountered is returned.

    Raises:
        ValueError: If the list is empty.

    Examples:
        >>> mode([1, 2, 2, 3, 3, 3])
        3
        >>> mode([1, 1, 2, 2])
        1
    """
    if not numbers:
        raise ValueError("Cannot calculate mode of empty list")
    counts: dict[T | float, int] = {}
    for x in numbers:
        counts[x] = counts.get(x, 0) + 1
    best: T | float = numbers[0]
    best_count = 0
    for x in numbers:
        if counts[x] > best_count:
            best = x
            best_count = counts[x]
    return best


def multimode(numbers: List[T | float]) -> List[T | float]:
    """Return a list of the most common values in a list of numbers.

    Args:
        numbers: A list of numeric values.

    Returns:
        A list of the most common values, in the order first encountered.

    Raises:
        ValueError: If the list is empty.

    Examples:
        >>> multimode([1, 2, 2, 3, 3, 3])
        [3]
        >>> multimode([1, 1, 2, 2])
        [1, 2]
        >>> multimode([5])
        [5]
    """
    if not numbers:
        raise ValueError("Cannot calculate multimode of empty list")
    counts: dict[T | float, int] = {}
    for x in numbers:
        counts[x] = counts.get(x, 0) + 1
    max_count = max(counts.values())
    modes: list[T | float] = []
    for x in numbers:
        if counts[x] == max_count and x not in modes:
            modes.append(x)
    return modes


def variance(numbers: List[T | float]) -> float:
    """Return the sample variance of a list of numbers.

    Args:
        numbers: A list of numeric values.

    Returns:
        The sample variance (sum of squared deviations divided by n - 1).

    Raises:
        ValueError: If the list has fewer than two elements or contains
            non-finite values.

    Examples:
        >>> variance([1, 2, 3, 4, 5])
        2.5
    """
    if len(numbers) < 2:
        raise ValueError("variance requires at least two elements")
    if any(isinstance(x, float) and (math.isnan(x) or math.isinf(x)) for x in numbers):
        raise ValueError("numbers must not contain NaN or infinite values")
    mean_val = sum(numbers) / len(numbers)
    try:
        return sum((x - mean_val) ** 2 for x in numbers) / (len(numbers) - 1)
    except OverflowError:
        raise ValueError("result is too large to represent as a finite float")


def pvariance(numbers: List[T | float]) -> float:
    """Return the population variance of a list of numbers.

    Args:
        numbers: A list of numeric values.

    Returns:
        The population variance (sum of squared deviations divided by n).

    Raises:
        ValueError: If the list is empty or contains non-finite values.

    Examples:
        >>> pvariance([1, 2, 3, 4, 5])
        2.0
    """
    if not numbers:
        raise ValueError("Cannot calculate pvariance of empty list")
    if any(isinstance(x, float) and (math.isnan(x) or math.isinf(x)) for x in numbers):
        raise ValueError("numbers must not contain NaN or infinite values")
    mean_val = sum(numbers) / len(numbers)
    try:
        return sum((x - mean_val) ** 2 for x in numbers) / len(numbers)
    except OverflowError:
        raise ValueError("result is too large to represent as a finite float")


def stdev(numbers: List[T | float]) -> float:
    """Return the sample standard deviation of a list of numbers.

    Args:
        numbers: A list of numeric values.

    Returns:
        The sample standard deviation (square root of the sample variance).

    Raises:
        ValueError: If the list has fewer than two elements or contains
            non-finite values.

    Examples:
        >>> stdev([1, 2, 3, 4, 5])
        1.5811388300841898
    """
    return math.sqrt(variance(numbers))


def pstdev(numbers: List[T | float]) -> float:
    """Return the population standard deviation of a list of numbers.

    Args:
        numbers: A list of numeric values.

    Returns:
        The population standard deviation (square root of the population
        variance).

    Raises:
        ValueError: If the list is empty or contains non-finite values.

    Examples:
        >>> pstdev([1, 2, 3, 4, 5])
        1.4142135623730951
    """
    return math.sqrt(pvariance(numbers))


def linear_regression(
    x: List[T | float],
    y: List[T | float],
    *,
    proportional: bool = False,
) -> LinearRegression:
    """Return the slope and intercept of simple linear regression.

    Estimates parameters using ordinary least squares. Simple linear
    regression describes the relationship between an independent variable
    *x* and a dependent variable *y* in terms of a linear function:

        y = slope * x + intercept + noise

    If *proportional* is true, the data is fit to a line passing through
    the origin (intercept is 0.0).

    Args:
        x: Independent variable values.
        y: Dependent variable values.
        proportional: If True, fit a line through the origin (intercept=0).

    Returns:
        A :class:`LinearRegression` named tuple with `slope` and `intercept`
        fields.

    Raises:
        ValueError: If the lists are empty, have different lengths,
                    have fewer than 2 elements (or 1 if proportional),
                    or contain non-finite values.
        ValueError: If all x values are identical (zero variance) when
                    *proportional* is False.

    Examples:
        >>> x = [1, 2, 3, 4, 5]
        >>> y = [2, 4, 6, 8, 10]
        >>> lr = linear_regression(x, y)
        >>> lr.slope
        2.0
        >>> lr.intercept
        0.0
        >>> lr = linear_regression(x, y, proportional=True)
        >>> lr.slope
        2.0
        >>> lr.intercept
        0.0
    """
    if not x or not y:
        raise ValueError("Cannot calculate linear regression of empty list")
    if len(x) != len(y):
        raise ValueError("Both lists must have the same length")
    if any(isinstance(v, float) and (math.isnan(v) or math.isinf(v)) for v in (*x, *y)):
        raise ValueError("values must not contain NaN or infinite values")

    n = len(x)
    if proportional:
        if n < 1:
            raise ValueError("proportional linear regression requires at least one element")
    else:
        if n < 2:
            raise ValueError("linear regression requires at least two elements")

    try:
        if proportional:
            # Fit y = slope * x (through origin)
            sum_xy = sum(xi * yi for xi, yi in zip(x, y))
            sum_xx = sum(xi * xi for xi in x)
            if sum_xx == 0:
                raise ValueError("sum of x squared is zero; slope is undefined")
            slope = sum_xy / sum_xx
            intercept = 0.0
        else:
            # Fit y = slope * x + intercept
            mean_x = sum(x) / n
            mean_y = sum(y) / n
            sum_dx_dy = sum((xi - mean_x) * (yi - mean_y) for xi, yi in zip(x, y))
            sum_dx_dx = sum((xi - mean_x) ** 2 for xi in x)
            if sum_dx_dx == 0:
                raise ValueError("x values are constant; slope is undefined")
            slope = sum_dx_dy / sum_dx_dx
            intercept = mean_y - slope * mean_x

        try:
            return LinearRegression(float(slope), float(intercept))
        except OverflowError:
            raise ValueError("result is too large to represent as a finite float")
    except OverflowError:
        raise ValueError("result is too large to represent as a finite float")


class NormalDist:
    """Normal distribution of a random variable.

    Wraps :class:`statistics.NormalDist` with input validation.

    Args:
        mu: Mean of the distribution (default 0.0).
        sigma: Standard deviation of the distribution (default 1.0).

    Raises:
        TypeError: If *mu* or *sigma* is not a real number.
        ValueError: If *sigma* is negative or non-finite.

    Examples:
        >>> dist = NormalDist(0.0, 1.0)
        >>> dist.mean
        0.0
        >>> dist.stdev
        1.0
        >>> dist.pdf(0.0)  # doctest: +ELLIPSIS
        0.39894228...
        >>> dist.cdf(0.0)
        0.5
    """

    __slots__ = ("_mu", "_sigma", "_variance")

    def __init__(self, mu: float = 0.0, sigma: float = 1.0):
        if isinstance(mu, bool) or not isinstance(mu, (int, float)):
            raise TypeError("mu must be a real number")
        if isinstance(sigma, bool) or not isinstance(sigma, (int, float)):
            raise TypeError("sigma must be a real number")
        if isinstance(mu, float) and (math.isnan(mu) or math.isinf(mu)):
            raise ValueError("mu must be finite")
        if isinstance(sigma, float) and (math.isnan(sigma) or math.isinf(sigma)):
            raise ValueError("sigma must be finite")
        if sigma < 0:
            raise ValueError("sigma must be non-negative")

        self._mu = float(mu)
        self._sigma = float(sigma)
        self._variance = self._sigma * self._sigma

    @property
    def mean(self) -> float:
        """Arithmetic mean of the normal distribution."""
        return self._mu

    @property
    def median(self) -> float:
        """Return the median of the normal distribution."""
        return self._mu

    @property
    def mode(self) -> float:
        """Return the mode of the normal distribution."""
        return self._mu

    @property
    def stdev(self) -> float:
        """Standard deviation of the normal distribution."""
        return self._sigma

    @property
    def variance(self) -> float:
        """Variance of the normal distribution."""
        return self._variance

    def pdf(self, x: float) -> float:
        """Probability density function. P(x <= X < x+dx) / dx

        Args:
            x: The value at which to evaluate the PDF.

        Returns:
            The probability density at *x*.

        Raises:
            TypeError: If *x* is not a real number.
            ValueError: If *x* is non-finite.

        Examples:
            >>> dist = NormalDist(0.0, 1.0)
            >>> dist.pdf(0.0)  # doctest: +ELLIPSIS
            0.39894228...
        """
        if isinstance(x, bool) or not isinstance(x, (int, float)):
            raise TypeError("x must be a real number")
        if isinstance(x, float) and (math.isnan(x) or math.isinf(x)):
            raise ValueError("x must be finite")
        if self._sigma == 0:
            # Degenerate distribution: probability density is infinite at mu
            # and 0 elsewhere. We return 0.0 for x != mu and inf for x == mu.
            # For practical purposes, return 0.0 when sigma == 0.
            return 0.0
        try:
            return math.exp(-0.5 * ((x - self._mu) / self._sigma) ** 2) / (
                self._sigma * math.sqrt(2 * math.pi)
            )
        except OverflowError:
            return 0.0

    def cdf(self, x: float) -> float:
        """Cumulative distribution function. P(X <= x)

        Args:
            x: The value at which to evaluate the CDF.

        Returns:
            The cumulative probability up to *x*.

        Raises:
            TypeError: If *x* is not a real number.
            ValueError: If *x* is NaN.

        Examples:
            >>> dist = NormalDist(0.0, 1.0)
            >>> dist.cdf(0.0)
            0.5
            >>> dist.cdf(float("-inf"))
            0.0
            >>> dist.cdf(float("inf"))
            1.0
        """
        if isinstance(x, bool) or not isinstance(x, (int, float)):
            raise TypeError("x must be a real number")
        if isinstance(x, float) and math.isnan(x):
            raise ValueError("x must not be NaN")
        if math.isinf(x):
            return 0.0 if x < 0 else 1.0
        if self._sigma == 0:
            return 1.0 if x >= self._mu else 0.0
        try:
            z = (x - self._mu) / (self._sigma * math.sqrt(2))
            return 0.5 * (1.0 + math.erf(z))
        except OverflowError:
            return 1.0 if x >= self._mu else 0.0

    def inv_cdf(self, p: float) -> float:
        """Inverse cumulative distribution function. x : P(X <= x) = p

        Args:
            p: The probability (must be between 0 and 1 inclusive).

        Returns:
            The value *x* such that P(X <= x) = *p*.

        Raises:
            TypeError: If *p* is not a real number.
            ValueError: If *p* is not in [0, 1] or is non-finite.

        Examples:
            >>> dist = NormalDist(0.0, 1.0)
            >>> round(dist.inv_cdf(0.5), 10)
            0.0
        """
        if isinstance(p, bool) or not isinstance(p, (int, float)):
            raise TypeError("p must be a real number")
        if isinstance(p, float) and (math.isnan(p) or math.isinf(p)):
            raise ValueError("p must be finite")
        if not 0.0 <= p <= 1.0:
            raise ValueError("p must be between 0 and 1 inclusive")
        if self._sigma == 0:
            return self._mu
        if p == 0.0:
            return float("-inf")
        if p == 1.0:
            return float("inf")
        if p == 0.5:
            return self._mu
        # Probit function approximation (Peter John Acklam's algorithm)
        # Coefficients for rational approximation
        c0, c1, c2 = 2.515517, 0.802853, 0.010328
        d1, d2, d3 = 1.432788, 0.189269, 0.001308
        if p < 0.5:
            t = math.sqrt(-2.0 * math.log(p))
        else:
            t = math.sqrt(-2.0 * math.log(1.0 - p))
        num = c0 + c1 * t + c2 * t * t
        den = 1.0 + d1 * t + d2 * t * t + d3 * t * t * t
        z = t - num / den
        if p < 0.5:
            z = -z
        return self._mu + self._sigma * z

    def quantiles(self, n: int = 4) -> List[float]:
        """Divide into *n* continuous intervals with equal probability.

        Args:
            n: The number of equal-probability intervals (at least 1).

        Returns:
            A list of *n - 1* cut points separating the intervals.

        Raises:
            TypeError: If *n* is not an int.
            ValueError: If *n* is less than 1.

        Examples:
            >>> dist = NormalDist(0.0, 1.0)
            >>> [round(x, 8) for x in dist.quantiles(4)]  # quartiles
            [-0.67418914, 0.0, 0.67418914]
        """
        if isinstance(n, bool) or not isinstance(n, int):
            raise TypeError("n must be an int")
        if n < 1:
            raise ValueError("n must be at least 1")
        if n == 1:
            return []
        if self._sigma == 0:
            return [self._mu] * (n - 1)
        probs = [i / n for i in range(1, n)]
        return [self.inv_cdf(p) for p in probs]

    def zscore(self, x: float) -> float:
        """Compute the Standard Score. (x - mean) / stdev

        Args:
            x: The value to standardize.

        Returns:
            The z-score of *x*.

        Raises:
            TypeError: If *x* is not a real number.
            ValueError: If *x* is non-finite or *sigma* is zero.

        Examples:
            >>> dist = NormalDist(0.0, 1.0)
            >>> dist.zscore(1.0)
            1.0
        """
        if isinstance(x, bool) or not isinstance(x, (int, float)):
            raise TypeError("x must be a real number")
        if isinstance(x, float) and (math.isnan(x) or math.isinf(x)):
            raise ValueError("x must be finite")
        if self._sigma == 0:
            raise ValueError("zscore undefined for sigma == 0")
        return (x - self._mu) / self._sigma

    def overlap(self, other: "NormalDist") -> float:
        """Compute the overlapping coefficient (OVL) between two normal distributions.

        Measures the agreement between two normal probability distributions.
        Returns a value between 0.0 and 1.0 giving the overlapping area.

        Args:
            other: Another NormalDist instance.

        Returns:
            The overlapping coefficient (0.0 to 1.0).

        Raises:
            TypeError: If *other* is not a NormalDist.
            ValueError: If either distribution has sigma == 0.

        Examples:
            >>> N1 = NormalDist(2.4, 1.6)
            >>> N2 = NormalDist(3.2, 2.0)
            >>> N1.overlap(N2)  # doctest: +ELLIPSIS
            0.80350506...
        """
        if not isinstance(other, NormalDist):
            raise TypeError("other must be a NormalDist")
        if self._sigma == 0 or other._sigma == 0:
            raise ValueError("overlap() not defined when sigma is zero")

        # Sort to ensure commutativity (by sigma, then mu)
        X, Y = self, other
        if (Y._sigma, Y._mu) < (X._sigma, X._mu):
            X, Y = Y, X

        X_var, Y_var = X._variance, Y._variance
        dv = Y_var - X_var
        dm = abs(Y._mu - X._mu)

        if dv == 0:
            # Equal variances: OVL = 1 - erf(dm / (2 * sigma * sqrt(2)))
            return 1.0 - math.erf(dm / (2.0 * X._sigma * math.sqrt(2)))

        # Different variances: find intersection points
        a = X._mu * Y_var - Y._mu * X_var
        b = X._sigma * Y._sigma * math.sqrt(dm * dm + dv * math.log(Y_var / X_var))
        x1 = (a + b) / dv
        x2 = (a - b) / dv

        # OVL = 1 - (|Y.cdf(x1) - X.cdf(x1)| + |Y.cdf(x2) - X.cdf(x2)|)
        return 1.0 - (abs(Y.cdf(x1) - X.cdf(x1)) + abs(Y.cdf(x2) - X.cdf(x2)))

    @classmethod
    def from_samples(cls, data: List[float]) -> "NormalDist":
        """Make a normal distribution instance from sample data.

        Uses the sample mean and sample standard deviation.

        Args:
            data: A list of sample values.

        Returns:
            A NormalDist with mu=mean(data) and sigma=stdev(data).

        Raises:
            ValueError: If *data* has fewer than 2 elements or contains
                        non-finite values.
            TypeError: If *data* is not a list or contains non-numeric values.

        Examples:
            >>> dist = NormalDist.from_samples([1, 2, 3, 4, 5])
            >>> dist.mean  # doctest: +ELLIPSIS
            3.0...
        """
        if not isinstance(data, list):
            raise TypeError("data must be a list")
        if len(data) < 2:
            raise ValueError("from_samples requires at least two data points")
        for x in data:
            if isinstance(x, bool) or not isinstance(x, (int, float)):
                raise TypeError("data must contain only real numbers")
            if isinstance(x, float) and (math.isnan(x) or math.isinf(x)):
                raise ValueError("data must not contain NaN or infinite values")
        mu = sum(data) / len(data)
        # Sample standard deviation
        variance = sum((x - mu) ** 2 for x in data) / (len(data) - 1)
        sigma = math.sqrt(variance)
        return cls(mu, sigma)

    def samples(self, n: int, *, seed: int | None = None) -> List[float]:
        """Generate *n* samples for a given mean and standard deviation.

        Args:
            n: Number of samples to generate.
            seed: Optional seed for reproducibility.

        Returns:
            A list of *n* samples from the distribution.

        Raises:
            TypeError: If *n* is not an int, or *seed* is not an int or None.
            ValueError: If *n* is negative.

        Examples:
            >>> dist = NormalDist(0.0, 1.0)
            >>> len(dist.samples(5, seed=42))
            5
        """
        if isinstance(n, bool) or not isinstance(n, int):
            raise TypeError("n must be an int")
        if n < 0:
            raise ValueError("n must be non-negative")
        if seed is not None and (isinstance(seed, bool) or not isinstance(seed, int)):
            raise TypeError("seed must be an int or None")
        import random

        rng = random.Random(seed) if seed is not None else random
        return [rng.gauss(self._mu, self._sigma) for _ in range(n)]

    def __repr__(self) -> str:
        return f"NormalDist(mu={self._mu}, sigma={self._sigma})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, NormalDist):
            return NotImplemented
        return self._mu == other._mu and self._sigma == other._sigma

    def __hash__(self) -> int:
        return hash((self._mu, self._sigma))

    def __add__(self, other: float | "NormalDist") -> "NormalDist":
        if isinstance(other, (int, float)) and not isinstance(other, bool):
            return NormalDist(self._mu + other, self._sigma)
        if isinstance(other, NormalDist):
            return NormalDist(
                self._mu + other._mu, math.sqrt(self._variance + other._variance)
            )
        return NotImplemented

    def __radd__(self, other: float) -> "NormalDist":
        return self.__add__(other)

    def __sub__(self, other: float | "NormalDist") -> "NormalDist":
        if isinstance(other, (int, float)) and not isinstance(other, bool):
            return NormalDist(self._mu - other, self._sigma)
        if isinstance(other, NormalDist):
            return NormalDist(
                self._mu - other._mu, math.sqrt(self._variance + other._variance)
            )
        return NotImplemented

    def __rsub__(self, other: float) -> "NormalDist":
        if isinstance(other, (int, float)) and not isinstance(other, bool):
            return NormalDist(other - self._mu, self._sigma)
        return NotImplemented

    def __mul__(self, other: float) -> "NormalDist":
        if isinstance(other, (int, float)) and not isinstance(other, bool):
            return NormalDist(self._mu * other, self._sigma * abs(other))
        return NotImplemented

    def __rmul__(self, other: float) -> "NormalDist":
        return self.__mul__(other)

    def __truediv__(self, other: float) -> "NormalDist":
        if isinstance(other, (int, float)) and not isinstance(other, bool):
            if other == 0:
                raise ZeroDivisionError("division by zero")
            return NormalDist(self._mu / other, self._sigma / abs(other))
        return NotImplemented

    def __neg__(self) -> "NormalDist":
        return NormalDist(-self._mu, self._sigma)

    def __pos__(self) -> "NormalDist":
        return NormalDist(self._mu, self._sigma)


def sumprod(x: List[T | float], y: List[T | float]) -> float:
    """Return the sum of products of two lists of numbers.

    Mirrors :func:`statistics.sumprod`, computing ``sum(a * b for a, b in
    zip(x, y))`` using :func:`math.fsum` for improved numerical accuracy.

    Args:
        x: First list of numeric values.
        y: Second list of numeric values.

    Returns:
        The sum of products of the paired elements.

    Raises:
        ValueError: If the lists are empty or have different lengths.
        ValueError: If the result is not finite.

    Examples:
        >>> sumprod([1, 2, 3], [4, 5, 6])
        32.0
        >>> sumprod([1.5, 2.5], [2.0, 4.0])
        13.0
    """
    if not x or not y:
        raise ValueError("Cannot calculate sumprod of empty list")
    if len(x) != len(y):
        raise ValueError("Both lists must have the same length")
    if any(isinstance(v, float) and (math.isnan(v) or math.isinf(v)) for v in (*x, *y)):
        raise ValueError("numbers must not contain NaN or infinite values")
    try:
        return math.fsum(a * b for a, b in zip(x, y))
    except OverflowError:
        raise ValueError("result is too large to represent as a finite float")
