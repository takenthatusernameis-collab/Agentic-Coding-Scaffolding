"""Tests for contextlib_utils."""

import asyncio
import contextlib
import io
import os
import tempfile
import unittest

from contextlib_utils import (
    AbstractAsyncContextManager,
    AbstractContextManager,
    AsyncContextDecorator,
    AsyncExitStack,
    ContextDecorator,
    ExitStack,
    aclosing,
    asynccontextmanager,
    chdir,
    closing,
    contextmanager,
    nullcontext,
    redirect_stderr,
    redirect_stdout,
    suppress,
)


class TestContextlibUtils(unittest.TestCase):
    def test_suppress(self):
        with suppress(ValueError):
            raise ValueError("boom")

    def test_nullcontext(self):
        with nullcontext(42) as v:
            self.assertEqual(v, 42)

    def test_closing(self):
        buf = io.StringIO()
        with closing(buf):
            buf.write("hi")
        self.assertTrue(buf.closed)

    def test_redirect_stdout(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            print("hello")
        self.assertEqual(buf.getvalue().strip(), "hello")

    def test_redirect_stderr(self):
        buf = io.StringIO()
        with redirect_stderr(buf):
            print("err", file=__import__("sys").stderr)
        self.assertEqual(buf.getvalue().strip(), "err")

    def test_chdir(self):
        here = os.getcwd()
        with tempfile.TemporaryDirectory() as tmp:
            with chdir(tmp):
                self.assertEqual(os.getcwd(), tmp)
        self.assertEqual(os.getcwd(), here)

    def test_chdir_type_error(self):
        with self.assertRaises(TypeError):
            with chdir(123):
                pass

    def test_exitstack(self):
        with ExitStack() as stack:
            buf = io.StringIO()
            stack.callback(buf.close)
        self.assertTrue(buf.closed)

    def test_asyncexitstack(self):
        async def main():
            stack = AsyncExitStack()
            await stack.__aenter__()
            await stack.aclose()

        asyncio.run(main())

    def test_contextdecorator(self):
        class MyDecorator(ContextDecorator):
            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return False

        @MyDecorator()
        def func():
            return 42

        self.assertEqual(func(), 42)

    def test_contextdecorator_as_context_manager(self):
        class MyDecorator(ContextDecorator):
            def __enter__(self):
                return "entered"

            def __exit__(self, *exc):
                return False

        with MyDecorator() as value:
            self.assertEqual(value, "entered")

    def test_abstract_context_manager(self):
        self.assertTrue(issubclass(AbstractContextManager, contextlib.AbstractContextManager))

    def test_abstract_async_context_manager(self):
        self.assertTrue(
            issubclass(AbstractAsyncContextManager, contextlib.AbstractAsyncContextManager)
        )


    def test_aclosing(self):
        async def main():
            async with aclosing(self._agen()) as agen:
                values = [x async for x in agen]
            self.assertEqual(values, [1, 2])

        asyncio.run(main())

    def test_asynccontextdecorator_as_decorator(self):
        class MyDecorator(AsyncContextDecorator):
            async def __aenter__(self):
                return self

            async def __aexit__(self, *exc):
                return False

        @MyDecorator()
        async def func():
            return 42

        self.assertEqual(asyncio.run(func()), 42)

    async def _agen(self):
        for i in (1, 2):
            yield i

    def test_asynccontextmanager_type_error(self):
        with self.assertRaises(TypeError):
            asynccontextmanager(123)

    def test_asynccontextmanager(self):
        @asynccontextmanager
        async def ctx():
            yield 7

        async def main():
            async with ctx() as v:
                self.assertEqual(v, 7)

        asyncio.run(main())


    def test_contextmanager(self):
        @contextmanager
        def ctx():
            yield 5

        with ctx() as v:
            self.assertEqual(v, 5)

    def test_contextmanager_type_error(self):
        with self.assertRaises(TypeError):
            contextmanager(42)


if __name__ == "__main__":
    unittest.main()
