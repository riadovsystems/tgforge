# Errors (6)

## `InlineKeyboardButtonLogin`

Error (tgforge.errors). `error_code` 400 with a description containing “inline keyboard button login”: Telegram sends “Bad Request: inline keyboard button login …” (the error catalogue).

What to do: The login_url.url of an inline keyboard button or a RichMessageButton is not a valid HTTPS URL (the rest of the text says why): give an https:// URL with a full host name; tg:// and http:// links are refused (http:// only works on the test server).

```python
class InlineKeyboardButtonLogin(BadRequest)
```

## `InlineKeyboardButtonLoginUrlMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “inline keyboard button login url must be encoded in utf-8”: Telegram sends “Bad Request: inline keyboard button login URL must be encoded in UTF-8” (the error catalogue).

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so login_url.url of an inline keyboard button or a RichMessageButton arrived as JSON text written outside tgforge: reply_markup, or another parameter that holds the button (results of answer_inline_query, or the rich_message holding a RichMessageButton), passed as a str, e.g. made with json.dumps, whose login_url.url holds a \uD800-\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineKeyboardMarkup objects, or a login_url.url of plain text.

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

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the query of a switch_inline_query, switch_inline_query_current_chat or switch_inline_query_chosen_chat button arrived as JSON text written outside tgforge: reply_markup, or another parameter that holds the button (results of answer_inline_query), passed as a str, e.g. made with json.dumps, whose query holds a \uD800-\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineKeyboardMarkup objects, or a query of plain text.

```python
class InlineKeyboardButtonSwitchInlineQueryMustBeEncoded(BadRequest)
```

## `InlineKeyboardButtonTextMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “inline keyboard button text must be encoded in utf-8”: Telegram sends “Bad Request: inline keyboard button text must be encoded in UTF-8” (the error catalogue).

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the text of an inline keyboard button arrived as JSON text written outside tgforge: reply_markup, or another parameter that holds the button (results of answer_inline_query), passed as a str, e.g. made with json.dumps, whose text holds a \uD800-\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineKeyboardMarkup objects, or plain text as its text.

```python
class InlineKeyboardButtonTextMustBeEncodedInUtf8(BadRequest)
```

## `InlineKeyboardButtonTextMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “inline keyboard button text must be non-empty”: Telegram sends “Bad Request: inline keyboard button text must be non-empty” (the error catalogue).

What to do: The text of an inline keyboard button is empty once tdlib removed the characters it drops from strings (carriage returns and a few invisible Unicode characters), or empty with an icon_custom_emoji_id set (a button with an empty text and no icon is left out without an error): give the button a visible text.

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

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so web_app.url of an inline keyboard button or a RichMessageButton arrived as JSON text written outside tgforge: reply_markup, or another parameter that holds the button (results of answer_inline_query, or the rich_message holding a RichMessageButton), passed as a str, e.g. made with json.dumps, whose web_app.url holds a \uD800-\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineKeyboardMarkup objects, or a web_app.url of plain text.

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

## `InlineQueryResultsButtonMustHaveExactlyOneOptional`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inline query results button: …inlinequeryresultsbutton must have exactly one optional field”, the text of `CantParseInlineQueryResultsButton` around “Bad Request: inlineQueryResultsButton must have exactly one optional field” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: button of answer_inline_query has text but neither start_parameter nor web_app: set one of them, such as InlineQueryResultsButton(text="Log in", start_parameter="login") (with both set, the Bot API server takes start_parameter).

```python
class InlineQueryResultsButtonMustHaveExactlyOneOptional(CantParseInlineQueryResultsButton)
```

## `InputFileIdIsNotSupportedForThumbnails`

Error (tgforge.errors). `error_code` 400 with a description containing “inputfileid is not supported for thumbnails”: Telegram sends “Bad Request: inputFileId is not supported for thumbnails” (the error catalogue).

What to do: tdlib checks a thumbnail given by a local file id, but its only caller drops a thumbnail it can't use instead of failing, so the Bot API never returns it.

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

What to do: tdlib checks a thumbnail given as a file_id or URL, but its only caller drops a thumbnail it can't use instead of failing, so the Bot API never returns it (pass a thumbnail as a new upload, thumbnail=InputFile(...), for it to be used).

```python
class InputFileRemoteIsNotSupportedForThumbnails(BadRequest)
```

## `InputInvoiceMessageContentPayloadMustBeEncodedIn`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inlinequeryresult: …inputinvoicemessagecontent payload must be encoded in utf-8”, the text of `CantParseInlineQueryResult` around “Bad Request: inputInvoiceMessageContent payload must be encoded in UTF-8” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the payload of an InputInvoiceMessageContent arrived as JSON text written outside tgforge: results of answer_inline_query (or result of save_prepared_inline_message, answer_web_app_query or answer_guest_query, where the text comes alone) passed as a str, e.g. made with json.dumps, whose payload holds a \uD800-\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult objects, or a payload of plain text.

```python
class InputInvoiceMessageContentPayloadMustBeEncodedIn(CantParseInlineQueryResult)
```

## `InputMessageContentIsNotSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inlinequeryresult: …input message content is not specified”, the text of `CantParseInlineQueryResult` around “Bad Request: input message content is not specified” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: The input_message_content of an InlineQueryResultArticle holds no content the Bot API server knows, such as an InputTextMessageContent with an empty message_text: an article needs its content. Pass an InputMessageContent with its required fields, a non-empty message_text for text. It comes alone from save_prepared_inline_message, answer_web_app_query or answer_guest_query, and inside "Can't parse InlineQueryResult: …" from answer_inline_query: this class both ways.

```python
class InputMessageContentIsNotSpecified(CantParseInlineQueryResult)
```

## `InputMessageContentMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “input message content must be non-empty”: Telegram sends “Bad Request: input message content must be non-empty” (the error catalogue).

What to do: tdlib got no content where it needs one (an edit, an item of an album or the media of a rich message); the Bot API server builds that content itself, or answers with its own error for a missing parameter, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class InputMessageContentMustBeNonEmpty(BadRequest)
```

## `InputMessageContentTypeMustBeInputMessageTextOr`

Error (tgforge.errors). `error_code` 400 with a description containing “input message content type must be inputmessagetext or inputmessagerichmessage”: Telegram sends “Bad Request: input message content type must be InputMessageText or inputMessageRichMessage” or “Bad Request: input message content type must be inputMessageText or inputMessageRichMessage” (the error catalogue).

What to do: tdlib got content other than text or a rich message for an edit of a message's text; the Bot API server builds that content itself from edit_message_text, so a bot sees this only from a modified Bot API server; ask its operator.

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

What to do: tdlib checks a thumbnail given with no file, but its only caller drops a thumbnail it can't use instead of failing, so the Bot API never returns it.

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

## `InvalidBackgroundColorSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inputstoryarea: …invalid background color specified”, the text of `CantParseInputStoryArea` around “Bad Request: invalid background color specified” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: The background_color of a StoryAreaTypeWeather (areas of post_story or edit_story) is negative or above 0xFFFFFFFF: pass the ARGB color as an int in 0-0xFFFFFFFF, such as 0xFF2196F3.

```python
class InvalidBackgroundColorSpecified(CantParseInputStoryArea)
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

## `InvalidChatIdSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid chat_id specified”: Telegram sends “Bad Request: invalid chat_id specified” (the error catalogue).

What to do: chat_id of get_chat_menu_button or set_chat_menu_button is 0, negative or no integer: these methods take a private chat only, given by the user's id (a positive int, such as message.from_user.id), never a group's or a channel's id or a @username. Leave chat_id out for the bot's default menu button.

```python
class InvalidChatIdSpecified(BadRequest)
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

## `InvalidCorrectOptionIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid correct option identifier specified”: Telegram sends “Bad Request: invalid correct option identifier specified” (the error catalogue).

What to do: An item of correct_option_ids of send_poll (a quiz) is a JSON number that is no 32-bit integer: a float such as 1.0 or 0.5, or a number out of range. Pass the 0-based int positions of the correct options, such as [0].

```python
class InvalidCorrectOptionIdentifierSpecified(BadRequest)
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

## `InvalidDateTimeFormatSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid date-time format specified”: Telegram sends “Bad Request: invalid date-time format specified” (the error catalogue).

What to do: The date_time_format of a RichTextDateTime in quote_rich_texts of the reply_parameters is neither "r" nor "R" (a relative time) and holds a character other than t, T, d, D, w and W: pass "r", "R" or such letters, as the Bot API docs' date-time entity formatting describes. The same date_time_format of a date_time MessageEntity, or of a RichTextDateTime in a block of an InputRichMessage, comes inside "Can't parse MessageEntity: …" or another object's "Can't parse …: …" text, which raises that object's class.

```python
class InvalidDateTimeFormatSpecified(BadRequest)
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

## `InvalidHorizontalAlignmentSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inputrichblock: …invalid horizontal alignment specified”, the text of `CantParseInputRichBlock` around “Bad Request: invalid horizontal alignment specified” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: The align of a RichBlockTableCell, or of an InputRichBlockButtons, in a block of an InputRichMessage is none of "left", "center" and "right" (the Bot API server compares them case-sensitively): pass one of them. A table cell's text comes after "Can't parse InputRichBlock: Can't parse PageBlockTableCell: ", this class too; in a result of answer_inline_query it raises CantParseInlineQueryResult.

```python
class InvalidHorizontalAlignmentSpecified(CantParseInputRichBlock)
```

## `InvalidIconColorSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid icon color specified”: Telegram sends “Bad Request: invalid icon color specified” (the error catalogue).

What to do: create_forum_topic got an icon_color that is negative or above 16777215 (0xFFFFFF), not an RGB colour: pass one of 7322096 (0x6FB9F0), 16766590 (0xFFD67E), 13338331 (0xCB86DB), 9367192 (0x8EEE98), 16749490 (0xFF93B2) or 16478047 (0xFB6F5F), or leave it out.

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

What to do: The live location's latitude or longitude is out of range: give latitude within -90..90 and longitude within -180..180 (in send_location, InputLocationMessageContent or InlineQueryResultLocation with a live_period, or edit_message_live_location).

```python
class InvalidLiveLocationSpecified(BadRequest)
```

## `InvalidLocalPrefixSize`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid local prefix size”: Telegram sends “Bad Request: invalid local prefix size” (the error catalogue).

What to do: Only tdlib's setFileGenerationProgress gives this (a generated part's size below 0), which the Bot API server never calls, so a bot sees this only from a modified Bot API server; ask its operator.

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

What to do: An InputRichBlockMap of a rich message has a zoom outside 0-24, a negative width or height, a width or height above 10000, a width and height above 10000 together, or one of them more than 20 times the other (a width with no height, or a height with no width, counts as such): pass values within those rules, or leave width and height out.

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

What to do: tdlib got a media timestamp entity (a link to a moment of the replied video or audio) with a negative time; the Bot API server builds no such entity from entities, and tdlib's parse modes never make a negative one, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class InvalidMediaTimestampSpecified(BadRequest)
```

## `InvalidMessageContentSelfDestructTimeSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid message content self-destruct time specified”: Telegram sends “Bad Request: invalid message content self-destruct time specified” (the error catalogue).

What to do: tdlib got a self-destruct time outside 1-60 seconds for a message's media; the Bot API server sets no self-destruct timer on what a bot sends, so a bot sees this only from a modified Bot API server; ask its operator.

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

What to do: tdlib got an album item of a kind an album can't hold; the Bot API server refuses such items of send_media_group itself first (only InputMediaAudio, InputMediaDocument, InputMediaLivePhoto, InputMediaPhoto and InputMediaVideo pass), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class InvalidMessageContentType(BadRequest)
```

## `InvalidMessageIdentifier`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid message identifier”: Telegram sends “Bad Request: invalid message identifier” (the error catalogue).

What to do: tdlib got a message identifier no message can have; the Bot API server turns message_id into tdlib's identifier itself and refuses one it can't, so a bot sees this only from a modified Bot API server; ask its operator.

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

What to do: tdlib got a repeat period for a scheduled message; the Bot API server sends every message without a schedule, so a bot sees this only from a modified Bot API server; ask its operator. To repeat a message, send it from a periodic job of your own.

```python
class InvalidMessageRepeatPeriodSpecified(BadRequest)
```

## `InvalidMessageSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid message specified”: Telegram sends “Bad Request: invalid message specified” (the error catalogue).

What to do: tdlib refused the message of a request only user accounts make (opening a rich message in full, clicking or reporting a sponsored message); tdlib refuses them to a bot first, so no Bot API method is known to cause it.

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

What to do: SuggestedPostParameters.send_date is negative: give a Unix timestamp in seconds (the Bot API documents 300 seconds to 30 days ahead), or leave it out so that the approver picks the time.

```python
class InvalidPostSendDateSpecified(BadRequest)
```

## `InvalidPriceForPaidMessageSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid price for paid message specified”: Telegram sends “Bad Request: invalid price for paid message specified” (the error catalogue).

What to do: tdlib got a Stars price outside 0-1000000 for sending a message; the Bot API server passes such a price only for user accounts or when resending messages, never for a bot's send, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class InvalidPriceForPaidMessageSpecified(BadRequest)
```

## `InvalidPriceForPaidMessagesSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid price for paid messages specified”: Telegram sends “Bad Request: invalid price for paid messages specified” (the error catalogue).

What to do: tdlib got a Stars price for several messages sent at once that does not fit their count; the Bot API server passes such a price only for user accounts or when resending messages, never for a bot's send, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class InvalidPriceForPaidMessagesSpecified(BadRequest)
```

## `InvalidProfilePhotoIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid profile photo identifier specified”: Telegram sends “Bad Request: invalid profile photo identifier specified” (the error catalogue).

What to do: tdlib got a previous profile photo as a chat's new photo and could not use that photo's file; set_chat_photo takes only a new upload (a file_id or URL gets "Photo must be uploaded as an InputFile" first), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class InvalidProfilePhotoIdentifierSpecified(BadRequest)
```
