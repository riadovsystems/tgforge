"""``bot.deep_link(...)`` without the one ``get_me()``: the payload check and the link (DEC-090, DEC-110)."""

from __future__ import annotations

import re
from typing import Final

from tgforge._checks import is_instance

__all__ = ["DEEP_LINK_PAYLOAD", "check_deep_link_payload", "deep_link"]


DEEP_LINK_PAYLOAD: Final = re.compile(r"[A-Za-z0-9_-]{1,64}")
"""A deep-link payload as Telegram takes it: 1-64 characters of ``A-Z``, ``a-z``, ``0-9``, ``_`` and ``-``."""


def check_deep_link_payload(payload: str | None) -> None:
    """``payload`` is ``None`` or a valid deep-link payload; checked before any request (DEC-110)."""
    if payload is None:
        return
    if not is_instance(payload, str):
        raise TypeError(f"payload must be a str or None, not {type(payload).__name__}")
    if not DEEP_LINK_PAYLOAD.fullmatch(payload):
        raise ValueError(
            f"payload {payload!r} is not a deep-link payload: 1-64 characters of A-Z, a-z, 0-9, _ and - "
            "(store longer data and pass its key, or encode it with base64.urlsafe_b64encode without '=')"
        )


def deep_link(username: str | None, payload: str | None, group: bool) -> str:
    """The ``t.me`` link of the bot ``username`` (DEC-110): ``?start=`` / ``?startgroup=`` with a payload, the bare
    link without one (``?startgroup`` with ``group=True``)."""
    if not username:
        raise RuntimeError("get_me() returned no username for this bot, so it has no t.me link")
    link = f"https://t.me/{username}"
    parameter = "startgroup" if group else "start"
    if payload is not None:
        return f"{link}?{parameter}={payload}"
    return f"{link}?{parameter}" if group else link
