# Errors (4)

## `InvalidMessageContentSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid message content specified”: Telegram sends “Bad Request: invalid message content specified” (the error catalogue).

What to do: An inline message (inline_message_id) was edited with a file not on Telegram's servers yet: edit_message_media takes a file_id or an HTTP URL there, never a new upload, and the rich_message of edit_message_text only previously uploaded files (by file_id).

```python
class InvalidMessageContentSpecified(BadRequest)
```

## `InvalidMessageContentType`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid message content type”: Telegram sends “Bad Request: invalid message content type” (the error catalogue).

What to do: An item of the send_media_group album is of a kind an album can't hold: pass only InputMediaAudio, InputMediaDocument, InputMediaLivePhoto, InputMediaPhoto and InputMediaVideo items.

```python
class InvalidMessageContentType(BadRequest)
```

## `InvalidMessageIdentifier`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid message identifier”: Telegram sends “Bad Request: invalid message identifier” (the error catalogue).

What to do: message_id is not an identifier any sent message can have (zero, negative, or out of range): pass the int Message.message_id of a message of that chat, never an update_id or a value computed by hand.

```python
class InvalidMessageIdentifier(BadRequest)
```

## `InvalidMessageIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid message identifier specified”: Telegram sends “Bad Request: invalid message identifier specified” (the error catalogue).

What to do: A message_id of the request is not a valid message identifier: pass message_id exactly as a Message the bot received gave it (a positive int), never a computed one.

```python
class InvalidMessageIdentifierSpecified(BadRequest)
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

## `InvalidMessageThreadIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid message thread identifier specified”: Telegram sends “Bad Request: invalid message thread identifier specified” (the error catalogue).

What to do: tdlib got a message thread id that is not valid; the Bot API server checks message_thread_id first (a wrong one gets MessageThreadNotFound) and passes only valid ids, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class InvalidMessageThreadIdentifierSpecified(BadRequest)
```

## `InvalidNumberOfColorsSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid number of colors specified”: Telegram sends “Bad Request: invalid number of colors specified” (the error catalogue).

What to do: tdlib got a chat or profile photo made from a sticker, on a freeform gradient of other than 3 or 4 colors; no Bot API method sets such a photo, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class InvalidNumberOfColorsSpecified(BadRequest)
```

## `InvalidNumberOfPaidMediaSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid number of paid media specified”: Telegram sends “Bad Request: invalid number of paid media specified” (the error catalogue).

What to do: The media of send_paid_media is an empty list or holds more than 10 items: pass 1-10 InputPaidMedia items, and send the rest with another call.

```python
class InvalidNumberOfPaidMediaSpecified(BadRequest)
```

## `InvalidPaidMediaFileSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid paid media file specified”: Telegram sends “Bad Request: invalid paid media file specified” (the error catalogue).

What to do: Telegram's servers refused a paid media item of send_paid_media as unusable (EXTENDED_MEDIA_INVALID): give only InputPaidMediaPhoto, InputPaidMediaLivePhoto and InputPaidMediaVideo items whose media is a photo or a video of that kind.

```python
class InvalidPaidMediaFileSpecified(BadRequest)
```

## `InvalidPollMediaContentSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid poll media content specified”: Telegram sends “Bad Request: invalid poll media content specified” (the error catalogue).

What to do: tdlib got media of a kind a poll can't carry as the media or explanation_media of send_poll; the Bot API server rejects such types itself ("Failed to parse InputPollMedia: …"), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class InvalidPollMediaContentSpecified(BadRequest)
```

## `InvalidPollOptionMediaContentSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid poll option media content specified”: Telegram sends “Bad Request: invalid poll option media content specified” (the error catalogue).

What to do: tdlib got media of a kind a poll option can't carry as the media of an InputPollOption; the Bot API server rejects such types itself ("Failed to parse poll option media: …"), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class InvalidPollOptionMediaContentSpecified(BadRequest)
```

## `InvalidPostSendDateSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid post send date specified”: Telegram sends “Bad Request: invalid post send date specified” (the error catalogue).

What to do: SuggestedPostParameters.send_date is out of range: give a Unix timestamp in seconds between 300 seconds and 30 days ahead, or leave it out so that the approver picks the time.

```python
class InvalidPostSendDateSpecified(BadRequest)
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

## `InvalidProfilePhotoIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid profile photo identifier specified”: Telegram sends “Bad Request: invalid profile photo identifier specified” (the error catalogue).

What to do: tdlib got a previous profile photo as a chat's new photo and could not use that photo's file; set_chat_photo sends only a new upload, so the Bot API's methods never cause it: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class InvalidProfilePhotoIdentifierSpecified(BadRequest)
```

## `InvalidProfileTabSpecifiedForChat`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid profile tab specified for the chat”: Telegram sends “Bad Request: invalid profile tab specified for the chat” (the error catalogue).

What to do: tdlib got a profile tab this chat can't show; no Bot API method chooses the tabs of a chat's profile, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class InvalidProfileTabSpecifiedForChat(BadRequest)
```

## `InvalidRandomId`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid random_id”: Telegram sends “Bad Request: invalid random_id” (the error catalogue).

What to do: The random_id tdlib checked is never a parameter of the Bot API (tdlib makes its own for each message), so nothing in the bot's request can fix it: if it repeats, report the method and its parameters to the operator of the Bot API server.

```python
class InvalidRandomId(BadRequest)
```

## `InvalidReactionTypeSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid reaction type specified”: Telegram sends “Bad Request: invalid reaction type specified” (the error catalogue).

What to do: A ReactionType in set_message_reaction's reaction is not valid: use ReactionTypeEmoji with one of the emoji the Bot API lists, or ReactionTypeCustomEmoji with the custom_emoji_id of an existing custom emoji.

```python
class InvalidReactionTypeSpecified(BadRequest)
```

## `InvalidReactionsSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid reactions specified”: Telegram sends “Bad Request: invalid reactions specified” (the error catalogue).

What to do: Only tdlib's setChatAvailableReactions gives this (the reactions a chat allows), and no Bot API method sets them: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class InvalidReactionsSpecified(BadRequest)
```

## `InvalidRemoteFileIdentifier`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid remote file identifier”: Telegram sends “Bad Request: invalid remote file identifier” (the error catalogue).

What to do: The file_id decoded, but the file location in it is not valid: pass the file_id exactly as received in an update of this bot (not cut, joined or edited), or upload the file with InputFile.

```python
class InvalidRemoteFileIdentifier(BadRequest)
```

## `InvalidResultReceived`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid result received”: Telegram sends “Bad Request: invalid result received” (the error catalogue).

What to do: tdlib could not find the new topic in Telegram's answer to create_forum_topic, yet the topic may exist: before creating it again, check for its forum_topic_created service message, so as not to make it twice.

```python
class InvalidResultReceived(BadRequest)
```

## `InvalidRichMessageFileIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid rich message file identifier specified”: Telegram sends “Bad Request: invalid rich message file identifier specified” (the error catalogue).

What to do: An InputRichMessageMedia.id is not usable: give each 1-64 characters of A-Z, a-z, 0-9, _ and -, the same id as in the tg://photo?id= (video, document, audio) link of the html or markdown.

```python
class InvalidRichMessageFileIdentifierSpecified(BadRequest)
```

## `InvalidSendDateSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid send date specified”: Telegram sends “Bad Request: invalid send date specified” (the error catalogue).

What to do: The date of a delayed send is not a valid Unix time: pass whole seconds since the epoch; ordinary messages of a bot cannot be delayed, only a suggested post's send_date can be set.

```python
class InvalidSendDateSpecified(BadRequest)
```

## `InvalidStickerEmojis`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid sticker emojis”: Telegram sends “Bad Request: invalid sticker emojis” (the error catalogue).

What to do: Telegram's servers refused an emoji of the sticker (STICKER_EMOJI_INVALID) that the Bot API server had accepted as a Unicode emoji: replace that emoji in the emoji_list of the InputSticker or of set_sticker_emoji_list.

```python
class InvalidStickerEmojis(BadRequest)
```

## `InvalidStickerSetNameIsSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid sticker set name is specified”: Telegram sends “Bad Request: invalid sticker set name is specified” (the error catalogue).

What to do: Telegram refused the sticker set name (PACK_SHORT_NAME_INVALID): the name of create_new_sticker_set can contain only English letters, digits and underscores, must begin with a letter, can't contain consecutive underscores, must end in "_by_<bot_username>" and is 1-64 characters long.

```python
class InvalidStickerSetNameIsSpecified(BadRequest)
```

## `InvalidSubscriptionPricingSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid subscription pricing specified”: Telegram sends “Bad Request: invalid subscription pricing specified” (the error catalogue).

What to do: create_chat_subscription_invite_link got a subscription_period or subscription_price that is missing, zero or negative: pass subscription_period=2592000 (30 days) and a positive subscription_price.

```python
class InvalidSubscriptionPricingSpecified(BadRequest)
```

## `InvalidSupergroupIdentifier`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid supergroup identifier”: Telegram sends “Bad Request: invalid supergroup identifier” (the error catalogue).

What to do: tdlib got a supergroup or channel id that is not a valid one: pass the chat's id exactly as an update gave it (a supergroup's or channel's starts with -100), never one made by hand.

```python
class InvalidSupergroupIdentifier(BadRequest)
```

## `InvalidTgEmojiOrTgTimeUrlSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: invalid tg://emoji or tg://time url specified”, the text of `CantParseEntities` around “Bad Request: invalid tg://emoji or tg://time URL specified”, or that text alone (the error catalogue).

What to do: A tg://emoji or tg://time link is malformed: after "!", [text] and "(", write tg://emoji?id= and the custom_emoji_id, or tg://time?unix= and a Unix time (with &format= and a format if needed), as valid numbers.

```python
class InvalidTgEmojiOrTgTimeUrlSpecified(CantParseEntities)
```

## `InvalidTopicIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid topic identifier specified”: Telegram sends “Bad Request: invalid topic identifier specified” (the error catalogue).

What to do: tdlib got a forum topic id that is not valid for the message's topic; the Bot API server checks message_thread_id itself first (MessageThreadNotFound) and passes only valid ids, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class InvalidTopicIdentifierSpecified(BadRequest)
```

## `InvalidUserIdentifier`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid user identifier”: Telegram sends “Bad Request: invalid user identifier” (the error catalogue).

What to do: tdlib got a user id that is not a valid one: pass a user's id (a positive int, the id of a User from an update), never a chat's negative id or a number made by hand.

```python
class InvalidUserIdentifier(BadRequest)
```

## `InvalidUserIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid user identifier specified”: Telegram sends “Bad Request: invalid user identifier specified” (the error catalogue).

What to do: A user_id of the request is not a valid user identifier (0 or out of range), as in delete_message_reaction: pass User.id as an int, as received in an update.

```python
class InvalidUserIdentifierSpecified(BadRequest)
```

## `InvalidWidgetIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid widget identifier specified”: Telegram sends “Bad Request: invalid widget identifier specified” (the error catalogue).

What to do: The widget_id of send_shared_widget, edit_shared_widget_data or InputSharedWidgetMessageContent is empty, 0 or not a number: pass the id of a shared widget the bot created, as in Message.widget.id or the widget_id of a WidgetQuery or SharedWidgetQuery.

```python
class InvalidWidgetIdentifierSpecified(BadRequest)
```

## `InvalidWidgetSizeSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid widget size specified”: Telegram sends “Bad Request: invalid widget size specified” (the error catalogue).

What to do: tdlib got a widget of negative width or height; the Bot API server turns a negative width or height of send_widget or InputWidgetMessageContent into 0, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class InvalidWidgetSizeSpecified(BadRequest)
```

## `InviteLinkMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “invite link must be non-empty”: Telegram sends “Bad Request: invite link must be non-empty” (the error catalogue).

What to do: edit_chat_invite_link, edit_chat_subscription_invite_link or revoke_chat_invite_link got an empty invite_link: pass the ChatInviteLink.invite_link of a link the bot created.

```python
class InviteLinkMustBeNonEmpty(BadRequest)
```

## `InviteRequestDeclined`

Error (tgforge.errors). `error_code` 400 with a description containing “invite_request_declined”: Telegram sends “Bad Request: INVITE_REQUEST_DECLINED” (the error catalogue).

What to do: Telegram's servers answered a join of the chat with INVITE_REQUEST_DECLINED: an administrator declined the request to join. Only users join chats (a bot is added), so the Bot API's methods never cause this: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class InviteRequestDeclined(BadRequest)
```

## `InviteRequestSent`

Error (tgforge.errors). `error_code` 400 with a description containing “invite_request_sent”: Telegram sends “Bad Request: INVITE_REQUEST_SENT” (the error catalogue).

What to do: Telegram's servers answered a join of the chat with INVITE_REQUEST_SENT: the join waits for an administrator's approval. Only users join chats, by an invite link or a username (a bot is added), so the Bot API's methods never cause this: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class InviteRequestSent(BadRequest)
```

## `InvoiceBotStartParameterMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “invoice bot start parameter must be encoded in utf-8”: Telegram sends “Bad Request: invoice bot start parameter must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the start_parameter of send_invoice: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class InvoiceBotStartParameterMustBeEncodedInUtf8(BadRequest)
```

## `InvoiceCurrencyMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “invoice currency must be encoded in utf-8”: Telegram sends “Bad Request: invoice currency must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the currency of send_invoice, create_invoice_link or an InputInvoiceMessageContent: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class InvoiceCurrencyMustBeEncodedInUtf8(BadRequest)
```

## `InvoiceDescriptionMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “invoice description must be encoded in utf-8”: Telegram sends “Bad Request: invoice description must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the description of send_invoice, create_invoice_link or an InputInvoiceMessageContent: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class InvoiceDescriptionMustBeEncodedInUtf8(BadRequest)
```

## `InvoiceMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “invoice must be non-empty”: Telegram sends “Bad Request: invoice must be non-empty” (the error catalogue).

What to do: tdlib got an invoice message without its invoice; the Bot API server always builds one for send_invoice, create_invoice_link and an InputInvoiceMessageContent, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class InvoiceMustBeNonEmpty(BadRequest)
```

## `InvoicePhotoUrlMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “invoice photo url must be encoded in utf-8”: Telegram sends “Bad Request: invoice photo URL must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the photo_url of send_invoice, create_invoice_link or an InputInvoiceMessageContent: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class InvoicePhotoUrlMustBeEncodedInUtf8(BadRequest)
```

## `InvoiceProviderDataMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “invoice provider data must be encoded in utf-8”: Telegram sends “Bad Request: invoice provider data must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the provider_data of send_invoice, create_invoice_link or an InputInvoiceMessageContent: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class InvoiceProviderDataMustBeEncodedInUtf8(BadRequest)
```

## `InvoiceProviderTokenMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “invoice provider token must be encoded in utf-8”: Telegram sends “Bad Request: invoice provider token must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the provider_token of send_invoice, create_invoice_link or an InputInvoiceMessageContent: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class InvoiceProviderTokenMustBeEncodedInUtf8(BadRequest)
```

## `InvoiceTermsOfServiceUrlMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “invoice terms of service url must be encoded in utf-8”: Telegram sends “Bad Request: invoice terms of service URL must be encoded in UTF-8” (the error catalogue).

What to do: tdlib checks the terms of service URLs of an invoice, which the Bot API server always sends empty (no Bot API method has such a parameter), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class InvoiceTermsOfServiceUrlMustBeEncodedInUtf8(BadRequest)
```

## `InvoiceTitleMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “invoice title must be encoded in utf-8”: Telegram sends “Bad Request: invoice title must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the title of send_invoice, create_invoice_link or an InputInvoiceMessageContent: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class InvoiceTitleMustBeEncodedInUtf8(BadRequest)
```

## `IsReservedAndMustBeEscapedWithPreceding`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: …is reserved and must be escaped with the preceding '\”, the text of `CantParseEntities` around “Bad Request: character '…' is reserved and must be escaped with the preceding '\'”, or that text alone (the error catalogue).

What to do: In MarkdownV2 the characters _*[]()~`>#+-=|{}.! must be escaped with "\" when they are plain text: escape them (a helper over the text), or use parse_mode="HTML".

```python
class IsReservedAndMustBeEscapedWithPreceding(CantParseEntities)
```

## `JoinGuardTimeout`

Error (tgforge.errors). `error_code` 400 with a description containing “join_guard_timeout”: Telegram sends “Bad Request: JOIN_GUARD_TIMEOUT” (the error catalogue).

What to do: Telegram's servers answered a join of the chat with JOIN_GUARD_TIMEOUT. Only users join chats (a bot is added), so the Bot API's methods never cause this: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class JoinGuardTimeout(BadRequest)
```

## `KeyboardButtonTextMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “keyboard button text must be encoded in utf-8”: Telegram sends “Bad Request: keyboard button text must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the text of a reply keyboard button (a KeyboardButton, or the button of save_prepared_keyboard_button): the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class KeyboardButtonTextMustBeEncodedInUtf8(BadRequest)
```

## `KeyboardButtonTextMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “keyboard button text must be non-empty”: Telegram sends “Bad Request: keyboard button text must be non-empty” (the error catalogue).

What to do: A reply keyboard button has an icon_custom_emoji_id but an empty text (a button with neither is left out without an error), or the button of save_prepared_keyboard_button has an empty text: give the button a text.

```python
class KeyboardButtonTextMustBeNonEmpty(BadRequest)
```

## `KeyboardButtonWebApp`

Error (tgforge.errors). `error_code` 400 with a description containing “keyboard button web app”: Telegram sends “Bad Request: keyboard button Web App …” (the error catalogue).

What to do: The web_app.url of a reply keyboard button (a KeyboardButton, or the button of save_prepared_keyboard_button) is not a valid HTTPS URL (the rest of the text says why): give the Web App's https:// URL with a full host name.

```python
class KeyboardButtonWebApp(BadRequest)
```

## `KeywordsMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “keywords must be encoded in utf-8”: Telegram sends “Bad Request: keywords must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the keywords of an InputSticker: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class KeywordsMustBeEncodedInUtf8(BadRequest)
```

## `LastNameMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “last name must be encoded in utf-8”: Telegram sends “Bad Request: last name must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the last_name of a contact: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class LastNameMustBeEncodedInUtf8(BadRequest)
```

## `LimitMustBeNonNegative`

Error (tgforge.errors). `error_code` 400 with a description containing “limit must be non-negative”: Telegram sends “Bad Request: limit must be non-negative” (the error catalogue).

What to do: tdlib got a negative limit for a list (of Star transactions, gifts or another); the Bot API server clamps the limit of its methods into the documented range itself, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class LimitMustBeNonNegative(BadRequest)
```

## `LimitMustBePositive`

Error (tgforge.errors). `error_code` 400 with a description containing “limit must be positive”: Telegram sends “Bad Request: limit must be positive” (the error catalogue).

What to do: tdlib got a limit of 0 or less for a list of its message queries; the Bot API server sets or clamps the limits it passes there itself, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class LimitMustBePositive(BadRequest)
```

## `LinkPreviewUrlMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “link preview url must be encoded in utf-8”: Telegram sends “Bad Request: link preview URL must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in link_preview_options.url: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class LinkPreviewUrlMustBeEncodedInUtf8(BadRequest)
```

## `LinkToUserCantBeUsedInLoginUrlButtons`

Error (tgforge.errors). `error_code` 400 with a description containing “link to a user can't be used in login url buttons”: Telegram sends “Bad Request: link to a user can't be used in login URL buttons” (the error catalogue).

What to do: The login_url.url of an inline keyboard button or a RichMessageButton is a tg://user?id= link: give the https:// URL of the page that logs the user in.

```python
class LinkToUserCantBeUsedInLoginUrlButtons(BadRequest)
```

## `LinkToUserCantBeUsedInWebAppButton`

Error (tgforge.errors). `error_code` 400 with a description containing “link to a user can't be used in the web app button”: Telegram sends “Bad Request: link to a user can't be used in the Web App button” (the error catalogue).

What to do: The web_app.url of answer_inline_query's InlineQueryResultsButton is a tg://user?id= link: give the https:// URL of the Web App to open.

```python
class LinkToUserCantBeUsedInWebAppButton(BadRequest)
```

## `LinkToUserCantBeUsedInWebAppUrlButtons`

Error (tgforge.errors). `error_code` 400 with a description containing “link to a user can't be used in web app url buttons”: Telegram sends “Bad Request: link to a user can't be used in Web App URL buttons” (the error catalogue).

What to do: The web_app.url of an inline keyboard button, a RichMessageButton or a reply keyboard button is a tg://user?id= link: give the https:// URL of the Web App to open.

```python
class LinkToUserCantBeUsedInWebAppUrlButtons(BadRequest)
```

## `LiveLocationMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “live location must be non-empty”: Telegram sends “Bad Request: live location must be non-empty” (the error catalogue).

What to do: tdlib got a live location with no point in it; the Bot API server always builds one from latitude and longitude, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class LiveLocationMustBeNonEmpty(BadRequest)
```

## `LocationCanBeRequestedInPrivateChatsOnly`

Error (tgforge.errors). `error_code` 400 with a description containing “location can be requested in private chats only”: Telegram sends “Bad Request: location can be requested in private chats only” (the error catalogue).

What to do: A reply keyboard button with request_location was sent to a group, a supergroup or a channel's direct messages chat: such buttons work only in private chats with the bot, so send that keyboard to a private chat, or leave request_location out.

```python
class LocationCanBeRequestedInPrivateChatsOnly(BadRequest)
```

## `LocationInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “location_invalid”: Telegram sends “Bad Request: LOCATION_INVALID” (the error catalogue).

What to do: Telegram's servers refused the file location a file_id holds: take the file_id anew from an update that carries the file, or upload the file again with InputFile.

```python
class LocationInvalid(BadRequest)
```

## `LocationMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “location must be non-empty”: Telegram sends “Bad Request: location must be non-empty” (the error catalogue).

What to do: tdlib got an InlineQueryResultLocation without its point; the Bot API server always builds one from latitude and longitude, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class LocationMustBeNonEmpty(BadRequest)
```

## `ManagedBotsCanBeRequestedInPrivateChatsOnly`

Error (tgforge.errors). `error_code` 400 with a description containing “managed bots can be requested in private chats only”: Telegram sends “Bad Request: managed bots can be requested in private chats only” (the error catalogue).

What to do: A reply keyboard button with request_managed_bot was sent to a group, a supergroup or a channel's direct messages chat: such buttons work only in private chats with the bot, so send that keyboard to a private chat, or leave request_managed_bot out.

```python
class ManagedBotsCanBeRequestedInPrivateChatsOnly(BadRequest)
```

## `MathematicalExpressionMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “mathematical expression must be encoded in utf-8”: Telegram sends “Bad Request: mathematical expression must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the expression of a RichTextMathematicalExpression or an InputRichBlockMathematicalExpression: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class MathematicalExpressionMustBeEncodedInUtf8(BadRequest)
```

## `MediaCaptionTooLong`

Error (tgforge.errors). `error_code` 400 with a description containing “media_caption_too_long”: Telegram sends “Bad Request: MEDIA_CAPTION_TOO_LONG” (the error catalogue).

What to do: Telegram's servers found the media's caption over their limit (the Bot API documents 0-1024 characters after entities parsing): shorten caption, and send the rest with send_message after the media.

```python
class MediaCaptionTooLong(BadRequest)
```

## `MediaEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “media_empty”: Telegram sends “Bad Request: MEDIA_EMPTY” (the error catalogue).

What to do: Telegram's servers found the media of the request empty or unusable: upload the file with InputFile, or check the file_id or URL you passed.

```python
class MediaEmpty(BadRequest)
```

## `MediaMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “media must be non-empty”: Telegram sends “Bad Request: media must be non-empty” (the error catalogue).

What to do: An InputRichMessageMedia reached Telegram without its media: give each one an InputMediaPhoto, InputMediaVideo, InputMediaAnimation, InputMediaAudio, InputMediaDocument or InputMediaVoiceNote.

```python
class MediaMustBeNonEmpty(BadRequest)
```

## `MemberLimitCantBeSpecifiedForLinksRequiringAdministratorApproval`

Error (tgforge.errors). `error_code` 400 with a description containing “member limit can't be specified for links requiring administrator approval”: Telegram sends “Bad Request: member limit can't be specified for links requiring administrator approval” (the error catalogue).

What to do: create_chat_invite_link or edit_chat_invite_link got member_limit together with creates_join_request=True: a link that needs an administrator's approval takes no member limit, so pass one of the two.

```python
class MemberLimitCantBeSpecifiedForLinksRequiringAdministratorApproval(BadRequest)
```

## `MemberListIsInaccessible`

Error (tgforge.errors). `error_code` 400 with a description containing “member list is inaccessible”: Telegram sends “Bad Request: member list is inaccessible” (the error catalogue).

What to do: The bot may not see this chat's members (in a channel only administrators can, and a supergroup may hide its members): have an administrator make the bot one, then retry.

```python
class MemberListIsInaccessible(BadRequest)
```

## `MemberNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “member not found”: Telegram sends “Bad Request: member not found” (the error catalogue).

What to do: tdlib did not find the member the request names in this chat: take the user_id from an update of that member, and see their current status in a chat_member update or with get_chat_member.

```python
class MemberNotFound(BadRequest)
```

## `MessageAutoDeleteTimeCantBeNegative`

Error (tgforge.errors). `error_code` 400 with a description containing “message auto-delete time can't be negative”: Telegram sends “Bad Request: message auto-delete time can't be negative” (the error catalogue).

What to do: Only tdlib's setChatMessageAutoDeleteTime gives this (a negative auto-delete timer), and no Bot API method sets a chat's timer: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class MessageAutoDeleteTimeCantBeNegative(BadRequest)
```

## `MessageAutoDeleteTimeInChatCantBeChanged`

Error (tgforge.errors). `error_code` 400 with a description containing “message auto-delete time in the chat can't be changed”: Telegram sends “Bad Request: message auto-delete time in the chat can't be changed” (the error catalogue).

What to do: tdlib was asked to change the message auto-delete time of a chat where it can't be changed; no Bot API method sets it (ChatFullInfo.message_auto_delete_time only shows it), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class MessageAutoDeleteTimeInChatCantBeChanged(BadRequest)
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

## `MessageCantBePinned`

Error (tgforge.errors). `error_code` 400 with a description containing “message can't be pinned”: Telegram sends “Bad Request: message can't be pinned” (the error catalogue).

What to do: tdlib can't pin a message that is not yet on Telegram's servers (unsent or local); pin_chat_message finds the sent message first, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class MessageCantBePinned(BadRequest)
```

## `MessageCantBeUsedInMethod`

Error (tgforge.errors). `error_code` 400 with a description containing “message can't be used in the method”: Telegram sends “Bad Request: message can't be used in the method” (the error catalogue).

What to do: The message exists but this method does not accept it: check that the message is of the kind the method's Bot API description names before calling it.

```python
class MessageCantBeUsedInMethod(BadRequest)
```

## `MessageContentTypeCantBeUsedInAlbum`

Error (tgforge.errors). `error_code` 400 with a description containing “message content type can't be used in an album”: Telegram sends “Bad Request: message content type can't be used in an album” (the error catalogue).

What to do: edit_message_media would turn an item of an album into an animation, which albums can't hold: give the item a photo, live photo or video, an audio in an audio album, or a document in a document album.

```python
class MessageContentTypeCantBeUsedInAlbum(BadRequest)
```

## `MessageEntityPreCodeLanguageMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “messageentityprecode.language must be encoded in utf-8”: Telegram sends “Bad Request: messageEntityPreCode.language must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the language of a "pre" entity: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class MessageEntityPreCodeLanguageMustBeEncodedInUtf8(BadRequest)
```

## `MessageEntityTextUrlUrlMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “messageentitytexturl.url must be encoded in utf-8”: Telegram sends “Bad Request: messageEntityTextUrl.url must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the url of a "text_link" entity: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class MessageEntityTextUrlUrlMustBeEncodedInUtf8(BadRequest)
```

## `MessageHasWrongType`

Error (tgforge.errors). `error_code` 400 with a description containing “message has wrong type”: Telegram sends “Bad Request: message has wrong type” (the error catalogue).

What to do: tdlib got a message id of no kind it knows (neither an ordinary nor a scheduled message's): pass message_id exactly as a Message gave it, a positive int.

```python
class MessageHasWrongType(BadRequest)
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

## `MessageIsNotAnimatedEmojiMessage`

Error (tgforge.errors). `error_code` 400 with a description containing “message is not an animated emoji message”: Telegram sends “Bad Request: message is not an animated emoji message” (the error catalogue).

What to do: Only clicking an animated emoji in a message (a user account's action) gives this, for a message that is no animated emoji; no Bot API method does it, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class MessageIsNotAnimatedEmojiMessage(BadRequest)
```

## `MessageIsNotPoll`

Error (tgforge.errors). `error_code` 400 with a description containing “message is not a poll”: Telegram sends “Bad Request: message is not a poll” (the error catalogue).

What to do: stop_poll got the id of a message that is not a poll: pass the message_id of the Message send_poll returned, in the same chat.

```python
class MessageIsNotPoll(BadRequest)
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

## `MessageMediaCantBeEdited`

Error (tgforge.errors). `error_code` 400 with a description containing “message media can't be edited”: Telegram sends “Bad Request: message media can't be edited” (the error catalogue).

What to do: edit_message_media can't replace this message's media: it works on a message the bot may edit (one it sent, or a channel post with the can_edit_messages right; not a forwarded one) that holds an animation, audio, document, photo, live photo or video, or a text or rich message; not on a sticker, voice, video note, location, poll or the like.

```python
class MessageMediaCantBeEdited(BadRequest)
```

## `MessageMustHaveSender`

Error (tgforge.errors). `error_code` 400 with a description containing “the message must have a sender”: Telegram sends “Bad Request: the message must have a sender” (the error catalogue).

What to do: tdlib got a local message without a sender; no Bot API method adds local messages, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class MessageMustHaveSender(BadRequest)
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
