"""Failures that are not Bot API error answers: no answer at all, or an answer that is not a Bot API envelope (DEC-023).

``TelegramError`` (DEC-020) is raised only for ``{"ok": false, "error_code": …}`` answers. Everything else a request
can end with raises a :class:`TransportError`: :class:`NetworkError` when no answer arrived (connection refused, reset,
DNS, proxy, …), :class:`TimedOut` when a timeout expired, :class:`BadResponse` when an answer arrived but is not a Bot
API envelope (an HTML page from a proxy, an empty body, a ``502`` without JSON). The ``httpx`` error, if any, is
chained as ``__cause__``. The bot token never appears in these messages (:func:`redact_token`). Nothing is retried
automatically.
"""

from __future__ import annotations

import functools
from typing import Any, ClassVar, Final
from urllib.parse import quote

__all__ = ["BadResponse", "NetworkError", "TimedOut", "TransportError"]

REDACTED: Final = "<token>"
"""What replaces the bot token in exception messages."""

_BODY_EXCERPT: Final = 200
"""How many characters of a non-envelope body :class:`BadResponse` keeps."""


class TransportError(Exception):
    """A request ended without a Bot API answer: a network failure, a timeout or an answer that is not an envelope.

    Not a ``TelegramError``: those are error answers of the Bot API itself. ``method`` is the Bot API method that was
    called. The ``httpx`` error, if any, is ``__cause__``.
    """

    hint: ClassVar[str] = "Check the network, the proxy and base_url; repeating the request later may succeed."
    """What to do about this error; the exception message ends with it."""

    method: str
    """The Bot API method of the request (``sendMessage``)."""
    detail: str
    """What happened, without the hint."""

    def __init__(self, method: str, detail: str) -> None:
        self.method = method
        self.detail = detail
        super().__init__(f"{method}: {detail}. {self.hint}")

    def __reduce__(self) -> tuple[type[TransportError], tuple[str, str]]:
        return type(self), (self.method, self.detail)


class NetworkError(TransportError):
    """No answer arrived: the connection failed, was reset or was refused, or the proxy failed.

    The request may or may not have reached Telegram, so repeating it can send a message twice.
    """

    hint: ClassVar[str] = "Check the network, the proxy and base_url; the request may or may not have reached Telegram."


class TimedOut(NetworkError):
    """A timeout of the HTTP client expired (connect, read, write or pool).

    As with any :class:`NetworkError`, the request may or may not have reached Telegram.
    """

    hint: ClassVar[str] = (
        "Telegram or the network is slow: retry later or give the bot a client with longer timeouts; "
        "the request may or may not have reached Telegram."
    )


class BadResponse(TransportError):
    """An answer arrived but is not a Bot API envelope (HTML from a proxy, an empty body, a 502 without JSON)."""

    hint: ClassVar[str] = (
        "Something between the bot and the Bot API answered instead of it: check base_url and the proxy, "
        "or retry later if Telegram is down."
    )

    status_code: int
    """HTTP status of the answer."""
    body: str
    """The start of the answer body (at most 200 characters, token redacted)."""

    def __init__(self, method: str, detail: str, *, status_code: int, body: str) -> None:
        self.status_code = status_code
        self.body = body
        super().__init__(method, detail)

    def __reduce__(self) -> tuple[Any, tuple[str, str]]:
        return functools.partial(type(self), status_code=self.status_code, body=self.body), (self.method, self.detail)

    @classmethod
    def for_answer(cls, method: str, status_code: int, text: str, reason: str) -> BadResponse:
        """A ``BadResponse`` for an HTTP answer whose body ``text`` (token already redacted) is not an envelope."""
        excerpt = text[:_BODY_EXCERPT] + ("…" if len(text) > _BODY_EXCERPT else "")
        shown = repr(excerpt) if text else "an empty body"
        return cls(
            method,
            f"HTTP {status_code} with {shown} is not a Bot API answer ({reason})",
            status_code=status_code,
            body=excerpt,
        )


def redact_token(text: str, token: str) -> str:
    """``text`` with ``token`` (as is and URL-quoted) replaced by ``<token>``."""
    if not token:
        return text
    for form in {token, quote(token, safe=""), quote(token)}:
        text = text.replace(form, REDACTED)
    return text


def redact_exception(exc: BaseException, token: str) -> None:
    """Remove ``token`` from the arguments and notes of ``exc`` and of every exception chained to it, in place."""
    pending: list[BaseException] = [exc]
    seen: set[int] = set()
    while pending:
        current = pending.pop()
        if id(current) in seen:
            continue
        seen.add(id(current))
        current.args = tuple(redact_token(a, token) if isinstance(a, str) else a for a in current.args)
        notes = getattr(current, "__notes__", None)
        if isinstance(notes, list):
            current.__notes__ = [redact_token(n, token) if isinstance(n, str) else n for n in notes]
        pending.extend(linked for linked in (current.__cause__, current.__context__) if linked is not None)
