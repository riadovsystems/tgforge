# Errors (8)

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

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the expression of a RichTextMathematicalExpression or an InputRichBlockMathematicalExpression arrived as JSON text written outside tgforge: the rich_message of send_rich_message, send_rich_message_draft, edit_message_text or edit_ephemeral_message_text, or results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InputRichMessageContent, passed as a str, e.g. made with json.dumps, whose expression holds a \uD800-\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InputRichMessage and InlineQueryResult objects, or an expression of plain text.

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

What to do: tdlib got a null InputRichMessageMedia item; the Bot API server builds every item of the media list itself (one without media is refused first), so a bot sees this only from a modified Bot API server; ask its operator.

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

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the text of a MenuButtonWebApp arrived as JSON text written outside tgforge: menu_button of set_chat_menu_button passed as a str, e.g. made with json.dumps, whose text holds a \uD800-\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass a MenuButtonWebApp, or plain text as its text.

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

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so web_app.url of a MenuButtonWebApp arrived as JSON text written outside tgforge: menu_button of set_chat_menu_button passed as a str, e.g. made with json.dumps, whose web_app.url holds a \uD800-\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass a MenuButtonWebApp, or a web_app.url of plain text.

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

What to do: Only tdlib's setChatMessageAutoDeleteTime gives this (a negative auto-delete timer), a request of user accounts that tdlib refuses to bots, so no Bot API method is known to cause it.

```python
class MessageAutoDeleteTimeCantBeNegative(BadRequest)
```

## `MessageAutoDeleteTimeInChatCantBeChanged`

Error (tgforge.errors). `error_code` 400 with a description containing “message auto-delete time in the chat can't be changed”: Telegram sends “Bad Request: message auto-delete time in the chat can't be changed” (the error catalogue).

What to do: tdlib was asked to change the message auto-delete time of a chat where it can't be changed; only user accounts set it (ChatFullInfo.message_auto_delete_time only shows it) and tdlib refuses the request to bots first, so no Bot API method is known to cause it.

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

What to do: approve_suggested_post or decline_suggested_post got a message that is no pending suggested post the bot may act on: one already approved or declined, no suggested post at all, one sent by the bot, or one suggested by the channel's side; chat_id must be the channel's direct messages chat. To approve, the bot also needs can_post_messages, and a post whose suggested date is more than a day past can't be approved any more.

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

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the language of a "pre" entity arrived invalid from one of two sources: a text with parse_mode="HTML" whose <code class="language-..."> holds a numeric character reference from &#xD800; to &#xDFFF; (tdlib decodes attributes without a check), so write the language in plain characters; or entities passed as a str, e.g. made with json.dumps, whose language holds a \uD800-\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8, so pass MessageEntity objects.

```python
class MessageEntityPreCodeLanguageMustBeEncodedInUtf8(BadRequest)
```

## `MessageEntityTextUrlUrlMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “messageentitytexturl.url must be encoded in utf-8”: Telegram sends “Bad Request: messageEntityTextUrl.url must be encoded in UTF-8” (the error catalogue).

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the url of a "text_link" entity arrived invalid from one of two sources: a text with parse_mode="HTML" whose <a href="..."> holds a numeric character reference from &#xD800; to &#xDFFF; (tdlib decodes attributes without a check), so write the URL in plain characters; or entities passed as a str, e.g. made with json.dumps, whose url holds a \uD800-\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8, so pass MessageEntity objects.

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

What to do: tdlib got a message that is not a group call, successful payment or giveaway message for a request about one; those requests are user accounts' and tdlib refuses them to bots first, so no Bot API method is known to cause it.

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

What to do: Only clicking an animated emoji in a message, an action of a user account, gives this; tdlib refuses such requests to bots before the check, so no Bot API method is known to cause it.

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

What to do: tdlib got a local message without a sender; only user accounts add local messages and tdlib refuses that request to bots first, so no Bot API method is known to cause it.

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

What to do: stop_poll stopped the poll, but the message the Bot API server holds (or got back for a business message) is no poll, an unexpected state: the poll is most likely stopped already; check the chat instead of retrying.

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

What to do: tdlib got no message sender where it needs one; the Bot API server always builds the sender (with neither user_id nor actor_chat_id it answers "sender_chat_id is empty" itself), so a bot sees this only from a modified Bot API server; ask its operator.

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

What to do: copy_message found no message_id in from_chat_id: the message was deleted, belongs to another chat (ids are counted per chat, so take from_chat_id and message_id from the same Message), or the bot is no member of the supergroup or channel from_chat_id names.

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

What to do: delete_message_reaction found no message_id in chat_id: the message was deleted or belongs to another chat; nothing is left to remove, so this can usually be ignored.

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

What to do: forward_message found no message_id in from_chat_id: the message was deleted or belongs to another chat, so take from_chat_id and message_id from the same Message. forward_message, forward_messages and copy_messages also give it when the bot is no member of the supergroup or channel from_chat_id names.

```python
class MessageToForwardNotFound(BadRequest)
```

## `MessageToGetGameHighScoresNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “message to get game high scores not found”: Telegram sends “Bad Request: message to get game high scores not found” (the error catalogue).

What to do: get_game_high_scores found no message_id in chat_id (deleted, of another chat, or message_id missing), or the bot is no longer a member of the supergroup or channel: pass chat_id and message_id of the game message the bot sent, or only inline_message_id for a game sent in inline mode.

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

What to do: set_game_score found no message_id in chat_id (deleted, of another chat, or message_id missing), or the bot is no longer a member of the supergroup or channel: pass chat_id and message_id of the game message the bot sent, or only inline_message_id for a game sent in inline mode.

```python
class MessageToSetGameScoreNotFound(BadRequest)
```

## `MessageToUnpinNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “message to unpin not found”: Telegram sends “Bad Request: message to unpin not found” (the error catalogue).

What to do: unpin_chat_message found nothing to unpin: without message_id, the chat has no pinned message; with it, the message is deleted or belongs to another chat. Take the id from ChatFullInfo.pinned_message (get_chat), or treat it as already unpinned.

```python
class MessageToUnpinNotFound(BadRequest)
```

## `MessageTooLong`

Error (tgforge.errors). `error_code` 400 with a description containing “message_too_long”: Telegram sends “Bad Request: MESSAGE_TOO_LONG” (the error catalogue).

What to do: Telegram's servers found a text too long (MESSAGE_TOO_LONG). A send, albums included, reports this as MessageIsTooLong, so it came from another request, such as edit_message_text or edit_message_caption: shorten the text (4096 characters, 1024 for a caption) or send the rest as a new message.

```python
class MessageTooLong(BadRequest)
```

## `MessageWasNotForwarded`

Error (tgforge.errors). `error_code` 400 with a description containing “message was not forwarded”: Telegram sends “Bad Request: message was not forwarded” (the error catalogue).

What to do: Telegram's servers accepted the forward but answered without the new message: retry once, and if it repeats, check the message in from_chat_id before forwarding it again.

```python
class MessageWasNotForwarded(BadRequest)
```

## `MessageWasNotSent`

Error (tgforge.errors). `error_code` 400 with a description containing “message was not sent”: Telegram sends “Bad Request: message was not sent” (the error catalogue).

What to do: Telegram's answer to send_media_group lacked one item of the album, which did not go out (the others may have been sent): retry that item once; if it repeats, check its file and caption, as Telegram filtered that one.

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

What to do: tdlib refuses "send when online" outside a private chat; only user accounts schedule messages (the Bot API server sends none, and tdlib refuses a bot's schedule first), so no Bot API method is known to cause it.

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

## `MethodCanBeUsedToSetThumbnailOnlyForCustomEmoji`

Error (tgforge.errors). `error_code` 400 with a description containing “the method can be used to set thumbnail only for custom emoji sticker sets”: Telegram sends “Bad Request: the method can be used to set thumbnail only for custom emoji sticker sets” (the error catalogue).

What to do: set_custom_emoji_sticker_set_thumbnail was called for a regular or mask sticker set: set the thumbnail of those with set_sticker_set_thumbnail.

```python
class MethodCanBeUsedToSetThumbnailOnlyForCustomEmoji(BadRequest)
```

## `MethodCantBeUsedToSetThumbnailOfCustomEmojiSticker`

Error (tgforge.errors). `error_code` 400 with a description containing “the method can't be used to set thumbnail of custom emoji sticker sets”: Telegram sends “Bad Request: the method can't be used to set thumbnail of custom emoji sticker sets” (the error catalogue).

What to do: set_sticker_set_thumbnail was called for a custom emoji sticker set: use set_custom_emoji_sticker_set_thumbnail with the custom_emoji_id of a sticker of the set.

```python
class MethodCantBeUsedToSetThumbnailOfCustomEmojiSticker(BadRequest)
```

## `MethodForSupergroupsOnly`

Error (tgforge.errors). `error_code` 400 with a description containing “method is available only in supergroups”.

What to do: This method works in supergroups only, not in basic groups: upgrade the group to a supergroup and use its new chat id.

```python
class MethodForSupergroupsOnly(BadRequest)
```

## `MethodIsAvailableOnlyInGroupsAndSupergroups`

Error (tgforge.errors). `error_code` 400 with a description containing “method is available only in groups and supergroups”: Telegram sends “Bad Request: method is available only in groups and supergroups” (the error catalogue).

What to do: set_chat_administrator_custom_title or set_chat_member_tag got the chat_id of a private chat or a channel: custom titles and member tags exist in groups and supergroups only, so pass such a chat.

```python
class MethodIsAvailableOnlyInGroupsAndSupergroups(BadRequest)
```

## `MethodIsAvailableOnlyInSupergroupAndChannelChats`

Error (tgforge.errors). `error_code` 400 with a description containing “method is available only in supergroup and channel chats”: Telegram sends “Bad Request: method is available only in supergroup and channel chats” (the error catalogue).

What to do: promote_chat_member or unban_chat_member got the chat_id of a basic group or a private chat: the Bot API server takes these methods for supergroups and channels only. A basic group becomes a supergroup when its owner upgrades it, under a new chat id (Message.migrate_to_chat_id).

```python
class MethodIsAvailableOnlyInSupergroupAndChannelChats(BadRequest)
```

## `MethodNotFound`

Error (tgforge.errors). `error_code` 404 with a description containing “method not found”: Telegram sends “Not Found: method not found” (the error catalogue).

What to do: The Bot API server knows no method of that name: check the name passed to bot.call(), the docs name such as "sendMessage"; or, when base_url points to your own Bot API server, update that server: it is older than the Bot API version that added the method.

```python
class MethodNotFound(NotFound)
```

## `MsgIdInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “msg_id_invalid”: Telegram sends “Bad Request: MSG_ID_INVALID” (the error catalogue).

What to do: Telegram's servers rejected a message identifier of the request (MSG_ID_INVALID): the id names no message of that chat as the server sees it; never reuse a message_id across chats or after the message was deleted.

```python
class MsgIdInvalid(BadRequest)
```

## `MsgWaitFailed`

Error (tgforge.errors). `error_code` 400 with a description containing “msg_wait_failed”: Telegram sends “Bad Request: MSG_WAIT_FAILED” (the error catalogue).

What to do: Telegram's servers didn't run a request because one it had to wait for failed (MSG_WAIT_FAILED); tdlib sends such requests again itself, so a bot is not expected to see it; if it does, send the request again.

```python
class MsgWaitFailed(BadRequest)
```

## `MsgWaitTimeout`

Error (tgforge.errors). `error_code` 400 with a description containing “msg_wait_timeout”: Telegram sends “Bad Request: MSG_WAIT_TIMEOUT” (the error catalogue).

What to do: Telegram's servers didn't run a request because one it had to wait for took too long (MSG_WAIT_TIMEOUT); tdlib sends such requests again itself, so a bot is not expected to see it; if it does, send the request again.

```python
class MsgWaitTimeout(BadRequest)
```

## `MtprotoClusterInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “mtproto_cluster_invalid”: Telegram sends “Bad Request: MTPROTO_CLUSTER_INVALID” (the error catalogue).

What to do: Telegram's servers refused the data center a file_id names for its file: pass the file_id exactly as received; if it was, upload the file again with InputFile.

```python
class MtprotoClusterInvalid(BadRequest)
```

## `NameMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “name must be non-empty”: Telegram sends “Bad Request: name must be non-empty” (the error catalogue).

What to do: The topic name is empty, or only spaces once Telegram trims it: create_forum_topic and edit_general_forum_topic take 1-128 characters; edit_forum_topic keeps the current name when name is left out.

```python
class NameMustBeNonEmpty(BadRequest)
```

## `NeedAdministratorRightsInChannelChat`

Error (tgforge.errors). `error_code` 400 with a description containing “need administrator rights in the channel chat”: Telegram sends “Bad Request: need administrator rights in the channel chat” (the error catalogue).

What to do: The bot may not post in this channel: make it an administrator with the can_post_messages right.

```python
class NeedAdministratorRightsInChannelChat(BadRequest)
```

## `NeedFullLocalOrGenerate`

Error (tgforge.errors). `error_code` 400 with a description containing “need full local (or generate, or inactive remote) location for upload”: Telegram sends “Bad Request: need full local (or generate, or inactive remote) location for upload” (the error catalogue).

What to do: Telegram had to upload a file anew but holds neither its contents nor a way to fetch them (a file_id that cannot be reused here): pass the file's contents as InputFile.

```python
class NeedFullLocalOrGenerate(BadRequest)
```

## `NeedOwnerRightsInGroupChat`

Error (tgforge.errors). `error_code` 400 with a description containing “need owner rights in the group chat”: Telegram sends “Bad Request: need owner rights in the group chat” (the error catalogue).

What to do: tdlib needs a basic group's creator rights to change its administrators, which a bot never has; the Bot API server answers every basic-group request that would get here itself first, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class NeedOwnerRightsInGroupChat(BadRequest)
```

## `NewFilesCantBeUploadedUsingMethod`

Error (tgforge.errors). `error_code` 400 with a description containing “new files can't be uploaded using the method”: Telegram sends “Bad Request: new files can't be uploaded using the method” (the error catalogue).

What to do: This method takes only files already on Telegram, not a new upload: pass the file_id of a file sent before (from the Message that carried it) instead of an InputFile.

```python
class NewFilesCantBeUploadedUsingMethod(BadRequest)
```

## `NewPermissionsMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “new permissions must be non-empty”: Telegram sends “Bad Request: new permissions must be non-empty” (the error catalogue).

What to do: tdlib got no permissions object for the chat; the Bot API server builds one from the permissions of set_chat_permissions, or fails first when it can't parse them, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class NewPermissionsMustBeNonEmpty(BadRequest)
```

## `NewProfilePhotoMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “new profile photo must be non-empty”: Telegram sends “Bad Request: new profile photo must be non-empty” (the error catalogue).

What to do: tdlib got no new profile photo for the bot; the Bot API server rejects a set_my_profile_photo without a photo itself ("photo isn't specified"), so a bot sees this only from a modified Bot API server; ask its operator. To remove the photo, call remove_my_profile_photo.

```python
class NewProfilePhotoMustBeNonEmpty(BadRequest)
```

## `NoLocation`

Error (tgforge.errors). `error_code` 400 with a description containing “no location”: Telegram sends “Bad Request: no location” (the error catalogue).

What to do: tdlib found no location of the file where it needed one, an internal state of the Bot API server's tdlib: send the request again; if it repeats, take the file_id anew from an update or upload the file with InputFile.

```python
class NoLocation(BadRequest)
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
