"""The check of what a call of the user's function made by ``Bot`` returned (DEC-052): never an awaitable.

The filters, the handlers and the other functions of the user are called by the dispatch chain
(``tgforge._async.dispatch``) through ``tgforge._io``'s ``filter_result`` / ``function_result``, which use this on
``Bot``.
"""

from __future__ import annotations

import inspect
from typing import Any

__all__ = ["sync_result"]


def sync_result(result: Any, what: str) -> Any:
    """``result`` of a call made by ``Bot``; an awaitable (a lambda returning a coroutine) is a ``TypeError``."""
    if inspect.isawaitable(result):
        close = getattr(result, "close", None)
        if callable(close):
            close()  # no "coroutine was never awaited" warning on top of the error
        raise TypeError(f"{what} returned an awaitable, but Bot never awaits; use plain def functions or AsyncBot")
    return result
