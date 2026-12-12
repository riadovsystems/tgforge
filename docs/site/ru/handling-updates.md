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

| Decorators | Filters |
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

Ответ Telegram с ошибкой выбрасывает исключение — подкласс `TelegramError` по коду ошибки (`BadRequest`, `Forbidden`, …);
у ошибок, которые боты получают чаще всего, есть собственные классы, и их сообщения заканчиваются советом, что делать:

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
