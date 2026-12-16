# Errors (7)

## `KeyboardButtonMustBeStringOrObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse keyboardbutton: …keyboardbutton must be a string or an object”, the text of `CantParseReplyKeyboardButton` around “Bad Request: keyboardButton must be a String or an Object” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: An item of a row of the keyboard of a ReplyKeyboardMarkup (reply_markup) is neither a str nor a JSON object (a number, None, or a list: rows nested once too often): pass rows of KeyboardButton objects, such as ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="Yes")]]). button of save_prepared_keyboard_button gets the same text inside "Can't parse keyboard button: …", which raises CantParsePreparedKeyboardButton.

```python
class KeyboardButtonMustBeStringOrObject(CantParseReplyKeyboardButton)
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

## `KeywordMustBeString`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse sticker: …keyword must be a string”, the text of `CantParseSticker` around “Bad Request: keyword must be a string” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: An item of keywords is not a str (a number or None, for example): in set_sticker_keywords (sent alone) and in the InputSticker of add_sticker_to_set or replace_sticker_in_set (inside "Can't parse sticker: …") this class, in create_new_sticker_set CantParseInputSticker. Pass a list of str, such as ["cat"].

```python
class KeywordMustBeString(CantParseSticker)
```

## `KeywordsMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “keywords must be encoded in utf-8”: Telegram sends “Bad Request: keywords must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the keywords of an InputSticker: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class KeywordsMustBeEncodedInUtf8(BadRequest)
```

## `LabeledPriceLabelMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse labeledprice: …labeledprice label must be non-empty”, the text of `CantParseLabeledPrice` around “Bad Request: labeledPrice label must be non-empty” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: An item of prices of send_invoice or create_invoice_link (or of an InputInvoiceMessageContent of the one result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) has an empty label: give each LabeledPrice a label, such as LabeledPrice(label="Total", amount=500). In a ShippingOption it raises CantParseShippingOption, in a result of answer_inline_query CantParseInlineQueryResult.

```python
class LabeledPriceLabelMustBeNonEmpty(CantParseLabeledPrice)
```

## `LabeledPriceMustBeObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse labeledprice: …labeledprice must be an object”, the text of `CantParseLabeledPrice` around “Bad Request: labeledPrice must be an Object” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: An item of prices of send_invoice or create_invoice_link (or of an InputInvoiceMessageContent of the one result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) is no JSON object (an int amount alone, for example): pass LabeledPrice objects, such as LabeledPrice(label="Total", amount=500). In a ShippingOption it raises CantParseShippingOption, in a result of answer_inline_query CantParseInlineQueryResult.

```python
class LabeledPriceMustBeObject(CantParseLabeledPrice)
```

## `LanguageMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “language must be encoded in utf-8”: Telegram sends “Bad Request: language must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the language of an InputRichBlockPreformatted: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class LanguageMustBeEncodedInUtf8(BadRequest)
```

## `LastNameMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “last name must be encoded in utf-8”: Telegram sends “Bad Request: last name must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the last_name of a contact: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class LastNameMustBeEncodedInUtf8(BadRequest)
```

## `LatitudeIsEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “latitude is empty”: Telegram sends “Bad Request: latitude is empty” (the error catalogue).

What to do: latitude of send_location, send_venue or edit_message_live_location is missing (tgforge leaves out a None), an empty str or only spaces: pass the latitude as a float.

```python
class LatitudeIsEmpty(BadRequest)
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

## `ListItemMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “list item must be non-empty”: Telegram sends “Bad Request: list item must be non-empty” (the error catalogue).

What to do: tdlib got an empty item in the items of a rich message's list; the Bot API server builds one item for each InputRichBlockListItem it accepts, never an empty one, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class ListItemMustBeNonEmpty(BadRequest)
```

## `ListMustBeEitherOrderedOrUnordered`

Error (tgforge.errors). `error_code` 400 with a description containing “list must be either ordered or unordered”: Telegram sends “Bad Request: list must be either ordered or unordered” (the error catalogue).

What to do: An InputRichBlockList of a rich message mixes items with a type (ordered) and items without one (unordered): give every item of the list a type, or none of them.

```python
class ListMustBeEitherOrderedOrUnordered(BadRequest)
```

## `ListMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “list must be non-empty”: Telegram sends “Bad Request: list must be non-empty” (the error catalogue).

What to do: An InputRichBlockList of a rich message has no items: give it at least one InputRichBlockListItem, or leave the block out.

```python
class ListMustBeNonEmpty(BadRequest)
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

## `LoginUrlBotUsernameIsInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inlinekeyboardbutton: …loginurl bot username is invalid”, the text of `CantParseInlineKeyboardButton` around “Bad Request: loginUrl bot username is invalid” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: The bot_username of a LoginUrl in an inline keyboard button holds a character other than Latin letters, digits and underscores, or is a bare "@": pass the username of the bot that authorizes the user, with or without "@", or leave bot_username out to use this bot. In a result of answer_inline_query the text comes inside "Can't parse InlineQueryResult: …" and raises CantParseInlineQueryResult, the outermost wrapper.

```python
class LoginUrlBotUsernameIsInvalid(CantParseInlineKeyboardButton)
```

## `LongitudeIsEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “longitude is empty”: Telegram sends “Bad Request: longitude is empty” (the error catalogue).

What to do: longitude of send_location, send_venue or edit_message_live_location is missing (tgforge leaves out a None), an empty str or only spaces: pass the longitude as a float.

```python
class LongitudeIsEmpty(BadRequest)
```

## `ManagedBotsCanBeRequestedInPrivateChatsOnly`

Error (tgforge.errors). `error_code` 400 with a description containing “managed bots can be requested in private chats only”: Telegram sends “Bad Request: managed bots can be requested in private chats only” (the error catalogue).

What to do: A reply keyboard button with request_managed_bot was sent to a group, a supergroup or a channel's direct messages chat: such buttons work only in private chats with the bot, so send that keyboard to a private chat, or leave request_managed_bot out.

```python
class ManagedBotsCanBeRequestedInPrivateChatsOnly(BadRequest)
```

## `MaskPositionMustBeObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse mask position: …maskposition must be an object”, the text of `CantParseMaskPosition` around “Bad Request: maskPosition must be an Object” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: mask_position of set_sticker_mask_position (or of the legacy png_sticker form of the sticker methods, reachable only with bot.call()) is JSON but no object (a list, a number, a JSON string or a boolean): pass a MaskPosition, or leave mask_position out to remove it. The mask_position of an InputSticker gets the same text inside "Can't parse sticker: …" or "Can't parse InputSticker: …", which raise CantParseSticker and CantParseInputSticker.

```python
class MaskPositionMustBeObject(CantParseMaskPosition)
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

## `MenuButtonHasUnsupportedType`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse menu button: …menubutton has unsupported type”, the text of `CantParseMenuButton` around “Bad Request: menuButton has unsupported type” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: The type of menu_button of set_chat_menu_button is none of "commands", "web_app" and "default". The MenuButton classes send their type themselves, so a hand-built dict or str was sent (bot.call()): pass MenuButtonCommands(), MenuButtonWebApp or MenuButtonDefault().

```python
class MenuButtonHasUnsupportedType(CantParseMenuButton)
```

## `MenuButtonMustBeObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse menu button: …menubutton must be an object”, the text of `CantParseMenuButton` around “Bad Request: menuButton must be an Object” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: menu_button of set_chat_menu_button is JSON but no object (a list, a number, a JSON string or a boolean). tgforge sends a MenuButton as an object but a str as it is, so a str holding other JSON or a value of another type was passed (bot.call()): pass MenuButtonCommands(), MenuButtonWebApp or MenuButtonDefault().

```python
class MenuButtonMustBeObject(CantParseMenuButton)
```

## `MenuButtonTextMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “menu button text must be encoded in utf-8”: Telegram sends “Bad Request: menu button text must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the text of a MenuButtonWebApp: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class MenuButtonTextMustBeEncodedInUtf8(BadRequest)
```

## `MenuButtonTextMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “menu button text must be non-empty”: Telegram sends “Bad Request: menu button text must be non-empty” (the error catalogue).

What to do: The MenuButtonWebApp of set_chat_menu_button has an empty text: give it the text shown on the button, or pass MenuButtonDefault or MenuButtonCommands instead.

```python
class MenuButtonTextMustBeNonEmpty(BadRequest)
```

## `MenuButtonUrlMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “menu button url must be encoded in utf-8”: Telegram sends “Bad Request: menu button URL must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in web_app.url of a MenuButtonWebApp: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class MenuButtonUrlMustBeEncodedInUtf8(BadRequest)
```

## `MenuButtonWebAppError`

Error (tgforge.errors). `error_code` 400 with a description containing “menu button web app”: Telegram sends “Bad Request: menu button Web App …” (the error catalogue).

What to do: The web_app.url of set_chat_menu_button's MenuButtonWebApp is not a valid HTTPS URL (the rest of the text says why): give the Mini App's https:// URL with a full host name.

```python
class MenuButtonWebAppError(BadRequest)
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

## `MessageHasNoFile`

Error (tgforge.errors). `error_code` 400 with a description containing “message has no file”: Telegram sends “Bad Request: message has no file” (the error catalogue).

What to do: tdlib could not build the media of a game or story business message; a game the bot sends with business_connection_id always has it, and the Bot API server sends no story messages, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class MessageHasNoFile(BadRequest)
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

## `MessageIdentifierIsNotSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “message identifier is not specified”: Telegram sends “Bad Request: message identifier is not specified” (the error catalogue).

What to do: An edit_message_… method (edit_message_text, edit_message_caption, edit_message_media, edit_message_live_location, stop_message_live_location, edit_message_widget_data, edit_message_reply_markup), set_game_score or get_game_high_scores got neither chat_id and message_id nor a non-empty inline_message_id. Pass chat_id and message_id for a message in a chat, or the inline_message_id of the update (CallbackQuery, ChosenInlineResult) for a message sent via inline mode.

```python
class MessageIdentifierIsNotSpecified(BadRequest)
```

## `MessageIdentifierMustBeNumber`

Error (tgforge.errors). `error_code` 400 with a description containing “message identifier must be a number”: Telegram sends “Bad Request: message identifier must be a Number” (the error catalogue).

What to do: An item of message_ids of forward_messages, copy_messages, delete_messages or delete_business_messages is neither a number nor a str (a Message object or None, for example): pass the int ids, such as message.message_id for each message.

```python
class MessageIdentifierMustBeNumber(BadRequest)
```

## `MessageIdentifiersAreNotSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “message identifiers are not specified”: Telegram sends “Bad Request: message identifiers are not specified” (the error catalogue).

What to do: message_ids of forward_messages, copy_messages, delete_messages or delete_business_messages is missing or an empty str, or an empty list in forward_messages or copy_messages: pass a list of 1-100 message ids, such as [message.message_id].

```python
class MessageIdentifiersAreNotSpecified(BadRequest)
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

## `MessagePollNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “message poll not found”: Telegram sends “Bad Request: message poll not found” (the error catalogue).

What to do: stop_poll could not read the poll back after stopping it (the message was deleted or changed meanwhile): the poll is most likely stopped already; check the chat instead of retrying.

```python
class MessagePollNotFound(BadRequest)
```

## `MessageSendFailed`

Error (tgforge.errors). `error_code` 400 with a description containing “message send failed”: Telegram sends “Bad Request: message send failed” (the error catalogue).

What to do: Telegram failed to send the message and gave no more precise reason: send it again.

```python
class MessageSendFailed(BadRequest)
```

## `MessageSenderIsNotAccessible`

Error (tgforge.errors). `error_code` 400 with a description containing “message sender is not accessible”: Telegram sends “Bad Request: message sender is not accessible” (the error catalogue).

What to do: tdlib can't use the user or chat whose messages the request is about, as the bot has not met that sender: take the sender's id from an update of their messages.

```python
class MessageSenderIsNotAccessible(BadRequest)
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

## `MessageToGetGameHighScoresNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “message to get game high scores not found”: Telegram sends “Bad Request: message to get game high scores not found” (the error catalogue).

What to do: get_game_high_scores found no message_id in chat_id (deleted, of another chat, or message_id missing): pass chat_id and message_id of the game message the bot sent, or only inline_message_id for a game sent in inline mode.

```python
class MessageToGetGameHighScoresNotFound(BadRequest)
```

## `MessageToPinNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “message to pin not found”: Telegram sends “Bad Request: message to pin not found” (the error catalogue).

What to do: pin_chat_message got a message_id that is no message of chat_id (deleted, or of another chat): pin only a message of that chat the bot got in an update or sent itself.

```python
class MessageToPinNotFound(BadRequest)
```

## `MessageToReactNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “message to react not found”: Telegram sends “Bad Request: message to react not found” (the error catalogue).

What to do: set_message_reaction found no message_id in chat_id: react only to messages of that chat the bot has seen in an update; a deleted message or one of another chat gives this error.

```python
class MessageToReactNotFound(BadRequest)
```

## `MessageToSetGameScoreNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “message to set game score not found”: Telegram sends “Bad Request: message to set game score not found” (the error catalogue).

What to do: set_game_score found no message_id in chat_id (deleted, of another chat, or message_id missing): pass chat_id and message_id of the game message the bot sent, or only inline_message_id for a game sent in inline mode.

```python
class MessageToSetGameScoreNotFound(BadRequest)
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

## `MessageWithWidgetToEditNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “message with widget to edit not found”: Telegram sends “Bad Request: message with widget to edit not found” (the error catalogue).

What to do: edit_message_widget_data found no message_id in chat_id: ids are counted per chat, the message may have been deleted, or the bot is no longer a member of the supergroup or channel; for a widget sent in inline mode, pass inline_message_id instead.

```python
class MessageWithWidgetToEditNotFound(BadRequest)
```

## `MessagesCanBeScheduledTillOnlineOnlyInPrivateChats`

Error (tgforge.errors). `error_code` 400 with a description containing “messages can be scheduled till online only in private chats”: Telegram sends “Bad Request: messages can be scheduled till online only in private chats” (the error catalogue).

What to do: "Send when online" waits for one user, so it exists in private chats only: send to groups and channels immediately.

```python
class MessagesCanBeScheduledTillOnlineOnlyInPrivateChats(BadRequest)
```

## `MessagesCanSelfDestructOnlyInPrivateChats`

Error (tgforge.errors). `error_code` 400 with a description containing “messages can self-destruct only in private chats”: Telegram sends “Bad Request: messages can self-destruct only in private chats” (the error catalogue).

What to do: tdlib got media set to self-destruct for a chat that is not a private one; the Bot API server never marks media so, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class MessagesCanSelfDestructOnlyInPrivateChats(BadRequest)
```

## `MessagesCantBeExplicitlySentToSavedMessagesTopic`

Error (tgforge.errors). `error_code` 400 with a description containing “messages can't be explicitly sent to a saved messages topic”: Telegram sends “Bad Request: messages can't be explicitly sent to a Saved Messages topic” (the error catalogue).

What to do: tdlib was asked to send into a Saved Messages topic, which takes no message sent to it directly; the Bot API server never sends there, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class MessagesCantBeExplicitlySentToSavedMessagesTopic(BadRequest)
```

## `MessagesCantBePinnedOnlyForSelfInChat`

Error (tgforge.errors). `error_code` 400 with a description containing “messages can't be pinned only for self in the chat”: Telegram sends “Bad Request: messages can't be pinned only for self in the chat” (the error catalogue).

What to do: tdlib was asked to pin a message for the bot alone, which only a private chat allows; pin_chat_message always pins for everyone, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class MessagesCantBePinnedOnlyForSelfInChat(BadRequest)
```

## `MessagesMustNotBeSentToSelf`

Error (tgforge.errors). `error_code` 400 with a description containing “messages must not be sent to self”: Telegram sends “Bad Request: messages must not be sent to self” (the error catalogue).

What to do: A method called with business_connection_id got the business account's own chat as chat_id (BusinessConnection.user_chat_id): business messages go to the account's chats with other users, so pass the chat.id of the business message instead.

```python
class MessagesMustNotBeSentToSelf(BadRequest)
```
