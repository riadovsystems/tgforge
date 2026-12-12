"""The retry decisions of a call, as pure functions: the answer (or the failure) and the attempt in; the result, the
seconds to wait before sending again, or the error raised out (DEC-045, DEC-085, DEC-092, DEC-165). The waiting itself
is the bot's.

Only a request that never left the bot is sent again after a failure (:func:`connect_delay`); of the answers only
``TooManyRequests`` is, after exactly its ``retry_after`` (:func:`flood_delay`); an ``UndecodableResult`` (done on
Telegram's side) and every other error are raised at once.
"""

from __future__ import annotations

from typing import Any, Final, NamedTuple

import httpx

from tgforge._core.answers import parse
from tgforge._core.log import bot_logger
from tgforge._generated.errors import TooManyRequests
from tgforge.transport import redact_token

__all__ = [
    "MAX_CONNECT_DELAY",
    "NOT_FLOOD_RETRIED",
    "UNSENT_ERRORS",
    "Result",
    "RetryAfter",
    "RetryPolicy",
    "broadcast_delay",
    "connect_delay",
    "decide",
    "flood_delay",
]


MAX_CONNECT_DELAY: Final = 30.0
"""The longest pause before a retry of a request that never left the bot."""

UNSENT_ERRORS: Final = (httpx.ConnectError, httpx.ConnectTimeout, httpx.PoolTimeout)
"""``httpx`` errors raised before the request was sent: the only ones that are retried (DEC-045)."""

NOT_FLOOD_RETRIED: Final = frozenset({"getUpdates"})
"""Methods whose ``TooManyRequests`` is raised at once: polling retries ``getUpdates`` itself (DEC-062, DEC-085)."""


class RetryPolicy(NamedTuple):
    """The bot's retry options, checked by the bot (``connect_retries=``, ``connect_backoff=``, ``flood_retries=``,
    ``max_retry_after=``)."""

    connect_retries: int
    connect_backoff: float
    flood_retries: int
    max_retry_after: float


class Result(NamedTuple):
    """The decoded result of an answer: the call is done."""

    value: Any


class RetryAfter(NamedTuple):
    """Send the same request again after ``seconds``."""

    seconds: float


def connect_delay(policy: RetryPolicy, method: str, exc: httpx.RequestError, attempt: int, token: str) -> float | None:
    """The pause before sending again after ``exc`` ended attempt number ``attempt``, or ``None`` to raise ``exc``.

    Only a request that never left the bot is sent again (DEC-045): ``exc`` is an ``httpx.ConnectError``,
    ``httpx.ConnectTimeout`` or ``httpx.PoolTimeout``, and at most ``connect_retries`` times. The pause is
    ``connect_backoff`` seconds, doubled before each next retry, at most 30 seconds. Each retry is logged as a warning
    on ``tgforge.bot``, token redacted.
    """
    if not isinstance(exc, UNSENT_ERRORS) or attempt > policy.connect_retries:
        return None
    # The exponent is capped: 2 ** 1024 would overflow a float, and the delay is capped anyway.
    delay = min(policy.connect_backoff * 2.0 ** min(attempt - 1, 32), MAX_CONNECT_DELAY)
    bot_logger.warning(
        "%s: the request was not sent (%s: %s); retry %d of %d in %.1f s",
        method,
        type(exc).__name__,
        redact_token(str(exc), token) or "no details",
        attempt,
        policy.connect_retries,
        delay,
    )
    return delay


def flood_delay(
    policy: RetryPolicy, method: str, exc: TooManyRequests, retry: int, *, broadcasting: bool
) -> float | None:
    """The pause before sending again a request refused with ``exc``, as retry number ``retry``, or ``None`` to raise
    ``exc`` (DEC-085).

    The pause is exactly ``retry_after``. ``exc`` is raised instead on ``getUpdates`` (polling retries it), when the
    retries are used up (``flood_retries``, ``0`` = off), when the answer has no ``retry_after`` and when it is above
    ``max_retry_after``, and always inside this bot's ``broadcast()`` (``broadcasting``), which retries the chat itself
    (DEC-092: one retry layer). Each retry is logged as a warning on ``tgforge.bot``; the description is already
    token-redacted (:func:`~tgforge._core.answers.parse`).
    """
    retry_after = exc.retry_after
    if (
        method in NOT_FLOOD_RETRIED
        or broadcasting
        or retry > policy.flood_retries
        or retry_after is None
        or retry_after < 0
        or retry_after > policy.max_retry_after
    ):
        return None
    bot_logger.warning(
        "%s: flood control (%s); retry %d of %d in %d s",
        method,
        exc.description,
        retry,
        policy.flood_retries,
        retry_after,
    )
    return float(retry_after)


def broadcast_delay(policy: RetryPolicy, exc: TooManyRequests, retry: int) -> float | None:
    """The pause before ``broadcast()`` sends to the same chat again after ``exc``, as retry number ``retry``, or
    ``None`` when the chat goes to ``failed``: the full ``retry_after``, no ``max_retry_after`` cap, at most
    ``flood_retries`` times (DEC-092)."""
    retry_after = exc.retry_after
    if retry > policy.flood_retries or retry_after is None or retry_after < 0:
        return None
    bot_logger.warning(
        "broadcast: flood control (%s); retry %d of %d in %d s",
        exc.description,
        retry,
        policy.flood_retries,
        retry_after,
    )
    return float(retry_after)


def decide(
    policy: RetryPolicy,
    method: str,
    response: httpx.Response,
    return_type: Any,
    attempt: int,
    *,
    token: str,
    broadcasting: bool,
) -> Result | RetryAfter:
    """What to do with the answer ``response`` to attempt number ``attempt`` (``1`` for the first send) of a call of
    ``method``: :class:`Result` with the decoded result, :class:`RetryAfter` to send it again (a ``TooManyRequests``
    that :func:`flood_delay` waits out, as retry number ``attempt``), or the error raised: the ``TelegramError`` of an
    error answer, ``BadResponse``, ``UndecodableResult`` (never retried, DEC-165)."""
    try:
        return Result(parse(method, response, return_type, token))
    except TooManyRequests as exc:
        delay = flood_delay(policy, method, exc, attempt, broadcasting=broadcasting)
        if delay is None:
            raise
        return RetryAfter(delay)
