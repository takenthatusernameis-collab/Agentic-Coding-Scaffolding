"""Low-level socket utilities wrapping the standard library socket module.

The :mod:`socket` module is the foundation of all network communication in
Python. This wrapper exposes a small, validated surface over it so callers can
create sockets, resolve addresses, move data over connections, and translate
numeric error codes into readable names without repeating the usual type
checks.
"""

from __future__ import annotations

import errno
import math
import socket
from typing import Any, List, Optional, Tuple

__all__ = [
    "AF_INET",
    "AF_INET6",
    "AF_UNIX",
    "SOCK_STREAM",
    "SOCK_DGRAM",
    "SHUT_RD",
    "SHUT_WR",
    "SHUT_RDWR",
    "create_socket",
    "create_tcp_socket",
    "create_udp_socket",
    "socket_address",
    "resolve_address",
    "connect_socket",
    "create_connection",
    "create_server",
    "bind_socket",
    "listen_socket",
    "accept_connection",
    "send_all",
    "send_to",
    "receive_bytes",
    "receive_from",
    "receive_all",
    "receive_line",
    "set_timeout",
    "get_timeout",
    "set_nonblocking",
    "set_reuse_address",
    "set_keepalive",
    "shutdown_socket",
    "close_socket",
    "get_socket_name",
    "get_peer_name",
    "socket_family_name",
    "socket_type_name",
    "error_name",
    "get_hostname",
    "has_dualstack_ipv6",
    "has_ipv6",
    "is_ipv6_address",
    "is_ipv4_address",
    "inet_aton",
    "inet_ntoa",
    "inet_pton",
    "inet_ntop",
    "htonl",
    "htons",
    "ntohl",
    "ntohs",
]

# Address families re-exported for convenience.
AF_INET = socket.AF_INET
AF_INET6 = socket.AF_INET6
AF_UNIX = socket.AF_UNIX

# Socket types re-exported for convenience.
SOCK_STREAM = socket.SOCK_STREAM
SOCK_DGRAM = socket.SOCK_DGRAM

# Shutdown modes re-exported for convenience.
SHUT_RD = socket.SHUT_RD
SHUT_WR = socket.SHUT_WR
SHUT_RDWR = socket.SHUT_RDWR

# The default buffer size used by the receive helpers.
DEFAULT_BUFFER_SIZE = 4096

# The largest valid TCP/UDP port number.
MAX_PORT = 65535


def _require_socket(sock: Any, name: str = "sock") -> socket.socket:
    """Return *sock* when it is a socket, otherwise raise ``TypeError``."""
    if not isinstance(sock, socket.socket):
        raise TypeError(f"{name} must be a socket, got {type(sock).__name__}")
    return sock


def _require_int(value: Any, name: str) -> int:
    """Return *value* when it is a plain integer, otherwise raise ``TypeError``."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be an int, got {type(value).__name__}")
    return value


def _require_host(value: Any, name: str = "host") -> str:
    """Return *value* when it is a string, otherwise raise ``TypeError``."""
    if not isinstance(value, str):
        raise TypeError(f"{name} must be a string, got {type(value).__name__}")
    return value


def _require_port(value: Any, name: str = "port") -> int:
    """Return *value* when it is a valid port number, otherwise raise."""
    port = _require_int(value, name)
    if not 0 <= port <= MAX_PORT:
        raise ValueError(f"{name} must be between 0 and {MAX_PORT}, got {port}")
    return port


def _require_address(value: Any, name: str = "address") -> Any:
    """Return *value* when it is a ``(host, port)`` pair, otherwise raise."""
    if not isinstance(value, (tuple, list)) or len(value) != 2:
        raise TypeError(f"{name} must be a (host, port) tuple")
    host = _require_host(value[0], f"{name}[0]")
    port = _require_port(value[1], f"{name}[1]")
    return (host, port)


def _require_server_address(value: Any, name: str = "address") -> Tuple[Any, ...]:
    """Return *value* when it is a valid server address, otherwise raise.

    Accepts the two-element ``(host, port)`` form and the optional
    ``flowinfo``/``scope_id`` extension used by IPv6 ``sockaddr`` structures.
    """
    if not isinstance(value, (tuple, list)) or len(value) not in (2, 4):
        raise TypeError(
            f"{name} must be a (host, port[, flowinfo, scope_id]) tuple"
        )
    host = _require_host(value[0], f"{name}[0]")
    port = _require_port(value[1], f"{name}[1]")
    if len(value) == 4:
        flowinfo = _require_int(value[2], f"{name}[2]")
        scope_id = _require_int(value[3], f"{name}[3]")
        return (host, port, flowinfo, scope_id)
    return (host, port)


def _require_data(value: Any, name: str = "data") -> bytes:
    """Return *value* as immutable bytes, otherwise raise ``TypeError``."""
    if isinstance(value, (bytes, bytearray, memoryview)):
        return bytes(value)
    raise TypeError(f"{name} must be bytes-like, got {type(value).__name__}")


def _require_timeout(value: Any, name: str = "timeout") -> Optional[float]:
    """Return *value* when it is ``None`` or a non-negative number."""
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be a number or None, got {type(value).__name__}")
    if not math.isfinite(value):
        raise ValueError(f"{name} must be finite, got {value}")
    if value < 0:
        raise ValueError(f"{name} must be non-negative, got {value}")
    try:
        result = float(value)
    except OverflowError as exc:
        raise ValueError(f"{name} is too large to represent as a float") from exc
    if not _timeout_in_platform_range(result):
        raise ValueError(f"{name} {value!r} is too large for the platform")
    return result


def _timeout_in_platform_range(timeout: float) -> bool:
    """Return ``True`` when *timeout* is accepted by the platform ``settimeout``.

    The standard library stores the timeout in a C ``time_t``; a finite value
    beyond that range raises ``OverflowError: timestamp out of range for
    platform time_t``. Probing a throwaway socket keeps that check identical to
    the real call without leaking a socket in the caller's path.
    """
    probe = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        probe.settimeout(timeout)
    except OverflowError:
        return False
    finally:
        probe.close()
    return True


def create_socket(
    family: int = socket.AF_INET,
    sock_type: int = socket.SOCK_STREAM,
    proto: int = 0,
) -> socket.socket:
    """Create a new socket.

    Args:
        family: Address family, such as ``AF_INET`` or ``AF_INET6``.
        sock_type: Socket type, such as ``SOCK_STREAM`` or ``SOCK_DGRAM``.
        proto: Protocol number, ``0`` for the default protocol.

    Returns:
        The newly created socket.

    Raises:
        TypeError: If an argument has the wrong type.
        OSError: If the socket cannot be created.  # audit-ignore: OSError
    """
    _require_int(family, "family")
    _require_int(sock_type, "sock_type")
    _require_int(proto, "proto")
    return socket.socket(family, sock_type, proto)


def create_tcp_socket(family: int = socket.AF_INET) -> socket.socket:
    """Create a stream (TCP) socket.

    Args:
        family: Address family of the socket.

    Returns:
        The newly created TCP socket.

    Raises:
        TypeError: If *family* is not an integer.
    """
    return create_socket(family, socket.SOCK_STREAM)


def create_udp_socket(family: int = socket.AF_INET) -> socket.socket:
    """Create a datagram (UDP) socket.

    Args:
        family: Address family of the socket.

    Returns:
        The newly created UDP socket.

    Raises:
        TypeError: If *family* is not an integer.
    """
    return create_socket(family, socket.SOCK_DGRAM)


def socket_address(host: str, port: int) -> Tuple[str, int]:
    """Build a validated ``(host, port)`` address pair.

    Args:
        host: Hostname or IP address.
        port: Port number.

    Returns:
        The validated address tuple.

    Raises:
        TypeError: If *host* is not a string or *port* is not an integer.
        ValueError: If *port* is outside the valid range.
    """
    return (_require_host(host), _require_port(port))


def resolve_address(
    host: str,
    port: int,
    family: int = socket.AF_UNSPEC,
    sock_type: int = socket.SOCK_STREAM,
) -> List[Tuple[Any, ...]]:
    """Resolve *host* and *port* into a list of candidate addresses.

    Args:
        host: Hostname or IP address to resolve.
        port: Port number to resolve.
        family: Address family filter, ``AF_UNSPEC`` for every family.
        sock_type: Socket type filter.

    Returns:
        The list of ``(family, type, proto, canonname, sockaddr)`` tuples
        produced by :func:`socket.getaddrinfo`.

    Raises:
        TypeError: If an argument has the wrong type.
        ValueError: If *port* is outside the valid range.
        socket.gaierror: If the address cannot be resolved.
    """
    text = _require_host(host)
    number = _require_port(port)
    _require_int(family, "family")
    _require_int(sock_type, "sock_type")
    return list(socket.getaddrinfo(text, number, family, sock_type))


def connect_socket(
    sock: socket.socket,
    address: Any,
    timeout: Optional[float] = None,
) -> socket.socket:
    """Connect *sock* to *address*.

    Args:
        sock: The socket to connect.
        address: A ``(host, port)`` tuple.
        timeout: Optional timeout applied before connecting.

    Returns:
        The connected socket.

    Raises:
        TypeError: If an argument has the wrong type.
        ValueError: If *timeout* is non-finite, negative, or too large for the
            platform.
        OSError: If the connection fails.  # audit-ignore: OSError
    """
    connection = _require_socket(sock)
    target = _require_address(address)
    wait = _require_timeout(timeout)
    if wait is not None:
        connection.settimeout(wait)
    connection.connect(target)
    return connection


def create_connection(address: Any, timeout: Optional[float] = None) -> socket.socket:
    """Create a socket connected to *address*.

    Args:
        address: A ``(host, port)`` tuple.
        timeout: Optional timeout applied to the new socket.

    Returns:
        The connected socket.

    Raises:
        TypeError: If an argument has the wrong type.
        ValueError: If *timeout* is non-finite, negative, or too large for the
            platform.
        OSError: If the connection fails.  # audit-ignore: OSError
    """
    target = _require_address(address)
    wait = _require_timeout(timeout)
    return socket.create_connection(target, timeout=wait)


def create_server(
    address: Any,
    *,
    family: int = AF_INET,
    backlog: Optional[int] = None,
    reuse_port: bool = False,
    dualstack_ipv6: bool = False,
) -> socket.socket:
    """Create a listening stream socket bound to *address*.

    This mirrors :func:`socket.create_server`: it creates a ``SOCK_STREAM``
    socket, applies the platform's address-reuse options, binds *address*, and
    puts it into listening mode. The returned socket is not closed
    automatically; close it when the server is done.

    Args:
        address: A ``(host, port)`` pair, optionally extended with the IPv6
            ``flowinfo``/``scope_id`` fields. Use port ``0`` to ask the OS for
            an ephemeral port.
        family: Address family, ``AF_INET`` or ``AF_INET6``.
        backlog: Maximum length of the pending-connections queue. When
            ``None`` the platform default is used.
        reuse_port: Whether to enable ``SO_REUSEPORT`` when the platform
            supports it.
        dualstack_ipv6: Whether an ``AF_INET6`` socket should accept both IPv6
            and IPv4 connections when the platform supports it.

    Returns:
        The listening socket.

    Raises:
        TypeError: If *address* is not a valid address tuple, or an option has
            the wrong type.
        ValueError: If *address* is malformed, *backlog* is negative, *family*
            is unsupported for the requested option combination, or the
            platform does not support *reuse_port*/*dualstack_ipv6*.
        OSError: If the socket cannot be created, bound, or put into listening
            mode.  # audit-ignore: OSError

    Examples:
        >>> with create_server(("127.0.0.1", 0)) as server:
        ...     host, port = server.getsockname()[:2]
        >>> host == "127.0.0.1" and port > 0
        True
    """
    bound_address = _require_server_address(address)
    _require_int(family, "family")
    if family not in (AF_INET, AF_INET6):
        raise ValueError(f"family must be AF_INET or AF_INET6, got {family}")
    if backlog is not None:
        _require_int(backlog, "backlog")
        if backlog < 0:
            raise ValueError(f"backlog must be non-negative, got {backlog}")
    if not isinstance(reuse_port, bool):
        raise TypeError(f"reuse_port must be a bool, got {type(reuse_port).__name__}")
    if not isinstance(dualstack_ipv6, bool):
        raise TypeError(
            f"dualstack_ipv6 must be a bool, got {type(dualstack_ipv6).__name__}"
        )
    if dualstack_ipv6:
        if family != AF_INET6:
            raise ValueError("dualstack_ipv6 requires AF_INET6 family")
        if not socket.has_dualstack_ipv6():
            raise ValueError("dualstack_ipv6 not supported on this platform")
    if reuse_port and not hasattr(socket, "SO_REUSEPORT"):
        raise ValueError("SO_REUSEPORT not supported on this platform")
    return socket.create_server(
        bound_address,
        family=family,
        backlog=backlog,
        reuse_port=reuse_port,
        dualstack_ipv6=dualstack_ipv6,
    )


def bind_socket(sock: socket.socket, address: Any) -> socket.socket:
    """Bind *sock* to *address*.

    Args:
        sock: The socket to bind.
        address: A ``(host, port)`` tuple.

    Returns:
        The bound socket.

    Raises:
        TypeError: If an argument has the wrong type.
        OSError: If the bind fails.  # audit-ignore: OSError
    """
    connection = _require_socket(sock)
    target = _require_address(address)
    connection.bind(target)
    return connection


def listen_socket(sock: socket.socket, backlog: int = socket.SOMAXCONN) -> socket.socket:
    """Mark *sock* as a listening socket.

    Args:
        sock: The socket to listen on.
        backlog: Maximum number of pending connections.

    Returns:
        The listening socket.

    Raises:
        TypeError: If an argument has the wrong type.
        ValueError: If *backlog* is negative.
        OSError: If the socket cannot listen.  # audit-ignore: OSError
    """
    connection = _require_socket(sock)
    size = _require_int(backlog, "backlog")
    if size < 0:
        raise ValueError(f"backlog must be non-negative, got {size}")
    connection.listen(size)
    return connection


def accept_connection(sock: socket.socket) -> Tuple[socket.socket, Any]:
    """Accept a pending connection on *sock*.

    Args:
        sock: The listening socket.

    Returns:
        A tuple of the accepted socket and the peer address.

    Raises:
        TypeError: If *sock* is not a socket.
        OSError: If no connection can be accepted.  # audit-ignore: OSError
    """
    connection = _require_socket(sock)
    client, address = connection.accept()
    return client, address


def send_all(sock: socket.socket, data: Any) -> int:
    """Send *data* over *sock*.

    Args:
        sock: The connected socket.
        data: The bytes to send.

    Returns:
        The number of bytes sent.

    Raises:
        TypeError: If an argument has the wrong type.
        OSError: If the data cannot be sent.  # audit-ignore: OSError
    """
    connection = _require_socket(sock)
    payload = _require_data(data)
    connection.sendall(payload)
    return len(payload)


def send_to(sock: socket.socket, data: Any, address: Any) -> int:
    """Send *data* to *address* using *sock*.

    Args:
        sock: The socket to send from.
        data: The bytes to send.
        address: A ``(host, port)`` tuple.

    Returns:
        The number of bytes sent.

    Raises:
        TypeError: If an argument has the wrong type.
        OSError: If the data cannot be sent.  # audit-ignore: OSError
    """
    connection = _require_socket(sock)
    payload = _require_data(data)
    target = _require_address(address)
    return int(connection.sendto(payload, target))


def receive_bytes(sock: socket.socket, bufsize: int = DEFAULT_BUFFER_SIZE) -> bytes:
    """Receive up to *bufsize* bytes from *sock*.

    Args:
        sock: The connected socket.
        bufsize: Maximum number of bytes to read.

    Returns:
        The bytes that were received.

    Raises:
        TypeError: If an argument has the wrong type.
        ValueError: If *bufsize* is not positive.
        OSError: If the data cannot be received.  # audit-ignore: OSError
    """
    connection = _require_socket(sock)
    size = _require_int(bufsize, "bufsize")
    if size <= 0:
        raise ValueError(f"bufsize must be positive, got {size}")
    return bytes(connection.recv(size))


def receive_from(sock: socket.socket, bufsize: int = DEFAULT_BUFFER_SIZE) -> Tuple[bytes, Any]:
    """Receive a datagram from *sock* along with its sender address.

    Args:
        sock: The bound socket.
        bufsize: Maximum number of bytes to read.

    Returns:
        A tuple of the received bytes and the sender address.

    Raises:
        TypeError: If an argument has the wrong type.
        ValueError: If *bufsize* is not positive.
        OSError: If the datagram cannot be received.  # audit-ignore: OSError
    """
    connection = _require_socket(sock)
    size = _require_int(bufsize, "bufsize")
    if size <= 0:
        raise ValueError(f"bufsize must be positive, got {size}")
    data, address = connection.recvfrom(size)
    return bytes(data), address


def receive_all(sock: socket.socket, n: int) -> bytes:
    """Receive up to ``n`` bytes from ``sock``.

    Reads from *sock* in a loop until *n* bytes have been accumulated or the
    peer closes the connection. Returns the bytes received, which may be
    shorter than *n* when the connection ends early.

    Args:
        sock: The connected socket.
        n: The maximum number of bytes to receive.

    Returns:
        The received bytes, at most *n* bytes long.

    Raises:
        TypeError: If *sock* is not a socket or *n* is not an int.
        ValueError: If *n* is negative.
        OSError: If the data cannot be received.  # audit-ignore: OSError

    Examples:
        >>> import socket
        >>> left, right = socket.socketpair()
        >>> send_all(left, b"hello world")
        11
        >>> receive_all(right, 5)
        b'hello'
        >>> left.shutdown(socket.SHUT_WR)
        >>> receive_all(right, 100)
        b' world'
        >>> left.close(); right.close()
    """
    connection = _require_socket(sock)
    count = _require_int(n, "n")
    if count < 0:
        raise ValueError(f"n must be non-negative, got {count}")
    chunks: list[bytes] = []
    remaining = count
    while remaining > 0:
        chunk = connection.recv(min(remaining, DEFAULT_BUFFER_SIZE))
        if not chunk:
            break
        chunks.append(chunk)
        remaining -= len(chunk)
    return b"".join(chunks)


def receive_line(sock: socket.socket) -> bytes:
    """Read from *sock* until a newline or the connection closes.

    Reads one byte at a time, accumulating bytes into a line. The returned line
    includes the trailing newline byte when one is present; when the peer closes
    the connection first, the line is returned without a trailing newline
    (possibly empty).

    Args:
        sock: The connected socket.

    Returns:
        The line received, ending with a single ``\\n`` when one was read.

    Raises:
        TypeError: If *sock* is not a socket.
        OSError: If the data cannot be received.  # audit-ignore: OSError

    Examples:
        >>> left, right = socket.socketpair()
        >>> send_all(left, b"hello\\nworld")
        11
        >>> receive_line(right)
        b'hello\\n'
        >>> left.shutdown(socket.SHUT_WR)
        >>> receive_line(right)
        b'world'
        >>> left.close(); right.close()
    """
    connection = _require_socket(sock)
    chunks: list[bytes] = []
    while True:
        byte = connection.recv(1)
        if not byte:
            break
        chunks.append(byte)
        if byte == b"\n":
            break
    return b"".join(chunks)


def set_timeout(sock: socket.socket, timeout: Optional[float]) -> socket.socket:
    """Set the timeout of *sock*.

    Args:
        sock: The socket to configure.
        timeout: Timeout in seconds, or ``None`` for a blocking socket.

    Returns:
        The configured socket.

    Raises:
        TypeError: If an argument has the wrong type.
        ValueError: If *timeout* is non-finite, negative, or too large for the
            platform.
    """
    connection = _require_socket(sock)
    wait = _require_timeout(timeout)
    connection.settimeout(wait)
    return connection


def get_timeout(sock: socket.socket) -> Optional[float]:
    """Return the timeout of *sock*.

    Args:
        sock: The socket to inspect.

    Returns:
        The timeout in seconds, or ``None`` when the socket is blocking.

    Raises:
        TypeError: If *sock* is not a socket.
    """
    connection = _require_socket(sock)
    timeout = connection.gettimeout()
    if timeout is None:
        return None
    return float(timeout)


def set_nonblocking(sock: socket.socket, flag: bool = True) -> socket.socket:
    """Put *sock* in non-blocking mode, or back into blocking mode.

    Args:
        sock: The socket to configure.
        flag: ``True`` for non-blocking mode, ``False`` for blocking mode.

    Returns:
        The configured socket.

    Raises:
        TypeError: If an argument has the wrong type.
    """
    connection = _require_socket(sock)
    if not isinstance(flag, bool):
        raise TypeError(f"flag must be a bool, got {type(flag).__name__}")
    connection.setblocking(not flag)
    return connection


def set_reuse_address(sock: socket.socket, flag: bool = True) -> socket.socket:
    """Enable or disable address reuse on *sock*.

    Args:
        sock: The socket to configure.
        flag: ``True`` to allow the address to be reused.

    Returns:
        The configured socket.

    Raises:
        TypeError: If an argument has the wrong type.
        OSError: If the option cannot be set.  # audit-ignore: OSError
    """
    connection = _require_socket(sock)
    if not isinstance(flag, bool):
        raise TypeError(f"flag must be a bool, got {type(flag).__name__}")
    connection.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1 if flag else 0)
    return connection


def set_keepalive(sock: socket.socket, flag: bool = True) -> socket.socket:
    """Enable or disable TCP keepalive on *sock*.

    Args:
        sock: The socket to configure.
        flag: ``True`` to enable keepalive probes.

    Returns:
        The configured socket.

    Raises:
        TypeError: If an argument has the wrong type.
        OSError: If the option cannot be set.  # audit-ignore: OSError
    """
    connection = _require_socket(sock)
    if not isinstance(flag, bool):
        raise TypeError(f"flag must be a bool, got {type(flag).__name__}")
    connection.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1 if flag else 0)
    return connection


def shutdown_socket(sock: socket.socket, how: int = socket.SHUT_RDWR) -> socket.socket:
    """Shut down one or both directions of *sock*.

    Args:
        sock: The socket to shut down.
        how: Shutdown mode, one of ``SHUT_RD``, ``SHUT_WR`` or ``SHUT_RDWR``.

    Returns:
        The socket that was shut down.

    Raises:
        TypeError: If an argument has the wrong type.
        OSError: If the shutdown fails.  # audit-ignore: OSError
    """
    connection = _require_socket(sock)
    mode = _require_int(how, "how")
    if mode not in (socket.SHUT_RD, socket.SHUT_WR, socket.SHUT_RDWR):
        raise ValueError(f"how must be one of SHUT_RD, SHUT_WR or SHUT_RDWR, got {mode}")
    connection.shutdown(mode)
    return connection


def close_socket(sock: socket.socket) -> None:
    """Close *sock*.

    Closing an already closed socket is not an error.

    Args:
        sock: The socket to close.

    Raises:
        TypeError: If *sock* is not a socket.
    """
    connection = _require_socket(sock)
    connection.close()


def get_socket_name(sock: socket.socket) -> Any:
    """Return the local address *sock* is bound to.

    Args:
        sock: The socket to inspect.

    Returns:
        The bound address of the socket.

    Raises:
        TypeError: If *sock* is not a socket.
        OSError: If the address cannot be read.  # audit-ignore: OSError
    """
    connection = _require_socket(sock)
    return connection.getsockname()


def get_peer_name(sock: socket.socket) -> Any:
    """Return the address of the peer *sock* is connected to.

    Args:
        sock: The connected socket.

    Returns:
        The peer address of the socket.

    Raises:
        TypeError: If *sock* is not a socket.
        OSError: If the peer address cannot be read.  # audit-ignore: OSError
    """
    connection = _require_socket(sock)
    return connection.getpeername()


def socket_family_name(family: int) -> str:
    """Return the readable name of an address family.

    Args:
        family: The numeric address family.

    Returns:
        The family name, or ``"UNKNOWN"`` when the family is not registered.

    Raises:
        TypeError: If *family* is not an integer.
    """
    number = _require_int(family, "family")
    try:
        return socket.AddressFamily(number).name
    except ValueError:
        return "UNKNOWN"


def socket_type_name(sock_type: int) -> str:
    """Return the readable name of a socket type.

    Args:
        sock_type: The numeric socket type.

    Returns:
        The socket type name, or ``"UNKNOWN"`` when the type is not registered.

    Raises:
        TypeError: If *sock_type* is not an integer.
    """
    number = _require_int(sock_type, "sock_type")
    try:
        return socket.SocketKind(number).name
    except ValueError:
        return "UNKNOWN"


def error_name(error: Any) -> str:
    """Return the symbolic name of an operating system error code.

    Args:
        error: An :class:`OSError` instance or a numeric error code.

    Returns:
        The error name, such as ``"ECONNREFUSED"``, or ``"UNKNOWN"`` when the
        code is not registered.

    Raises:
        TypeError: If *error* is neither an ``OSError`` nor an integer.
    """
    if isinstance(error, OSError):
        code = error.errno
    else:
        code = _require_int(error, "error")
    if code is None:
        return "UNKNOWN"
    return errno.errorcode.get(code, "UNKNOWN")


def get_hostname() -> str:
    """Return the hostname of the local machine."""
    return socket.gethostname()


def has_ipv6() -> bool:
    """Return ``True`` when the platform supports IPv6."""
    return bool(socket.has_ipv6)


def has_dualstack_ipv6() -> bool:
    """Report whether the platform supports dual-stack IPv6 sockets.

    A thin, validated wrapper around :func:`socket.has_dualstack_ipv6`.  The
    stdlib check takes no arguments and reports whether an IPv6 socket bound
    to ``::`` also accepts IPv4 connections.

    Returns:
        ``True`` when dual-stack IPv6 sockets are supported, otherwise
        ``False``.

    Raises:
        NotImplementedError: If the platform does not provide the check.

    Examples:
        >>> has_dualstack_ipv6() in (True, False)
        True
    """
    if not hasattr(socket, "has_dualstack_ipv6"):
        raise NotImplementedError("socket.has_dualstack_ipv6 is unavailable on this platform")
    return socket.has_dualstack_ipv6()


def is_ipv6_address(host: str) -> bool:
    """Return ``True`` when *host* is a valid IPv6 address.

    Args:
        host: The address to inspect.

    Returns:
        ``True`` when *host* is a valid IPv6 address.

    Raises:
        TypeError: If *host* is not a string.
    """
    text = _require_host(host)
    try:
        socket.inet_pton(socket.AF_INET6, text)
    except (OSError, ValueError):
        return False
    return True


def is_ipv4_address(host: str) -> bool:
    """Return ``True`` when *host* is a valid IPv4 address.

    Args:
        host: The address to inspect.

    Returns:
        ``True`` when *host* is a valid IPv4 address.

    Raises:
        TypeError: If *host* is not a string.

    Examples:
        >>> is_ipv4_address("127.0.0.1")
        True
        >>> is_ipv4_address("255.255.255.255")
        True
        >>> is_ipv4_address("::1")
        False
        >>> is_ipv4_address("not-an-address")
        False
    """
    text = _require_host(host)
    try:
        socket.inet_pton(socket.AF_INET, text)
    except (OSError, ValueError):
        return False
    return True


def htonl(host_long: int) -> int:
    """Convert a 32-bit integer from host to network byte order.

    A thin, validated wrapper around :func:`socket.htonl`. *host_long* must be
    a plain integer in ``[0, 2**32 - 1]``; the result is the
    network-byte-order (big-endian) equivalent.

    Args:
        host_long: A 32-bit host-order integer.

    Returns:
        The network-byte-order equivalent of *host_long*.

    Raises:
        TypeError: If *host_long* is not a plain ``int`` (including ``bool``).
        ValueError: If *host_long* is outside the 32-bit range.

    Examples:
        >>> htonl(0x12345678) == socket.htonl(0x12345678)
        True
        >>> ntohl(htonl(0x12345678))
        305419896
        >>> htonl(0) == 0
        True
    """
    if isinstance(host_long, bool) or not isinstance(host_long, int):
        raise TypeError("host_long must be an int")
    if not 0 <= host_long <= 0xFFFFFFFF:
        raise ValueError("host_long must be in the range 0..4294967295")
    return socket.htonl(host_long)


def htons(port: int) -> int:
    """Convert a 16-bit integer from host to network byte order.

    A thin, validated wrapper around :func:`socket.htons`. *port* must be a
    plain integer in ``[0, 65535]``; the result is the network-byte-order
    (big-endian) equivalent (e.g. for a TCP/UDP port number).

    Args:
        port: A 16-bit host-order integer.

    Returns:
        The network-byte-order equivalent of *port*.

    Raises:
        TypeError: If *port* is not a plain ``int`` (including ``bool``).
        ValueError: If *port* is outside the 16-bit range.

    Examples:
        >>> htons(80) == socket.htons(80)
        True
        >>> ntohs(htons(80))
        80
        >>> htons(0) == 0
        True
    """
    if isinstance(port, bool) or not isinstance(port, int):
        raise TypeError("port must be an int")
    if not 0 <= port <= 0xFFFF:
        raise ValueError("port must be in the range 0..65535")
    return socket.htons(port)


def ntohl(net_long: int) -> int:
    """Convert a 32-bit integer from network to host byte order.

    A thin, validated wrapper around :func:`socket.ntohl`. *net_long* must be a
    plain integer in ``[0, 2**32 - 1]``; the result is the host-byte-order
    equivalent.

    Args:
        net_long: A 32-bit network-order integer.

    Returns:
        The host-byte-order equivalent of *net_long*.

    Raises:
        TypeError: If *net_long* is not a plain ``int`` (including ``bool``).
        ValueError: If *net_long* is outside the 32-bit range.

    Examples:
        >>> ntohl(htonl(0x12345678))
        305419896
        >>> ntohl(0) == 0
        True
    """
    if isinstance(net_long, bool) or not isinstance(net_long, int):
        raise TypeError("net_long must be an int")
    if not 0 <= net_long <= 0xFFFFFFFF:
        raise ValueError("net_long must be in the range 0..4294967295")
    return socket.ntohl(net_long)


def ntohs(net_port: int) -> int:
    """Convert a 16-bit integer from network to host byte order.

    A thin, validated wrapper around :func:`socket.ntohs`. *net_port* must be a
    plain integer in ``[0, 65535]``; the result is the host-byte-order
    equivalent (e.g. for a TCP/UDP port number received over the wire).

    Args:
        net_port: A 16-bit network-order integer.

    Returns:
        The host-byte-order equivalent of *net_port*.

    Raises:
        TypeError: If *net_port* is not a plain ``int`` (including ``bool``).
        ValueError: If *net_port* is outside the 16-bit range.

    Examples:
        >>> ntohs(htons(80))
        80
        >>> ntohs(0) == 0
        True
    """
    if isinstance(net_port, bool) or not isinstance(net_port, int):
        raise TypeError("net_port must be an int")
    if not 0 <= net_port <= 0xFFFF:
        raise ValueError("net_port must be in the range 0..65535")
    return socket.ntohs(net_port)


def inet_aton(ip_string: str) -> bytes:
    """Convert a dotted-quad IPv4 address to its packed four-byte form.

    A thin, validated wrapper around :func:`socket.inet_aton`. *ip_string* must
    be a string holding a dotted-quad IPv4 address; the result is the
    corresponding four packed bytes.

    Args:
        ip_string: The dotted-quad IPv4 address.

    Returns:
        The packed four-byte IPv4 address.

    Raises:
        TypeError: If *ip_string* is not a string.
        OSError: If *ip_string* is not a valid IPv4 address.  # audit-ignore: OSError

    Examples:
        >>> inet_aton("192.0.2.1")
        b'\\xc0\\x00\\x02\\x01'
        >>> inet_aton("0.0.0.0")
        b'\\x00\\x00\\x00\\x00'
    """
    text = _require_host(ip_string)
    return socket.inet_aton(text)


def inet_ntoa(packed_ip: bytes | bytearray) -> str:
    """Convert a packed IPv4 address to its dotted-quad text form.

    A thin, validated wrapper around :func:`socket.inet_ntoa`. *packed_ip* must
    hold exactly four bytes (an IPv4 address); the result is the corresponding
    dotted-quad address string.

    Args:
        packed_ip: The packed bytes of the address.

    Returns:
        The dotted-quad text form of the address.

    Raises:
        TypeError: If *packed_ip* is not bytes-like.
        ValueError: If *packed_ip* does not hold exactly four bytes.

    Examples:
        >>> inet_ntoa(bytes([192, 0, 2, 1]))
        '192.0.2.1'
        >>> inet_ntoa(bytes([0, 0, 0, 0]))
        '0.0.0.0'
    """
    if not isinstance(packed_ip, (bytes, bytearray)):
        raise TypeError(f"packed_ip must be bytes, got {type(packed_ip).__name__}")
    if len(packed_ip) != 4:
        raise ValueError(f"a packed IPv4 address holds 4 bytes, got {len(packed_ip)}")
    return socket.inet_ntoa(bytes(packed_ip))


def inet_pton(family: int, ip_string: str) -> bytes:
    """Convert an IP address from text to packed form for a given family.

    A thin, validated wrapper around :func:`socket.inet_pton`. *family* must be
    ``AF_INET`` or ``AF_INET6``; *ip_string* must be a valid textual address for
    that family; the result is the packed binary form (four bytes for IPv4,
    sixteen bytes for IPv6).

    Args:
        family: The address family, ``AF_INET`` or ``AF_INET6``.
        ip_string: The textual IP address.

    Returns:
        The packed binary form of the address.

    Raises:
        TypeError: If *family* is not an int or *ip_string* is not a string.
        ValueError: If *family* is not AF_INET or AF_INET6.
        OSError: If *ip_string* is not a valid address for *family*.  # audit-ignore: OSError

    Examples:
        >>> inet_pton(socket.AF_INET, "192.0.2.1")
        b'\\xc0\\x00\\x02\\x01'
        >>> inet_pton(socket.AF_INET, "0.0.0.0")
        b'\\x00\\x00\\x00\\x00'
        >>> inet_pton(socket.AF_INET6, "::1")
        b'\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x01'
    """
    number = _require_int(family, "family")
    if number not in (socket.AF_INET, socket.AF_INET6):
        raise ValueError(f"family must be AF_INET or AF_INET6, got {number}")
    text = _require_host(ip_string)
    return socket.inet_pton(number, text)


def inet_ntop(family: int, packed_ip: bytes | bytearray) -> str:
    """Convert a packed IP address to its textual form for a given family.

    A thin, validated wrapper around :func:`socket.inet_ntop`. *family* must be
    ``AF_INET`` (four bytes) or ``AF_INET6`` (sixteen bytes); *packed_ip* must
    hold the corresponding packed address; the result is the textual form.

    Args:
        family: The address family, ``AF_INET`` or ``AF_INET6``.
        packed_ip: The packed bytes of the address.

    Returns:
        The textual form of the address.

    Raises:
        TypeError: If *family* is not an int or *packed_ip* is not bytes-like.
        ValueError: If *family* is not AF_INET or AF_INET6, or *packed_ip* does
            not hold the right number of bytes.
        OSError: If *packed_ip* is not a valid packed address for *family*.  # audit-ignore: OSError

    Examples:
        >>> inet_ntop(socket.AF_INET, bytes([192, 0, 2, 1]))
        '192.0.2.1'
        >>> inet_ntop(socket.AF_INET, bytes([0, 0, 0, 0]))
        '0.0.0.0'
        >>> inet_ntop(socket.AF_INET6, bytes([0] * 15 + [1]))
        '::1'
    """
    number = _require_int(family, "family")
    if number not in (socket.AF_INET, socket.AF_INET6):
        raise ValueError(f"family must be AF_INET or AF_INET6, got {number}")
    if not isinstance(packed_ip, (bytes, bytearray)):
        raise TypeError(f"packed_ip must be bytes, got {type(packed_ip).__name__}")
    expected = 4 if number == socket.AF_INET else 16
    if len(packed_ip) != expected:
        kind = "IPv4" if number == socket.AF_INET else "IPv6"
        raise ValueError(f"a packed {kind} address holds {expected} bytes, got {len(packed_ip)}")
    return socket.inet_ntop(number, bytes(packed_ip))
