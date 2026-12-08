"""Runtime checks of arguments, for callers without a type checker (DEC-124).

The annotations already say what each argument is, so pyright strict reports an ``isinstance`` on the annotated name
as unnecessary (``reportUnnecessaryIsInstance``). The checks are still needed: a wrong value from untyped code must
fail with a clear ``TypeError`` before any request. These helpers take ``object``, so the check stays and pyright
keeps the annotated type.
"""

from __future__ import annotations

import difflib
import re
from collections.abc import Iterable

__all__: list[str] = []

_CAMEL_HUMP = re.compile(r"(?<=[a-z0-9])(?=[A-Z])")


def closest(name: str, candidates: Iterable[str]) -> str | None:
    """The candidate ``name`` was most likely meant to be, for a "did you mean" hint, or ``None`` (DEC-127).

    A camelCase name whose snake_case form is a candidate gives that form (``sendMessage`` -> ``send_message``);
    otherwise the closest candidate by :func:`difflib.get_close_matches`.
    """
    known = sorted(set(candidates))
    snake = _CAMEL_HUMP.sub("_", name).lower()
    if snake != name and snake in known:
        return snake
    matches = difflib.get_close_matches(name, known, n=1)
    return matches[0] if matches else None


def is_instance(value: object, kind: type | tuple[type, ...]) -> bool:
    """``isinstance(value, kind)`` for an argument whose annotation already says ``kind``."""
    return isinstance(value, kind)


def is_int(value: object) -> bool:
    """An ``int`` that is not a ``bool`` (``True`` is not a count)."""
    return isinstance(value, int) and not isinstance(value, bool)


def is_number(value: object) -> bool:
    """An ``int`` or a ``float`` that is not a ``bool``."""
    return isinstance(value, int | float) and not isinstance(value, bool)
