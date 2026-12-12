"""Future feature utilities wrapping the standard library :mod:`__future__` module.

The :mod:`__future__` module records every optional future behaviour of the
language: each feature, such as ``annotations``, is an object carrying the
release that first recognised it, the release in which it becomes mandatory,
and the compiler flag that switches it on.  A program normally opts in with a
``from __future__ import annotations`` statement at the top of its own source
file, but tooling that inspects or compiles other source needs the same
information without importing the feature objects themselves.

This wrapper validates every argument before the standard library is reached,
so a caller gets a clear ``TypeError`` or ``ValueError`` instead of an opaque
failure from the C layer.  It returns each feature as a :class:`FutureFeature`
named tuple with stable field names, looks features up case-insensitively, and
adds helpers the standard library does not offer: combining several features
into one compiler flag, and decoding a code object's flags back into the
feature names that are switched on.

The helpers are read-only: they never change how the calling module itself is
compiled.
"""

from __future__ import annotations
import __future__ as _future

import sys as _sys
from typing import Any, Iterable, List, NamedTuple, Optional


class FutureFeature(NamedTuple):
    """A single ``__future__`` feature.

    Attributes:
        name: The canonical feature name, such as ``"annotations"``.
        compiler_flag: The compiler flag that enables the feature.
        optional_release: The release that first recognised the feature, as a
            five-tuple of the same form as ``sys.version_info``.
        mandatory_release: The release in which the feature becomes mandatory,
            or ``None`` when no such release is scheduled.
    """

    name: str
    compiler_flag: int
    optional_release: tuple[int, int, int, str, int]
    mandatory_release: Optional[tuple[int, int, int, str, int]]


def _release(raw: Any) -> Optional[tuple[int, int, int, str, int]]:
    """Convert a standard library release tuple, keeping ``None`` as ``None``."""
    if raw is None:
        return None
    return (int(raw[0]), int(raw[1]), int(raw[2]), str(raw[3]), int(raw[4]))


def _record(name: str) -> FutureFeature:
    """Return the :class:`FutureFeature` record for the canonical *name*."""
    feature = getattr(_future, name)
    return FutureFeature(
        name=name,
        compiler_flag=int(feature.compiler_flag),
        optional_release=_release(feature.getOptionalRelease()) or (0, 0, 0, "", 0),
        mandatory_release=_release(feature.getMandatoryRelease()),
    )


#: The canonical feature names known to the standard library module.
_FEATURES: dict[str, FutureFeature] = {name: _record(name) for name in _future.all_feature_names}

#: Lookup from a lower-cased feature name to its canonical spelling.
_BY_LOWER: dict[str, str] = {name.lower(): name for name in _FEATURES}

#: The code-object flag for nested scopes. Re-exported from :mod:`__future__`.
CO_NESTED: int = int(getattr(_future, "CO_NESTED"))

#: The code-object flag allowing generators. Re-exported from :mod:`__future__`.
CO_GENERATOR_ALLOWED: int = int(getattr(_future, "CO_GENERATOR_ALLOWED"))

#: The code-object flag for the ``absolute_import`` feature.
CO_FUTURE_ABSOLUTE_IMPORT: int = int(getattr(_future, "CO_FUTURE_ABSOLUTE_IMPORT"))

#: The code-object flag for the ``annotations`` feature.
CO_FUTURE_ANNOTATIONS: int = int(getattr(_future, "CO_FUTURE_ANNOTATIONS"))

#: The code-object flag for the ``barry_as_FLUFL`` feature.
CO_FUTURE_BARRY_AS_BDFL: int = int(getattr(_future, "CO_FUTURE_BARRY_AS_BDFL"))

#: The code-object flag for the ``division`` feature.
CO_FUTURE_DIVISION: int = int(getattr(_future, "CO_FUTURE_DIVISION"))

#: The code-object flag for the ``generator_stop`` feature.
CO_FUTURE_GENERATOR_STOP: int = int(getattr(_future, "CO_FUTURE_GENERATOR_STOP"))

#: The code-object flag for the ``print_function`` feature.
CO_FUTURE_PRINT_FUNCTION: int = int(getattr(_future, "CO_FUTURE_PRINT_FUNCTION"))

#: The code-object flag for the ``unicode_literals`` feature.
CO_FUTURE_UNICODE_LITERALS: int = int(getattr(_future, "CO_FUTURE_UNICODE_LITERALS"))

#: The code-object flag for the ``with_statement`` feature.
CO_FUTURE_WITH_STATEMENT: int = int(getattr(_future, "CO_FUTURE_WITH_STATEMENT"))

__all__: list[str] = [
    "CO_FUTURE_ABSOLUTE_IMPORT",
    "CO_FUTURE_ANNOTATIONS",
    "CO_FUTURE_BARRY_AS_BDFL",
    "CO_FUTURE_DIVISION",
    "CO_FUTURE_GENERATOR_STOP",
    "CO_FUTURE_PRINT_FUNCTION",
    "CO_FUTURE_UNICODE_LITERALS",
    "CO_FUTURE_WITH_STATEMENT",
    "CO_GENERATOR_ALLOWED",
    "CO_NESTED",
    "FutureFeature",
    "all_features",
    "compiler_flag",
    "compiler_flags",
    "enabled_features",
    "feature_names",
    "get_feature",
    "has_feature",
    "is_mandatory",
    "mandatory_release",
    "optional_release",
]


def _canonical_name(name: str) -> str:
    """Return the canonical spelling of the feature called *name*.

    Args:
        name: The feature name, matched case-insensitively and ignoring
            surrounding whitespace.

    Returns:
        The canonical feature name.

    Raises:
        TypeError: If *name* is not a str.
        ValueError: If *name* is empty or names no known feature.
    """
    if not isinstance(name, str):
        raise TypeError(f"name must be a str, got {type(name).__name__}")
    key = name.strip().lower()
    if not key:
        raise ValueError("name must not be empty")
    canonical = _BY_LOWER.get(key)
    if canonical is None:
        available = ", ".join(feature_names())
        raise ValueError(f"unknown future feature {name!r}; available features are: {available}")
    return canonical


def feature_names() -> List[str]:
    """Return the canonical names of every ``__future__`` feature.

    Returns:
        The feature names, sorted alphabetically.

    Examples:
        >>> "annotations" in feature_names()
        True
        >>> feature_names() == sorted(feature_names())
        True
    """
    return sorted(_FEATURES)


def get_feature(name: str) -> FutureFeature:
    """Return the feature called *name*.

    Args:
        name: The feature name, such as ``"annotations"``.  The name is matched
            case-insensitively and may carry surrounding whitespace.

    Returns:
        The :class:`FutureFeature` record for the feature.

    Raises:
        TypeError: If *name* is not a str.
        ValueError: If *name* is empty or names no known feature.

    Examples:
        >>> get_feature("annotations").name
        'annotations'
        >>> get_feature("Annotations").compiler_flag == compiler_flag("annotations")
        True
    """
    return _FEATURES[_canonical_name(name)]


def all_features() -> List[FutureFeature]:
    """Return every ``__future__`` feature.

    Returns:
        The :class:`FutureFeature` records, ordered by feature name.

    Examples:
        >>> len(all_features()) == len(feature_names())
        True
        >>> all(isinstance(feature, FutureFeature) for feature in all_features())
        True
    """
    return [_FEATURES[name] for name in feature_names()]


def has_feature(name: str) -> bool:
    """Return ``True`` when a feature called *name* exists.

    Unlike :func:`get_feature`, an empty or unknown name is not an error; it
    simply returns ``False``.

    Args:
        name: The feature name to look up, matched case-insensitively.

    Returns:
        ``True`` when the feature exists, ``False`` otherwise.

    Raises:
        TypeError: If *name* is not a str.

    Examples:
        >>> has_feature("annotations")
        True
        >>> has_feature("not_a_feature")
        False
    """
    if not isinstance(name, str):
        raise TypeError(f"name must be a str, got {type(name).__name__}")
    return name.strip().lower() in _BY_LOWER


def compiler_flag(name: str) -> int:
    """Return the compiler flag that enables the feature called *name*.

    Args:
        name: The feature name, such as ``"annotations"``.

    Returns:
        The compiler flag for the feature.

    Raises:
        TypeError: If *name* is not a str.
        ValueError: If *name* is empty or names no known feature.

    Examples:
        >>> compiler_flag("annotations") > 0
        True
        >>> compiler_flag("annotations") == CO_FUTURE_ANNOTATIONS
        True
    """
    return get_feature(name).compiler_flag


def compiler_flags(names: Iterable[str]) -> int:
    """Return one compiler flag combining every feature in *names*.

    Args:
        names: The feature names to combine.  An empty iterable combines to
            ``0``, and a single name must be wrapped in a list or tuple.

    Returns:
        The bitwise OR of the compiler flags of all the named features.

    Raises:
        TypeError: If *names* is a str or bytes object, is not iterable, or
            holds a non-str entry.
        ValueError: If an entry is empty or names no known feature.

    Examples:
        >>> compiler_flags([])
        0
        >>> compiler_flags(["annotations"]) == compiler_flag("annotations")
        True
        >>> compiler_flags(["annotations", "division"]) == (
        ...     compiler_flag("annotations") | compiler_flag("division")
        ... )
        True
    """
    if isinstance(names, (str, bytes)):
        raise TypeError(
            "names must be an iterable of feature names, not a single str; "
            "wrap the name in a list or tuple"
        )
    try:
        iterator = iter(names)
    except TypeError:
        raise TypeError(
            f"names must be an iterable of feature names, got {type(names).__name__}"
        ) from None
    flags = 0
    for name in iterator:
        flags |= compiler_flag(name)
    return flags


def enabled_features(flags: int) -> List[str]:
    """Return the features switched on in the code-object *flags*.

    A feature counts as enabled when every bit of its compiler flag is set in
    *flags*.  Features whose compiler flag is ``0`` are never reported, because
    no flag word can switch them on.

    Args:
        flags: A code object's ``co_flags`` value, or a flag built with
            :func:`compiler_flags`.

    Returns:
        The names of the enabled features, sorted alphabetically.

    Raises:
        TypeError: If *flags* is not an int.
        ValueError: If *flags* is negative.

    Examples:
        >>> enabled_features(0)
        []
        >>> enabled_features(compiler_flags(["annotations"]))
        ['annotations']
    """
    if isinstance(flags, bool) or not isinstance(flags, int):
        raise TypeError(f"flags must be an int, got {type(flags).__name__}")
    if flags < 0:
        raise ValueError(f"flags must not be negative, got {flags}")
    return [
        feature.name
        for feature in all_features()
        if feature.compiler_flag != 0 and (flags & feature.compiler_flag) == feature.compiler_flag
    ]


def optional_release(name: str) -> tuple[int, int, int, str, int]:
    """Return the release that first recognised the feature called *name*.

    Args:
        name: The feature name, such as ``"annotations"``.

    Returns:
        A five-tuple of the same form as ``sys.version_info``.

    Raises:
        TypeError: If *name* is not a str.
        ValueError: If *name* is empty or names no known feature.

    Examples:
        >>> optional_release("annotations")[:3]
        (3, 7, 0)
    """
    return get_feature(name).optional_release


def mandatory_release(name: str) -> Optional[tuple[int, int, int, str, int]]:
    """Return the release in which the feature called *name* becomes mandatory.

    Args:
        name: The feature name, such as ``"annotations"``.

    Returns:
        A five-tuple of the same form as ``sys.version_info``, or ``None`` when
        no such release is scheduled.

    Raises:
        TypeError: If *name* is not a str.
        ValueError: If *name* is empty or names no known feature.

    Examples:
        >>> mandatory_release("annotations") is None
        True
    """
    return get_feature(name).mandatory_release


def is_mandatory(name: str) -> bool:
    """Return ``True`` when the feature called *name* is mandatory now.

    A feature is mandatory in the running interpreter when its mandatory
    release exists and is not newer than the running version.

    Args:
        name: The feature name, such as ``"annotations"``.

    Returns:
        ``True`` when the feature has become mandatory.

    Raises:
        TypeError: If *name* is not a str.
        ValueError: If *name* is empty or names no known feature.

    Examples:
        >>> is_mandatory("nested_scopes")
        True
        >>> is_mandatory("annotations")
        False
    """
    release = mandatory_release(name)
    if release is None:
        return False
    return release[:3] <= tuple(_sys.version_info[:3])
