"""Hash utilities (wrapping :mod:`hashlib`).

This module provides convenient helpers for common hashing operations using
Python's standard library :mod:`hashlib`. All functions validate inputs and
raise :class:`TypeError` or :class:`ValueError` for invalid arguments.
"""

import hashlib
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


def new(name: str, data: bytes | None = None, **kwargs: Any) -> Any:
    """Create a hash object for the named algorithm.

    This is the generic counterpart to the re-exported constructors
    (:func:`md5`, :func:`sha256`, and friends) and supports algorithms and
    constructor options that have no dedicated helper here, such as
    ``"blake2b"`` with a custom ``digest_size``.

    Args:
        name: Canonical algorithm name (for example ``"sha256"``).
        data: Optional initial data; must be bytes-like when provided.
        **kwargs: Algorithm-specific constructor arguments forwarded to
            :func:`hashlib.new` (for example ``digest_size`` for BLAKE2).

    Returns:
        A hash object supporting the usual ``update``, ``digest``, and
        ``hexdigest`` methods.

    Raises:
        TypeError: If *name* is not a string or *data* is not bytes-like.
        ValueError: If *name* is not a supported hash algorithm.  # audit-ignore: ValueError

    Examples:
        >>> new("sha256", b"abc").hexdigest()
        'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad'
        >>> new("blake2b", digest_size=16).hexdigest() == hashlib.blake2b(
        ...     digest_size=16
        ... ).hexdigest()
        True
    """
    if not isinstance(name, str):
        raise TypeError("name must be a string")
    if data is not None:
        _ensure_bytes(data)
    if data is None:
        return hashlib.new(name, **kwargs)
    return hashlib.new(name, data, **kwargs)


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


def pbkdf2_hmac(
    hash_name: str,
    password: bytes,
    salt: bytes,
    iterations: int,
    dklen: int | None = None,
) -> bytes:
    """Derive a key with PBKDF2-HMAC via :func:`hashlib.pbkdf2_hmac`.

    Args:
        hash_name: Name of the hash algorithm (for example ``"sha256"``).
        password: The password, as bytes or bytearray.
        salt: The salt, as bytes or bytearray.
        iterations: Number of PBKDF2 iterations (must be positive).
        dklen: Desired derived-key length; defaults to the hash digest size.

    Returns:
        The derived key as bytes.

    Raises:
        TypeError: If *hash_name* is not a string, *password* or *salt* is not
            bytes-like, *iterations* is not an int, or *dklen* is not an int
            or None.
        ValueError: If *iterations* or *dklen* is not positive, or
            *hash_name* is not supported by :mod:`hashlib`.

    >>> pbkdf2_hmac("sha1", b"password", b"salt", 1, 20).hex()
    '0c60c80f961f0e71f3a9b524af6012062fe037a6'
    >>> len(pbkdf2_hmac("sha256", b"pw", b"salt", 1000))
    32
    """
    if not isinstance(hash_name, str):
        raise TypeError("hash_name must be a string")
    _ensure_bytes(password)
    _ensure_bytes(salt)
    if not isinstance(iterations, int) or isinstance(iterations, bool):
        raise TypeError("iterations must be an int")
    if iterations <= 0:
        raise ValueError("iterations must be greater than 0")
    if dklen is not None:
        if not isinstance(dklen, int) or isinstance(dklen, bool):
            raise TypeError("dklen must be an int or None")
        if dklen <= 0:
            raise ValueError("dklen must be greater than 0")

    try:
        return hashlib.pbkdf2_hmac(hash_name, password, salt, iterations, dklen)
    except ValueError:
        raise ValueError(f"unsupported hash algorithm: {hash_name!r}") from None


def scrypt(
    password: bytes,
    salt: bytes,
    n: int,
    r: int,
    p: int,
    *,
    maxmem: int = 0,
    dklen: int = 64,
) -> bytes:
    """Derive a memory-hard key with :func:`hashlib.scrypt`.

    Args:
        password: The password, as bytes or bytearray.
        salt: The salt, as bytes or bytearray.
        n: CPU/memory cost parameter (a positive power of two).
        r: Block size (positive).
        p: Parallelization factor (positive).
        maxmem: Memory cap in bytes; zero uses the OpenSSL default.
        dklen: Desired derived-key length (default 64).

    Returns:
        The derived key as bytes.

    Raises:
        TypeError: If *password* or *salt* is not bytes-like, or *n*, *r*,
            *p*, *maxmem*, or *dklen* is not an int.
        ValueError: If *n*, *r*, *p*, or *dklen* is not positive, *maxmem* is
            negative, or the parameters violate scrypt limits or the memory
            cap (including a non-power-of-two *n*).

    >>> digest = scrypt(b"password", b"salt", 2**14, 8, 1, dklen=32)
    >>> len(digest)
    32
    >>> digest == hashlib.scrypt(
    ...     b"password", salt=b"salt", n=2**14, r=8, p=1, dklen=32
    ... )
    True
    """
    _ensure_bytes(password)
    _ensure_bytes(salt)
    for name, value in (("n", n), ("r", r), ("p", p)):
        if not isinstance(value, int) or isinstance(value, bool):
            raise TypeError(f"{name} must be an int")
        if value <= 0:
            raise ValueError(f"{name} must be greater than 0")
    if not isinstance(maxmem, int) or isinstance(maxmem, bool):
        raise TypeError("maxmem must be an int")
    if maxmem < 0:
        raise ValueError("maxmem must be non-negative")
    if not isinstance(dklen, int) or isinstance(dklen, bool):
        raise TypeError("dklen must be an int")
    if dklen <= 0:
        raise ValueError("dklen must be greater than 0")

    try:
        return hashlib.scrypt(
            password,
            salt=salt,
            n=n,
            r=r,
            p=p,
            maxmem=maxmem,
            dklen=dklen,
        )
    except ValueError as exc:
        raise ValueError(f"invalid scrypt parameters: {exc}") from None


def shake_128(data: bytes, length: int) -> bytes:
    """Return *length* bytes of SHAKE128 output for *data*.

    Args:
        data: The input bytes, as bytes or bytearray.
        length: Number of output bytes to return (must be positive).

    Returns:
        The XOF output as bytes.

    Raises:
        TypeError: If *data* is not bytes-like or *length* is not an int.
        ValueError: If *length* is not positive.

    >>> shake_128(b"", 16).hex()
    '7f9c2ba4e88f827d616045507605853e'
    >>> shake_128(b"abc", 32) == hashlib.shake_128(b"abc").digest(32)
    True
    """
    _ensure_bytes(data)
    if not isinstance(length, int) or isinstance(length, bool):
        raise TypeError("length must be an int")
    if length <= 0:
        raise ValueError("length must be greater than 0")
    return hashlib.shake_128(data).digest(length)


def shake_256(data: bytes, length: int) -> bytes:
    """Return *length* bytes of SHAKE256 output for *data*.

    Args:
        data: The input bytes, as bytes or bytearray.
        length: Number of output bytes to return (must be positive).

    Returns:
        The XOF output as bytes.

    Raises:
        TypeError: If *data* is not bytes-like or *length* is not an int.
        ValueError: If *length* is not positive.

    >>> shake_256(b"", 16).hex()
    '46b9dd2b0ba88d13233b3feb743eeb24'
    >>> shake_256(b"abc", 32) == hashlib.shake_256(b"abc").digest(32)
    True
    """
    _ensure_bytes(data)
    if not isinstance(length, int) or isinstance(length, bool):
        raise TypeError("length must be an int")
    if length <= 0:
        raise ValueError("length must be greater than 0")
    return hashlib.shake_256(data).digest(length)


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
    "new",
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
    "pbkdf2_hmac",
    "scrypt",
    "shake_128",
    "shake_256",
]
