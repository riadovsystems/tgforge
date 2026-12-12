# Errors

Every exception of `tgforge.errors`; a Bot API error answer is raised as the most specific one.

## `BadResponse`

Error (tgforge.errors). An answer arrived but is not a Bot API envelope (HTML from a proxy, an empty body, a 502 without JSON).

What to do: Something between the bot and the Bot API answered instead of it: check base_url and the proxy, or retry later if Telegram is down.

```python
class BadResponse(TransportError)
```

## `NetworkError`

Error (tgforge.errors). No answer arrived: the connection failed, was reset or was refused, or the proxy failed.

What to do: Check the network, the proxy and base_url; the request may or may not have reached Telegram.

```python
class NetworkError(TransportError)
```

## `TimedOut`

Error (tgforge.errors). A timeout of the HTTP client expired (connect, read, write or pool).

What to do: Telegram or the network is slow: retry later or give the bot a client with longer timeouts; the request may or may not have reached Telegram.

```python
class TimedOut(NetworkError)
```

## `TransportError`

Error (tgforge.errors). A request ended without a Bot API answer: a network failure, a timeout or an answer that is not an envelope.

What to do: Check the network, the proxy and base_url; repeating the request later may succeed.

```python
class TransportError
```

## `UndecodableResult`

Error (tgforge.errors). Telegram answered `ok`, but the `result` does not decode into the method's return type.

What to do: The call succeeded on Telegram's side, do not repeat it; error.raw holds the result as plain JSON. This release may be older than the Bot API: upgrade tgforge, or make this call with bot.call(...), which returns the result as plain JSON.

```python
class UndecodableResult
```

## `UndecodableUpdate`

Error (tgforge.errors). An update from Telegram that failed to decode, reported to the error handler.

What to do: This release may be older than the Bot API; upgrading tgforge usually fixes it.

```python
class UndecodableUpdate
```

## `BadRequest`

Error (tgforge.errors). `error_code` 400: Telegram rejected the request (a parameter, a missing right, a deleted message, …).

What to do: Check the parameters and the bot's rights against the docs of the method.

```python
class BadRequest(TelegramError)
```

## `BotBlocked`

Error (tgforge.errors). `error_code` 403 with a description containing “bot was blocked by the user”.

What to do: The user blocked the bot: stop sending to them (mark them inactive) until they unblock it, which a my_chat_member update reports.

```python
class BotBlocked(Forbidden)
```

## `BotKicked`

Error (tgforge.errors). `error_code` 403 with a description containing “bot was kicked from”.

What to do: The bot was removed from this chat: stop sending there until it is added back, which a my_chat_member update reports.

```python
class BotKicked(Forbidden)
```

## `BotNotMember`

Error (tgforge.errors). `error_code` 403 with a description containing “bot is not a member of”.

What to do: Add the bot to the chat first (as an administrator to post in a channel), then retry.

```python
class BotNotMember(Forbidden)
```

## `BotsCantSendScheduledMessages`

Error (tgforge.errors). `error_code` 400 with a description containing “bots can't send scheduled messages”: Telegram sends “Bad Request: bots can't send scheduled messages” (the error catalogue).

What to do: Bots cannot schedule messages: keep the schedule on your side (a job queue, cron or asyncio timer) and send the message when it is due.

```python
class BotsCantSendScheduledMessages(BadRequest)
```

## `ButtonDataInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “button_data_invalid”.

What to do: callback_data must be 1-64 bytes in UTF-8: shorten it, or keep the payload elsewhere and put only a key into the button.

```python
class ButtonDataInvalid(BadRequest)
```

## `ButtonUrlInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “button_url_invalid” or “inline keyboard button url”.

What to do: An inline button's url is not a valid link: use an absolute http://, https:// or tg:// URL without spaces.

```python
class ButtonUrlInvalid(BadRequest)
```

## `CantFindEndOf`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: can't find end of”, the text of `CantParseEntities` around “Bad Request: can't find end of … entity at byte offset …”, or that text alone (the error catalogue).

What to do: A bold, italic, code or other entity opened in the text is never closed: add its closing mark (in MarkdownV2 the same character again), or escape the opening one if it was meant literally.

```python
class CantFindEndOf(CantParseEntities)
```

## `CantFindEndOfEntityStartingAtByteOffset`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: can't find end of the entity starting at byte offset”, the text of `CantParseEntities` around “Bad Request: can't find end of the entity starting at byte offset …”, or that text alone (the error catalogue).

What to do: A legacy Markdown entity (*, _, ` or [) is never closed: close it, or switch to parse_mode="MarkdownV2" or "HTML", where escaping is well defined.

```python
class CantFindEndOfEntityStartingAtByteOffset(CantParseEntities)
```

## `CantFindEndOfUrlAtByteOffset`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: can't find end of a url at byte offset”, the text of `CantParseEntities` around “Bad Request: can't find end of a URL at byte offset …”, or that text alone (the error catalogue).

What to do: A MarkdownV2 link, [text] and then (url), is missing its closing parenthesis: close it, and escape ")" and "\" inside the URL with a backslash.

```python
class CantFindEndOfUrlAtByteOffset(CantParseEntities)
```

## `CantFindEndTagCorrespondingToStartTag`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: can't find end tag corresponding to start tag”, the text of `CantParseEntities` around “Bad Request: can't find end tag corresponding to start tag "…"”, or that text alone (the error catalogue).

What to do: An HTML tag opened in the text has no closing tag: close every <b>, <i>, <a>, ... in the reverse order of opening, or escape "<" as &lt; where it is plain text.

```python
class CantFindEndTagCorrespondingToStartTag(CantParseEntities)
```

## `CantForceVideoProcessing`

Error (tgforge.errors). `error_code` 400 with a description containing “can't force video processing”: Telegram sends “Bad Request: can't force video processing” (the error catalogue).

What to do: Waiting for a video to be processed before posting is a scheduling option of user accounts: a bot sends the video right away, without any scheduling state.

```python
class CantForceVideoProcessing(BadRequest)
```

## `CantInitiateConversation`

Error (tgforge.errors). `error_code` 403 with a description containing “bot can't initiate conversation with a user”.

What to do: Bots cannot write first: the user must open the bot and press Start (send /start) before the bot can message them.

```python
class CantInitiateConversation(Forbidden)
```

## `CantParseEntities`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities”.

What to do: The text is not valid for parse_mode: escape <, > and & in HTML (special characters in MarkdownV2) and close every tag; the description names the byte offset.

```python
class CantParseEntities(BadRequest)
```

## `CantScheduleMessagesInChannelDirectMessagesChats`

Error (tgforge.errors). `error_code` 400 with a description containing “can't schedule messages in channel direct messages chats”: Telegram sends “Bad Request: can't schedule messages in channel direct messages chats” (the error catalogue).

What to do: Messages to a channel's direct messages chat cannot be scheduled: send them at once, with direct_messages_topic_id naming the topic.

```python
class CantScheduleMessagesInChannelDirectMessagesChats(BadRequest)
```

## `CantSchedulePaidMessages`

Error (tgforge.errors). `error_code` 400 with a description containing “can't schedule paid messages”: Telegram sends “Bad Request: can't schedule paid messages” (the error catalogue).

What to do: A message that costs Stars to send cannot be scheduled: send it when it is due, paying its price then.

```python
class CantSchedulePaidMessages(BadRequest)
```

## `CantScheduledTillOnlineMessagesInChatWithSelf`

Error (tgforge.errors). `error_code` 400 with a description containing “can't scheduled till online messages in chat with self”: Telegram sends “Bad Request: can't scheduled till online messages in chat with self” (the error catalogue).

What to do: "Send when online" has no meaning in a chat with oneself, and bots cannot schedule anyway: drop the scheduling and send the message directly.

```python
class CantScheduledTillOnlineMessagesInChatWithSelf(BadRequest)
```

## `CantSendMessageWithoutContent`

Error (tgforge.errors). `error_code` 400 with a description containing “can't send message without content”: Telegram sends “Bad Request: can't send message without content” (the error catalogue).

What to do: The send request carried no content at all: fill the method's content parameter (the text of send_message, the file of send_photo, ...) with a real value, not None.

```python
class CantSendMessageWithoutContent(BadRequest)
```

## `CantSendScheduledLiveLocationMessages`

Error (tgforge.errors). `error_code` 400 with a description containing “can't send scheduled live location messages”: Telegram sends “Bad Request: can't send scheduled live location messages” (the error catalogue).

What to do: A live location cannot be scheduled: send it when sharing should start, with live_period, then move it with edit_message_live_location.

```python
class CantSendScheduledLiveLocationMessages(BadRequest)
```

## `CantSendScheduledSelfDestructingMessages`

Error (tgforge.errors). `error_code` 400 with a description containing “can't send scheduled self-destructing messages”: Telegram sends “Bad Request: can't send scheduled self-destructing messages” (the error catalogue).

What to do: A self-destructing (view-once or timed) message cannot be scheduled: send it at the moment it is meant to be viewed.

```python
class CantSendScheduledSelfDestructingMessages(BadRequest)
```

## `CantSendToBots`

Error (tgforge.errors). `error_code` 403 with a description containing “bot can't send messages to”.

What to do: Bots cannot message other bots: skip chat ids of bots (User.is_bot) when sending.

```python
class CantSendToBots(Forbidden)
```

## `CantUseMessageEffectsInChat`

Error (tgforge.errors). `error_code` 400 with a description containing “can't use message effects in the chat”: Telegram sends “Bad Request: can't use message effects in the chat” (the error catalogue).

What to do: message_effect_id works in private chats only: leave it out when sending to groups, supergroups and channels.

```python
class CantUseMessageEffectsInChat(BadRequest)
```

## `CantUseMessageEffectsInMethod`

Error (tgforge.errors). `error_code` 400 with a description containing “can't use message effects in the method”: Telegram sends “Bad Request: can't use message effects in the method” (the error catalogue).

What to do: This method cannot attach a message effect (forwards and copies keep none of their own): send the content with a send_* method that takes message_effect_id, or drop the effect.

```python
class CantUseMessageEffectsInMethod(BadRequest)
```

## `CaptionIsTooLong`

Error (tgforge.errors). `error_code` 400 with a description containing “message caption is too long”.

What to do: A caption is limited to 1024 characters after entity parsing: shorten it, or send the rest as a separate text message.

```python
class CaptionIsTooLong(BadRequest)
```

## `ChatAdminRequired`

Error (tgforge.errors). `error_code` 400 with a description containing “chat_admin_required”.

What to do: This call needs the bot to be an administrator of the chat: promote it with the right the method's docs name.

```python
class ChatAdminRequired(BadRequest)
```

## `ChatMigrated`

Error (tgforge.errors). `error_code` 400 with a description containing “group chat was upgraded to a supergroup chat”.

What to do: The group became a supergroup: use error.migrate_to_chat_id as the new chat_id and store it instead of the old one.

```python
class ChatMigrated(BadRequest)
```

## `ChatNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “chat not found”.

What to do: The chat_id is wrong, or the bot is not in that chat (never added or removed); a user must start the bot before it can write to them.

```python
class ChatNotFound(BadRequest)
```

## `Conflict`

Error (tgforge.errors). `error_code` 409: another way of receiving updates is active for this bot.

What to do: Run one bot instance, and use either long polling or a webhook, not both.

```python
class Conflict(TelegramError)
```

## `EmptyAttributeNameInTag`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: empty attribute name in the tag”, the text of `CantParseEntities` around “Bad Request: empty attribute name in the tag "…" at byte offset …”, or that text alone (the error catalogue).

What to do: An HTML tag has an attribute without a name (such as a stray "=" or quote): write attributes as name="value", e.g. <a href="https://example.com">.

```python
class EmptyAttributeNameInTag(CantParseEntities)
```

## `EntityBeginningAtUtf16Offset`

Error (tgforge.errors). `error_code` 400 with a description containing “entity beginning at utf-16 offset”: Telegram sends “Bad Request: entity beginning at UTF-16 offset … ends after the end of the text at UTF-16 offset …” or “Bad Request: entity beginning at UTF-16 offset … ends in a middle of a UTF-16 symbol at byte offset …” (the error catalogue).

What to do: An entity of entities= ends past the end of the text or inside a character: offset and length count UTF-16 code units (a character outside the BMP, as most emoji, counts 2), so measure with len(text.encode("utf-16-le")) // 2, not len(text).

```python
class EntityBeginningAtUtf16Offset(BadRequest)
```

## `EntityBeginsAfterEndOfTextAtUtf16Offset`

Error (tgforge.errors). `error_code` 400 with a description containing “entity begins after the end of the text at utf-16 offset”: Telegram sends “Bad Request: entity begins after the end of the text at UTF-16 offset …” (the error catalogue).

What to do: An entity's offset lies beyond the end of the text: entities= must describe the text sent with them, so rebuild them whenever the text is trimmed, translated or otherwise changed.

```python
class EntityBeginsAfterEndOfTextAtUtf16Offset(BadRequest)
```

## `EntityBeginsInMiddleOfUtf16SymbolAtByteOffset`

Error (tgforge.errors). `error_code` 400 with a description containing “entity begins in a middle of a utf-16 symbol at byte offset”: Telegram sends “Bad Request: entity begins in a middle of a UTF-16 symbol at byte offset …” (the error catalogue).

What to do: An entity starts between the two halves of a surrogate pair (an emoji or another character outside the BMP): convert a Python str index to UTF-16 code units before using it as offset.

```python
class EntityBeginsInMiddleOfUtf16SymbolAtByteOffset(BadRequest)
```

## `EntityBoundsInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “entity_bounds_invalid”: Telegram sends “Bad Request: ENTITY_BOUNDS_INVALID” (the error catalogue).

What to do: Telegram's servers rejected the bounds of the entities (ENTITY_BOUNDS_INVALID): an entity is empty or does not fit the text as sent; recompute offset and length in UTF-16 units after the final edit of the text.

```python
class EntityBoundsInvalid(BadRequest)
```

## `EntityMustContainTgEmojiOrTgTimeUrl`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: the entity must contain a tg://emoji or tg://time url”, the text of `CantParseEntities` around “Bad Request: the entity must contain a tg://emoji or tg://time URL”, or that text alone (the error catalogue).

What to do: An entity written as "!", [text] and then (url) must link to tg://emoji?id=... (a custom emoji) or tg://time?unix=... (a date): write any other link without the leading "!".

```python
class EntityMustContainTgEmojiOrTgTimeUrl(CantParseEntities)
```

## `FailedToGetUrlContent`

Error (tgforge.errors). `error_code` 400 with a description containing “failed to get http url content”.

What to do: Telegram could not download the URL passed as a file: make it publicly reachable over HTTP(S), or upload the file itself with InputFile.

```python
class FailedToGetUrlContent(BadRequest)
```

## `FileIsTooBig`

Error (tgforge.errors). `error_code` 400 with a description containing “file is too big”.

What to do: getFile serves files up to 20 MB, so the bot cannot download this one from Telegram's servers: a local Bot API server (base_url=) has no such limit.

```python
class FileIsTooBig(BadRequest)
```

## `Forbidden`

Error (tgforge.errors). `error_code` 403: the bot may not act in this chat or towards this user.

What to do: The bot was blocked, removed or never allowed here: stop sending to this chat until that changes.

```python
class Forbidden(TelegramError)
```

## `InputMessageContentMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “input message content must be non-empty”: Telegram sends “Bad Request: input message content must be non-empty” (the error catalogue).

What to do: An input_message_content is missing where one is required: give every inline query result or prepared message that needs it an InputTextMessageContent or another InputMessageContent.

```python
class InputMessageContentMustBeNonEmpty(BadRequest)
```

## `InvalidCustomEmojiIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: invalid custom emoji identifier specified”, the text of `CantParseEntities` around “Bad Request: invalid custom emoji identifier specified”, or that text alone (the error catalogue).

What to do: The custom emoji id is not a number Telegram knows: take custom_emoji_id from a received message entity or a sticker of a custom emoji set, as a string of digits.

```python
class InvalidCustomEmojiIdentifierSpecified(CantParseEntities)
```

## `InvalidMediaTimestampSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid media timestamp specified”: Telegram sends “Bad Request: invalid media timestamp specified” (the error catalogue).

What to do: A media timestamp entity (a link to a moment of the replied video or audio) has a negative time: send back the entities of a received message unchanged, and build new ones only of the MessageEntity types the Bot API documents.

```python
class InvalidMediaTimestampSpecified(BadRequest)
```

## `InvalidMessageContentSelfDestructTimeSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid message content self-destruct time specified”: Telegram sends “Bad Request: invalid message content self-destruct time specified” (the error catalogue).

What to do: The self-destruct timer of the media is outside what Telegram accepts (view once, or a few seconds up to a minute, in private chats): send the media without a timer.

```python
class InvalidMessageContentSelfDestructTimeSpecified(BadRequest)
```

## `InvalidMessageRepeatPeriodSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid message repeat period specified”: Telegram sends “Bad Request: invalid message repeat period specified” (the error catalogue).

What to do: The repeat period of a scheduled message is not one Telegram offers; bots cannot schedule at all, so send each repetition from a periodic job of your own.

```python
class InvalidMessageRepeatPeriodSpecified(BadRequest)
```

## `InvalidPriceForPaidMessageSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid price for paid message specified”: Telegram sends “Bad Request: invalid price for paid message specified” (the error catalogue).

What to do: The number of Stars paid to send a message is negative or above Telegram's limit: bots pay for broadcasts only through allow_paid_broadcast, never with a price of their own.

```python
class InvalidPriceForPaidMessageSpecified(BadRequest)
```

## `InvalidPriceForPaidMessagesSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid price for paid messages specified”: Telegram sends “Bad Request: invalid price for paid messages specified” (the error catalogue).

What to do: The Stars paid for several messages sent at once (an album, many forwards) do not make a valid total for that count: send fewer messages per call.

```python
class InvalidPriceForPaidMessagesSpecified(BadRequest)
```

## `InvalidSendDateSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid send date specified”: Telegram sends “Bad Request: invalid send date specified” (the error catalogue).

What to do: The date of a delayed send is not a valid Unix time: pass whole seconds since the epoch; ordinary messages of a bot cannot be delayed, only a suggested post's send_date can be set.

```python
class InvalidSendDateSpecified(BadRequest)
```

## `InvalidTgEmojiOrTgTimeUrlSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: invalid tg://emoji or tg://time url specified”, the text of `CantParseEntities` around “Bad Request: invalid tg://emoji or tg://time URL specified”, or that text alone (the error catalogue).

What to do: A tg://emoji or tg://time link is malformed: after "!", [text] and "(", write tg://emoji?id= and the custom_emoji_id, or tg://time?unix= and a Unix time (with &format= and a format if needed), as valid numbers.

```python
class InvalidTgEmojiOrTgTimeUrlSpecified(CantParseEntities)
```

## `IsReservedAndMustBeEscapedWithPreceding`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: …is reserved and must be escaped with the preceding '\”, the text of `CantParseEntities` around “Bad Request: character '…' is reserved and must be escaped with the preceding '\'”, or that text alone (the error catalogue).

What to do: In MarkdownV2 the characters _*[]()~`>#+-=|{}.! must be escaped with "\" when they are plain text: escape them (a helper over the text), or use parse_mode="HTML".

```python
class IsReservedAndMustBeEscapedWithPreceding(CantParseEntities)
```

## `LinkPreviewUrlMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “link preview url must be encoded in utf-8”: Telegram sends “Bad Request: link preview URL must be encoded in UTF-8” (the error catalogue).

What to do: link_preview_options.url is not valid UTF-8: pass it as a properly decoded str, or leave url out to preview the first link found in the text.

```python
class LinkPreviewUrlMustBeEncodedInUtf8(BadRequest)
```

## `MessageCantBeDeleted`

Error (tgforge.errors). `error_code` 400 with a description containing “message can't be deleted”.

What to do: The message is too old to delete (48 hours for most messages) or the bot lacks the can_delete_messages administrator right in this chat; see deleteMessage.

```python
class MessageCantBeDeleted(BadRequest)
```

## `MessageCantBeEdited`

Error (tgforge.errors). `error_code` 400 with a description containing “message can't be edited”.

What to do: Bots can edit only their own messages (and inline messages sent via them), within the limits of editMessage*: send a new message instead.

```python
class MessageCantBeEdited(BadRequest)
```

## `MessageCantBeForwarded`

Error (tgforge.errors). `error_code` 400 with a description containing “can't be forwarded”.

What to do: The message has protected content or is a service message, so it cannot be forwarded or copied: send its content as a new message instead.

```python
class MessageCantBeForwarded(BadRequest)
```

## `MessageEntityPreCodeLanguageMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “messageentityprecode.language must be encoded in utf-8”: Telegram sends “Bad Request: messageEntityPreCode.language must be encoded in UTF-8” (the error catalogue).

What to do: The language of a "pre" entity is not valid UTF-8 (a lone surrogate, or bytes decoded with errors="surrogateescape"): pass a clean str such as "python".

```python
class MessageEntityPreCodeLanguageMustBeEncodedInUtf8(BadRequest)
```

## `MessageEntityTextUrlUrlMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “messageentitytexturl.url must be encoded in utf-8”: Telegram sends “Bad Request: messageEntityTextUrl.url must be encoded in UTF-8” (the error catalogue).

What to do: The url of a "text_link" entity is not valid UTF-8: decode it properly before sending, and percent-encode the characters a URL should not carry raw.

```python
class MessageEntityTextUrlUrlMustBeEncodedInUtf8(BadRequest)
```

## `MessageIdInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “message_id_invalid”.

What to do: The message_id is not a message of this chat: take message ids from updates of that same chat.

```python
class MessageIdInvalid(BadRequest)
```

## `MessageIsTooLong`

Error (tgforge.errors). `error_code` 400 with a description containing “message is too long”.

What to do: Message text is limited to 4096 characters (captions to 1024) after entity parsing: send it with split=True (send_message, send_<media> with a caption, reply_to, answer_to), which sends several messages.

```python
class MessageIsTooLong(BadRequest)
```

## `MessageNotModified`

Error (tgforge.errors). `error_code` 400 with a description containing “message is not modified”.

What to do: The new text, entities and reply markup equal the current ones: skip the edit when nothing changed, or ignore this error.

```python
class MessageNotModified(BadRequest)
```

## `MessageTextIsEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “message text is empty”.

What to do: Pass non-empty text: after parse_mode is applied, the text must still contain at least one visible character.

```python
class MessageTextIsEmpty(BadRequest)
```

## `MessageThreadNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “message thread not found”.

What to do: message_thread_id names no topic of this chat (deleted, or from another chat): take it from a message in the topic, or leave it out to send to the General topic.

```python
class MessageThreadNotFound(BadRequest)
```

## `MessageToDeleteNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “message to delete not found”.

What to do: The message is already deleted or the chat_id / message_id pair is wrong; usually safe to ignore when cleaning up.

```python
class MessageToDeleteNotFound(BadRequest)
```

## `MessageToEditNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “message to edit not found”.

What to do: The message was deleted or the chat_id / message_id pair is wrong: send a new message instead of editing.

```python
class MessageToEditNotFound(BadRequest)
```

## `MessageTooLong`

Error (tgforge.errors). `error_code` 400 with a description containing “message_too_long”: Telegram sends “Bad Request: MESSAGE_TOO_LONG” (the error catalogue).

What to do: Telegram's servers found the text too long (MESSAGE_TOO_LONG) in a request not checked before sending, such as an album's caption: shorten it, or send the rest as a separate message.

```python
class MessageTooLong(BadRequest)
```

## `MessageWasNotSent`

Error (tgforge.errors). `error_code` 400 with a description containing “message was not sent”: Telegram sends “Bad Request: message was not sent” (the error catalogue).

What to do: Telegram answered the send without the new message, so it did not go out: retry once; if it repeats, the content is filtered in that chat (its rules, slow mode, the bot's rights).

```python
class MessageWasNotSent(BadRequest)
```

## `MessagesCanBeScheduledTillOnlineOnlyInPrivateChats`

Error (tgforge.errors). `error_code` 400 with a description containing “messages can be scheduled till online only in private chats”: Telegram sends “Bad Request: messages can be scheduled till online only in private chats” (the error catalogue).

What to do: "Send when online" waits for one user, so it exists in private chats only: send to groups and channels immediately.

```python
class MessagesCanBeScheduledTillOnlineOnlyInPrivateChats(BadRequest)
```

## `MethodForSupergroupsOnly`

Error (tgforge.errors). `error_code` 400 with a description containing “method is available only in supergroups”.

What to do: This method works in supergroups only, not in basic groups: upgrade the group to a supergroup and use its new chat id.

```python
class MethodForSupergroupsOnly(BadRequest)
```

## `NoTextToEdit`

Error (tgforge.errors). `error_code` 400 with a description containing “there is no text in the message to edit”.

What to do: The message has no text (a photo, a document, ...): edit its caption with edit_message_caption, or its media with edit_message_media.

```python
class NoTextToEdit(BadRequest)
```

## `NoWriteAccess`

Error (tgforge.errors). `error_code` 400 with a description containing “have no write access to the chat”.

What to do: The bot may not write in this chat (it is restricted, or only administrators may post): make it an administrator or lift the restriction.

```python
class NoWriteAccess(BadRequest)
```

## `NotEnoughRights`

Error (tgforge.errors). `error_code` 400 with a description containing “not enough rights”.

What to do: The bot lacks a right this call needs: make it an administrator with that right, or relax the chat's member permissions.

```python
class NotEnoughRights(BadRequest)
```

## `NotEnoughRightsToSend`

Error (tgforge.errors). `error_code` 400 with a description containing “not enough rights to send”.

What to do: The chat's permissions forbid the bot this kind of message (text, photos, ...): ask an administrator to allow it, or make the bot an administrator.

```python
class NotEnoughRightsToSend(BadRequest)
```

## `NotFound`

Error (tgforge.errors). `error_code` 404: the method or the token in the request URL does not exist.

What to do: Check the method name and the token; a local Bot API server needs the right base_url.

```python
class NotFound(TelegramError)
```

## `ParseModeMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “parse mode must be non-empty”: Telegram sends “Bad Request: parse mode must be non-empty” (the error catalogue).

What to do: The text reached Telegram's parser without a parse mode: pass parse_mode="HTML", "MarkdownV2" or "Markdown", or leave it out and give the formatting as entities instead.

```python
class ParseModeMustBeNonEmpty(BadRequest)
```

## `PeerIdInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “peer_id_invalid”.

What to do: The chat_id is not a chat the bot can reach: take it from an update the bot received; a user must start the bot first, and the bot must be a member of a group or channel.

```python
class PeerIdInvalid(BadRequest)
```

## `QueryIsTooOld`

Error (tgforge.errors). `error_code` 400 with a description containing “query is too old”.

What to do: The callback or inline query was answered too late or more than once: answer it right away, before any slow work, and only once.

```python
class QueryIsTooOld(BadRequest)
```

## `QuoteTextInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “quote_text_invalid”: Telegram sends “Bad Request: QUOTE_TEXT_INVALID” (the error catalogue).

What to do: reply_parameters.quote is not part of the message replied to: copy it exactly from that message's text (as shown, after entity parsing), with quote_position as its UTF-16 offset.

```python
class QuoteTextInvalid(BadRequest)
```

## `ReceiveEntityWithIncorrectLength`

Error (tgforge.errors). `error_code` 400 with a description containing “receive an entity with incorrect length”: Telegram sends “Bad Request: receive an entity with incorrect length …” (the error catalogue).

What to do: An entity of entities= has a negative length, or one over 1000000: give each entity its length in UTF-16 code units, within the text.

```python
class ReceiveEntityWithIncorrectLength(BadRequest)
```

## `ReceiveEntityWithIncorrectOffset`

Error (tgforge.errors). `error_code` 400 with a description containing “receive an entity with incorrect offset”: Telegram sends “Bad Request: receive an entity with incorrect offset …” (the error catalogue).

What to do: An entity of entities= has a negative offset, or one over 1000000: offsets count UTF-16 code units from the start of the text, the first character being 0.

```python
class ReceiveEntityWithIncorrectOffset(BadRequest)
```

## `RepeatedScheduledMessagesArentSupported`

Error (tgforge.errors). `error_code` 400 with a description containing “repeated scheduled messages aren't supported”: Telegram sends “Bad Request: repeated scheduled messages aren't supported” (the error catalogue).

What to do: Repeating scheduled messages are not supported for this chat or sender: send every occurrence yourself from a periodic job.

```python
class RepeatedScheduledMessagesArentSupported(BadRequest)
```

## `ReplyMarkupInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “reply_markup_invalid”: Telegram sends “Bad Request: REPLY_MARKUP_INVALID” (the error catalogue).

What to do: Telegram's servers rejected reply_markup (REPLY_MARKUP_INVALID): an empty keyboard or row, or a button this chat or method cannot have (request_contact in a group, a reply keyboard on an inline message); check every button.

```python
class ReplyMarkupInvalid(BadRequest)
```

## `ReplyMarkupIsTooLong`

Error (tgforge.errors). `error_code` 400 with a description containing “reply markup is too long”: Telegram sends “Bad Request: reply markup is too long” (the error catalogue).

What to do: The keyboard exceeds the size Telegram accepts for reply_markup: use fewer buttons and shorter texts and callback_data, or show it in pages with pagination().

```python
class ReplyMarkupIsTooLong(BadRequest)
```

## `ReplyMessageNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “message to be replied not found”.

What to do: The message to reply to was deleted or is in another chat: check reply_parameters, or set allow_sending_without_reply=True to send anyway.

```python
class ReplyMessageNotFound(BadRequest)
```

## `ReplyToMonoforumPeerInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “reply_to_monoforum_peer_invalid”: Telegram sends “Bad Request: REPLY_TO_MONOFORUM_PEER_INVALID” (the error catalogue).

What to do: The replied message belongs to another topic of the channel's direct messages chat: reply only to messages of the same direct_messages_topic_id, or leave reply_parameters out.

```python
class ReplyToMonoforumPeerInvalid(BadRequest)
```

## `ScheduleTooMuch`

Error (tgforge.errors). `error_code` 400 with a description containing “schedule_too_much”: Telegram sends “Bad Request: SCHEDULE_TOO_MUCH” (the error catalogue).

What to do: The chat already holds as many scheduled messages as Telegram allows (SCHEDULE_TOO_MUCH): let some go out or delete them before scheduling more.

```python
class ScheduleTooMuch(BadRequest)
```

## `SendAsPeerInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “send_as_peer_invalid”: Telegram sends “Bad Request: SEND_AS_PEER_INVALID” (the error catalogue).

What to do: The identity the message is sent as (SEND_AS_PEER_INVALID) may not post in this chat: a bot posts as itself, or as the channel in a channel, so drop any other sender.

```python
class SendAsPeerInvalid(BadRequest)
```

## `SendDateIsTooFarInFuture`

Error (tgforge.errors). `error_code` 400 with a description containing “send date is too far in the future”: Telegram sends “Bad Request: send date is too far in the future” (the error catalogue).

What to do: The send date lies further ahead than Telegram keeps scheduled messages: choose a nearer date, or hold the message in your own queue until closer to the time.

```python
class SendDateIsTooFarInFuture(BadRequest)
```

## `ServerError`

Error (tgforge.errors). `error_code` 500–599: a failure on Telegram's side.

What to do: Retry later with a backoff; the request itself may be fine.

```python
class ServerError(TelegramError)
```

## `TagSpanMustHaveClassTgSpoilerAtByteOffset`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: tag "span" must have class "tg-spoiler" at byte offset”, the text of `CantParseEntities` around “Bad Request: tag "span" must have class "tg-spoiler" at byte offset …”, or that text alone (the error catalogue).

What to do: HTML <span> is accepted only as a spoiler: write <span class="tg-spoiler">...</span> or <tg-spoiler>...</tg-spoiler>, and escape any other "<".

```python
class TagSpanMustHaveClassTgSpoilerAtByteOffset(CantParseEntities)
```

## `TelegramError`

Error (tgforge.errors). An error answer of the Bot API (`ok` is false), and the base of every tgforge API error.

What to do: See the description and the docs of the method that was called.

```python
class TelegramError
```

## `TerminatedByOtherGetUpdates`

Error (tgforge.errors). `error_code` 409 with a description containing “terminated by other getupdates request”.

What to do: Another process is polling with the same token: run exactly one instance of the bot, or revoke the token in @BotFather if you do not know where the other one runs.

```python
class TerminatedByOtherGetUpdates(Conflict)
```

## `TextContainsInvalidUnicodeCharactersAfterDecoding`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: text contains invalid unicode characters after decoding html entities, check for unmatched surrogate code units”, the text of `CantParseEntities` around “Bad Request: text contains invalid Unicode characters after decoding HTML entities, check for unmatched surrogate code units”, or that text alone (the error catalogue).

What to do: An HTML entity such as &#xD83D; decodes to half a surrogate pair: write the character itself, or one numeric entity for its full code point (&#x1F600;).

```python
class TextContainsInvalidUnicodeCharactersAfterDecoding(CantParseEntities)
```

## `TextMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “text must be encoded in utf-8”: Telegram sends “Bad Request: text must be encoded in UTF-8” (the error catalogue).

What to do: The text given with parse_mode is not valid UTF-8: it holds a lone surrogate or undecodable bytes (e.g. from decoding with errors="surrogateescape" or "surrogatepass"); pass a clean str.

```python
class TextMustBeEncodedInUtf8(BadRequest)
```

## `TextMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “text must be non-empty”: Telegram sends “Bad Request: text must be non-empty” (the error catalogue).

What to do: Nothing visible is left of the text once Telegram strips the whitespace and invisible characters around it: put at least one visible character into it, or leave the optional text out.

```python
class TextMustBeNonEmpty(BadRequest)
```

## `TooManyRequests`

Error (tgforge.errors). `error_code` 429: flood control; `retry_after` says how many seconds to wait.

What to do: Wait retry_after seconds before repeating the request and send less often to this chat.

```python
class TooManyRequests(TelegramError)
```

## `UnallowedMessageContentSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “unallowed message content specified”: Telegram sends “Bad Request: unallowed message content specified” (the error catalogue).

What to do: This kind of content is not allowed where it is going (an inline or business message, an album, paid media, an edit that changes the kind of message): send it with the method made for that content.

```python
class UnallowedMessageContentSpecified(BadRequest)
```

## `Unauthorized`

Error (tgforge.errors). `error_code` 401: the bot token is not accepted.

What to do: The token is wrong or was revoked: copy the current token from @BotFather.

```python
class Unauthorized(TelegramError)
```

## `UnclosedEndTagAtByteOffset`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: unclosed end tag at byte offset”, the text of `CantParseEntities` around “Bad Request: unclosed end tag at byte offset …”, or that text alone (the error catalogue).

What to do: A closing HTML tag is cut off before its ">": finish it (</b>), or escape "<" as &lt; where it is plain text.

```python
class UnclosedEndTagAtByteOffset(CantParseEntities)
```

## `UnclosedStartTag`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: unclosed start tag”, the text of `CantParseEntities` around “Bad Request: unclosed start tag "…" at byte offset …”, or that text alone (the error catalogue).

What to do: An HTML start tag with attributes is cut off before its ">" (a missing quote or bracket): finish it, e.g. <a href="https://example.com">.

```python
class UnclosedStartTag(CantParseEntities)
```

## `UnclosedStartTagAtByteOffset`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: unclosed start tag at byte offset”, the text of `CantParseEntities` around “Bad Request: unclosed start tag at byte offset …”, or that text alone (the error catalogue).

What to do: An opening HTML tag is cut off before its ">": finish it, or escape "<" as &lt; (and ">" as &gt;) where the text means them literally.

```python
class UnclosedStartTagAtByteOffset(CantParseEntities)
```

## `UnexpectedEndOfNameTokenAtByteOffset`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: unexpected end of name token at byte offset”, the text of `CantParseEntities` around “Bad Request: unexpected end of name token at byte offset …”, or that text alone (the error catalogue).

What to do: An HTML attribute name or value is cut off at the end of the text: complete the tag and quote its attribute values.

```python
class UnexpectedEndOfNameTokenAtByteOffset(CantParseEntities)
```

## `UnexpectedEndTagAtByteOffset`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: unexpected end tag at byte offset”, the text of `CantParseEntities` around “Bad Request: unexpected end tag at byte offset …”, or that text alone (the error catalogue).

What to do: A closing HTML tag has no matching opening tag: remove it, or add the opening tag before it.

```python
class UnexpectedEndTagAtByteOffset(CantParseEntities)
```

## `UnmatchedEndTagAtByteOffset`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: unmatched end tag at byte offset”, the text of `CantParseEntities` around “Bad Request: unmatched end tag at byte offset …, expected "</…>", found "</…>"”, or that text alone (the error catalogue).

What to do: HTML tags are closed in the wrong order: close the most recently opened tag first (<b><i>x</i></b>, not <b><i>x</b></i>).

```python
class UnmatchedEndTagAtByteOffset(CantParseEntities)
```

## `UnsupportedStartTag`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: unsupported start tag”, the text of `CantParseEntities` around “Bad Request: unsupported start tag "…" at byte offset …”, or that text alone (the error catalogue).

What to do: The HTML tag is not one Telegram supports: use only b, strong, i, em, u, ins, s, strike, del, span class="tg-spoiler", tg-spoiler, a, tg-emoji, tg-time, code, pre and blockquote, and escape other "<" as &lt;.

```python
class UnsupportedStartTag(CantParseEntities)
```

## `UserDeactivated`

Error (tgforge.errors). `error_code` 403 with a description containing “user is deactivated”.

What to do: The user's account was deleted: remove them from your recipients.

```python
class UserDeactivated(Forbidden)
```

## `UserIsAdministrator`

Error (tgforge.errors). `error_code` 400 with a description containing “user is an administrator of the chat”.

What to do: Administrators cannot be restricted or banned: demote the user first (a bot can demote only administrators it promoted).

```python
class UserIsAdministrator(BadRequest)
```

## `UserNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “user not found”.

What to do: The user_id is wrong or unknown to the bot: take ids from updates the bot received, not from other bots or clients.

```python
class UserNotFound(BadRequest)
```

## `WebhookActive`

Error (tgforge.errors). `error_code` 409 with a description containing “can't use getupdates method while webhook is active”.

What to do: A webhook is set for this bot: call delete_webhook before long polling, or keep receiving updates through the webhook.

```python
class WebhookActive(Conflict)
```

## `WrongFileIdentifier`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong file identifier/http url specified”.

What to do: The file_id is malformed or belongs to another bot, or Telegram could not download the URL: upload the file itself with InputFile.

```python
class WrongFileIdentifier(BadRequest)
```

## `error_class`

Function (tgforge.errors). The class for an error answer: the first row of `NAMED_ERRORS` with this `error_code` whose pattern the description contains (case-insensitive; a `…` in a pattern stands for any text), else the class for the code (`ServerError` for 500–599), else `TelegramError`.

```python
error_class(error_code: int, description: str) -> type[TelegramError]
```

## `error_for`

Function (tgforge.errors). The exception to raise for an error answer `{"ok": false, "error_code": …, "description": …}`.

```python
error_for(error_code: int, description: str, parameters: ResponseParameters | None = None) -> TelegramError
```
