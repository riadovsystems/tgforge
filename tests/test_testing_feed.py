"""``MockBot`` / ``AsyncMockBot`` feeding updates (DEC-115, DEC-126).

Handlers are written once as plain functions and wrapped into the kind each bot takes (``of_kind``); a handler's
result (the coroutine of a bot method on ``AsyncMockBot``) is awaited.
"""

from __future__ import annotations

import asyncio
import inspect
import logging
import threading
from collections.abc import Callable
from typing import Any

import pytest
from test_ctx_state import of_kind

import tgforge.testing
from tgforge.context import Context
from tgforge.errors import UndecodableUpdate
from tgforge.testing import AsyncMockBot, Call, MockBot
from tgforge.types import CallbackQuery, Message, Update

MockClass = type[MockBot] | type[AsyncMockBot]


@pytest.fixture(params=[MockBot, AsyncMockBot], ids=["MockBot", "AsyncMockBot"])
def mock_class(request: pytest.FixtureRequest) -> MockClass:
    return request.param


@pytest.fixture
def bot(mock_class: MockClass) -> MockBot | AsyncMockBot:
    return mock_class()


def run(bot: MockBot | AsyncMockBot, call: Callable[[Any], Any]) -> Any:
    """``call(bot)``, awaited on ``AsyncMockBot``."""
    result = call(bot)
    return asyncio.run(result) if inspect.iscoroutine(result) else result


def sent(bot: MockBot | AsyncMockBot) -> list[Call]:
    return [call for call in bot.calls if call.method == "send_message"]


def seen_updates(bot: MockBot | AsyncMockBot) -> list[Update]:
    seen: list[Update] = []
    bot.middleware(of_kind(bot, lambda update, call_next: (seen.append(update), call_next())[1]))
    return seen


# --- the synthesized updates -------------------------------------------------------------------------------------


def test_a_start_handler_replies(bot: MockBot | AsyncMockBot) -> None:
    bot.on_message(commands="start")(of_kind(bot, lambda message: bot.reply_to(message, "Hi")))
    assert run(bot, lambda b: b.feed_message("/start", user_id=1)) is None
    [(method, params)] = bot.calls
    assert (method, params["chat_id"], params["text"]) == ("send_message", 1, "Hi")
    assert params["reply_parameters"].message_id == 1  # the fed message


def test_a_fed_message_is_what_telegram_sends(bot: MockBot | AsyncMockBot) -> None:
    seen = seen_updates(bot)
    run(bot, lambda b: b.feed_message("/start@MockBot payload", user_id=7, username="taras"))
    run(bot, lambda b: b.feed_message("hello /start"))
    run(bot, lambda b: b.feed_message("hi", chat_type="group"))
    run(bot, lambda b: b.feed_message("hi", user_id=3, chat_id=-1001, chat_type="supergroup", first_name="Ann"))
    first, second, group, supergroup = seen
    first_id = tgforge.testing._FIRST_UPDATE_ID
    assert [update.update_id for update in seen] == [first_id, first_id + 1, first_id + 2, first_id + 3]
    message = first.message
    assert message is not None and message.from_user is not None
    assert (message.from_user.id, message.from_user.is_bot, message.from_user.username) == (7, False, "taras")
    assert (message.chat.id, message.chat.type, message.chat.username) == (7, "private", "taras")
    assert message.text == "/start@MockBot payload"
    assert message.entities is not None
    assert [(entity.type, entity.offset, entity.length) for entity in message.entities] == [("bot_command", 0, 14)]
    assert message.start_payload == "payload"
    assert second.message is not None and second.message.entities is None  # a command later in the text
    assert second.message.chat.id == 42 and second.message.from_user is not None  # the default user
    assert second.message.message_id > message.message_id
    assert group.message is not None and (group.message.chat.type, group.message.chat.id) == ("group", -123456789)
    assert supergroup.message is not None and supergroup.message.from_user is not None
    assert (supergroup.message.chat.type, supergroup.message.chat.id) == ("supergroup", -1001)
    assert supergroup.message.from_user.first_name == "Ann"


def test_feeding_checks_its_arguments(bot: MockBot | AsyncMockBot) -> None:
    with pytest.raises(ValueError, match="non-empty text"):
        run(bot, lambda b: b.feed_message(""))
    with pytest.raises(TypeError, match="text as a str, not int"):
        run(bot, lambda b: b.feed_message(1))
    with pytest.raises(ValueError, match="chat_type='private', 'group' or 'supergroup', not 'channel'"):
        run(bot, lambda b: b.feed_message("hi", chat_type="channel"))
    with pytest.raises(ValueError, match=r"chat_id=-5 for a private chat, whose id is the user's \(positive\)"):
        run(bot, lambda b: b.feed_message("hi", chat_id=-5))
    with pytest.raises(ValueError, match="user_id=-5 for a private chat"):
        run(bot, lambda b: b.feed_message("hi", user_id=-5))
    with pytest.raises(ValueError, match="chat_id=5 for a group, whose id is negative"):
        run(bot, lambda b: b.feed_message("hi", chat_id=5, chat_type="group"))
    with pytest.raises(ValueError, match="chat_id=0 for a supergroup"):
        run(bot, lambda b: b.feed_callback_query("x", chat_id=0, chat_type="supergroup"))
    with pytest.raises(TypeError, match="user_id= as an int, not str"):
        run(bot, lambda b: b.feed_message("hi", user_id="1"))
    with pytest.raises(TypeError, match="chat_id= as an int, not bool"):
        run(bot, lambda b: b.feed_callback_query("x", chat_id=True))
    with pytest.raises(TypeError, match="callback data as a str, not bytes"):
        run(bot, lambda b: b.feed_callback_query(b"x"))
    with pytest.raises(TypeError, match="message= as a Message"):
        run(bot, lambda b: b.feed_callback_query("x", message={"message_id": 1}))
    assert bot.calls == []


def test_a_callback_query_is_auto_answered(bot: MockBot | AsyncMockBot, caplog: pytest.LogCaptureFixture) -> None:
    seen: list[CallbackQuery] = []
    bot.on_callback_query(data="order:42")(of_kind(bot, seen.append))
    run(bot, lambda b: b.feed_callback_query("order:42", user_id=5))
    assert bot.calls == [Call("answer_callback_query", {"callback_query_id": "1"})]
    assert caplog.records == []  # the auto-answer got its True
    query = seen[0]
    assert (query.data, query.from_user.id, query.chat_instance) == ("order:42", 5, "5")
    assert isinstance(query.message, Message)
    assert query.message.from_user is not None and query.message.from_user.username == "MockBot"
    assert query.message.chat.id == 5
    assert query.message.reply_markup is not None
    assert query.message.reply_markup.inline_keyboard[0][0].callback_data == "order:42"


def test_a_callback_query_on_a_message_the_bot_sent(bot: MockBot | AsyncMockBot) -> None:
    seen: list[CallbackQuery] = []

    def handler(query: CallbackQuery) -> Any:
        seen.append(query)
        return bot.answer_callback(query, text="Done")

    bot.on_callback_query()(of_kind(bot, handler))
    shown = run(bot, lambda b: b.send_message("Confirm?", chat_id=-1001234567890))
    run(bot, lambda b: b.feed_callback_query("yes", message=shown, user_id=9))
    run(bot, lambda b: b.feed_callback_query("no", message=shown, user_id=9))
    assert [query.id for query in seen] == ["1", "2"]
    assert seen[0].message == shown and seen[0].chat_instance == "-1001234567890"
    assert [call.method for call in bot.calls] == ["send_message", "answer_callback_query", "answer_callback_query"]
    assert bot.calls[1].params == {"callback_query_id": "1", "text": "Done"}  # answered by the handler: no auto-answer


def test_a_two_step_dialog_with_context_state(bot: MockBot | AsyncMockBot) -> None:
    def order(message: Message, context: Context[Any]) -> Any:
        context.state = "ask_address"
        return bot.reply_to(message, "Where to?")

    def address(message: Message, context: Context[Any]) -> Any:
        context.state = None
        context.data["address"] = message.text
        return bot.reply_to(message, f"Delivering to {message.text}")

    bot.on_message(commands="order")(of_kind(bot, order))
    bot.on_message(state="ask_address")(of_kind(bot, address))
    run(bot, lambda b: b.feed_message("/order", user_id=1))
    state = bot.state(user_id=1)
    assert run(bot, lambda b: state.get()) == "ask_address"
    run(bot, lambda b: b.feed_message("Baker Street", user_id=1))
    assert [call.params["text"] for call in sent(bot)] == ["Where to?", "Delivering to Baker Street"]
    assert run(bot, lambda b: state.get()) is None
    assert run(bot, lambda b: state.get_data()) == {"address": "Baker Street"}


def test_commands_with_the_mock_bot_username(bot: MockBot | AsyncMockBot) -> None:
    bot.on_message(commands="start")(of_kind(bot, lambda message: bot.answer_to(message, "Hi")))
    run(bot, lambda b: b.feed_message("/start@MockBot", user_id=1))
    run(bot, lambda b: b.feed_message("/start@OtherBot", user_id=1))
    assert [call.method for call in bot.calls] == ["get_me", "send_message"]


# --- errors ------------------------------------------------------------------------------------------------------


def test_a_raising_handler_raises_out_of_feed(bot: MockBot | AsyncMockBot, caplog: pytest.LogCaptureFixture) -> None:
    def broken(message: Message) -> None:
        raise LookupError("no such order")

    bot.on_message()(of_kind(bot, broken))
    with pytest.raises(LookupError, match="no such order"):
        run(bot, lambda b: b.feed_message("hi"))
    assert caplog.records == []  # raised, not logged as well


def test_a_raising_callback_handler_is_still_auto_answered(bot: MockBot | AsyncMockBot) -> None:
    def broken(query: CallbackQuery) -> None:
        raise LookupError("no such order")

    bot.on_callback_query()(of_kind(bot, broken))
    with pytest.raises(LookupError):
        run(bot, lambda b: b.feed_callback_query("x"))
    assert [call.method for call in bot.calls] == ["answer_callback_query"]


def hand_written(update_id: int, text: str) -> dict[str, Any]:
    chat = {"id": 42, "type": "private"}
    return {"update_id": update_id, "message": {"message_id": update_id, "date": 1, "chat": chat, "text": text}}


@pytest.mark.parametrize("hand_first", [False, True], ids=["made-up first", "hand-written first"])
def test_made_up_and_hand_written_update_ids_never_collide(bot: MockBot | AsyncMockBot, hand_first: bool) -> None:
    """``feed_message`` and a hand-written update with ``update_id`` 1, in either order: both dispatched (DEC-168)."""
    texts: list[str] = []
    bot.on_message()(of_kind(bot, lambda message: texts.append(message.text)))
    feeds: list[Callable[[Any], Any]] = [
        lambda b: b.feed_message("made up"),
        lambda b: b.feed_update(hand_written(1, "by hand")),
    ]
    for call in reversed(feeds) if hand_first else feeds:
        run(bot, call)
    assert sorted(texts) == ["by hand", "made up"]


def test_an_update_fed_twice_is_skipped_the_second_time(bot: MockBot | AsyncMockBot) -> None:
    """As Telegram's resend is by ``process_update`` (DEC-168)."""
    texts: list[str] = []
    bot.on_message()(of_kind(bot, lambda message: texts.append(message.text)))
    run(bot, lambda b: b.feed_update(hand_written(1, "once")))
    run(bot, lambda b: b.feed_update(hand_written(1, "once")))
    assert texts == ["once"]


def test_with_on_error_the_error_goes_there(bot: MockBot | AsyncMockBot) -> None:
    errors: list[tuple[Exception, Update | None]] = []

    def broken(message: Message) -> None:
        raise LookupError("no such order")

    bot.on_message()(of_kind(bot, broken))
    bot.on_error(of_kind(bot, lambda error, update: errors.append((error, update))))
    run(bot, lambda b: b.feed_message("hi"))
    [(error, update)] = errors
    assert (
        isinstance(error, LookupError) and update is not None and update.update_id == tgforge.testing._FIRST_UPDATE_ID
    )


def test_an_error_handler_failing_is_logged(bot: MockBot | AsyncMockBot, caplog: pytest.LogCaptureFixture) -> None:
    def broken(message: Message) -> None:
        raise LookupError("broken")

    def broken_too(error: Exception, update: Update | None) -> None:
        raise LookupError("broken too")

    bot.on_message()(of_kind(bot, broken))
    bot.on_error(of_kind(bot, broken_too))
    run(bot, lambda b: b.feed_message("hi"))
    assert any("error handler" in record.getMessage() for record in caplog.records)


def test_a_middleware_sees_the_update(bot: MockBot | AsyncMockBot) -> None:
    seen = seen_updates(bot)
    handled: list[str | None] = []
    bot.on_message()(of_kind(bot, lambda message: handled.append(message.text)))
    run(bot, lambda b: b.feed_message("hi"))
    assert [update.message.text for update in seen if update.message] == ["hi"]
    assert handled == ["hi"]


def test_an_undecodable_update(bot: MockBot | AsyncMockBot, caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.WARNING)
    with pytest.raises(UndecodableUpdate) as raised:
        run(bot, lambda b: b.feed_update(b"{"))
    assert raised.value.raw == b"{" and raised.value.update is None
    errors: list[Exception] = []
    bot.on_error(of_kind(bot, lambda error, update: errors.append(error)))
    run(bot, lambda b: b.feed_update(b"{"))
    assert [type(error) for error in errors] == [UndecodableUpdate]


def test_feed_update_takes_what_process_update_takes(bot: MockBot | AsyncMockBot) -> None:
    texts: list[str | None] = []
    bot.on_message()(of_kind(bot, lambda message: texts.append(message.text)))
    data = {"update_id": 5, "message": {"message_id": 1, "date": 1, "chat": {"id": 1, "type": "private"}, "text": "a"}}
    run(bot, lambda b: b.feed_update(data))
    run(
        bot,
        lambda b: b.feed_update(
            b'{"update_id": 6, "message": {"message_id": 2, "date": 1, "chat": {"id": 1, '
            b'"type": "private"}, "text": "b"}}'
        ),
    )
    with pytest.raises(TypeError, match="process_update takes the request body"):
        run(bot, lambda b: b.feed_update(5))
    assert texts == ["a", "b"]


def test_errors_outside_feed_are_handled_as_usual(mock_class: MockClass, caplog: pytest.LogCaptureFixture) -> None:
    bot = mock_class()

    def broken(message: Message) -> None:
        raise LookupError("no such order")

    bot.on_message()(of_kind(bot, broken))
    data = {"update_id": 5, "message": {"message_id": 1, "date": 1, "chat": {"id": 1, "type": "private"}, "text": "a"}}
    run(bot, lambda b: b.process_update(data))  # contained and logged, as on a real bot
    assert any("raised LookupError" in record.getMessage() for record in caplog.records)


# --- albums ------------------------------------------------------------------------------------------------------


def photo_part(update_id: int, message_id: int, group: str = "g") -> dict[str, Any]:
    photo = [{"file_id": f"f{message_id}", "file_unique_id": f"u{message_id}", "width": 90, "height": 90}]
    message = {"message_id": message_id, "date": 1, "chat": {"id": 1, "type": "private"}, "photo": photo}
    return {"update_id": update_id, "message": {**message, "media_group_id": group}}


def album_handler(bot: MockBot | AsyncMockBot, albums: list[list[int]]) -> None:
    def handler(message: Message, context: Context[Any]) -> None:
        albums.append([part.message_id for part in context.album or [message]])

    bot.on_message(content="photo")(of_kind(bot, handler))


def test_flush_albums_dispatches_the_held_albums(bot: MockBot | AsyncMockBot) -> None:
    albums: list[list[int]] = []
    album_handler(bot, albums)
    threads = threading.active_count()
    for update_id, message_id in ((1, 12), (2, 11), (3, 13)):  # out of order, as Telegram may deliver them
        run(bot, lambda b, u=update_id, m=message_id: b.feed_update(photo_part(u, m)))
    run(bot, lambda b: b.feed_update(photo_part(4, 21, group="h")))
    assert albums == []  # held, as on a real bot
    assert threading.active_count() == threads  # no timer thread: nothing runs in the background
    assert run(bot, lambda b: b.flush_albums()) is None
    assert albums == [[11, 12, 13], [21]]
    run(bot, lambda b: b.flush_albums())  # nothing held: nothing happens
    assert len(albums) == 2


def test_an_album_of_ten_is_dispatched_by_its_tenth_part(bot: MockBot | AsyncMockBot) -> None:
    albums: list[list[int]] = []
    album_handler(bot, albums)
    for index in range(10):
        run(bot, lambda b, i=index: b.feed_update(photo_part(i + 1, i + 1)))
    assert albums == [list(range(1, 11))]


def test_flush_albums_raises_a_handler_error(bot: MockBot | AsyncMockBot) -> None:
    def broken(message: Message) -> None:
        raise LookupError("bad album")

    bot.on_message(content="photo")(of_kind(bot, broken))
    run(bot, lambda b: b.feed_update(photo_part(1, 1)))
    run(bot, lambda b: b.feed_update(photo_part(2, 2)))
    with pytest.raises(LookupError, match="bad album"):
        run(bot, lambda b: b.flush_albums())
    errors: list[Exception] = []
    bot.on_error(of_kind(bot, lambda error, update: errors.append(error)))
    run(bot, lambda b: b.feed_update(photo_part(3, 3)))
    run(bot, lambda b: b.flush_albums())
    assert [type(error) for error in errors] == [LookupError]
