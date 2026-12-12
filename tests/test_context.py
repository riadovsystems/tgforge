"""``ctx`` by signature and the ``Context`` object (DEC-067) on both bots and a router.

Handlers, middleware and error handlers are written once as plain functions and wrapped into the kind each bot takes
by :func:`of_kind`, keeping their signature; updates are recorded samples. No request is sent.
"""

from __future__ import annotations

import asyncio
import inspect
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import msgspec
import pytest
from codegen.generator import chat_paths, sender_chat_paths, user_paths
from codegen.spec import decode
from conftest import Flavor

import tgforge._core.context
from tgforge._core.context import state_key_parts
from tgforge._generated.handlers import CHAT_PATHS, SENDER_CHAT_PATHS, USER_PATHS
from tgforge._generated.types import Update, dec_hook
from tgforge._generated.updates import UPDATE_KIND_TYPES, update_kind_payload
from tgforge.bot import AsyncBot, Bot
from tgforge.context import Context
from tgforge.errors import UndecodableUpdate
from tgforge.router import Router

ROOT = Path(__file__).resolve().parents[1]
UPDATES = ROOT / "tests" / "fixtures" / "updates"
SAMPLES = sorted(path.name for path in UPDATES.glob("*.json"))
SPEC = decode((ROOT / "spec" / "bot_api.json").read_bytes())


def _sample(name: str) -> Update:
    return msgspec.json.decode((UPDATES / name).read_bytes(), type=Update, dec_hook=dec_hook)


@pytest.fixture
def bot(flavor: Flavor) -> Iterator[Bot | AsyncBot]:
    made = flavor.make(auto_answer_callbacks=False)  # dispatch only: no automatic answers (DEC-087)
    yield made
    flavor.close(made)


def of_kind(flavor: Flavor, function: Callable[..., Any]) -> Callable[..., Any]:
    """``function`` as the kind the bot takes, with the same signature; an awaitable result is awaited (async)."""
    if not flavor.is_async:
        return function

    async def wrapper(*args: Any) -> Any:
        result = function(*args)
        return await result if inspect.isawaitable(result) else result

    wrapper.__signature__ = inspect.signature(function)  # type: ignore[attr-defined]
    wrapper.__qualname__ = function.__qualname__
    return wrapper


def dispatch(bot: Bot | AsyncBot, update: Update) -> bool:
    if isinstance(bot, AsyncBot):
        return asyncio.run(bot._dispatch(update))
    return bot._dispatch(update)


def process(bot: Bot | AsyncBot, body: bytes) -> None:
    if isinstance(bot, AsyncBot):
        asyncio.run(bot.process_update(body))
    else:
        bot.process_update(body)


def register(bot: Bot | AsyncBot | Router, kind: str, handler: Callable[..., Any]) -> None:
    getattr(bot, f"on_{kind}")()(handler)


# --- generated tables ---------------------------------------------------------------------------------------------


def test_generated_author_tables_match_the_generator() -> None:
    assert user_paths(SPEC) == USER_PATHS
    assert chat_paths(SPEC) == CHAT_PATHS
    assert sender_chat_paths(SPEC) == SENDER_CHAT_PATHS
    assert SENDER_CHAT_PATHS["message"] == (("sender_chat",),)
    assert "callback_query" not in SENDER_CHAT_PATHS  # a button is pressed by a real user
    assert set(USER_PATHS) <= set(UPDATE_KIND_TYPES)
    assert set(CHAT_PATHS) <= set(UPDATE_KIND_TYPES)


def test_author_and_chat_sources_per_kind() -> None:
    assert USER_PATHS["message"] == (("from_user",),)
    assert USER_PATHS["callback_query"] == (("from_user",),)
    assert USER_PATHS["poll_answer"] == (("user",),)
    assert USER_PATHS["message_reaction"] == (("user",),)
    assert CHAT_PATHS["message"] == (("chat",),)
    assert CHAT_PATHS["callback_query"] == (("message", "chat"),)
    for kind in ("poll", "message_reaction_count", "chat_boost", "deleted_business_messages"):
        assert kind not in USER_PATHS, kind
    for kind in ("inline_query", "chosen_inline_result", "poll", "poll_answer", "shipping_query"):
        assert kind not in CHAT_PATHS, kind


# --- one and two arguments ----------------------------------------------------------------------------------------


@pytest.mark.parametrize("name", SAMPLES)
def test_one_and_two_argument_handlers_over_recorded_samples(flavor: Flavor, bot: Bot | AsyncBot, name: str) -> None:
    update = _sample(name)
    found = update_kind_payload(update)
    assert found is not None
    kind, payload = found
    seen: list[tuple[Any, ...]] = []
    register(bot, kind, of_kind(flavor, lambda payload, ctx: seen.append((payload, ctx))))
    assert dispatch(bot, update) is True
    other = flavor.make(auto_answer_callbacks=False)
    register(other, kind, of_kind(flavor, lambda payload: seen.append((payload,))))
    assert dispatch(other, update) is True
    flavor.close(other)
    (first_payload, ctx), (second_payload,) = seen
    assert first_payload == payload == second_payload
    assert isinstance(ctx, Context)
    assert ctx.bot is bot
    assert ctx.update is update


@pytest.mark.parametrize(
    ("name", "user", "chat"),
    [
        ("message_private.json", 384719265, 384719265),
        ("message_with_from.json", 384719265, -1002143658709),
        ("channel_post.json", None, -1001987654321),
        ("inline_query.json", 384719265, None),
        ("callback_query.json", 384719265, 384719265),
        ("callback_query_inline.json", 384719265, None),
    ],
)
def test_ctx_user_and_chat_per_kind(
    flavor: Flavor, bot: Bot | AsyncBot, name: str, user: int | None, chat: int | None
) -> None:
    update = _sample(name)
    found = update_kind_payload(update)
    assert found is not None
    seen: list[Context[Any]] = []
    register(bot, found[0], of_kind(flavor, lambda payload, ctx: seen.append(ctx)))
    dispatch(bot, update)
    (ctx,) = seen
    assert (ctx.user.id if ctx.user else None) == user
    assert (ctx.chat.id if ctx.chat else None) == chat
    assert repr(ctx) == f"<Context of update {update.update_id}, user={user}, chat={chat}>"


def test_ctx_is_read_only() -> None:
    ctx = Context(object(), _sample("message_private.json"), None, None)  # type: ignore[type-var]
    for name in ("bot", "update", "user", "chat"):
        with pytest.raises(AttributeError):
            setattr(ctx, name, None)
    with pytest.raises(AttributeError):
        ctx.extra = 1  # type: ignore[attr-defined]


def test_a_router_handler_gets_ctx(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    router = Router()
    seen: list[tuple[Any, ...]] = []
    router.on_message(commands="never")(of_kind(flavor, lambda message: seen.append(("one", message))))
    router.on_message()(of_kind(flavor, lambda message, ctx: seen.append(("two", message, ctx))))
    bot.include(router)
    update = _sample("message_private.json")
    dispatch(bot, update)
    ((label, message, ctx),) = seen
    assert label == "two" and message is update.message
    assert ctx.bot is bot and ctx.update is update


# --- state author (DEC-068, DEC-073) -------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("name", "placeholder"),
    [("message_anonymous_admin.json", 1087968824), ("message_automatic_forward.json", 777000)],
)
def test_a_message_on_behalf_of_a_chat_has_a_placeholder_user_and_no_state_key(
    flavor: Flavor, bot: Bot | AsyncBot, name: str, placeholder: int
) -> None:
    seen: list[Context[Any]] = []
    bot.on_message()(of_kind(flavor, lambda message, ctx: seen.append(ctx)))
    update = _sample(name)
    dispatch(bot, update)
    (ctx,) = seen
    assert ctx.user is not None and ctx.user.id == placeholder  # ctx.user mirrors from_user as it is
    assert state_key_parts(ctx.update) is None


@pytest.mark.parametrize(
    ("name", "key"),
    [
        ("message_private.json", (384719265, 384719265)),
        ("message_with_from.json", (-1002143658709, 384719265)),
        ("callback_query.json", (384719265, 384719265)),
        ("inline_query.json", (384719265, 384719265)),  # no chat: the user's private chat
        ("callback_query_inline.json", (384719265, 384719265)),
        ("channel_post.json", None),  # no user
    ],
)
def test_state_key_parts(name: str, key: tuple[int, int] | None) -> None:
    assert state_key_parts(_sample(name)) == key
    assert state_key_parts(Update(update_id=1)) is None


# --- one object per update ----------------------------------------------------------------------------------------


def test_middleware_handler_and_error_handler_share_one_ctx(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    seen: list[tuple[str, Any]] = []

    def outer(update: Update, call_next: Any) -> Any:  # no ctx: the next one still gets the shared object
        return call_next()

    def inner(update: Update, call_next: Any, ctx: Context[Any]) -> Any:
        seen.append(("middleware", ctx))
        return call_next()

    def handler(message: Any, ctx: Context[Any]) -> None:
        seen.append(("handler", ctx))
        raise RuntimeError("boom")

    def report(error: Exception, update: Update | None, ctx: Context[Any] | None) -> None:
        seen.append(("error", ctx))

    bot.middleware(of_kind(flavor, outer))
    bot.middleware(of_kind(flavor, inner))
    bot.on_message()(of_kind(flavor, handler))
    bot.on_error(of_kind(flavor, report))
    update = _sample("message_private.json")
    assert dispatch(bot, update) is False
    assert [label for label, _ in seen] == ["middleware", "handler", "error"]
    first = seen[0][1]
    assert all(ctx is first for _, ctx in seen)
    assert first.update is update
    dispatch(bot, update)
    assert seen[3][1] is not first  # a new update, a new Context


def test_a_middleware_ctx_for_a_kindless_update(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    seen: list[Context[Any]] = []

    def watch(update: Update, call_next: Any, ctx: Context[Any]) -> Any:
        seen.append(ctx)
        return call_next()

    bot.middleware(of_kind(flavor, watch))
    update = Update(update_id=7)
    assert dispatch(bot, update) is False
    (ctx,) = seen
    assert ctx.update is update and ctx.user is None and ctx.chat is None


def test_error_handler_ctx_is_none_without_an_update(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    seen: list[tuple[Exception, Any, Any]] = []
    bot.on_error(of_kind(flavor, lambda error, update, ctx: seen.append((error, update, ctx))))
    process(bot, b"not json")
    ((error, update, ctx),) = seen
    assert isinstance(error, UndecodableUpdate)
    assert update is None and ctx is None


def test_error_handler_ctx_of_an_undecodable_update_with_an_id(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    seen: list[tuple[Exception, Any, Any]] = []
    bot.on_error(of_kind(flavor, lambda error, update, ctx: seen.append((error, update, ctx))))
    process(bot, b'{"update_id": 9, "message": {"message_id": "not a number"}}')
    ((error, update, ctx),) = seen
    assert isinstance(error, UndecodableUpdate)
    assert update is error.update and update.update_id == 9
    assert isinstance(ctx, Context) and ctx.update is update and ctx.user is None and ctx.chat is None
    assert ctx.bot is bot


def test_two_argument_error_handler_gets_no_ctx(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    seen: list[tuple[Any, ...]] = []
    bot.on_error(of_kind(flavor, lambda error, update: seen.append((error, update))))
    bot.on_message()(of_kind(flavor, lambda message: 1 / 0))
    update = _sample("message_private.json")
    dispatch(bot, update)
    ((error, got),) = seen
    assert isinstance(error, ZeroDivisionError) and got is update


# --- built only when declared -------------------------------------------------------------------------------------


def test_no_context_is_built_when_nobody_declared_it(
    flavor: Flavor, bot: Bot | AsyncBot, monkeypatch: pytest.MonkeyPatch
) -> None:
    built: list[Any] = []
    real = tgforge._core.context.build_context

    def counting(*args: Any) -> Any:
        built.append(args)
        return real(*args)

    monkeypatch.setattr(tgforge._core.context, "build_context", counting)
    handled: list[Any] = []
    bot.middleware(of_kind(flavor, lambda update, call_next: call_next()))
    bot.on_message()(of_kind(flavor, lambda message: handled.append(message)))
    bot.on_callback_query()(of_kind(flavor, lambda query: 1 / 0))
    bot.on_error(of_kind(flavor, lambda error, update: None))
    dispatch(bot, _sample("message_private.json"))
    dispatch(bot, _sample("callback_query.json"))
    process(bot, b"not json")
    assert len(handled) == 1
    assert built == []

    late: list[Any] = []
    other = flavor.make()
    other.on_message()(of_kind(flavor, lambda message, ctx: late.append(ctx)))
    dispatch(other, _sample("message_private.json"))
    assert len(built) == 1 and len(late) == 1  # declared: built once
    flavor.close(other)


# --- signatures rejected at decoration ----------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("source", "where"),
    [
        ("def f(message, ctx, extra): pass", "handler"),
        ("def f(message, ctx=None): pass", "handler"),
        ("def f(update, call_next, ctx, extra): pass", "middleware"),
        ("def f(update, call_next, ctx=None): pass", "middleware"),
        ("def f(error, update, ctx, extra): pass", "on_error"),
        ("def f(error, update, ctx=None): pass", "on_error"),
    ],
)
def test_too_many_or_defaulted_extra_parameters_are_rejected(
    flavor: Flavor, bot: Bot | AsyncBot, source: str, where: str
) -> None:
    namespace: dict[str, Any] = {}
    exec(("async " if flavor.is_async else "") + source, namespace)  # noqa: S102 - fixed test sources
    function = namespace["f"]
    register_with = {"handler": bot.on_message(), "middleware": bot.middleware, "on_error": bot.on_error}[where]
    message = "takes no default" if "=None" in source else "positional argument"
    with pytest.raises(TypeError, match=message):
        register_with(function)


def test_a_router_rejects_a_defaulted_ctx() -> None:
    with pytest.raises(TypeError, match="ctx is passed only when declared, so it takes no default"):
        Router().on_message()(lambda message, ctx=None: None)  # type: ignore[misc]
