"""The token never leaks into ``httpx`` / ``httpcore`` logs or chained ``httpx`` errors (DEC-032), for both bots."""

from __future__ import annotations

import logging
import traceback
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import httpx
import pytest
from conftest import TOKEN, Flavor, Handler

from tgforge._generated.errors import ChatNotFound
from tgforge.transport import _HTTP_LOGGERS, _LOG_FILTER, NetworkError, TimedOut, _redact_registered, protect_token

RESPONSES = Path(__file__).parent / "fixtures" / "responses"
SECRET = TOKEN.split(":")[1]


def recorded(name: str, status: int = 200) -> Handler:
    body = (RESPONSES / name).read_bytes()
    return lambda request: httpx.Response(status, content=body, headers={"Content-Type": "application/json"})


def timeout(request: httpx.Request) -> httpx.Response:
    raise httpx.ReadTimeout(f"timed out reading {request.url}", request=request)


def refused(request: httpx.Request) -> httpx.Response:
    raise httpx.ConnectError(f"cannot connect to {request.url}", request=request)


def text_of(exc: BaseException) -> str:
    """Everything a traceback prints, plus the URLs of the requests attached to chained ``httpx`` errors."""
    text = "".join(traceback.format_exception(exc))
    current: BaseException | None = exc
    while current is not None:
        if isinstance(current, httpx.HTTPError):
            text += str(current.request.url)
        current = current.__cause__ or current.__context__
    return text


def assert_clean(text: str) -> None:
    assert TOKEN not in text
    assert SECRET not in text


@pytest.fixture
def http_logs(caplog: pytest.LogCaptureFixture) -> Iterator[pytest.LogCaptureFixture]:
    """Captures every ``httpx`` / ``httpcore`` record at DEBUG."""
    for name in _HTTP_LOGGERS:
        caplog.set_level(logging.DEBUG, logger=name)
    yield caplog


def logged(caplog: pytest.LogCaptureFixture) -> str:
    """The captured records as the user would see them: formatted messages and tracebacks."""
    formatter = logging.Formatter("%(name)s %(levelname)s %(message)s")
    return "\n".join(formatter.format(record) for record in caplog.records)


def test_success_is_logged_by_httpx_without_the_token(flavor: Flavor, http_logs: pytest.LogCaptureFixture) -> None:
    flavor.run(recorded("get_me.json"), lambda bot: bot.get_me())
    requests = [r for r in http_logs.records if r.name == "httpx" and r.getMessage().startswith("HTTP Request:")]
    assert len(requests) == 1
    assert requests[0].getMessage() == 'HTTP Request: POST https://api.telegram.org/bot<token>/getMe "HTTP/1.1 200 OK"'
    assert_clean(logged(http_logs))


@pytest.mark.parametrize(
    ("handler", "expected"),
    [(recorded("error_chat_not_found.json", 400), ChatNotFound), (timeout, TimedOut), (refused, NetworkError)],
    ids=["error answer", "timeout", "network error"],
)
def test_failures_leak_the_token_nowhere(
    flavor: Flavor, http_logs: pytest.LogCaptureFixture, handler: Handler, expected: type[Exception]
) -> None:
    with pytest.raises(expected) as info:
        flavor.run(handler, lambda bot: bot.get_me())
    assert_clean(text_of(info.value))
    assert_clean(logged(http_logs))


def test_chained_httpx_error_keeps_a_redacted_request(flavor: Flavor) -> None:
    with pytest.raises(TimedOut) as info:
        flavor.run(timeout, lambda bot: bot.send_message(chat_id=1, text="hi"))
    cause = info.value.__cause__
    assert isinstance(cause, httpx.ReadTimeout)
    assert cause.request.method == "POST"
    assert str(cause.request.url) == "https://api.telegram.org/bot%3Ctoken%3E/sendMessage"
    assert cause.request.headers["content-type"] == "application/json"
    assert str(cause) == "timed out reading https://api.telegram.org/bot<token>/sendMessage"


def test_user_client_logs_and_hook_errors_are_redacted(flavor: Flavor, http_logs: pytest.LogCaptureFixture) -> None:
    """A user ``client=`` is covered too: its ``httpx`` logs, and errors its event hooks raise (DEC-032)."""

    def check(response: httpx.Response) -> None:
        response.raise_for_status()

    async def async_check(response: httpx.Response) -> None:
        response.raise_for_status()

    hook = async_check if flavor.is_async else check
    client = flavor.client(recorded("error_chat_not_found.json", 400), event_hooks={"response": [hook]})
    try:
        with pytest.raises(httpx.HTTPStatusError) as info:
            flavor.run(None, lambda bot: bot.get_me(), client=client)
    finally:
        flavor.close_client(client)
    exc = info.value
    assert str(exc.request.url) == "https://api.telegram.org/bot%3Ctoken%3E/getMe"
    assert exc.response.request is exc.request
    assert_clean(text_of(exc))
    assert_clean(logged(http_logs))
    assert "HTTP Request: POST https://api.telegram.org/bot<token>/getMe" in logged(http_logs)


@pytest.mark.parametrize("name", _HTTP_LOGGERS)
def test_every_http_logger_is_filtered(flavor: Flavor, http_logs: pytest.LogCaptureFixture, name: str) -> None:
    """``httpcore`` logs only from real connections; its loggers are checked with records of their own."""
    flavor.close(flavor.make())
    url = httpx.URL(f"https://api.telegram.org/bot{TOKEN}/getMe")
    try:
        raise httpx.ConnectError(f"cannot connect to {url}", request=httpx.Request("POST", url))
    except httpx.ConnectError:
        logging.getLogger(name).debug("send_request_headers.started url=%s", url, exc_info=True)
    (record,) = [r for r in http_logs.records if r.name == name]
    assert record.getMessage() == "send_request_headers.started url=https://api.telegram.org/bot<token>/getMe"
    assert_clean(logged(http_logs))


def test_filter_leaves_other_records_alone(http_logs: pytest.LogCaptureFixture) -> None:
    protect_token(TOKEN)
    logging.getLogger("httpx").debug("load_ssl_context verify=%r", True)
    (record,) = http_logs.records
    assert record.msg == "load_ssl_context verify=%r"
    assert record.args == (True,)


def test_logging_config_is_not_changed(flavor: Flavor) -> None:
    def state() -> list[Any]:
        loggers = [logging.getLogger(), *(logging.getLogger(name) for name in (*_HTTP_LOGGERS, "tgforge"))]
        return [(lg.level, list(lg.handlers), lg.propagate, lg.disabled) for lg in loggers]

    before = state()
    flavor.run(recorded("get_me.json"), lambda bot: bot.get_me())
    assert state() == before
    for name in _HTTP_LOGGERS:
        assert logging.getLogger(name).filters.count(_LOG_FILTER) == 1
    assert _LOG_FILTER not in logging.getLogger().filters


def test_filter_comes_back_after_reconfiguration(flavor: Flavor, http_logs: pytest.LogCaptureFixture) -> None:
    """Removed after the bot was created (e.g. by reconfiguring logging), the filter is added again by the next call."""

    def remove_filters_then_get_me(bot: Any) -> Any:
        for name in _HTTP_LOGGERS:
            logging.getLogger(name).removeFilter(_LOG_FILTER)
        return bot.get_me()

    flavor.run(recorded("get_me.json"), remove_filters_then_get_me)
    assert any(r.name == "httpx" for r in http_logs.records)
    assert_clean(logged(http_logs))


def test_hpack_bytes_records_are_redacted(http_logs: pytest.LogCaptureFixture) -> None:
    """HTTP/2 (``h2`` → ``hpack``) logs header bytes, ``:path`` included, at DEBUG."""
    protect_token(TOKEN)
    path = f"/bot{TOKEN}/getMe".encode()
    logging.getLogger("hpack.hpack").debug("Adding %s to the header table", (b":path", path))
    logging.getLogger("hpack.table").debug("Evicting %s: %s", b":path", path)
    assert [r.getMessage() for r in http_logs.records] == [
        "Adding (b':path', b'/bot<token>/getMe') to the header table",
        "Evicting b':path': b'/bot<token>/getMe'",
    ]


def test_many_registered_tokens_are_each_redacted(http_logs: pytest.LogCaptureFixture) -> None:
    tokens = [f"{900000 + i}:many-tokens-{i}_x" for i in range(1000)]
    for token in tokens:
        protect_token(token)
    protect_token(TOKEN)
    logger = logging.getLogger("httpx")
    for token in (*tokens[::97], tokens[-1], TOKEN):
        logger.info("POST https://api.telegram.org/bot%s/getMe and %s", token, token.replace(":", "%3A"))
    messages = [r.getMessage() for r in http_logs.records]
    assert len(messages) == 13
    assert set(messages) == {"POST https://api.telegram.org/bot<token>/getMe and <token>"}


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        (f"/bot{TOKEN}/getMe", "/bot<token>/getMe"),
        (f"/bot{TOKEN.replace(':', '%3A')}/x {TOKEN.replace(':', '%3a')}", "/bot<token>/x <token>"),
        (f"7{TOKEN}", "7<token>"),
        (f"{TOKEN}tail", "<token>tail"),
        (f"12:{TOKEN} 5:{TOKEN}", "12:<token> 5:<token>"),
        ("123456789:other-secret 1:2", "123456789:other-secret 1:2"),
    ],
)
def test_registered_tokens_are_found_anywhere(text: str, expected: str) -> None:
    protect_token(TOKEN)
    assert _redact_registered(text) == expected


def test_tokens_of_another_shape_are_redacted_too() -> None:
    protect_token("local-test-token")
    assert (
        _redact_registered("POST http://localhost/botlocal-test-token/getMe")
        == "POST http://localhost/bot<token>/getMe"
    )
