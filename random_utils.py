"""Random number generation and sampling utilities."""

import math
import random
from typing import List, Optional, Sequence, TypeVar

T = TypeVar("T")


def _seed_rng(seed: Optional[int]) -> random.Random:
    """Create a seeded ``random.Random`` instance for reproducible results."""
    return random.Random(seed)


def random_int(low: int, high: int, seed: Optional[int] = None) -> int:
    """Return a random integer N such that ``low <= N <= high``.

    Args:
        low: The inclusive lower bound of the range.
        high: The inclusive upper bound of the range.
        seed: Optional seed for reproducible results. When provided, the
            returned value is deterministic for a given seed.

    Returns:
        A random integer in the inclusive range ``[low, high]``.

    Raises:
        ValueError: If ``low`` is greater than ``high``.

    Examples:
        >>> random_int(1, 10, seed=42) == random_int(1, 10, seed=42)
        True
    """
    if low > high:
        raise ValueError("low must be <= high")
    return _seed_rng(seed).randint(low, high)


def random_randrange(
    start: int,
    stop: Optional[int] = None,
    step: int = 1,
    seed: Optional[int] = None,
) -> int:
    """Return a randomly selected element from ``range(start, stop[, step])``.

    This mirrors :func:`random.randrange`. When only *start* is given, it is
    treated as the exclusive stop with the range beginning at 0. When *stop* is
    given, the range is ``[start, stop)`` stepped by *step*.

    Args:
        start: The start of the range (or the exclusive stop if *stop* is None).
        stop: The exclusive end of the range. When None, *start* is the stop and
            the range begins at 0.
        step: The step between consecutive values (must be non-zero).
        seed: Optional seed for reproducible results.

    Returns:
        A randomly selected element from the range.

    Raises:
        TypeError: If any argument is not an int (including bool), or if *step*
            is zero.
        ValueError: If the range is empty.

    Examples:
        >>> random_randrange(10, seed=1) in range(10)
        True
        >>> random_randrange(1, 10, seed=2) in range(1, 10)
        True
        >>> random_randrange(0, 10, 2, seed=3) in range(0, 10, 2)
        True
    """
    if isinstance(start, bool) or not isinstance(start, int):
        raise TypeError("start must be an int")
    if stop is None:
        stop = start
        start = 0
    else:
        if isinstance(stop, bool) or not isinstance(stop, int):
            raise TypeError("stop must be an int")
    if isinstance(step, bool) or not isinstance(step, int):
        raise TypeError("step must be an int")
    if step == 0:
        raise ValueError("step must not be zero")
    return _seed_rng(seed).randrange(start, stop, step)


def random_choice(items: Sequence[T], seed: Optional[int] = None) -> T:
    """Return a random element from ``items``.

    Args:
        items: A non-empty sequence to choose from.
        seed: Optional seed for reproducible results.

    Returns:
        A randomly selected element.

    Raises:
        ValueError: If ``items`` is empty.

    Examples:
        >>> random_choice(["a", "b", "c"], seed=0) in ("a", "b", "c")
        True
    """
    if len(items) == 0:
        raise ValueError("Cannot choose from an empty sequence")
    return _seed_rng(seed).choice(items)


def random_sample(items: Sequence[T], n: int, seed: Optional[int] = None) -> List[T]:
    """Return ``n`` unique elements sampled without replacement.

    Args:
        items: A sequence to sample from.
        n: The number of elements to sample.
        seed: Optional seed for reproducible results.

    Returns:
        A list of ``n`` randomly selected, unique elements.

    Raises:
        ValueError: If ``items`` is empty, if ``n`` is negative, or if
            ``n`` is greater than the number of items.

    Examples:
        >>> len(random_sample([1, 2, 3, 4], 2, seed=1))
        2
    """
    if len(items) == 0:
        raise ValueError("Cannot sample from an empty sequence")
    if n < 0:
        raise ValueError("n must be non-negative")
    if n > len(items):
        raise ValueError("n cannot be greater than the number of items")
    return _seed_rng(seed).sample(list(items), n)


def random_shuffle(items: Sequence[T], seed: Optional[int] = None) -> List[T]:
    """Return a shuffled copy of ``items``.

    The original sequence is not modified.

    Args:
        items: The sequence to shuffle.
        seed: Optional seed for reproducible results.

    Returns:
        A new list containing the elements of ``items`` in random order.

    Raises:
        ValueError: If ``items`` is empty.

    Examples:
        >>> random_shuffle([1, 2, 3, 4], seed=7) != [1, 2, 3, 4]
        True
    """
    if len(items) == 0:
        raise ValueError("Cannot shuffle an empty sequence")
    shuffled = list(items)
    _seed_rng(seed).shuffle(shuffled)
    return shuffled


def weighted_choice(
    items: Sequence[T],
    weights: Sequence[float],
    seed: Optional[int] = None,
) -> T:
    """Return an element from ``items`` chosen with probability proportional to ``weights``.

    Args:
        items: A non-empty sequence to choose from.
        weights: A sequence of non-negative weights, one per item.
        seed: Optional seed for reproducible results.

    Returns:
        A randomly selected element, weighted by ``weights``.

    Raises:
        ValueError: If ``items`` is empty, if ``weights`` length does not
            match ``items`` length, or if any weight is negative.

    Examples:
        >>> weighted_choice(["a", "b"], [0, 1], seed=5) == "b"
        True
    """
    if len(items) == 0:
        raise ValueError("Cannot choose from an empty sequence")
    if len(weights) != len(items):
        raise ValueError("weights length must match items length")
    if any(w < 0 or not math.isfinite(w) for w in weights):
        raise ValueError("weights must be non-negative")
    if sum(weights) == 0:
        raise ValueError("weights must sum to a positive value")
    return _seed_rng(seed).choices(items, weights=weights, k=1)[0]


def random_uniform(low: float, high: float, seed: Optional[int] = None) -> float:
    """Return a random floating-point number N such that ``low <= N <= high``.

    Args:
        low: The inclusive lower bound of the range.
        high: The inclusive upper bound of the range.
        seed: Optional seed for reproducible results.

    Returns:
        A random float in the inclusive range ``[low, high]``.

    Raises:
        TypeError: If ``low`` or ``high`` is not a number (including bool).
        ValueError: If ``low`` or ``high`` is not finite (NaN or ±inf), or if
            ``low`` is greater than ``high``.

    Examples:
        >>> 0 <= random_uniform(0, 1, seed=11) <= 1
        True
    """
    for arg, name in ((low, "low"), (high, "high")):
        if isinstance(arg, bool) or not isinstance(arg, (int, float)):
            raise TypeError(f"{name} must be a number, got {type(arg).__name__}")
        if isinstance(arg, float) and not math.isfinite(arg):
            raise ValueError(f"{name} must be finite")
    if low > high:
        raise ValueError("low must be <= high")
    return _seed_rng(seed).uniform(low, high)


def random_gaussian(mu: float = 0.0, sigma: float = 1.0, seed: Optional[int] = None) -> float:
    """Return a random number drawn from a Gaussian (normal) distribution.

    Args:
        mu: The mean of the distribution.
        sigma: The standard deviation of the distribution.
        seed: Optional seed for reproducible results.

    Returns:
        A random float sampled from ``N(mu, sigma)``.

    Raises:
        TypeError: If ``mu`` or ``sigma`` is not a number (including bool).
        ValueError: If ``mu`` or ``sigma`` is not finite (NaN or ±inf), or if
            ``sigma`` is negative.

    Examples:
        >>> isinstance(random_gaussian(seed=3), float)
        True
    """
    for arg, name in ((mu, "mu"), (sigma, "sigma")):
        if isinstance(arg, bool) or not isinstance(arg, (int, float)):
            raise TypeError(f"{name} must be a number, got {type(arg).__name__}")
        if isinstance(arg, float) and not math.isfinite(arg):
            raise ValueError(f"{name} must be finite")
    if sigma < 0:
        raise ValueError("sigma must be non-negative")
    return _seed_rng(seed).gauss(mu, sigma)


def random_bool(probability: float = 0.5, seed: Optional[int] = None) -> bool:
    """Return a random boolean with the given probability of being True.

    Args:
        probability: The probability of returning True in [0, 1].
        seed: Optional seed for reproducible results.

    Returns:
        True with probability ``probability``, False otherwise.

    Raises:
        TypeError: If ``probability`` is not a number.
        ValueError: If ``probability`` is not finite (NaN or ±inf) or is
            outside [0, 1].

    Examples:
        >>> isinstance(random_bool(seed=1), bool)
        True
        >>> random_bool(1.0, seed=0)
        True
        >>> random_bool(0.0, seed=0)
        False
    """
    if isinstance(probability, bool) or not isinstance(probability, (int, float)):
        raise TypeError("probability must be a number")
    if not math.isfinite(probability):
        raise ValueError(f"probability must be finite, got {probability!r}")
    if probability < 0 or probability > 1:
        raise ValueError("probability must be between 0 and 1")
    return _seed_rng(seed).random() < probability


def random_choices(
    items: Sequence[T],
    weights: Optional[Sequence[float]] = None,
    k: int = 1,
    seed: Optional[int] = None,
) -> List[T]:
    """Return ``k`` elements chosen with replacement.

    Args:
        items: A non-empty sequence to choose from.
        weights: Optional sequence of non-negative weights, one per item.
        k: The number of elements to sample with replacement.
        seed: Optional seed for reproducible results.

    Returns:
        A list of ``k`` randomly selected elements (with replacement).

    Raises:
        ValueError: If ``items`` is empty, if ``k`` is negative, if
            ``weights`` length does not match ``items`` length, if any weight
            is negative, or if weights sum to zero.
        TypeError: If ``k`` is not an int.

    Examples:
        >>> len(random_choices([1, 2, 3], k=4, seed=1))
        4
        >>> random_choices(["x"], k=3, seed=0)
        ['x', 'x', 'x']
    """
    if len(items) == 0:
        raise ValueError("Cannot choose from an empty sequence")
    if isinstance(k, bool) or not isinstance(k, int):
        raise TypeError("k must be an int")
    if k < 0:
        raise ValueError("k must be non-negative")
    if weights is not None:
        if len(weights) != len(items):
            raise ValueError("weights length must match items length")
        if any(w < 0 or not math.isfinite(w) for w in weights):
            raise ValueError("weights must be non-negative")
        if sum(weights) == 0:
            raise ValueError("weights must sum to a positive value")
        return _seed_rng(seed).choices(items, weights=weights, k=k)
    return _seed_rng(seed).choices(items, k=k)


def coin_flip(seed: Optional[int] = None) -> bool:
    """Return a fair coin flip.

    Args:
        seed: Optional seed for reproducible results.

    Returns:
        True or False with equal probability.

    Examples:
        >>> isinstance(coin_flip(seed=2), bool)
        True
    """
    return random_bool(0.5, seed=seed)


def triangular(
    low: float = 0.0,
    high: float = 1.0,
    mode: float | None = None,
    seed: Optional[int] = None,
) -> float:
    """Return a random floating-point number from a triangular distribution.

    The triangular distribution is a continuous probability distribution with
    lower bound *low*, upper bound *high*, and peak at *mode*. If *mode* is
    None, it defaults to the midpoint between *low* and *high*.

    This mirrors :func:`random.triangular`.

    Args:
        low: The lower bound of the distribution.
        high: The upper bound of the distribution.
        mode: The peak value (must be between *low* and *high*).
        seed: Optional seed for reproducible results.

    Returns:
        A random float from the triangular distribution.

    Raises:
        TypeError: If *low*, *high*, or *mode* is not a number (including bool).
        ValueError: If *low* or *high* is not finite, if *mode* is outside
            [*low*, *high*], or if *low* > *high*.

    Examples:
        >>> 0 <= triangular(0, 1, seed=1) <= 1
        True
        >>> 5 <= triangular(5, 10, mode=7, seed=2) <= 10
        True
    """
    for arg, name in ((low, "low"), (high, "high")):
        if isinstance(arg, bool) or not isinstance(arg, (int, float)):
            raise TypeError(f"{name} must be a number, got {type(arg).__name__}")
        if isinstance(arg, float) and not math.isfinite(arg):
            raise ValueError(f"{name} must be finite")
    if mode is not None:
        if isinstance(mode, bool) or not isinstance(mode, (int, float)):
            raise TypeError(f"mode must be a number, got {type(mode).__name__}")
        if isinstance(mode, float) and not math.isfinite(mode):
            raise ValueError("mode must be finite")
    if low > high:
        raise ValueError("low must be <= high")
    if mode is not None and (mode < low or mode > high):
        raise ValueError("mode must be between low and high")
    return _seed_rng(seed).triangular(low, high, mode)


def expovariate(lambd: float, seed: Optional[int] = None) -> float:
    """Return a random number from an exponential distribution.

    The exponential distribution describes the time between events in a
    Poisson process. *lambd* is the rate parameter (1.0 / mean).

    This mirrors :func:`random.expovariate`.

    Args:
        lambd: The rate parameter (must be positive).
        seed: Optional seed for reproducible results.

    Returns:
        A random float from the exponential distribution.

    Raises:
        TypeError: If *lambd* is not a number (including bool).
        ValueError: If *lambd* is not finite, or if *lambd* <= 0.

    Examples:
        >>> expovariate(1.0, seed=3) >= 0
        True
    """
    if isinstance(lambd, bool) or not isinstance(lambd, (int, float)):
        raise TypeError(f"lambd must be a number, got {type(lambd).__name__}")
    if isinstance(lambd, float) and not math.isfinite(lambd):
        raise ValueError("lambd must be finite")
    if lambd <= 0:
        raise ValueError("lambd must be positive")
    return _seed_rng(seed).expovariate(lambd)


def gammavariate(alpha: float, beta: float, seed: Optional[int] = None) -> float:
    """Return a random number from a gamma distribution.

    The gamma distribution is a two-parameter family of continuous probability
    distributions. *alpha* is the shape parameter and *beta* is the scale
    parameter (not the rate parameter).

    This mirrors :func:`random.gammavariate`.

    Args:
        alpha: The shape parameter (must be positive).
        beta: The scale parameter (must be positive).
        seed: Optional seed for reproducible results.

    Returns:
        A random float from the gamma distribution.

    Raises:
        TypeError: If *alpha* or *beta* is not a number (including bool).
        ValueError: If *alpha* or *beta* is not finite, or if either <= 0.

    Examples:
        >>> gammavariate(2.0, 1.0, seed=4) >= 0
        True
    """
    for arg, name in ((alpha, "alpha"), (beta, "beta")):
        if isinstance(arg, bool) or not isinstance(arg, (int, float)):
            raise TypeError(f"{name} must be a number, got {type(arg).__name__}")
        if isinstance(arg, float) and not math.isfinite(arg):
            raise ValueError(f"{name} must be finite")
        if arg <= 0:
            raise ValueError(f"{name} must be positive")
    return _seed_rng(seed).gammavariate(alpha, beta)


def lognormvariate(mu: float, sigma: float, seed: Optional[int] = None) -> float:
    """Return a random number from a log-normal distribution.

    The log-normal distribution is a continuous probability distribution
    of a random variable whose logarithm is normally distributed. *mu* is the
    mean of the underlying normal distribution, and *sigma* is its standard
    deviation.

    This mirrors :func:`random.lognormvariate`.

    Args:
        mu: The mean of the underlying normal distribution.
        sigma: The standard deviation of the underlying normal distribution
            (must be non-negative).
        seed: Optional seed for reproducible results.

    Returns:
        A random float from the log-normal distribution.

    Raises:
        TypeError: If *mu* or *sigma* is not a number (including bool).
        ValueError: If *mu* or *sigma* is not finite, or if *sigma* < 0.

    Examples:
        >>> lognormvariate(0, 1, seed=5) >= 0
        True
    """
    for arg, name in ((mu, "mu"), (sigma, "sigma")):
        if isinstance(arg, bool) or not isinstance(arg, (int, float)):
            raise TypeError(f"{name} must be a number, got {type(arg).__name__}")
        if isinstance(arg, float) and not math.isfinite(arg):
            raise ValueError(f"{name} must be finite")
    if sigma < 0:
        raise ValueError("sigma must be non-negative")
    return _seed_rng(seed).lognormvariate(mu, sigma)


def normalvariate(mu: float = 0.0, sigma: float = 1.0, seed: Optional[int] = None) -> float:
    """Return a random number from a normal (Gaussian) distribution.

    Unlike :func:`random_gaussian`, this uses the Box-Muller transform
    rather than the system's native method. *mu* is the mean and *sigma*
    is the standard deviation.

    This mirrors :func:`random.normalvariate`.

    Args:
        mu: The mean of the distribution.
        sigma: The standard deviation (must be non-negative).
        seed: Optional seed for reproducible results.

    Returns:
        A random float from the normal distribution.

    Raises:
        TypeError: If *mu* or *sigma* is not a number (including bool).
        ValueError: If *mu* or *sigma* is not finite, or if *sigma* < 0.

    Examples:
        >>> isinstance(normalvariate(seed=6), float)
        True
        >>> isinstance(normalvariate(5.0, 2.0, seed=7), float)
        True
    """
    for arg, name in ((mu, "mu"), (sigma, "sigma")):
        if isinstance(arg, bool) or not isinstance(arg, (int, float)):
            raise TypeError(f"{name} must be a number, got {type(arg).__name__}")
        if isinstance(arg, float) and not math.isfinite(arg):
            raise ValueError(f"{name} must be finite")
    if sigma < 0:
        raise ValueError("sigma must be non-negative")
    return _seed_rng(seed).normalvariate(mu, sigma)


def vonmisesvariate(mu: float, kappa: float, seed: Optional[int] = None) -> float:
    """Return a random number from a von Mises (circular normal) distribution.

    The von Mises distribution is a continuous probability distribution on
    the circle. *mu* is the mean angle in radians (between 0 and 2*pi), and
    *kappa* is the concentration parameter (must be >= 0). When *kappa* = 0,
    the distribution reduces to a uniform random angle.

    This mirrors :func:`random.vonmisesvariate`.

    Args:
        mu: The mean angle in radians.
        kappa: The concentration parameter (must be non-negative).
        seed: Optional seed for reproducible results.

    Returns:
        A random angle in radians between 0 and 2*pi.

    Raises:
        TypeError: If *mu* or *kappa* is not a number (including bool).
        ValueError: If *mu* or *kappa* is not finite, or if *kappa* < 0.

    Examples:
        >>> 0 <= vonmisesvariate(0, 1, seed=8) <= 2 * 3.141592653589793
        True
    """
    for arg, name in ((mu, "mu"), (kappa, "kappa")):
        if isinstance(arg, bool) or not isinstance(arg, (int, float)):
            raise TypeError(f"{name} must be a number, got {type(arg).__name__}")
        if isinstance(arg, float) and not math.isfinite(arg):
            raise ValueError(f"{name} must be finite")
    if kappa < 0:
        raise ValueError("kappa must be non-negative")
    return _seed_rng(seed).vonmisesvariate(mu, kappa)


def weibullvariate(alpha: float, beta: float, seed: Optional[int] = None) -> float:
    """Return a random number from a Weibull distribution.

    The Weibull distribution is a continuous probability distribution
    used in reliability analysis. *alpha* is the scale parameter and *beta*
    is the shape parameter (both must be positive).

    This mirrors :func:`random.weibullvariate`.

    Args:
        alpha: The scale parameter (must be positive).
        beta: The shape parameter (must be positive).
        seed: Optional seed for reproducible results.

    Returns:
        A random float from the Weibull distribution.

    Raises:
        TypeError: If *alpha* or *beta* is not a number (including bool).
        ValueError: If *alpha* or *beta* is not finite, or if either <= 0.

    Examples:
        >>> weibullvariate(1.0, 1.0, seed=9) >= 0
        True
    """
    for arg, name in ((alpha, "alpha"), (beta, "beta")):
        if isinstance(arg, bool) or not isinstance(arg, (int, float)):
            raise TypeError(f"{name} must be a number, got {type(arg).__name__}")
        if isinstance(arg, float) and not math.isfinite(arg):
            raise ValueError(f"{name} must be finite")
        if arg <= 0:
            raise ValueError(f"{name} must be positive")
    return _seed_rng(seed).weibullvariate(alpha, beta)


def paretovariate(alpha: float, seed: Optional[int] = None) -> float:
    """Return a random number from a Pareto distribution.

    The Pareto distribution is a power-law probability distribution.
    *alpha* is the shape parameter (must be positive).

    This mirrors :func:`random.paretovariate`.

    Args:
        alpha: The shape parameter (must be positive).
        seed: Optional seed for reproducible results.

    Returns:
        A random float from the Pareto distribution (>= 1.0).

    Raises:
        TypeError: If *alpha* is not a number (including bool).
        ValueError: If *alpha* is not finite, or if *alpha* <= 0.

    Examples:
        >>> paretovariate(1.0, seed=10) >= 1.0
        True
    """
    if isinstance(alpha, bool) or not isinstance(alpha, (int, float)):
        raise TypeError(f"alpha must be a number, got {type(alpha).__name__}")
    if isinstance(alpha, float) and not math.isfinite(alpha):
        raise ValueError("alpha must be finite")
    if alpha <= 0:
        raise ValueError("alpha must be positive")
    return _seed_rng(seed).paretovariate(alpha)


def betavariate(alpha: float, beta: float, seed: Optional[int] = None) -> float:
    """Return a random number from a beta distribution.

    The beta distribution is a family of continuous probability distributions
    defined on the interval [0, 1]. *alpha* and *beta* are the shape parameters
    (both must be positive).

    This mirrors :func:`random.betavariate`.

    Args:
        alpha: The first shape parameter (must be positive).
        beta: The second shape parameter (must be positive).
        seed: Optional seed for reproducible results.

    Returns:
        A random float between 0 and 1 from the beta distribution.

    Raises:
        TypeError: If *alpha* or *beta* is not a number (including bool).
        ValueError: If *alpha* or *beta* is not finite, or if either <= 0.

    Examples:
        >>> 0 <= betavariate(2.0, 2.0, seed=11) <= 1
        True
    """
    for arg, name in ((alpha, "alpha"), (beta, "beta")):
        if isinstance(arg, bool) or not isinstance(arg, (int, float)):
            raise TypeError(f"{name} must be a number, got {type(arg).__name__}")
        if isinstance(arg, float) and not math.isfinite(arg):
            raise ValueError(f"{name} must be finite")
        if arg <= 0:
            raise ValueError(f"{name} must be positive")
    return _seed_rng(seed).betavariate(alpha, beta)


def random_getrandbits(k: int, seed: Optional[int] = None) -> int:
    """Return a non-negative integer with *k* random bits.

    This mirrors :func:`random.getrandbits`.

    Args:
        k: The number of random bits (must be a positive integer).
        seed: Optional seed for reproducible results.

    Returns:
        An integer with *k* random bits set.

    Raises:
        TypeError: If *k* is not an int (including bool).
        ValueError: If *k* is negative.

    Examples:
        >>> random_getrandbits(8, seed=1) < 256
        True
        >>> random_getrandbits(0, seed=2)
        0
    """
    if isinstance(k, bool) or not isinstance(k, int):
        raise TypeError("k must be an int")
    if k < 0:
        raise ValueError("k must be non-negative")
    return _seed_rng(seed).getrandbits(k)


def random_randbytes(n: int, seed: Optional[int] = None) -> bytes:
    """Return *n* random bytes.

    This mirrors :func:`random.randbytes` (Python 3.9+).

    Args:
        n: The number of random bytes to generate (must be a non-negative int).
        seed: Optional seed for reproducible results.

    Returns:
        A :class:`bytes` object of length *n* containing random bytes.

    Raises:
        TypeError: If *n* is not an int (including bool).
        ValueError: If *n* is negative.

    Examples:
        >>> len(random_randbytes(16, seed=3))
        16
        >>> random_randbytes(0, seed=4)
        b''
    """
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("n must be an int")
    if n < 0:
        raise ValueError("n must be non-negative")
    return _seed_rng(seed).randbytes(n)


def random_randbelow(n: int, seed: Optional[int] = None) -> int:
    """Return a random integer in the range [0, n).

    This mirrors :func:`random.randbelow`.

    Args:
        n: The exclusive upper bound (must be a positive int).
        seed: Optional seed for reproducible results.

    Returns:
        A random integer N such that ``0 <= N < n``.

    Raises:
        TypeError: If *n* is not an int (including bool).
        ValueError: If *n* is not positive.

    Examples:
        >>> 0 <= random_randbelow(10, seed=1) < 10
        True
        >>> random_randbelow(1, seed=2)
        0
    """
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("n must be an int")
    if n <= 0:
        raise ValueError("n must be positive")
    return _seed_rng(seed).randrange(0, n)


def random_random(seed: Optional[int] = None) -> float:
    """Return a random floating-point number in the range [0.0, 1.0).

    This mirrors :func:`random.random`.

    Args:
        seed: Optional seed for reproducible results.

    Returns:
        A random float in [0.0, 1.0).

    Examples:
        >>> 0.0 <= random_random(seed=5) < 1.0
        True
    """
    return _seed_rng(seed).random()


def random_seed(a: Optional[int | float | str | bytes] = None, version: int = 2) -> None:
    """Initialize the global random number generator state.

    This mirrors :func:`random.seed`. It affects the module-level functions
    in the :mod:`random` module (e.g., :func:`random.random`,
    :func:`random.randint`), not the per-call RNG instances used by other
    functions in this module.

    Args:
        a: The seed value. If None, current system time is used. If an int,
            float, str, or bytes object is given, it is used to seed the
            generator.
        version: The version of the seeding algorithm to use (default 2).

    Raises:
        TypeError: If *a* is not None, int, float, str, or bytes, or if
            *version* is not an int.
        ValueError: If *version* is negative.

    Examples:
        >>> import random
        >>> random_seed(42)
        >>> first = random.random()
        >>> random_seed(42)
        >>> second = random.random()
        >>> first == second
        True
    """
    if a is not None and not isinstance(a, (int, float, str, bytes)):
        raise TypeError(
            f"a must be None, int, float, str, or bytes, got {type(a).__name__}"
        )
    if isinstance(version, bool) or not isinstance(version, int):
        raise TypeError("version must be an int")
    if version < 0:
        raise ValueError("version must be non-negative")
    random.seed(a, version)


def random_getstate() -> tuple:
    """Return the internal state of the global random number generator.

    This mirrors :func:`random.getstate`. The returned object can be passed
    to :func:`random_setstate` to restore the state. It affects the module-level
    functions in the :mod:`random` module.

    Returns:
        An object capturing the current internal state of the generator.

    Examples:
        >>> import random
        >>> random_seed(123)
        >>> state = random_getstate()
        >>> first = random.random()
        >>> random_setstate(state)
        >>> second = random.random()
        >>> first == second
        True
    """
    return random.getstate()


def random_setstate(state: tuple) -> None:
    """Restore the internal state of the global random number generator.

    This mirrors :func:`random.setstate`. The *state* must be an object
    returned by a previous call to :func:`random_getstate`. It affects the
    module-level functions in the :mod:`random` module.

    Args:
        state: The state object returned by :func:`random_getstate`.

    Raises:
        TypeError: If *state* is not a tuple.
        ValueError: If *state* is not a valid state object.

    Examples:
        >>> import random
        >>> random_seed(123)
        >>> state = random_getstate()
        >>> first = random.random()
        >>> random_setstate(state)
        >>> second = random.random()
        >>> first == second
        True
    """
    if not isinstance(state, tuple):
        raise TypeError("state must be a tuple")
    try:
        random.setstate(state)
    except ValueError as e:
        raise ValueError(f"invalid state object: {e}") from e


# aliases
random_choice_with_replacement = random_choices


__all__ = [
    "T",
    "betavariate",
    "coin_flip",
    "expovariate",
    "gammavariate",
    "lognormvariate",
    "normalvariate",
    "paretovariate",
    "random_bool",
    "random_choice",
    "random_choice_with_replacement",
    "random_choices",
    "random_gaussian",
    "random_getrandbits",
    "random_getstate",
    "random_int",
    "random_randbelow",
    "random_randbytes",
    "random_randrange",
    "random_random",
    "random_seed",
    "random_setstate",
    "random_sample",
    "random_shuffle",
    "random_uniform",
    "triangular",
    "vonmisesvariate",
    "weibullvariate",
    "weighted_choice",
]
