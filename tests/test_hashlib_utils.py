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
    new,
    pbkdf2_hmac,
    scrypt,
    sha1_hash,
    sha3_224_hash,
    sha3_256_hash,
    sha3_384_hash,
    sha3_512_hash,
    sha224_hash,
    sha256_hash,
    sha384_hash,
    sha512_hash,
    shake_128,
    shake_256,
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


class TestHashlibNew(unittest.TestCase):
    def test_matches_re_exported_constructors(self):
        data = b"agentic scaffolding"
        for name in (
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
        ):
            self.assertEqual(
                new(name, data).hexdigest(),
                getattr(hashlib, name)(data).hexdigest(),
                name,
            )

    def test_supports_algorithm_specific_options(self):
        self.assertEqual(
            new("blake2b", digest_size=16).hexdigest(),
            hashlib.blake2b(digest_size=16).hexdigest(),
        )
        self.assertEqual(
            new("blake2b", b"abc", digest_size=16).hexdigest(),
            hashlib.blake2b(b"abc", digest_size=16).hexdigest(),
        )

    def test_optional_initial_data_and_update(self):
        self.assertEqual(new("sha256").hexdigest(), hashlib.sha256().hexdigest())
        handle = new("sha256")
        handle.update(b"abc")
        self.assertEqual(handle.hexdigest(), hashlib.sha256(b"abc").hexdigest())

    def test_type_errors(self):
        with self.assertRaises(TypeError):
            new(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            new("sha256", "abc")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            new("sha256", 123)  # type: ignore[arg-type]

    def test_value_error_for_unknown_algorithm(self):
        with self.assertRaises(ValueError):
            new("nosuchhash")


class TestPbkdf2Hmac(unittest.TestCase):
    def test_rfc6070_vector(self):
        self.assertEqual(
            pbkdf2_hmac("sha1", b"password", b"salt", 1, 20).hex(),
            "0c60c80f961f0e71f3a9b524af6012062fe037a6",
        )

    def test_default_dklen_matches_digest_size(self):
        self.assertEqual(len(pbkdf2_hmac("sha256", b"pw", b"salt", 1000)), 32)

    def test_matches_hashlib(self):
        kwargs = {
            "hash_name": "sha512",
            "password": b"pw",
            "salt": b"salt",
            "iterations": 500,
            "dklen": 48,
        }
        self.assertEqual(pbkdf2_hmac(**kwargs), hashlib.pbkdf2_hmac(**kwargs))

    def test_accepts_bytearray(self):
        expected = pbkdf2_hmac("sha256", b"pw", b"salt", 1000, 32)
        self.assertEqual(
            pbkdf2_hmac("sha256", bytearray(b"pw"), bytearray(b"salt"), 1000, 32),
            expected,
        )

    def test_type_errors(self):
        with self.assertRaises(TypeError):
            pbkdf2_hmac(b"sha256", b"pw", b"salt", 1, 32)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            pbkdf2_hmac("sha256", "pw", b"salt", 1, 32)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            pbkdf2_hmac("sha256", b"pw", b"salt", True, 32)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            pbkdf2_hmac("sha256", b"pw", b"salt", 1, True)  # type: ignore[arg-type]

    def test_value_errors(self):
        with self.assertRaises(ValueError):
            pbkdf2_hmac("sha256", b"pw", b"salt", 0, 32)
        with self.assertRaises(ValueError):
            pbkdf2_hmac("sha256", b"pw", b"salt", 1, 0)
        with self.assertRaises(ValueError):
            pbkdf2_hmac("nosuch", b"pw", b"salt", 1, 32)


class TestScrypt(unittest.TestCase):
    def test_known_answer_and_delegation(self):
        expected = bytes.fromhex(
            "086be1ce38ba574b6133f2c1cfafecb7f2406cc739054fb368b2cb0f556daf00"
        )
        self.assertEqual(scrypt(b"pw", b"salt", 16, 1, 1, dklen=32), expected)
        self.assertEqual(
            scrypt(b"password", b"salt", 2**14, 8, 1, dklen=32),
            hashlib.scrypt(
                b"password", salt=b"salt", n=2**14, r=8, p=1, dklen=32
            ),
        )

    def test_accepts_bytearray(self):
        expected = scrypt(b"pw", b"salt", 16, 1, 1, dklen=32)
        self.assertEqual(
            scrypt(bytearray(b"pw"), bytearray(b"salt"), 16, 1, 1, dklen=32),
            expected,
        )

    def test_type_errors(self):
        with self.assertRaises(TypeError):
            scrypt(b"pw", b"salt", True, 1, 1, dklen=32)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            scrypt(b"pw", b"salt", 16, 1, 1, maxmem=True, dklen=32)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            scrypt(b"pw", b"salt", 16, 1, 1, dklen=True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            scrypt("pw", b"salt", 16, 1, 1, dklen=32)  # type: ignore[arg-type]

    def test_value_errors(self):
        with self.assertRaises(ValueError):
            scrypt(b"pw", b"salt", 0, 1, 1, dklen=32)
        with self.assertRaises(ValueError):
            scrypt(b"pw", b"salt", 16, 0, 1, dklen=32)
        with self.assertRaises(ValueError):
            scrypt(b"pw", b"salt", 16, 1, 0, dklen=32)
        with self.assertRaises(ValueError):
            scrypt(b"pw", b"salt", 16, 1, 1, maxmem=-1, dklen=32)
        with self.assertRaises(ValueError):
            scrypt(b"pw", b"salt", 16, 1, 1, dklen=0)
        with self.assertRaises(ValueError):
            scrypt(b"pw", b"salt", 2**20, 8, 1, dklen=32, maxmem=1024)


class TestShake(unittest.TestCase):
    def test_known_answers(self):
        self.assertEqual(shake_128(b"", 16).hex(), "7f9c2ba4e88f827d616045507605853e")
        self.assertEqual(shake_256(b"", 16).hex(), "46b9dd2b0ba88d13233b3feb743eeb24")

    def test_matches_hashlib(self):
        self.assertEqual(shake_128(b"abc", 32), hashlib.shake_128(b"abc").digest(32))
        self.assertEqual(shake_256(b"abc", 32), hashlib.shake_256(b"abc").digest(32))

    def test_type_errors(self):
        with self.assertRaises(TypeError):
            shake_128("abc", 16)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            shake_128(b"abc", True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            shake_256(b"abc", 1.5)  # type: ignore[arg-type]

    def test_value_errors(self):
        with self.assertRaises(ValueError):
            shake_128(b"abc", 0)
        with self.assertRaises(ValueError):
            shake_256(b"abc", -1)


if __name__ == "__main__":
    unittest.main()
