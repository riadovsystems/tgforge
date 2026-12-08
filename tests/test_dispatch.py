"""The dispatch core (DEC-041, DEC-052): generated ``on_<kind>`` decorators, the handler registry and ``_dispatch``.

Behaviour tests run against both ``Bot`` and ``AsyncBot`` through the ``flavor`` fixture (``conftest.py``); handlers
and filters are made of the kind each bot takes by :func:`handler` and :func:`check`. No request is sent.
"""

from __future__ import annotations

import asyncio
import functools
import inspect
import logging
import re
import typing
from collections.abc import Awaitable, Callable, Iterator
from pathlib import Path
from typing import Any

import msgspec
import pytest
from codegen.generator import decorator_names
from codegen.spec import decode
from conftest import Flavor

from tgforge._generated.handlers import KIND_FILTERS, AsyncHandlers, Handlers, RouterHandlers
from tgforge._generated.types import Update, dec_hook
from tgforge._generated.updates import UPDATE_KIND_TYPES, update_kind_payload
from tgforge.bot import AsyncBot, Bot
from tgforge.context import Context

ROOT = Path(__file__).resolve().parents[1]
UPDATES = ROOT / "tests" / "fixtures" / "updates"
SAMPLES = sorted(path.name for path in UPDATES.glob("*.json"))
KINDS = list(UPDATE_KIND_TYPES)

Calls = list[tuple[str, Any]]


def _sample(name: str) -> Update:
    return msgspec.json.decode((UPDATES / name).read_bytes(), type=Update, dec_hook=dec_hook)


@pytest.fixture
def bot(flavor: Flavor) -> Iterator[Bot | AsyncBot]:
    made = flavor.make(auto_answer_callbacks=False)  # dispatch only: no automatic answers (DEC-087)
    yield made
    flavor.close(made)


def dispatch(bot: Bot | AsyncBot, update: Update) -> bool:
    if isinstance(bot, AsyncBot):
        return asyncio.run(bot._dispatch(update))
    return bot._dispatch(update)


def handler(flavor: Flavor, calls: Calls, label: str) -> Callable[[Any], Any]:
    """A handler of the kind the bot takes that records ``(label, payload)``."""
    if flavor.is_async:

        async def async_handler(payload: Any) -> None:
            calls.append((label, payload))

        return async_handler

    def sync_handler(payload: Any) -> None:
        calls.append((label, payload))

    return sync_handler


def check(flavor: Flavor, result: bool, seen: list[Any] | None = None) -> Callable[[Any], bool]:
    """A ``func=`` filter of the bot's own kind that returns ``result`` (and records the payload in ``seen``)."""

    def sync_check(payload: Any) -> bool:
        if seen is not None:
            seen.append(payload)
        return result

    if not flavor.is_async:
        return sync_check

    async def async_check(payload: Any) -> bool:
        return sync_check(payload)

    return async_check


# --- generated decorators -----------------------------------------------------------------------------------------


def test_one_decorator_per_kind_on_both_bots() -> None:
    names = [f"on_{kind}" for kind in KINDS]
    assert names == decorator_names(decode((ROOT / "spec" / "bot_api.json").read_bytes()))
    for mixin in (Handlers, AsyncHandlers, RouterHandlers):
        assert sorted(name for name in vars(mixin) if name.startswith("on_")) == sorted(names), mixin.__name__
    for bot_class in (Bot, AsyncBot):
        for name in names:
            member = getattr(bot_class, name)
            assert inspect.isfunction(member) and not inspect.iscoroutinefunction(member), name


@pytest.mark.parametrize("kind", KINDS)
def test_decorator_is_typed_with_the_payload(kind: str) -> None:
    payload = UPDATE_KIND_TYPES[kind].__name__  # type: ignore[index]
    for mixin in (Handlers, AsyncHandlers, RouterHandlers):
        decorator = getattr(mixin, f"on_{kind}")
        signature = inspect.signature(decorator)
        assert list(signature.parameters) == ["self", *KIND_FILTERS[kind]]  # type: ignore[index]
        for parameter in list(signature.parameters.values())[1:]:
            assert parameter.kind is inspect.Parameter.KEYWORD_ONLY and parameter.default is None  # DEC-051
        func = signature.parameters["func"]
        assert func.annotation == f"Callable[[{payload}], object] | None"
        hints = typing.get_type_hints(decorator)
        handler_var = typing.get_args(hints["return"])[0][0]
        assert isinstance(handler_var, typing.TypeVar)
        one, two = typing.get_args(handler_var.__bound__)  # (payload) or (payload, ctx) (DEC-067)
        arguments, returns = typing.get_args(one)
        assert arguments == [UPDATE_KIND_TYPES[kind]], mixin.__name__  # type: ignore[index]
        assert typing.get_args(two) == ([UPDATE_KIND_TYPES[kind], Context[Any]], returns), mixin.__name__  # type: ignore[index]
        if mixin is not AsyncHandlers:  # Router: either kind (DEC-058)
            assert returns is object
        else:
            assert typing.get_origin(returns) is Awaitable and typing.get_args(returns) == (object,)


def test_decorator_returns_the_handler_unchanged(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    calls: Calls = []
    original = handler(flavor, calls, "h")
    assert bot.on_message()(original) is original


# --- dispatch -----------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("name", SAMPLES)
def test_recorded_update_reaches_the_handler_of_its_kind(flavor: Flavor, bot: Bot | AsyncBot, name: str) -> None:
    calls: Calls = []
    for kind in KINDS:
        getattr(bot, f"on_{kind}")()(handler(flavor, calls, kind))
    update = _sample(name)
    found = update_kind_payload(update)
    assert found is not None
    assert dispatch(bot, update) is True
    assert calls == [found]
    assert calls[0][1] is getattr(update, found[0])


@pytest.mark.parametrize("kind", KINDS)
def test_every_kind_is_dispatched_to_its_decorator(flavor: Flavor, bot: Bot | AsyncBot, kind: str) -> None:
    calls: Calls = []
    for other in KINDS:
        getattr(bot, f"on_{other}")()(handler(flavor, calls, other))
    payload = object()  # the dispatcher reads the field, it does not look into the payload
    assert dispatch(bot, Update(update_id=1, **{kind: payload})) is True
    assert calls == [(kind, payload)]


def test_first_matching_handler_wins(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    calls: Calls = []
    bot.on_message()(handler(flavor, calls, "first"))
    bot.on_message()(handler(flavor, calls, "second"))
    update = _sample("message_private.json")
    assert dispatch(bot, update) is True
    assert calls == [("first", update.message)]


def test_func_filter(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    calls: Calls = []
    seen: list[Any] = []
    bot.on_message(func=check(flavor, False, seen))(handler(flavor, calls, "rejected"))
    bot.on_message(func=check(flavor, True, seen))(handler(flavor, calls, "accepted"))
    bot.on_message()(handler(flavor, calls, "fallback"))
    update = _sample("message_private.json")
    assert dispatch(bot, update) is True
    assert calls == [("accepted", update.message)]
    assert seen == [update.message, update.message]


def test_func_filter_false_for_all(flavor: Flavor, bot: Bot | AsyncBot, caplog: pytest.LogCaptureFixture) -> None:
    calls: Calls = []
    bot.on_message(func=check(flavor, False))(handler(flavor, calls, "rejected"))
    with caplog.at_level(logging.DEBUG, logger="tgforge.dispatcher"):
        assert dispatch(bot, _sample("message_private.json")) is False
    assert calls == []
    messages = [record.getMessage() for record in caplog.records]
    assert messages == ["update 918273650 (message) matched no handler, skipped"]


def test_truthy_non_bool_func_result_passes(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    calls: Calls = []
    bot.on_message(func=lambda message: message.text)(handler(flavor, calls, "text"))
    update = _sample("message_private.json")
    assert update.message is not None and update.message.text
    assert dispatch(bot, update) is True
    assert calls == [("text", update.message)]


def test_async_func_on_async_bot_is_awaited() -> None:
    calls: Calls = []
    flavor = Flavor(AsyncBot)
    bot = flavor.make()

    async def is_private(message: Any) -> bool:
        await asyncio.sleep(0)
        return message.chat.type == "private"

    bot.on_message(func=is_private)(handler(flavor, calls, "private"))
    bot.on_message(func=lambda message: True)(handler(flavor, calls, "plain func"))  # a plain def func is fine too
    update = _sample("message_private.json")
    assert dispatch(bot, update) is True
    assert calls == [("private", update.message)]
    flavor.close(bot)


def test_async_func_on_bot_is_rejected_at_registration() -> None:
    flavor = Flavor(Bot)
    bot = flavor.make()

    async def is_private(message: Any) -> bool:
        return True

    with pytest.raises(TypeError, match=r"func=.*is_private is an async def, but Bot takes plain def filters"):
        bot.on_message(func=is_private)
    flavor.close(bot)


def test_func_returning_a_coroutine_on_bot_fails_at_dispatch() -> None:
    flavor = Flavor(Bot)
    bot = flavor.make()
    errors: list[Exception] = []
    bot.on_error(lambda error, update: errors.append(error))

    async def is_private(message: Any) -> bool:
        return True

    bot.on_message(func=lambda message: is_private(message))(handler(flavor, [], "never"))
    assert dispatch(bot, _sample("message_private.json")) is False
    (error,) = errors
    assert isinstance(error, TypeError)
    assert "returned an awaitable, but Bot never awaits" in str(error)
    flavor.close(bot)


def test_func_must_be_callable(bot: Bot | AsyncBot) -> None:
    with pytest.raises(TypeError, match="func= must be a callable taking the payload, not str"):
        bot.on_message(func="hello")  # type: ignore[arg-type]


def test_kind_less_update_is_skipped(flavor: Flavor, bot: Bot | AsyncBot, caplog: pytest.LogCaptureFixture) -> None:
    calls: Calls = []
    for kind in KINDS:
        getattr(bot, f"on_{kind}")()(handler(flavor, calls, kind))
    with caplog.at_level(logging.DEBUG, logger="tgforge.dispatcher"):
        assert dispatch(bot, Update(update_id=77)) is False
    assert calls == []
    assert [(r.levelno, r.getMessage()) for r in caplog.records] == [
        (logging.DEBUG, "update 77 has no kind known to this version, skipped")
    ]


def test_update_without_handlers_of_its_kind_is_skipped(
    flavor: Flavor, bot: Bot | AsyncBot, caplog: pytest.LogCaptureFixture
) -> None:
    calls: Calls = []
    bot.on_callback_query()(handler(flavor, calls, "callback"))
    with caplog.at_level(logging.DEBUG, logger="tgforge.dispatcher"):
        assert dispatch(bot, _sample("message_private.json")) is False
    assert calls == []
    assert [r.levelno for r in caplog.records] == [logging.DEBUG]


# --- registration checks ------------------------------------------------------------------------------------------


def test_wrong_handler_kind_is_rejected_at_decoration(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    if flavor.is_async:

        def plain(message: Any) -> None: ...

        with pytest.raises(TypeError, match=r"handler .*plain is a plain def, but AsyncBot takes async def handlers"):
            bot.on_message()(plain)
    else:

        async def coroutine(message: Any) -> None: ...

        with pytest.raises(TypeError, match=r"handler .*coroutine is an async def, but Bot takes plain def handlers"):
            bot.on_message()(coroutine)
    assert dispatch(bot, _sample("message_private.json")) is False  # nothing was registered


class _AsyncCallable:
    async def __call__(self, message: Any) -> None: ...


class _SyncCallable:
    def __call__(self, message: Any) -> None: ...


def test_callable_objects_and_partials_are_checked_by_kind(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    async def two(message: Any, extra: Any) -> None: ...

    def sync_two(message: Any, extra: Any) -> None: ...

    good: list[Callable[..., Any]]
    if flavor.is_async:
        good, bad = [_AsyncCallable(), functools.partial(two, extra=1)], _SyncCallable()
    else:
        good, bad = [_SyncCallable(), functools.partial(sync_two, extra=1)], _AsyncCallable()
    for item in good:
        assert bot.on_message()(item) is item
    with pytest.raises(TypeError, match="handler"):
        bot.on_message()(bad)


@pytest.mark.parametrize(
    "source",
    [
        "def h(): ...",
        "def h(message, ctx, extra): ...",
        "def h(message, ctx=None): ...",
        "def h(*args): ...",
        "def h(message, *args): ...",
        "def h(message, ctx, *args): ...",
        "def h(message, *, required): ...",
    ],
)
def test_handler_arity_is_checked_at_decoration(flavor: Flavor, bot: Bot | AsyncBot, source: str) -> None:
    namespace: dict[str, Any] = {}
    exec(("async " if flavor.is_async else "") + source, namespace)  # noqa: S102 - fixed test sources
    with pytest.raises(TypeError, match=r"handler h must take one positional argument, the Message, or two, the"):
        bot.on_message()(namespace["h"])


@pytest.mark.parametrize(
    "source",
    [
        "def h(message): ...",
        "def h(message, /): ...",
        "def h(message, *, option=1, **extra): ...",
        "def h(message, ctx): ...",
        "def h(message, ctx, /, *, option=1): ...",
    ],
)
def test_handler_with_one_positional_argument_is_accepted(flavor: Flavor, bot: Bot | AsyncBot, source: str) -> None:
    namespace: dict[str, Any] = {}
    exec(("async " if flavor.is_async else "") + source, namespace)  # noqa: S102 - fixed test sources
    assert bot.on_message()(namespace["h"]) is namespace["h"]


def test_non_callable_handler_is_rejected(bot: Bot | AsyncBot) -> None:
    with pytest.raises(TypeError, match="on_message decorates a function, not int"):
        bot.on_message()(42)  # type: ignore[arg-type,type-var]


def test_decorator_without_parentheses_is_a_type_error(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    with pytest.raises(TypeError):
        bot.on_message(handler(flavor, [], "h"))  # type: ignore[call-arg]


def test_handlers_are_per_bot(flavor: Flavor) -> None:
    first, second = flavor.make(), flavor.make()
    calls: Calls = []
    first.on_message()(handler(flavor, calls, "first"))
    assert dispatch(second, _sample("message_private.json")) is False
    assert dispatch(first, _sample("message_private.json")) is True
    assert [label for label, _ in calls] == ["first"]
    flavor.close(first)
    flavor.close(second)


def test_handler_returning_a_coroutine_on_bot_fails_at_dispatch() -> None:
    flavor = Flavor(Bot)
    bot = flavor.make()
    errors: list[Exception] = []
    bot.on_error(lambda error, update: errors.append(error))

    async def reply(message: Any) -> None: ...

    bot.on_message()(lambda message: reply(message))
    dispatch(bot, _sample("message_private.json"))
    (error,) = errors
    assert isinstance(error, TypeError)
    assert re.search(r"handler .*<lambda> returned an awaitable, but Bot never awaits", str(error))
    flavor.close(bot)
