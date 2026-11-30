"""Tests for asyncio_streams_utils."""

import asyncio

import pytest

from asyncio_streams_utils import (
    FlowControlMixin,
    StreamReader,
    StreamReaderProtocol,
    StreamWriter,
    connect,
    connect_unix,
    open_connection,
    open_unix_connection,
    read_exactly,
    read_line,
    read_until,
    start_server,
    start_unix_server,
    write_and_drain,
)


def test_reexport_identity():
    import asyncio_streams_utils as mod

    assert mod.FlowControlMixin is FlowControlMixin
    assert mod.StreamReader is StreamReader
    assert mod.StreamReaderProtocol is StreamReaderProtocol
    assert mod.StreamWriter is StreamWriter


def test_connect_validates_host():
    with pytest.raises(TypeError):
        asyncio.run(connect(123, 8080))  # type: ignore[arg-type]


def test_connect_validates_port_type():
    with pytest.raises(TypeError):
        asyncio.run(connect("127.0.0.1", "8080"))  # type: ignore[arg-type]


def test_connect_validates_port_range():
    with pytest.raises(ValueError):
        asyncio.run(connect("127.0.0.1", 0))
    with pytest.raises(ValueError):
        asyncio.run(connect("127.0.0.1", 65536))


def test_connect_validates_limit():
    with pytest.raises(TypeError):
        asyncio.run(connect("127.0.0.1", 8080, limit="big"))  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        asyncio.run(connect("127.0.0.1", 8080, limit=0))
    with pytest.raises(ValueError):
        asyncio.run(connect("127.0.0.1", 8080, limit=-1))


def test_connect_validates_timeout():
    with pytest.raises(TypeError):
        asyncio.run(connect("127.0.0.1", 8080, timeout="slow"))  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        asyncio.run(connect("127.0.0.1", 8080, timeout=-1))
    with pytest.raises(ValueError):
        asyncio.run(connect("127.0.0.1", 8080, timeout=float("inf")))


def test_connect_unix_validates_path():
    with pytest.raises(TypeError):
        asyncio.run(connect_unix(123))  # type: ignore[arg-type]


def test_connect_unix_validates_limit():
    with pytest.raises(TypeError):
        asyncio.run(connect_unix("/tmp/sock", limit="big"))  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        asyncio.run(connect_unix("/tmp/sock", limit=0))


def test_connect_unix_validates_timeout():
    with pytest.raises(TypeError):
        asyncio.run(connect_unix("/tmp/sock", timeout="slow"))  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        asyncio.run(connect_unix("/tmp/sock", timeout=-1))


def test_read_exactly_validates_reader():
    with pytest.raises(TypeError):
        asyncio.run(read_exactly("not a reader", 5))  # type: ignore[arg-type]


def test_read_exactly_validates_n():
    async def _go() -> None:
        reader = asyncio.StreamReader()
        with pytest.raises(TypeError):
            await read_exactly(reader, "five")  # type: ignore[arg-type]
        with pytest.raises(ValueError):
            await read_exactly(reader, -1)

    asyncio.run(_go())


def test_read_exactly_reads_correct_amount():
    async def _go() -> bytes:
        reader = asyncio.StreamReader()
        reader.feed_data(b"hello world")
        reader.feed_eof()
        return await read_exactly(reader, 5)

    assert asyncio.run(_go()) == b"hello"


def test_read_exactly_raises_on_incomplete():
    async def _go() -> None:
        reader = asyncio.StreamReader()
        reader.feed_data(b"hi")
        reader.feed_eof()
        await read_exactly(reader, 5)

    with pytest.raises(asyncio.IncompleteReadError):
        asyncio.run(_go())


def test_read_line_validates_reader():
    with pytest.raises(TypeError):
        asyncio.run(read_line("not a reader"))  # type: ignore[arg-type]


def test_read_line_validates_limit():
    async def _go() -> None:
        reader = asyncio.StreamReader()
        with pytest.raises(TypeError):
            await read_line(reader, limit="big")  # type: ignore[arg-type]
        with pytest.raises(ValueError):
            await read_line(reader, limit=0)

    asyncio.run(_go())


def test_read_line_reads_line():
    async def _go() -> bytes:
        reader = asyncio.StreamReader()
        reader.feed_data(b"hello\nworld")
        reader.feed_eof()
        return await read_line(reader)

    assert asyncio.run(_go()) == b"hello\n"


def test_read_line_returns_empty_on_eof():
    async def _go() -> bytes:
        reader = asyncio.StreamReader()
        reader.feed_eof()
        return await read_line(reader)

    assert asyncio.run(_go()) == b""


def test_read_until_validates_reader():
    with pytest.raises(TypeError):
        asyncio.run(read_until("not a reader", b"|"))  # type: ignore[arg-type]


def test_read_until_validates_separator():
    async def _go() -> None:
        reader = asyncio.StreamReader()
        with pytest.raises(TypeError):
            await read_until(reader, "|")  # type: ignore[arg-type]
        with pytest.raises(ValueError):
            await read_until(reader, b"")

    asyncio.run(_go())


def test_read_until_validates_limit():
    async def _go() -> None:
        reader = asyncio.StreamReader()
        with pytest.raises(TypeError):
            await read_until(reader, b"|", limit="big")  # type: ignore[arg-type]
        with pytest.raises(ValueError):
            await read_until(reader, b"|", limit=0)

    asyncio.run(_go())


def test_read_until_reads_until_separator():
    async def _go() -> bytes:
        reader = asyncio.StreamReader()
        reader.feed_data(b"hello|world")
        reader.feed_eof()
        return await read_until(reader, b"|")

    assert asyncio.run(_go()) == b"hello|"


def test_read_until_raises_on_eof_without_separator():
    async def _go() -> None:
        reader = asyncio.StreamReader()
        reader.feed_data(b"hello")
        reader.feed_eof()
        with pytest.raises(asyncio.IncompleteReadError):
            await read_until(reader, b"|")

    asyncio.run(_go())


def test_write_and_drain_validates_writer():
    with pytest.raises(TypeError):
        asyncio.run(write_and_drain("not a writer", b"data"))  # type: ignore[arg-type]


def test_write_and_drain_validates_data():
    writer = asyncio.StreamWriter.__new__(asyncio.StreamWriter)
    with pytest.raises(TypeError):
        asyncio.run(write_and_drain(writer, "not bytes"))  # type: ignore[arg-type]


def test_open_connection_validates_host():
    with pytest.raises(TypeError):
        open_connection(123, 8080)  # type: ignore[arg-type]


def test_open_connection_validates_port():
    with pytest.raises(TypeError):
        open_connection("127.0.0.1", "8080")  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        open_connection("127.0.0.1", 0)
    with pytest.raises(ValueError):
        open_connection("127.0.0.1", 65536)


def test_open_connection_validates_limit():
    with pytest.raises(TypeError):
        open_connection("127.0.0.1", 8080, limit="big")  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        open_connection("127.0.0.1", 8080, limit=0)


def test_open_unix_connection_validates_path():
    with pytest.raises(TypeError):
        open_unix_connection(123)  # type: ignore[arg-type]


def test_open_unix_connection_validates_limit():
    with pytest.raises(TypeError):
        open_unix_connection("/tmp/sock", limit="big")  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        open_unix_connection("/tmp/sock", limit=0)


def test_start_server_validates_callback():
    with pytest.raises(TypeError):
        start_server("not callable", "127.0.0.1", 8080)  # type: ignore[arg-type]


def test_start_server_validates_host():
    with pytest.raises(TypeError):
        start_server(lambda r, w: None, 123, 8080)  # type: ignore[arg-type]


def test_start_server_validates_port():
    with pytest.raises(TypeError):
        start_server(lambda r, w: None, "127.0.0.1", "8080")  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        start_server(lambda r, w: None, "127.0.0.1", -1)
    with pytest.raises(ValueError):
        start_server(lambda r, w: None, "127.0.0.1", 65536)


def test_start_server_validates_limit():
    with pytest.raises(TypeError):
        start_server(lambda r, w: None, "127.0.0.1", 8080, limit="big")  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        start_server(lambda r, w: None, "127.0.0.1", 8080, limit=0)


def test_start_unix_server_validates_callback():
    with pytest.raises(TypeError):
        start_unix_server("not callable", "/tmp/sock")  # type: ignore[arg-type]


def test_start_unix_server_validates_path():
    with pytest.raises(TypeError):
        start_unix_server(lambda r, w: None, 123)  # type: ignore[arg-type]


def test_start_unix_server_validates_limit():
    with pytest.raises(TypeError):
        start_unix_server(lambda r, w: None, "/tmp/sock", limit="big")  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        start_unix_server(lambda r, w: None, "/tmp/sock", limit=0)


def test_integration_echo_server():
    """Integration test with a real echo server."""

    async def _run_test() -> list[bytes]:
        results = []

        async def handle_client(reader: StreamReader, writer: StreamWriter) -> None:
            data = await reader.read(100)
            writer.write(data)
            await writer.drain()
            writer.close()
            await writer.wait_closed()

        server_task = start_server(handle_client, "127.0.0.1", 0)
        server = await server_task
        port = server.sockets[0].getsockname()[1]

        reader, writer = await connect("127.0.0.1", port)
        await write_and_drain(writer, b"hello")
        response = await read_exactly(reader, 5)
        results.append(response)
        writer.close()
        await writer.wait_closed()

        server.close()
        await server.wait_closed()

        return results

    results = asyncio.run(_run_test())
    assert results == [b"hello"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
