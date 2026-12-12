# Errors (3)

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

## `UnknownGenerationId`

Error (tgforge.errors). `error_code` 400 with a description containing “unknown generation_id”: Telegram sends “Bad Request: unknown generation_id” (the error catalogue).

What to do: Only tdlib's file generation requests (a generation_id tdlib does not know) give this, and the Bot API's methods never call them: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class UnknownGenerationId(BadRequest)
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
