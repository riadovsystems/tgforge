# Обработка обновлений { #handling-updates }

Обработчики регистрируются декораторами `on_<kind>`, по одному на каждый тип обновления (`on_message`,
`on_callback_query`, `on_inline_query`, `on_chat_member`, …). Обработчик получает содержимое обновления: `Message`,
`CallbackQuery` и так далее. Фильтры — это именованные аргументы декоратора. Обработчики одного типа перебираются в
порядке регистрации; обновление обрабатывает первый, у которого сработали все фильтры.

Примеры используют `TOKEN` — токен вашего бота от @BotFather (`TOKEN = os.environ["BOT_TOKEN"]`, как в [полном
боте](index.md#a-complete-bot)), `CHAT_ID` и `USER_ID` — id чата и пользователя, которых бот знает, и
`SECRET` — секретный токен вебхука, случайная строка, которую вы выбираете сами.

```python
from tgforge import Bot
from tgforge.types import Message

bot = Bot(TOKEN)


@bot.on_message(commands="start")
def start(message: Message) -> None:
    bot.reply_to(message, "Hi! Send me an order number, like #17.")


@bot.on_message(text=["hi", "hello"], chat_type="private")
def greet(message: Message) -> None:
    bot.answer_to(message, "Hello!")


@bot.on_message(regexp=r"#\d+")
def order(message: Message) -> None:
    bot.reply_to(message, "Order #17 is ready", parse_mode="HTML")


@bot.on_message(commands="ban", chat_type=["group", "supergroup"], admin_only=True)
def ban(message: Message) -> None:
    bot.answer_to(message, "Only admins get here")
```

Фильтры (должны сработать все заданные; список означает любое из его значений):

- `chat_type=` — The type of the chat the update belongs to (`"private"`, `"group"`, ...); an update without a chat
  never matches.
- `content=` — The content of the message: the name of a `Message` field that is set (`"text"`, `"photo"`, ...).
- `commands=` — The bot command the message text starts with, without the `/` (`"start"` matches `/start`, `/start
  payload` and `/start@<this bot>`, not `/start@<another bot>`).
- `text=` — The message text, matched exactly (case and whitespace count); the caption of a media message is not
  matched.
- `regexp=` — A pattern (a `str`, compiled with no flags, or a compiled `re.Pattern`) that `re.search` finds in the
  message text; the caption of a media message is not matched.
- `state=` — The state of the update's author in its chat (`context.state`): a name matches that state, `""` only no
  state, `"*"` any state that is set; an update without a state key (no user, or sent on behalf of a chat) never
  matches.
- `admin_only=` — `True`: only the chat's creator and administrators, by a `getChatMember` call per check (not cached);
  a message sent on behalf of the chat itself counts as theirs, a private chat never matches, and a `getChatMember`
  error propagates; `False` is the same as leaving it out.
- `func=` — A callable taking the handler's payload (never `context`); the handler runs only if it returns a true value.
- `throttle=` — Seconds (a positive number): the handler runs at most once per that many seconds for each user in each
  chat.
- `data=` — The callback data of the button, matched exactly; a query without data (a game) never matches.
- `prefix=` — A string the callback data starts with (`"order:"` matches `"order:42:confirm"`); a query without data
  never matches.

Каждый декоратор принимает только те фильтры, которые имеют смысл для его типа (таблица ниже), а неверное значение
(`chat_type="privat"`, пустой список) вызывает ошибку уже при выполнении декоратора, а не при получении обновления.

| Декораторы | Фильтры |
|---|---|
| `on_message`, `on_edited_message`, `on_channel_post`, `on_edited_channel_post`, `on_business_message`, `on_edited_business_message`, `on_guest_message` | `chat_type=`, `content=`, `commands=`, `text=`, `regexp=`, `state=`, `admin_only=`, `func=`, `throttle=` |
| `on_business_connection`, `on_chosen_inline_result`, `on_shared_widget_query`, `on_shipping_query`, `on_pre_checkout_query`, `on_purchased_paid_media`, `on_poll_answer`, `on_managed_bot`, `on_subscription` | `state=`, `func=`, `throttle=` |
| `on_deleted_business_messages`, `on_message_reaction_count`, `on_chat_boost`, `on_removed_chat_boost`, `on_stopped_message_generation` | `chat_type=`, `func=` |
| `on_message_reaction`, `on_inline_query`, `on_widget_query`, `on_my_chat_member`, `on_chat_member`, `on_chat_join_request` | `chat_type=`, `state=`, `func=`, `throttle=` |
| `on_callback_query` | `chat_type=`, `data=`, `prefix=`, `state=`, `admin_only=`, `func=`, `throttle=` |
| `on_poll` | `func=` |

Методы-сокращения вроде `bot.reply_to(message, …)` выше — это методы бота, которые принимают полученный объект и
берут из него идентификатор чата, сообщения или запроса, так что вы передаёте только то, что хотите сказать. У них
одинаковые имена в `Bot` и `AsyncBot`, и каждый из них вызывает один сгенерированный метод (`reply_to` → `send_message`),
поэтому остальные параметры этого метода тоже доступны: позиционная часть сокращения — это то, что позиционная часть метода оставляет после полученного объекта (`bot.reply_to(message, "Hi")`, `bot.answer_callback(callback_query, "Done")` с необязательным текстом), остальное — только по имени. Все
методы-сокращения:

| Сокращение | Вызывает | Принимает | Что делает |
|---|---|---|---|
| `reply_to` | `send_message` | `Message` | Send a text message into the chat (and topic) of a message, as a reply to it. |
| `answer_to` | `send_message` | `Message` | Send a text message into the chat (and topic) of a message, without replying to it. |
| `edit_text` | `edit_message_text` | `Message` или `InaccessibleMessage` | Edit the text of a message. |
| `edit_caption` | `edit_message_caption` | `Message` или `InaccessibleMessage` | Edit the caption of a message. |
| `edit_media` | `edit_message_media` | `Message` или `InaccessibleMessage` | Replace the media of a message (or turn a text message into a media one). |
| `edit_reply_markup` | `edit_message_reply_markup` | `Message` или `InaccessibleMessage` | Edit the inline keyboard of a message. |
| `delete` | `delete_message` | `Message` или `InaccessibleMessage` | Delete a message. |
| `answer_callback` | `answer_callback_query` | `CallbackQuery` | Answer a callback query (a pressed inline keyboard button). |
| `answer_inline` | `answer_inline_query` | `InlineQuery` | Answer an inline query with a list of results. |
| `answer_shipping` | `answer_shipping_query` | `ShippingQuery` | Answer a shipping query (a flexible-price invoice asked for shipping options). |
| `answer_pre_checkout` | `answer_pre_checkout_query` | `PreCheckoutQuery` | Answer a pre-checkout query (confirm or reject the order before payment). |
| `answer_widget` | `answer_widget_query` | `WidgetQuery` или `SharedWidgetQuery` | Answer a query from a widget or a shared widget (optionally with data for the widget). |
| `forward` | `forward_message` | `Message` или `InaccessibleMessage` | Forward a message to another chat. |
| `copy` | `copy_message` | `Message` или `InaccessibleMessage` | Copy a message to another chat, without a link to the original. |
| `pin` | `pin_chat_message` | `Message` или `InaccessibleMessage` | Pin a message in its chat. |
| `unpin` | `unpin_chat_message` | `Message` или `InaccessibleMessage` | Unpin a message in its chat. |
| `react` | `set_message_reaction` | `Message` или `InaccessibleMessage` | Set (or, with no reaction, remove) the bot's reaction on a message. |

## Роутеры { #routers }

У `Router` те же декораторы и фильтры; `bot.include(router)` вставляет его обработчики в общий порядок в точке
вызова. Роутеру всё равно, подключат его к `Bot` или к `AsyncBot`, поэтому модуль с обработчиками можно
использовать повторно.

```python
from tgforge.router import Router
from tgforge.types import CallbackQuery

orders = Router()


@orders.on_callback_query(prefix="order:")
def order_button(callback_query: CallbackQuery) -> None:
    bot.answer_callback(callback_query, text="Confirmed")
    if callback_query.message is not None:
        bot.edit_text(callback_query.message, text="Order #17 confirmed")


bot.include(orders)
```

## Middleware { #middleware }

Middleware оборачивает обработку каждого обновления, в том числе тех, которым не подошёл ни один обработчик. Он
получает `Update` и `call_next`; если не вызвать `call_next()`, обновление будет пропущено. Первый
зарегистрированный middleware оборачивает все остальные.

```python
import logging
import time

from tgforge.types import Update

log = logging.getLogger("orders_bot")


@bot.middleware
def timing(update: Update, call_next) -> None:
    started = time.monotonic()
    call_next()
    log.info("update %s took %.3f s", update.update_id, time.monotonic() - started)
```

## Ошибки { #errors }

Исключение из обработчика, фильтра или middleware попадает вместе с обновлением в обработчик ошибок, а обработка
обновлений продолжается. Если обработчика ошибок нет, исключение пишется в лог вместе с traceback (токен в логи
никогда не попадает). Обновление, которое эта версия не может декодировать, приходит как `UndecodableUpdate` с сырыми
данными. Исключение из фоновой работы (`bot.run_in_background(...)`) приходит со значением `None` в `update`
(и `context`): она выполнялась вне какого-либо обновления.

```python
from tgforge.errors import BotBlocked, UndecodableUpdate


@bot.on_error
def on_error(error: Exception, update: Update | None) -> None:
    if isinstance(error, BotBlocked):
        return  # the user blocked the bot
    if isinstance(error, UndecodableUpdate):
        log.warning("skipped an update tgforge cannot read yet: %r", error.raw)
        return
    log.error("update failed: %s", update, exc_info=error)
```

Ответ Telegram с ошибкой выбрасывает исключение — подкласс `TelegramError` по коду ошибки (`BadRequest`, `Forbidden`, …).
У каждого текста ошибки, найденного в исходниках сервера Bot API, есть собственный класс, и его сообщение заканчивается
советом, что делать (любой другой текст выбрасывает класс по коду); те, что боты получают чаще всего:

| Ошибка | Базовый класс | Что говорит Telegram | Что делать |
|---|---|---|---|
| `ChatNotFound` | `BadRequest` (400) | “chat not found” | The chat_id is wrong, or the bot is not in that chat (never added or removed); a user must start the bot before it can write to them. |
| `UserNotFound` | `BadRequest` (400) | “user not found” | The user_id is wrong or unknown to the bot: take ids from updates the bot received, not from other bots or clients. |
| `ChatMigrated` | `BadRequest` (400) | “group chat was upgraded to a supergroup chat” | The group became a supergroup: use error.migrate_to_chat_id as the new chat_id and store it instead of the old one. |
| `MessageNotModified` | `BadRequest` (400) | “message is not modified” | The new text, entities and reply markup equal the current ones: skip the edit when nothing changed, or ignore this error. |
| `MessageToEditNotFound` | `BadRequest` (400) | “message to edit not found” | The message was deleted or the chat_id / message_id pair is wrong: send a new message instead of editing. |
| `MessageCantBeEdited` | `BadRequest` (400) | “message can't be edited” | Bots can edit only their own messages (and inline messages sent via them), within the limits of editMessage\*: send a new message instead. |
| `MessageToDeleteNotFound` | `BadRequest` (400) | “message to delete not found” | The message is already deleted or the chat_id / message_id pair is wrong; usually safe to ignore when cleaning up. |
| `MessageCantBeDeleted` | `BadRequest` (400) | “message can't be deleted” | The message is too old to delete (48 hours for most messages) or the bot lacks the can_delete_messages administrator right in this chat; see deleteMessage. |
| `ReplyMessageNotFound` | `BadRequest` (400) | “message to be replied not found” | The message to reply to was deleted or is in another chat: check reply_parameters, or set allow_sending_without_reply=True to send anyway. |
| `MessageTextIsEmpty` | `BadRequest` (400) | “message text is empty” | Pass non-empty text: after parse_mode is applied, the text must still contain at least one visible character. |
| `MessageIsTooLong` | `BadRequest` (400) | “message is too long” | Message text is limited to 4096 characters (captions to 1024) after entity parsing: send it with split=True (send_message, send_&lt;media&gt; with a caption, reply_to, answer_to), which sends several messages. |
| `CantParseEntities` | `BadRequest` (400) | “can't parse entities” | The text is not valid for parse_mode: escape &lt;, &gt; and &amp; in HTML (special characters in MarkdownV2) and close every tag; the description names the byte offset. |
| `QueryIsTooOld` | `BadRequest` (400) | “query is too old” | The callback or inline query was answered too late or more than once: answer it right away, before any slow work, and only once. |
| `WrongFileIdentifier` | `BadRequest` (400) | “wrong file identifier/http url specified” | The file_id is malformed or belongs to another bot, or Telegram could not download the URL: upload the file itself with InputFile. |
| `ButtonDataInvalid` | `BadRequest` (400) | “button_data_invalid” | callback_data must be 1-64 bytes in UTF-8: shorten it, or keep the payload elsewhere and put only a key into the button. |
| `NotEnoughRights` | `BadRequest` (400) | “not enough rights” | The bot lacks a right this call needs: make it an administrator with that right, or relax the chat's member permissions. |
| `PeerIdInvalid` | `BadRequest` (400) | “peer_id_invalid” | The chat_id is not a chat the bot can reach: take it from an update the bot received; a user must start the bot first, and the bot must be a member of a group or channel. |
| `MessageThreadNotFound` | `BadRequest` (400) | “message thread not found” | message_thread_id names no topic of this chat (deleted, or from another chat): take it from a message in the topic, or leave it out to send to the General topic. |
| `NotEnoughRightsToSend` | `BadRequest` (400) | “not enough rights to send” | The chat's permissions forbid the bot this kind of message (text, photos, ...): ask an administrator to allow it, or make the bot an administrator. |
| `NoWriteAccess` | `BadRequest` (400) | “have no write access to the chat” | The bot may not write in this chat (it is restricted, or only administrators may post): make it an administrator or lift the restriction. |
| `ChatAdminRequired` | `BadRequest` (400) | “chat_admin_required” | This call needs the bot to be an administrator of the chat: promote it with the right the method's docs name. |
| `UserIsAdministrator` | `BadRequest` (400) | “user is an administrator of the chat” | Administrators cannot be restricted or banned: demote the user first (a bot can demote only administrators it promoted). |
| `MethodForSupergroupsOnly` | `BadRequest` (400) | “method is available only in supergroups” | This method works in supergroups only, not in basic groups: upgrade the group to a supergroup and use its new chat id. |
| `ButtonUrlInvalid` | `BadRequest` (400) | “inline keyboard button url” или “button_url_invalid” | An inline button's url is not a valid link: use an absolute http://, https:// or tg:// URL without spaces. |
| `MessageIdInvalid` | `BadRequest` (400) | “message_id_invalid” | The message_id is not a message of this chat: take message ids from updates of that same chat. |
| `MessageCantBeForwarded` | `BadRequest` (400) | “can't be forwarded” | forward_message can't forward the message: it has protected content (has_protected_content of the chat or the message; the chat-wide case says so in the text), is a service message or self-destructing media, or is content the bot may not send to chat_id (photos, polls, ... without that right there). forward_messages and copy_messages answer "Messages can't be forwarded" when none of the messages can be sent. A bot may still copy protected content with copy_message (MessageCantBeCopied lists what can't be copied); otherwise send the content anew with the matching send_\* method where one exists, or give the bot that right in chat_id. |
| `NoTextToEdit` | `BadRequest` (400) | “there is no text in the message to edit” | The message has no text (a photo, a document, ...): edit its caption with edit_message_caption, or its media with edit_message_media. |
| `CaptionIsTooLong` | `BadRequest` (400) | “message caption is too long” | A caption is limited to 1024 characters after entity parsing: shorten it, or send the rest as a separate text message. |
| `FileIsTooBig` | `BadRequest` (400) | “file is too big” | getFile serves files up to 20 MB, so the bot cannot download this one from Telegram's servers: a local Bot API server (base_url=) has no such limit. |
| `FailedToGetUrlContent` | `BadRequest` (400) | “failed to get http url content” | Telegram could not download the URL passed as a file: make it publicly reachable over HTTP(S), or upload the file itself with InputFile. |
| `BotBlocked` | `Forbidden` (403) | “bot was blocked by the user” | The user blocked the bot: stop sending to them (mark them inactive) until they unblock it, which a my_chat_member update reports. |
| `BotKicked` | `Forbidden` (403) | “bot was kicked from” | The bot was removed from this chat: stop sending there until it is added back, which a my_chat_member update reports. |
| `BotNotMember` | `Forbidden` (403) | “bot is not a member of” | Add the bot to the chat first (as an administrator to post in a channel), then retry. |
| `CantInitiateConversation` | `Forbidden` (403) | “bot can't initiate conversation with a user” | Bots cannot write first: the user must open the bot and press Start (send /start) before the bot can message them. |
| `UserDeactivated` | `Forbidden` (403) | “user is deactivated” | The user's account was deleted: remove them from your recipients. |
| `CantSendToBots` | `Forbidden` (403) | “bot can't send messages to” | Bots cannot message other bots: skip chat ids of bots (User.is_bot) when sending. |
| `TerminatedByOtherGetUpdates` | `Conflict` (409) | “terminated by other getupdates request” | Another process is polling with the same token: run exactly one instance of the bot, or revoke the token in @BotFather if you do not know where the other one runs. |
| `WebhookActive` | `Conflict` (409) | “can't use getupdates method while webhook is active” | A webhook is set for this bot: call delete_webhook before long polling, or keep receiving updates through the webhook. |

Остальные именованные ошибки (945) из каталога ошибок Telegram — в [справочнике
ошибок](/reference/errors/), каждая с советом, что делать.

Различайте неудачи вызова по классу: `TelegramError` — Telegram отказал, ничего не сделано; `NetworkError` / `TimedOut`
(`TransportError`) — ответ не пришёл, вызов мог быть выполнен; `BadResponse` (`TransportError`) — ответил не Bot API, а
что-то другое; `UndecodableResult` — вызов выполнен, но его результат не декодируется (дополнение Bot API новее этого
релиза): никогда не повторяйте его, `error.raw` содержит результат как обычный JSON, так же как его возвращает
`bot.call(...)`.

## Контекст { #context }

Обработчик, middleware или обработчик ошибок, объявивший ещё один позиционный параметр, получает контекст обновления
(здесь он назван `context`; подойдёт любое имя, так как он передаётся позиционно): `context.bot`, `context.update`
(весь `Update`) и его автора — `context.user` и `context.chat` (`None`, если в обновлении их нет: у поста в канале нет
пользователя, у inline query — чата). Для функций, которые его не объявляют, ничего не создаётся, а middleware,
обработчик и обработчик ошибок одного обновления получают один и тот же объект. Аннотируйте его как `Context[Bot]`
или `Context[AsyncBot]`, чтобы типизировать `context.bot`.

```python
from tgforge.context import Context


@bot.middleware
def audit(update: Update, call_next, context: Context[Bot]) -> None:
    if context.user is not None and context.chat is not None:
        log.info("update %s from user %s in chat %s", update.update_id, context.user.id, context.chat.id)
    call_next()
```

## Состояние { #state }

Состояние принадлежит пользователю в чате: один и тот же пользователь ведёт один диалог в личных сообщениях и другой —
в группе. `context.state` — состояние этого пользователя в этом чате (`str` или `None`, если оно не задано), а
`context.data` — `dict` с его данными; работа с ними — обычные операции с атрибутом и `dict`, одинаковые в `Bot` и
`AsyncBot`; состояние и данные сохраняются один раз после завершения обработчика и не сохраняются, если он выбрасывает исключение.
Фильтр `state=` выбирает обработчик для шага: имя, список имён, `""` — без состояния, `"*"` — любое состояние.

```python
@bot.on_message(commands="order")
def new_order(message: Message, context: Context[Bot]) -> None:
    context.state = "address"
    context.data["items"] = bot.data["menu"][:1]
    bot.reply_to(message, "Where should we deliver it?")


@bot.on_message(state="address", content="text")
def address(message: Message, context: Context[Bot]) -> None:
    context.data["address"] = message.text
    context.state = None  # the dialog is over; the data stays for the next order
    discount = context.data.get("discount", 0)
    bot.reply_to(message, f"{', '.join(context.data['items'])} to {message.text}, {discount}% off")


@bot.on_message(commands="cancel", state="*")
def cancel(message: Message, context: Context[Bot]) -> None:
    context.state = None
    bot.answer_to(message, "Cancelled")
```

`bot.state(...)` даёт доступ к состоянию пользователя там, где обновления под рукой нет: в админском инструменте,
запланированной задаче, другом потоке. Передайте полученный объект (`bot.state(message)`,
`bot.state(callback_query)`) или идентификаторы (`user_id=` сам по себе — это личный чат пользователя, для группы
добавьте `chat_id=`). Его методы `get()`, `set(state)`, `clear()`, `get_data()`, `set_data(data)` и
`update_data(**values)` читают из хранилища и пишут в него сразу; в `AsyncBot` их вызывают с `await`.

```python
def give_discount(user_id: int, percent: int) -> None:
    """Called by an admin command or a scheduler."""
    bot.state(user_id=user_id).update_data(discount=percent)


give_discount(USER_ID, 10)
```

`bot.data` — обычный `dict`, общий для всех обработчиков и middleware бота; он живёт в памяти и никогда не
сохраняется: место для конфигурации, пулов соединений с базой данных и других объектов, которые не относятся к
отдельному пользователю.

```python
bot.data["menu"] = ["tea", "coffee"]
```

Если `workers=` больше 1, два обновления одного и того же пользователя в одном и том же чате, которые используют
состояние, никогда не обрабатываются одновременно: каждое захватывает внутрипроцессную блокировку для этого ключа, пока
оно не обработано (вместе с сохранением, а после ошибки — и с обработчиком ошибок), а обновления других
пользователей по-прежнему обрабатываются параллельно. В `Bot` блокировка захватывается при первом чтении
состояния (`context.state`, `context.data` или проверка `state=`); в `AsyncBot` — как только `context` передан
middleware, обработчику или обработчику ошибок либо при проверке `state=`, поэтому там уже само объявление `context`
считается использованием состояния и делает обновления одного пользователя в одном чате последовательными
(`context.state` — это атрибут, и он не может через `await` дождаться блокировки, которую держит другое обновление).
Долгую работу стоит выносить в `bot.run_in_background(...)`, который блокировок не захватывает, а обработчик, которому
нужен только пользователь, читает `message.from_user` (`callback_query.from_user`, …) вместо того, чтобы объявлять
`context`.
`bot.state(...)` блокировку не захватывает (обработчик может вызвать его для своего же пользователя): его записи идут
прямо в хранилище, и если обновление этого пользователя как раз обрабатывается и меняет `context.state` /
`context.data`, в итоге остаётся то, что сохранит это обновление. Между процессами с общим хранилищем тоже побеждает
последняя запись.

## Хранилища { #storages }

Состояние живёт в хранилище бота, `storage=` у `Bot(...)` / `AsyncBot(...)`. По умолчанию используется
`MemoryStorage()`: оно хранит состояние в памяти процесса и теряет его при перезапуске. `SqliteStorage` хранит его в файле базы данных SQLite (стандартная
библиотека, без сервера), так что перезапущенный бот продолжает диалоги; в этом файле могут быть и ваши собственные
таблицы. Оба работают с обоими ботами (`AsyncBot` выполняет SQLite в рабочем потоке). Боты никогда не закрывают
хранилище: это делает тот, кто его создал (`close()` или блок `with`).

По умолчанию срок хранения ограничен: каждое встроенное хранилище забывает состояние и данные ключа через 30 дней
после последней записи (`DEFAULT_STATE_TTL`), так что брошенные диалоги не накапливаются. `ttl=` (в секундах) задаёт
другой срок, `ttl=None` отключает его: состояние — это состояние диалога, поэтому то, что должно жить вечно, храните
в своей базе данных или передайте `ttl=None`. Закодированная запись состояния занимает не больше 1 MiB
(`DEFAULT_MAX_RECORD_SIZE`, `max_record_size=` у хранилища, `None` — без ограничения); бóльшая вызывает
`StateTooLarge` (из `tgforge.state`) ещё до какой-либо записи, так что сохранённая запись остаётся прежней.

У бота есть те же два ограничения, `state_ttl=` и `max_state_size=` у `Bot(...)` / `AsyncBot(...)`, с теми же
значениями по умолчанию и `None`, чтобы отключить каждое. Значение, заданное хранилищу, важнее значения бота, а
значение бота важнее значения по умолчанию: бот передаёт свои значения встроенному хранилищу для тех параметров,
которые хранилищу не заданы (и `MemoryStorage`, которое он создаёт по умолчанию). Поэтому боты с общим хранилищем
должны задать одинаковые значения, иначе второй вызовет `ValueError` при создании. Собственное хранилище управляет
своим сроком хранения само; `max_state_size=` к нему всё равно применяется.

```python
from tgforge.state import SqliteStorage

storage = SqliteStorage("bot_state.sqlite3", ttl=7 * 24 * 3600)  # forget dialogs untouched for 7 days
shop_bot = Bot(TOKEN, storage=storage, max_state_size=64 * 1024)  # the storage's ttl=, the bot's size limit
```

Для Redis нужен extra, `pip install "tgforge[redis]"`, и он вынесен в отдельный модуль: `RedisStorage` принимает
клиент `redis.Redis` (оба бота; `AsyncBot` выполняет его в рабочем потоке), `AsyncRedisStorage` — клиент
`redis.asyncio.Redis` (только `AsyncBot`). Ключи по истечении срока удаляет сам Redis (`SET … PX`).

```python
import redis
import redis.asyncio

from tgforge.state.redis import AsyncRedisStorage, RedisStorage

redis_bot = Bot(TOKEN, storage=RedisStorage(redis.Redis(host="localhost"), ttl=24 * 3600))
async_redis_bot = AsyncBot(TOKEN, storage=AsyncRedisStorage(redis.asyncio.Redis(), prefix="shop:"))
```

Несколько ботов могут использовать одно хранилище (один файл SQLite, одну базу Redis): каждый ключ начинается с id бота,
то есть части токена до `:`, поэтому их диалоги никогда не смешиваются. Токен, у которого на этом месте нет целого
числа, приводит к `ValueError` при создании бота. В Redis ключ выглядит как `tgforge:<bot id>:<chat id>:<user id>`:
id бота берётся из токена и никогда не меняется, в отличие от username бота; `prefix=` заменяет только `tgforge:`,
id бота остаётся.

В Redis нет ограничения памяти для отдельного префикса ключей: ограничьте память всего сервера через `maxmemory` и
задайте `maxmemory-policy noeviction`, тогда заполненный сервер отказывает в записи (запись вызывает ошибку), а не
молча выбрасывает диалоги. Если пользователь Redis в проекте ограничен шаблоном ключей ACL, шаблон должен охватывать
префикс, например `~tgforge:*` (или задайте `prefix=` под шаблон).

Собственное хранилище — это три метода, работающих с байтами: `get(key)`, `set(key, value)` и `delete(key)` (`async def` для
`AsyncBot`); формат записи и ключ определяет tgforge (`tgforge.state.Storage` / `AsyncStorage`).

## Long polling { #long-polling }

```python
bot.run_polling()
```

`run_polling()` работает, пока не будет вызван `bot.stop_polling()` (из обработчика или другого потока) или пока не
нажмут Ctrl+C. Он запрашивает у Telegram только те типы обновлений, для которых есть обработчики (`allowed_updates=`,
чтобы выбрать самостоятельно), повторяет запросы после сетевых сбоев и ответов `429` / `5xx` с нарастающей задержкой, а
при неверном токене (`Unauthorized`) или втором запущенном экземпляре (`Conflict`) останавливается с ошибкой. Обновления
обрабатываются одновременно в `workers=2` потоках (`workers=1` — по одному); остановка дожидается обработчиков, которые
как раз выполняются, и подтверждает обработанные обновления, так что ни одно не будет доставлено дважды. В Windows
Ctrl+C во время запроса long poll срабатывает, когда запрос возвращается, — в пределах `timeout` опрашивания (по
умолчанию 10 с); в Linux и macOS — сразу.

`bot.health()` показывает, живо ли опрашивание (`running`, `last_poll_at`, `age`, `healthy`: по умолчанию — был ли
ответ на `getUpdates` за последние `2 * (timeout + 30)` секунд). `run_polling(health_port=8080)` ещё и отдаёт его по
адресу `GET /health` (200 `ok <age>`, иначе 503 `stale <age>`; больше ничего, никакого токена) на `127.0.0.1` — этого
достаточно для `healthcheck` Docker, который выполняется внутри контейнера. В slim-образах нет `curl`; проверяйте
Python:

```yaml
services:
  bot:
    build: .
    restart: always
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/health', timeout=5)"]
      interval: 30s
      timeout: 10s
      retries: 3
```

Никогда не публикуйте порт health; `health_host="0.0.0.0"` — только для проверки из другого контейнера в его сети.

## AsyncBot { #asyncbot }

То же самое с обработчиками, middleware и обработчиком ошибок на `async def` и с `await`; `workers` — это задачи.

```python
import asyncio

from tgforge import AsyncBot
from tgforge.types import Message


async def main() -> None:
    async with AsyncBot(TOKEN) as bot:

        @bot.on_message(commands="start")
        async def start(message: Message) -> None:
            await bot.reply_to(message, "Hi!")

        @bot.on_message(content="photo")
        async def photo(message: Message) -> None:
            await bot.answer_to(message, "Nice photo", disable_notification=True)

        await bot.run_polling(workers=8)


asyncio.run(main())
```

## Вебхук { #webhook }

`run_webhook(url)` обслуживает вебхук средствами стандартной библиотеки и рассчитан на работу за обратным прокси
(nginx, Caddy), который терминирует HTTPS: по умолчанию он слушает `127.0.0.1:8080`, вызывает `setWebhook` со
случайным секретным токеном и типами обновлений, для которых есть обработчики, и отклоняет запросы без этого секрета.
`stop_webhook()` останавливает его так же корректно, как и polling. В `AsyncBot` его вызывают с `await`.

Открытый наружу порт держите за прокси, также с `host="0.0.0.0"` или `ssl_context=`: собственные ограничения сервера
(не больше 150 соединений с одного адреса клиента и 200 всего, 5 с на строку запроса и заголовки) делают поток
медленных соединений легче переносимым, но не безвредным. Когда все его соединения заняты, он пишет предупреждение в
лог.

```python
bot.run_webhook("https://bot.example.com/telegram", port=8080)
```

Если вы используете веб-фреймворк, проверьте заголовок с секретом и передайте тело запроса в `process_update` (с `await` в
`AsyncBot`), который запускает middleware, обработчики и обработчик ошибок для этого обновления:

```python
from tgforge.webhook import SECRET_TOKEN_HEADER, check_secret_token


def telegram_view(headers: dict[str, str], body: bytes) -> int:
    """The view of POST /telegram in your framework; returns the HTTP status."""
    if not check_secret_token(headers.get(SECRET_TOKEN_HEADER), SECRET):
        return 403
    bot.process_update(body)
    return 200
```

Вебхук устанавливается один раз: `bot.set_webhook(url, secret_token=SECRET)`.
