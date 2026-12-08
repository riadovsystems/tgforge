"""Errors in dispatching (DEC-044, DEC-060) on both bots: ``@bot.on_error``, the default log-and-continue, a failing
error handler, ``BaseException`` passing through, and ``UndecodableUpdate`` from a recorded ``getUpdates`` batch.

Handlers, middleware and error handlers are made of the kind each bot takes; ``getUpdates`` is answered by
``httpx.MockTransport`` with recorded files. Every test that captures logs also checks that the token is not in them.
"""

from __future__ import annotations

import asyncio
import functools
import inspect
import io
import json
import logging
import pickle
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import httpx
import msgspec
import pytest
from conftest import TOKEN, Flavor, record_errors

from tgforge._generated.types import Update, dec_hook
from tgforge.bot import AsyncBot, Bot
from tgforge.errors import UndecodableUpdate
from tgforge.router import Router

FIXTURES = Path(__file__).parent / "fixtures"


def _sample(name: str) -> Update:
    return msgspec.json.decode((FIXTURES / "updates" / name).read_bytes(), type=Update, dec_hook=dec_hook)


MESSAGE = _sample("message_private.json")
CALLBACK = _sample("callback_query.json")


class Boom(Exception):
    pass


@pytest.fixture
def bot(flavor: Flavor) -> Iterator[Bot | AsyncBot]:
    made = flavor.make(auto_answer_callbacks=False)  # dispatch only: no automatic answers (DEC-087)
    yield made
    flavor.close(made)


@pytest.fixture
def logs(caplog: pytest.LogCaptureFixture) -> Iterator[pytest.LogCaptureFixture]:
    """Every record at ``DEBUG``; after the test, the token must not be in any of them (DEC-032)."""
    caplog.set_level(logging.DEBUG)
    yield caplog
    assert TOKEN not in caplog.text
    assert all(TOKEN not in record.getMessage() for record in caplog.records)


def run(bot: Bot | AsyncBot, method: str, *args: Any) -> Any:
    """Call a dispatcher method of the bot, awaited on ``AsyncBot``."""
    result = getattr(bot, method)(*args)
    return asyncio.run(result) if isinstance(bot, AsyncBot) else result


def dispatch(bot: Bot | AsyncBot, update: Update) -> bool:
    return run(bot, "_dispatch", update)  # type: ignore[no-any-return]


def make(is_async: bool, body: Callable[..., Any]) -> Callable[..., Any]:
    """A function of the given kind that runs ``body`` with its arguments (a ``call_next`` is called and awaited)."""
    if is_async:

        @functools.wraps(body)  # the signature and name of `body`, for the registration checks and messages
        async def async_function(*args: Any) -> None:
            result = body(*args)
            if asyncio.iscoroutine(result):
                await result

        return async_function

    @functools.wraps(body)
    def sync_function(*args: Any) -> None:
        body(*args)

    return sync_function


def handler(is_async: bool, calls: list[Any], label: str = "handler") -> Callable[[Any], Any]:
    return make(is_async, lambda payload: calls.append((label, payload)))


def raising(is_async: bool, error: BaseException, arity: int = 1) -> Callable[..., Any]:
    """A function of the given kind raising ``error``: a handler (``arity=1``), a middleware or error handler (2)."""
    if arity == 1:

        def fail(payload: Any) -> None:
            raise error

    else:

        def fail(first: Any, second: Any) -> None:  # type: ignore[misc]
            raise error

    return make(is_async, fail)


def error_records(caplog: pytest.LogCaptureFixture) -> list[logging.LogRecord]:
    return [r for r in caplog.records if r.name == "tgforge.dispatcher" and r.levelno >= logging.ERROR]


# --- a raising handler, with and without on_error ------------------------------------------------------------------


def test_without_on_error_the_error_is_logged_and_dispatching_continues(
    flavor: Flavor, bot: Bot | AsyncBot, logs: pytest.LogCaptureFixture
) -> None:
    calls: list[Any] = []
    bot.on_message()(raising(flavor.is_async, Boom("handler failed")))
    bot.on_callback_query()(handler(flavor.is_async, calls))
    assert dispatch(bot, MESSAGE) is False
    assert dispatch(bot, CALLBACK) is True  # the next update is dispatched as usual
    assert calls == [("handler", CALLBACK.callback_query)]
    (record,) = error_records(logs)
    assert record.levelno == logging.ERROR
    assert record.getMessage() == f"update {MESSAGE.update_id} raised Boom; dispatching continues"
    assert record.exc_info is not None
    assert isinstance(record.exc_info[1], Boom)
    assert "Traceback" in logs.text
    assert "handler failed" in logs.text


def test_on_error_receives_the_error_and_the_update(
    flavor: Flavor, bot: Bot | AsyncBot, logs: pytest.LogCaptureFixture
) -> None:
    errors = record_errors(bot)
    boom = Boom("handler failed")
    bot.on_message()(raising(flavor.is_async, boom))
    assert dispatch(bot, MESSAGE) is False
    assert errors == [(boom, MESSAGE)]
    assert error_records(logs) == []


def test_the_decorator_returns_the_error_handler(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    function = make(flavor.is_async, lambda error, update: None)
    assert bot.on_error(function) is function


def test_errors_from_filters_reach_on_error(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    """A ``func=`` filter that raises: no handler runs, later ones included (the API errors of ``commands=`` and
    ``admin_only=`` are covered in their own test files)."""
    errors = record_errors(bot)
    calls: list[Any] = []

    def broken(message: Any) -> bool:
        raise Boom("filter failed")

    bot.on_message(func=broken)(handler(flavor.is_async, calls, "filtered"))
    bot.on_message()(handler(flavor.is_async, calls, "fallback"))
    assert dispatch(bot, MESSAGE) is False
    assert [(type(error), update) for error, update in errors] == [(Boom, MESSAGE)]
    assert calls == []


def test_errors_from_middleware_reach_on_error(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    errors = record_errors(bot)
    calls: list[Any] = []
    bot.middleware(raising(flavor.is_async, Boom("middleware failed"), 2))
    bot.on_message()(handler(flavor.is_async, calls))
    assert dispatch(bot, MESSAGE) is False
    assert [(str(error), update) for error, update in errors] == [("middleware failed", MESSAGE)]
    assert calls == []


def test_a_middleware_sees_the_error_before_on_error(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    """``on_error`` gets what escapes the outermost middleware; a middleware around ``call_next`` sees it first."""
    order: list[str] = []
    if flavor.is_async:

        async def observer(update: Update, call_next: Any) -> None:
            try:
                await call_next()
            except Boom:
                order.append("middleware")
                raise

        async def on_error(error: Exception, update: Update | None) -> None:
            order.append("on_error")

    else:

        def observer(update: Update, call_next: Any) -> None:  # type: ignore[misc]
            try:
                call_next()
            except Boom:
                order.append("middleware")
                raise

        def on_error(error: Exception, update: Update | None) -> None:  # type: ignore[misc]
            order.append("on_error")

    bot.middleware(observer)
    bot.on_error(on_error)
    bot.on_message()(raising(flavor.is_async, Boom()))
    dispatch(bot, MESSAGE)
    assert order == ["middleware", "on_error"]


# --- a raising error handler, BaseException ----------------------------------------------------------------------


def test_a_raising_error_handler_is_logged_and_contained(
    flavor: Flavor, bot: Bot | AsyncBot, logs: pytest.LogCaptureFixture
) -> None:
    calls: list[Any] = []
    bot.on_error(raising(flavor.is_async, RuntimeError("alerting is down"), 2))
    bot.on_message()(raising(flavor.is_async, Boom()))
    bot.on_callback_query()(handler(flavor.is_async, calls))
    assert dispatch(bot, MESSAGE) is False
    assert dispatch(bot, CALLBACK) is True
    (record,) = error_records(logs)
    assert record.getMessage() == (
        f"error handler raising.<locals>.fail raised RuntimeError while handling Boom of update {MESSAGE.update_id}; "
        "dispatching continues"
    )
    assert record.exc_info is not None
    assert isinstance(record.exc_info[1], RuntimeError)
    assert "alerting is down" in logs.text


def test_an_error_handler_returning_a_coroutine_on_bot_is_logged(logs: pytest.LogCaptureFixture) -> None:
    async def alert(error: Exception, update: Update | None) -> None: ...

    with Bot(TOKEN) as bot:
        bot.on_error(lambda error, update: alert(error, update))
        bot.on_message()(raising(False, Boom()))
        bot._dispatch(MESSAGE)  # no exception, and the coroutine is closed (no "never awaited" warning)
    (record,) = error_records(logs)
    assert record.exc_info is not None
    assert isinstance(record.exc_info[1], TypeError)
    assert "returned an awaitable, but Bot never awaits" in str(record.exc_info[1])


@pytest.mark.parametrize("where", ["handler", "filter", "middleware", "error handler"])
def test_keyboard_interrupt_is_never_caught(flavor: Flavor, bot: Bot | AsyncBot, where: str) -> None:
    if where == "handler":
        bot.on_message()(raising(flavor.is_async, KeyboardInterrupt()))
    elif where == "filter":

        def stop(message: Any) -> bool:
            raise KeyboardInterrupt

        bot.on_message(func=stop)(handler(flavor.is_async, []))
    elif where == "middleware":
        bot.middleware(raising(flavor.is_async, KeyboardInterrupt(), 2))
    else:
        bot.on_error(raising(flavor.is_async, KeyboardInterrupt(), 2))
        bot.on_message()(raising(flavor.is_async, Boom()))
    with pytest.raises(KeyboardInterrupt):
        dispatch(bot, MESSAGE)


def test_system_exit_is_never_caught(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    record_errors(bot)
    bot.on_message()(raising(flavor.is_async, SystemExit(3)))
    with pytest.raises(SystemExit):
        dispatch(bot, MESSAGE)


# --- the token never reaches the logs ----------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("make_error", "shown"),
    [
        (lambda: Boom(f"GET https://api.telegram.org/bot{TOKEN}/getMe failed"), "getMe failed"),
        # an ExceptionGroup (a TaskGroup in a handler): its sub-exceptions are printed in the traceback
        (lambda: ExceptionGroup("grp", [RuntimeError(f"GET /bot{TOKEN}/getMe failed")]), "getMe failed"),
        # OSError: str() reads strerror and the file names, not args
        (lambda: OSError(2, f"nf {TOKEN}", f"/x/{TOKEN}"), "/x/<token>"),
        # the group's own message is read-only: only the pre-filled exc_text keeps it out
        (lambda: ExceptionGroup(f"GET /bot{TOKEN}/getMe failed", [RuntimeError("inner")]), "/bot<token>/getMe"),
    ],
    ids=["message", "group", "oserror", "group message"],
)
def test_no_token_in_the_logged_errors(
    flavor: Flavor, logs: pytest.LogCaptureFixture, make_error: Callable[[], Exception], shown: str
) -> None:
    """Exceptions that carry the token (a URL built by the user, say) are redacted before logging: checked on the
    output of a real handler with a ``logging.Formatter``, not only on the captured records."""
    stream = io.StringIO()
    output = logging.StreamHandler(stream)
    output.setFormatter(logging.Formatter("%(levelname)s %(name)s %(message)s"))
    dispatcher_logger = logging.getLogger("tgforge.dispatcher")
    dispatcher_logger.addHandler(output)
    try:
        for with_error_handler in (False, True):
            bot = flavor.make()
            if with_error_handler:  # the error handler's own failure is logged the same way
                bot.on_error(raising(flavor.is_async, make_error(), 2))
            bot.on_message()(raising(flavor.is_async, make_error()))
            dispatch(bot, MESSAGE)
            flavor.close(bot)
    finally:
        dispatcher_logger.removeHandler(output)
    text = stream.getvalue()
    assert text.count("Traceback (most recent call last)") >= 2
    assert text.count(shown) >= 2
    assert TOKEN not in text
    assert len(error_records(logs)) == 2
    assert logs.text.count(shown) >= 2
    # the `logs` fixture checks that the token is in no record


# --- UndecodableUpdate from the recorded getUpdates batches of DEC-029 -------------------------------------------


def _answer(name: str) -> httpx.MockTransport:
    body = (FIXTURES / "responses" / name).read_bytes()
    return httpx.MockTransport(lambda request: httpx.Response(200, content=body))


def _recorded(name: str) -> list[Any]:
    result = json.loads((FIXTURES / "responses" / name).read_bytes())["result"]
    assert isinstance(result, list)
    return result


def _poll_once(bot: Bot | AsyncBot) -> list[Update]:
    """``get_updates()`` over a recorded answer, then the batch dispatched like long polling will; closes the bot."""
    if isinstance(bot, AsyncBot):

        async def main() -> list[Update]:
            async with bot:
                updates = await bot.get_updates()
                await bot._dispatch_updates(updates)
                return updates

        return asyncio.run(main())
    assert isinstance(bot, Bot)
    with bot:
        updates = bot.get_updates()
        bot._dispatch_updates(updates)
        return updates


def test_an_undecodable_update_reaches_on_error(flavor: Flavor, logs: pytest.LogCaptureFixture) -> None:
    seen: list[Any] = []

    def through(update: Update, call_next: Callable[[], Any]) -> Any:
        seen.append(update.update_id)
        return call_next()  # a coroutine on AsyncBot, awaited by `make`

    reported: list[tuple[Exception, Any]] = []

    def on_error(error: Exception, update: Update | None) -> None:
        reported.append((error, update))
        seen.append("on_error")

    bot = flavor.make(transport=_answer("get_updates_unknown_member_status.json"))
    bot.on_error(make(flavor.is_async, on_error))
    bot.middleware(make(flavor.is_async, through))
    bot.on_message()(make(flavor.is_async, lambda message: seen.append("message")))
    bot.on_callback_query()(make(flavor.is_async, lambda query: seen.append("callback_query")))
    updates = _poll_once(bot)

    # The kind-less update went through the middleware like any other; the error is reported after the whole batch.
    assert seen == [918273650, "message", 918273651, 918273652, "callback_query", "on_error"]
    ((error, update),) = reported
    assert isinstance(error, UndecodableUpdate)
    assert update is updates[1]
    assert update == Update(update_id=918273651)
    assert error.update is update
    assert error.raw == _recorded("get_updates_unknown_member_status.json")[1]
    assert isinstance(error.raw, dict)
    assert isinstance(error.__cause__, msgspec.ValidationError)
    assert "status" in error.reason
    assert str(error) == (
        "update 918273651 could not be decoded: Invalid value 'observer' - at `$.chat_member.new_chat_member.status`. "
        "This release may be older than the Bot API; upgrading tgforge usually fixes it."
    )
    assert error_records(logs) == []


def test_undecodable_updates_without_an_update_id_reach_on_error_with_none(
    flavor: Flavor, logs: pytest.LogCaptureFixture
) -> None:
    bot = flavor.make(transport=_answer("get_updates_without_update_id.json"))
    reported = record_errors(bot)
    _poll_once(bot)
    entries = _recorded("get_updates_without_update_id.json")
    assert [(error.raw, update) for error, update in reported] == [(entries[1], None), (entries[2], None)]
    assert all(isinstance(error.__cause__, msgspec.ValidationError) for error, _ in reported)
    assert all(
        str(error).startswith("an update without a readable update_id could not be decoded") for error, _ in reported
    )


def test_without_on_error_an_undecodable_update_is_logged_once(flavor: Flavor, logs: pytest.LogCaptureFixture) -> None:
    """The ``WARNING`` of DEC-029 is its report; the dispatcher does not log it a second time."""
    _poll_once(flavor.make(transport=_answer("get_updates_unknown_member_status.json")))
    records = [r for r in logs.records if r.levelno >= logging.WARNING]
    assert [(r.name, r.levelno) for r in records] == [("tgforge.bot", logging.WARNING)]
    assert "918273651" in records[0].getMessage()


def test_an_undecodable_update_pickles() -> None:
    cause = msgspec.ValidationError("Invalid value 'observer'")
    error = UndecodableUpdate({"update_id": 5}, Update(update_id=5), str(cause))
    copy = pickle.loads(pickle.dumps(error))  # noqa: S301 (our own object)
    assert (copy.raw, copy.update, copy.reason, str(copy)) == (error.raw, error.update, error.reason, str(error))


def test_a_plain_list_has_nothing_to_report(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    errors = record_errors(bot)
    run(bot, "_dispatch_updates", [MESSAGE])
    assert errors == []


# --- registration checks -----------------------------------------------------------------------------------------


def test_an_error_handler_of_the_wrong_kind_is_rejected(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    wrong = make(not flavor.is_async, lambda error, update: None)
    if flavor.is_async:
        message = r"error handler .*<lambda> is a plain def, but AsyncBot takes async def error handlers"
    else:
        message = r"error handler .*<lambda> is an async def, but Bot takes plain def error handlers"
    with pytest.raises(TypeError, match=message):
        bot.on_error(wrong)


@pytest.mark.parametrize(
    "signature",
    [
        lambda error: None,
        lambda error, update, ctx, extra: None,
        lambda error, update, ctx=None: None,
        lambda *args: None,
        lambda error, update, *, k: None,
    ],
    ids=["one", "four", "defaulted ctx", "varargs", "required keyword"],
)
def test_an_error_handler_takes_error_and_update(flavor: Flavor, bot: Bot | AsyncBot, signature: Any) -> None:
    function: Any = signature
    if flavor.is_async:
        source = signature

        async def function(*args: Any, **kwargs: Any) -> None: ...

        function.__signature__ = inspect.signature(source)  # type: ignore[attr-defined]
    with pytest.raises(TypeError, match="must take two positional arguments, error and update, or three"):
        bot.on_error(function)


def test_a_second_error_handler_is_rejected(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    first = make(flavor.is_async, lambda error, update: None)
    bot.on_error(first)
    with pytest.raises(ValueError, match=r"error handler .*<lambda> is already registered; a bot has one"):
        bot.on_error(make(flavor.is_async, lambda error, update: None))
    assert bot._error_handler is first


def test_on_error_decorates_functions_only(bot: Bot | AsyncBot) -> None:
    with pytest.raises(TypeError, match="on_error decorates a function, not int"):
        bot.on_error(1)  # type: ignore[type-var]


def test_routers_have_no_error_handler() -> None:
    assert not hasattr(Router, "on_error")  # DEC-043 / DEC-058: routers carry handlers only
