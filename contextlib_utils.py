"""Contextlib utility functions wrapping stdlib contextlib."""

from __future__ import annotations

import contextlib
import os
from typing import Any, Iterator

__all__: list[str] = [
    "suppress",
    "nullcontext",
    "closing",
    "redirect_stdout",
    "redirect_stderr",
    "chdir",
    "ExitStack",
    "AsyncExitStack",
    "ContextDecorator",
    "AbstractContextManager",
    "AbstractAsyncContextManager",
    "contextmanager",
    "asynccontextmanager",
    "aclosing",
]


def suppress(*exceptions: type[BaseException]) -> contextlib.suppress:
    return contextlib.suppress(*exceptions)


def nullcontext(enter_result: Any = None) -> contextlib.nullcontext:
    return contextlib.nullcontext(enter_result)


def closing(thing: Any) -> contextlib.closing:
    return contextlib.closing(thing)


def redirect_stdout(new_target: Any) -> contextlib.redirect_stdout:
    return contextlib.redirect_stdout(new_target)


def redirect_stderr(new_target: Any) -> contextlib.redirect_stderr:
    return contextlib.redirect_stderr(new_target)


@contextlib.contextmanager
def chdir(path: Any) -> Iterator[None]:
    """Temporarily change the current working directory.

    Args:
        path: The directory to change into for the duration of the
            context. Accepts a string or any :class:`os.PathLike`
            object.

    Yields:
        None. The previous working directory is restored on exit,
        even if an exception is raised within the context.

    Raises:
        TypeError: If ``path`` is not a string or :class:`os.PathLike`.
    """
    if not isinstance(path, (str, os.PathLike)):
        raise TypeError("path must be a string or os.PathLike")
    previous = os.getcwd()
    os.chdir(os.fspath(path))
    try:
        yield
    finally:
        os.chdir(previous)


def contextmanager(func: Any) -> Any:
    if not callable(func):
        raise TypeError("func must be callable")
    return contextlib.contextmanager(func)


def asynccontextmanager(func: Any) -> Any:
    return contextlib.asynccontextmanager(func)


def aclosing(thing: Any) -> contextlib.aclosing:
    return contextlib.aclosing(thing)


class ExitStack(contextlib.ExitStack):
    pass


class AsyncExitStack(contextlib.AsyncExitStack):
    """Asynchronous context manager stack.

    Wraps :class:`contextlib.AsyncExitStack` (Python 3.7+). Enter multiple
    asynchronous context managers and ensure they are all exited, even if
    an exception occurs.

    Example:
        >>> import asyncio
        >>> async def demo():
        ...     stack = AsyncExitStack()
        ...     # Use with async context managers
        ...     await stack.__aenter__()
        ...     await stack.aclose()
        ...     return "ok"
        >>> asyncio.run(demo())
        'ok'
    """
    pass


class ContextDecorator(contextlib.ContextDecorator):
    pass


class AbstractContextManager(contextlib.AbstractContextManager):
    """The abstract base class for context managers.

    Wraps :class:`contextlib.AbstractContextManager`, the base class for the
    context manager protocol defining ``__enter__`` and ``__exit__``.
    Subclasses implement the context manager protocol by overriding these
    methods.

    Example:
        >>> import contextlib
        >>> issubclass(AbstractContextManager, contextlib.AbstractContextManager)
        True
    """
    pass


class AbstractAsyncContextManager(contextlib.AbstractAsyncContextManager):
    """The abstract base class for asynchronous context managers.

    Wraps :class:`contextlib.AbstractAsyncContextManager`, the base class for
    the asynchronous context manager protocol defining ``__aenter__`` and
    ``__aexit__``. Subclasses implement the async context manager protocol by
    overriding these methods.

    Example:
        >>> import contextlib
        >>> issubclass(AbstractAsyncContextManager, contextlib.AbstractAsyncContextManager)
        True
    """
    pass
