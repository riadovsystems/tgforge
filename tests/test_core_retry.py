"""The retry decisions of ``tgforge._core.retry`` as tables (DEC-045, DEC-085, DEC-092, DEC-162, DEC-165): the answer
or the failure and the attempt in; the result, the seconds to wait, or the error raised out. No clock, no sleep, no
transport: the answers are built in place."""

from __future__ import annotations

import json
from typing import Any

import httpx
import pytest
from conftest import TOKEN

from tgforge._core.retry import (
    Result,
    RetryAfter,
    RetryPolicy,
    broadcast_delay,
    connect_delay,
    decide,
    flood_delay,
)
from tgforge._generated.errors import BadRequest, ServerError, TooManyRequests
from tgforge._generated.types import ResponseParameters
from tgforge.transport import BadResponse, UndecodableResult

POLICY = RetryPolicy(connect_retries=3, connect_backoff=0.5, flood_retries=3, max_retry_after=60.0)


def answer(status: int, body: Any) -> httpx.Response:
    content = body if isinstance(body, bytes) else json.dumps(body).encode()
    return httpx.Response(status, content=content)


def flood(retry_after: int | None) -> httpx.Response:
    parameters = {} if retry_after is None else {"parameters": {"retry_after": retry_after}}
    return answer(429, {"ok": False, "error_code": 429, "description": "Too Many Requests", **parameters})


OK = answer(200, {"ok": True, "result": True})
REFUSED = answer(400, {"ok": False, "error_code": 400, "description": "Bad Request: chat not found"})
GATEWAY = answer(502, {"ok": False, "error_code": 502, "description": "Bad Gateway"})


@pytest.mark.parametrize(
    ("method", "response", "return_type", "attempt", "policy", "broadcasting", "expected"),
    [
        ("sendMessage", OK, bool, 1, POLICY, False, Result(True)),
        ("sendMessage", OK, bool, 4, POLICY, True, Result(True)),  # a result is a result whatever the attempt
        ("sendMessage", answer(200, {"ok": True, "result": {"a": 1}}), Any, 1, POLICY, False, Result({"a": 1})),
        ("sendMessage", flood(5), bool, 1, POLICY, False, RetryAfter(5.0)),
        ("sendMessage", flood(5), bool, 3, POLICY, False, RetryAfter(5.0)),
        ("sendMessage", flood(0), bool, 1, POLICY, False, RetryAfter(0.0)),
        ("sendMessage", flood(60), bool, 1, POLICY, False, RetryAfter(60.0)),  # max_retry_after itself is waited
        ("sendMessage", flood(5), bool, 4, POLICY, False, TooManyRequests),  # the retries are used up
        ("sendMessage", flood(5), bool, 1, POLICY._replace(flood_retries=0), False, TooManyRequests),  # off
        ("sendMessage", flood(61), bool, 1, POLICY, False, TooManyRequests),  # above max_retry_after
        ("sendMessage", flood(None), bool, 1, POLICY, False, TooManyRequests),  # no retry_after
        ("getUpdates", flood(5), bool, 1, POLICY, False, TooManyRequests),  # polling retries it itself
        ("sendMessage", flood(5), bool, 1, POLICY, True, TooManyRequests),  # broadcast() retries the chat itself
        ("sendMessage", REFUSED, bool, 1, POLICY, False, BadRequest),
        ("sendMessage", GATEWAY, bool, 1, POLICY, False, ServerError),  # never retried: Telegram may have done it
        ("sendMessage", answer(502, b"<html>Bad Gateway</html>"), bool, 1, POLICY, False, BadResponse),
        ("sendMessage", answer(200, {"ok": True}), bool, 1, POLICY, False, BadResponse),  # ok without a result
        ("sendMessage", answer(200, {"ok": True, "result": "x"}), int, 1, POLICY, False, UndecodableResult),
    ],
)
def test_decide(
    method: str,
    response: httpx.Response,
    return_type: Any,
    attempt: int,
    policy: RetryPolicy,
    broadcasting: bool,
    expected: Result | RetryAfter | type[Exception],
) -> None:
    if isinstance(expected, type):
        with pytest.raises(expected):
            decide(policy, method, response, return_type, attempt, token=TOKEN, broadcasting=broadcasting)
    else:
        assert decide(policy, method, response, return_type, attempt, token=TOKEN, broadcasting=broadcasting) == (
            expected
        )


def test_an_undecodable_result_is_raised_with_the_raw_result_and_never_retried() -> None:
    with pytest.raises(UndecodableResult) as raised:
        decide(POLICY, "sendMessage", answer(200, {"ok": True, "result": "x"}), int, 1, token=TOKEN, broadcasting=False)
    assert (raised.value.method, raised.value.raw) == ("sendMessage", "x")


def request() -> httpx.Request:
    return httpx.Request("POST", f"https://api.telegram.org/bot{TOKEN}/sendMessage")


@pytest.mark.parametrize(
    ("error", "attempt", "policy", "expected"),
    [
        (httpx.ConnectError, 1, POLICY, 0.5),
        (httpx.ConnectError, 2, POLICY, 1.0),
        (httpx.ConnectError, 3, POLICY, 2.0),
        (httpx.ConnectError, 4, POLICY, None),  # connect_retries used up
        (httpx.ConnectTimeout, 1, POLICY, 0.5),
        (httpx.PoolTimeout, 1, POLICY, 0.5),
        (httpx.ConnectError, 1, POLICY._replace(connect_retries=0), None),  # off
        (httpx.ConnectError, 3, POLICY._replace(connect_backoff=10.0), 30.0),  # 40 s capped at 30
        (httpx.ConnectError, 5000, POLICY._replace(connect_retries=10_000), 30.0),  # no float overflow
        (httpx.ConnectError, 1, POLICY._replace(connect_backoff=0.0), 0.0),
        (httpx.ReadTimeout, 1, POLICY, None),  # the request may have arrived
        (httpx.WriteTimeout, 1, POLICY, None),
        (httpx.RemoteProtocolError, 1, POLICY, None),
        (httpx.ReadError, 1, POLICY, None),
    ],
)
def test_connect_delay(
    error: type[httpx.RequestError], attempt: int, policy: RetryPolicy, expected: float | None
) -> None:
    assert connect_delay(policy, "sendMessage", error("failed", request=request()), attempt, TOKEN) == expected


def too_many(retry_after: int | None) -> TooManyRequests:
    parameters = None if retry_after is None else ResponseParameters(retry_after=retry_after)
    return TooManyRequests(429, "Too Many Requests", parameters)


@pytest.mark.parametrize(
    ("method", "retry_after", "retry", "broadcasting", "expected"),
    [
        ("sendMessage", 5, 1, False, 5.0),
        ("sendMessage", 5, 3, False, 5.0),
        ("sendMessage", 5, 4, False, None),
        ("sendMessage", -1, 1, False, None),
        ("sendMessage", 61, 1, False, None),
        ("sendMessage", None, 1, False, None),
        ("getUpdates", 5, 1, False, None),
        ("download", 5, 1, False, 5.0),  # a file download's 429 is waited out like a call's (DEC-136)
        ("sendMessage", 5, 1, True, None),
    ],
)
def test_flood_delay(
    method: str, retry_after: int | None, retry: int, broadcasting: bool, expected: float | None
) -> None:
    assert flood_delay(POLICY, method, too_many(retry_after), retry, broadcasting=broadcasting) == expected


@pytest.mark.parametrize(
    ("retry_after", "retry", "expected"),
    [
        (5, 1, 5.0),
        (600, 1, 600.0),  # no max_retry_after cap: a broadcast is a background job (DEC-092)
        (5, 3, 5.0),
        (5, 4, None),  # then the chat goes to failed
        (None, 1, None),
        (-1, 1, None),
    ],
)
def test_broadcast_delay(retry_after: int | None, retry: int, expected: float | None) -> None:
    assert broadcast_delay(POLICY, too_many(retry_after), retry) == expected
