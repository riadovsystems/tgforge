# Errors (9)

## `PostalCodeMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “postal code must be encoded in utf-8”: Telegram sends “Bad Request: postal code must be encoded in UTF-8” (the error catalogue).

What to do: tdlib checks the postal code of an address only in what a user sends (order info for a payment, a Telegram Passport address); no Bot API method sends an address, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class PostalCodeMustBeEncodedInUtf8(BadRequest)
```

## `PremiumAccountRequired`

Error (tgforge.errors). `error_code` 400 with a description containing “premium_account_required”: Telegram sends “Bad Request: PREMIUM_ACCOUNT_REQUIRED” (the error catalogue).

What to do: Telegram's code for an action that only a Telegram Premium account may take (PREMIUM_ACCOUNT_REQUIRED), which tdlib knows from posting stories: the account the request acts for lacks Telegram Premium, which the bot can't change, so leave the action out for that account.

```python
class PremiumAccountRequired(BadRequest)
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

## `ResultIsFalse`

Error (tgforge.errors). `error_code` 400 with a description containing “result is false”: Telegram sends “Bad Request: result is false” (the error catalogue).

What to do: Telegram's servers answered false to reordering the pinned chats or the installed sticker sets, actions of a user account; tdlib refuses them to bots and never passes this answer on to a request, so the Bot API never returns it.

```python
class ResultIsFalse(BadRequest)
```

## `ResultIsntSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “result isn't specified”: Telegram sends “Bad Request: result isn't specified” (the error catalogue).

What to do: result of save_prepared_inline_message, answer_web_app_query or answer_guest_query is missing or an empty str (tgforge leaves out a None): pass one InlineQueryResult.

```python
class ResultIsntSpecified(BadRequest)
```

## `RichBlockCaptionMustBeObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inputrichblock: …richblockcaption must be an object”, the text of `CantParseInputRichBlock` around “Bad Request: richBlockCaption must be an object” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: The caption of a collage, slideshow, map or media block of an InputRichMessage is no JSON object (a str, for example): pass a RichBlockCaption, such as RichBlockCaption(text="A view of the bay"); only a table takes a RichText as its caption. In a result of answer_inline_query the text raises CantParseInlineQueryResult.

```python
class RichBlockCaptionMustBeObject(CantParseInputRichBlock)
```

## `RichBlockTableCellMustBeObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inputrichblock: …richblocktablecell must be an object”, the text of `CantParseInputRichBlock` around “Bad Request: richBlockTableCell must be an object” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: A cell in cells of an InputRichBlockTable is no JSON object (a str, for example); the text comes after "Can't parse InputRichBlock: Can't parse PageBlockTableCell: ", this class too. Pass rows of RichBlockTableCell objects, such as [[RichBlockTableCell(text="A1", align="left", valign="top")]]. In a result of answer_inline_query the text raises CantParseInlineQueryResult.

```python
class RichBlockTableCellMustBeObject(CantParseInputRichBlock)
```

## `RichMessageMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “rich message must be non-empty”: Telegram sends “Bad Request: rich message must be non-empty” (the error catalogue).

What to do: rich_message of send_rich_message or send_rich_message_draft is missing or an empty str (of edit_message_text or edit_ephemeral_message_text an empty str), or an InputRichMessage has none of blocks, markdown and html, such as InputRichMessage(): give it exactly one of them. In the InputRichMessageContent of a result of answer_inline_query the text raises CantParseInlineQueryResult; tdlib's own check of the same text is never reached, the Bot API server always sends one of them.

```python
class RichMessageMustBeNonEmpty(BadRequest)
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

## `RightsNotModified`

Error (tgforge.errors). `error_code` 400 with a description containing “rights_not_modified”: Telegram sends “Bad Request: RIGHTS_NOT_MODIFIED” (the error catalogue).

What to do: Telegram's code for administrator rights that are already set (RIGHTS_NOT_MODIFIED); tdlib answers set_my_default_administrator_rights with success in that case, so the Bot API is not known to return it. If a method does, the rights it would set are already in place: nothing needs changing.

```python
class RightsNotModified(BadRequest)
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

## `SecretTokenContainsIllegalCharacters`

Error (tgforge.errors). `error_code` 400 with a description containing “secret token contains illegal characters”: Telegram sends “Bad Request: secret token contains illegal characters” (the error catalogue).

What to do: secret_token of set_webhook may contain only A-Z, a-z, 0-9, _ and -: make one with secrets.token_urlsafe(), or encode other data with base64.urlsafe_b64encode and the trailing "=" stripped.

```python
class SecretTokenContainsIllegalCharacters(BadRequest)
```

## `SecretTokenIsTooLong`

Error (tgforge.errors). `error_code` 400 with a description containing “secret token is too long”: Telegram sends “Bad Request: secret token is too long” (the error catalogue).

What to do: secret_token of set_webhook is longer than 256 bytes: use 1-256 of the characters A-Z, a-z, 0-9, _ and -, e.g. secrets.token_urlsafe(32).

```python
class SecretTokenIsTooLong(BadRequest)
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

## `SentMessageContentMustBeExplicitlySpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “sent message content must be explicitly specified”: Telegram sends “Bad Request: sent message content must be explicitly specified” (the error catalogue).

What to do: tdlib raises this for an inline query result without media whose message was left to be its media, but its earlier checks never let such a result through (its message is then built only from an InputMessageContent), so the Bot API never returns it.

```python
class SentMessageContentMustBeExplicitlySpecified(BadRequest)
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

## `ShippingOptionIdentifierMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse shippingoption: …shippingoption identifier must be non-empty”, the text of `CantParseShippingOption` around “Bad Request: shippingOption identifier must be non-empty” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: An item of shipping_options of answer_shipping_query has an empty id: give each ShippingOption an id, which comes back as the shipping_option_id of the order.

```python
class ShippingOptionIdentifierMustBeNonEmpty(CantParseShippingOption)
```

## `ShippingOptionMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “shipping option must be non-empty”: Telegram sends “Bad Request: shipping option must be non-empty” (the error catalogue).

What to do: tdlib got an empty item in the shipping options of answer_shipping_query; the Bot API server builds every ShippingOption it accepts (and answers a malformed one itself), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class ShippingOptionMustBeNonEmpty(BadRequest)
```

## `ShippingOptionMustBeObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse shippingoption: …shippingoption must be an object”, the text of `CantParseShippingOption` around “Bad Request: shippingOption must be an Object” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: An item of shipping_options of answer_shipping_query is no JSON object (a list, a number or a JSON string): pass ShippingOption objects with a non-empty id and title and a list of LabeledPrice.

```python
class ShippingOptionMustBeObject(CantParseShippingOption)
```

## `ShippingOptionTitleMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “shipping option title must be encoded in utf-8”: Telegram sends “Bad Request: shipping option title must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the title of a ShippingOption: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class ShippingOptionTitleMustBeEncodedInUtf8(BadRequest)
```

## `ShippingOptionTitleMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse shippingoption: …shippingoption title must be non-empty”, the text of `CantParseShippingOption` around “Bad Request: shippingOption title must be non-empty” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: An item of shipping_options of answer_shipping_query has an empty title: give each ShippingOption the name of the shipping option that the user sees.

```python
class ShippingOptionTitleMustBeNonEmpty(CantParseShippingOption)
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

## `StickerIsNotSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “sticker is not specified”: Telegram sends “Bad Request: sticker is not specified” (the error catalogue).

What to do: sticker of set_sticker_position_in_set, delete_sticker_from_set, set_sticker_emoji_list, set_sticker_keywords or set_sticker_mask_position, or old_sticker of replace_sticker_in_set, is missing, empty or only spaces: pass the file_id of a sticker of the set, such as sticker.file_id.

```python
class StickerIsNotSpecified(BadRequest)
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

## `StickerNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse sticker: …sticker not found”, the text of `CantParseSticker` around “Bad Request: sticker not found” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: The sticker of the InputSticker is empty, or an attach:// name whose file is not in the request: pass a file_id, an HTTP URL or an InputFile, which tgforge sends as a file part of its own. create_new_sticker_set sends the same text inside "Can't parse InputSticker: …", which raises CantParseInputSticker.

```python
class StickerNotFound(CantParseSticker)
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

What to do: Telegram's servers refused the sticker set as invalid (STICKERSET_INVALID): no sticker set has the name given, or it was deleted; check the name passed to get_sticker_set or to the method that changes the set.

```python
class StickersetInvalid(BadRequest)
```

## `StoriesTooMuch`

Error (tgforge.errors). `error_code` 400 with a description containing “stories_too_much”: Telegram sends “Bad Request: STORIES_TOO_MUCH” (the error catalogue).

What to do: Telegram's code for an account that already has as many active stories as it may (STORIES_TOO_MUCH): post_story and repost_story can post more for that business account only after some stories expire or are deleted with delete_story.

```python
class StoriesTooMuch(BadRequest)
```

## `StoryCantBeDeleted`

Error (tgforge.errors). `error_code` 400 with a description containing “story can't be deleted”: Telegram sends “Bad Request: story can't be deleted” (the error catalogue).

What to do: tdlib refused to delete a story that the account may not delete, on the path user accounts use; delete_story deletes a business account's story by another path without this check, so no Bot API method is known to cause it.

```python
class StoryCantBeDeleted(BadRequest)
```

## `StoryCantBeEdited`

Error (tgforge.errors). `error_code` 400 with a description containing “story can't be edited”: Telegram sends “Bad Request: story can't be edited” (the error catalogue).

What to do: edit_story got a story_id of 0 or less, or none (the Bot API server reads a negative one as 0), which names no story that can be edited: pass the id of a Story the bot posted for the business account, as post_story or repost_story returned it.

```python
class StoryCantBeEdited(BadRequest)
```

## `StoryCantBeReposted`

Error (tgforge.errors). `error_code` 400 with a description containing “story can't be reposted”: Telegram sends “Bad Request: story can't be reposted” (the error catalogue).

What to do: tdlib refused to repost a story whose content is protected, on the path user accounts use; repost_story takes another path without this check, so no Bot API method is known to cause it.

```python
class StoryCantBeReposted(BadRequest)
```

## `StoryContentIsntSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “story content isn't specified”: Telegram sends “Bad Request: story content isn't specified” (the error catalogue).

What to do: content of post_story or edit_story is missing or an empty str (tgforge leaves out a None): pass an InputStoryContentPhoto or InputStoryContentVideo with an InputFile.

```python
class StoryContentIsntSpecified(BadRequest)
```

## `StoryIsNotSentYet`

Error (tgforge.errors). `error_code` 400 with a description containing “story is not sent yet”: Telegram sends “Bad Request: story is not sent yet” (the error catalogue).

What to do: tdlib refused the viewers of a story that is not sent yet; only user accounts get the viewers of their stories, so no Bot API method is known to cause it.

```python
class StoryIsNotSentYet(BadRequest)
```

## `StoryIsTooOld`

Error (tgforge.errors). `error_code` 400 with a description containing “story is too old”: Telegram sends “Bad Request: story is too old” (the error catalogue).

What to do: tdlib refused the viewers of a story whose viewer list has expired; only user accounts get the viewers of their stories, so no Bot API method is known to cause it.

```python
class StoryIsTooOld(BadRequest)
```

## `StoryMustBeOutgoing`

Error (tgforge.errors). `error_code` 400 with a description containing “story must be outgoing”: Telegram sends “Bad Request: story must be outgoing” (the error catalogue).

What to do: tdlib refused the viewers of a story another account posted; only user accounts get the viewers of their own stories, so no Bot API method is known to cause it.

```python
class StoryMustBeOutgoing(BadRequest)
```

## `StoryNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “story not found”: Telegram sends “Bad Request: story not found” (the error catalogue).

What to do: tdlib doesn't know the story of a new story message, or a story a user account deletes; the Bot API server sends no story as new message content and deletes a business account's story by another path (delete_story), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class StoryNotFound(BadRequest)
```

## `StoryNotModified`

Error (tgforge.errors). `error_code` 400 with a description containing “story_not_modified”: Telegram sends “Bad Request: STORY_NOT_MODIFIED” (the error catalogue).

What to do: Telegram's code for a story edit that changes nothing (STORY_NOT_MODIFIED): edit_story gave the content, caption and areas the story already has; skip the call when nothing changed, or treat this error as done.

```python
class StoryNotModified(BadRequest)
```

## `StoryPhotoMustBeUploadedAsFile`

Error (tgforge.errors). `error_code` 400 with a description containing “story photo must be uploaded as a file”: Telegram sends “Bad Request: story photo must be uploaded as a file” (the error catalogue).

What to do: The photo of an InputStoryContentPhoto (content of post_story or edit_story) is a str (a file_id or a URL) or an attach:// name whose file is not in the request: a story photo can't be reused, so pass an InputFile, which tgforge sends as a file part of its own.

```python
class StoryPhotoMustBeUploadedAsFile(BadRequest)
```

## `StoryToRepostNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “story to repost not found”: Telegram sends “Bad Request: story to repost not found” (the error catalogue).

What to do: tdlib doesn't know a story that a user account reposts; repost_story takes another path and answers "invalid story to repost specified" instead, so no Bot API method is known to cause it.

```python
class StoryToRepostNotFound(BadRequest)
```

## `StoryUploadHasBeenAlreadyCompleted`

Error (tgforge.errors). `error_code` 400 with a description containing “story upload has been already completed”: Telegram sends “Bad Request: story upload has been already completed” (the error catalogue).

What to do: tdlib couldn't cancel the posting of a story by deleting it, because its upload had already completed; only user accounts delete a story while it is being posted, so no Bot API method is known to cause it.

```python
class StoryUploadHasBeenAlreadyCompleted(BadRequest)
```

## `StoryVideoMustBeUploadedAsFile`

Error (tgforge.errors). `error_code` 400 with a description containing “story video must be uploaded as a file”: Telegram sends “Bad Request: story video must be uploaded as a file” (the error catalogue).

What to do: The video of an InputStoryContentVideo (content of post_story or edit_story) is a str (a file_id or a URL) or an attach:// name whose file is not in the request: a story video can't be reused, so pass an InputFile, which tgforge sends as a file part of its own.

```python
class StoryVideoMustBeUploadedAsFile(BadRequest)
```

## `StoryViewersArentAvailable`

Error (tgforge.errors). `error_code` 400 with a description containing “story viewers aren't available”: Telegram sends “Bad Request: story viewers aren't available” (the error catalogue).

What to do: tdlib refused the viewers of a live story, which has no viewer list; only user accounts get the viewers of their stories, so no Bot API method is known to cause it.

```python
class StoryViewersArentAvailable(BadRequest)
```

## `StreetLineMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “street line must be encoded in utf-8”: Telegram sends “Bad Request: street line must be encoded in UTF-8” (the error catalogue).

What to do: tdlib checks the street lines of an address only in what a user sends (order info for a payment, a Telegram Passport address); no Bot API method sends an address, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class StreetLineMustBeEncodedInUtf8(BadRequest)
```

## `StringsMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “strings must be encoded in utf-8”: Telegram sends “Bad Request: strings must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in a string such as the title, description or URLs of an inline query result, the text of answer_inline_query's button or the html or markdown of an InputRichMessage: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class StringsMustBeEncodedInUtf8(BadRequest)
```

## `SuggestedPostNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “suggested post not found”: Telegram sends “Bad Request: suggested post not found” (the error catalogue).

What to do: approve_suggested_post / decline_suggested_post found no message_id in chat_id: pass the direct messages chat and the id of the suggested post message from its update; a deleted post cannot be approved.

```python
class SuggestedPostNotFound(BadRequest)
```

## `SuggestedPostPriceMustBeDivisibleBy10000000`

Error (tgforge.errors). `error_code` 400 with a description containing “suggested post price must be divisible by 10000000 nanograms”: Telegram sends “Bad Request: suggested post price must be divisible by 10000000 nanograms” (the error catalogue).

What to do: The price of suggested_post_parameters has currency "TON" and an amount in nanograms that is not a multiple of 10000000 (0.01 TON): pass a multiple, such as 10000000 for 0.01 TON.

```python
class SuggestedPostPriceMustBeDivisibleBy10000000(BadRequest)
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

## `SuggestedTipAmountMustBeOfTypeNumberOrString`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse suggested tip amount: …suggested tip amount must be of type number or string”, the text of `CantParseSuggestedTipAmount` around “Bad Request: suggested tip amount must be of type Number or String” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: An item of suggested_tip_amounts (send_invoice, create_invoice_link, an InputInvoiceMessageContent) is neither a number nor a str (None or a list, for example): pass a list of int amounts in the smallest units of the currency. Inside answer_inline_query's results the text raises CantParseInlineQueryResult.

```python
class SuggestedTipAmountMustBeOfTypeNumberOrString(CantParseSuggestedTipAmount)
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

## `TableCellMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “table cell must be non-empty”: Telegram sends “Bad Request: table cell must be non-empty” (the error catalogue).

What to do: tdlib got an empty cell in the cells of a rich message's table; the Bot API server builds one cell for each RichBlockTableCell it accepts, never an empty one, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class TableCellMustBeNonEmpty(BadRequest)
```

## `TagChangeForbidden`

Error (tgforge.errors). `error_code` 400 with a description containing “tag_change_forbidden”: Telegram sends “Bad Request: TAG_CHANGE_FORBIDDEN” (the error catalogue).

What to do: Telegram's servers refused to change this member's tag (TAG_CHANGE_FORBIDDEN, sent by them as RANK_CHANGE_FORBIDDEN); set_chat_member_tag is for a regular member of a group or supergroup, with the bot an administrator that has can_manage_tags: check both.

```python
class TagChangeForbidden(BadRequest)
```

## `TagEmojiNotAllowed`

Error (tgforge.errors). `error_code` 400 with a description containing “tag_emoji_not_allowed”: Telegram sends “Bad Request: TAG_EMOJI_NOT_ALLOWED” (the error catalogue).

What to do: tag of set_chat_member_tag contains an emoji (TAG_EMOJI_NOT_ALLOWED), which a member's tag can't have: pass it without emoji.

```python
class TagEmojiNotAllowed(BadRequest)
```

## `TagInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “tag_invalid”: Telegram sends “Bad Request: TAG_INVALID” (the error catalogue).

What to do: Telegram's servers refused tag of set_chat_member_tag (TAG_INVALID): pass 0-16 characters without emoji.

```python
class TagInvalid(BadRequest)
```

## `TagSpanMustHaveClassTgSpoilerAtByteOffset`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: tag "span" must have class "tg-spoiler" at byte offset”, the text of `CantParseEntities` around “Bad Request: tag "span" must have class "tg-spoiler" at byte offset …”, or that text alone (the error catalogue).

What to do: HTML <span> is accepted only as a spoiler: write <span class="tg-spoiler">...</span> or <tg-spoiler>...</tg-spoiler>, and escape any other "<".

```python
class TagSpanMustHaveClassTgSpoilerAtByteOffset(CantParseEntities)
```
