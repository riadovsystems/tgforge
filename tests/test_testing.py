"""``tgforge.testing``: ``MockBot`` / ``AsyncMockBot`` record calls, answer them and serve files (DEC-115, DEC-125,
DEC-136)."""

from __future__ import annotations

import asyncio
import inspect
import io
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

import tgforge.testing
from tgforge import AsyncBot, Bot, InputFile
from tgforge.errors import ChatNotFound, TelegramError, TooManyRequests
from tgforge.testing import AsyncMockBot, Call, MockBot
from tgforge.types import BotFullInfo, Chat, File, Message, MessageId, PhotoSize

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


def received(chat_id: int = 42, message_id: int = 7) -> Message:
    return Message(message_id=message_id, date=1, chat=Chat(id=chat_id, type="private"), text="hello")


def test_module_surface() -> None:
    assert sorted(tgforge.testing.__all__) == ["AsyncMockBot", "Call", "MockBot"]
    assert issubclass(MockBot, Bot)
    assert issubclass(AsyncMockBot, AsyncBot)
    code = "import sys, tgforge; assert 'tgforge.testing' not in sys.modules"
    subprocess.run([sys.executable, "-c", code], check=True)  # noqa: S603 - fixed arguments


def test_a_call_is_recorded_with_its_snake_case_name_and_params(bot: MockBot | AsyncMockBot) -> None:
    run(bot, lambda b: b.send_message("Hi", chat_id=42))
    run(bot, lambda b: b.delete_message(chat_id=42, message_id=3))
    assert bot.calls == [
        Call("send_message", {"chat_id": 42, "text": "Hi"}),
        Call("delete_message", {"chat_id": 42, "message_id": 3}),
    ]
    method, params = bot.calls[0]
    assert (method, params["text"]) == ("send_message", "Hi")


def test_a_shortcut_is_recorded_as_its_method(bot: MockBot | AsyncMockBot) -> None:
    run(bot, lambda b: b.reply_to(received(), "Hi"))
    [call] = bot.calls
    assert call.method == "send_message"
    assert call.params["chat_id"] == 42
    assert call.params["text"] == "Hi"
    assert call.params["reply_parameters"].message_id == 7


def test_call_is_recorded_in_snake_case(bot: MockBot | AsyncMockBot) -> None:
    bot.set_answer("any_new_method", {"answer": [1, 2]})
    assert run(bot, lambda b: b.call("anyNewMethod", chat_id=1, flag=None)) == {"answer": [1, 2]}
    assert bot.calls == [Call("any_new_method", {"chat_id": 1})]


def test_bot_defaults_are_in_the_recorded_params(mock_class: MockClass) -> None:
    bot = mock_class(parse_mode="HTML", protect_content=True)
    run(bot, lambda b: b.send_message("<b>Hi</b>", chat_id=1))
    run(bot, lambda b: b.send_message("plain", chat_id=1, parse_mode=""))
    assert bot.calls[0].params == {"chat_id": 1, "text": "<b>Hi</b>", "parse_mode": "HTML", "protect_content": True}
    assert bot.calls[1].params["parse_mode"] == ""


def test_an_input_file_is_kept_as_the_object(bot: MockBot | AsyncMockBot) -> None:
    photo = InputFile(b"\x89PNG", filename="a.png")
    message = run(bot, lambda b: b.send_photo(photo, chat_id=5, caption="Look"))
    assert bot.calls[0].params["photo"] is photo
    assert message.caption == "Look"


def test_synthesized_messages(bot: MockBot | AsyncMockBot) -> None:
    first = run(bot, lambda b: b.send_message("Hi", chat_id=42, message_thread_id=3))
    second = run(bot, lambda b: b.send_photo("file-id", chat_id=-1001234, caption="Pic"))
    assert isinstance(first, Message)
    assert (first.message_id, first.chat.id, first.chat.type, first.text, first.message_thread_id) == (
        1,
        42,
        "private",
        "Hi",
        3,
    )
    assert first.from_user is not None and first.from_user.username == "MockBot" and first.from_user.is_bot
    assert first.date > 0
    assert (second.message_id, second.chat.type, second.caption, second.text) == (2, "supergroup", "Pic", None)
    channel = run(bot, lambda b: b.send_message("News", chat_id="@news"))
    assert (channel.chat.type, channel.chat.username) == ("channel", "news")
    group = run(bot, lambda b: b.send_message("Hi", chat_id=-5))
    assert group.chat.type == "group"


def test_synthesized_true_message_id_and_edits(bot: MockBot | AsyncMockBot) -> None:
    assert run(bot, lambda b: b.delete_message(chat_id=1, message_id=1)) is True
    assert run(bot, lambda b: b.answer_callback_query("query-id")) is True
    copied = run(bot, lambda b: b.copy_message(chat_id=1, from_chat_id=2, message_id=3))
    assert copied == MessageId(message_id=1)
    edited = run(bot, lambda b: b.edit_message_text(text="New", chat_id=1, message_id=9))
    assert isinstance(edited, Message)
    assert (edited.message_id, edited.text) == (9, "New")
    assert run(bot, lambda b: b.edit_message_text(text="New", inline_message_id="inline")) is True


def test_get_me_is_the_mock_bot_user(bot: MockBot | AsyncMockBot) -> None:
    me = run(bot, lambda b: b.get_me())
    assert isinstance(me, BotFullInfo)
    assert (me.id, me.username, me.is_bot) == (1234567890, "MockBot", True)
    assert run(bot, lambda b: b.deep_link("promo")) == "https://t.me/MockBot?start=promo"


def test_commands_with_the_bot_username_match(bot: MockBot | AsyncMockBot) -> None:
    seen: list[str] = []
    if isinstance(bot, AsyncMockBot):

        @bot.on_message(commands="start")
        async def async_start(message: Message) -> None:
            seen.append(message.text or "")
    else:

        @bot.on_message(commands="start")
        def start(message: Message) -> None:
            seen.append(message.text or "")

    def update(text: str, update_id: int) -> dict[str, Any]:
        return {
            "update_id": update_id,  # distinct: an update_id seen before is skipped (DEC-168)
            "message": {
                "message_id": 1,
                "date": 1,
                "chat": {"id": 42, "type": "private"},
                "from": {"id": 42, "is_bot": False, "first_name": "Ann"},
                "text": text,
                "entities": [{"type": "bot_command", "offset": 0, "length": len(text)}],
            },
        }

    run(bot, lambda b: b.process_update(update("/start@OtherBot", 1)))
    run(bot, lambda b: b.process_update(update("/start@MockBot", 2)))
    assert seen == ["/start@MockBot"]
    assert [call.method for call in bot.calls] == ["get_me"]  # one cached get_me()


def test_set_answer_standing_once_and_function(bot: MockBot | AsyncMockBot) -> None:
    bot.set_answer("get_chat_member_count", 5)
    bot.set_answer("get_chat_member_count", 7, once=True)
    bot.set_answer("get_chat_member_count", 8, once=True)
    counts = [run(bot, lambda b: b.get_chat_member_count(1)) for _ in range(4)]
    assert counts == [7, 8, 5, 5]  # queued answers first, in order, then the standing one, for every later call
    bot.set_answer("get_chat_member_count", lambda params: params["chat_id"] * 10)
    assert run(bot, lambda b: b.get_chat_member_count(3)) == 30
    assert run(bot, lambda b: b.get_chat_member_count(4)) == 40
    bot.set_answer("send_message", lambda params: received(params["chat_id"], 99), once=True)
    assert run(bot, lambda b: b.send_message("Hi", chat_id=6)).message_id == 99
    assert run(bot, lambda b: b.send_message("Hi", chat_id=6)).message_id == 1  # back to the default


def test_set_answer_is_decoded_into_the_return_type(bot: MockBot | AsyncMockBot) -> None:
    file = File(file_id="id", file_unique_id="unique", file_path="photos/a.jpg")
    bot.set_answer("get_file", file, once=True)
    bot.set_answer("get_file", {"file_id": "id2", "file_unique_id": "u2"}, once=True)
    assert run(bot, lambda b: b.get_file("id")) == file
    assert run(bot, lambda b: b.get_file("id2")) == File(file_id="id2", file_unique_id="u2")
    bot.set_answer("get_chat_member_count", "many")
    with pytest.raises(TypeError, match="get_chat_member_count is not what it returns"):
        run(bot, lambda b: b.get_chat_member_count(1))
    bot.set_answer("get_chat_member_count", object())
    with pytest.raises(TypeError, match="cannot be sent as JSON"):
        run(bot, lambda b: b.get_chat_member_count(1))


def test_set_error_raises_the_named_error_with_its_hint(bot: MockBot | AsyncMockBot) -> None:
    bot.set_error("send_message", ChatNotFound, once=True)
    with pytest.raises(ChatNotFound) as caught:
        run(bot, lambda b: b.send_message("Hi", chat_id=1))
    assert caught.value.error_code == 400
    assert caught.value.description == "Bad Request: chat not found"
    assert str(caught.value).endswith(ChatNotFound.hint)
    assert run(bot, lambda b: b.send_message("Hi", chat_id=1)).text == "Hi"  # once: the next call is answered

    bot.set_error("ban_chat_member", ChatNotFound)
    for _ in range(2):  # standing: every later call
        with pytest.raises(ChatNotFound):
            run(bot, lambda b: b.ban_chat_member(1, 2))


def test_set_error_classes_and_instances(bot: MockBot | AsyncMockBot) -> None:
    bot.set_error("get_chat_member_count", TooManyRequests, once=True)
    with pytest.raises(TooManyRequests) as flood:
        run(bot, lambda b: b.get_chat_member_count(1))
    assert flood.value.error_code == 429
    assert len(bot.calls) == 1  # raised as the answer, not retried
    bot.set_error("get_chat_member_count", TelegramError(400, "Bad Request: custom"), once=True)
    with pytest.raises(TelegramError, match="custom"):
        run(bot, lambda b: b.get_chat_member_count(1))
    bot.set_error("get_chat_member_count", ConnectionError, once=True)
    with pytest.raises(ConnectionError):
        run(bot, lambda b: b.get_chat_member_count(1))


def test_set_answer_and_set_error_check_their_arguments(bot: MockBot | AsyncMockBot) -> None:
    with pytest.raises(ValueError, match="'send_message', not 'sendMessage'"):
        bot.set_answer("sendMessage", True)
    with pytest.raises(TypeError, match="method name as a str"):
        bot.set_error(1, ChatNotFound)  # type: ignore[arg-type]
    with pytest.raises(TypeError, match="exception class or instance"):
        bot.set_error("send_message", "boom")  # type: ignore[arg-type]

    class NeedsArguments(Exception):
        def __init__(self, reason: str) -> None:
            super().__init__(reason)

    with pytest.raises(TypeError, match="pass an instance"):
        bot.set_error("send_message", NeedsArguments)


def test_no_answer_is_a_lookup_error_naming_set_answer(bot: MockBot | AsyncMockBot) -> None:
    expected = r"no answer for get_chat \(it returns ChatFullInfo\).*set_answer\('get_chat'"
    with pytest.raises(LookupError, match=expected):
        run(bot, lambda b: b.get_chat(1))
    with pytest.raises(LookupError, match=r"set_answer\('any_method'"):
        run(bot, lambda b: b.call("anyMethod"))
    assert [call.method for call in bot.calls] == ["get_chat", "any_method"]  # recorded all the same


def test_split_is_recorded_as_several_calls(bot: MockBot | AsyncMockBot) -> None:
    text = ("word " * 1000).strip()  # 4999 characters: two parts
    messages = run(bot, lambda b: b.send_message(text, chat_id=1, split=True))
    assert [call.method for call in bot.calls] == ["send_message", "send_message"]
    assert all(0 < len(call.params["text"]) <= 4096 for call in bot.calls)
    assert all(call.params["chat_id"] == 1 for call in bot.calls)
    assert [message.message_id for message in messages] == [1, 2]


def test_no_request_leaves_the_process(bot: MockBot | AsyncMockBot, no_network: list[str]) -> None:
    run(bot, lambda b: b.send_message("Hi", chat_id=1))
    run(bot, lambda b: b.send_photo(InputFile(b"x", filename="x.jpg"), chat_id=1))
    bot.set_answer("get_file", {"file_id": "a", "file_unique_id": "b", "file_path": "x.jpg"}, once=True)
    with pytest.raises(LookupError, match=r"files set with bot\.set_file\(file_id, data\) only"):
        run(bot, lambda b: b.download("a"))
    bot.set_file("b", b"data")
    assert run(bot, lambda b: b.download("b")) == b"data"
    assert no_network == []


# --- set_file (DEC-136) ---------------------------------------------------------------------------------------------


def test_set_file_answers_get_file(bot: MockBot | AsyncMockBot) -> None:
    bot.set_file("doc-1", b"%PDF-1.7")
    file = run(bot, lambda b: b.get_file("doc-1"))
    assert isinstance(file, File)
    assert file.file_id == "doc-1"
    assert file.file_size == 8
    assert file.file_path == "mock_files/file_1"
    assert bot.calls == [Call("get_file", {"file_id": "doc-1"})]


def test_set_file_download_by_id_file_and_received_object(bot: MockBot | AsyncMockBot) -> None:
    bot.set_file("doc-1", b"one")
    bot.set_file("photo-2", b"two")
    assert run(bot, lambda b: b.download("doc-1")) == b"one"
    photo = PhotoSize(file_id="photo-2", file_unique_id="p", width=1, height=1)
    assert run(bot, lambda b: b.download(photo)) == b"two"
    file = run(bot, lambda b: b.get_file("photo-2"))
    bot.calls.clear()
    assert run(bot, lambda b: b.download(file)) == b"two"
    assert bot.calls == []  # a File needs no second get_file, and the file request is not a call


def test_set_file_download_with_save_to(bot: MockBot | AsyncMockBot, tmp_path: Path) -> None:
    data = bytes(range(256)) * 600  # several chunks
    bot.set_file("doc-1", data)
    target = tmp_path / "doc.bin"
    assert run(bot, lambda b: b.download("doc-1", save_to=target)) is None
    assert target.read_bytes() == data
    assert [p.name for p in tmp_path.iterdir()] == ["doc.bin"]
    out = io.BytesIO()
    run(bot, lambda b: b.download("doc-1", save_to=out))
    assert out.getvalue() == data


def test_set_file_again_replaces_the_bytes(bot: MockBot | AsyncMockBot) -> None:
    bot.set_file("doc-1", b"old")
    bot.set_file("doc-2", b"other")
    bot.set_file("doc-1", b"new")
    assert run(bot, lambda b: b.download("doc-1")) == b"new"
    assert run(bot, lambda b: b.get_file("doc-1")).file_path == "mock_files/file_1"
    assert run(bot, lambda b: b.get_file("doc-2")).file_path == "mock_files/file_2"


def test_set_file_unknown_ids_keep_the_lookup_error(bot: MockBot | AsyncMockBot) -> None:
    bot.set_file("doc-1", b"x")
    with pytest.raises(LookupError, match=r"no answer for get_file"):
        run(bot, lambda b: b.download("other"))
    with pytest.raises(LookupError, match=r"no answer for get_file"):
        run(bot, lambda b: b.get_file("other"))
    unknown = File(file_id="other", file_unique_id="o", file_path="mock_files/file_9")
    with pytest.raises(LookupError, match="has no answer"):
        run(bot, lambda b: b.download(unknown))


def test_set_answer_for_get_file_comes_before_set_file(bot: MockBot | AsyncMockBot) -> None:
    bot.set_file("doc-1", b"x")
    bot.set_answer("get_file", {"file_id": "doc-1", "file_unique_id": "u", "file_path": "elsewhere"}, once=True)
    assert run(bot, lambda b: b.get_file("doc-1")).file_path == "elsewhere"
    assert run(bot, lambda b: b.get_file("doc-1")).file_path == "mock_files/file_1"


def test_set_file_checks_its_arguments(bot: MockBot | AsyncMockBot) -> None:
    with pytest.raises(TypeError, match="file_id as a non-empty str"):
        bot.set_file("", b"x")
    with pytest.raises(TypeError, match="file_id as a non-empty str"):
        bot.set_file(1, b"x")  # type: ignore[arg-type]
    with pytest.raises(TypeError, match="as bytes"):
        bot.set_file("doc-1", "text")  # type: ignore[arg-type]
    assert inspect.iscoroutinefunction(AsyncMockBot.set_file) is False


def test_a_token_passed_first_is_ignored(mock_class: MockClass) -> None:
    bot = mock_class("123:abc")  # examples run as MockBot(os.environ["BOT_TOKEN"]) in place of Bot(...)
    me = run(bot, lambda b: b.get_me())
    assert (me.id, me.username) == (1234567890, "MockBot")
    assert "1234567890" in repr(bot.state(user_id=5))  # the state key holds the fake bot id, not 123
