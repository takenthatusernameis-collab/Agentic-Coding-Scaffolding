"""Utilities wrapping the standard library ``gc`` module."""

import gc

__all__ = [
    "collect",
    "disable",
    "enable",
    "freeze",
    "get_callbacks",
    "get_count",
    "get_debug",
    "get_freeze_count",
    "get_garbage",
    "get_objects",
    "get_referents",
    "get_referrers",
    "get_stats",
    "get_threshold",
    "is_tracked",
    "is_finalized",
    "isenabled",
    "set_debug",
    "set_threshold",
    "unfreeze",
]


def enable() -> None:
    gc.enable()


def disable() -> None:
    gc.disable()


def isenabled() -> bool:
    return gc.isenabled()


def collect(*, generation: int = 2) -> int:
    return gc.collect(generation)


def get_count() -> tuple:
    return gc.get_count()


def get_objects() -> list:
    return gc.get_objects()


def get_referents(*objs: object) -> list:
    return gc.get_referents(*objs)


def get_referrers(*objs: object) -> list:
    return gc.get_referrers(*objs)


def get_stats() -> list:
    return gc.get_stats()


def set_debug(flags: int) -> None:
    gc.set_debug(flags)


def get_debug() -> int:
    return gc.get_debug()


def set_threshold(
    threshold0: int,
    threshold1: int | None = None,
    threshold2: int | None = None,
) -> None:
    """Set the garbage-collection thresholds, mirroring :func:`gc.set_threshold`.

    ``threshold1`` and ``threshold2`` default to ``None`` rather than ``0`` so
    that an omitted argument leaves the corresponding threshold unchanged (as
    the standard library does) while an explicit ``0`` still disables that
    generation's automatic collection.
    """
    if threshold1 is None and threshold2 is None:
        gc.set_threshold(threshold0)
    elif threshold1 is None:
        raise TypeError("threshold1 must be provided when threshold2 is given")
    elif threshold2 is None:
        gc.set_threshold(threshold0, threshold1)
    else:
        gc.set_threshold(threshold0, threshold1, threshold2)


def get_threshold() -> tuple:
    return gc.get_threshold()


def is_tracked(obj: object) -> bool:
    """Return True if *obj* is tracked by the garbage collector.

    The garbage collector only tracks containers (lists, dicts, instances,
    ...) that can contain or reference other objects; simple atomic objects
    such as integers and strings are never tracked.

    Args:
        obj: The object to inspect.

    Returns:
        True when the object is tracked by the GC, False otherwise.

    Examples:
        >>> is_tracked([1, 2, 3])
        True
        >>> is_tracked(42)
        False
        >>> is_tracked("hello")
        False
    """
    return gc.is_tracked(obj)


def is_finalized(obj: object) -> bool:
    """Return True if *obj* has already been finalized by the GC.

    An object is finalized when its ``__del__`` (if any) has been called
    during a collection pass and the object is no longer reachable.

    Args:
        obj: The object to inspect.

    Returns:
        True when the object has been finalized, False otherwise.

    Examples:
        >>> is_finalized(42)
        False
    """
    return gc.is_finalized(obj)


def freeze() -> None:
    """Freeze all objects currently tracked by the GC.

    Frozen objects are moved to a permanent generation that is not collected,
    which is useful for reducing GC overhead in long-running processes.
    """
    gc.freeze()


def unfreeze() -> None:
    """Unfreeze objects frozen by :func:`freeze`."""
    gc.unfreeze()


def get_freeze_count() -> int:
    """Return the number of objects frozen by :func:`freeze`."""
    return gc.get_freeze_count()


def get_garbage() -> list:
    """Return the list of unreachable objects the GC could not collect."""
    return gc.garbage


def get_callbacks() -> list:
    """Return the list of garbage-collection callbacks."""
    return gc.callbacks
