# Errors (2)

## `MessageNotModified`

Error (tgforge.errors). `error_code` 400 with a description containing “message is not modified”.

What to do: The new text, entities and reply markup equal the current ones: skip the edit when nothing changed, or ignore this error.

```python
class MessageNotModified(BadRequest)
```

## `MessagePollNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “message poll not found”: Telegram sends “Bad Request: message poll not found” (the error catalogue).

What to do: stop_poll could not read the poll back after stopping it (the message was deleted or changed meanwhile): the poll is most likely stopped already; check the chat instead of retrying.

```python
class MessagePollNotFound(BadRequest)
```

## `MessageSenderMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “message sender must be non-empty”: Telegram sends “Bad Request: message sender must be non-empty” (the error catalogue).

What to do: No sender was given where the method needs one: delete_message_reaction and delete_all_message_reactions take user_id for a user's reactions or actor_chat_id for a chat's; pass one of them.

```python
class MessageSenderMustBeNonEmpty(BadRequest)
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

## `MessageWithPollToStopNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “message with poll to stop not found”: Telegram sends “Bad Request: message with poll to stop not found” (the error catalogue).

What to do: stop_poll found no message_id in chat_id: the poll message was deleted or belongs to another chat; take both from the Message that send_poll returned.

```python
class MessageWithPollToStopNotFound(BadRequest)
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

## `PollCantBeStopped`

Error (tgforge.errors). `error_code` 400 with a description containing “poll can't be stopped”: Telegram sends “Bad Request: poll can't be stopped” (the error catalogue).

What to do: The poll is not one the bot may stop: stop_poll works on polls the bot sent itself, or, with business_connection_id, on polls sent on behalf of that business account.

```python
class PollCantBeStopped(BadRequest)
```

## `PollCantHaveMoreThan`

Error (tgforge.errors). `error_code` 400 with a description containing “poll can't have more than”: Telegram sends “Bad Request: poll can't have more than … options” (the error catalogue).

What to do: send_poll's options list is longer than the limit in the message (the Bot API documents 1-12 options): drop options, or split the question into two polls.

```python
class PollCantHaveMoreThan(BadRequest)
```

## `PollHasAlreadyBeenClosed`

Error (tgforge.errors). `error_code` 400 with a description containing “poll has already been closed”: Telegram sends “Bad Request: poll has already been closed” (the error catalogue).

What to do: The poll is closed already (stopped before, closed by open_period or close_date, or sent with is_closed=True): nothing is left to stop, so this can be ignored.

```python
class PollHasAlreadyBeenClosed(BadRequest)
```

## `PollMustHaveAtLeastOneAnswerOption`

Error (tgforge.errors). `error_code` 400 with a description containing “poll must have at least one answer option”: Telegram sends “Bad Request: poll must have at least one answer option” (the error catalogue).

What to do: send_poll's options is empty: give 1-12 InputPollOption items, each with a text of 1-100 characters.

```python
class PollMustHaveAtLeastOneAnswerOption(BadRequest)
```

## `PollOptionMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “poll option must be non-empty”: Telegram sends “Bad Request: poll option must be non-empty” (the error catalogue).

What to do: An option of send_poll reached Telegram without content: make every item of options an InputPollOption with a text of 1-100 characters, never None.

```python
class PollOptionMustBeNonEmpty(BadRequest)
```

## `PollOptionsLengthMustNotExceed`

Error (tgforge.errors). `error_code` 400 with a description containing “poll options length must not exceed”: Telegram sends “Bad Request: poll options length must not exceed …” (the error catalogue).

What to do: An InputPollOption.text is longer than the limit in the message (1-100 characters): shorten the option, and put the details into the question or the poll's description.

```python
class PollOptionsLengthMustNotExceed(BadRequest)
```

## `PollQuestionLengthMustNotExceed`

Error (tgforge.errors). `error_code` 400 with a description containing “poll question length must not exceed”: Telegram sends “Bad Request: poll question length must not exceed …” (the error catalogue).

What to do: send_poll's question is longer than the limit in the message (1-300 characters): shorten it, and put the rest into description (0-1024 characters).

```python
class PollQuestionLengthMustNotExceed(BadRequest)
```

## `PollTypeMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “poll type must be non-empty”: Telegram sends “Bad Request: poll type must be non-empty” (the error catalogue).

What to do: The poll reached Telegram without a type: pass type="regular" or type="quiz" to send_poll, or leave type out for a regular poll.

```python
class PollTypeMustBeNonEmpty(BadRequest)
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

## `ReferenceNameMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “reference name must be encoded in utf-8”: Telegram sends “Bad Request: reference name must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in a reference name (RichTextReference.name or RichTextReferenceLink.reference_name): the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class ReferenceNameMustBeEncodedInUtf8(BadRequest)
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

## `RichTextEmailAddressMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “rich text email address must be encoded in utf-8”: Telegram sends “Bad Request: rich text email address must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in RichTextEmailAddress.email_address: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class RichTextEmailAddressMustBeEncodedInUtf8(BadRequest)
```

## `RichTextMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “rich text must be encoded in utf-8”: Telegram sends “Bad Request: rich text must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in a plain-text part of a RichText of the rich message: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class RichTextMustBeEncodedInUtf8(BadRequest)
```

## `RichTextPhoneNumberMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “rich text phone number must be encoded in utf-8”: Telegram sends “Bad Request: rich text phone number must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in RichTextPhoneNumber.phone_number: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class RichTextPhoneNumberMustBeEncodedInUtf8(BadRequest)
```

## `RichTextUrlMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “rich text url must be encoded in utf-8”: Telegram sends “Bad Request: rich text URL must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in RichTextUrl.url: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class RichTextUrlMustBeEncodedInUtf8(BadRequest)
```

## `SaveDraftFailed`

Error (tgforge.errors). `error_code` 400 with a description containing “save draft failed”: Telegram sends “Bad Request: save draft failed” (the error catalogue).

What to do: Telegram's servers did not save the draft: if it came from send_message_draft or send_rich_message_draft, skip that update of the preview (a draft is temporary anyway) and send the final message as usual.

```python
class SaveDraftFailed(BadRequest)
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

## `StateHashMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “state hash must be encoded in utf-8”: Telegram sends “Bad Request: state hash must be encoded in UTF-8” (the error catalogue).

What to do: tdlib checks a state hash only in message content the Bot API's methods never build (no request of a bot has such a parameter): seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class StateHashMustBeEncodedInUtf8(BadRequest)
```

## `StateHashMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “state hash must be non-empty”: Telegram sends “Bad Request: state hash must be non-empty” (the error catalogue).

What to do: tdlib requires a state hash only in message content that no Bot API method sends: seen from a bot, the Bot API server in use is a modified one, so report the request to its operator.

```python
class StateHashMustBeNonEmpty(BadRequest)
```

## `SuggestedPostNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “suggested post not found”: Telegram sends “Bad Request: suggested post not found” (the error catalogue).

What to do: approve_suggested_post / decline_suggested_post found no message_id in chat_id: pass the direct messages chat and the id of the suggested post message from its update; a deleted post cannot be approved.

```python
class SuggestedPostNotFound(BadRequest)
```

## `SuggestedPostsCanBeSentOnlyToChannelDirectMessages`

Error (tgforge.errors). `error_code` 400 with a description containing “suggested posts can be sent only to channel direct messages”: Telegram sends “Bad Request: suggested posts can be sent only to channel direct messages” (the error catalogue).

What to do: suggested_post_parameters works only in the direct messages chat of a channel (Chat.is_direct_messages): leave it out when sending to any other chat.

```python
class SuggestedPostsCanBeSentOnlyToChannelDirectMessages(BadRequest)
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

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the text given with parse_mode: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class TextMustBeEncodedInUtf8(BadRequest)
```

## `TextMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “text must be non-empty”: Telegram sends “Bad Request: text must be non-empty” (the error catalogue).

What to do: Nothing visible is left of the text once Telegram strips the whitespace and invisible characters around it: put at least one visible character into it, or leave the optional text out.

```python
class TextMustBeNonEmpty(BadRequest)
```

## `ThereAreNoMessagesToForward`

Error (tgforge.errors). `error_code` 400 with a description containing “there are no messages to forward”: Telegram sends “Bad Request: there are no messages to forward” (the error catalogue).

What to do: forward_messages / copy_messages got an empty message_ids: pass 1 to 100 identifiers, and skip the call when there is nothing to forward.

```python
class ThereAreNoMessagesToForward(BadRequest)
```

## `ThereIsNoCaptionInMessageToEdit`

Error (tgforge.errors). `error_code` 400 with a description containing “there is no caption in the message to edit”: Telegram sends “Bad Request: there is no caption in the message to edit” (the error catalogue).

What to do: edit_message_caption on a message that cannot carry a caption (a text message, a sticker, a poll, ...): edit a text message with edit_message_text; captions belong to photos, videos, animations, audio, documents, voice messages and paid media only.

```python
class ThereIsNoCaptionInMessageToEdit(BadRequest)
```

## `ThereIsNoChecklistInMessageToEdit`

Error (tgforge.errors). `error_code` 400 with a description containing “there is no checklist in the message to edit”: Telegram sends “Bad Request: there is no checklist in the message to edit” (the error catalogue).

What to do: edit_message_checklist got a message that is not a checklist: edit only a message sent with send_checklist; the other kinds of message have their own edit_message_* methods.

```python
class ThereIsNoChecklistInMessageToEdit(BadRequest)
```

## `TooManyCountriesSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “too many countries specified”: Telegram sends “Bad Request: too many countries specified” (the error catalogue).

What to do: send_poll's country_codes lists more countries than allowed (the Bot API documents 0-12): narrow the list, or leave it empty to let users from every country vote.

```python
class TooManyCountriesSpecified(BadRequest)
```

## `TooManyMessagesToForward`

Error (tgforge.errors). `error_code` 400 with a description containing “too many messages to forward”: Telegram sends “Bad Request: too many messages to forward” (the error catalogue).

What to do: message_ids of forward_messages / copy_messages holds more than 100 identifiers: send them in chunks of at most 100, e.g. ids[i:i + 100] for i in range(0, len(ids), 100).

```python
class TooManyMessagesToForward(BadRequest)
```

## `TooManyRequests`

Error (tgforge.errors). `error_code` 429: flood control; `retry_after` says how many seconds to wait.

What to do: Wait retry_after seconds before repeating the request and send less often to this chat.

```python
class TooManyRequests(TelegramError)
```

## `TopicClosed`

Error (tgforge.errors). `error_code` 400 with a description containing “topic_closed”: Telegram sends “Bad Request: TOPIC_CLOSED” (the error catalogue).

What to do: The forum topic of message_thread_id is closed (TOPIC_CLOSED): a bot that is an administrator with can_manage_topics can reopen it with reopen_forum_topic; otherwise send to another topic.

```python
class TopicClosed(BadRequest)
```

## `TopicHasNoDrafts`

Error (tgforge.errors). `error_code` 400 with a description containing “topic has no drafts”: Telegram sends “Bad Request: topic has no drafts” (the error catalogue).

What to do: The topic the draft was meant for cannot hold drafts: if this comes from send_message_draft or send_rich_message_draft with message_thread_id, leave the draft out and send the final message directly.

```python
class TopicHasNoDrafts(BadRequest)
```

## `UnallowedMediaSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “unallowed media specified”: Telegram sends “Bad Request: unallowed media specified” (the error catalogue).

What to do: A media item of the rich message is of a kind or source Telegram does not allow there: use the InputMedia types InputRichMessageMedia.media lists, and in send_rich_message_draft only files already on Telegram (a file_id).

```python
class UnallowedMediaSpecified(BadRequest)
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

## `UnknownChatIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “unknown chat identifier specified”: Telegram sends “Bad Request: unknown chat identifier specified” (the error catalogue).

What to do: A chat given as a sender (actor_chat_id of delete_message_reaction or delete_all_message_reactions) is not a chat the bot knows: take the id from an update, e.g. MessageReactionUpdated.actor_chat.id.

```python
class UnknownChatIdentifierSpecified(BadRequest)
```

## `UnknownUserIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “unknown user identifier specified”: Telegram sends “Bad Request: unknown user identifier specified” (the error catalogue).

What to do: The user_id names a user the bot has not met, so Telegram cannot resolve it: use the id of a user from an update the bot received (a message, a reaction), as an int.

```python
class UnknownUserIdentifierSpecified(BadRequest)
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

## `UseDraftMessageContentInputRichMessageInsteadOf`

Error (tgforge.errors). `error_code` 400 with a description containing “use draftmessagecontentinputrichmessage instead of draftmessagecontentrichmessage”: Telegram sends “Bad Request: use draftMessageContentInputRichMessage instead of draftMessageContentRichMessage” (the error catalogue).

What to do: tdlib got a received rich message (draftMessageContentRichMessage) as the content of a draft, where it takes only the input form; the Bot API server builds that form itself, so a bot's request should never cause it: report it, with the request, to the operator of the Bot API server.

```python
class UseDraftMessageContentInputRichMessageInsteadOf(BadRequest)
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

## `WrongPhoneNumberSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong phone number specified”: Telegram sends “Bad Request: wrong phone number specified” (the error catalogue).

What to do: Telegram's servers rejected the contact sent with send_contact, without more detail: check that phone_number is a real phone number.

```python
class WrongPhoneNumberSpecified(BadRequest)
```

## `WrongPollDataSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong poll data specified”: Telegram sends “Bad Request: wrong poll data specified” (the error catalogue).

What to do: Telegram's servers rejected the poll as sent without naming the part at fault: compare the question, the options, the quiz fields and any media with the limits documented for send_poll.

```python
class WrongPollDataSpecified(BadRequest)
```

## `WrongPollMessageSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong poll message specified”: Telegram sends “Bad Request: wrong poll message specified” (the error catalogue).

What to do: Telegram cannot stop a poll in this message: stop_poll takes only a poll message already sent, by the message_id send_poll returned, in the same chat.

```python
class WrongPollMessageSpecified(BadRequest)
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
