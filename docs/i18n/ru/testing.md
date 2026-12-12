<!-- source: testing.md sha256:fd60012b759f0ac44464b71beb71233a9fbe5fdb8996bc2517c94ddcafd32849 -->

# Тестирование { #testing }

`tgforge.testing.MockBot` — это `Bot`, который никогда не выходит за пределы процесса: каждый вызов записывается в
`bot.calls` как `Call(method, params)` и получает правдоподобный результат (`True`, `Message` в чате, куда его
отправили, пользователя-бота `MockBot` для `get_me()`); `bot.set_answer(method, result)` и
`bot.set_error(method, error)` задают ответ, а `bot.set_file(file_id, data)` делает файл доступным для скачивания:
`get_file` и `bot.download` для него работают, с `save_to=` или без.
`bot.feed_message(text, user_id=…)`, `bot.feed_callback_query(data, user_id=…)` и `bot.feed_update(data)` передают
ему обновление в том виде, в каком его прислал бы Telegram (`/command` в начале — это команда): оно проходит через
middleware, фильтры, обработчики и удобства, а вызов возвращает управление, когда обработчик завершится. Если обработчик
выбрасывает исключение, `feed_*` тоже его выбрасывает, и тест падает, если только ошибку не перехватит обработчик
`on_error`. Части альбома накапливаются, как у настоящего бота, где альбом попадает в обработчик через секунду после
последней части; `bot.flush_albums()` заменяет эту секунду и передаёт дальше все накопленные альбомы. Пишите
обработчики в функции, которая принимает бота, а в тестах передавайте ей `MockBot`
(`USER_ID` — любой id пользователя; `MockBot` не нужны ни токен, ни чат):

```python
from tgforge import Bot
from tgforge.context import Context
from tgforge.errors import BotBlocked
from tgforge.testing import MockBot
from tgforge.types import Message


def register(bot: Bot) -> None:
    @bot.on_message(commands="order")
    def order(message: Message, context: Context[Bot]) -> None:
        context.state = "ask_address"
        bot.reply_to(message, "Where should we deliver it?")

    @bot.on_message(state="ask_address")
    def address(message: Message, context: Context[Bot]) -> None:
        context.state = None
        bot.reply_to(message, f"Delivering to {message.text}")


def test_order_dialog() -> None:
    bot = MockBot()
    register(bot)
    bot.feed_message("/order", user_id=USER_ID)
    bot.feed_message("221B Baker Street", user_id=USER_ID)
    replies = [call.params["text"] for call in bot.calls]
    assert replies == ["Where should we deliver it?", "Delivering to 221B Baker Street"]
    assert bot.state(user_id=USER_ID).get() is None


def test_blocked_user() -> None:
    bot = MockBot()
    register(bot)
    bot.set_error("send_message", BotBlocked)
    try:
        bot.feed_message("/order", user_id=USER_ID)
    except BotBlocked:
        pass  # no on_error handler: the error leaves feed_message
    else:
        raise AssertionError("BotBlocked was not raised")


def test_receipt_album() -> None:
    bot = MockBot()

    @bot.on_message(content="photo")
    def receipts(message: Message, context: Context[Bot]) -> None:
        bot.reply_to(message, f"Got {len(context.album or [message])} receipts")

    for message_id in (101, 102, 103):
        photo = {"file_id": f"photo-{message_id}", "file_unique_id": f"u{message_id}", "width": 640, "height": 480}
        chat = {"id": USER_ID, "type": "private"}
        part = {"message_id": message_id, "date": 1, "chat": chat, "media_group_id": "r1", "photo": [photo]}
        bot.feed_update({"update_id": message_id, "message": part})
    assert bot.calls == []  # the parts are held
    bot.flush_albums()
    assert [call.params["text"] for call in bot.calls] == ["Got 3 receipts"]


def test_document_size() -> None:
    bot = MockBot()

    @bot.on_message(content="document")
    def size(message: Message) -> None:
        if message.document is not None:
            data = bot.download(message.document)
            bot.reply_to(message, f"{len(data)} bytes")

    bot.set_file("doc-1", b"%PDF-1.7 ...")  # get_file and bot.download of this file id now work
    document = {"file_id": "doc-1", "file_unique_id": "d1", "file_name": "invoice.pdf"}
    message = {"message_id": 1, "date": 1, "chat": {"id": USER_ID, "type": "private"}, "document": document}
    bot.feed_update({"update_id": 1, "message": message})
    assert [call.method for call in bot.calls] == ["get_file", "send_message"]
    assert bot.calls[-1].params["text"] == "12 bytes"
```

`AsyncMockBot` — то же самое для `AsyncBot`, его `feed_*` вызывают с `await`:

```python
from tgforge import AsyncBot
from tgforge.testing import AsyncMockBot
from tgforge.types import CallbackQuery


def register_buttons(bot: AsyncBot) -> None:
    @bot.on_callback_query(prefix="cancel:")
    async def cancel(callback_query: CallbackQuery) -> None:
        if callback_query.message is not None:
            await bot.edit_text(callback_query.message, text="Order cancelled")


async def test_cancel_button() -> None:
    bot = AsyncMockBot()
    register_buttons(bot)
    await bot.feed_callback_query("cancel:17", user_id=USER_ID)
    assert [call.method for call in bot.calls] == ["edit_message_text", "answer_callback_query"]  # auto-answered
```
