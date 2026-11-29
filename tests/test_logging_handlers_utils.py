"""Tests for logging_handlers_utils."""

import logging
import os
import queue
import tempfile
import unittest
from logging.handlers import (
    BaseRotatingHandler,
    BufferingHandler,
    DatagramHandler,
    HTTPHandler,
    MemoryHandler,
    QueueHandler,
    QueueListener,
    RotatingFileHandler,
    SMTPHandler,
    SocketHandler,
    SysLogHandler,
    TimedRotatingFileHandler,
    WatchedFileHandler,
)

from logging_handlers_utils import (
    make_memory_handler,
    make_queue_handler,
    make_rotating_file_handler,
    make_timed_rotating_handler,
    make_watched_file_handler,
    set_handler_level,
)


class TestReexports(unittest.TestCase):
    def test_reexports_are_the_stdlib_objects(self) -> None:
        import logging.handlers as stdlib_handlers

        self.assertIs(BaseRotatingHandler, stdlib_handlers.BaseRotatingHandler)
        self.assertIs(BufferingHandler, stdlib_handlers.BufferingHandler)
        self.assertIs(DatagramHandler, stdlib_handlers.DatagramHandler)
        self.assertIs(HTTPHandler, stdlib_handlers.HTTPHandler)
        self.assertIs(MemoryHandler, stdlib_handlers.MemoryHandler)
        self.assertIs(QueueHandler, stdlib_handlers.QueueHandler)
        self.assertIs(QueueListener, stdlib_handlers.QueueListener)
        self.assertIs(RotatingFileHandler, stdlib_handlers.RotatingFileHandler)
        self.assertIs(SMTPHandler, stdlib_handlers.SMTPHandler)
        self.assertIs(SocketHandler, stdlib_handlers.SocketHandler)
        self.assertIs(SysLogHandler, stdlib_handlers.SysLogHandler)
        self.assertIs(TimedRotatingFileHandler, stdlib_handlers.TimedRotatingFileHandler)
        self.assertIs(WatchedFileHandler, stdlib_handlers.WatchedFileHandler)


class TestMakeRotatingFileHandler(unittest.TestCase):
    def test_builds_configured_handler(self) -> None:
        path = os.path.join(tempfile.mkdtemp(), "rot.log")
        handler = make_rotating_file_handler(path, max_bytes=2048, backup_count=5)
        try:
            self.assertIsInstance(handler, RotatingFileHandler)
            self.assertEqual(handler.maxBytes, 2048)
            self.assertEqual(handler.backupCount, 5)
        finally:
            handler.close()

    def test_rejects_non_string_filename(self) -> None:
        with self.assertRaises(TypeError):
            make_rotating_file_handler(123)  # type: ignore[arg-type]

    def test_rejects_bool_max_bytes(self) -> None:
        path = os.path.join(tempfile.mkdtemp(), "rot.log")
        with self.assertRaises(TypeError):
            make_rotating_file_handler(path, max_bytes=True)  # type: ignore[arg-type]

    def test_rejects_negative_max_bytes(self) -> None:
        path = os.path.join(tempfile.mkdtemp(), "rot.log")
        with self.assertRaises(ValueError):
            make_rotating_file_handler(path, max_bytes=-1)

    def test_rejects_negative_backup_count(self) -> None:
        path = os.path.join(tempfile.mkdtemp(), "rot.log")
        with self.assertRaises(ValueError):
            make_rotating_file_handler(path, backup_count=-2)

    def test_rejects_non_bool_delay(self) -> None:
        path = os.path.join(tempfile.mkdtemp(), "rot.log")
        with self.assertRaises(TypeError):
            make_rotating_file_handler(path, delay=1)  # type: ignore[arg-type]


class TestMakeTimedRotatingHandler(unittest.TestCase):
    def test_builds_configured_handler(self) -> None:
        path = os.path.join(tempfile.mkdtemp(), "timed.log")
        handler = make_timed_rotating_handler(path, when="D", interval=2, backup_count=4)
        try:
            self.assertIsInstance(handler, TimedRotatingFileHandler)
            self.assertEqual(handler.when, "D")
            self.assertEqual(handler.interval, 2 * 24 * 60 * 60)
            self.assertEqual(handler.backupCount, 4)
        finally:
            handler.close()

    def test_rejects_unknown_when(self) -> None:
        path = os.path.join(tempfile.mkdtemp(), "timed.log")
        with self.assertRaises(ValueError):
            make_timed_rotating_handler(path, when="fortnight")

    def test_rejects_non_string_when(self) -> None:
        path = os.path.join(tempfile.mkdtemp(), "timed.log")
        with self.assertRaises(TypeError):
            make_timed_rotating_handler(path, when=1)  # type: ignore[arg-type]

    def test_rejects_negative_interval(self) -> None:
        path = os.path.join(tempfile.mkdtemp(), "timed.log")
        with self.assertRaises(ValueError):
            make_timed_rotating_handler(path, interval=-1)

    def test_rejects_bool_backup_count(self) -> None:
        path = os.path.join(tempfile.mkdtemp(), "timed.log")
        with self.assertRaises(TypeError):
            make_timed_rotating_handler(path, backup_count=False)  # type: ignore[arg-type]


class TestMakeWatchedFileHandler(unittest.TestCase):
    def test_builds_handler(self) -> None:
        path = os.path.join(tempfile.mkdtemp(), "watched.log")
        handler = make_watched_file_handler(path)
        try:
            self.assertIsInstance(handler, WatchedFileHandler)
        finally:
            handler.close()

    def test_rejects_non_string_filename(self) -> None:
        with self.assertRaises(TypeError):
            make_watched_file_handler(None)  # type: ignore[arg-type]

    def test_rejects_non_bool_delay(self) -> None:
        path = os.path.join(tempfile.mkdtemp(), "watched.log")
        with self.assertRaises(TypeError):
            make_watched_file_handler(path, delay="yes")  # type: ignore[arg-type]


class TestMakeMemoryHandler(unittest.TestCase):
    def test_builds_handler_with_capacity(self) -> None:
        handler = make_memory_handler(10)
        self.assertIsInstance(handler, MemoryHandler)
        self.assertEqual(handler.capacity, 10)

    def test_accepts_target_handler(self) -> None:
        target = make_memory_handler(1)
        handler = make_memory_handler(5, target=target)
        self.assertIs(handler.target, target)

    def test_rejects_zero_capacity(self) -> None:
        with self.assertRaises(ValueError):
            make_memory_handler(0)

    def test_rejects_bool_capacity(self) -> None:
        with self.assertRaises(TypeError):
            make_memory_handler(True)  # type: ignore[arg-type]

    def test_rejects_non_int_flush_level(self) -> None:
        with self.assertRaises(TypeError):
            make_memory_handler(5, flush_level="ERROR")  # type: ignore[arg-type]

    def test_rejects_non_handler_target(self) -> None:
        with self.assertRaises(TypeError):
            make_memory_handler(5, target=object())  # type: ignore[arg-type]


class TestMakeQueueHandler(unittest.TestCase):
    def test_builds_handler_for_queue(self) -> None:
        handler = make_queue_handler(queue.Queue())
        self.assertIsInstance(handler, QueueHandler)

    def test_rejects_object_without_put_nowait(self) -> None:
        with self.assertRaises(TypeError):
            make_queue_handler(object())

    def test_rejects_non_callable_put_nowait(self) -> None:
        class Fake:
            put_nowait = 1

        with self.assertRaises(TypeError):
            make_queue_handler(Fake())


class TestSetHandlerLevel(unittest.TestCase):
    def test_sets_level_and_returns_handler(self) -> None:
        handler = make_memory_handler(10)
        returned = set_handler_level(handler, logging.WARNING)
        self.assertIs(returned, handler)
        self.assertEqual(handler.level, logging.WARNING)

    def test_rejects_non_handler(self) -> None:
        with self.assertRaises(TypeError):
            set_handler_level(object(), logging.INFO)  # type: ignore[arg-type]

    def test_rejects_non_int_level(self) -> None:
        handler = make_memory_handler(10)
        with self.assertRaises(TypeError):
            set_handler_level(handler, "INFO")  # type: ignore[arg-type]

    def test_rejects_bool_level(self) -> None:
        handler = make_memory_handler(10)
        with self.assertRaises(TypeError):
            set_handler_level(handler, True)  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()
