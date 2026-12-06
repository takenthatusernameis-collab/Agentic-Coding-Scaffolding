"""Statistical utility functions for data analysis."""

import math
from bisect import bisect_left, bisect_right
from typing import List, Tuple, TypeVar

T = TypeVar("T", int, float)
__all__ = [
    "T",
    "correlation",
    "covariance",
    "fmean",
    "geometric_mean",
    "harmonic_mean",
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
