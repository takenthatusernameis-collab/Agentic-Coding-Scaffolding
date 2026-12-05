import hashlib
import os
import tempfile
import unittest

import hashlib_utils
from hashlib_utils import (
    blake2b_hash,
    blake2s_hash,
    file_digest,
    file_hash,
    md5_hash,
    sha1_hash,
    sha3_224_hash,
    sha3_256_hash,
    sha3_384_hash,
    sha3_512_hash,
    sha224_hash,
    sha256_hash,
    sha384_hash,
    sha512_hash,
)


class TestHashlibUtils(unittest.TestCase):
    def test_basic_hashes(self):
        data = b"hello world"
        self.assertEqual(len(md5_hash(data)), 16)
        self.assertEqual(len(sha1_hash(data)), 20)
        self.assertEqual(len(sha224_hash(data)), 28)
        self.assertEqual(len(sha256_hash(data)), 32)
        self.assertEqual(len(sha384_hash(data)), 48)
        self.assertEqual(len(sha512_hash(data)), 64)
        self.assertEqual(len(sha3_224_hash(data)), 28)
        self.assertEqual(len(sha3_256_hash(data)), 32)
        self.assertEqual(len(sha3_384_hash(data)), 48)
        self.assertEqual(len(sha3_512_hash(data)), 64)

    def test_blake2(self):
        data = b"test"
        self.assertEqual(len(blake2b_hash(data)), 64)
        self.assertEqual(len(blake2s_hash(data)), 32)
        self.assertEqual(len(blake2b_hash(data, digest_size=32)), 32)

    def test_file_hash(self):
        with tempfile.NamedTemporaryFile(delete=False) as f:
            f.write(b"content")
            path = f.name
        try:
            h = file_hash(path)
            self.assertEqual(len(h), 32)
            h2 = file_hash(path, algorithm="md5")
            self.assertEqual(len(h2), 16)
        finally:
            os.unlink(path)

    def test_type_errors(self):
        with self.assertRaises(TypeError):
            md5_hash("not bytes")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            file_hash(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            file_hash("path", algorithm=123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            file_hash("path", chunk_size="10")  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            file_hash("path", chunk_size=0)
        with self.assertRaises(FileNotFoundError):
            file_hash("/nonexistent/file_xyz")


class TestReexportedHashConstructors(unittest.TestCase):
    """The module re-exports the :mod:`hashlib` constructors unchanged."""

    DIGEST_SIZES = {
        "sha1": 20,
        "sha224": 28,
        "sha256": 32,
        "sha384": 48,
        "sha512": 64,
        "sha3_224": 28,
        "sha3_256": 32,
        "sha3_384": 48,
        "sha3_512": 64,
        "blake2s": 32,
        "blake2b": 64,
    }

    def test_constructors_are_the_hashlib_objects(self):
        for name in self.DIGEST_SIZES:
            self.assertIs(getattr(hashlib_utils, name), getattr(hashlib, name), name)

    def test_constructors_digest_matches_hashlib(self):
        data = b"agentic scaffolding"
        for name, size in self.DIGEST_SIZES.items():
            expected = getattr(hashlib, name)(data).digest()
            actual = getattr(hashlib_utils, name)(data).digest()
            self.assertEqual(actual, expected, name)
            self.assertEqual(len(actual), size, name)


class TestExtendedHashFamily(unittest.TestCase):
    """The ``*_hash`` convenience family matches :mod:`hashlib` digests."""

    DIGEST_SIZES = {
        "sha224_hash": 28,
        "sha384_hash": 48,
        "sha3_224_hash": 28,
        "sha3_384_hash": 48,
    }

    def test_digest_matches_hashlib(self):
        data = b"agentic scaffolding"
        for name, size in self.DIGEST_SIZES.items():
            func = getattr(hashlib_utils, name)
            expected = getattr(hashlib, name[: -len("_hash")])(data).digest()
            actual = func(data)
            self.assertEqual(actual, expected, name)
            self.assertEqual(len(actual), size, name)

    def test_rejects_non_bytes(self):
        for name in self.DIGEST_SIZES:
            func = getattr(hashlib_utils, name)
            with self.assertRaises(TypeError):
                func("not bytes")  # type: ignore[arg-type]


class TestBoolRejection(unittest.TestCase):
    def test_file_hash_rejects_bool_chunk_size(self):
        with tempfile.NamedTemporaryFile(delete=False) as f:
            f.write(b"test")
            path = f.name
        try:
            with self.assertRaises(TypeError):
                file_hash(path, chunk_size=True)  # type: ignore[arg-type]
        finally:
            os.unlink(path)


class TestFileDigest(unittest.TestCase):
    def test_matches_hashlib(self):
        data = b"hello world"
        with tempfile.NamedTemporaryFile() as fh:
            fh.write(data)
            fh.flush()
            fh.seek(0)
            digest = file_digest(fh)
        self.assertEqual(digest.hexdigest(), hashlib.sha256(data).hexdigest())
        self.assertEqual(digest.digest(), hashlib.sha256(data).digest())

    def test_default_algorithm_is_sha256(self):
        data = b"default algorithm"
        with tempfile.NamedTemporaryFile() as fh:
            fh.write(data)
            fh.flush()
            fh.seek(0)
            self.assertEqual(file_digest(fh).hexdigest(), hashlib.sha256(data).hexdigest())

    def test_other_algorithm(self):
        data = b"algorithm md5"
        with tempfile.NamedTemporaryFile() as fh:
            fh.write(data)
            fh.flush()
            fh.seek(0)
            digest = file_digest(fh, algorithm="md5").hexdigest()
        self.assertEqual(digest, hashlib.md5(data).hexdigest())

    def test_unsupported_algorithm_raises(self):
        with tempfile.NamedTemporaryFile() as fh:
            fh.write(b"data")
            fh.flush()
            fh.seek(0)
            with self.assertRaises(ValueError):
                file_digest(fh, algorithm="not_a_real_algorithm")

    def test_type_errors(self):
        with tempfile.NamedTemporaryFile() as fh:
            fh.write(b"data")
            fh.flush()
            fh.seek(0)
            with self.assertRaises(TypeError):
                file_digest(fh, algorithm=123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            file_digest(object())  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()
