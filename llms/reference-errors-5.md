# Errors (5)

## `ParameterShowCaptionAboveMediaMustBeSameForAll`

Error (tgforge.errors). `error_code` 400 with a description containing “parameter show_caption_above_media must be the same for all messages”: Telegram sends “Bad Request: parameter show_caption_above_media must be the same for all messages” (the error catalogue).

What to do: The items of the send_media_group album disagree on show_caption_above_media: give every InputMedia item of the album the same value, or leave it out of all of them.

```python
class ParameterShowCaptionAboveMediaMustBeSameForAll(BadRequest)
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

## `PerformerMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “performer must be encoded in utf-8”: Telegram sends “Bad Request: performer must be encoded in UTF-8” (the error catalogue).

What to do: Only tdlib's album covers of audio files give this, when an audio's performer is not valid UTF-8; tdlib makes them for user accounts only and skips one it can't make, so the Bot API's methods never return it: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class PerformerMustBeEncodedInUtf8(BadRequest)
```

## `PhoneNumberMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “phone number must be encoded in utf-8”: Telegram sends “Bad Request: phone number must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the phone_number of a contact: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class PhoneNumberMustBeEncodedInUtf8(BadRequest)
```

## `PhotoCantBeDeleted`

Error (tgforge.errors). `error_code` 400 with a description containing “photo can't be deleted”: Telegram sends “Bad Request: photo can't be deleted” (the error catalogue).

What to do: Telegram removed no profile photo when asked to delete one: check the current photos with get_user_profile_photos, and remove again only if there still is one.

```python
class PhotoCantBeDeleted(BadRequest)
```

## `PhotoExtInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “photo_ext_invalid”: Telegram sends “Bad Request: PHOTO_EXT_INVALID” (the error catalogue).

What to do: Telegram's servers refused the photo's file extension: send a photo whose URL or InputFile filename ends in .jpg, .jpeg, .gif, .png, .tif or .bmp, or send any other file with send_document.

```python
class PhotoExtInvalid(BadRequest)
```

## `PhotoHasUnsupportedExtension`

Error (tgforge.errors). `error_code` 400 with a description containing “photo has unsupported extension.

What to do: The photo's URL or file name must end in one of the extensions the message lists: use such a URL, or upload the image with InputFile(data, filename="photo.jpg").

```python
class PhotoHasUnsupportedExtension(BadRequest)
```

## `PhotoMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “photo must be non-empty”: Telegram sends “Bad Request: photo must be non-empty” (the error catalogue).

What to do: tdlib got the photo with no file in it; the Bot API server rejects a missing or empty photo itself ("there is no photo in the request"), also in the media of an InputMedia, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class PhotoMustBeNonEmpty(BadRequest)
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

## `PollOptionLinkMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “poll option link must be non-empty”: Telegram sends “Bad Request: poll option link must be non-empty” (the error catalogue).

What to do: The InputMediaLink of a poll option has an empty url: give it the HTTP URL to show, or leave the option's media out.

```python
class PollOptionLinkMustBeNonEmpty(BadRequest)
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

## `PollVotersCanBeRestrictedOnlyInChannelChats`

Error (tgforge.errors). `error_code` 400 with a description containing “poll voters can be restricted only in channel chats”: Telegram sends “Bad Request: poll voters can be restricted only in channel chats” (the error catalogue).

What to do: send_poll got country_codes for a chat that is not a channel: voters can be limited by country in channel chats only, so leave country_codes out elsewhere.

```python
class PollVotersCanBeRestrictedOnlyInChannelChats(BadRequest)
```

## `PollsCantBeSentToChannelDirectMessagesChats`

Error (tgforge.errors). `error_code` 400 with a description containing “polls can't be sent to channel direct messages chats”: Telegram sends “Bad Request: polls can't be sent to channel direct messages chats” (the error catalogue).

What to do: A channel's direct messages chat (Chat.is_direct_messages) takes no polls: send_poll got its chat_id, or forward_message(s) or copy_message(s) would put a poll there; send the poll to another chat.

```python
class PollsCantBeSentToChannelDirectMessagesChats(BadRequest)
```

## `PollsCantBeSentToPrivateChat`

Error (tgforge.errors). `error_code` 400 with a description containing “polls can't be sent to the private chat”: Telegram sends “Bad Request: polls can't be sent to the private chat” (the error catalogue).

What to do: tdlib refuses polls a user account sends to another user's private chat; bots may send polls to private chats, so a bot doesn't get this from the standard Bot API server; ask the operator of the one in use.

```python
class PollsCantBeSentToPrivateChat(BadRequest)
```

## `PostalCodeMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “postal code must be encoded in utf-8”: Telegram sends “Bad Request: postal code must be encoded in UTF-8” (the error catalogue).

What to do: tdlib checks the postal code of an address only in what a user sends (order info for a payment, a Telegram Passport address); no Bot API method sends an address, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class PostalCodeMustBeEncodedInUtf8(BadRequest)
```

## `PricePartLabelMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “price part label must be encoded in utf-8”: Telegram sends “Bad Request: price part label must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the label of a LabeledPrice: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class PricePartLabelMustBeEncodedInUtf8(BadRequest)
```

## `PricePartMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “price part must be non-empty”: Telegram sends “Bad Request: price part must be non-empty” (the error catalogue).

What to do: tdlib got an empty item in the prices of an invoice or a shipping option; the Bot API server builds every LabeledPrice it accepts (and answers a malformed one itself), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class PricePartMustBeNonEmpty(BadRequest)
```

## `PriorityMustBeBetween1And32`

Error (tgforge.errors). `error_code` 400 with a description containing “priority must be between 1 and 32”: Telegram sends “Bad Request: priority must be between 1 and 32” (the error catalogue).

What to do: Only a tdlib file download or upload with a priority out of 1-32 gives this; the Bot API server sets the priority itself (no method takes one), so a bot sees it only from a modified Bot API server; ask its operator.

```python
class PriorityMustBeBetween1And32(BadRequest)
```

## `ProfileTabMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “profile tab must be non-empty”: Telegram sends “Bad Request: profile tab must be non-empty” (the error catalogue).

What to do: tdlib got no profile tab where it needs one; the Bot API's methods never set a chat's profile tabs: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class ProfileTabMustBeNonEmpty(BadRequest)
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

## `ReactionSenderNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “reaction sender not found”: Telegram sends “Bad Request: reaction sender not found” (the error catalogue).

What to do: The user_id or actor_chat_id of delete_message_reaction or delete_all_message_reactions names a user or chat tdlib does not know: take it from the user or actor_chat of the message_reaction update that reported it.

```python
class ReactionSenderNotFound(BadRequest)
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

## `ScheduledMessageCantBePinned`

Error (tgforge.errors). `error_code` 400 with a description containing “scheduled message can't be pinned”: Telegram sends “Bad Request: scheduled message can't be pinned” (the error catalogue).

What to do: tdlib got a scheduled message's id to pin; the Bot API server passes every message_id of pin_chat_message as a sent message's id, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class ScheduledMessageCantBePinned(BadRequest)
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

## `SenderChatIdIsEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “sender_chat_id is empty”: Telegram sends “Bad Request: sender_chat_id is empty” (the error catalogue).

What to do: ban_chat_sender_chat or unban_chat_sender_chat had no sender_chat_id, or an empty one: pass the id of the channel or group to ban or unban, an int as the sender_chat of its message gave it.

```python
class SenderChatIdIsEmpty(BadRequest)
```

## `SenderChatIdIsNotValidInteger`

Error (tgforge.errors). `error_code` 400 with a description containing “sender_chat_id is not a valid integer”: Telegram sends “Bad Request: sender_chat_id is not a valid Integer” (the error catalogue).

What to do: The sender_chat_id of ban_chat_sender_chat or unban_chat_sender_chat is not an integer: pass the channel's or group's id as an int (such as message.sender_chat.id), never a "@username".

```python
class SenderChatIdIsNotValidInteger(BadRequest)
```

## `SenderChatMustBeSupergroupOrChannel`

Error (tgforge.errors). `error_code` 400 with a description containing “sender chat must be a supergroup or channel”: Telegram sends “Bad Request: sender chat must be a supergroup or channel” (the error catalogue).

What to do: tdlib got a local message whose sender chat is neither a supergroup nor a channel; the Bot API's methods never add local messages: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class SenderChatMustBeSupergroupOrChannel(BadRequest)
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

## `ServiceMessagesCantBePinned`

Error (tgforge.errors). `error_code` 400 with a description containing “service messages can't be pinned”: Telegram sends “Bad Request: service messages can't be pinned” (the error catalogue).

What to do: pin_chat_message got the message_id of a service message (a member joined, the title changed, a message was pinned, ...), which can't be pinned: pin an ordinary message of the chat.

```python
class ServiceMessagesCantBePinned(BadRequest)
```

## `ShippingOptionIdentifierMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “shipping option identifier must be encoded in utf-8”: Telegram sends “Bad Request: shipping option identifier must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the id of a ShippingOption: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class ShippingOptionIdentifierMustBeEncodedInUtf8(BadRequest)
```

## `ShippingOptionMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “shipping option must be non-empty”: Telegram sends “Bad Request: shipping option must be non-empty” (the error catalogue).

What to do: tdlib got an empty item in the shipping options of answer_shipping_query; the Bot API server builds every ShippingOption it accepts (and answers a malformed one itself), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class ShippingOptionMustBeNonEmpty(BadRequest)
```

## `ShippingOptionTitleMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “shipping option title must be encoded in utf-8”: Telegram sends “Bad Request: shipping option title must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the title of a ShippingOption: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class ShippingOptionTitleMustBeEncodedInUtf8(BadRequest)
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

## `StateMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “state must be encoded in utf-8”: Telegram sends “Bad Request: state must be encoded in UTF-8” (the error catalogue).

What to do: tdlib checks the state of an address only in what a user sends (order info for a payment, a Telegram Passport address); no Bot API method sends an address, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class StateMustBeEncodedInUtf8(BadRequest)
```

## `StickerFormatMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “sticker format must be non-empty”: Telegram sends “Bad Request: sticker format must be non-empty” (the error catalogue).

What to do: The sticker format was empty or "auto" (the format of an InputSticker or of set_sticker_set_thumbnail, the sticker_format of upload_sticker_file) and tdlib could not take one from the set (a new set, or stickers of different formats): pass "static", "animated" or "video".

```python
class StickerFormatMustBeNonEmpty(BadRequest)
```

## `StickerMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “sticker must be non-empty”: Telegram sends “Bad Request: sticker must be non-empty” (the error catalogue).

What to do: tdlib got a sticker message without its sticker; the Bot API server always builds one for send_sticker (and takes an inline query result's sticker from its sticker_file_id), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class StickerMustBeNonEmpty(BadRequest)
```

## `StickerMustNotBeNull`

Error (tgforge.errors). `error_code` 400 with a description containing “sticker must not be null”: Telegram sends “Bad Request: sticker must not be null” (the error catalogue).

What to do: tdlib got a chat or profile photo made from a sticker, without the sticker; no Bot API method sets such a photo, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class StickerMustNotBeNull(BadRequest)
```

## `StickerSetNameIsAlreadyOccupied`

Error (tgforge.errors). `error_code` 400 with a description containing “sticker set name is already occupied”: Telegram sends “Bad Request: sticker set name is already occupied” (the error catalogue).

What to do: A sticker set with this name already exists (PACK_SHORT_NAME_OCCUPIED): choose another name for create_new_sticker_set, still ending in "_by_<bot_username>", or add to the existing set with add_sticker_to_set if this bot created it.

```python
class StickerSetNameIsAlreadyOccupied(BadRequest)
```

## `StickerSetNameIsEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “sticker_set_name is empty”: Telegram sends “Bad Request: sticker_set_name is empty” (the error catalogue).

What to do: set_chat_sticker_set got an empty sticker_set_name: pass the name of the set; to remove the group sticker set, call delete_chat_sticker_set.

```python
class StickerSetNameIsEmpty(BadRequest)
```

## `StickerSetNameMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “sticker set name must be non-empty”: Telegram sends “Bad Request: sticker set name must be non-empty” (the error catalogue).

What to do: The name of the sticker set is empty, or nothing but spaces or dots (create_new_sticker_set, add_sticker_to_set, replace_sticker_in_set, set_sticker_set_title, set_sticker_set_thumbnail, set_custom_emoji_sticker_set_thumbnail, delete_sticker_set): pass the set's name, as in Sticker.set_name or the name of create_new_sticker_set.

```python
class StickerSetNameMustBeNonEmpty(BadRequest)
```

## `StickerSetNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “sticker set not found”: Telegram sends “Bad Request: sticker set not found” (the error catalogue).

What to do: No sticker set was found by the name given: the sticker_set_name of set_chat_sticker_set, or the name of a method that changes a set, names no existing set; check it with get_sticker_set, the set may have been deleted.

```python
class StickerSetNotFound(BadRequest)
```

## `StickerSetTitleMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “sticker set title must be non-empty”: Telegram sends “Bad Request: sticker set title must be non-empty” (the error catalogue).

What to do: The title of create_new_sticker_set or set_sticker_set_title is empty, or only spaces once Telegram trims it: pass 1-64 characters of visible text.

```python
class StickerSetTitleMustBeNonEmpty(BadRequest)
```

## `StickersetInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “stickerset_invalid”: Telegram sends “Bad Request: STICKERSET_INVALID” (the error catalogue).

What to do: Telegram's servers refused the sticker set as invalid, which tdlib takes for a deleted set: check the name given (get_sticker_set tells whether a set of that name exists); the methods that change a set work only on sets created by this bot.

```python
class StickersetInvalid(BadRequest)
```

## `StreetLineMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “street line must be encoded in utf-8”: Telegram sends “Bad Request: street line must be encoded in UTF-8” (the error catalogue).

What to do: tdlib checks the street lines of an address only in what a user sends (order info for a payment, a Telegram Passport address); no Bot API method sends an address, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class StreetLineMustBeEncodedInUtf8(BadRequest)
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

## `SuggestedTipAmountCantBeBiggerThanMaxTipAmount`

Error (tgforge.errors). `error_code` 400 with a description containing “suggested tip amount can't be bigger than max_tip_amount”: Telegram sends “Bad Request: suggested tip amount can't be bigger than max_tip_amount” (the error catalogue).

What to do: An amount of suggested_tip_amounts of send_invoice, create_invoice_link or an InputInvoiceMessageContent is over max_tip_amount (0 when left out): pass a max_tip_amount at least as big as the largest suggested tip.

```python
class SuggestedTipAmountCantBeBiggerThanMaxTipAmount(BadRequest)
```

## `SuggestedTipAmountMustBePositive`

Error (tgforge.errors). `error_code` 400 with a description containing “suggested tip amount must be positive”: Telegram sends “Bad Request: suggested tip amount must be positive” (the error catalogue).

What to do: The suggested_tip_amounts of send_invoice, create_invoice_link or an InputInvoiceMessageContent hold an amount of 0 or less: give only positive amounts, in the smallest units of the currency.

```python
class SuggestedTipAmountMustBePositive(BadRequest)
```

## `SupergroupIsTooSmall`

Error (tgforge.errors). `error_code` 400 with a description containing “the supergroup is too small”: Telegram sends “Bad Request: the supergroup is too small” (the error catalogue).

What to do: tdlib refused a supergroup's hidden members or aggressive anti-spam checks, as it has fewer members than Telegram requires for them; the Bot API's methods never change those settings: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class SupergroupIsTooSmall(BadRequest)
```

## `SupergroupNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “supergroup not found”: Telegram sends “Bad Request: supergroup not found” (the error catalogue).

What to do: tdlib did not know the supergroup or channel of the request: take its chat_id from an update of that chat (a private one is reachable only while the bot is in it), not from elsewhere.

```python
class SupergroupNotFound(BadRequest)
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

## `TheChatIsNotAForum`

Error (tgforge.errors). `error_code` 400 with a description containing “the chat is not a forum”: Telegram sends “Bad Request: the chat is not a forum” (the error catalogue).

What to do: The forum topic method got a chat without topics: a supergroup with its topics off (Chat.is_forum not set; its administrators turn them on), or a private chat while the bot's topics are off (set_my_settings with has_topics_enabled=True turns them on).

```python
class TheChatIsNotAForum(BadRequest)
```

## `ThereAreNoMessagesToForward`

Error (tgforge.errors). `error_code` 400 with a description containing “there are no messages to forward”: Telegram sends “Bad Request: there are no messages to forward” (the error catalogue).

What to do: forward_messages / copy_messages got an empty message_ids: pass 1 to 100 identifiers, and skip the call when there is nothing to forward.

```python
class ThereAreNoMessagesToForward(BadRequest)
```

## `ThereAreNoMessagesToSend`

Error (tgforge.errors). `error_code` 400 with a description containing “there are no messages to send”: Telegram sends “Bad Request: there are no messages to send” (the error catalogue).

What to do: send_media_group got an empty media list: an album holds 2-10 items, so pass at least two.

```python
class ThereAreNoMessagesToSend(BadRequest)
```

## `ThereCanBeAtMost4SuggestedTipAmounts`

Error (tgforge.errors). `error_code` 400 with a description containing “there can be at most 4 suggested tip amounts”: Telegram sends “Bad Request: there can be at most 4 suggested tip amounts” (the error catalogue).

What to do: The suggested_tip_amounts of send_invoice, create_invoice_link or an InputInvoiceMessageContent hold more than 4 amounts: pass at most 4.

```python
class ThereCanBeAtMost4SuggestedTipAmounts(BadRequest)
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

## `ThereIsNoLiveLocationInMessageToEdit`

Error (tgforge.errors). `error_code` 400 with a description containing “there is no live location in the message to edit”: Telegram sends “Bad Request: there is no live location in the message to edit” (the error catalogue).

What to do: edit_message_live_location and stop_message_live_location work only on a live location (one sent with a live_period), and this message is not one: check chat_id and message_id.

```python
class ThereIsNoLiveLocationInMessageToEdit(BadRequest)
```

## `ThereMustBeAtLeastOnePricePart`

Error (tgforge.errors). `error_code` 400 with a description containing “there must be at least one price part”: Telegram sends “Bad Request: there must be at least one price part” (the error catalogue).

What to do: The prices of send_invoice, create_invoice_link, an InputInvoiceMessageContent or a ShippingOption of answer_shipping_query are an empty list: give at least one LabeledPrice (exactly one for payments in Telegram Stars).

```python
class ThereMustBeAtLeastOnePricePart(BadRequest)
```

## `ThereMustBeAtLeastOneShippingOption`

Error (tgforge.errors). `error_code` 400 with a description containing “there must be at least one shipping option”: Telegram sends “Bad Request: there must be at least one shipping option” (the error catalogue).

What to do: answer_shipping_query reached tdlib without a shipping option. With ok=True, pass at least one ShippingOption in shipping_options. With ok=False the Bot API server sends no options, and the tdlib it is built with refuses that too, so the error_message can't be delivered; nothing in the request avoids it.

```python
class ThereMustBeAtLeastOneShippingOption(BadRequest)
```

## `TitleMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “title must be encoded in utf-8”: Telegram sends “Bad Request: title must be encoded in UTF-8” (the error catalogue).

What to do: Only tdlib's album covers of audio files (made from their title and performer, for user accounts only) give this, and tdlib skips a cover it can't make, so the Bot API's methods never return it: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class TitleMustBeEncodedInUtf8(BadRequest)
```

## `TitleMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “title must be non-empty”: Telegram sends “Bad Request: title must be non-empty” (the error catalogue).

What to do: set_chat_title got a title that is empty, or only spaces once Telegram trims it: pass 1-128 characters of visible text.

```python
class TitleMustBeNonEmpty(BadRequest)
```

## `TitleOrPerformerMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “title or performer must be non-empty”: Telegram sends “Bad Request: title or performer must be non-empty” (the error catalogue).

What to do: Only tdlib's album covers of audio files give this, for an audio with neither a title nor a performer; tdlib makes them for user accounts only and then just shows no cover, so the Bot API's methods never return it: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class TitleOrPerformerMustBeNonEmpty(BadRequest)
```

## `ToggleDialogPinFailed`

Error (tgforge.errors). `error_code` 400 with a description containing “toggle dialog pin failed”: Telegram sends “Bad Request: toggle dialog pin failed” (the error catalogue).

What to do: Pinning a chat in the chat list failed; that is a user account's action, which no Bot API method does: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class ToggleDialogPinFailed(BadRequest)
```

## `TooBigAmountOfCurrencySpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “too big amount of the currency specified”: Telegram sends “Bad Request: too big amount of the currency specified” (the error catalogue).

What to do: A LabeledPrice.amount of the prices of send_invoice, create_invoice_link, an InputInvoiceMessageContent or a ShippingOption is over 999999999999 or under -999999999999: pass each amount in the smallest units of the currency (145 for US$ 1.45).

```python
class TooBigAmountOfCurrencySpecified(BadRequest)
```

## `TooBigOffsetSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “too big offset specified; trending sticker sets can be received only consequently”: Telegram sends “Bad Request: too big offset specified; trending sticker sets can be received only consequently” (the error catalogue).

What to do: tdlib was asked for trending sticker sets (a list for user accounts) at an offset past the sets loaded so far; no Bot API method asks for trending sticker sets, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class TooBigOffsetSpecified(BadRequest)
```
