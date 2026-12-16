# Errors (5)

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

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse reactiontype: invalid reaction type specified”, the text of `CantParseReactionType` around “Bad Request: invalid reaction type specified”, or that text alone (the error catalogue).

What to do: A ReactionType in reaction of set_message_reaction is not one a bot can set: the Bot API server takes only ReactionTypeEmoji and ReactionTypeCustomEmoji (so a ReactionTypePaid is refused), and tdlib refuses an empty emoji. Use ReactionTypeEmoji with one of the emoji the Bot API lists, or ReactionTypeCustomEmoji with the custom_emoji_id of an existing custom emoji. In a suggested reaction area of post_story or edit_story the same refusal comes inside "Can't parse InputStoryArea: …" and raises CantParseInputStoryArea, the outermost wrapper.

```python
class InvalidReactionTypeSpecified(CantParseReactionType)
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

## `InvalidSectionHeadingSizeSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid section heading size specified”: Telegram sends “Bad Request: invalid section heading size specified” (the error catalogue).

What to do: size of an InputRichBlockSectionHeading of a rich message is outside 1-6: pass 1 (the largest) to 6 (the smallest).

```python
class InvalidSectionHeadingSizeSpecified(BadRequest)
```

## `InvalidSendDateSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid send date specified”: Telegram sends “Bad Request: invalid send date specified” (the error catalogue).

What to do: The date of a delayed send is not a valid Unix time: pass whole seconds since the epoch; ordinary messages of a bot cannot be delayed, only a suggested post's send_date can be set.

```python
class InvalidSendDateSpecified(BadRequest)
```

## `InvalidShareDenominatorSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid share denominator specified”: Telegram sends “Bad Request: invalid share denominator specified” (the error catalogue).

What to do: inline_feedback_share_denominator of set_my_settings must be 1, 10, 100 or 1000 (the bot receives one chosen inline result out of that many), or 0 to stop receiving chosen inline results.

```python
class InvalidShareDenominatorSpecified(BadRequest)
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

## `InvalidStoryActivePeriodSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid story active period specified”: Telegram sends “Bad Request: invalid story active period specified” (the error catalogue).

What to do: post_story or repost_story got an active_period other than 21600, 43200, 86400 or 172800 seconds (6, 12, 24 or 48 hours): pass one of these.

```python
class InvalidStoryActivePeriodSpecified(BadRequest)
```

## `InvalidStoryAlbumIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid story album identifier specified”: Telegram sends “Bad Request: invalid story album identifier specified” (the error catalogue).

What to do: tdlib got a story album identifier that is not valid; the Bot API server adds the stories it posts to no album, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class InvalidStoryAlbumIdentifierSpecified(BadRequest)
```

## `InvalidStoryIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid story identifier specified”: Telegram sends “Bad Request: invalid story identifier specified” (the error catalogue).

What to do: delete_story got a story_id of 0 or less, or none (the Bot API server reads a negative one as 0): pass the id of a Story the bot posted for the business account, as post_story or repost_story returned it.

```python
class InvalidStoryIdentifierSpecified(BadRequest)
```

## `InvalidStoryToRepostSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid story to repost specified”: Telegram sends “Bad Request: invalid story to repost specified” (the error catalogue).

What to do: repost_story's story can't be reposted as given: from_chat_id is not the chat of a user (the source business account) the bot can reach, or from_story_id is 0 or less. telegram-bot-api, the open-source Bot API server, reads that id from a parameter named story_id instead of the documented from_story_id; tgforge sends it under both names, so this error means a wrong from_chat_id or from_story_id: pass the source account's chat id and the id of a story the bot posted or reposted there, as post_story or repost_story returned it.

```python
class InvalidStoryToRepostSpecified(BadRequest)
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

## `InvalidTableCellColspanSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid table cell colspan specified”: Telegram sends “Bad Request: invalid table cell colspan specified” (the error catalogue).

What to do: colspan of a RichBlockTableCell of an InputRichBlockTable is negative: pass the number of columns the cell spans, or leave it out for one.

```python
class InvalidTableCellColspanSpecified(BadRequest)
```

## `InvalidTableCellRowspanSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid table cell rowspan specified”: Telegram sends “Bad Request: invalid table cell rowspan specified” (the error catalogue).

What to do: rowspan of a RichBlockTableCell of an InputRichBlockTable is negative: pass the number of rows the cell spans, or leave it out for one.

```python
class InvalidTableCellRowspanSpecified(BadRequest)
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

## `InvalidUserIdSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse botcommandscope: invalid user_id specified”, the text of `CantParseBotCommandScope` around “Bad Request: invalid user_id specified”, or that text alone (the error catalogue).

What to do: The user_id of a BotCommandScopeChatMember (scope of set_my_commands, get_my_commands or delete_my_commands) is 0 or negative: pass the positive id of the user, such as message.from_user.id.

```python
class InvalidUserIdSpecified(CantParseBotCommandScope)
```

## `InvalidUserIdentifier`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid user identifier”: Telegram sends “Bad Request: invalid user identifier” (the error catalogue).

What to do: tdlib got a user id that is not a valid one: pass a user's id (a positive int, the id of a User from an update), never a chat's negative id or a number made by hand.

```python
class InvalidUserIdentifier(BadRequest)
```
