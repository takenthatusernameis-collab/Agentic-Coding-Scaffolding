"""Hash utilities (wrapping :mod:`hashlib`).

This module provides convenient helpers for common hashing operations using
Python's standard library :mod:`hashlib`. All functions validate inputs and
raise :class:`TypeError` or :class:`ValueError` for invalid arguments.
"""

from hashlib import (
    blake2b,
    blake2s,
    md5,
    sha1,
    sha3_224,
    sha3_256,
    sha3_384,
    sha3_512,
    sha224,
    sha256,
    sha384,
    sha512,
)
from typing import Any, Callable


def _ensure_bytes(data: bytes) -> None:
    if not isinstance(data, (bytes, bytearray)):
        raise TypeError("data must be bytes-like")


def _hash_callable(fn: Callable[..., Any], data: bytes, **kwargs) -> bytes:
    _ensure_bytes(data)
    h = fn(data, **kwargs)
    digest = h.digest()
    return bytes(digest)


def md5_hash(data: bytes) -> bytes:
    """Compute MD5 digest of ``data``."""
    return _hash_callable(md5, data)


def sha1_hash(data: bytes) -> bytes:
    """Compute SHA1 digest of ``data``."""
    return _hash_callable(sha1, data)


def sha256_hash(data: bytes) -> bytes:
    """Compute SHA256 digest of ``data``."""
    return _hash_callable(sha256, data)


def sha512_hash(data: bytes) -> bytes:
    """Compute SHA512 digest of ``data``."""
    return _hash_callable(sha512, data)


def sha3_256_hash(data: bytes) -> bytes:
    """Compute SHA3-256 digest of ``data``."""
    return _hash_callable(sha3_256, data)


def sha224_hash(data: bytes) -> bytes:
    """Compute SHA-224 digest of ``data``."""
    return _hash_callable(sha224, data)


def sha384_hash(data: bytes) -> bytes:
    """Compute SHA-384 digest of ``data``."""
    return _hash_callable(sha384, data)


def sha3_224_hash(data: bytes) -> bytes:
    """Compute SHA3-224 digest of ``data``."""
    return _hash_callable(sha3_224, data)


def sha3_384_hash(data: bytes) -> bytes:
    """Compute SHA3-384 digest of ``data``."""
    return _hash_callable(sha3_384, data)


def sha3_512_hash(data: bytes) -> bytes:
    """Compute SHA3-512 digest of ``data``."""
    return _hash_callable(sha3_512, data)


def blake2b_hash(data: bytes, **kwargs) -> bytes:
    """Compute BLAKE2b digest of ``data``."""
    return _hash_callable(blake2b, data, **kwargs)


def blake2s_hash(data: bytes, **kwargs) -> bytes:
    """Compute BLAKE2s digest of ``data``."""
    return _hash_callable(blake2s, data, **kwargs)


def file_hash(path: str, algorithm: str = "sha256", chunk_size: int = 8192) -> bytes:
    """Compute hash of file contents using ``algorithm``.

    Args:
        path: Path to the file to hash.
        algorithm: Name of hashlib algorithm (default ``"sha256"``).
        chunk_size: Size of chunks to read (default 8192).

    Returns:
        Digest bytes.

    Raises:
        TypeError: If inputs are of wrong type.
        ValueError: If ``chunk_size`` is not positive.
        FileNotFoundError: If ``path`` does not exist.
    """
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    if not isinstance(algorithm, str):
        raise TypeError("algorithm must be a string")
    if not isinstance(chunk_size, int) or isinstance(chunk_size, bool):
        raise TypeError("chunk_size must be an int")
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")

    import hashlib
    import os

    if not os.path.exists(path):
        raise FileNotFoundError(path)

    h = hashlib.new(algorithm)
    with open(path, "rb") as f:
        while True:
            chunk = f.read(chunk_size)
            if not chunk:
                break
            h.update(chunk)
    return h.digest()


def file_digest(file_obj, algorithm: str = "sha256"):
    """Return a hash object for the contents of a binary file object.

    Wraps :func:`hashlib.file_digest`, reading ``file_obj`` (opened in binary
    mode) and returning a :class:`hashlib.hash` object whose ``digest()`` /
    ``hexdigest()`` reflect the file contents.

    Args:
        file_obj: A readable binary file object.
        algorithm: Name of the hashlib algorithm (default ``"sha256"``).

    Returns:
        A hash object for the file contents.

    Raises:
        TypeError: If ``algorithm`` is not a string or ``file_obj`` is not
            readable.
        ValueError: If ``algorithm`` is not supported by :mod:`hashlib`.

    >>> import tempfile, hashlib as _hashlib
    >>> data = b"hello world"
    >>> with tempfile.NamedTemporaryFile() as fh:
    ...     _ = fh.write(data)
    ...     fh.flush()
    ...     _ = fh.seek(0)
    ...     digest = file_digest(fh).hexdigest()
    ...     print(digest)
    ...     print(digest == _hashlib.sha256(data).hexdigest())
    b94d27b9934d3e08a52e52d7da7dabfac484efe37a5380ee9088f7ace2efcde9
    True
    """
    import hashlib

    if not isinstance(algorithm, str):
        raise TypeError("algorithm must be a string")
    if not hasattr(file_obj, "read") or not callable(file_obj.read):
        raise TypeError("file_obj must be a readable file object")
    try:
        return hashlib.file_digest(file_obj, algorithm)
    except ValueError:
        raise ValueError(f"unsupported hash algorithm: {algorithm!r}")


__all__ = [
    "md5",
    "sha1",
    "sha224",
    "sha256",
    "sha384",
    "sha512",
    "sha3_224",
    "sha3_256",
    "sha3_384",
    "sha3_512",
    "blake2b",
    "blake2s",
    "md5_hash",
    "sha1_hash",
    "sha224_hash",
    "sha256_hash",
    "sha384_hash",
    "sha512_hash",
    "sha3_224_hash",
    "sha3_256_hash",
    "sha3_384_hash",
    "sha3_512_hash",
    "blake2b_hash",
    "blake2s_hash",
    "file_hash",
    "file_digest",
]
