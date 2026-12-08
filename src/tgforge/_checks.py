"""Runtime checks of arguments, for callers without a type checker (DEC-124).

The annotations already say what each argument is, so pyright strict reports an ``isinstance`` on the annotated name
as unnecessary (``reportUnnecessaryIsInstance``). The checks are still needed: a wrong value from untyped code must
fail with a clear ``TypeError`` before any request. These helpers take ``object``, so the check stays and pyright
keeps the annotated type.
"""

from __future__ import annotations

__all__: list[str] = []


def is_instance(value: object, kind: type | tuple[type, ...]) -> bool:
    """``isinstance(value, kind)`` for an argument whose annotation already says ``kind``."""
    return isinstance(value, kind)


def is_int(value: object) -> bool:
    """An ``int`` that is not a ``bool`` (``True`` is not a count)."""
    return isinstance(value, int) and not isinstance(value, bool)


def is_number(value: object) -> bool:
    """An ``int`` or a ``float`` that is not a ``bool``."""
    return isinstance(value, int | float) and not isinstance(value, bool)
