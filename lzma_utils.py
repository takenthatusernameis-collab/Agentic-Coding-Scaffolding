"""Lzma utility functions wrapping the standard library 'lzma' module."""

from __future__ import annotations

import lzma
from typing import IO

__all__: list[str] = [
    "lzma_compress",
    "lzma_decompress",
    "lzma_open",
    "lzma_write",
    "lzma_read",
    "lzma_write_text",
    "lzma_read_text",
]


def lzma_compress(data: bytes, preset: int = 6) -> bytes:
    """Compress bytes using lzma."""
    if isinstance(preset, bool) or not isinstance(preset, int):
        raise TypeError("preset must be an int")
    if not 0 <= preset <= 9:
        raise ValueError("preset must be between 0 and 9")
    return lzma.compress(data, preset=preset)


def lzma_decompress(data: bytes) -> bytes:
    """Decompress lzma-compressed bytes."""
    return lzma.decompress(data)


def lzma_open(filename: str, mode: str = "rb", preset: int | None = None) -> IO[bytes] | IO[str]:
    """Open an lzma file.

    Args:
        filename: Path to the file.
        mode: File mode ('rb', 'wb', etc.).
        preset: Compression preset (0-9), only used when writing.

    Returns:
        An lzma file object.

    Raises:
        TypeError: If preset is not an int or None.
        ValueError: If preset is not in range 0-9.
    """
    if preset is not None:
        if isinstance(preset, bool) or not isinstance(preset, int):
            raise TypeError("preset must be an int")
        if not 0 <= preset <= 9:
            raise ValueError("preset must be between 0 and 9")
    if preset is not None and "r" not in mode:
        return lzma.open(filename, mode, preset=preset)
    return lzma.open(filename, mode)


def lzma_write(filename: str, data: bytes, preset: int = 6) -> None:
    """Write data to an lzma file."""
    if isinstance(preset, bool) or not isinstance(preset, int):
        raise TypeError("preset must be an int")
    if not 0 <= preset <= 9:
        raise ValueError("preset must be between 0 and 9")
    with lzma.open(filename, "wb", preset=preset) as f:
        f.write(data)


def lzma_read(filename: str) -> bytes:
    """Read and decompress an lzma file."""
    with lzma.open(filename, "rb") as f:
        return f.read()


def lzma_write_text(
    filename: str, text: str, preset: int = 6, encoding: str = "utf-8"
) -> None:
    """Write text to an lzma-compressed file."""
    if isinstance(preset, bool) or not isinstance(preset, int):
        raise TypeError("preset must be an int")
    if not 0 <= preset <= 9:
        raise ValueError("preset must be between 0 and 9")
    with lzma.open(filename, "wt", preset=preset, encoding=encoding) as f:
        f.write(text)


def lzma_read_text(filename: str, encoding: str = "utf-8") -> str:
    """Read and decompress an lzma-compressed text file."""
    with lzma.open(filename, "rt", encoding=encoding) as f:
        return f.read()
