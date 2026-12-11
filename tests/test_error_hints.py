"""Errors that say what to do (DEC-127): the named errors of the answers bots meet most, and the messages of the
hand-written ``TypeError`` / ``ValueError`` / ``AttributeError`` that name the argument and the fix."""

from __future__ import annotations

import asyncio
import re
import traceback
from collections.abc import Callable
from typing import Any

import pytest
from conftest import TOKEN

import tgforge.errors as e
from tgforge import AsyncBot, Bot
from tgforge.filters import Owner, build_checks
from tgforge.testing import AsyncMockBot, MockBot
from tgforge.utils.keyboards import button

# (error_code, a description as the Bot API server sends it, the class it raises)
NEW_ERRORS = [
    (400, "Bad Request: PEER_ID_INVALID", "PeerIdInvalid"),
    (400, "Bad Request: message thread not found", "MessageThreadNotFound"),
    (400, "Bad Request: not enough rights to send text messages to the chat", "NotEnoughRightsToSend"),
    (400, "Bad Request: not enough rights to send photos to the chat", "NotEnoughRightsToSend"),
    (400, "Bad Request: have no write access to the chat", "NoWriteAccess"),
    (400, "Bad Request: CHAT_ADMIN_REQUIRED", "ChatAdminRequired"),
    (400, "Bad Request: user is an administrator of the chat", "UserIsAdministrator"),
    (400, "Bad Request: method is available only in supergroups", "MethodForSupergroupsOnly"),
    (400, "Bad Request: BUTTON_URL_INVALID", "ButtonUrlInvalid"),
    (400, "Bad Request: inline keyboard button URL 'example' is invalid: Wrong HTTP URL", "ButtonUrlInvalid"),
    (400, "Bad Request: MESSAGE_ID_INVALID", "MessageIdInvalid"),
    (400, "Bad Request: messages can't be forwarded", "MessageCantBeForwarded"),
    (400, "Bad Request: message has protected content and can't be forwarded", "MessageCantBeForwarded"),
    (400, "Bad Request: there is no text in the message to edit", "NoTextToEdit"),
    (400, "Bad Request: message caption is too long", "CaptionIsTooLong"),
    (400, "Bad Request: file is too big", "FileIsTooBig"),
    (400, "Bad Request: failed to get HTTP URL content", "FailedToGetUrlContent"),
    (403, "Forbidden: the bot can't send messages to the bot", "CantSendToBots"),
]

# The exact texts of the server sources (DEC-127): tdlib/telegram-bot-api Client.cpp and tdlib/td.
SOURCE_TEXTS = [
    (400, "Not enough rights to send text messages to the chat", "NotEnoughRightsToSend"),  # MessageContent.cpp:6918
    (400, "user is an administrator of the chat", "UserIsAdministrator"),  # Client.cpp:132
    (400, "Messages can't be forwarded", "MessageCantBeForwarded"),  # Client.cpp:7409
    (400, "Message has protected content and can't be forwarded", "MessageCantBeForwarded"),  # MessagesManager:24558
    (400, "There is no text in the message to edit", "NoTextToEdit"),  # MessagesManager.cpp:23444
    (400, "Bad Request: file is too big", "FileIsTooBig"),  # Client.cpp:9922, 17821
    (400, "Failed to get HTTP URL content", "FailedToGetUrlContent"),  # Client.cpp:117
    (400, "Bad Request: message thread not found", "MessageThreadNotFound"),  # Client.cpp:9493
    (400, "Bad Request: method is available only in supergroups", "MethodForSupergroupsOnly"),  # Client.cpp:16919
    (400, "Message caption is too long", "CaptionIsTooLong"),  # MessageQueryManager.cpp:4942
    (400, "Have no write access to the chat", "NoWriteAccess"),  # DialogManager.cpp:1424, 1567
    (400, "Inline keyboard button URL must be encoded in UTF-8", "ButtonUrlInvalid"),  # InlineKeyboardButton.cpp:259
    (403, "The bot can't send messages to the bot", "CantSendToBots"),  # MessageQueryManager.cpp:4950
    (400, "Message is too long", "MessageIsTooLong"),  # MessageQueryManager.cpp:4940: not the caption error
]


@pytest.mark.parametrize(("code", "description", "expected"), SOURCE_TEXTS, ids=lambda value: str(value)[:40])
def test_server_source_text_picks_its_class(code: int, description: str, expected: str) -> None:
    assert e.error_class(code, description).__name__ == expected


@pytest.mark.parametrize(("code", "description", "expected"), NEW_ERRORS, ids=lambda value: str(value)[:40])
def test_new_named_error_is_picked_from_its_description(code: int, description: str, expected: str) -> None:
    error = e.error_for(code, description)
    cls = getattr(e, expected)
    assert type(error) is cls
    assert isinstance(error, e.ERROR_CLASSES[code])
    assert str(error) == f"{description} (error_code {code}). {cls.hint}"
    assert str(error).endswith(cls.hint)


def test_the_general_rights_error_still_catches_other_rights() -> None:
    assert type(e.error_for(400, "Bad Request: not enough rights to restrict/unrestrict chat member")) is (
        e.NotEnoughRights
    )


@pytest.mark.parametrize("mock_class", [MockBot, AsyncMockBot])
def test_mock_bot_raises_a_new_error_with_its_hint(mock_class: type[MockBot] | type[AsyncMockBot]) -> None:
    bot = mock_class()
    bot.set_error("send_message", e.CantSendToBots)
    with pytest.raises(e.CantSendToBots, match=re.escape(e.CantSendToBots.hint)) as caught:
        result = bot.send_message("Hi", chat_id=42)
        if asyncio.iscoroutine(result):
            asyncio.run(result)
    assert caught.value.error_code == 403


def _async_handler_on_bot() -> None:
    async def start(message: Any) -> None: ...

    Bot(TOKEN).on_message()(start)


def _plain_handler_on_async_bot() -> None:
    def start(message: Any) -> None: ...

    AsyncBot(TOKEN).on_message()(start)


def _unknown_content() -> None:
    Bot(TOKEN).on_message(content="photos")  # pyright: ignore[reportArgumentType]


def _unknown_filter() -> None:
    # The generated decorators take only their own filters; build_checks guards the internal paths (a Router).
    build_checks(Owner("Bot", False, _not_called, _not_called), "message", {"command": "start"})


def _not_called(*args: object) -> frozenset[str]:
    raise AssertionError


def _long_data_filter() -> None:
    Bot(TOKEN).on_callback_query(data="x" * 65)


def _long_button_data() -> None:
    button("Buy", data="x" * 65)


def _split_markdown() -> None:
    MockBot().send_message("*hi*", chat_id=42, parse_mode="MarkdownV2", split=True)


def _camel_case_method() -> None:
    Bot(TOKEN).sendMessage  # noqa: B018  # pyright: ignore[reportAttributeAccessIssue]


def _shortcut_typo() -> None:
    Bot(TOKEN).reply  # noqa: B018  # pyright: ignore[reportAttributeAccessIssue]


def _async_camel_case_method() -> None:
    AsyncMockBot().answerCallbackQuery  # noqa: B018  # pyright: ignore[reportAttributeAccessIssue]


MISTAKES: list[tuple[Callable[[], None], type[Exception], str]] = [
    (_async_handler_on_bot, TypeError, "make it a plain def or use AsyncBot"),
    (_plain_handler_on_async_bot, TypeError, "make it an async def or use Bot"),
    (_unknown_content, ValueError, "did you mean content='photo'?"),
    (_unknown_filter, TypeError, "did you mean commands=?"),
    (_long_data_filter, ValueError, "give buttons short data"),
    (_long_button_data, ValueError, "put a short key into data="),
    (_split_markdown, ValueError, "use parse_mode='HTML'"),
    (_camel_case_method, AttributeError, "did you mean bot.send_message?"),
    (_shortcut_typo, AttributeError, "did you mean bot.reply_to?"),
    (_async_camel_case_method, AttributeError, "did you mean bot.answer_callback_query?"),
]


@pytest.mark.parametrize(("mistake", "kind", "fix"), MISTAKES, ids=[row[0].__name__.strip("_") for row in MISTAKES])
def test_common_mistake_names_the_fix(mistake: Callable[[], None], kind: type[Exception], fix: str) -> None:
    with pytest.raises(kind) as caught:
        mistake()
    assert fix in str(caught.value)


def test_unknown_filter_lists_the_filters_it_takes() -> None:
    with pytest.raises(TypeError, match=r"\(its filters: chat_type=, .*func=, throttle=\)$") as caught:
        _unknown_filter()
    assert str(caught.value).startswith("on_message takes no filter command=;")


def test_missing_attribute_without_a_close_name() -> None:
    bot = Bot(TOKEN)
    with pytest.raises(AttributeError) as caught:
        bot.xyzzy_quux_plugh  # noqa: B018  # pyright: ignore[reportAttributeAccessIssue]
    assert str(caught.value) == "'Bot' object has no attribute 'xyzzy_quux_plugh'"


def test_missing_private_attribute_gets_no_guess() -> None:
    bot = Bot(TOKEN)
    with pytest.raises(AttributeError) as caught:
        bot._send_mesage  # noqa: B018  # pyright: ignore[reportAttributeAccessIssue]
    assert str(caught.value) == "'Bot' object has no attribute '_send_mesage'"
    assert not hasattr(bot, "__deepcopy__")
    assert getattr(bot, "sendMessage", None) is None


@pytest.mark.parametrize("bot_class", [Bot, AsyncBot, MockBot, AsyncMockBot])
def test_dir_is_unchanged(bot_class: type[Any]) -> None:
    bot = bot_class(TOKEN)
    assert dir(bot) == sorted(object.__dir__(bot))
    public = {name for name in dir(bot) if not name.startswith("_")}
    assert "send_message" in public
    assert "reply_to" in public
    assert not any(re.search("[A-Z]", name) for name in public)
    # existing members are found as before, not through __getattr__
    assert bot.send_message.__name__ == "send_message"


@pytest.mark.parametrize("bot_class", [Bot, AsyncBot, MockBot, AsyncMockBot])
def test_did_you_mean_is_shown_once(bot_class: type[Any]) -> None:
    """tgforge's hint stays in the message and Python 3.12+'s own one is not added to a printed traceback (DEC-171)."""
    bot = bot_class(TOKEN)
    with pytest.raises(AttributeError) as caught:
        bot.send_mesage  # noqa: B018  # pyright: ignore[reportAttributeAccessIssue]
    assert "send_message" in str(caught.value)
    printed = "".join(traceback.format_exception(caught.value))
    assert printed.count("send_message") == 1
    assert "Did you mean" not in printed


def test_a_name_with_no_close_member_gets_the_plain_message() -> None:
    with pytest.raises(AttributeError, match=r"^'Bot' object has no attribute 'zzzzzz'$"):
        Bot(TOKEN).zzzzzz  # noqa: B018  # pyright: ignore[reportAttributeAccessIssue]
