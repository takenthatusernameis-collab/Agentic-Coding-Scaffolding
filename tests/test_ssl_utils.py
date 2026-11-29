import ssl
import unittest
from datetime import datetime, timezone
from unittest import mock

import ssl_utils


class TestSSLUtils(unittest.TestCase):
    def test_create_default_context(self):
        ctx = ssl_utils.create_default_context()
        self.assertIsInstance(ctx, ssl.SSLContext)

    def test_create_context_defaults(self):
        ctx = ssl_utils.create_context()
        self.assertIsInstance(ctx, ssl.SSLContext)

    def test_create_context_with_protocol(self):
        if ssl_utils.PROTOCOL_TLS_CLIENT is not None:
            ctx = ssl_utils.create_context(protocol=ssl_utils.PROTOCOL_TLS_CLIENT)
            self.assertIsInstance(ctx, ssl.SSLContext)
        if ssl_utils.PROTOCOL_TLS_SERVER is not None:
            ctx = ssl_utils.create_context(protocol=ssl_utils.PROTOCOL_TLS_SERVER)
            self.assertIsInstance(ctx, ssl.SSLContext)

    def test_create_context_invalid_protocol(self):
        with self.assertRaises(ValueError):
            ssl_utils.create_context(protocol=999999)

    def test_create_context_invalid_type(self):
        with self.assertRaises(TypeError):
            ssl_utils.create_context(protocol="tls")

    def test_create_context_invalid_type_bool(self):
        with self.assertRaises(TypeError):
            ssl_utils.create_context(protocol=True)

    def test_create_context_invalid_type_float(self):
        with self.assertRaises(TypeError):
            ssl_utils.create_context(protocol=1.0)

    def test_get_default_verify_paths(self):
        paths = ssl_utils.get_default_verify_paths()
        self.assertTrue(hasattr(paths, "cafile"))
        self.assertTrue(hasattr(paths, "capath"))
        self.assertTrue(hasattr(paths, "openssl_cafile"))
        self.assertTrue(hasattr(paths, "openssl_capath"))

    def test_is_tls_version_supported(self):
        self.assertIsInstance(ssl_utils.is_tls_version_supported(ssl.PROTOCOL_TLS_CLIENT), bool)
        if ssl_utils.PROTOCOL_TLSv1_2 is not None:
            self.assertIsInstance(
                ssl_utils.is_tls_version_supported(ssl_utils.PROTOCOL_TLSv1_2), bool
            )

    def test_is_tls_version_supported_invalid_type(self):
        with self.assertRaises(TypeError):
            ssl_utils.is_tls_version_supported("1.2")

    def test_is_tls_version_supported_invalid_type_bool(self):
        with self.assertRaises(TypeError):
            ssl_utils.is_tls_version_supported(True)

    @unittest.skipUnless(hasattr(ssl, "TLSVersion"), "TLSVersion enum unavailable")
    def test_is_tls_version_supported_enum_uses_support_flags(self):
        # Each TLSVersion enum member must consult the matching HAS_* flag,
        # not blindly return True for every non-v1.3 version.
        if hasattr(ssl, "TLSVersion"):
            with mock.patch.object(ssl_utils.ssl, "HAS_TLSv1_2", False):
                self.assertFalse(
                    ssl_utils.is_tls_version_supported(ssl.TLSVersion.TLSv1_2)
                )
            with mock.patch.object(ssl_utils.ssl, "HAS_TLSv1_1", False):
                self.assertFalse(
                    ssl_utils.is_tls_version_supported(ssl.TLSVersion.TLSv1_1)
                )
            with mock.patch.object(ssl_utils.ssl, "HAS_TLSv1", False):
                self.assertFalse(
                    ssl_utils.is_tls_version_supported(ssl.TLSVersion.TLSv1)
                )
            with mock.patch.object(ssl_utils.ssl, "HAS_TLSv1_3", False):
                self.assertFalse(
                    ssl_utils.is_tls_version_supported(ssl.TLSVersion.TLSv1_3)
                )

    def test_cert_time_to_seconds_valid(self):
        # GeneralizedTime format as in certs
        result = ssl_utils.cert_time_to_seconds("20240101000000Z")
        self.assertIsInstance(result, int)

    def test_cert_time_to_seconds_valid_no_z(self):
        result = ssl_utils.cert_time_to_seconds("20240101000000")
        self.assertIsInstance(result, int)

    def test_cert_time_to_seconds_invalid_type(self):
        with self.assertRaises(TypeError):
            ssl_utils.cert_time_to_seconds(20240101)

    def test_cert_time_to_seconds_invalid_empty(self):
        with self.assertRaises(ValueError):
            ssl_utils.cert_time_to_seconds("")

    def test_cert_time_to_seconds_invalid_format(self):
        with self.assertRaises(ValueError):
            ssl_utils.cert_time_to_seconds("not-a-date")

    def test_get_cert_subject(self):
        cert = {"subject": ((("commonName", "example.com"),),)}
        subject = ssl_utils.get_cert_subject(cert)
        self.assertEqual(subject, ((("commonName", "example.com"),),))

    def test_get_cert_subject_invalid_type(self):
        with self.assertRaises(TypeError):
            ssl_utils.get_cert_subject("cert")

    def test_get_cert_issuer(self):
        cert = {"issuer": ((("commonName", "CA"),),)}
        issuer = ssl_utils.get_cert_issuer(cert)
        self.assertEqual(issuer, ((("commonName", "CA"),),))

    def test_get_cert_issuer_invalid_type(self):
        with self.assertRaises(TypeError):
            ssl_utils.get_cert_issuer(None)

    def test_get_cert_san(self):
        cert = {"subjectAltName": [("DNS", "example.com")]}
        san = ssl_utils.get_cert_san(cert)
        self.assertEqual(san, [("DNS", "example.com")])

    def test_get_cert_san_missing(self):
        cert = {}
        san = ssl_utils.get_cert_san(cert)
        self.assertEqual(san, [])

    def test_get_cert_san_invalid_type(self):
        with self.assertRaises(TypeError):
            ssl_utils.get_cert_san("bad")

    def test_cert_is_valid_at_time(self):
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        not_before = (now.replace(year=now.year - 1)).strftime("%Y%m%d%H%M%S") + "Z"
        not_after = (now.replace(year=now.year + 1)).strftime("%Y%m%d%H%M%S") + "Z"
        cert = {"notBefore": not_before, "notAfter": not_after}
        self.assertTrue(ssl_utils.cert_is_valid_at_time(cert))

    def test_cert_is_valid_at_time_with_time_arg(self):
        # Far past
        cert = {"notBefore": "20200101000000Z", "notAfter": "20200102000000Z"}
        self.assertFalse(ssl_utils.cert_is_valid_at_time(cert, time=1690000000))
        # In range
        self.assertTrue(ssl_utils.cert_is_valid_at_time(cert, time=1577865600))
        # 2020-01-01 12:00:00Z approx

    def test_cert_is_valid_at_time_invalid_cert_type(self):
        with self.assertRaises(TypeError):
            ssl_utils.cert_is_valid_at_time("cert")

    def test_cert_is_valid_at_time_missing_fields(self):
        with self.assertRaises(KeyError):
            ssl_utils.cert_is_valid_at_time({})

    def test_cert_is_valid_at_time_invalid_time_type(self):
        cert = {"notBefore": "20200101000000Z", "notAfter": "20200102000000Z"}
        with self.assertRaises(TypeError):
            ssl_utils.cert_is_valid_at_time(cert, time="now")

    def test_cert_is_valid_at_time_invalid_time_bool(self):
        cert = {"notBefore": "20200101000000Z", "notAfter": "20200102000000Z"}
        with self.assertRaises(TypeError):
            ssl_utils.cert_is_valid_at_time(cert, time=True)

    def test_cert_is_valid_at_time_invalid_time_non_finite(self):
        cert = {"notBefore": "20200101000000Z", "notAfter": "20200102000000Z"}
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    ssl_utils.cert_is_valid_at_time(cert, time=bad)

    def test_match_hostname_rejects_a_missing_certificate(self):
        with self.assertRaises(TypeError):
            ssl_utils.match_hostname(None, "example.com")

    def test_match_hostname_rejects_a_non_string_hostname(self):
        with self.assertRaises(TypeError):
            ssl_utils.match_hostname({}, 123)

    def test_match_hostname_rejects_an_empty_hostname(self):
        with self.assertRaises(ValueError):
            ssl_utils.match_hostname({}, "")

    def test_match_hostname_accepts_a_certificate_mapping(self):
        self.assertIsNone(ssl_utils.match_hostname({"subject": ()}, "example.com"))

    def test_match_hostname_propagates_a_mismatch(self):
        if hasattr(ssl, "match_hostname"):
            with mock.patch.object(
                ssl_utils.ssl, "match_hostname", create=True, side_effect=ssl.CertificateError()
            ):
                with self.assertRaises(ssl.CertificateError):
                    ssl_utils.match_hostname({"subject": ()}, "example.com")
        else:
            with self.assertRaises(ssl.CertificateError):
                ssl_utils.match_hostname(
                    {"subject": ((("commonName", "wrong.example"),),)}, "example.com"
                )

    def test_match_hostname_fallback_rejects_a_mismatched_cn(self):
        if hasattr(ssl, "match_hostname"):
            self.skipTest("fallback path only runs when ssl.match_hostname is unavailable")
        with self.assertRaises(ssl.CertificateError):
            ssl_utils.match_hostname(
                {"subject": ((("commonName", "wrong.example"),),)}, "example.com"
            )

    def test_match_hostname_fallback_accepts_a_matching_cn(self):
        if hasattr(ssl, "match_hostname"):
            self.skipTest("fallback path only runs when ssl.match_hostname is unavailable")
        self.assertIsNone(
            ssl_utils.match_hostname(
                {"subject": ((("commonName", "example.com"),),)}, "example.com"
            )
        )

    def test_match_hostname_fallback_accepts_a_wildcard_cn(self):
        if hasattr(ssl, "match_hostname"):
            self.skipTest("fallback path only runs when ssl.match_hostname is unavailable")
        self.assertIsNone(
            ssl_utils.match_hostname(
                {"subject": ((("commonName", "*.example.com"),),)}, "sub.example.com"
            )
        )

    def test_match_hostname_fallback_is_case_insensitive(self):
        if hasattr(ssl, "match_hostname"):
            self.skipTest("fallback path only runs when ssl.match_hostname is unavailable")
        # DNS hostnames are case-insensitive; a CN differing only by case must match.
        self.assertIsNone(
            ssl_utils.match_hostname(
                {"subject": ((("commonName", "Example.COM"),),)}, "example.com"
            )
        )

    def test_match_hostname_fallback_wildcard_is_case_insensitive(self):
        if hasattr(ssl, "match_hostname"):
            self.skipTest("fallback path only runs when ssl.match_hostname is unavailable")
        self.assertIsNone(
            ssl_utils.match_hostname(
                {"subject": ((("commonName", "*.Example.COM"),),)}, "sub.example.com"
            )
        )

    def test_get_server_certificate_returns_bytes(self):
        with mock.patch.object(ssl_utils.ssl, "get_server_certificate", return_value="PEMDATA"):
            self.assertEqual(ssl_utils.get_server_certificate(object()), b"PEMDATA")

    def test_get_server_certificate_passes_bytes_through(self):
        with mock.patch.object(ssl_utils.ssl, "get_server_certificate", return_value=b"RAW"):
            self.assertEqual(ssl_utils.get_server_certificate(object()), b"RAW")

    def test_get_server_certificate_tuple_returns_a_single_element_tuple(self):
        with mock.patch.object(ssl_utils.ssl, "get_server_certificate", return_value="PEMDATA"):
            self.assertEqual(ssl_utils.get_server_certificate_tuple(object()), (b"PEMDATA",))

    def test_verify_cert_chain_rejects_a_missing_certificate(self):
        with self.assertRaises(TypeError):
            ssl_utils.verify_cert_chain(None)

    def test_verify_cert_chain_rejects_a_non_sequence_chain(self):
        with self.assertRaises(TypeError):
            ssl_utils.verify_cert_chain({"subject": ()}, "not-a-chain")

    def test_verify_cert_chain_accepts_a_certificate_mapping(self):
        self.assertIsNone(ssl_utils.verify_cert_chain({"subject": ()}))


class TestReexportedConstants(unittest.TestCase):
    """The re-exported protocol constants and verify-path type match the standard library."""

    def test_protocol_constants_match_ssl(self):
        for name in (
            "PROTOCOL_TLS",
            "PROTOCOL_SSLv23",
            "PROTOCOL_TLSv1",
            "PROTOCOL_TLSv1_1",
            "PROTOCOL_TLSv1_3",
        ):
            self.assertEqual(getattr(ssl_utils, name), getattr(ssl, name, None), name)

    def test_default_verify_paths_is_the_ssl_type(self):
        self.assertIs(ssl_utils.DefaultVerifyPaths, ssl.DefaultVerifyPaths)
        paths = ssl_utils.get_default_verify_paths()
        self.assertIsInstance(paths, ssl_utils.DefaultVerifyPaths)
        self.assertTrue(hasattr(paths, "cafile"))
        self.assertTrue(hasattr(paths, "openssl_cafile"))
