"""Filter evaluation where it is synchronous (``Bot``, DEC-052, DEC-053) and the check of what a ``Bot`` call returned.

``AsyncBot`` evaluates its filters in :mod:`tgforge.dispatcher`, since a ``func=`` there may return an awaitable and a
``state=`` check waits for the state lock (DEC-078).
"""

from __future__ import annotations

import inspect
from collections.abc import Callable, Sequence
from typing import Any

from tgforge.filters import Check

__all__ = ["sync_passes", "sync_result"]


def sync_result(result: Any, what: str) -> Any:
    """``result`` of a call made by ``Bot``; an awaitable (a lambda returning a coroutine) is a ``TypeError``."""
    if inspect.isawaitable(result):
        close = getattr(result, "close", None)
        if callable(close):
            close()  # no "coroutine was never awaited" warning on top of the error
        raise TypeError(f"{what} returned an awaitable, but Bot never awaits; use plain def functions or AsyncBot")
    return result


def sync_passes(checks: tuple[Check, ...], parts: Sequence[Any], session: Callable[[], Any]) -> bool:
    """All ``checks`` pass for every one of ``parts`` (the payload, or the parts of an album, DEC-089) on ``Bot``:
    tried in order up to the first that fails; a ``state=`` check gets the update's session from ``session()``, made
    on its first use (DEC-077)."""
    return all(
        sync_result(check.test(session()), check.name)
        if check.takes_state
        else all(sync_result(check.test(part), check.name) for part in parts)
        for check in checks
    )
