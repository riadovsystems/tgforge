<!-- source: testing.md sha256:fd60012b759f0ac44464b71beb71233a9fbe5fdb8996bc2517c94ddcafd32849 -->

# Тестування { #testing }

`tgforge.testing.MockBot` — це `Bot`, який ніколи не виходить за межі процесу: кожен виклик записується в `bot.calls`
як `Call(method, params)` і отримує правдоподібний результат (`True`, `Message` у чаті, куди його надіслано,
користувача-бота `MockBot` для `get_me()`); `bot.set_answer(method, result)` і `bot.set_error(method, error)` задають
відповідь, а `bot.set_file(file_id, data)` робить файл доступним для отримання: `get_file` і `bot.download` для нього
працюють, із `save_to=` чи без.
`bot.feed_message(text, user_id=…)`, `bot.feed_callback_query(data, user_id=…)` і `bot.feed_update(data)` передають
йому оновлення таким, яким його надіслав би Telegram (`/command` на початку — це команда): воно проходить крізь
middleware, фільтри, обробники й зручності, а виклик повертається, коли обробник завершився. Якщо обробник кидає
виняток, `feed_*` теж його кидає, і тест падає, хіба що помилку перехопить обробник `on_error`. Частини альбому
притримуються, як у справжнього бота, де альбом потрапляє до обробника через секунду після останньої частини;
`bot.flush_albums()` замінює цю секунду й передає далі всі притримані альбоми. Пишіть обробники у функції, яка
приймає бота, а в тестах передавайте їй `MockBot`
(`USER_ID` — будь-який id користувача; `MockBot` не потребує ні токена, ні чату):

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

`AsyncMockBot` — те саме для `AsyncBot`, його `feed_*` викликають з `await`:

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
