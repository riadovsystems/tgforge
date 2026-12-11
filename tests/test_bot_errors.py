"""Error answers and transport failures of ``Bot`` and ``AsyncBot`` (``flavor``) over ``httpx.MockTransport``."""

from __future__ import annotations

import json
import pickle
import traceback
from pathlib import Path

import httpx
import msgspec
import pytest
from conftest import TOKEN, Flavor, Handler

from tgforge._generated.errors import (
    BadRequest,
    BotBlocked,
    ChatMigrated,
    ChatNotFound,
    Forbidden,
    ServerError,
    TelegramError,
    TooManyRequests,
    Unauthorized,
)
from tgforge._generated.types import ResponseParameters
from tgforge.errors import UndecodableResult
from tgforge.transport import BadResponse, NetworkError, TimedOut, TransportError, redact_exception, redact_token

RESPONSES = Path(__file__).parent / "fixtures" / "responses"
SECRET = TOKEN.split(":")[1]


def recorded(name: str, status: int, content_type: str = "application/json") -> Handler:
    body = (RESPONSES / name).read_bytes()
    return lambda request: httpx.Response(status, content=body, headers={"Content-Type": content_type})


def call_get_me(flavor: Flavor, handler: Handler) -> list[httpx.Request]:
    """Calls ``get_me`` through ``handler``; returns the requests the fake HTTP layer saw."""
    requests: list[httpx.Request] = []

    def transport(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return handler(request)

    flavor.run(transport, lambda bot: bot.get_me())
    return requests


def raised(flavor: Flavor, handler: Handler) -> BaseException:
    with pytest.raises(Exception) as info:
        call_get_me(flavor, handler)
    return info.value


def full_text(exc: BaseException) -> str:
    """Everything a traceback of ``exc`` prints, chained errors and notes included."""
    return "".join(traceback.format_exception(exc))


def assert_no_token(exc: BaseException) -> None:
    text = full_text(exc)
    assert TOKEN not in text
    assert SECRET not in text


@pytest.mark.parametrize(
    ("answer", "status", "expected", "base", "description"),
    [
        ("error_chat_not_found.json", 400, ChatNotFound, BadRequest, "Bad Request: chat not found"),
        ("error_bot_blocked.json", 403, BotBlocked, Forbidden, "Forbidden: bot was blocked by the user"),
        ("error_unauthorized.json", 401, Unauthorized, TelegramError, "Unauthorized"),
        ("error_bad_gateway.json", 502, ServerError, TelegramError, "Bad Gateway"),
    ],
)
def test_error_answer_raises_its_class(
    flavor: Flavor, answer: str, status: int, expected: type[TelegramError], base: type[TelegramError], description: str
) -> None:
    exc = raised(flavor, recorded(answer, status))
    assert type(exc) is expected
    assert isinstance(exc, base)
    assert exc.error_code == status
    assert exc.description == description
    assert exc.parameters is None
    assert exc.retry_after is None and exc.migrate_to_chat_id is None
    assert str(exc).startswith(f"{description} (error_code {status}). ")
    assert_no_token(exc)


def test_too_many_requests_carries_retry_after(flavor: Flavor) -> None:
    exc = raised(flavor, recorded("error_too_many_requests.json", 429))
    assert type(exc) is TooManyRequests
    assert exc.retry_after == 17
    assert exc.parameters == ResponseParameters(retry_after=17)
    assert_no_token(exc)


def test_chat_migrated_carries_migrate_to_chat_id(flavor: Flavor) -> None:
    exc = raised(flavor, recorded("error_chat_migrated.json", 400))
    assert type(exc) is ChatMigrated
    assert exc.migrate_to_chat_id == -1001987654321
    assert exc.parameters == ResponseParameters(migrate_to_chat_id=-1001987654321)


def test_error_answer_without_error_code_uses_the_http_status(flavor: Flavor) -> None:
    exc = raised(flavor, lambda request: httpx.Response(403, content=b'{"ok":false,"description":"Forbidden"}'))
    assert type(exc) is Forbidden
    assert exc.error_code == 403


def test_html_from_a_proxy_is_a_bad_response(flavor: Flavor) -> None:
    exc = raised(flavor, recorded("bad_gateway.html", 502, "text/html"))
    assert type(exc) is BadResponse
    assert not isinstance(exc, TelegramError)
    assert exc.method == "getMe"
    assert exc.status_code == 502
    assert exc.body.startswith("<html>\n<head><title>502 Bad Gateway</title>")
    assert str(exc).startswith("getMe: HTTP 502 with '<html>")
    assert str(exc).endswith(BadResponse.hint)
    assert exc.__cause__ is None
    assert_no_token(exc)


@pytest.mark.parametrize(
    ("status", "body", "reason"),
    [
        (200, b"", "an empty body"),
        (502, b"", "an empty body"),
        (200, b'{"error": "nope"}', "Object missing required field `ok`"),
        (200, b'{"ok": true}', "ok without a result"),
        (200, b"[1, 2]", "Expected `object`, got `array`"),
    ],
)
def test_answers_that_are_not_an_envelope(flavor: Flavor, status: int, body: bytes, reason: str) -> None:
    exc = raised(flavor, lambda request: httpx.Response(status, content=body))
    assert type(exc) is BadResponse
    assert exc.status_code == status
    assert reason in str(exc)


def test_long_body_is_cut(flavor: Flavor) -> None:
    exc = raised(flavor, lambda request: httpx.Response(502, content=b"x" * 1000))
    assert isinstance(exc, BadResponse)
    assert exc.body == "x" * 200 + "…"


def test_timeout_is_timed_out_and_chains_the_httpx_error(flavor: Flavor) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("timed out", request=request)

    exc = raised(flavor, handler)
    assert type(exc) is TimedOut
    assert isinstance(exc, NetworkError) and isinstance(exc, TransportError)
    assert not isinstance(exc, TelegramError)
    assert isinstance(exc.__cause__, httpx.ReadTimeout)
    assert str(exc) == f"getMe: ReadTimeout: timed out. {TimedOut.hint}"
    assert_no_token(exc)


def test_network_failure_is_a_network_error_without_the_token(flavor: Flavor) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        try:
            raise OSError(f"proxy refused {request.url}")
        except OSError as inner:
            error = httpx.ConnectError(f"cannot connect to {request.url}", request=request)
            error.add_note(f"while posting to {request.url}")
            raise error from inner

    exc = raised(flavor, handler)
    assert type(exc) is NetworkError
    assert isinstance(exc.__cause__, httpx.ConnectError)
    assert isinstance(exc.__cause__.__cause__, OSError)
    assert "cannot connect to https://api.telegram.org/bot<token>/getMe" in str(exc)
    assert "<token>" in full_text(exc.__cause__.__cause__)
    assert_no_token(exc)


def test_token_echoed_in_answers_is_redacted(flavor: Flavor) -> None:
    echo = f'{{"ok":false,"error_code":400,"description":"Bad Request: bot{TOKEN} is odd"}}'.encode()
    exc = raised(flavor, lambda request: httpx.Response(400, content=echo))
    assert type(exc) is BadRequest
    assert exc.description == "Bad Request: bot<token> is odd"
    assert_no_token(exc)

    html = f"<html>no route to /bot{TOKEN}/getMe</html>".encode()
    exc = raised(flavor, lambda request: httpx.Response(404, content=html))
    assert type(exc) is BadResponse
    assert exc.body == "<html>no route to /bot<token>/getMe</html>"
    assert_no_token(exc)


@pytest.mark.parametrize(
    "handler",
    [
        recorded("error_bad_gateway.json", 502),
        recorded("bad_gateway.html", 502, "text/html"),
    ],
)
def test_no_automatic_retry(flavor: Flavor, handler: Handler) -> None:
    """A 5xx may follow an executed call: never retried (DEC-085). A 429 is, ``tests/test_flood_retry.py``."""
    requests: list[httpx.Request] = []

    def counting(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return handler(request)

    with pytest.raises(Exception):  # noqa: B017, PT011 (any of the errors above)
        call_get_me(flavor, counting)
    assert len(requests) == 1


def test_no_automatic_retry_after_a_read_timeout(flavor: Flavor) -> None:
    """Only requests that never left the bot are retried (DEC-045, ``tests/test_retry.py``)."""
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        raise httpx.ReadTimeout("timed out", request=request)

    with pytest.raises(TimedOut):
        call_get_me(flavor, handler)
    assert len(requests) == 1


def test_transport_errors_are_picklable() -> None:
    for exc in (
        NetworkError("getMe", "ConnectError: refused"),
        TimedOut("getMe", "ReadTimeout: timed out"),
        BadResponse("getMe", "HTTP 502", status_code=502, body="<html>"),
    ):
        copy = pickle.loads(pickle.dumps(exc))  # noqa: S301 (our own bytes)
        assert type(copy) is type(exc)
        assert str(copy) == str(exc)
        assert vars(copy) == vars(exc)


def test_hierarchies_are_separate() -> None:
    assert not issubclass(TransportError, TelegramError)
    assert not issubclass(TelegramError, TransportError)
    assert issubclass(TimedOut, NetworkError)
    assert issubclass(BadResponse, TransportError)


def test_redact_helpers() -> None:
    assert redact_token(f"a {TOKEN} b", TOKEN) == "a <token> b"
    assert redact_token(f"/bot{TOKEN.replace(':', '%3A')}/x", TOKEN) == "/bot<token>/x"
    assert redact_token("nothing", "") == "nothing"
    inner = ValueError(TOKEN, 3)
    outer = RuntimeError(f"x{TOKEN}")
    outer.__context__ = inner
    inner.__context__ = outer  # a cycle must not loop forever
    redact_exception(outer, TOKEN)
    assert outer.args == ("x<token>",)
    assert inner.args == ("<token>", 3)


def test_redact_exception_reaches_groups_and_os_errors() -> None:
    """Sub-exceptions of an exception group, and the attributes ``str(OSError)`` reads (DEC-032)."""
    nested = ValueError(f"deep {TOKEN}")
    os_error = OSError(2, f"nf {TOKEN}", f"/x/{TOKEN}", None, f"/y/{TOKEN}")
    group = ExceptionGroup("grp", [RuntimeError(f"a {TOKEN}"), ExceptionGroup("inner", [nested, os_error])])
    redact_exception(group, TOKEN)
    assert TOKEN not in "".join(traceback.format_exception(group))
    assert group.exceptions[0].args == ("a <token>",)
    assert nested.args == ("deep <token>",)
    assert (os_error.strerror, os_error.filename, os_error.filename2) == ("nf <token>", "/x/<token>", "/y/<token>")
    assert TOKEN not in str(os_error)


# --- a result that cannot be decoded (DEC-165) ------------------------------------------------------------------------

FUTURE_MESSAGE = {
    "message_id": 7,
    "date": 1700000000,
    "chat": {"id": 42, "type": "private", "first_name": "Ann"},
    "forward_origin": {"type": "from_the_future", "date": 1700000000},
    "text": "hi",
}


def test_an_undecodable_result_raises_undecodable_result(flavor: Flavor) -> None:
    """``ok`` with a ``forward_origin`` type newer than this release: done on Telegram's side, so not retried."""
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json={"ok": True, "result": FUTURE_MESSAGE})

    with pytest.raises(UndecodableResult) as info:
        flavor.run_one(handler, lambda bot: bot.send_message(chat_id=42, text="hi"))
    error = info.value
    assert len(requests) == 1
    assert error.method == "sendMessage"
    assert error.raw == FUTURE_MESSAGE
    assert isinstance(error.__cause__, msgspec.ValidationError)
    assert error.reason in str(error)
    assert "do not repeat it" in str(error)
    assert json.dumps(FUTURE_MESSAGE) not in str(error)  # the message never carries the result
    assert not isinstance(error, (TelegramError, TransportError))
    assert_no_token(error)


def test_bot_call_returns_what_undecodable_result_carries(flavor: Flavor) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"ok": True, "result": FUTURE_MESSAGE})

    result = flavor.run_one(handler, lambda bot: bot.call("sendMessage", chat_id=42, text="hi"))
    assert result == FUTURE_MESSAGE


def test_an_undecodable_split_part_leaves_the_earlier_parts_sent(flavor: Flavor) -> None:
    sent: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        sent.append(json.loads(request.content)["text"])
        if len(sent) == 1:
            return httpx.Response(200, json={"ok": True, "result": {**FUTURE_MESSAGE, "forward_origin": None}})
        return httpx.Response(200, json={"ok": True, "result": FUTURE_MESSAGE})

    with pytest.raises(UndecodableResult):
        flavor.run_one(handler, lambda bot: bot.send_message(chat_id=42, text="a" * 5000, split=True))
    assert len(sent) == 2


def test_undecodable_result_pickles() -> None:
    error = UndecodableResult("sendMessage", FUTURE_MESSAGE, "Invalid value 'from_the_future'")
    copy = pickle.loads(pickle.dumps(error))  # noqa: S301 (our own bytes)
    assert (copy.method, copy.raw, copy.reason, str(copy)) == (error.method, error.raw, error.reason, str(error))
