"""Tests for socket_utils module."""

import errno
import socket
import unittest
from unittest import mock

import socket_utils


class TestCreateSocket(unittest.TestCase):
    """Verify socket creation helpers."""

    def setUp(self):
        self._sockets = []

    def tearDown(self):
        for sock in getattr(self, "_sockets", []):
            sock.close()
        self._sockets = []

    def _track(self, sock):
        self._sockets.append(sock)
        return sock

    def test_create_socket_defaults_to_tcp(self):
        sock = self._track(socket_utils.create_socket())
        self.assertIsInstance(sock, socket.socket)
        self.assertEqual(sock.family, socket.AF_INET)
        self.assertEqual(sock.type, socket.SOCK_STREAM)

    def test_create_socket_with_udp(self):
        sock = self._track(socket_utils.create_socket(socket.AF_INET, socket.SOCK_DGRAM))
        self.assertEqual(sock.type, socket.SOCK_DGRAM)

    def test_create_socket_rejects_non_int_family(self):
        with self.assertRaises(TypeError):
            socket_utils.create_socket("AF_INET")  # type: ignore[arg-type]

    def test_create_socket_rejects_bool_type(self):
        with self.assertRaises(TypeError):
            socket_utils.create_socket(socket.AF_INET, True)  # type: ignore[arg-type]

    def test_create_socket_rejects_non_int_proto(self):
        with self.assertRaises(TypeError):
            socket_utils.create_socket(socket.AF_INET, socket.SOCK_STREAM, "0")  # type: ignore[arg-type]

    def test_create_tcp_socket(self):
        sock = self._track(socket_utils.create_tcp_socket())
        self.assertEqual(sock.type, socket.SOCK_STREAM)

    def test_create_udp_socket(self):
        sock = self._track(socket_utils.create_udp_socket())
        self.assertEqual(sock.type, socket.SOCK_DGRAM)

    def test_create_udp_socket_rejects_bad_family(self):
        with self.assertRaises(TypeError):
            socket_utils.create_udp_socket(1.5)  # type: ignore[arg-type]


class TestCreateServer(unittest.TestCase):
    """Verify the create_server convenience wrapper."""

    def setUp(self):
        self._sockets = []

    def tearDown(self):
        for sock in self._sockets:
            sock.close()
        self._sockets = []

    def _track(self, sock):
        self._sockets.append(sock)
        return sock

    def test_create_server_binds_ephemeral_port(self):
        server = self._track(socket_utils.create_server(("127.0.0.1", 0)))
        self.assertIsInstance(server, socket.socket)
        self.assertEqual(server.family, socket.AF_INET)
        self.assertEqual(server.type, socket.SOCK_STREAM)
        host, port = server.getsockname()[:2]
        self.assertEqual(host, "127.0.0.1")
        self.assertGreater(port, 0)

    def test_create_server_accepts_connections(self):
        server = self._track(socket_utils.create_server(("127.0.0.1", 0)))
        host, port = server.getsockname()[:2]
        client = self._track(socket.create_connection((host, port), timeout=5))
        self.assertIsInstance(client, socket.socket)
        connection, _ = server.accept()
        self._track(connection)
        self.assertIsInstance(connection, socket.socket)

    def test_create_server_accepts_list_address(self):
        server = self._track(socket_utils.create_server(["127.0.0.1", 0]))
        self.assertIsInstance(server, socket.socket)

    def test_create_server_rejects_non_pair_address(self):
        with self.assertRaises(TypeError):
            socket_utils.create_server("127.0.0.1:0")
        with self.assertRaises(TypeError):
            socket_utils.create_server(("127.0.0.1",))

    def test_create_server_rejects_bad_port(self):
        with self.assertRaises(ValueError):
            socket_utils.create_server(("127.0.0.1", 70000))

    def test_create_server_rejects_bool_backlog(self):
        with self.assertRaises(TypeError):
            socket_utils.create_server(("127.0.0.1", 0), backlog=True)

    def test_create_server_rejects_negative_backlog(self):
        with self.assertRaises(ValueError):
            socket_utils.create_server(("127.0.0.1", 0), backlog=-1)

    def test_create_server_rejects_non_bool_reuse_port(self):
        with self.assertRaises(TypeError):
            socket_utils.create_server(("127.0.0.1", 0), reuse_port=1)

    def test_create_server_rejects_non_bool_dualstack(self):
        with self.assertRaises(TypeError):
            socket_utils.create_server(("127.0.0.1", 0), dualstack_ipv6=0)

    def test_create_server_dualstack_requires_ipv6(self):
        with self.assertRaises(ValueError):
            socket_utils.create_server(("127.0.0.1", 0), dualstack_ipv6=True)

    def test_create_server_rejects_unsupported_family(self):
        with self.assertRaises(ValueError):
            socket_utils.create_server(("127.0.0.1", 0), family=socket.AF_UNIX)

    def test_create_server_reuse_port_when_supported(self):
        if not hasattr(socket, "SO_REUSEPORT"):
            self.skipTest("SO_REUSEPORT not supported on this platform")
        server = self._track(
            socket_utils.create_server(("127.0.0.1", 0), reuse_port=True)
        )
        self.assertIsInstance(server, socket.socket)

    def test_create_server_accepts_ipv6_flowinfo_tuple(self):
        if not socket.has_ipv6:
            self.skipTest("IPv6 not available")
        try:
            server = self._track(
                socket_utils.create_server(
                    ("::1", 0, 0, 0), family=socket.AF_INET6
                )
            )
        except OSError:
            self.skipTest("IPv6 loopback unavailable")
        self.assertEqual(server.family, socket.AF_INET6)
        self.assertEqual(server.getsockname()[0], "::1")


class TestAddressHelpers(unittest.TestCase):
    """Verify address construction and resolution."""

    def test_socket_address_returns_tuple(self):
        self.assertEqual(socket_utils.socket_address("127.0.0.1", 8080), ("127.0.0.1", 8080))

    def test_socket_address_rejects_non_string_host(self):
        with self.assertRaises(TypeError):
            socket_utils.socket_address(1234, 80)  # type: ignore[arg-type]

    def test_socket_address_rejects_non_int_port(self):
        with self.assertRaises(TypeError):
            socket_utils.socket_address("127.0.0.1", "80")  # type: ignore[arg-type]

    def test_socket_address_rejects_bool_port(self):
        with self.assertRaises(TypeError):
            socket_utils.socket_address("127.0.0.1", True)  # type: ignore[arg-type]

    def test_socket_address_rejects_out_of_range_port(self):
        with self.assertRaises(ValueError):
            socket_utils.socket_address("127.0.0.1", 70000)

    def test_resolve_address_of_loopback(self):
        results = socket_utils.resolve_address("127.0.0.1", 80)
        self.assertTrue(results)
        self.assertTrue(all(len(item) == 5 for item in results))

    def test_resolve_address_rejects_bad_port(self):
        with self.assertRaises(ValueError):
            socket_utils.resolve_address("127.0.0.1", -1)

    def test_resolve_address_rejects_bad_host(self):
        with self.assertRaises(TypeError):
            socket_utils.resolve_address(None, 80)  # type: ignore[arg-type]

    def test_resolve_address_rejects_unknown_host(self):
        with self.assertRaises(socket.gaierror):
            socket_utils.resolve_address("not a valid host", 80)


class TestConnectionHelpers(unittest.TestCase):
    """Verify connecting, binding and listening."""

    def setUp(self):
        self._sockets = []

    def tearDown(self):
        for sock in self._sockets:
            try:
                sock.close()
            except OSError:
                pass
        self._sockets = []

    def _track(self, sock):
        self._sockets.append(sock)
        return sock

    def _server(self):
        server = self._track(socket_utils.create_tcp_socket())
        socket_utils.set_reuse_address(server)
        socket_utils.bind_socket(server, ("127.0.0.1", 0))
        socket_utils.listen_socket(server)
        return server

    def test_connect_and_accept_over_loopback(self):
        server = self._server()
        host, port = socket_utils.get_socket_name(server)[:2]
        client = self._track(socket_utils.create_tcp_socket())
        socket_utils.connect_socket(client, (host, port))
        accepted, address = socket_utils.accept_connection(server)
        self._track(accepted)
        self.assertIsInstance(address, tuple)
        self.assertEqual(socket_utils.get_peer_name(client)[:2], (host, port))
        self.assertEqual(socket_utils.get_peer_name(accepted)[:2], address[:2])

    def test_connect_socket_applies_timeout(self):
        server = self._server()
        host, port = socket_utils.get_socket_name(server)[:2]
        client = self._track(socket_utils.create_tcp_socket())
        socket_utils.connect_socket(client, (host, port), timeout=1)
        accepted, _ = socket_utils.accept_connection(server)
        self._track(accepted)
        self.assertIsInstance(client.gettimeout(), float)
        self.assertGreater(client.gettimeout(), 0)

    def test_connect_socket_requires_socket(self):
        with self.assertRaises(TypeError):
            socket_utils.connect_socket("not a socket", ("127.0.0.1", 80))  # type: ignore[arg-type]

    def test_connect_socket_requires_address_tuple(self):
        sock = self._track(socket_utils.create_tcp_socket())
        with self.assertRaises(TypeError):
            socket_utils.connect_socket(sock, "127.0.0.1:80")  # type: ignore[arg-type]

    def test_connect_socket_rejects_negative_timeout(self):
        sock = self._track(socket_utils.create_tcp_socket())
        with self.assertRaises(ValueError):
            socket_utils.connect_socket(sock, ("127.0.0.1", 80), timeout=-1)

    def test_connect_socket_rejects_too_large_finite_timeout(self):
        sock = self._track(socket_utils.create_tcp_socket())
        with self.assertRaises(ValueError):
            socket_utils.connect_socket(sock, ("127.0.0.1", 80), timeout=1e300)

    def test_bind_socket_requires_socket(self):
        with self.assertRaises(TypeError):
            socket_utils.bind_socket(object(), ("127.0.0.1", 0))  # type: ignore[arg-type]

    def test_listen_socket_rejects_negative_backlog(self):
        sock = self._track(socket_utils.create_tcp_socket())
        with self.assertRaises(ValueError):
            socket_utils.listen_socket(sock, backlog=-1)

    def test_listen_socket_rejects_non_int_backlog(self):
        sock = self._track(socket_utils.create_tcp_socket())
        with self.assertRaises(TypeError):
            socket_utils.listen_socket(sock, backlog="5")  # type: ignore[arg-type]

    def test_accept_connection_requires_socket(self):
        with self.assertRaises(TypeError):
            socket_utils.accept_connection(42)  # type: ignore[arg-type]

    def test_create_connection_to_open_port(self):
        server = self._server()
        host, port = socket_utils.get_socket_name(server)[:2]
        client = self._track(socket_utils.create_connection((host, port), timeout=5))
        accepted, _ = socket_utils.accept_connection(server)
        self._track(accepted)
        self.assertIsInstance(client, socket.socket)

    def test_create_connection_rejects_bad_address(self):
        with self.assertRaises(TypeError):
            socket_utils.create_connection(("127.0.0.1",))  # type: ignore[arg-type]

    def test_create_connection_rejects_too_large_finite_timeout(self):
        with self.assertRaises(ValueError):
            socket_utils.create_connection(("127.0.0.1", 80), timeout=1e300)


class TestDataTransfer(unittest.TestCase):
    """Verify sending and receiving data."""

    def setUp(self):
        self.left, self.right = socket.socketpair()

    def tearDown(self):
        self.left.close()
        self.right.close()

    def test_send_all_and_receive_bytes(self):
        socket_utils.send_all(self.left, b"ping")
        self.assertEqual(socket_utils.receive_bytes(self.right), b"ping")

    def test_send_all_accepts_bytearray(self):
        socket_utils.send_all(self.left, bytearray(b"pong"))
        self.assertEqual(socket_utils.receive_bytes(self.right), b"pong")

    def test_send_all_requires_bytes(self):
        with self.assertRaises(TypeError):
            socket_utils.send_all(self.left, "text")  # type: ignore[arg-type]

    def test_send_all_requires_socket(self):
        with self.assertRaises(TypeError):
            socket_utils.send_all(None, b"data")  # type: ignore[arg-type]

    def test_receive_bytes_requires_positive_bufsize(self):
        with self.assertRaises(ValueError):
            socket_utils.receive_bytes(self.right, bufsize=0)

    def test_receive_bytes_requires_int_bufsize(self):
        with self.assertRaises(TypeError):
            socket_utils.receive_bytes(self.right, bufsize="10")  # type: ignore[arg-type]

    def test_send_and_receive_datagram(self):
        left = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        right = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            left.bind(("127.0.0.1", 0))
            right.bind(("127.0.0.1", 0))
            sent = socket_utils.send_to(left, b"datagram", socket_utils.get_socket_name(right))
            self.assertEqual(sent, 8)
            data, address = socket_utils.receive_from(right)
            self.assertEqual(data, b"datagram")
            self.assertEqual(address[:2], ("127.0.0.1", socket_utils.get_socket_name(left)[1]))
        finally:
            left.close()
            right.close()

    def test_send_to_requires_address(self):
        with self.assertRaises(TypeError):
            socket_utils.send_to(self.left, b"data", "127.0.0.1:9")  # type: ignore[arg-type]

    def test_receive_from_requires_socket(self):
        with self.assertRaises(TypeError):
            socket_utils.receive_from(None)  # type: ignore[arg-type]

    def test_receive_from_requires_positive_bufsize(self):
        left = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        right = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            left.bind(("127.0.0.1", 0))
            right.bind(("127.0.0.1", 0))
            with self.assertRaises(ValueError):
                socket_utils.receive_from(right, bufsize=0)
        finally:
            left.close()
            right.close()

    def test_receive_all_reads_exact_bytes(self):
        socket_utils.send_all(self.left, b"hello world")
        self.assertEqual(socket_utils.receive_all(self.right, 5), b"hello")

    def test_receive_all_returns_all_when_n_exceeds_available(self):
        socket_utils.send_all(self.left, b"ping")
        self.left.close()
        self.assertEqual(socket_utils.receive_all(self.right, 100), b"ping")

    def test_receive_all_accumulates_across_multiple_reads(self):
        socket_utils.send_all(self.left, b"x" * 5000)
        self.assertEqual(socket_utils.receive_all(self.right, 5000), b"x" * 5000)

    def test_receive_all_empty_on_closed_connection(self):
        self.left.close()
        self.assertEqual(socket_utils.receive_all(self.right, 10), b"")

    def test_receive_all_requires_socket(self):
        with self.assertRaises(TypeError):
            socket_utils.receive_all(None, 4)  # type: ignore[arg-type]

    def test_receive_all_requires_int_n(self):
        with self.assertRaises(TypeError):
            socket_utils.receive_all(self.left, "4")  # type: ignore[arg-type]

    def test_receive_all_rejects_negative_n(self):
        with self.assertRaises(ValueError):
            socket_utils.receive_all(self.left, -1)


class TestReceiveLine(unittest.TestCase):
    """Verify line-oriented receiving."""

    def setUp(self):
        self.left, self.right = socket.socketpair()

    def tearDown(self):
        self.left.close()
        self.right.close()

    def test_receive_line_reads_line_with_newline(self):
        socket_utils.send_all(self.left, b"hello\nworld")
        self.assertEqual(socket_utils.receive_line(self.right), b"hello\n")

    def test_receive_line_returns_remainder_without_newline_on_close(self):
        socket_utils.send_all(self.left, b"hello\nworld")
        socket_utils.receive_line(self.right)
        self.left.shutdown(socket.SHUT_WR)
        self.assertEqual(socket_utils.receive_line(self.right), b"world")

    def test_receive_line_empty_on_immediately_closed_connection(self):
        self.left.close()
        self.assertEqual(socket_utils.receive_line(self.right), b"")

    def test_receive_line_reads_one_byte_at_a_time(self):
        socket_utils.send_all(self.left, b"a\n")
        self.assertEqual(socket_utils.receive_line(self.right), b"a\n")

    def test_receive_line_requires_socket(self):
        with self.assertRaises(TypeError):
            socket_utils.receive_line(None)  # type: ignore[arg-type]


class TestSocketOptions(unittest.TestCase):
    """Verify timeout, blocking and socket option helpers."""

    def setUp(self):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    def tearDown(self):
        self.sock.close()

    def test_set_and_get_timeout(self):
        socket_utils.set_timeout(self.sock, 2.5)
        self.assertEqual(socket_utils.get_timeout(self.sock), 2.5)

    def test_set_timeout_none_restores_blocking_mode(self):
        socket_utils.set_timeout(self.sock, 1.0)
        socket_utils.set_timeout(self.sock, None)
        self.assertIsNone(socket_utils.get_timeout(self.sock))

    def test_set_timeout_rejects_bad_type(self):
        with self.assertRaises(TypeError):
            socket_utils.set_timeout(self.sock, "5")  # type: ignore[arg-type]

    def test_set_timeout_rejects_negative_value(self):
        with self.assertRaises(ValueError):
            socket_utils.set_timeout(self.sock, -0.5)

    def test_set_timeout_rejects_non_finite_value(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    socket_utils.set_timeout(self.sock, bad)

    def test_set_timeout_rejects_too_large_finite_value(self):
        with self.assertRaises(ValueError):
            socket_utils.set_timeout(self.sock, 1e300)

    def test_set_nonblocking_switches_mode(self):
        socket_utils.set_nonblocking(self.sock)
        self.assertEqual(self.sock.gettimeout(), 0.0)
        socket_utils.set_nonblocking(self.sock, False)
        self.assertIsNone(self.sock.gettimeout())

    def test_set_nonblocking_rejects_non_bool(self):
        with self.assertRaises(TypeError):
            socket_utils.set_nonblocking(self.sock, 1)  # type: ignore[arg-type]

    def test_set_reuse_address(self):
        socket_utils.set_reuse_address(self.sock)
        self.assertEqual(self.sock.getsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR), 1)

    def test_set_reuse_address_rejects_non_bool(self):
        with self.assertRaises(TypeError):
            socket_utils.set_reuse_address(self.sock, "yes")  # type: ignore[arg-type]

    def test_set_keepalive(self):
        socket_utils.set_keepalive(self.sock)
        self.assertEqual(self.sock.getsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE), 1)

    def test_set_keepalive_rejects_non_bool(self):
        with self.assertRaises(TypeError):
            socket_utils.set_keepalive(self.sock, 0)  # type: ignore[arg-type]

    def test_get_socket_name_of_unbound_socket(self):
        name = socket_utils.get_socket_name(self.sock)
        self.assertIsInstance(name, tuple)

    def test_get_peer_name_requires_socket(self):
        with self.assertRaises(TypeError):
            socket_utils.get_peer_name(None)  # type: ignore[arg-type]


class TestShutdownAndClose(unittest.TestCase):
    """Verify shutting down and closing sockets."""

    def test_shutdown_socket(self):
        left, right = socket.socketpair()
        try:
            socket_utils.shutdown_socket(left, socket_utils.SHUT_WR)
            self.assertEqual(right.recv(1), b"")
        finally:
            left.close()
            right.close()

    def test_shutdown_socket_rejects_unknown_mode(self):
        left, right = socket.socketpair()
        try:
            with self.assertRaises(ValueError):
                socket_utils.shutdown_socket(left, 99)
        finally:
            left.close()
            right.close()

    def test_shutdown_socket_requires_socket(self):
        with self.assertRaises(TypeError):
            socket_utils.shutdown_socket(object())  # type: ignore[arg-type]

    def test_close_socket(self):
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        socket_utils.close_socket(sock)
        self.assertEqual(sock.fileno(), -1)

    def test_close_socket_requires_socket(self):
        with self.assertRaises(TypeError):
            socket_utils.close_socket("not a socket")  # type: ignore[arg-type]


class TestNaming(unittest.TestCase):
    """Verify the naming helpers."""

    def test_socket_family_name(self):
        self.assertEqual(socket_utils.socket_family_name(socket.AF_INET), "AF_INET")
        self.assertEqual(socket_utils.socket_family_name(socket.AF_INET6), "AF_INET6")

    def test_socket_family_name_of_unknown_family(self):
        self.assertEqual(socket_utils.socket_family_name(9999), "UNKNOWN")

    def test_socket_family_name_rejects_non_int(self):
        with self.assertRaises(TypeError):
            socket_utils.socket_family_name("AF_INET")  # type: ignore[arg-type]

    def test_socket_type_name(self):
        self.assertEqual(socket_utils.socket_type_name(socket.SOCK_STREAM), "SOCK_STREAM")
        self.assertEqual(socket_utils.socket_type_name(socket.SOCK_DGRAM), "SOCK_DGRAM")

    def test_socket_type_name_of_unknown_type(self):
        self.assertEqual(socket_utils.socket_type_name(9999), "UNKNOWN")

    def test_socket_type_name_rejects_non_int(self):
        with self.assertRaises(TypeError):
            socket_utils.socket_type_name(None)  # type: ignore[arg-type]

    def test_error_name_of_os_error(self):
        error = OSError(errno.ECONNREFUSED, "Connection refused")
        self.assertEqual(socket_utils.error_name(error), "ECONNREFUSED")

    def test_error_name_of_code(self):
        self.assertEqual(socket_utils.error_name(errno.EAGAIN), "EAGAIN")

    def test_error_name_of_unknown_code(self):
        self.assertEqual(socket_utils.error_name(999999), "UNKNOWN")

    def test_error_name_of_os_error_without_errno(self):
        self.assertEqual(socket_utils.error_name(OSError("boom")), "UNKNOWN")

    def test_error_name_rejects_non_int(self):
        with self.assertRaises(TypeError):
            socket_utils.error_name("ECONNREFUSED")  # type: ignore[arg-type]


class TestHostInformation(unittest.TestCase):
    """Verify host related helpers."""

    def test_get_hostname(self):
        self.assertIsInstance(socket_utils.get_hostname(), str)
        self.assertTrue(socket_utils.get_hostname())

    def test_has_ipv6(self):
        self.assertIsInstance(socket_utils.has_ipv6(), bool)

    def test_is_ipv6_address(self):
        self.assertTrue(socket_utils.is_ipv6_address("::1"))
        self.assertTrue(socket_utils.is_ipv6_address("2001:db8::1"))

    def test_is_ipv6_address_rejects_ipv4(self):
        self.assertFalse(socket_utils.is_ipv6_address("127.0.0.1"))

    def test_is_ipv6_address_rejects_garbage(self):
        self.assertFalse(socket_utils.is_ipv6_address("not-an-address"))

    def test_is_ipv6_address_requires_string(self):
        with self.assertRaises(TypeError):
            socket_utils.is_ipv6_address(None)  # type: ignore[arg-type]

    def test_is_ipv4_address(self):
        self.assertTrue(socket_utils.is_ipv4_address("127.0.0.1"))
        self.assertTrue(socket_utils.is_ipv4_address("0.0.0.0"))
        self.assertTrue(socket_utils.is_ipv4_address("255.255.255.255"))
        self.assertTrue(socket_utils.is_ipv4_address("192.168.1.1"))

    def test_is_ipv4_address_rejects_ipv6(self):
        self.assertFalse(socket_utils.is_ipv4_address("::1"))
        self.assertFalse(socket_utils.is_ipv4_address("2001:db8::1"))

    def test_is_ipv4_address_rejects_garbage(self):
        self.assertFalse(socket_utils.is_ipv4_address("not-an-address"))
        self.assertFalse(socket_utils.is_ipv4_address("999.999.999.999"))
        self.assertFalse(socket_utils.is_ipv4_address("1.2.3"))

    def test_is_ipv4_address_requires_string(self):
        with self.assertRaises(TypeError):
            socket_utils.is_ipv4_address(None)  # type: ignore[arg-type]


class TestHasDualstackIpv6(unittest.TestCase):
    """Verify the dual-stack IPv6 capability check."""

    @unittest.skipUnless(hasattr(socket, "has_dualstack_ipv6"), "stdlib lacks has_dualstack_ipv6")
    def test_delegates_true(self):
        with mock.patch.object(socket, "has_dualstack_ipv6", return_value=True):
            self.assertTrue(socket_utils.has_dualstack_ipv6())

    @unittest.skipUnless(hasattr(socket, "has_dualstack_ipv6"), "stdlib lacks has_dualstack_ipv6")
    def test_delegates_false(self):
        with mock.patch.object(socket, "has_dualstack_ipv6", return_value=False):
            self.assertFalse(socket_utils.has_dualstack_ipv6())

    @unittest.skipUnless(hasattr(socket, "has_dualstack_ipv6"), "stdlib lacks has_dualstack_ipv6")
    def test_missing_capability_raises_not_implemented(self):
        class _SocketWithoutDualstack:
            has_ipv6 = False

        with mock.patch.object(socket_utils, "socket", _SocketWithoutDualstack()):
            with self.assertRaises(NotImplementedError):
                socket_utils.has_dualstack_ipv6()

    @unittest.skipUnless(hasattr(socket, "has_dualstack_ipv6"), "stdlib lacks has_dualstack_ipv6")
    def test_real_platform_answer_is_bool(self):
        self.assertIsInstance(socket_utils.has_dualstack_ipv6(), bool)


class TestReExportedConstants(unittest.TestCase):
    """Verify the socket constants re-exported for convenience."""

    def test_address_families(self):
        self.assertIs(socket_utils.AF_INET, socket.AF_INET)
        self.assertIs(socket_utils.AF_INET6, socket.AF_INET6)
        self.assertIs(socket_utils.AF_UNIX, socket.AF_UNIX)

    def test_socket_types(self):
        self.assertIs(socket_utils.SOCK_STREAM, socket.SOCK_STREAM)
        self.assertIs(socket_utils.SOCK_DGRAM, socket.SOCK_DGRAM)

    def test_shutdown_how(self):
        self.assertIs(socket_utils.SHUT_RD, socket.SHUT_RD)
        self.assertIs(socket_utils.SHUT_WR, socket.SHUT_WR)
        self.assertIs(socket_utils.SHUT_RDWR, socket.SHUT_RDWR)


class TestByteOrder(unittest.TestCase):
    """Verify the byte-order conversion helpers."""

    def test_htons_round_trip(self):
        self.assertEqual(socket_utils.ntohs(socket_utils.htons(80)), 80)
        self.assertEqual(socket_utils.ntohs(socket_utils.htons(0)), 0)
        self.assertEqual(socket_utils.ntohs(socket_utils.htons(65535)), 65535)

    def test_htons_matches_stdlib(self):
        for value in (0, 1, 80, 443, 65535):
            self.assertEqual(socket_utils.htons(value), socket.htons(value))

    def test_htons_rejects_invalid_types(self):
        for bad in (True, False, 1.5, "80", None, [80]):
            with self.assertRaises(TypeError):
                socket_utils.htons(bad)  # type: ignore[arg-type]

    def test_htons_rejects_out_of_range(self):
        for bad in (-1, 65536, 100000):
            with self.assertRaises(ValueError):
                socket_utils.htons(bad)

    def test_ntohs_matches_stdlib(self):
        for value in (0, 1, 80, 443, 65535):
            self.assertEqual(socket_utils.ntohs(value), socket.ntohs(value))

    def test_ntohs_rejects_invalid_types(self):
        for bad in (True, 1.5, "80", None):
            with self.assertRaises(TypeError):
                socket_utils.ntohs(bad)  # type: ignore[arg-type]

    def test_ntohs_rejects_out_of_range(self):
        for bad in (-1, 65536):
            with self.assertRaises(ValueError):
                socket_utils.ntohs(bad)

    def test_htonl_round_trip(self):
        self.assertEqual(socket_utils.ntohl(socket_utils.htonl(0x12345678)), 0x12345678)
        self.assertEqual(socket_utils.ntohl(socket_utils.htonl(0)), 0)
        self.assertEqual(socket_utils.ntohl(socket_utils.htonl(0xFFFFFFFF)), 0xFFFFFFFF)

    def test_htonl_matches_stdlib(self):
        for value in (0, 1, 0x12345678, 0xFFFFFFFF):
            self.assertEqual(socket_utils.htonl(value), socket.htonl(value))

    def test_htonl_rejects_invalid_types(self):
        for bad in (True, 1.5, "1", None):
            with self.assertRaises(TypeError):
                socket_utils.htonl(bad)  # type: ignore[arg-type]

    def test_htonl_rejects_out_of_range(self):
        for bad in (-1, 0x1_0000_0000):
            with self.assertRaises(ValueError):
                socket_utils.htonl(bad)

    def test_ntohl_matches_stdlib(self):
        for value in (0, 1, 0x12345678, 0xFFFFFFFF):
            self.assertEqual(socket_utils.ntohl(value), socket.ntohl(value))

    def test_ntohl_rejects_invalid_types(self):
        for bad in (True, 1.5, "1", None):
            with self.assertRaises(TypeError):
                socket_utils.ntohl(bad)  # type: ignore[arg-type]

    def test_ntohl_rejects_out_of_range(self):
        for bad in (-1, 0x1_0000_0000):
            with self.assertRaises(ValueError):
                socket_utils.ntohl(bad)


class TestInetNtoa(unittest.TestCase):
    """Verify the packed-address-to-text converter."""

    def test_inet_ntoa_ipv4(self):
        self.assertEqual(socket_utils.inet_ntoa(bytes([192, 0, 2, 1])), "192.0.2.1")
        self.assertEqual(socket_utils.inet_ntoa(bytes([0, 0, 0, 0])), "0.0.0.0")
        self.assertEqual(socket_utils.inet_ntoa(bytes([255, 255, 255, 255])), "255.255.255.255")

    def test_inet_ntoa_matches_stdlib(self):
        for packed in (bytes([192, 0, 2, 1]), bytes([0] * 4), bytes([255] * 4)):
            self.assertEqual(socket_utils.inet_ntoa(packed), socket.inet_ntoa(packed))

    def test_inet_ntoa_rejects_invalid_types(self):
        for bad in (None, "192.0.2.1", 192, [192, 0, 2, 1], True):
            with self.assertRaises(TypeError):
                socket_utils.inet_ntoa(bad)  # type: ignore[arg-type]

    def test_inet_ntoa_rejects_invalid_length(self):
        for bad in (
            b"",
            bytes([0]),
            bytes([0, 0, 0]),
            bytes([0] * 5),
            bytes([0] * 16),
            bytes([0] * 32),
        ):
            with self.assertRaises(ValueError):
                socket_utils.inet_ntoa(bad)


class TestInetAton(unittest.TestCase):
    """Verify the text-to-packed IPv4 converter."""

    def test_inet_aton_known_addresses(self):
        self.assertEqual(socket_utils.inet_aton("192.0.2.1"), bytes([192, 0, 2, 1]))
        self.assertEqual(socket_utils.inet_aton("0.0.0.0"), bytes(4))
        self.assertEqual(socket_utils.inet_aton("255.255.255.255"), b"\xff" * 4)

    def test_inet_aton_round_trips_with_inet_ntoa(self):
        for text in ("192.0.2.1", "0.0.0.0", "255.255.255.255", "10.1.2.3"):
            with self.subTest(text=text):
                packed = socket_utils.inet_aton(text)
                self.assertEqual(len(packed), 4)
                self.assertEqual(socket_utils.inet_ntoa(packed), text)

    def test_inet_aton_matches_stdlib(self):
        for text in ("192.0.2.1", "0.0.0.0", "255.255.255.255"):
            self.assertEqual(socket_utils.inet_aton(text), socket.inet_aton(text))

    def test_inet_aton_rejects_non_string(self):
        for bad in (None, 192, b"192.0.2.1", ["192.0.2.1"], True):
            with self.assertRaises(TypeError):
                socket_utils.inet_aton(bad)  # type: ignore[arg-type]

    def test_inet_aton_rejects_invalid_address(self):
        for bad in ("", "not-an-address", "192.0.2.1.1", "256.0.0.1", "999.999.999.999"):
            with self.assertRaises(OSError):
                socket_utils.inet_aton(bad)


class TestInetPtonNtop(unittest.TestCase):
    """Verify the family-aware packed-address converters."""

    def test_inet_pton_ipv4(self):
        self.assertEqual(socket_utils.inet_pton(socket.AF_INET, "192.0.2.1"), bytes([192, 0, 2, 1]))
        self.assertEqual(socket_utils.inet_pton(socket.AF_INET, "0.0.0.0"), bytes(4))
        self.assertEqual(socket_utils.inet_pton(socket.AF_INET, "255.255.255.255"), b"\xff" * 4)

    def test_inet_pton_ipv6(self):
        self.assertEqual(
            socket_utils.inet_pton(socket.AF_INET6, "::1"),
            bytes([0] * 15 + [1]),
        )

    def test_inet_pton_matches_stdlib(self):
        for family, text in (
            (socket.AF_INET, "192.0.2.1"),
            (socket.AF_INET, "0.0.0.0"),
            (socket.AF_INET6, "::1"),
            (socket.AF_INET6, "2001:db8::1"),
        ):
            with self.subTest(family=family, text=text):
                self.assertEqual(
                    socket_utils.inet_pton(family, text),
                    socket.inet_pton(family, text),
                )

    def test_inet_pton_round_trips_with_inet_ntop(self):
        for family, text in (
            (socket.AF_INET, "192.0.2.1"),
            (socket.AF_INET, "10.1.2.3"),
            (socket.AF_INET6, "::1"),
            (socket.AF_INET6, "2001:db8::1"),
        ):
            with self.subTest(family=family, text=text):
                packed = socket_utils.inet_pton(family, text)
                self.assertEqual(socket_utils.inet_ntop(family, packed), text)

    def test_inet_pton_rejects_bad_family(self):
        with self.assertRaises(ValueError):
            socket_utils.inet_pton(socket.AF_UNIX, "127.0.0.1")  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            socket_utils.inet_pton(9999, "127.0.0.1")  # type: ignore[arg-type]

    def test_inet_pton_rejects_invalid_types(self):
        for bad in (None, 192, b"192.0.2.1", ["192.0.2.1"], True):
            with self.assertRaises(TypeError):
                socket_utils.inet_pton(socket.AF_INET, bad)  # type: ignore[arg-type]

    def test_inet_pton_rejects_invalid_address(self):
        for bad in ("", "not-an-address", "192.0.2.1.1", "256.0.0.1", "999.999.999.999"):
            with self.assertRaises(OSError):
                socket_utils.inet_pton(socket.AF_INET, bad)

    def test_inet_ntop_ipv4(self):
        self.assertEqual(socket_utils.inet_ntop(socket.AF_INET, bytes([192, 0, 2, 1])), "192.0.2.1")
        self.assertEqual(socket_utils.inet_ntop(socket.AF_INET, bytes([0, 0, 0, 0])), "0.0.0.0")
        self.assertEqual(
            socket_utils.inet_ntop(socket.AF_INET, bytes([255, 255, 255, 255])),
            "255.255.255.255",
        )

    def test_inet_ntop_ipv6(self):
        self.assertEqual(socket_utils.inet_ntop(socket.AF_INET6, bytes([0] * 15 + [1])), "::1")

    def test_inet_ntop_matches_stdlib(self):
        for family, packed in (
            (socket.AF_INET, bytes([192, 0, 2, 1])),
            (socket.AF_INET, bytes([0] * 4)),
            (socket.AF_INET6, bytes([0] * 15 + [1])),
            (socket.AF_INET6, bytes([0] * 16)),
        ):
            with self.subTest(family=family, packed=packed):
                self.assertEqual(
                    socket_utils.inet_ntop(family, packed),
                    socket.inet_ntop(family, packed),
                )

    def test_inet_ntop_rejects_bad_family(self):
        with self.assertRaises(ValueError):
            socket_utils.inet_ntop(socket.AF_UNIX, bytes([0] * 4))  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            socket_utils.inet_ntop(9999, bytes([0] * 4))  # type: ignore[arg-type]

    def test_inet_ntop_rejects_invalid_types(self):
        for bad in (None, "192.0.2.1", 192, [192, 0, 2, 1], True):
            with self.assertRaises(TypeError):
                socket_utils.inet_ntop(socket.AF_INET, bad)  # type: ignore[arg-type]

    def test_inet_ntop_rejects_wrong_length(self):
        for bad in (
            b"",
            bytes([0]),
            bytes([0, 0, 0]),
            bytes([0] * 5),
            bytes([0] * 16),
        ):
            with self.assertRaises(ValueError):
                socket_utils.inet_ntop(socket.AF_INET, bad)
        for bad in (
            b"",
            bytes([0]),
            bytes([0] * 3),
            bytes([0] * 4),
            bytes([0] * 17),
        ):
            with self.assertRaises(ValueError):
                socket_utils.inet_ntop(socket.AF_INET6, bad)


if __name__ == "__main__":
    unittest.main()
