# Errors (5)

## `GameShortNameMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “game short name must be non-empty”: Telegram sends “Bad Request: game short name must be non-empty” (the error catalogue).

What to do: game_short_name of send_game was left empty once tdlib removed the characters it drops from strings (carriage returns and a few invisible Unicode characters): pass the short name of the game exactly as set up with @BotFather.

```python
class GameShortNameMustBeNonEmpty(BadRequest)
```

## `GamesCantBeSentToChannelDirectMessagesChats`

Error (tgforge.errors). `error_code` 400 with a description containing “games can't be sent to channel direct messages chats”: Telegram sends “Bad Request: games can't be sent to channel direct messages chats” (the error catalogue).

What to do: A game can't be sent to a channel direct messages chat, by send_game or by forwarding or copying a game message there: send it to a private chat, group or supergroup.

```python
class GamesCantBeSentToChannelDirectMessagesChats(BadRequest)
```

## `GenerationHasAlreadyBeenFinished`

Error (tgforge.errors). `error_code` 400 with a description containing “generation has already been finished”: Telegram sends “Bad Request: generation has already been finished” (the error catalogue).

What to do: Only tdlib's file generation requests (a generated file already finished) give this, and the Bot API's methods never call them: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class GenerationHasAlreadyBeenFinished(BadRequest)
```

## `GiftNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “gift not found”: Telegram sends “Bad Request: gift not found” (the error catalogue).

What to do: The name given to get_unique_gift names no unique gift: pass UniqueGift.name exactly as the bot received it.

```python
class GiftNotFound(BadRequest)
```

## `GroupChatWasDeleted`

Error (tgforge.errors). `error_code` 403 with a description containing “the group chat was deleted”: Telegram sends “Forbidden: the group chat was deleted” (the error catalogue).

What to do: The basic group was deleted (deactivated without an upgrade to a supergroup): it takes no more requests, so stop sending there and drop its chat_id.

```python
class GroupChatWasDeleted(Forbidden)
```

## `GroupMembersAreHiddenByDefaultInChannels`

Error (tgforge.errors). `error_code` 400 with a description containing “group members are hidden by default in channels”: Telegram sends “Bad Request: group members are hidden by default in channels” (the error catalogue).

What to do: tdlib was asked to hide the member list of a channel, whose subscribers are hidden anyway; no Bot API method hides members, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class GroupMembersAreHiddenByDefaultInChannels(BadRequest)
```

## `GroupNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “group not found”: Telegram sends “Bad Request: group not found” (the error catalogue).

What to do: tdlib did not know the basic group of the request: use the chat_id an update of that group gave, and after its upgrade to a supergroup the new chat_id (migrate_to_chat_id of ChatMigrated).

```python
class GroupNotFound(BadRequest)
```

## `GroupSendFailed`

Error (tgforge.errors). `error_code` 400 with a description containing “group send failed”: Telegram sends “Bad Request: group send failed” (the error catalogue).

What to do: send_media_group failed as a whole because another item of the album could not be sent: check every item's media (the file, file_id or URL) and send the album again.

```python
class GroupSendFailed(BadRequest)
```

## `HashMustBeString`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse passportelementerror: …hash must be a string”, the text of `CantParsePassportElementError` around “Bad Request: hash must be a string” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: An item of file_hashes of a PassportElementErrorFiles or PassportElementErrorTranslationFiles (errors of set_passport_data_errors) is not a str: pass the base64-encoded file hashes as str.

```python
class HashMustBeString(CantParsePassportElementError)
```

## `HaveNoAccessToChat`

Error (tgforge.errors). `error_code` 400 with a description containing “have no access to the chat”: Telegram sends “Bad Request: have no access to the chat” (the error catalogue).

What to do: The bot lost its access to this chat or never had it (not a member, or a private chat): have the bot added to the chat again, or stop calling methods for it.

```python
class HaveNoAccessToChat(BadRequest)
```

## `HaveNoAccessToGiftReceiver`

Error (tgforge.errors). `error_code` 400 with a description containing “have no access to the gift receiver”: Telegram sends “Bad Request: have no access to the gift receiver” (the error catalogue).

What to do: tdlib has no access to the receiver of send_gift (user_id, or chat_id of a channel), though the Bot API server found it: pass a receiver the bot can reach.

```python
class HaveNoAccessToGiftReceiver(BadRequest)
```

## `HaveNoAccessToNewGiftOwner`

Error (tgforge.errors). `error_code` 400 with a description containing “have no access to the new gift owner”: Telegram sends “Bad Request: have no access to the new gift owner” (the error catalogue).

What to do: transfer_gift's new_owner_chat_id is a chat tdlib doesn't know, so the gift can't be addressed to it: pass the id of a user the bot has seen in an update, and note the method's rule that the chat must have been active in the last 24 hours.

```python
class HaveNoAccessToNewGiftOwner(BadRequest)
```

## `HaveNoAccessToUser`

Error (tgforge.errors). `error_code` 400 with a description containing “have no access to the user”: Telegram sends “Bad Request: have no access to the user” (the error catalogue).

What to do: The bot has no access to this user: Telegram lets a bot use a user only once it has seen them (a message, a callback query, a chat member update); take user_id from such an update, as for create_new_sticker_set's owner.

```python
class HaveNoAccessToUser(BadRequest)
```

## `HaveNotEnoughTelegramStars`

Error (tgforge.errors). `error_code` 400 with a description containing “have not enough telegram stars”: Telegram sends “Bad Request: have not enough Telegram Stars” (the error catalogue).

What to do: tdlib found the account's own Telegram Stars balance too low; it checks so only for user accounts and for paid messages, which the Bot API server sends with no price, so no Bot API method is known to cause it. The bot's balance is in get_my_star_balance, a business account's in get_business_account_star_balance.

```python
class HaveNotEnoughTelegramStars(BadRequest)
```

## `HeightOfPhotoIsTooBig`

Error (tgforge.errors). `error_code` 400 with a description containing “height of the photo is too big”: Telegram sends “Bad Request: height of the photo is too big” (the error catalogue).

What to do: Telegram took the photo's height as out of range: downscale the image (the Bot API documents width + height at most 10000) or send it with send_document.

```python
class HeightOfPhotoIsTooBig(BadRequest)
```

## `InlineButtonMustBeObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inputrichblock: …inlinebutton must be an object”, the text of `CantParseInputRichBlock` around “Bad Request: inlineButton must be an Object” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: The button of a RichTextButton, or an item of buttons of an InputRichBlockButtons, is no JSON object: pass a RichMessageButton, which tgforge sends as an object (so a hand-built value or bot.call() sent something else). In a block of an InputRichMessage the text comes inside "Can't parse InputRichBlock: …" (an item of buttons also inside "Can't parse RichMessageButton: …"), and in quote_rich_texts of the reply_parameters alone: this class both ways; in a result of answer_inline_query it raises CantParseInlineQueryResult.

```python
class InlineButtonMustBeObject(CantParseInputRichBlock)
```

## `InlineKeyboardButtonCopiedTextMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “inline keyboard button copied text must be encoded in utf-8”: Telegram sends “Bad Request: inline keyboard button copied text must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in copy_text.text of an inline keyboard button or a RichMessageButton: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class InlineKeyboardButtonCopiedTextMustBeEncodedInUtf8(BadRequest)
```

## `InlineKeyboardButtonError`

Error (tgforge.errors). `error_code` 400 with a description containing “inline keyboard button”: Telegram sends “Bad Request: inline keyboard button …” (the error catalogue).

What to do: An inline keyboard button or a RichMessageButton was refused, and the rest of the text says why. tdlib's only text of this form is about an invalid url, which raises ButtonUrlInvalid, so this class only takes texts tdlib may add later.

```python
class InlineKeyboardButtonError(BadRequest)
```

## `InlineKeyboardButtonForwardTextMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “inline keyboard button forward text must be encoded in utf-8”: Telegram sends “Bad Request: inline keyboard button forward text must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in login_url.forward_text of an inline keyboard button or a RichMessageButton: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class InlineKeyboardButtonForwardTextMustBeEncodedInUtf8(BadRequest)
```

## `InlineKeyboardButtonLogin`

Error (tgforge.errors). `error_code` 400 with a description containing “inline keyboard button login”: Telegram sends “Bad Request: inline keyboard button login …” (the error catalogue).

What to do: The login_url.url of an inline keyboard button or a RichMessageButton is not a valid HTTPS URL (the rest of the text says why): give an https:// URL with a full host name; tg:// and http:// links are refused (http:// only works on the test server).

```python
class InlineKeyboardButtonLogin(BadRequest)
```

## `InlineKeyboardButtonLoginUrlMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “inline keyboard button login url must be encoded in utf-8”: Telegram sends “Bad Request: inline keyboard button login URL must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in login_url.url of an inline keyboard button or a RichMessageButton: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class InlineKeyboardButtonLoginUrlMustBeEncodedInUtf8(BadRequest)
```

## `InlineKeyboardButtonMustBeObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inlinekeyboardbutton: …inlinekeyboardbutton must be an object”, the text of `CantParseInlineKeyboardButton` around “Bad Request: inlineKeyboardButton must be an Object” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: An item of a row of the inline_keyboard of an InlineKeyboardMarkup (reply_markup) is no JSON object: a str (the Bot API server takes a str as a button of a reply keyboard only), a number, or a list (rows nested once too often). Pass rows of InlineKeyboardButton objects: InlineKeyboardMarkup(inline_keyboard=[[button]]). In a result of answer_inline_query the text raises CantParseInlineQueryResult.

```python
class InlineKeyboardButtonMustBeObject(CantParseInlineKeyboardButton)
```

## `InlineKeyboardButtonSwitchInlineQueryMustBeEncoded`

Error (tgforge.errors). `error_code` 400 with a description containing “inline keyboard button switch inline query must be encoded in utf-8”: Telegram sends “Bad Request: inline keyboard button switch inline query must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the query of a switch_inline_query, switch_inline_query_current_chat or switch_inline_query_chosen_chat button: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class InlineKeyboardButtonSwitchInlineQueryMustBeEncoded(BadRequest)
```

## `InlineKeyboardButtonTextMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “inline keyboard button text must be encoded in utf-8”: Telegram sends “Bad Request: inline keyboard button text must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the text of an inline keyboard button: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class InlineKeyboardButtonTextMustBeEncodedInUtf8(BadRequest)
```

## `InlineKeyboardButtonTextMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “inline keyboard button text must be non-empty”: Telegram sends “Bad Request: inline keyboard button text must be non-empty” (the error catalogue).

What to do: An inline keyboard button has an icon_custom_emoji_id but an empty text (a button with neither is left out without an error): give the button a text.

```python
class InlineKeyboardButtonTextMustBeNonEmpty(BadRequest)
```

## `InlineKeyboardButtonTypeMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “inline keyboard button type must be non-empty”: Telegram sends “Bad Request: inline keyboard button type must be non-empty” (the error catalogue).

What to do: tdlib got an inline keyboard button without its kind; the Bot API server takes it from the button's fields (url, callback_data, web_app, …) and refuses a button with none of them, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class InlineKeyboardButtonTypeMustBeNonEmpty(BadRequest)
```

## `InlineKeyboardButtonWebApp`

Error (tgforge.errors). `error_code` 400 with a description containing “inline keyboard button web app”: Telegram sends “Bad Request: inline keyboard button Web App …” (the error catalogue).

What to do: The web_app.url of an inline keyboard button or a RichMessageButton is not a valid HTTPS URL (the rest of the text says why): give the Web App's https:// URL with a full host name.

```python
class InlineKeyboardButtonWebApp(BadRequest)
```

## `InlineKeyboardButtonWebAppUrlMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “inline keyboard button web app url must be encoded in utf-8”: Telegram sends “Bad Request: inline keyboard button Web App URL must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in web_app.url of an inline keyboard button or a RichMessageButton: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class InlineKeyboardButtonWebAppUrlMustBeEncodedInUtf8(BadRequest)
```

## `InlineKeyboardExpected`

Error (tgforge.errors). `error_code` 400 with a description containing “inline keyboard expected”: Telegram sends “Bad Request: inline keyboard expected” (the error catalogue).

What to do: reply_markup must be an InlineKeyboardMarkup here, as in a message to a channel, an edit of a message or an inline query result: a ReplyKeyboardMarkup, ReplyKeyboardRemove or ForceReply can't be used, so pass an InlineKeyboardMarkup or leave reply_markup out.

```python
class InlineKeyboardExpected(BadRequest)
```

## `InlineMessageMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “inline message must be non-empty”: Telegram sends “Bad Request: inline message must be non-empty” (the error catalogue).

What to do: tdlib got an inline query result without the message to send; the Bot API server requires input_message_content for an InlineQueryResultArticle and builds the message of every other result from its own fields, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class InlineMessageMustBeNonEmpty(BadRequest)
```

## `InlineQueryButtonWebApp`

Error (tgforge.errors). `error_code` 400 with a description containing “inline query button web app”: Telegram sends “Bad Request: inline query button Web App …” (the error catalogue).

What to do: The web_app.url of answer_inline_query's InlineQueryResultsButton is not a valid HTTPS URL (the rest of the text says why): give the Web App's https:// URL with a full host name.

```python
class InlineQueryButtonWebApp(BadRequest)
```

## `InlineQueryResultMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “inline query result must be non-empty”: Telegram sends “Bad Request: inline query result must be non-empty” (the error catalogue).

What to do: tdlib got an inline query result that is null; the Bot API server builds one for every result it accepts (answer_inline_query, answer_web_app_query, answer_guest_query, save_prepared_inline_message) or refuses it itself, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class InlineQueryResultMustBeNonEmpty(BadRequest)
```

## `InlineQueryResultMustBeObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inlinequeryresult: …inline query result must be an object”, the text of `CantParseInlineQueryResult` around “Bad Request: inline query result must be an object” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: An inline query result is JSON but no object (a list, a number or a JSON string): result of save_prepared_inline_message, answer_web_app_query or answer_guest_query (sent alone), or an item of results of answer_inline_query (sent inside "Can't parse InlineQueryResult: …"), this class both ways. tgforge sends its InlineQueryResult types as objects, so a list, a str holding other JSON or a value of another type was passed (bot.call()): pass one InlineQueryResult as result, a list of them as results.

```python
class InlineQueryResultMustBeObject(CantParseInlineQueryResult)
```

## `InlineQueryResultsButtonMustBeObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inline query results button: …inlinequeryresultsbutton must be an object”, the text of `CantParseInlineQueryResultsButton` around “Bad Request: inlineQueryResultsButton must be an Object” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: button of answer_inline_query is JSON but no object (a list, a number, a JSON string or a boolean). tgforge sends an InlineQueryResultsButton as an object but a str as it is, so a str holding other JSON or a value of another type was passed (bot.call()): pass an InlineQueryResultsButton with text and exactly one of start_parameter or web_app.

```python
class InlineQueryResultsButtonMustBeObject(CantParseInlineQueryResultsButton)
```

## `InputFileIdIsNotSupportedForThumbnails`

Error (tgforge.errors). `error_code` 400 with a description containing “inputfileid is not supported for thumbnails”: Telegram sends “Bad Request: inputFileId is not supported for thumbnails” (the error catalogue).

What to do: tdlib got a thumbnail given by its local file id, which the Bot API server never sends (it passes a thumbnail only as a new upload), and tdlib drops such a thumbnail rather than failing: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class InputFileIdIsNotSupportedForThumbnails(BadRequest)
```

## `InputFileIsNotSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “inputfile is not specified”: Telegram sends “Bad Request: inputFile is not specified” (the error catalogue).

What to do: A file of the request reached Telegram as no file at all: give every file parameter, and the media of every InputMedia item, an InputFile, a file_id or an HTTP URL; leave an optional one (a thumbnail) out instead.

```python
class InputFileIsNotSpecified(BadRequest)
```

## `InputFileRemoteIsNotSupportedForThumbnails`

Error (tgforge.errors). `error_code` 400 with a description containing “inputfileremote is not supported for thumbnails”: Telegram sends “Bad Request: inputFileRemote is not supported for thumbnails” (the error catalogue).

What to do: tdlib got a thumbnail given as a file_id or URL; the Bot API server ignores a thumbnail that is not a new upload (pass thumbnail=InputFile(...)), and tdlib drops such a thumbnail rather than failing, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class InputFileRemoteIsNotSupportedForThumbnails(BadRequest)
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

## `InputStickerMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “input sticker must be non-empty”: Telegram sends “Bad Request: input sticker must be non-empty” (the error catalogue).

What to do: tdlib got a sticker to add to a set without its InputSticker; the Bot API server builds one for every item of create_new_sticker_set's stickers and for the sticker of add_sticker_to_set and replace_sticker_in_set, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class InputStickerMustBeNonEmpty(BadRequest)
```

## `InputStickerMustBeObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse sticker: …inputsticker must be an object”, the text of `CantParseSticker` around “Bad Request: inputSticker must be an Object” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: sticker of add_sticker_to_set or replace_sticker_in_set is JSON but no object (a list of InputSticker, a number or a JSON string): pass one InputSticker. An item of stickers of create_new_sticker_set that is no object (a file_id str, for example) gets the same text inside "Can't parse InputSticker: …", which raises CantParseInputSticker.

```python
class InputStickerMustBeObject(CantParseSticker)
```

## `InputStoryContentMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “input story content must be non-empty”: Telegram sends “Bad Request: input story content must be non-empty” (the error catalogue).

What to do: tdlib got a story without content; the Bot API server refuses post_story and edit_story without content itself ("Story content isn't specified"), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class InputStoryContentMustBeNonEmpty(BadRequest)
```

## `InputThumbnailNotSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “inputthumbnail not specified”: Telegram sends “Bad Request: inputThumbnail not specified” (the error catalogue).

What to do: tdlib got a thumbnail with no file in it; the Bot API server passes a thumbnail only when one was uploaded, and tdlib drops a thumbnail it can't use rather than failing, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class InputThumbnailNotSpecified(BadRequest)
```

## `InvalidAmountOfGramCentsSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid amount of gram cents specified”: Telegram sends “Bad Request: invalid amount of Gram cents specified” (the error catalogue).

What to do: The SuggestedPostPrice with currency="TON" in suggested_post_parameters has an amount outside the range Telegram allows for suggested posts: pass the price in nanograms within the range its amount documents, or leave price out for an unpaid post.

```python
class InvalidAmountOfGramCentsSpecified(BadRequest)
```

## `InvalidAmountOfTelegramStarsSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid amount of telegram stars specified”: Telegram sends “Bad Request: invalid amount of Telegram Stars specified” (the error catalogue).

What to do: The SuggestedPostPrice with currency="XTR" in suggested_post_parameters has an amount outside the range Telegram allows for suggested posts: pass the price in Telegram Stars within the range its amount documents, or leave price out for an unpaid post.

```python
class InvalidAmountOfTelegramStarsSpecified(BadRequest)
```

## `InvalidAmountOfTelegramStarsToTransferSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid amount of telegram stars to transfer specified”: Telegram sends “Bad Request: invalid amount of Telegram Stars to transfer specified” (the error catalogue).

What to do: transfer_business_account_stars got a star_count below 1 (0, negative or none): pass a positive number of Telegram Stars within the method's documented range.

```python
class InvalidAmountOfTelegramStarsToTransferSpecified(BadRequest)
```

## `InvalidAudioFileIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid audio file identifier specified”: Telegram sends “Bad Request: invalid audio file identifier specified” (the error catalogue).

What to do: tdlib got music for a story that is not an audio file on Telegram's servers; the Bot API server adds no music to the stories it posts, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class InvalidAudioFileIdentifierSpecified(BadRequest)
```

## `InvalidBasicGroupIdentifier`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid basic group identifier”: Telegram sends “Bad Request: invalid basic group identifier” (the error catalogue).

What to do: tdlib got a basic group id that is not a valid one: pass a basic group's chat_id exactly as an update gave it, never one made by hand, and after an upgrade the supergroup's chat_id.

```python
class InvalidBasicGroupIdentifier(BadRequest)
```

## `InvalidBotUserIdSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid bot_user_id specified”: Telegram sends “Bad Request: invalid bot_user_id specified” (the error catalogue).

What to do: tdlib got a login_url button with an invalid bot user id; the Bot API server sets it from login_url.bot_username only after finding that bot (an unknown username fails with "bot … not found"), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class InvalidBotUserIdSpecified(BadRequest)
```

## `InvalidBotUserIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid bot user identifier specified”: Telegram sends “Bad Request: invalid bot user identifier specified” (the error catalogue).

What to do: tdlib got another bot's user id to change or read the name, the descriptions or the settings of; the Bot API server always passes the bot's own id (set_my_name, set_my_description, set_my_settings, …), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class InvalidBotUserIdentifierSpecified(BadRequest)
```

## `InvalidCacheTimeSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid cache time specified”: Telegram sends “Bad Request: invalid cache time specified” (the error catalogue).

What to do: The cache_time of edit_shared_widget_data is outside 5-3600 seconds: pass a value in that range, or leave it out to keep the current one.

```python
class InvalidCacheTimeSpecified(BadRequest)
```

## `InvalidChatIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid chat identifier specified”: Telegram sends “Bad Request: invalid chat identifier specified” (the error catalogue).

What to do: tdlib got a chat id that is not a valid one (such as 0): pass every chat id, a sender_chat_id included, exactly as an update gave it, never one made by hand.

```python
class InvalidChatIdentifierSpecified(BadRequest)
```

## `InvalidCommunityIdentifier`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid community identifier”: Telegram sends “Bad Request: invalid community identifier” (the error catalogue).

What to do: tdlib got a community id that is no valid one; communities are read and managed only by user accounts (tdlib refuses a bot's community requests first), so the Bot API never returns it.

```python
class InvalidCommunityIdentifier(BadRequest)
```

## `InvalidCountryCodeSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid country code specified”: Telegram sends “Bad Request: invalid country code specified” (the error catalogue).

What to do: An item of send_poll's country_codes is not a two-letter ISO 3166-1 alpha-2 code: use codes such as "DE" or "US", and "FT" for voters with anonymous numbers.

```python
class InvalidCountryCodeSpecified(BadRequest)
```

## `InvalidCustomEmojiIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: invalid custom emoji identifier specified”, the text of `CantParseEntities` around “Bad Request: invalid custom emoji identifier specified”, or that text alone (the error catalogue).

What to do: The custom emoji id is not a number Telegram knows: take custom_emoji_id from a received message entity or a sticker of a custom emoji set, as a string of digits.

```python
class InvalidCustomEmojiIdentifierSpecified(CantParseEntities)
```

## `InvalidDateFormatUsed`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: invalid date format used”, the text of `CantParseEntities` around “Bad Request: invalid date format used”, or that text alone (the error catalogue).

What to do: The format attribute of a <tg-time> tag in a text with parse_mode="HTML" is neither "r" nor "R" (relative time) nor made only of the letters t, T, d, D, w and W: fix it, or leave it out.

```python
class InvalidDateFormatUsed(CantParseEntities)
```

## `InvalidDateSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid date specified”: Telegram sends “Bad Request: invalid date specified” (the error catalogue).

What to do: unix_time of a "date_time" MessageEntity or of a RichTextDateTime is 0 or negative: pass the Unix time the text stands for, a positive number of seconds.

```python
class InvalidDateSpecified(BadRequest)
```

## `InvalidFileHttpUrlSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid file http url specified: ”: Telegram sends “Bad Request: invalid file HTTP URL specified: …” (the error catalogue).

What to do: A str given as a file that is not a file_id is read as an HTTP URL, and this one could not be parsed (the text after the colon says why), often a local path passed as a str: wrap a local file in InputFile(path), or pass a full http:// or https:// URL.

```python
class InvalidFileHttpUrlSpecified(BadRequest)
```

## `InvalidFileId`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid file_id”: Telegram sends “Bad Request: invalid file_id” (the error catalogue).

What to do: The file_id given to get_file could not be resolved to a file (get_file answers so whatever tdlib's reason was): pass a file_id this bot received in an update, unchanged; file_ids are per bot, and a file_unique_id is no file_id.

```python
class InvalidFileId(BadRequest)
```

## `InvalidForumTopicIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid forum topic identifier specified”: Telegram sends “Bad Request: invalid forum topic identifier specified” (the error catalogue).

What to do: tdlib got a forum topic id that is no valid one: pass message_thread_id exactly as ForumTopic.message_thread_id or a topic message gave it, never one made by hand.

```python
class InvalidForumTopicIdentifierSpecified(BadRequest)
```

## `InvalidGiftIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid gift identifier specified”: Telegram sends “Bad Request: invalid gift identifier specified” (the error catalogue).

What to do: owned_gift_id (of convert_gift_to_stars, delete_business_account_gift, upgrade_gift or transfer_gift) is empty, not in the form Telegram gives it, or names a gift of a chat the bot can't access: pass it exactly as get_business_account_gifts (OwnedGiftRegular, OwnedGiftUnique) or a GiftInfo / UniqueGiftInfo gave it.

```python
class InvalidGiftIdentifierSpecified(BadRequest)
```

## `InvalidIconColorSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid icon color specified”: Telegram sends “Bad Request: invalid icon color specified” (the error catalogue).

What to do: create_forum_topic got an icon_color Telegram does not offer: pass one of 7322096 (0x6FB9F0), 16766590 (0xFFD67E), 13338331 (0xCB86DB), 9367192 (0x8EEE98), 16749490 (0xFF93B2) or 16478047 (0xFB6F5F), or leave it out.

```python
class InvalidIconColorSpecified(BadRequest)
```

## `InvalidInlineMessageContentSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid inline message content specified”: Telegram sends “Bad Request: invalid inline message content specified” (the error catalogue).

What to do: The rich_message of an InputRichMessageContent uses media that is not on Telegram's servers yet (given by HTTP URL, or a new upload): a rich message sent as an inline query result may use only previously uploaded files, so give each InputRichMessageMedia the file_id of a file the bot already sent or received.

```python
class InvalidInlineMessageContentSpecified(BadRequest)
```

## `InvalidInlineMessageIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid inline message identifier specified”: Telegram sends “Bad Request: invalid inline message identifier specified” (the error catalogue).

What to do: The inline_message_id is not one Telegram issued: pass it exactly as received (ChosenInlineResult, CallbackQuery, SentWebAppMessage or SentGuestMessage .inline_message_id) to edit_message_text, edit_message_media, set_game_score or another method taking inline_message_id; for a message in a chat, pass chat_id and message_id instead.

```python
class InvalidInlineMessageIdentifierSpecified(BadRequest)
```

## `InvalidLanguageCodeSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid language code specified”: Telegram sends “Bad Request: invalid language code specified” (the error catalogue).

What to do: language_code of set_my_commands, delete_my_commands, get_my_commands or one of the set_my_name / get_my_name, set_my_description / get_my_description, set_my_short_description / get_my_short_description methods must be empty or exactly two lowercase English letters (an ISO 639-1 code such as "en" or "uk"): "EN", "en-US" or "eng" are refused.

```python
class InvalidLanguageCodeSpecified(BadRequest)
```

## `InvalidListItemTypeSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid list item type specified”: Telegram sends “Bad Request: invalid list item type specified” (the error catalogue).

What to do: type of an InputRichBlockListItem of a rich message is none of "a", "A", "i", "I" and "1": pass one of them for an ordered list, or leave it out for an unordered one.

```python
class InvalidListItemTypeSpecified(BadRequest)
```

## `InvalidLiveLocationSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid live location specified”: Telegram sends “Bad Request: invalid live location specified” (the error catalogue).

What to do: The live location's latitude or longitude is out of range: give latitude within -90..90 and longitude within -180..180 (in send_location or InputLocationMessageContent with a live_period).

```python
class InvalidLiveLocationSpecified(BadRequest)
```

## `InvalidLocalPrefixSize`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid local prefix size”: Telegram sends “Bad Request: invalid local prefix size” (the error catalogue).

What to do: Only tdlib's file generation requests (a generated part's size out of range) give this, and the Bot API's methods never call them: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class InvalidLocalPrefixSize(BadRequest)
```

## `InvalidLocationSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid location specified”: Telegram sends “Bad Request: invalid location specified” (the error catalogue).

What to do: The location's latitude or longitude is out of range: give latitude within -90..90 and longitude within -180..180 (in send_location, InputLocationMessageContent, InputMediaLocation, or the location of an InputRichBlockMap).

```python
class InvalidLocationSpecified(BadRequest)
```

## `InvalidMapPropertiesSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid map properties specified”: Telegram sends “Bad Request: invalid map properties specified” (the error catalogue).

What to do: An InputRichBlockMap of a rich message has a zoom outside 0-24, a negative width or height, a width or height above 10000, a width and height above 10000 together, or one of them more than 20 times the other (a width with no height counts as such): pass values within those rules, or leave width and height out.

```python
class InvalidMapPropertiesSpecified(BadRequest)
```

## `InvalidMaxTipAmountOfCurrencySpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid max_tip_amount of the currency specified”: Telegram sends “Bad Request: invalid max_tip_amount of the currency specified” (the error catalogue).

What to do: The max_tip_amount of send_invoice, create_invoice_link or an InputInvoiceMessageContent is negative or over 999999999999: pass a positive amount in the smallest units of the currency (145 for US$ 1.45), or leave it out (always for payments in Telegram Stars, which take no tips).

```python
class InvalidMaxTipAmountOfCurrencySpecified(BadRequest)
```

## `InvalidMediaPriceSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid media price specified”: Telegram sends “Bad Request: invalid media price specified” (the error catalogue).

What to do: send_paid_media got a star_count that is missing, zero or negative, or over 1000000: pass the price in Telegram Stars within the range its star_count documents.

```python
class InvalidMediaPriceSpecified(BadRequest)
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
