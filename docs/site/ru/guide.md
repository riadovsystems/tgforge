# Как писать Telegram-ботов с tgforge { #writing-telegram-bots-with-tgforge }

Руководство для ИИ-агентов (и людей), которые пишут бота **с помощью** tgforge. Оно поставляется внутри пакета, поэтому
соответствует установленной версии: `python -m tgforge agents` выводит его, а `python -m tgforge agents -o AGENTS.md`
записывает в проект бота (как есть, в UTF-8; `>` оболочки может изменить кодировку, как это делает Windows PowerShell
5.1). Каждый список ниже сгенерирован из установленного кода, а блоки кода запускаются собственными тестами tgforge.

## Модель работы { #the-mental-model }

- **Один объект `bot`.** `Bot` синхронный: обработчики — обычные функции `def`, и выполняются они в рабочих потоках.
  `AsyncBot` асинхронный: обработчики — `async def`, и каждый вызов делается с `await`. У обоих одинаковые имена и
  параметры; для каждого бота выберите один из них.
- **Имена — из Bot API, в snake_case.** `sendMessage` → `bot.send_message`, параметры точно как в
  [документации Bot API](https://core.telegram.org/bots/api); переименовано только то, что конфликтует с Python
  (`from` → `from_user`). Сначала
  идёт адресат, потом содержимое, оба позиционно; всё остальное передаётся только по имени:
  `bot.send_message(42, "Hi", disable_notification=True)`, `bot.ban_chat_member(chat_id, user_id)`. У метода с
  `inline_message_id` содержимое идёт первым: `bot.edit_message_text("New", chat_id, message_id)` или
  `bot.edit_message_text("New", inline_message_id=id)`; ответ тоже позиционный:
  `bot.answer_callback_query(callback_query.id, "Done")`.
- **Полученные объекты — это обычные типизированные данные.** У `Message`, `CallbackQuery` и остальных есть поля, но
  нет методов. Чтобы что-то сделать с таким объектом, вызовите бота: **метод-сокращение** принимает полученный объект
  и берёт из него идентификатор чата, сообщения или запроса (`bot.reply_to(message, "Hi")`,
  `bot.answer_callback(callback_query, text="Done")`, `bot.edit_text(message, text=…)`).
- **Обработчики — это декораторы, а фильтры — их именованные аргументы.** `@bot.on_message(commands="start")`,
  `@bot.on_callback_query(prefix="order:")`. Обработчики одного типа перебираются в порядке регистрации; обновление
  обрабатывает первый, у которого сработали все фильтры. Обработчик принимает содержимое обновления (`message`,
  `callback_query`, …) и при необходимости второй позиционный параметр — `context` (`context.state`, `context.data`,
  `context.user`, `context.chat`, `context.bot`).
- **Удобства включены по умолчанию**, и каждое из них можно выключить: бот отвечает на callback query после
  завершения обработчика, методы-сокращения редактирования игнорируют ошибку «message is not modified», альбом
  приходит одним обновлением, а запросы, упёршиеся во flood-ограничение, повторяются.

## Полный бот { #a-complete-bot }

Поместите обработчики в функцию, которая принимает бота, а настоящего бота создавайте в блоке `__main__`. Тогда тесты
передадут той же функции `MockBot` (см. «Тестирование»).

```python
"""Support bot: /start shows two buttons; "Ask a question" starts a one-step dialog."""

import os

from tgforge import Bot
from tgforge.context import Context
from tgforge.types import CallbackQuery, Message
from tgforge.utils.keyboards import button, inline_keyboard


def register(bot: Bot) -> None:
    @bot.on_message(commands="start")
    def start(message: Message) -> None:
        keyboard = inline_keyboard([button("Ask a question", data="ask"), button("Opening hours", data="hours")])
        bot.reply_to(message, "Hi! How can I help?", reply_markup=keyboard)

    @bot.on_callback_query(data="hours")
    def hours(callback_query: CallbackQuery) -> None:
        bot.answer_callback(callback_query, text="Mon-Fri, 9:00-18:00", show_alert=True)

    @bot.on_callback_query(data="ask")
    def ask(callback_query: CallbackQuery, context: Context[Bot]) -> None:
        context.state = "question"
        if callback_query.message is not None:
            bot.edit_text(callback_query.message, text="Send your question in one message.")
        # no answer_callback(...): the bot answers the query after the handler

    @bot.on_message(commands="cancel", state="*")  # before `question`: the first match wins
    def cancel(message: Message, context: Context[Bot]) -> None:
        context.state = None
        bot.answer_to(message, "Cancelled.")

    @bot.on_message(state="question", content="text")
    def question(message: Message, context: Context[Bot]) -> None:
        context.state = None  # the dialog is over
        context.data["last_question"] = message.text
        bot.reply_to(message, "Thanks! We answer within a day.")


if __name__ == "__main__":
    bot = Bot(os.environ["BOT_TOKEN"])
    register(bot)
    bot.run_polling()
```

`run_polling()` работает до Ctrl+C или до `bot.stop_polling()` (в Windows Ctrl+C во время запроса long poll срабатывает,
когда запрос возвращается, — в пределах `timeout` опрашивания, по умолчанию 10 с; в Linux и macOS — сразу);
`run_webhook(url)` обслуживает вебхук за обратным прокси, а `bot.process_update(body)` передаёт обработчикам одно
обновление, полученное вашим собственным веб-фреймворком. Большой бот разносит обработчики по модулям с помощью
`tgforge.router.Router` (те же декораторы) и `bot.include(router)`; обработчики роутера обращаются к боту через
`context.bot`. Открытый наружу порт `run_webhook` держите за прокси: собственные ограничения сервера (150 соединений с
одного адреса клиента, 5 с на заголовки запроса) делают поток медленных соединений дешевле, но не безвредным.

## Обработчики и фильтры { #handlers-and-filters }

Должны сработать все заданные фильтры; список означает любое из его значений. Неверное значение
(`chat_type="privat"`) вызывает ошибку уже при выполнении декоратора, а не при получении обновления. Для условия,
которое не покрывает ни один фильтр, используйте `func=`.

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

Каждый декоратор принимает только те фильтры, которые имеют смысл для его типа:

| Decorators | Filters |
|---|---|
| `on_message`, `on_edited_message`, `on_channel_post`, `on_edited_channel_post`, `on_business_message`, `on_edited_business_message`, `on_guest_message` | `chat_type=`, `content=`, `commands=`, `text=`, `regexp=`, `state=`, `admin_only=`, `func=`, `throttle=` |
| `on_business_connection`, `on_chosen_inline_result`, `on_shared_widget_query`, `on_shipping_query`, `on_pre_checkout_query`, `on_purchased_paid_media`, `on_poll_answer`, `on_managed_bot`, `on_subscription` | `state=`, `func=`, `throttle=` |
| `on_deleted_business_messages`, `on_message_reaction_count`, `on_chat_boost`, `on_removed_chat_boost`, `on_stopped_message_generation` | `chat_type=`, `func=` |
| `on_message_reaction`, `on_inline_query`, `on_widget_query`, `on_my_chat_member`, `on_chat_member`, `on_chat_join_request` | `chat_type=`, `state=`, `func=`, `throttle=` |
| `on_callback_query` | `chat_type=`, `data=`, `prefix=`, `state=`, `admin_only=`, `func=`, `throttle=` |
| `on_poll` | `func=` |

Необязательные поля равны `None`, если их нет: `message.text` у фото, `message.from_user` в канале,
`callback_query.message` у старого сообщения. Проверяйте их перед использованием; типы показывают, какие поля могут
быть `None`.

## Состояние { #state }

`context.state` (`str` или `None`) и `context.data` (`dict`) принадлежат пользователю, от которого пришло обновление,
в этом чате; они сохраняются после завершения обработчика (но не тогда, когда он выбрасывает исключение), а с
состоянием сверяется фильтр `state=`: имя, список имён, `""` — без состояния, `"*"` — любое. Вне обработчика
`bot.state(user_id=…)` (`.get()`, `.set(...)`, `.clear()`, `.get_data()`, `.update_data(...)`) читает из хранилища и
пишет в него напрямую. По умолчанию состояние живёт в памяти; `storage=SqliteStorage("bot.sqlite3")` (из
`tgforge.state`) сохраняет диалоги между перезапусками. Ключ удаляется через 30 дней после последней записи, а запись
занимает не больше 1 MiB (бóльшая вызывает `StateTooLarge`): это меняют `state_ttl=` / `max_state_size=` бота,
`ttl=` / `max_record_size=` хранилища важнее их, `None` отключает каждое. Ключи `RedisStorage` (`tgforge.state.redis`)
выглядят как `tgforge:<bot id>:<chat id>:<user id>`; память Redis ограничивают через `maxmemory` сервера и
`maxmemory-policy noeviction`. `bot.data` — обычный `dict` для объектов, общих для всего бота
(конфигурация, пул соединений с базой данных); он никогда не сохраняется.

## Клавиатуры и HTML { #keyboards-and-html }

`tgforge.utils.keyboards` строит клавиатуры: `button(text, data=…)` (или `url=`, …), `inline_keyboard(buttons,
columns=…)`, `reply_keyboard(...)`, `pagination(page, pages, prefix=…)` и `page_of(items, page, per_page=…)`.
Callback `data` занимает не больше 64 байт: храните в нём идентификаторы (`"order:42"`) и получайте их обратно через
`prefix=`. `tgforge.utils.html` экранирует текст пользователя и строит разметку для `parse_mode="HTML"`.

```python
from tgforge.types import InlineKeyboardMarkup
from tgforge.utils import html
from tgforge.utils.keyboards import page_of, pagination

ORDERS = list(range(1, 12))  # order numbers, from your database
PER_PAGE = 4
PAGES = (len(ORDERS) + PER_PAGE - 1) // PER_PAGE


def orders_page(page: int) -> InlineKeyboardMarkup:
    numbers = page_of(ORDERS, page, per_page=PER_PAGE)
    rows = [[button(f"Order #{number}", data=f"order:{number}")] for number in numbers]
    return inline_keyboard([*rows, pagination(page, PAGES, prefix="orders:")])


def register_orders(bot: Bot) -> None:
    @bot.on_message(commands="orders")
    def orders(message: Message) -> None:
        name = message.from_user.first_name if message.from_user else "there"
        text = html.join(["Hi, ", html.bold(name), "! Your orders:"])  # the name is escaped
        bot.reply_to(message, text, parse_mode="HTML", reply_markup=orders_page(1))

    @bot.on_callback_query(prefix="orders:")
    def turn_page(callback_query: CallbackQuery) -> None:
        page = int((callback_query.data or "orders:1").removeprefix("orders:"))
        if callback_query.message is not None:  # the same page again: "not modified", ignored
            bot.edit_text(callback_query.message, text=f"Page {page}", reply_markup=orders_page(page))
```

## Ошибки { #errors }

Ответ Telegram с ошибкой выбрасывает исключение — подкласс `TelegramError` (`tgforge.errors`) по коду ошибки
(`BadRequest`, `Forbidden`, …); у ответов, которые боты получают чаще всего, есть собственный класс, и его сообщение
об ошибке заканчивается советом, что делать. Перехватывайте класс и никогда не сравнивайте текст сообщения об
ошибке. Исключение в обработчике попадает в `@bot.on_error` (`(error, update)` или `(error, update, context)`), и
обработка обновлений продолжается; если обработчика ошибок нет, исключение пишется в лог.

```python
import logging

from tgforge.errors import BotBlocked, ChatNotFound
from tgforge.types import Update

log = logging.getLogger("support_bot")


def notify(bot: Bot, chat_id: int, text: str) -> bool:
    """Tell one customer that their order changed; False when the chat can no longer get messages.

    For many chats at once, use bot.broadcast(...) (see "Long texts, mass sends, albums, throttling").
    """
    try:
        bot.send_message(chat_id, text)
    except (BotBlocked, ChatNotFound):
        return False  # drop this subscriber
    return True


def register_errors(bot: Bot) -> None:
    @bot.on_error
    def on_error(error: Exception, update: Update | None) -> None:
        if isinstance(error, BotBlocked):
            return  # the user blocked the bot: nothing to tell them
        log.error("update %s failed", update.update_id if update else None, exc_info=error)
```

| Error | Base | Telegram says | What to do |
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
| `ButtonUrlInvalid` | `BadRequest` (400) | “inline keyboard button url” or “button_url_invalid” | An inline button's url is not a valid link: use an absolute http://, https:// or tg:// URL without spaces. |
| `MessageIdInvalid` | `BadRequest` (400) | “message_id_invalid” | The message_id is not a message of this chat: take message ids from updates of that same chat. |
| `MessageCantBeForwarded` | `BadRequest` (400) | “can't be forwarded” | The message has protected content or is a service message, so it cannot be forwarded or copied: send its content as a new message instead. |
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
| `BotsCantSendScheduledMessages` | `BadRequest` (400) | “bots can't send scheduled messages” | Bots cannot schedule messages: keep the schedule on your side (a job queue, cron or asyncio timer) and send the message when it is due. |
| `CantAddLocalMessageWithSpecifiedContent` | `BadRequest` (400) | “can't add a local message with the specified content” | This kind of content cannot be stored as a local message (one kept by the Bot API server's tdlib, never delivered): use text or common media for it, or deliver the message with the matching send_\* method. |
| `CantAddLocalMessageWithoutContent` | `BadRequest` (400) | “can't add local message without content” | tdlib was asked to add a local message (one stored by the Bot API server's tdlib only, never delivered) with no content: give it its content, as text or media; the regular send_\* methods never create local messages. |
| `CantCopyMessage` | `BadRequest` (400) | “can't copy message” | Telegram does not allow this message to be copied: service messages, paid media, giveaways, giveaway winners, invoices and widget messages never are; check the kind of the Message before calling copy_message, or send its content anew with the matching send_\* method. |
| `CantCopyMessageContent` | `BadRequest` (400) | “can't copy message content” | The message was found but its content cannot be duplicated, as a quiz poll whose correct_option_ids are not known to the bot (it did not send the quiz): rebuild such a quiz with send_poll instead of copying it. |
| `CantEditMessageWithoutNewContent` | `BadRequest` (400) | “can't edit message without new content” | An edit of an inline or business message carried no new content: edit_message_text needs the new text; to change only the keyboard, call edit_message_reply_markup instead. |
| `CantFindEndOf` | `CantParseEntities` (400) | “can't parse entities: can't find end of” or “can't find end of” | A bold, italic, code or other entity opened in the text is never closed: add its closing mark (in MarkdownV2 the same character again), or escape the opening one if it was meant literally. |
| `CantFindEndOfUrlAtByteOffset` | `CantParseEntities` (400) | “can't parse entities: can't find end of a url at byte offset” or “can't find end of a url at byte offset” | A MarkdownV2 link, [text] and then (url), is missing its closing parenthesis: close it, and escape ")" and "\\" inside the URL with a backslash. |
| `CantFindEndOfEntityStartingAtByteOffset` | `CantParseEntities` (400) | “can't parse entities: can't find end of the entity starting at byte offset” or “can't find end of the entity starting at byte offset” | A legacy Markdown entity (\*, _, \` or [) is never closed: close it, or switch to parse_mode="MarkdownV2" or "HTML", where escaping is well defined. |
| `CantFindEndTagCorrespondingToStartTag` | `CantParseEntities` (400) | “can't parse entities: can't find end tag corresponding to start tag” or “can't find end tag corresponding to start tag” | An HTML tag opened in the text has no closing tag: close every &lt;b&gt;, &lt;i&gt;, &lt;a&gt;, ... in the reverse order of opening, or escape "&lt;" as &amp;lt; where it is plain text. |
| `CantFindMessageToCopy` | `BadRequest` (400) | “can't find message to copy” | The message to copy was no longer there when the copy was made, most likely deleted at that moment: treat it like a deleted message and skip it, as no retry can bring it back. |
| `CantForceVideoProcessing` | `BadRequest` (400) | “can't force video processing” | Waiting for a video to be processed before posting is a scheduling option of user accounts: a bot sends the video right away, without any scheduling state. |
| `CantForwardMessagesToSpecificMessageThread` | `BadRequest` (400) | “can't forward messages to a specific message thread” | message_thread_id was given for a chat where forwarding into a thread is not possible: pass it only for a topic of a forum supergroup or of a bot's private chat with topics, and leave it out for any other chat. |
| `CantForwardScheduledMessages` | `BadRequest` (400) | “can't forward scheduled messages” | A message of message_ids is a scheduled one, not posted yet: only sent messages can be forwarded, so forward it after it is posted, with the id of the posted message. |
| `CantScheduleMessagesInChannelDirectMessagesChats` | `BadRequest` (400) | “can't schedule messages in channel direct messages chats” | Messages to a channel's direct messages chat cannot be scheduled: send them at once, with direct_messages_topic_id naming the topic. |
| `CantSchedulePaidMessages` | `BadRequest` (400) | “can't schedule paid messages” | A message that costs Stars to send cannot be scheduled: send it when it is due, paying its price then. |
| `CantScheduledTillOnlineMessagesInChatWithSelf` | `BadRequest` (400) | “can't scheduled till online messages in chat with self” | "Send when online" has no meaning in a chat with oneself, and bots cannot schedule anyway: drop the scheduling and send the message directly. |
| `CantSendMessageWithoutContent` | `BadRequest` (400) | “can't send message without content” | The send request carried no content at all: fill the method's content parameter (the text of send_message, the file of send_photo, ...) with a real value, not None. |
| `CantSendScheduledLiveLocationMessages` | `BadRequest` (400) | “can't send scheduled live location messages” | A live location cannot be scheduled: send it when sharing should start, with live_period, then move it with edit_message_live_location. |
| `CantSendScheduledSelfDestructingMessages` | `BadRequest` (400) | “can't send scheduled self-destructing messages” | A self-destructing (view-once or timed) message cannot be scheduled: send it at the moment it is meant to be viewed. |
| `CantUnpinAllMessages` | `BadRequest` (400) | “can't unpin all messages” | Telegram refused to unpin every message of this chat or topic at once: unpin them one by one with unpin_chat_message and a message_id, after checking that the bot may pin messages there. |
| `CantUseForwardedMessage` | `BadRequest` (400) | “can't use forwarded message” | A forwarded message was given where Telegram accepts only a copy: use copy_message instead of forward_message for this target, or send the content anew with the matching send_\* method. |
| `CantUseMessageEffectsInChat` | `BadRequest` (400) | “can't use message effects in the chat” | message_effect_id works in private chats only: leave it out when sending to groups, supergroups and channels. |
| `CantUseMessageEffectsInMethod` | `BadRequest` (400) | “can't use message effects in the method” | This method cannot attach a message effect (forwards and copies keep none of their own): send the content with a send_\* method that takes message_effect_id, or drop the effect. |
| `DataInvalid` | `BadRequest` (400) | “data_invalid” | Telegram's servers rejected data the request refers to (DATA_INVALID), as a message that is no longer valid there: take message ids from a recent update of the same chat rather than stored ones. |
| `EmptyAttributeNameInTag` | `CantParseEntities` (400) | “can't parse entities: empty attribute name in the tag” or “empty attribute name in the tag” | An HTML tag has an attribute without a name (such as a stray "=" or quote): write attributes as name="value", e.g. &lt;a href="https://example.com"&gt;. |
| `EntityBeginningAtUtf16Offset` | `BadRequest` (400) | “entity beginning at utf-16 offset” | An entity of entities= ends past the end of the text or inside a character: offset and length count UTF-16 code units (a character outside the BMP, as most emoji, counts 2), so measure with len(text.encode("utf-16-le")) // 2, not len(text). |
| `EntityBeginsAfterEndOfTextAtUtf16Offset` | `BadRequest` (400) | “entity begins after the end of the text at utf-16 offset” | An entity's offset lies beyond the end of the text: entities= must describe the text sent with them, so rebuild them whenever the text is trimmed, translated or otherwise changed. |
| `EntityBeginsInMiddleOfUtf16SymbolAtByteOffset` | `BadRequest` (400) | “entity begins in a middle of a utf-16 symbol at byte offset” | An entity starts between the two halves of a surrogate pair (an emoji or another character outside the BMP): convert a Python str index to UTF-16 code units before using it as offset. |
| `EntityBoundsInvalid` | `BadRequest` (400) | “entity_bounds_invalid” | Telegram's servers rejected the bounds of the entities (ENTITY_BOUNDS_INVALID): an entity is empty or does not fit the text as sent; recompute offset and length in UTF-16 units after the final edit of the text. |
| `InputMessageContentMustBeNonEmpty` | `BadRequest` (400) | “input message content must be non-empty” | An input_message_content is missing where one is required: give every inline query result or prepared message that needs it an InputTextMessageContent or another InputMessageContent. |
| `InputMessageContentTypeMustBeInputMessageTextOr` | `BadRequest` (400) | “input message content type must be inputmessagetext or inputmessagerichmessage” | Editing the text of an inline or business message accepts only new text (or a rich message): replace media with edit_message_media and change a caption with edit_message_caption. |
| `InvalidCustomEmojiIdentifierSpecified` | `CantParseEntities` (400) | “can't parse entities: invalid custom emoji identifier specified” or “invalid custom emoji identifier specified” | The custom emoji id is not a number Telegram knows: take custom_emoji_id from a received message entity or a sticker of a custom emoji set, as a string of digits. |
| `InvalidMediaTimestampSpecified` | `BadRequest` (400) | “invalid media timestamp specified” | A media timestamp entity (a link to a moment of the replied video or audio) has a negative time: send back the entities of a received message unchanged, and build new ones only of the MessageEntity types the Bot API documents. |
| `InvalidMessageContentSelfDestructTimeSpecified` | `BadRequest` (400) | “invalid message content self-destruct time specified” | The self-destruct timer of the media is outside what Telegram accepts (view once, or a few seconds up to a minute, in private chats): send the media without a timer. |
| `InvalidMessageIdentifier` | `BadRequest` (400) | “invalid message identifier” | message_id is not an identifier any sent message can have (zero, negative, or out of range): pass the int Message.message_id of a message of that chat, never an update_id or a value computed by hand. |
| `InvalidMessageRepeatPeriodSpecified` | `BadRequest` (400) | “invalid message repeat period specified” | The repeat period of a scheduled message is not one Telegram offers; bots cannot schedule at all, so send each repetition from a periodic job of your own. |
| `InvalidMessageSpecified` | `BadRequest` (400) | “invalid message specified” | The message named cannot be used here: it is not yet a delivered message of that chat (still being sent, scheduled, or failed); pass the message_id Telegram returned when the message was sent. |
| `InvalidPriceForPaidMessageSpecified` | `BadRequest` (400) | “invalid price for paid message specified” | The number of Stars paid to send a message is negative or above Telegram's limit: bots pay for broadcasts only through allow_paid_broadcast, never with a price of their own. |
| `InvalidPriceForPaidMessagesSpecified` | `BadRequest` (400) | “invalid price for paid messages specified” | The Stars paid for several messages sent at once (an album, many forwards) do not make a valid total for that count: send fewer messages per call. |
| `InvalidSendDateSpecified` | `BadRequest` (400) | “invalid send date specified” | The date of a delayed send is not a valid Unix time: pass whole seconds since the epoch; ordinary messages of a bot cannot be delayed, only a suggested post's send_date can be set. |
| `InvalidTgEmojiOrTgTimeUrlSpecified` | `CantParseEntities` (400) | “can't parse entities: invalid tg://emoji or tg://time url specified” or “invalid tg://emoji or tg://time url specified” | A tg://emoji or tg://time link is malformed: after "!", [text] and "(", write tg://emoji?id= and the custom_emoji_id, or tg://time?unix= and a Unix time (with &amp;format= and a format if needed), as valid numbers. |
| `IsReservedAndMustBeEscapedWithPreceding` | `CantParseEntities` (400) | “can't parse entities: …is reserved and must be escaped with the preceding '\\” or “is reserved and must be escaped with the preceding '\\” | In MarkdownV2 the characters _\*[]\()~\`&gt;#+-=\|{}.! must be escaped with "\\" when they are plain text: escape them (a helper over the text), or use parse_mode="HTML". |
| `LinkPreviewUrlMustBeEncodedInUtf8` | `BadRequest` (400) | “link preview url must be encoded in utf-8” | link_preview_options.url is not valid UTF-8: pass it as a properly decoded str, or leave url out to preview the first link found in the text. |
| `MessageCantBeUsedInMethod` | `BadRequest` (400) | “message can't be used in the method” | The message exists but is not of a kind this method works on (a service message where content is needed, for one): call the method only for the messages its Bot API description names. |
| `MessageIdentifiersMustBeInStrictlyIncreasingOrder` | `BadRequest` (400) | “message identifiers must be in a strictly increasing order” | message_ids of forward_messages / copy_messages must be sorted ascending without repeats: pass sorted(set(ids)), which also keeps the messages in the order they were sent. |
| `MessageIsTooOldToBeReSentAutomatically` | `BadRequest` (400) | “message is too old to be re-sent automatically” | tdlib refused to re-send a failed message because it failed too long ago: send the content anew with the matching send_\* method rather than relying on an automatic resend. |
| `MessageNotFound` | `BadRequest` (400) | “message not found” | set_game_score / get_game_high_scores got a chat_id and message_id naming no message the bot can see: pass the ids of the game message the bot sent, or inline_message_id for a game sent in inline mode. |
| `MessageToCopyNotFound` | `BadRequest` (400) | “message to copy not found” | copy_message / copy_messages found no message_id in from_chat_id: ids are counted per chat, so pass the chat the message was sent in as from_chat_id; the message may also have been deleted since the bot saw it. |
| `MessageToDeleteReactionsNotFound` | `BadRequest` (400) | “message to delete reactions not found” | delete_message_reaction / delete_all_message_reactions found no message_id in chat_id: the message was deleted or belongs to another chat; nothing is left to remove, so this can usually be ignored. |
| `MessageToForwardNotFound` | `BadRequest` (400) | “message to forward not found” | forward_message / forward_messages found no message_id in from_chat_id: take the id and from_chat_id from the same Message (message.chat.id, message.message_id); in a private chat the user may have deleted it. |
| `MessageToReactNotFound` | `BadRequest` (400) | “message to react not found” | set_message_reaction found no message_id in chat_id: react only to messages of that chat the bot has seen in an update; a deleted message or one of another chat gives this error. |
| `MessageToUnpinNotFound` | `BadRequest` (400) | “message to unpin not found” | unpin_chat_message got a message_id that is no message of chat_id (deleted, or of another chat): leave message_id out to unpin the most recent pinned message, or take it from Chat.pinned_message. |
| `MessageWasNotForwarded` | `BadRequest` (400) | “message was not forwarded” | Telegram's servers accepted the forward but sent back no new message for it, as when the source message was deleted or became unavailable at that moment: check that it still exists in from_chat_id before forwarding again. |
| `MessageWasNotSent` | `BadRequest` (400) | “message was not sent” | Telegram answered the send without the new message, so it did not go out: retry once; if it repeats, the content is filtered in that chat (its rules, slow mode, the bot's rights). |
| `MessageIdsEmpty` | `BadRequest` (400) | “message_ids_empty” | Telegram's servers got no message to act on (MESSAGE_IDS_EMPTY): every id of message_ids was skipped as deleted, missing from from_chat_id or not forwardable; check the ids against that chat before sending them. |
| `MessageTooLong` | `BadRequest` (400) | “message_too_long” | Telegram's servers found the text too long (MESSAGE_TOO_LONG) in a request not checked before sending, such as an album's caption: shorten it, or send the rest as a separate message. |
| `MessageEntityPreCodeLanguageMustBeEncodedInUtf8` | `BadRequest` (400) | “messageentityprecode.language must be encoded in utf-8” | The language of a "pre" entity is not valid UTF-8 (a lone surrogate, or bytes decoded with errors="surrogateescape"): pass a clean str such as "python". |
| `MessageEntityTextUrlUrlMustBeEncodedInUtf8` | `BadRequest` (400) | “messageentitytexturl.url must be encoded in utf-8” | The url of a "text_link" entity is not valid UTF-8: decode it properly before sending, and percent-encode the characters a URL should not carry raw. |
| `MessagesCanBeScheduledTillOnlineOnlyInPrivateChats` | `BadRequest` (400) | “messages can be scheduled till online only in private chats” | "Send when online" waits for one user, so it exists in private chats only: send to groups and channels immediately. |
| `MsgIdInvalid` | `BadRequest` (400) | “msg_id_invalid” | Telegram's servers rejected a message identifier of the request (MSG_ID_INVALID): the id names no message of that chat as the server sees it; never reuse a message_id across chats or after the message was deleted. |
| `ParseModeMustBeNonEmpty` | `BadRequest` (400) | “parse mode must be non-empty” | The text reached Telegram's parser without a parse mode: pass parse_mode="HTML", "MarkdownV2" or "Markdown", or leave it out and give the formatting as entities instead. |
| `QuoteTextInvalid` | `BadRequest` (400) | “quote_text_invalid” | reply_parameters.quote is not part of the message replied to: copy it exactly from that message's text (as shown, after entity parsing), with quote_position as its UTF-16 offset. |
| `ReceiveEntityWithIncorrectLength` | `BadRequest` (400) | “receive an entity with incorrect length” | An entity of entities= has a negative length, or one over 1000000: give each entity its length in UTF-16 code units, within the text. |
| `ReceiveEntityWithIncorrectOffset` | `BadRequest` (400) | “receive an entity with incorrect offset” | An entity of entities= has a negative offset, or one over 1000000: offsets count UTF-16 code units from the start of the text, the first character being 0. |
| `RepeatedScheduledMessagesArentSupported` | `BadRequest` (400) | “repeated scheduled messages aren't supported” | Repeating scheduled messages are not supported for this chat or sender: send every occurrence yourself from a periodic job. |
| `ReplyMarkupIsTooLong` | `BadRequest` (400) | “reply markup is too long” | The keyboard exceeds the size Telegram accepts for reply_markup: use fewer buttons and shorter texts and callback_data, or show it in pages with pagination(). |
| `ReplyMarkupInvalid` | `BadRequest` (400) | “reply_markup_invalid” | Telegram's servers rejected reply_markup (REPLY_MARKUP_INVALID): an empty keyboard or row, or a button this chat or method cannot have (request_contact in a group, a reply keyboard on an inline message); check every button. |
| `ReplyToMonoforumPeerInvalid` | `BadRequest` (400) | “reply_to_monoforum_peer_invalid” | The replied message belongs to another topic of the channel's direct messages chat: reply only to messages of the same direct_messages_topic_id, or leave reply_parameters out. |
| `ScheduleTooMuch` | `BadRequest` (400) | “schedule_too_much” | The chat already holds as many scheduled messages as Telegram allows (SCHEDULE_TOO_MUCH): let some go out or delete them before scheduling more. |
| `SendDateIsTooFarInFuture` | `BadRequest` (400) | “send date is too far in the future” | The send date lies further ahead than Telegram keeps scheduled messages: choose a nearer date, or hold the message in your own queue until closer to the time. |
| `SendAsPeerInvalid` | `BadRequest` (400) | “send_as_peer_invalid” | The identity the message is sent as (SEND_AS_PEER_INVALID) may not post in this chat: a bot posts as itself, or as the channel in a channel, so drop any other sender. |
| `TagSpanMustHaveClassTgSpoilerAtByteOffset` | `CantParseEntities` (400) | “can't parse entities: tag "span" must have class "tg-spoiler" at byte offset” or “tag "span" must have class "tg-spoiler" at byte offset” | HTML &lt;span&gt; is accepted only as a spoiler: write &lt;span class="tg-spoiler"&gt;...&lt;/span&gt; or &lt;tg-spoiler&gt;...&lt;/tg-spoiler&gt;, and escape any other "&lt;". |
| `TextContainsInvalidUnicodeCharactersAfterDecoding` | `CantParseEntities` (400) | “can't parse entities: text contains invalid unicode characters after decoding html entities, check for unmatched surrogate code units” or “text contains invalid unicode characters after decoding html entities, check for unmatched surrogate code units” | An HTML entity such as &amp;#xD83D; decodes to half a surrogate pair: write the character itself, or one numeric entity for its full code point (&amp;#x1F600;). |
| `TextMustBeEncodedInUtf8` | `BadRequest` (400) | “text must be encoded in utf-8” | The text given with parse_mode is not valid UTF-8: it holds a lone surrogate or undecodable bytes (e.g. from decoding with errors="surrogateescape" or "surrogatepass"); pass a clean str. |
| `TextMustBeNonEmpty` | `BadRequest` (400) | “text must be non-empty” | Nothing visible is left of the text once Telegram strips the whitespace and invisible characters around it: put at least one visible character into it, or leave the optional text out. |
| `EntityMustContainTgEmojiOrTgTimeUrl` | `CantParseEntities` (400) | “can't parse entities: the entity must contain a tg://emoji or tg://time url” or “the entity must contain a tg://emoji or tg://time url” | An entity written as "!", [text] and then (url) must link to tg://emoji?id=... (a custom emoji) or tg://time?unix=... (a date): write any other link without the leading "!". |
| `ThereAreNoMessagesToForward` | `BadRequest` (400) | “there are no messages to forward” | forward_messages / copy_messages got an empty message_ids: pass 1 to 100 identifiers, and skip the call when there is nothing to forward. |
| `ThereIsNoCaptionInMessageToEdit` | `BadRequest` (400) | “there is no caption in the message to edit” | edit_message_caption on a message that cannot carry a caption (a text message, a sticker, a poll, ...): edit a text message with edit_message_text, and give captions only to photos, videos, audio, documents and animations. |
| `TooManyMessagesToForward` | `BadRequest` (400) | “too many messages to forward” | message_ids of forward_messages / copy_messages holds more than 100 identifiers: send them in chunks of at most 100, e.g. ids[i:i + 100] for i in range(0, len(ids), 100). |
| `UnallowedMessageContentSpecified` | `BadRequest` (400) | “unallowed message content specified” | This kind of content is not allowed where it is going (an inline or business message, an album, paid media, an edit that changes the kind of message): send it with the method made for that content. |
| `UnclosedEndTagAtByteOffset` | `CantParseEntities` (400) | “can't parse entities: unclosed end tag at byte offset” or “unclosed end tag at byte offset” | A closing HTML tag is cut off before its "&gt;": finish it (&lt;/b&gt;), or escape "&lt;" as &amp;lt; where it is plain text. |
| `UnclosedStartTag` | `CantParseEntities` (400) | “can't parse entities: unclosed start tag” or “unclosed start tag” | An HTML start tag with attributes is cut off before its "&gt;" (a missing quote or bracket): finish it, e.g. &lt;a href="https://example.com"&gt;. |
| `UnclosedStartTagAtByteOffset` | `CantParseEntities` (400) | “can't parse entities: unclosed start tag at byte offset” or “unclosed start tag at byte offset” | An opening HTML tag is cut off before its "&gt;": finish it, or escape "&lt;" as &amp;lt; (and "&gt;" as &amp;gt;) where the text means them literally. |
| `UnexpectedEndOfNameTokenAtByteOffset` | `CantParseEntities` (400) | “can't parse entities: unexpected end of name token at byte offset” or “unexpected end of name token at byte offset” | An HTML attribute name or value is cut off at the end of the text: complete the tag and quote its attribute values. |
| `UnexpectedEndTagAtByteOffset` | `CantParseEntities` (400) | “can't parse entities: unexpected end tag at byte offset” or “unexpected end tag at byte offset” | A closing HTML tag has no matching opening tag: remove it, or add the opening tag before it. |
| `UnmatchedEndTagAtByteOffset` | `CantParseEntities` (400) | “can't parse entities: unmatched end tag at byte offset” or “unmatched end tag at byte offset” | HTML tags are closed in the wrong order: close the most recently opened tag first (&lt;b&gt;&lt;i&gt;x&lt;/i&gt;&lt;/b&gt;, not &lt;b&gt;&lt;i&gt;x&lt;/b&gt;&lt;/i&gt;). |
| `UnsupportedStartTag` | `CantParseEntities` (400) | “can't parse entities: unsupported start tag” or “unsupported start tag” | The HTML tag is not one Telegram supports: use only b, strong, i, em, u, ins, s, strike, del, span class="tg-spoiler", tg-spoiler, a, tg-emoji, tg-time, code, pre and blockquote, and escape other "&lt;" as &amp;lt;. |

Различайте неудачи вызова по классу: `TelegramError` — Telegram отказал, ничего не сделано; `NetworkError` / `TimedOut`
(`TransportError`) — ответ не пришёл, вызов мог быть выполнен; `BadResponse` (`TransportError`) — ответил не Bot API, а
что-то другое; `UndecodableResult` — вызов выполнен, но его результат не декодируется (дополнение Bot API новее этого
релиза): никогда не повторяйте его, `error.raw` содержит результат как обычный JSON, так же как его возвращает
`bot.call(...)`.

## Методы-сокращения { #shortcuts }

Методы бота, которые принимают полученный объект; остальные их параметры — те же, что у метода, который они вызывают.

| Shortcut | Calls | Takes | What it does |
|---|---|---|---|
| `reply_to` | `send_message` | `Message` | Send a text message into the chat (and topic) of a message, as a reply to it. |
| `answer_to` | `send_message` | `Message` | Send a text message into the chat (and topic) of a message, without replying to it. |
| `edit_text` | `edit_message_text` | `Message` or `InaccessibleMessage` | Edit the text of a message. |
| `edit_caption` | `edit_message_caption` | `Message` or `InaccessibleMessage` | Edit the caption of a message. |
| `edit_media` | `edit_message_media` | `Message` or `InaccessibleMessage` | Replace the media of a message (or turn a text message into a media one). |
| `edit_reply_markup` | `edit_message_reply_markup` | `Message` or `InaccessibleMessage` | Edit the inline keyboard of a message. |
| `delete` | `delete_message` | `Message` or `InaccessibleMessage` | Delete a message. |
| `answer_callback` | `answer_callback_query` | `CallbackQuery` | Answer a callback query (a pressed inline keyboard button). |
| `answer_inline` | `answer_inline_query` | `InlineQuery` | Answer an inline query with a list of results. |
| `answer_shipping` | `answer_shipping_query` | `ShippingQuery` | Answer a shipping query (a flexible-price invoice asked for shipping options). |
| `answer_pre_checkout` | `answer_pre_checkout_query` | `PreCheckoutQuery` | Answer a pre-checkout query (confirm or reject the order before payment). |
| `answer_widget` | `answer_widget_query` | `WidgetQuery` or `SharedWidgetQuery` | Answer a query from a widget or a shared widget (optionally with data for the widget). |
| `forward` | `forward_message` | `Message` or `InaccessibleMessage` | Forward a message to another chat. |
| `copy` | `copy_message` | `Message` or `InaccessibleMessage` | Copy a message to another chat, without a link to the original. |
| `pin` | `pin_chat_message` | `Message` or `InaccessibleMessage` | Pin a message in its chat. |
| `unpin` | `unpin_chat_message` | `Message` or `InaccessibleMessage` | Unpin a message in its chat. |
| `react` | `set_message_reaction` | `Message` or `InaccessibleMessage` | Set (or, with no reaction, remove) the bot's reaction on a message. |

## Длинные тексты, рассылки, альбомы, ограничение частоты { #long-texts-mass-sends-albums-throttling }

- **Длинные тексты:** с `split=True` методы `send_message`, `send_<media>` с подписью и `reply_to` / `answer_to`
  отправляют текст длиннее 4096 символов (подпись длиннее 1024) несколькими сообщениями, разрезанными по абзацам, с
  закрытыми и заново открытыми HTML-тегами, и возвращают их список.
- **Рассылки:** `bot.broadcast(chat_ids, send)` вызывает `send(chat_id)` для каждого чата, а
  `bot.broadcast(chat_ids, copy=message)` копирует одно подготовленное сообщение; рассылка притормаживает, чтобы
  укладываться в лимиты Telegram, пережидает ответы `429`, продолжается после сбоев и возвращает отчёт (`sent`,
  `blocked`, `failed`). Запускайте её из обработчика через `bot.run_in_background`. `rate_limit=True` притормаживает и
  все остальные отправки бота (по умолчанию выключено; большинству ботов это никогда не понадобится).
- **Альбомы:** при `collect_albums=True` (по умолчанию) фото и видео, отправленные вместе, попадают в `on_message` один
  раз: первая часть — как `message`, а все части — в `context.album`.
- **Ограничение частоты:** `throttle=N` в декораторе запускает обработчик не чаще одного раза в `N` секунд для каждого
  пользователя в чате; первое отброшенное обновление в каждом таком окне попадает в `@bot.on_throttled`.

```python
TERMS = "\n\n".join(f"{number}. " + "Orders ship within two days of payment. " * 30 for number in range(1, 6))
STAFF = {1001}  # user ids allowed to announce
SUBSCRIBERS = [1001, 1002, 1003]  # from your database


def from_staff(message: Message) -> bool:
    return message.from_user is not None and message.from_user.id in STAFF


def send_announcement(bot: Bot, text: str) -> None:
    report = bot.broadcast(SUBSCRIBERS, lambda chat_id: bot.send_message(chat_id, text))
    log.info("announcement: %d sent, %d blocked, %d failed", len(report.sent), len(report.blocked), len(report.failed))


def register_more(bot: Bot) -> None:
    @bot.on_message(commands="terms")
    def terms(message: Message) -> None:
        bot.reply_to(message, TERMS, split=True)  # several messages, the reply on the first

    @bot.on_message(commands="announce", func=from_staff, throttle=60)
    def announce(message: Message) -> None:
        text = (message.text or "").removeprefix("/announce").strip()
        bot.run_in_background(send_announcement, bot, text)  # returns at once

    @bot.on_throttled
    def slow_down(message: Message) -> None:
        bot.answer_to(message, "One announcement a minute, please.")

    @bot.on_message(content="photo")
    def photos(message: Message, context: Context[Bot]) -> None:
        album = context.album or [message]
        bot.reply_to(message, f"Got {len(album)} photos")
```

## Параметры бота { #bot-options }

Передаются один раз в `Bot(...)` / `AsyncBot(...)`; значения по умолчанию, такие как `parse_mode`, подставляются в
каждый вызов, где они не указаны, а явно переданный аргумент имеет приоритет.

| Option | Default | What it does |
|---|---|---|
| `token` | required | The token from @BotFather. |
| `base_url` | `"https://api.telegram.org"` | The Bot API server: a local Bot API server if you run one. |
| `client` | `None` | Your own `httpx.Client` (proxies, limits, timeouts); you close it. |
| `transport` | `None` | An `httpx.BaseTransport` for the bot's own client (`httpx.MockTransport` in tests). |
| `connect_retries` | `3` | How many times a request that never left the bot is sent again (`0`: off). |
| `connect_backoff` | `0.5` | Seconds before the first such retry, doubled before each next one (at most 30). |
| `flood_retries` | `3` | How many times a call refused with `TooManyRequests` is sent again (`0`: off). |
| `max_retry_after` | `60.0` | A `retry_after` above this many seconds is raised at once instead of waited out. |
| `rate_limit` | `False` | Pace message sends under Telegram's limits: 1/s per chat, 20/min per group, 30/s in all. |
| `safe_edits` | `True` | The `edit_*` shortcuts treat `MessageNotModified` (nothing changed) as success. |
| `auto_answer_callbacks` | `True` | Answer a callback query that a matched handler left unanswered. |
| `collect_albums` | `True` | Dispatch an album once, its parts in `context.album`. |
| `storage` | `None` | Where `bot.state(...)` keeps dialog state (a new `MemoryStorage` by default). |
| `state_ttl` | `2592000` | Seconds after its last write a state expires, unless the storage has `ttl=` (`None`: never). |
| `max_state_size` | `1048576` | The largest encoded state record in bytes, unless the storage sets one (`None`: no limit). |
| `parse_mode` | `None` | Default `parse_mode` of every call (`"HTML"`, `"MarkdownV2"`). |
| `link_preview` | `None` | `False` turns link previews off in every call. |
| `link_preview_options` | `None` | Default `link_preview_options` of every call (not together with `link_preview`). |
| `protect_content` | `None` | Default `protect_content` of every call. |
| `disable_notification` | `None` | Default `disable_notification` of every call. |

Удобства, включённые по умолчанию, и как выключить каждое из них:

| Switch | Default | Off | What it does |
|---|---|---|---|
| `safe_edits` | `True` | `False` | The `edit_*` shortcuts treat `MessageNotModified` (nothing changed) as success. |
| `auto_answer_callbacks` | `True` | `False` | Answer a callback query that a matched handler left unanswered. |
| `collect_albums` | `True` | `False` | Dispatch an album once, its parts in `context.album`. |
| `flood_retries` | `3` | `0` | How many times a call refused with `TooManyRequests` is sent again (`0`: off). |

## AsyncBot и долгая работа { #asyncbot-and-long-work }

В `AsyncBot` каждый обработчик — `async def`, и каждый вызов делается с `await`; никогда не блокируйте цикл событий
(никаких `time.sleep`, `requests` или синхронного драйвера базы данных в обработчике): вызывайте с `await` асинхронную
библиотеку или `asyncio.to_thread(...)`. Долгую работу (отчёт, скачивание большого файла, обращение к внешнему API)
выносите в `bot.run_in_background(function, *args)`, который есть у обоих ботов. Этот метод возвращает управление
сразу (его не вызывают с `await`), выполняет обычную функцию `def` в потоке (в `Bot`), а `async def` — как задачу
(в `AsyncBot`). Сама функция не получает `context` (передайте ей всё, что нужно), а её исключение попадает в
`on_error` с `update=None`. Обновления одного пользователя в одном чате, которые используют состояние, обрабатываются строго по
очереди, под блокировкой, которая удерживается до конца обработки обновления (вместе с обработчиком ошибок). В `Bot`
блокировка захватывается при первом чтении `context.state` / `context.data` или при проверке `state=`; в `AsyncBot` —
как только обработчик объявляет `context` или выполняется проверка `state=`. Долгая работа под этой блокировкой
задерживает следующее обновление пользователя — ещё одна причина вынести её из обработчика.

```python
import asyncio

from tgforge import AsyncBot


async def build_report(bot: AsyncBot, chat_id: int) -> None:
    await asyncio.sleep(0)  # the slow part, awaited
    await bot.send_message(chat_id, "Report: 3 orders today")


def register_reports(bot: AsyncBot) -> None:
    @bot.on_message(commands="report")
    async def report(message: Message) -> None:
        await bot.reply_to(message, "Building the report...")
        bot.run_in_background(build_report, bot, message.chat.id)


async def main() -> None:
    async with AsyncBot(os.environ["BOT_TOKEN"]) as bot:
        register_reports(bot)
        await bot.run_polling()


if __name__ == "__main__":
    asyncio.run(main())
```

## Проверка состояния { #health-check }

`bot.health()` показывает, жив ли long polling; на обоих ботах это обычный метод (без `await`), который можно вызывать
из любого потока. Он возвращает замороженный `tgforge.health.HealthStatus`: `running` (`run_polling` в своём цикле),
`last_poll_at` (время UTC последнего ответа на `getUpdates`, `None` до первого), `age` (секунды с тех пор) и `healthy`
(`running` и `age` в пределах окна). Считается каждый ответ на `getUpdates`, и пустой тоже; неудачный или повторённый
запрос — нет. Окно по умолчанию — `2 * (timeout + 30)` секунд, 80 при стандартном long poll, так что сбой сети с
одной-двумя паузами между повторами не даёт ложных тревог; другое окно — `bot.health(window=…)`. У вебхуков состояния нет.

`run_polling(health_port=8080)` ещё и отдаёт его по HTTP, пока идёт опрашивание (по умолчанию выключено):
`GET /health` отвечает 200 `ok <age>`, когда всё хорошо, иначе 503 `stale <age>` (`stale never` до первого ответа);
любой другой путь — 404, любой другой метод — 405, и больше ничего не отдаётся (ни токена, ни обновлений). Его окно
задаёт `health_window=`. Он слушает на `127.0.0.1`, и этого достаточно для `healthcheck` Docker: тот выполняется внутри
контейнера. В slim-образах нет `curl`, так что проверяйте Python, чей `urlopen` падает на 503:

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

Тогда Docker показывает контейнер как unhealthy, но сам его не перезапускает; `restart: always` перезапускает
завершившийся процесс, как бывает, когда `run_polling` поднимает `Unauthorized` или `Conflict`. Никогда не публикуйте
порт health (ни записи в `ports:`, ни открытого порта в файрволе): никому вне контейнера он не нужен. Передавайте
`health_host="0.0.0.0"` только для проверки из другого контейнера в той же сети Docker: так он слушает на всех
интерфейсах контейнера, и ответ скажет любому, кто до него доберётся, опрашивает ли бот Telegram.

## Тестирование { #testing }

`tgforge.testing.MockBot` (`AsyncMockBot` для `AsyncBot`) — это настоящий бот поверх поддельного Bot API: ни один
запрос не выходит за пределы процесса. Каждый вызов записывается в `bot.calls` как `Call(method, params)` (`method` —
в snake_case, а метод-сокращение записывается под именем метода, который он вызывает) и получает правдоподобный ответ;
`bot.set_answer(method, result)` и `bot.set_error(method, error)` задают ответ, а `bot.set_file(file_id, data)` делает
файл доступным для скачивания (`get_file` и `bot.download`). `feed_message(text, user_id=…)`,
`feed_callback_query(data, user_id=…)` и `feed_update(data)` пропускают обновление через middleware, фильтры,
обработчики и удобства и возвращают управление, когда обработчик завершился (в `AsyncMockBot` их вызывают с `await`);
исключение обработчика выбрасывается из `feed_*`, если его не перехватит `on_error`. `flush_albums()` передаёт дальше
накопленные части альбомов. Как и с вебхуком, обновление с `update_id`, который уже подавали, пропускается:
давайте каждому написанному вручную обновлению свой id (те, что создают `feed_message` и `feed_callback_query`,
начинаются с 1 000 000 000). С pytest это обычные тестовые функции:

```python
import io

from tgforge.testing import AsyncMockBot, MockBot

USER_ID = 1001


def test_question_dialog() -> None:
    bot = MockBot()
    register(bot)
    bot.feed_message("/start", user_id=USER_ID)
    bot.feed_callback_query("ask", user_id=USER_ID)
    bot.feed_message("Do you deliver on Sundays?", user_id=USER_ID)
    assert [call.method for call in bot.calls] == [
        "send_message",
        "edit_message_text",
        "answer_callback_query",  # the auto-answer
        "send_message",
    ]
    assert bot.calls[-1].params["text"] == "Thanks! We answer within a day."
    assert bot.state(user_id=USER_ID).get() is None


def test_blocked_user_is_dropped() -> None:
    bot = MockBot()
    bot.set_error("send_message", BotBlocked)
    assert notify(bot, USER_ID, "Your order shipped") is False


def test_errors_reach_on_error() -> None:
    bot = MockBot()
    register(bot)
    register_errors(bot)
    bot.set_error("send_message", BotBlocked)
    bot.feed_message("/start", user_id=USER_ID)  # does not raise: on_error took it


async def test_report_in_background() -> None:
    bot = AsyncMockBot()
    register_reports(bot)
    await bot.feed_message("/report", user_id=USER_ID)
    await bot.close_client()  # waits for the background work
    assert [call.params["text"] for call in bot.calls] == ["Building the report...", "Report: 3 orders today"]


def test_downloaded_file() -> None:
    bot = MockBot()
    bot.set_file("doc-1", b"name,qty\nsoap,3\n")  # get_file("doc-1") and bot.download of it now work
    assert bot.download("doc-1") == b"name,qty\nsoap,3\n"
    saved = io.BytesIO()
    bot.download("doc-1", save_to=saved)  # a path works too
    assert saved.getvalue() == b"name,qty\nsoap,3\n"
```

## Чего не делать { #what-not-to-do }

- Никаких методов у полученных объектов: не `message.reply(...)`, `message.answer(...)`, `callback_query.answer()`, а
  `bot.reply_to(message, ...)`, `bot.answer_to(message, ...)`, `bot.answer_callback(callback_query, ...)`.
- Никаких идиом aiogram или pyTelegramBotAPI: никаких `Dispatcher`, `@dp.message(...)`, `@bot.message_handler(...)`,
  фильтров `F` (`F.text == "hi"`), объектов-фильтров и импортов `types.Message` из других библиотек. Фильтры — это
  именованные аргументы (`text="hi"`); всё остальное — `func=`.
- Не ставьте содержимое перед адресатом там, где адресат позиционный, и не передавайте по позиции ничего за пределами
  позиционной части метода: `bot.send_message(text, chat_id=chat_id)` — ошибка; пишите `bot.send_message(chat_id,
  text)`, остальное — по имени. Проверяйте сигнатуру: `python -m tgforge doc <name>`.
- Никакого camelCase (`bot.sendMessage`, `message.from`): snake_case, `message.from_user`.
- Никаких коротких имён: не `ctx`, `msg`, `cb`, `query` в качестве параметров или переменных, а `message`,
  `callback_query`, `inline_query`, `update`, `error`, `context`.
- Никаких обработчиков `async def` в `Bot` и обработчиков на обычных функциях `def` в `AsyncBot` (это приводит к
  `TypeError` при применении декоратора).
- Никакой блокирующей работы в обработчике `AsyncBot` и никакой долгой работы ни в каком обработчике:
  `bot.run_in_background(...)`.
- Не разбивайте длинные тексты вручную (и не перехватывайте `MessageIsTooLong`, чтобы повторить отправку покороче):
  `split=True`.
- Никаких самописных циклов отправки во много чатов (`for chat_id in subscribers: bot.send_message(...)`): такой цикл
  упирается во flood-ограничения и останавливается на первом пользователе, заблокировавшем бота; `bot.broadcast(...)`.
- Никакого токена в коде, логах, сообщениях или исключениях: читайте его из окружения (`os.environ["BOT_TOKEN"]`) или
  из хранилища секретов; tgforge никогда не пишет его в лог.
- Не отвечайте на callback query только ради того, чтобы остановить индикатор загрузки, и не перехватывайте
  `MessageNotModified` вокруг `edit_text`: удобства делают и то и другое. Не разбирайте `/command` вручную: есть
  `commands=`, а для deep link — `message.start_payload`.
- Никакого `bot.call("sendMessage", ...)` для метода, который в tgforge есть; `bot.call` нужен для метода, который
  новее установленной версии. Никаких импортов из `tgforge._generated` или других приватных модулей.
- Никакого второго процесса с polling для того же токена (`TerminatedByOtherGetUpdates`): polling ведёт один процесс,
  иначе используйте вебхук.

## Где искать справку { #where-to-look-things-up }

- `python -m tgforge doc <name>`: сигнатура, все параметры, пример и ссылка на документацию для метода
  (`send_message`, а также `sendMessage`), метода-сокращения (`reply_to`), атрибута бота (`run_polling`), декоратора
  (`on_message`), типа (`Message`), перечисления (`ChatType`), ошибки (`ChatNotFound`) или вспомогательной функции (`html.bold`) —
  офлайн, для установленной версии.
- [`llms.txt`](/llms.txt): оглавление небольших файлов, по одному на тему (раздел этого руководства,
  страница сайта, часть справочника), каждый не больше 48 КБ; [`llms-full.txt`](/llms-full.txt) — все они в
  одном файле.
- [`examples/`](https://github.com/riadovsystems/tgforge/tree/main/examples): готовые боты (команды и клавиатуры,
  диалоги с состоянием, `AsyncBot`, роутеры, альбомы и скачивание файлов, вебхуки, рассылки, inline-режим), каждый из
  них протестирован с `MockBot`. Ради краткости они создают `bot` на уровне модуля (их тесты подменяют
  `tgforge.Bot`); в проекте помещайте обработчики в `register(bot)`, как показано выше.
