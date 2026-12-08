"""Stage 8 closure: a bot written in the guide's style (``src/tgforge/AGENTS.md``), tested as the guide says.

Public imports only (DEC-033): the handlers live in ``register(bot)``, the tests give it a ``MockBot`` /
``AsyncMockBot`` (DEC-115, DEC-126) and drive ``/start`` (a reply with an inline keyboard), a button press (a safe
edit, the query answered automatically), a dialog step through ``context.state`` / ``context.data``, and a named error
set with ``set_error`` reaching ``on_error``. The file is under pyright strict (``[tool.pyright]`` in
``pyproject.toml``), like ``examples/``.
"""

from __future__ import annotations

import asyncio

from tgforge import AsyncBot, Bot
from tgforge.context import Context
from tgforge.errors import BotBlocked
from tgforge.testing import AsyncMockBot, Call, MockBot
from tgforge.types import CallbackQuery, Message, Update
from tgforge.utils.keyboards import button, inline_keyboard

USER_ID = 1001
KEYBOARD = inline_keyboard([button("Ask a question", data="ask"), button("Opening hours", data="hours")])
GREETING = "Hi! How can I help?"
PROMPT = "Send your question in one message."
THANKS = "Thanks! We answer within a day."


def register(bot: Bot, failed: list[tuple[Exception, int | None]]) -> None:
    @bot.on_message(commands="start")
    def start(message: Message) -> None:
        bot.reply_to(message, GREETING, reply_markup=KEYBOARD)

    @bot.on_callback_query(data="ask")
    def ask(callback_query: CallbackQuery, context: Context[Bot]) -> None:
        context.state = "question"
        if callback_query.message is not None:
            bot.edit_text(callback_query.message, text=PROMPT)
        # no answer_callback(...): the bot answers the query after the handler

    @bot.on_message(state="question", content="text")
    def question(message: Message, context: Context[Bot]) -> None:
        context.state = None
        context.data["last_question"] = message.text
        bot.reply_to(message, THANKS)

    @bot.on_error
    def on_error(error: Exception, update: Update | None) -> None:
        failed.append((error, update.update_id if update else None))


def register_async(bot: AsyncBot, failed: list[tuple[Exception, int | None]]) -> None:
    @bot.on_message(commands="start")
    async def start(message: Message) -> None:
        await bot.reply_to(message, GREETING, reply_markup=KEYBOARD)

    @bot.on_callback_query(data="ask")
    async def ask(callback_query: CallbackQuery, context: Context[AsyncBot]) -> None:
        context.state = "question"
        if callback_query.message is not None:
            await bot.edit_text(callback_query.message, text=PROMPT)

    @bot.on_message(state="question", content="text")
    async def question(message: Message, context: Context[AsyncBot]) -> None:
        context.state = None
        context.data["last_question"] = message.text
        await bot.reply_to(message, THANKS)

    @bot.on_error
    async def on_error(error: Exception, update: Update | None) -> None:
        failed.append((error, update.update_id if update else None))


def methods(calls: list[Call]) -> list[str]:
    return [call.method for call in calls]


def check_start(calls: list[Call]) -> None:
    assert methods(calls) == ["send_message"]
    assert calls[0].params["chat_id"] == USER_ID
    assert calls[0].params["text"] == GREETING
    assert calls[0].params["reply_markup"] == KEYBOARD


def check_press(calls: list[Call]) -> None:
    assert methods(calls) == ["edit_message_text", "answer_callback_query"]  # the safe edit, then the auto-answer
    assert calls[0].params["text"] == PROMPT
    assert calls[0].params["chat_id"] == USER_ID


def check_error(calls: list[Call], failed: list[tuple[Exception, int | None]]) -> None:
    assert methods(calls) == ["send_message"]  # the call was made and answered with the error
    assert len(failed) == 1
    error, update_id = failed[0]
    assert isinstance(error, BotBlocked)
    assert error.error_code == 403
    assert str(error).endswith("until they unblock it, which a my_chat_member update reports.")  # the hint
    assert update_id is not None


def test_the_guide_style_bot_on_mock_bot() -> None:
    bot = MockBot()
    failed: list[tuple[Exception, int | None]] = []
    register(bot, failed)

    bot.feed_message("/start", user_id=USER_ID)
    check_start(bot.calls)

    bot.calls.clear()
    bot.feed_callback_query("ask", user_id=USER_ID)
    check_press(bot.calls)
    assert bot.state(user_id=USER_ID).get() == "question"

    bot.calls.clear()
    bot.feed_message("When do you open?", user_id=USER_ID)
    assert [call.params["text"] for call in bot.calls] == [THANKS]
    assert bot.state(user_id=USER_ID).get() is None
    assert bot.state(user_id=USER_ID).get_data() == {"last_question": "When do you open?"}

    bot.calls.clear()
    bot.set_error("send_message", BotBlocked, once=True)
    bot.feed_message("/start", user_id=USER_ID)  # on_error takes the error: nothing is raised out of feed_message
    check_error(bot.calls, failed)

    bot.calls.clear()
    bot.feed_message("/start", user_id=USER_ID)  # once=True: the next send succeeds again
    check_start(bot.calls)
    assert len(failed) == 1


def test_the_guide_style_bot_on_async_mock_bot() -> None:
    async def main() -> None:
        bot = AsyncMockBot()
        failed: list[tuple[Exception, int | None]] = []
        register_async(bot, failed)

        await bot.feed_message("/start", user_id=USER_ID)
        check_start(bot.calls)

        bot.calls.clear()
        await bot.feed_callback_query("ask", user_id=USER_ID)
        check_press(bot.calls)
        assert await bot.state(user_id=USER_ID).get() == "question"

        bot.calls.clear()
        await bot.feed_message("When do you open?", user_id=USER_ID)
        assert [call.params["text"] for call in bot.calls] == [THANKS]
        assert await bot.state(user_id=USER_ID).get() is None
        assert await bot.state(user_id=USER_ID).get_data() == {"last_question": "When do you open?"}

        bot.calls.clear()
        bot.set_error("send_message", BotBlocked, once=True)
        await bot.feed_message("/start", user_id=USER_ID)
        check_error(bot.calls, failed)

        bot.calls.clear()
        await bot.feed_message("/start", user_id=USER_ID)
        check_start(bot.calls)
        assert len(failed) == 1

    asyncio.run(main())
