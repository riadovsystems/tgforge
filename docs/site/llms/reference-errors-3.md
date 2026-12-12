# Errors (3)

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

## `RemoteFileIdentifierMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “remote file identifier must be non-empty”: Telegram sends “Bad Request: remote file identifier must be non-empty” (the error catalogue).

What to do: An empty str was given as a file_id: pass the file_id of a file from an update, or upload the file with InputFile.

```python
class RemoteFileIdentifierMustBeNonEmpty(BadRequest)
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

## `SendingOfInternalDatabaseFilesIsForbidden`

Error (tgforge.errors). `error_code` 400 with a description containing “sending of internal database files is forbidden”: Telegram sends “Bad Request: sending of internal database files is forbidden” (the error catalogue).

What to do: The file:// URI given to the local Bot API server names one of the server's own database files, which it never uploads: copy the file you meant to send out of the server's working directory, or upload it with InputFile.

```python
class SendingOfInternalDatabaseFilesIsForbidden(BadRequest)
```

## `ServerError`

Error (tgforge.errors). `error_code` 500–599: a failure on Telegram's side.

What to do: Retry later with a backoff; the request itself may be fine.

```python
class ServerError(TelegramError)
```

## `SizeOfPhotoIsTooBig`

Error (tgforge.errors). `error_code` 400 with a description containing “size of the photo is too big”: Telegram sends “Bad Request: size of the photo is too big” (the error catalogue).

What to do: The photo file is bigger than a photo may be (the Bot API documents 10 MB for photos): compress or downscale the image, or send it with send_document to keep it as it is.

```python
class SizeOfPhotoIsTooBig(BadRequest)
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

## `UnexpectedConversionType`

Error (tgforge.errors). `error_code` 400 with a description containing “unexpected conversion type”: Telegram sends “Bad Request: unexpected conversion type” (the error catalogue).

What to do: The file_id is one of a thumbnail tdlib generates itself, naming a conversion tdlib does not take (only its map and audio cover thumbnails): pass such a file_id exactly as received; this one was changed or made elsewhere.

```python
class UnexpectedConversionType(BadRequest)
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

## `UnknownGenerationId`

Error (tgforge.errors). `error_code` 400 with a description containing “unknown generation_id”: Telegram sends “Bad Request: unknown generation_id” (the error catalogue).

What to do: Only tdlib's file generation requests (a generation_id tdlib does not know) give this, and the Bot API's methods never call them: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class UnknownGenerationId(BadRequest)
```

## `UnknownProfilePhotoIdSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “unknown profile photo id specified”: Telegram sends “Bad Request: unknown profile photo ID specified” (the error catalogue).

What to do: tdlib got, as the account's new profile photo, the id of a previous profile photo it does not know; set_my_profile_photo sends only a new upload, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class UnknownProfilePhotoIdSpecified(BadRequest)
```

## `UnknownProfilePhotoIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “unknown profile photo identifier specified”: Telegram sends “Bad Request: unknown profile photo identifier specified” (the error catalogue).

What to do: tdlib got, as a chat's new photo, the id of a previous profile photo it does not know; set_chat_photo sends only a new upload, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class UnknownProfilePhotoIdentifierSpecified(BadRequest)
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

## `UrlMustBeInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “url must be in utf-8”: Telegram sends “Bad Request: URL must be in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in an HTTP URL given as a file: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class UrlMustBeInUtf8(BadRequest)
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

## `UserRestrictedReceivingOfVideoNoteMessages`

Error (tgforge.errors). `error_code` 400 with a description containing “user restricted receiving of video note messages”: Telegram sends “Bad Request: user restricted receiving of video note messages” (the error catalogue).

What to do: The user's privacy settings do not let the bot send video notes to them: send the clip with send_video instead, or as a document.

```python
class UserRestrictedReceivingOfVideoNoteMessages(BadRequest)
```

## `UserRestrictedReceivingOfVoiceNoteMessages`

Error (tgforge.errors). `error_code` 400 with a description containing “user restricted receiving of voice note messages”: Telegram sends “Bad Request: user restricted receiving of voice note messages” (the error catalogue).

What to do: The user's privacy settings do not let the bot send voice messages to them: send the recording with send_audio or send_document instead, or write the message as text.

```python
class UserRestrictedReceivingOfVoiceNoteMessages(BadRequest)
```

## `VideoMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “video must be non-empty”: Telegram sends “Bad Request: video must be non-empty” (the error catalogue).

What to do: tdlib got the video with no file in it; the Bot API server rejects a missing or empty video itself ("there is no video in the request"), also in the media of an InputMedia, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class VideoMustBeNonEmpty(BadRequest)
```

## `VideoNoteMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “video note must be non-empty”: Telegram sends “Bad Request: video note must be non-empty” (the error catalogue).

What to do: tdlib got the video note with no file in it; the Bot API server rejects a missing or empty video note itself ("there is no video note in the request"), also in the media of an InputMedia, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class VideoNoteMustBeNonEmpty(BadRequest)
```

## `VoiceNoteMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “voice note must be non-empty”: Telegram sends “Bad Request: voice note must be non-empty” (the error catalogue).

What to do: tdlib got the voice message with no file in it; the Bot API server rejects a missing or empty voice itself ("there is no voice in the request"), also in the media of an InputMedia, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class VoiceNoteMustBeNonEmpty(BadRequest)
```

## `WebhookActive`

Error (tgforge.errors). `error_code` 409 with a description containing “can't use getupdates method while webhook is active”.

What to do: A webhook is set for this bot: call delete_webhook before long polling, or keep receiving updates through the webhook.

```python
class WebhookActive(Conflict)
```

## `WidthOfPhotoIsTooBig`

Error (tgforge.errors). `error_code` 400 with a description containing “width of the photo is too big”: Telegram sends “Bad Request: width of the photo is too big” (the error catalogue).

What to do: Telegram took the photo's width as out of range: downscale the image (the Bot API documents width + height at most 10000) or send it with send_document.

```python
class WidthOfPhotoIsTooBig(BadRequest)
```

## `WrongFileIdOrFileIsTemporarilyUnavailable`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong file_id or the file is temporarily unavailable”: Telegram sends “Bad Request: wrong file_id or the file is temporarily unavailable” (the error catalogue).

What to do: The Bot API server's download of the file for get_file stopped unfinished (any failed download ends so): call get_file again later; if it keeps failing, the file_id is not one this bot can download (file_ids are per bot).

```python
class WrongFileIdOrFileIsTemporarilyUnavailable(BadRequest)
```

## `WrongFileIdentifier`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong file identifier/http url specified”.

What to do: The file_id is malformed or belongs to another bot, or Telegram could not download the URL: upload the file itself with InputFile.

```python
class WrongFileIdentifier(BadRequest)
```

## `WrongFileType`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong file type”: Telegram sends “Bad Request: wrong file type” (the error catalogue).

What to do: Telegram found the file to be of another kind than the method takes (an audio, or a sticker of the sticker_format given): send a file of the kind the parameter names, or a file of another kind with send_document.

```python
class WrongFileType(BadRequest)
```

## `WrongHttpUrlSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong http url specified”: Telegram sends “Bad Request: wrong HTTP URL specified” (the error catalogue).

What to do: Telegram's servers refused the HTTP URL given as a file as no valid web address: pass a full http:// or https:// URL of a publicly reachable file, or download the file yourself and upload it with InputFile.

```python
class WrongHttpUrlSpecified(BadRequest)
```

## `WrongMainFrameTimestampSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong main frame timestamp specified”: Telegram sends “Bad Request: wrong main frame timestamp specified” (the error catalogue).

What to do: main_frame_timestamp of the InputProfilePhotoAnimated is negative or beyond the length tdlib allows for a profile animation: pass the second of a frame within the animation, or leave it unset (0.0).

```python
class WrongMainFrameTimestampSpecified(BadRequest)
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

## `WrongRemoteFileIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong remote file identifier specified”: Telegram sends “Bad Request: wrong remote file identifier specified: …” (the error catalogue).

What to do: A str given as a file is neither an HTTP URL nor a file_id: it is not valid base64url (the text after the colon says what is wrong): pass the file_id exactly as received, or wrap a local file in InputFile(path).

```python
class WrongRemoteFileIdentifierSpecified(BadRequest)
```

## `WrongRemoteFileIdentifierSpecifiedCantUnserializeIt`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong remote file identifier specified: can't unserialize it”, the text of `WrongRemoteFileIdentifierSpecified` around “Bad Request: wrong remote file identifier specified: can't unserialize it”, or that text alone (the error catalogue).

What to do: The str given as a file decodes as base64url but holds no file tdlib can read: pass the file_id field exactly as received (not the file_unique_id, not cut or changed), or upload the file with InputFile.

```python
class WrongRemoteFileIdentifierSpecifiedCantUnserializeIt(WrongRemoteFileIdentifierSpecified)
```

## `WrongRemoteFileIdentifierSpecifiedCantUnserializeItWrong`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong remote file identifier specified: can't unserialize it.

What to do: The str given as a file decodes as base64url but does not end in the version mark of a file_id, so it is none: pass the file_id field (not the file_unique_id) exactly as received, or upload the file with InputFile.

```python
class WrongRemoteFileIdentifierSpecifiedCantUnserializeItWrong(WrongRemoteFileIdentifierSpecified)
```

## `WrongVideoNoteLength`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong video note length”: Telegram sends “Bad Request: wrong video note length” (the error catalogue).

What to do: send_video_note's length (the side of the square video in pixels) is out of the range Telegram accepts, e.g. negative: leave length unset, or pass the real side of the video.

```python
class WrongVideoNoteLength(BadRequest)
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
