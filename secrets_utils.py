"""Cryptographically secure secrets and token utilities.

This module wraps the :mod:`secrets` standard library module to provide
cryptographically strong random values suitable for managing secrets such as
account authentication tokens, security tokens, and related secrets.
"""

from __future__ import annotations

import secrets
from typing import Sequence, TypeVar

__all__ = [
    "T",
    "SystemRandom",
    "choice",
    "compare_digest",
    "randbelow",
    "randbits",
    "token_bytes",
    "token_hex",
    "token_urlsafe",
]

T = TypeVar("T")


def token_bytes(nbytes: int | None = None) -> bytes:
    """Return a random byte string containing cryptographically strong random bytes.

    Args:
        nbytes: The number of random bytes to return. Defaults to ``secrets.token_bytes()``
            if not provided (currently 32 bytes).

    Returns:
        A bytes object containing ``nbytes`` random bytes.

    Raises:
        ValueError: If ``nbytes`` is not a non-negative integer.
    """
    if nbytes is None:
        return secrets.token_bytes()
    if isinstance(nbytes, bool) or not isinstance(nbytes, int) or nbytes < 0:
        raise ValueError("nbytes must be a non-negative integer")
    return secrets.token_bytes(nbytes)


def token_hex(nbytes: int | None = None) -> str:
    """Return a random hexadecimal string containing cryptographically strong random bytes.

    Args:
        nbytes: The number of random bytes to convert to hexadecimal. Defaults to
            ``secrets.token_hex()`` if not provided (currently 16 bytes / 32 hex chars).

    Returns:
        A string of random hexadecimal characters.

    Raises:
        ValueError: If ``nbytes`` is not a non-negative integer.
    """
    if nbytes is None:
        return secrets.token_hex()
    if isinstance(nbytes, bool) or not isinstance(nbytes, int) or nbytes < 0:
        raise ValueError("nbytes must be a non-negative integer")
    return secrets.token_hex(nbytes)


def token_urlsafe(nbytes: int | None = None) -> str:
    """Return a random URL-safe text string containing cryptographically strong random bytes.

    Args:
        nbytes: The number of random bytes to encode. Defaults to
            ``secrets.token_urlsafe()`` if not provided.

    Returns:
        A URL-safe string of random characters.

    Raises:
        ValueError: If ``nbytes`` is not a non-negative integer.
    """
    if nbytes is None:
        return secrets.token_urlsafe()
    if isinstance(nbytes, bool) or not isinstance(nbytes, int) or nbytes < 0:
        raise ValueError("nbytes must be a non-negative integer")
    return secrets.token_urlsafe(nbytes)


def compare_digest(a: str | bytes, b: str | bytes) -> bool:
    """Return ``True`` if ``a`` and ``b`` are equal using a constant-time comparison.

    Args:
        a: First value to compare.
        b: Second value to compare.

    Returns:
        ``True`` if the values are equal, ``False`` otherwise. Values of mixed
        types (one ``str``, one ``bytes``) are never equal and return ``False``.
    """
    if isinstance(a, str) != isinstance(b, str):
        return False
    return secrets.compare_digest(a, b)  # type: ignore[arg-type]


def randbelow(n: int) -> int:
    """Return a random integer in the range [0, n).

    Args:
        n: The exclusive upper bound. Must be a positive integer.

    Returns:
        A random integer ``k`` such that ``0 <= k < n``.

    Raises:
        ValueError: If ``n`` is not a positive integer.
    """
    if isinstance(n, bool) or not isinstance(n, int) or n <= 0:
        raise ValueError("n must be a positive integer")
    return secrets.randbelow(n)


def randbits(k: int) -> int:
    """Return an integer with ``k`` random bits.

    Args:
        k: The number of random bits. Must be a non-negative integer.

    Returns:
        A non-negative integer with ``k`` random bits.

    Raises:
        ValueError: If ``k`` is not a non-negative integer.
    """
    if isinstance(k, bool) or not isinstance(k, int) or k < 0:
        raise ValueError("k must be a non-negative integer")
    return secrets.randbits(k)


def choice(seq: Sequence[T]) -> T:
    """Return a randomly chosen element from a non-empty sequence.

    Args:
        seq: A non-empty sequence to choose an element from.

    Returns:
        A randomly chosen element from ``seq``.

    Raises:
        TypeError: If ``seq`` is not a sequence.
        ValueError: If ``seq`` is empty.
    """
    if not isinstance(seq, Sequence):
        raise TypeError(f"seq must be a sequence, got {type(seq).__name__}")
    if not seq:
        raise ValueError("seq must be a non-empty sequence")
    return secrets.choice(seq)


class SystemRandom:
    """A cryptographically secure random number generator.

    Wraps :class:`secrets.SystemRandom`, which draws randomness from the
    operating system's cryptographically secure entropy source (``os.urandom``)
    and is therefore suitable for generating security-sensitive values such as
    session tokens, API keys, and random passwords.

    Unlike :class:`random.Random`, a :class:`SystemRandom` cannot be seeded for
    reproducibility: every call draws fresh entropy from the operating system.

    Examples:
        >>> rng = SystemRandom()
        >>> value = rng.random()
        >>> isinstance(value, float)
        True
        >>> 0 <= value <= 1
        True
    """

    def __init__(self) -> None:
        self._rng = secrets.SystemRandom()

    def random(self) -> float:
        """Return the next random floating-point number in the range ``[0.0, 1.0)``.

        Returns:
            A random float ``x`` such that ``0.0 <= x < 1.0``.

        Examples:
            >>> rng = SystemRandom()
            >>> value = rng.random()
            >>> isinstance(value, float)
            True
            >>> 0 <= value <= 1
            True
        """
        return self._rng.random()

    def randint(self, a: int, b: int) -> int:
        """Return a random integer N such that ``a <= N <= b``.

        Args:
            a: The inclusive lower bound.
            b: The inclusive upper bound.

        Returns:
            A random integer in the inclusive range ``[a, b]``.

        Raises:
            TypeError: If ``a`` or ``b`` is not an integer (including bool).
            ValueError: If ``a`` is greater than ``b``.

        Examples:
            >>> rng = SystemRandom()
            >>> value = rng.randint(1, 10)
            >>> 1 <= value <= 10
            True
        """
        if isinstance(a, bool) or not isinstance(a, int):
            raise TypeError(f"a must be an integer, got {type(a).__name__}")
        if isinstance(b, bool) or not isinstance(b, int):
            raise TypeError(f"b must be an integer, got {type(b).__name__}")
        if a > b:
            raise ValueError("a must be <= b")
        return self._rng.randint(a, b)

    def randrange(
        self, start: int, stop: int | None = None, step: int = 1
    ) -> int:
        """Return a randomly selected element from ``range(start, stop, step)``.

        Args:
            start: The start of the range.
            stop: The exclusive upper bound of the range. When omitted,
                ``start`` is treated as the bound and the range starts at zero.
            step: The step between consecutive values. Defaults to 1.

        Returns:
            A random element of the range.

        Raises:
            TypeError: If any argument is not an integer (including bool).
            ValueError: If ``step`` is zero.

        Examples:
            >>> rng = SystemRandom()
            >>> 0 <= rng.randrange(0, 10) < 10
            True
        """
        if isinstance(start, bool) or not isinstance(start, int):
            raise TypeError(f"start must be an integer, got {type(start).__name__}")
        if stop is not None and (
            isinstance(stop, bool) or not isinstance(stop, int)
        ):
            raise TypeError(f"stop must be an integer or None, got {type(stop).__name__}")
        if isinstance(step, bool) or not isinstance(step, int):
            raise TypeError(f"step must be an integer, got {type(step).__name__}")
        if step == 0:
            raise ValueError("step must not be zero")
        return self._rng.randrange(start, stop, step)

    def choice(self, seq: Sequence[T]) -> T:
        """Return a randomly chosen element from a non-empty sequence.

        Args:
            seq: A non-empty sequence to choose an element from.

        Returns:
            A randomly chosen element from ``seq``.

        Raises:
            TypeError: If ``seq`` is not a sequence.
            ValueError: If ``seq`` is empty.

        Examples:
            >>> rng = SystemRandom()
            >>> rng.choice(["a", "b", "c"]) in ("a", "b", "c")
            True
        """
        if not isinstance(seq, Sequence):
            raise TypeError(f"seq must be a sequence, got {type(seq).__name__}")
        if not seq:
            raise ValueError("seq must be a non-empty sequence")
        return self._rng.choice(seq)

    def uniform(self, a: float, b: float) -> float:
        """Return a random floating-point number N such that ``a <= N <= b``.

        Args:
            a: The lower bound of the range.
            b: The upper bound of the range.

        Returns:
            A random float in the inclusive range ``[a, b]``.

        Raises:
            TypeError: If ``a`` or ``b`` is not a number (including bool).
            ValueError: If ``a`` is greater than ``b``.

        Examples:
            >>> rng = SystemRandom()
            >>> value = rng.uniform(1.0, 2.0)
            >>> 1.0 <= value <= 2.0
            True
        """
        for arg, name in ((a, "a"), (b, "b")):
            if isinstance(arg, bool) or not isinstance(arg, (int, float)):
                raise TypeError(f"{name} must be a number, got {type(arg).__name__}")
        if a > b:
            raise ValueError("a must be <= b")
        return self._rng.uniform(a, b)

    def triangular(
        self, low: float = 0.0, high: float = 1.0, mode: float | None = None
    ) -> float:
        """Return a random floating-point number from a triangular distribution.

        The returned number is between ``low`` and ``high``, with the specified
        ``mode`` as the most likely value.

        Args:
            low: The lower bound of the distribution. Defaults to 0.0.
            high: The upper bound of the distribution. Defaults to 1.0.
            mode: The most likely value, between ``low`` and ``high``. Defaults
                to the midpoint of the bounds.

        Returns:
            A random float sampled from the triangular distribution.

        Raises:
            TypeError: If any argument is not a number (including bool).

        Examples:
            >>> rng = SystemRandom()
            >>> 0.0 <= rng.triangular(0.0, 10.0, 5.0) <= 10.0
            True
        """
        for arg, name in ((low, "low"), (high, "high")):
            if isinstance(arg, bool) or not isinstance(arg, (int, float)):
                raise TypeError(f"{name} must be a number, got {type(arg).__name__}")
        if mode is not None and (
            isinstance(mode, bool) or not isinstance(mode, (int, float))
        ):
            raise TypeError(f"mode must be a number or None, got {type(mode).__name__}")
        return self._rng.triangular(low, high, mode)

    def gauss(self, mu: float = 0.0, sigma: float = 1.0) -> float:
        """Return a random number drawn from a Gaussian (normal) distribution.

        Args:
            mu: The mean of the distribution. Defaults to 0.0.
            sigma: The standard deviation of the distribution. Defaults to 1.0.

        Returns:
            A random float sampled from ``N(mu, sigma)``.

        Raises:
            TypeError: If ``mu`` or ``sigma`` is not a number (including bool).
            ValueError: If ``sigma`` is negative.

        Examples:
            >>> rng = SystemRandom()
            >>> isinstance(rng.gauss(0.0, 1.0), float)
            True
        """
        for arg, name in ((mu, "mu"), (sigma, "sigma")):
            if isinstance(arg, bool) or not isinstance(arg, (int, float)):
                raise TypeError(f"{name} must be a number, got {type(arg).__name__}")
        if sigma < 0:
            raise ValueError("sigma must be non-negative")
        return self._rng.gauss(mu, sigma)

    def getrandbits(self, k: int) -> int:
        """Return an integer with ``k`` random bits.

        Args:
            k: The number of random bits. Must be a non-negative integer.

        Returns:
            A non-negative integer with ``k`` random bits.

        Raises:
            TypeError: If ``k`` is not an integer (including bool).
            ValueError: If ``k`` is negative.

        Examples:
            >>> rng = SystemRandom()
            >>> value = rng.getrandbits(8)
            >>> 0 <= value <= 255
            True
            >>> isinstance(value, int)
            True
        """
        if isinstance(k, bool) or not isinstance(k, int):
            raise TypeError(f"k must be an integer, got {type(k).__name__}")
        if k < 0:
            raise ValueError("k must be non-negative")
        return self._rng.getrandbits(k)

    def seed(self, a=None) -> None:
        """Seed the generator.

        A :class:`SystemRandom` draws entropy from the operating system, so
        seeding has no effect on the values produced and is provided only for
        compatibility with the random number generator interface.

        Args:
            a: Ignored; accepted for interface compatibility.
        """
        self._rng.seed(a)
