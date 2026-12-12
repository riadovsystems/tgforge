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

## `CantAddLocalMessageWithSpecifiedContent`

Error (tgforge.errors). `error_code` 400 with a description containing “can't add a local message with the specified content”: Telegram sends “Bad Request: can't add a local message with the specified content” (the error catalogue).

What to do: Only tdlib's addLocalMessage gives this (content it does not store as a local message), and the Bot API's methods never call it: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class CantAddLocalMessageWithSpecifiedContent(BadRequest)
```

## `CantAddLocalMessageWithoutContent`

Error (tgforge.errors). `error_code` 400 with a description containing “can't add local message without content”: Telegram sends “Bad Request: can't add local message without content” (the error catalogue).

What to do: Only tdlib's addLocalMessage gives this (a local message without content), and the Bot API's methods never call it: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class CantAddLocalMessageWithoutContent(BadRequest)
```

## `CantCopyMessage`

Error (tgforge.errors). `error_code` 400 with a description containing “can't copy message”: Telegram sends “Bad Request: can't copy message” (the error catalogue).

What to do: Telegram does not allow this message to be copied: service messages, paid media, giveaways, giveaway winners, invoices and widget messages never are; check the kind of the Message before calling copy_message, or send its content anew with the matching send_* method.

```python
class CantCopyMessage(BadRequest)
```

## `CantCopyMessageContent`

Error (tgforge.errors). `error_code` 400 with a description containing “can't copy message content”: Telegram sends “Bad Request: can't copy message content” (the error catalogue).

What to do: The message was found but its content cannot be duplicated, as a quiz poll whose correct_option_ids are not known to the bot (it did not send the quiz): rebuild such a quiz with send_poll instead of copying it.

```python
class CantCopyMessageContent(BadRequest)
```

## `CantEditMessageWithoutNewContent`

Error (tgforge.errors). `error_code` 400 with a description containing “can't edit message without new content”: Telegram sends “Bad Request: can't edit message without new content” (the error catalogue).

What to do: An edit carried no new content: edit_message_text needs the new text; to change only the keyboard, call edit_message_reply_markup instead.

```python
class CantEditMessageWithoutNewContent(BadRequest)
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

## `CantFindMessageToCopy`

Error (tgforge.errors). `error_code` 400 with a description containing “can't find message to copy”: Telegram sends “Bad Request: can't find message to copy” (the error catalogue).

What to do: The message to copy was no longer there when the copy was made, most likely deleted at that moment: treat it like a deleted message and skip it, as no retry can bring it back.

```python
class CantFindMessageToCopy(BadRequest)
```

## `CantForceVideoProcessing`

Error (tgforge.errors). `error_code` 400 with a description containing “can't force video processing”: Telegram sends “Bad Request: can't force video processing” (the error catalogue).

What to do: Waiting for a video to be processed before posting is a scheduling option of user accounts: a bot sends the video right away, without any scheduling state.

```python
class CantForceVideoProcessing(BadRequest)
```

## `CantForwardMessagesToSpecificMessageThread`

Error (tgforge.errors). `error_code` 400 with a description containing “can't forward messages to a specific message thread”: Telegram sends “Bad Request: can't forward messages to a specific message thread” (the error catalogue).

What to do: message_thread_id was given for a chat where forwarding into a thread is not possible: pass it only for a topic of a forum supergroup or of a bot's private chat with topics, and leave it out for any other chat.

```python
class CantForwardMessagesToSpecificMessageThread(BadRequest)
```

## `CantForwardScheduledMessages`

Error (tgforge.errors). `error_code` 400 with a description containing “can't forward scheduled messages”: Telegram sends “Bad Request: can't forward scheduled messages” (the error catalogue).

What to do: A message of message_ids is a scheduled one, not posted yet: only sent messages can be forwarded, so forward it after it is posted, with the id of the posted message.

```python
class CantForwardScheduledMessages(BadRequest)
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

## `CantUnpinAllMessages`

Error (tgforge.errors). `error_code` 400 with a description containing “can't unpin all messages”: Telegram sends “Bad Request: can't unpin all messages” (the error catalogue).

What to do: Telegram refused to unpin every message of this chat or topic at once: unpin them one by one with unpin_chat_message and a message_id, after checking that the bot may pin messages there.

```python
class CantUnpinAllMessages(BadRequest)
```

## `CantUseForwardedMessage`

Error (tgforge.errors). `error_code` 400 with a description containing “can't use forwarded message”: Telegram sends “Bad Request: can't use forwarded message” (the error catalogue).

What to do: tdlib got a forwarded message as content without a copy request, which the Bot API's own methods never send: send the content with copy_message or the matching send_* method.

```python
class CantUseForwardedMessage(BadRequest)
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

## `DataInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “data_invalid”: Telegram sends “Bad Request: DATA_INVALID” (the error catalogue).

What to do: Telegram's servers rejected data the request refers to (DATA_INVALID), on a request about a message: check that chat_id and message_id still name an existing message of that chat.

```python
class DataInvalid(BadRequest)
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

## `InputMessageContentTypeMustBeInputMessageTextOr`

Error (tgforge.errors). `error_code` 400 with a description containing “input message content type must be inputmessagetext or inputmessagerichmessage”: Telegram sends “Bad Request: input message content type must be InputMessageText or inputMessageRichMessage” or “Bad Request: input message content type must be inputMessageText or inputMessageRichMessage” (the error catalogue).

What to do: Editing the text of a message accepts only new text (or a rich message): replace media with edit_message_media and change a caption with edit_message_caption.

```python
class InputMessageContentTypeMustBeInputMessageTextOr(BadRequest)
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

## `InvalidMessageIdentifier`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid message identifier”: Telegram sends “Bad Request: invalid message identifier” (the error catalogue).

What to do: message_id is not an identifier any sent message can have (zero, negative, or out of range): pass the int Message.message_id of a message of that chat, never an update_id or a value computed by hand.

```python
class InvalidMessageIdentifier(BadRequest)
```

## `InvalidMessageRepeatPeriodSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid message repeat period specified”: Telegram sends “Bad Request: invalid message repeat period specified” (the error catalogue).

What to do: The repeat period of a scheduled message is not one Telegram offers; bots cannot schedule at all, so send each repetition from a periodic job of your own.

```python
class InvalidMessageRepeatPeriodSpecified(BadRequest)
```

## `InvalidMessageSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid message specified”: Telegram sends “Bad Request: invalid message specified” (the error catalogue).

What to do: The message named cannot be used for this request in that chat: check that message_id names a message already sent in chat_id, and not one of another chat.

```python
class InvalidMessageSpecified(BadRequest)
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

## `MessageCantBeUsedInMethod`

Error (tgforge.errors). `error_code` 400 with a description containing “message can't be used in the method”: Telegram sends “Bad Request: message can't be used in the method” (the error catalogue).

What to do: The message exists but this method does not accept it: check that the message is of the kind the method's Bot API description names before calling it.

```python
class MessageCantBeUsedInMethod(BadRequest)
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

## `MessageIdentifiersMustBeInStrictlyIncreasingOrder`

Error (tgforge.errors). `error_code` 400 with a description containing “message identifiers must be in a strictly increasing order”: Telegram sends “Bad Request: message identifiers must be in a strictly increasing order” (the error catalogue).

What to do: message_ids of forward_messages / copy_messages must be sorted ascending without repeats: pass sorted(set(ids)), which also keeps the messages in the order they were sent.

```python
class MessageIdentifiersMustBeInStrictlyIncreasingOrder(BadRequest)
```

## `MessageIdsEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “message_ids_empty”: Telegram sends “Bad Request: MESSAGE_IDS_EMPTY” (the error catalogue).

What to do: Telegram's servers found no valid message among the ids given (MESSAGE_IDS_EMPTY): check that the messages of message_ids still exist in that chat.

```python
class MessageIdsEmpty(BadRequest)
```

## `MessageIsTooLong`

Error (tgforge.errors). `error_code` 400 with a description containing “message is too long”.

What to do: Message text is limited to 4096 characters (captions to 1024) after entity parsing: send it with split=True (send_message, send_<media> with a caption, reply_to, answer_to), which sends several messages.

```python
class MessageIsTooLong(BadRequest)
```

## `MessageIsTooOldToBeReSentAutomatically`

Error (tgforge.errors). `error_code` 400 with a description containing “message is too old to be re-sent automatically”: Telegram sends “Bad Request: message is too old to be re-sent automatically” (the error catalogue).

What to do: tdlib refused to re-send a failed message because it failed too long ago: send the content anew with the matching send_* method rather than relying on an automatic resend.

```python
class MessageIsTooOldToBeReSentAutomatically(BadRequest)
```

## `MessageNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “message not found”: Telegram sends “Bad Request: message not found” (the error catalogue).

What to do: The message was gone when Telegram acted on it (deleted meanwhile, or not in chat_id): take chat_id and message_id from the same Message; a deleted message cannot be used, so skip it.

```python
class MessageNotFound(BadRequest)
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

## `MessageToCopyNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “message to copy not found”: Telegram sends “Bad Request: message to copy not found” (the error catalogue).

What to do: copy_message / copy_messages found no message_id in from_chat_id: ids are counted per chat, so pass the chat the message was sent in as from_chat_id; the message may also have been deleted since the bot saw it.

```python
class MessageToCopyNotFound(BadRequest)
```

## `MessageToDeleteNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “message to delete not found”.

What to do: The message is already deleted or the chat_id / message_id pair is wrong; usually safe to ignore when cleaning up.

```python
class MessageToDeleteNotFound(BadRequest)
```

## `MessageToDeleteReactionsNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “message to delete reactions not found”: Telegram sends “Bad Request: message to delete reactions not found” (the error catalogue).

What to do: delete_message_reaction / delete_all_message_reactions found no message_id in chat_id: the message was deleted or belongs to another chat; nothing is left to remove, so this can usually be ignored.

```python
class MessageToDeleteReactionsNotFound(BadRequest)
```

## `MessageToEditNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “message to edit not found”.

What to do: The message was deleted or the chat_id / message_id pair is wrong: send a new message instead of editing.

```python
class MessageToEditNotFound(BadRequest)
```

## `MessageToForwardNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “message to forward not found”: Telegram sends “Bad Request: message to forward not found” (the error catalogue).

What to do: forward_message / forward_messages found no message_id in from_chat_id: take the id and from_chat_id from the same Message (message.chat.id, message.message_id); in a private chat the user may have deleted it.

```python
class MessageToForwardNotFound(BadRequest)
```

## `MessageToReactNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “message to react not found”: Telegram sends “Bad Request: message to react not found” (the error catalogue).

What to do: set_message_reaction found no message_id in chat_id: react only to messages of that chat the bot has seen in an update; a deleted message or one of another chat gives this error.

```python
class MessageToReactNotFound(BadRequest)
```

## `MessageToUnpinNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “message to unpin not found”: Telegram sends “Bad Request: message to unpin not found” (the error catalogue).

What to do: unpin_chat_message got a message_id that is no message of chat_id (deleted, or of another chat): leave message_id out to unpin the most recent pinned message, or take it from ChatFullInfo.pinned_message (get_chat).

```python
class MessageToUnpinNotFound(BadRequest)
```

## `MessageTooLong`

Error (tgforge.errors). `error_code` 400 with a description containing “message_too_long”: Telegram sends “Bad Request: MESSAGE_TOO_LONG” (the error catalogue).

What to do: Telegram's servers found the text too long (MESSAGE_TOO_LONG) in a request not checked before sending, such as an album's caption: shorten it, or send the rest as a separate message.

```python
class MessageTooLong(BadRequest)
```

## `MessageWasNotForwarded`

Error (tgforge.errors). `error_code` 400 with a description containing “message was not forwarded”: Telegram sends “Bad Request: message was not forwarded” (the error catalogue).

What to do: Telegram's servers accepted the forward but sent back no new message for it, as when the source message was deleted or became unavailable at that moment: check that it still exists in from_chat_id before forwarding again.

```python
class MessageWasNotForwarded(BadRequest)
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

## `MsgIdInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “msg_id_invalid”: Telegram sends “Bad Request: MSG_ID_INVALID” (the error catalogue).

What to do: Telegram's servers rejected a message identifier of the request (MSG_ID_INVALID): the id names no message of that chat as the server sees it; never reuse a message_id across chats or after the message was deleted.

```python
class MsgIdInvalid(BadRequest)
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
