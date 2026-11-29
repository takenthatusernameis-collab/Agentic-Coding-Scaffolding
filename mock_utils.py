"""Utilities wrapping the standard library ``unittest.mock`` module.

``unittest.mock`` is the standard library's object-mocking library. This module
re-exports its public building blocks (``Mock``, ``MagicMock``, ``AsyncMock``,
``patch``, ``sentinel`` and friends) and adds a small set of validated helpers
that make the common test-setup idioms shorter and safer to call.
"""

from __future__ import annotations

from typing import Any
from unittest.mock import (
    ANY,
    DEFAULT,
    AsyncMock,
    MagicMock,
    Mock,
    NonCallableMock,
    PropertyMock,
    call,
    create_autospec,
    mock_open,
    patch,
    seal,
    sentinel,
)

__all__ = [
    "ANY",
    "DEFAULT",
    "AsyncMock",
    "MagicMock",
    "Mock",
    "NonCallableMock",
    "PropertyMock",
    "assert_called_once_with",
    "call",
    "call_count",
    "create_autospec",
    "is_mock",
    "make_mock",
    "mock_open",
    "patch",
    "reset_mocks",
    "seal",
    "sentinel",
]

#: Sentinel distinguishing "argument not supplied" from an explicit ``None``.
_UNSET: Any = object()


def is_mock(obj: object) -> bool:
    """Return ``True`` when *obj* is a :class:`unittest.mock.Mock` instance.

    Args:
        obj: Any object.

    Returns:
        bool: ``True`` for ``Mock``/``MagicMock``/``AsyncMock`` and other
        non-callable mocks, ``False`` otherwise.

    Examples:
        >>> is_mock(Mock())
        True
        >>> is_mock(MagicMock())
        True
        >>> is_mock(object())
        False
    """
    return isinstance(obj, NonCallableMock)


def _require_mock(mock: object, name: str = "mock") -> Any:
    if not isinstance(mock, NonCallableMock):
        raise TypeError(f"{name} must be a Mock instance")
    return mock


def make_mock(
    name: str | None = None,
    *,
    spec: object | None = None,
    return_value: Any = _UNSET,
    side_effect: Any = _UNSET,
) -> Mock:
    """Create a :class:`Mock` configured with the supplied options.

    Args:
        name: Optional name used in the mock's representation.
        spec: Optional object (or list of attribute names) the mock is specced
            against.
        return_value: When supplied, set as the mock's ``return_value``.
        side_effect: When supplied, set as the mock's ``side_effect``.

    Returns:
        Mock: A fresh, configured mock.

    Raises:
        TypeError: If *name* is neither a string nor ``None``.

    Examples:
        >>> m = make_mock(return_value=7)
        >>> m(1, 2, k=3)
        7
        >>> m.call_count
        1
        >>> configured = make_mock("greeter", side_effect=[1, 2])
        >>> configured()
        1
        >>> configured()
        2
    """
    if name is not None and not isinstance(name, str):
        raise TypeError("name must be a str or None")
    kwargs: dict[str, Any] = {}
    if spec is not None:
        kwargs["spec"] = spec
    mock = Mock(name=name, **kwargs)
    if return_value is not _UNSET:
        mock.return_value = return_value
    if side_effect is not _UNSET:
        mock.side_effect = side_effect
    return mock


def assert_called_once_with(mock: object, *args: Any, **kwargs: Any) -> None:
    """Assert that *mock* was called exactly once with the given arguments.

    Args:
        mock: The mock to inspect.
        *args: Positional arguments the mock is expected to have received.
        **kwargs: Keyword arguments the mock is expected to have received.

    Raises:
        TypeError: If *mock* is not a :class:`Mock` instance.
        AssertionError: If the mock was not called exactly once with *args* /
            *kwargs* (raised by :mod:`unittest.mock`).  # audit-ignore: AssertionError

    Examples:
        >>> m = make_mock()
        >>> _ = m(1, 2)
        >>> assert_called_once_with(m, 1, 2)
        >>> _ = m(3)
        >>> try:
        ...     assert_called_once_with(m, 1, 2)
        ... except AssertionError:
        ...     print("raised")
        raised
    """
    _require_mock(mock).assert_called_once_with(*args, **kwargs)


def call_count(mock: object) -> int:
    """Return how many times *mock* has been called.

    Args:
        mock: The mock to inspect.

    Returns:
        int: The number of recorded calls.

    Raises:
        TypeError: If *mock* is not a :class:`Mock` instance.

    Examples:
        >>> m = make_mock()
        >>> call_count(m)
        0
        >>> _ = m()
        >>> _ = m()
        >>> call_count(m)
        2
    """
    return int(_require_mock(mock).call_count)


def reset_mocks(*mocks: object) -> None:
    """Reset every supplied mock, clearing its recorded calls.

    Args:
        *mocks: The mocks to reset.

    Raises:
        TypeError: If any argument is not a :class:`Mock` instance.

    Examples:
        >>> m = make_mock()
        >>> n = make_mock()
        >>> _ = m()
        >>> _ = n()
        >>> reset_mocks(m, n)
        >>> call_count(m)
        0
        >>> call_count(n)
        0
    """
    for mock in mocks:
        _require_mock(mock).reset_mock()
