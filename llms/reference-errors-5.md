# Errors (5)

## `ExpectedArrayOfInputSticker`

Error (tgforge.errors). `error_code` 400 with a description containing “expected an array of inputsticker”: Telegram sends “Bad Request: expected an Array of InputSticker” (the error catalogue).

What to do: stickers of create_new_sticker_set is JSON but no list (an object, a number, a JSON string or a boolean). tgforge sends a list as a JSON array but a str as it is, so a single InputSticker instead of a list, a str holding other JSON or a value of another type (bot.call()) was passed: pass a list of 1-50 InputSticker objects, even for one, such as [sticker].

```python
class ExpectedArrayOfInputSticker(BadRequest)
```

## `ExpectedArrayOfInputStoryArea`

Error (tgforge.errors). `error_code` 400 with a description containing “expected an array of inputstoryarea”: Telegram sends “Bad Request: expected an Array of InputStoryArea” (the error catalogue).

What to do: areas of post_story or edit_story is JSON but no list (an object, a number, a JSON string or a boolean). tgforge sends a list as a JSON array but a str as it is, so a single StoryArea instead of a list, a str holding other JSON or a value of another type (bot.call()) was passed: pass a list of StoryArea objects, even for one, such as [area].

```python
class ExpectedArrayOfInputStoryArea(BadRequest)
```

## `ExpectedArrayOfKeyboardButton`

Error (tgforge.errors). `error_code` 400 with a description containing “expected an array of keyboardbutton”: Telegram sends “Bad Request: expected an Array of KeyboardButton” (the error catalogue).

What to do: A row of the keyboard of a ReplyKeyboardMarkup (reply_markup) is no list: a button (a KeyboardButton or a str) put directly in keyboard instead of in a row, such as keyboard=["Yes", "No"], or other JSON. keyboard is a list of rows, each a list of buttons: ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="Yes"), KeyboardButton(text="No")]]). tgforge sends the value as it is given, so only a value of another shape than its annotation (flagged by a type checker) or bot.call() gets this. Inside "Can't parse InlineQueryResult: …" the text raises CantParseInlineQueryResult.

```python
class ExpectedArrayOfKeyboardButton(BadRequest)
```

## `ExpectedArrayOfLabeledPrice`

Error (tgforge.errors). `error_code` 400 with a description containing “expected an array of labeledprice”: Telegram sends “Bad Request: expected an Array of LabeledPrice” (the error catalogue).

What to do: prices of send_invoice or create_invoice_link is JSON but no list (an object, a number, a JSON string or a boolean). tgforge sends a list as a JSON array but a str as it is, so a single LabeledPrice instead of a list, a str holding other JSON or a value of another type (bot.call()) was passed: pass a list, such as [LabeledPrice(label="Total", amount=500)]. prices of a ShippingOption or an InputInvoiceMessageContent that is no list gets "Field "prices" must be of type Array" instead.

```python
class ExpectedArrayOfLabeledPrice(BadRequest)
```

## `ExpectedArrayOfMessageIdentifiers`

Error (tgforge.errors). `error_code` 400 with a description containing “expected an array of message identifiers”: Telegram sends “Bad Request: expected an Array of message identifiers” (the error catalogue).

What to do: message_ids of forward_messages, copy_messages, delete_messages or delete_business_messages is JSON but no list: a single id (an int, or a str of digits, sent as it is so it parses as a number) instead of a list, or other JSON. tgforge sends a list of int as a JSON array: pass a list of ids, even for one, such as [message.message_id], or use forward_message, copy_message or delete_message for one message.

```python
class ExpectedArrayOfMessageIdentifiers(BadRequest)
```

## `ExpectedArrayOfPageBlockTableCell`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inputrichblock: …expected an array of pageblocktablecell”, the text of `CantParseInputRichBlock` around “Bad Request: expected an Array of PageBlockTableCell” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: A row of cells of an InputRichBlockTable is no list: a cell put directly in cells (a flat list of cells) instead of in a row, or other JSON. cells is a list of rows, each a list of RichBlockTableCell: [[a, b], [c, d]] is two rows of two cells. tgforge sends the value as it is given, so only a value of another shape than its annotation (flagged by a type checker) or bot.call() gets this. The Bot API server reads tables only inside a block of an InputRichMessage, so the text comes after "Can't parse InputRichBlock: "; in a result of answer_inline_query it raises CantParseInlineQueryResult.

```python
class ExpectedArrayOfPageBlockTableCell(CantParseInputRichBlock)
```

## `ExpectedArrayOfPassportElementError`

Error (tgforge.errors). `error_code` 400 with a description containing “expected an array of passportelementerror”: Telegram sends “Bad Request: expected an Array of PassportElementError” (the error catalogue).

What to do: errors of set_passport_data_errors is JSON but no list (an object, a number, a JSON string or a boolean). tgforge sends a list as a JSON array but a str as it is, so a single PassportElementError instead of a list, a str holding other JSON or a value of another type (bot.call()) was passed: pass a list of PassportElementError objects, even for one, such as [error].

```python
class ExpectedArrayOfPassportElementError(BadRequest)
```

## `ExpectedArrayOfReactionType`

Error (tgforge.errors). `error_code` 400 with a description containing “expected an array of reactiontype”: Telegram sends “Bad Request: expected an Array of ReactionType” (the error catalogue).

What to do: reaction of set_message_reaction is JSON but no list: a single ReactionType instead of a list, such as reaction=ReactionTypeEmoji(emoji="👍"), or a str holding other JSON (a str is sent as it is). tgforge sends a list as a JSON array: pass a list, such as reaction=[ReactionTypeEmoji(emoji="👍")].

```python
class ExpectedArrayOfReactionType(BadRequest)
```

## `ExpectedArrayOfRichMessageButton`

Error (tgforge.errors). `error_code` 400 with a description containing “expected an array of richmessagebutton”: Telegram sends “Bad Request: expected an Array of RichMessageButton” (the error catalogue).

What to do: The Bot API server reads the buttons of an InputRichBlockButtons only when they are a JSON array and answers any other buttons with "Field "buttons" must be of type Array" first (inside "Can't parse InputRichBlock: …", which raises CantParseInputRichBlock), so the Bot API never returns it.

```python
class ExpectedArrayOfRichMessageButton(BadRequest)
```

## `ExpectedArrayOfShippingOption`

Error (tgforge.errors). `error_code` 400 with a description containing “expected an array of shippingoption”: Telegram sends “Bad Request: expected an Array of ShippingOption” (the error catalogue).

What to do: shipping_options of answer_shipping_query is JSON but no list (an object, a number, a JSON string or a boolean). tgforge sends a list as a JSON array but a str as it is, so a single ShippingOption instead of a list, a str holding other JSON or a value of another type (bot.call()) was passed: pass a list of ShippingOption objects, even for one, such as [option].

```python
class ExpectedArrayOfShippingOption(BadRequest)
```

## `ExpectedArrayOfString`

Error (tgforge.errors). `error_code` 400 with a description containing “expected an array of string”: Telegram sends “Bad Request: expected an Array of String” or “Bad Request: expected an Array of string” (the error catalogue).

What to do: country_codes of send_poll is JSON but no list of str: a list holding an item that is not a str (an int, for example), or JSON other than a list. tgforge sends a list[str] as a JSON array of strings, so only items of another type than the annotation or bot.call() get this: pass two-letter country codes as str, such as ["US", "GB"]. emoji_list of set_sticker_emoji_list that is no list gets "expected an Array of string" inside "Can't parse emoji list: …", which raises CantParseEmojiList.

```python
class ExpectedArrayOfString(BadRequest)
```

## `ExpectedArrayOfSuggestedTipAmount`

Error (tgforge.errors). `error_code` 400 with a description containing “expected an array of suggested tip amount”: Telegram sends “Bad Request: expected an Array of suggested tip amount” (the error catalogue).

What to do: suggested_tip_amounts of send_invoice, create_invoice_link or an InputInvoiceMessageContent is JSON but no list: a single amount (an int, or a str of digits, sent as it is so it parses as a number) instead of a list, or other JSON. tgforge sends a list of int as a JSON array: pass a list of up to 4 positive int amounts in the smallest units of the currency, even for one, such as [100]. In a result of answer_inline_query the text raises CantParseInlineQueryResult.

```python
class ExpectedArrayOfSuggestedTipAmount(BadRequest)
```

## `ExpectedArrayOfUserIdentifiers`

Error (tgforge.errors). `error_code` 400 with a description containing “expected an array of user identifiers”: Telegram sends “Bad Request: expected an Array of user identifiers” (the error catalogue).

What to do: added_user_ids of set_managed_bot_access_settings is JSON but no list: a single id (an int, or a str of digits, sent as it is so it parses as a number) instead of a list, or other JSON. tgforge sends a list of int as a JSON array: pass a list of up to 10 user ids, even for one, such as [user.id].

```python
class ExpectedArrayOfUserIdentifiers(BadRequest)
```

## `ExpectedInputPollOptionToBeObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inputpolloption: …expected inputpolloption to be an object”, the text of `CantParseInputPollOption` around “Bad Request: expected InputPollOption to be an Object” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: An item of options of send_poll is neither a str nor a JSON object (a number, None or a list): pass InputPollOption objects, such as InputPollOption(text="Yes").

```python
class ExpectedInputPollOptionToBeObject(CantParseInputPollOption)
```

## `ExpectedObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse botcommand: …expected an object”, the text of `CantParseBotCommand` around “Bad Request: expected an Object” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: An item of commands of set_my_commands is no JSON object (a str such as "/start", a number or a list): pass BotCommand objects, such as BotCommand(command="start", description="Start the bot"). The other parsers send the same text for an item that is no object inside their own text, which raises their class: an entity (CantParseMessageEntity), an item of errors (CantParsePassportElementError), reaction (CantParseReactionType), areas (CantParseInputStoryArea), media (CantParseInputMedia, CantParseInputPaidMedia, CantParseInputRichMessageMedia, FailedToParseInputPollMedia, FailedToParsePollOptionMedia) or a checklist (CantParseInputChecklist), or the outermost wrapper around them.

```python
class ExpectedObject(CantParseBotCommand)
```

## `ExpectedUnicodeEmoji`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse emoji list: …expected a unicode emoji”, the text of `CantParseEmojiList` around “Bad Request: expected a Unicode emoji” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: An item of emoji_list of set_sticker_emoji_list is not one Unicode emoji (a word, an emoticon such as ":)", or two emoji in one str): pass each emoji as an item of its own, such as ["👍", "🔥"]. The emoji_list of an InputSticker gets the same text inside "Can't parse sticker: …" or "Can't parse InputSticker: …", which raise CantParseSticker and CantParseInputSticker.

```python
class ExpectedUnicodeEmoji(CantParseEmojiList)
```

## `ExtendedMediaCantBeAddedToInvoice`

Error (tgforge.errors). `error_code` 400 with a description containing “extended media can't be added to the invoice”: Telegram sends “Bad Request: extended media can't be added to the invoice” (the error catalogue).

What to do: create_invoice_link got paid media (the undocumented paid_media or extended_media parameter, reachable only with bot.call()), and an invoice link belongs to no chat, so it can't carry paid media: leave that parameter out; to sell media, use send_paid_media.

```python
class ExtendedMediaCantBeAddedToInvoice(BadRequest)
```

## `ExtendedMediaInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “extended_media_invalid”: Telegram sends “Bad Request: EXTENDED_MEDIA_INVALID” (the error catalogue).

What to do: Telegram's servers refused a paid media item as unusable: give send_paid_media only InputPaidMediaPhoto, InputPaidMediaLivePhoto and InputPaidMediaVideo items whose media is a photo or a video of that kind.

```python
class ExtendedMediaInvalid(BadRequest)
```

## `FailedToEditStory`

Error (tgforge.errors). `error_code` 400 with a description containing “failed to edit story”: Telegram sends “Bad Request: failed to edit story” (the error catalogue).

What to do: Telegram's answer to edit_story held no story, or another story than the one edited, which tdlib doesn't expect, so it reports the edit as failed although it may have been made; nothing in the request is known to cause it.

```python
class FailedToEditStory(BadRequest)
```

## `FailedToFindAnimation`

Error (tgforge.errors). `error_code` 400 with a description containing “failed to find the animation”: Telegram sends “Bad Request: failed to find the animation” (the error catalogue).

What to do: Only saving or removing a saved animation (GIF) of a user account gives this, when tdlib could not refresh its file; tdlib refuses those requests to bots first, so no Bot API method is known to cause it.

```python
class FailedToFindAnimation(BadRequest)
```

## `FailedToFindSticker`

Error (tgforge.errors). `error_code` 400 with a description containing “failed to find the sticker”: Telegram sends “Bad Request: failed to find the sticker” (the error catalogue).

What to do: Only saving a recent sticker of a user account gives this, when tdlib could not refresh the sticker's file; tdlib never does that for a bot account, so the Bot API never returns it.

```python
class FailedToFindSticker(BadRequest)
```

## `FailedToGetUrlContent`

Error (tgforge.errors). `error_code` 400 with a description containing “failed to get http url content”.

What to do: Telegram could not download the URL passed as a file: make it publicly reachable over HTTP(S), or upload the file itself with InputFile.

```python
class FailedToGetUrlContent(BadRequest)
```

## `FailedToParseInputPollMedia`

Error (tgforge.errors). `error_code` 400 with a description containing “failed to parse inputpollmedia: ”: Telegram sends “Bad Request: failed to parse InputPollMedia: …” (the error catalogue).

What to do: media or explanation_media of send_poll is JSON but no valid InputPollMedia; the text after the colon says what is wrong ("media not found": media is empty or names an attach:// part missing from the request). Pass one of the InputPollMedia types with its media set; a link or a sticker is media of an InputPollOption only.

```python
class FailedToParseInputPollMedia(BadRequest)
```

## `FailedToParsePollOptionMedia`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inputpolloption: …failed to parse poll option media”, the text of `CantParseInputPollOption` around “Bad Request: failed to parse poll option media: …” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: The media of an InputPollOption in options of send_poll is no valid InputPollOptionMedia; the text after the colon says why ("media not found": media is empty or an attach:// name whose file is not in the request). Pass one of the InputPollOptionMedia types with its media set; an audio or a document is media of the poll itself (media of send_poll), not of an option.

```python
class FailedToParsePollOptionMedia(CantParseInputPollOption)
```

## `FailedToRepostStory`

Error (tgforge.errors). `error_code` 400 with a description containing “failed to repost story”: Telegram sends “Bad Request: failed to repost story” (the error catalogue).

What to do: Telegram's answer to repost_story held no story, which tdlib doesn't expect, so it reports the repost as failed although it may have been made; nothing in the request is known to cause it, so check before reposting again.

```python
class FailedToRepostStory(BadRequest)
```

## `FailedToReuploadFile`

Error (tgforge.errors). `error_code` 400 with a description containing “failed to reupload file”: Telegram sends “Bad Request: failed to reupload file” (the error catalogue).

What to do: Telegram asked for a file of the request to be uploaded again, and tdlib had re-uploaded it shortly before, so it gave up: send the request again after a while; if it repeats, upload the file anew with InputFile.

```python
class FailedToReuploadFile(BadRequest)
```

## `FailedToReuploadTheFile`

Error (tgforge.errors). `error_code` 400 with a description containing “failed to reupload the file”: Telegram sends “Bad Request: failed to reupload the file” (the error catalogue).

What to do: Telegram asked for the new chat or profile photo to be uploaded again, and the second upload gave no new file: call the method again with the photo as InputFile.

```python
class FailedToReuploadTheFile(BadRequest)
```

## `FailedToUploadFile`

Error (tgforge.errors). `error_code` 400 with a description containing “failed to upload file”: Telegram sends “Bad Request: failed to upload file” (the error catalogue).

What to do: The Bot API server could not finish uploading a file of the request to Telegram: send the request again, and if the same file fails every time, check it opens locally and is not empty, or send it in another format.

```python
class FailedToUploadFile(BadRequest)
```

## `FailedToUploadMessageContent`

Error (tgforge.errors). `error_code` 400 with a description containing “failed to upload message content”: Telegram sends “Bad Request: failed to upload message content” (the error catalogue).

What to do: A file of the message's content could not be uploaded to Telegram, so the message was not sent: send it again, and if it keeps failing, upload the files one by one to find the broken one.

```python
class FailedToUploadMessageContent(BadRequest)
```

## `FailedToUploadThumbnailWithoutLocalLocation`

Error (tgforge.errors). `error_code` 400 with a description containing “failed to upload thumbnail without local location”: Telegram sends “Bad Request: failed to upload thumbnail without local location” (the error catalogue).

What to do: tdlib had to upload a thumbnail it holds only on Telegram's servers, not as a file of its own, which it can't do: send the media again with its thumbnail as a new upload (thumbnail=InputFile(...)), or without one.

```python
class FailedToUploadThumbnailWithoutLocalLocation(BadRequest)
```

## `FieldFirstNameMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “field "first_name" must be non-empty”: Telegram sends “Bad Request: field "first_name" must be non-empty” (the error catalogue).

What to do: An InlineQueryResultContact has an empty first_name, or only spaces: give the contact's first name.

```python
class FieldFirstNameMustBeNonEmpty(BadRequest)
```

## `FieldKeywordsMustBeArray`

Error (tgforge.errors). `error_code` 400 with a description containing “field "keywords" must be an array”: Telegram sends “Bad Request: field "keywords" must be an Array” (the error catalogue).

What to do: keywords of set_sticker_keywords is JSON but no list (a number, a JSON string or an object). tgforge sends a list of str as a JSON array but a str as it is, so a str holding other JSON (a str of digits, for example) or a value of another type was passed: pass a list of str, such as ["cat"], or leave keywords out to remove them.

```python
class FieldKeywordsMustBeArray(BadRequest)
```

## `FieldPhoneNumberMustContainValidPhoneNumber`

Error (tgforge.errors). `error_code` 400 with a description containing “field "phone_number" must contain a valid phone number”: Telegram sends “Bad Request: field "phone_number" must contain a valid phone number” (the error catalogue).

What to do: An InlineQueryResultContact has an empty phone_number, or only spaces: give the contact's phone number.

```python
class FieldPhoneNumberMustContainValidPhoneNumber(BadRequest)
```

## `FieldQuoteRichTextsMustBeArray`

Error (tgforge.errors). `error_code` 400 with a description containing “field "quote_rich_texts" must be an array”: Telegram sends “Bad Request: field "quote_rich_texts" must be an Array” (the error catalogue).

What to do: quote_rich_texts of the reply_parameters is not a list (a single str or RichText given alone, for example): pass a list with one RichText for each quoted text, such as ["quoted words"]. A ReplyParameters takes a list there, so only a value of another type, a hand-built dict or bot.call() sends anything else.

```python
class FieldQuoteRichTextsMustBeArray(BadRequest)
```

## `FieldQuoteRichTextsMustNotContainNull`

Error (tgforge.errors). `error_code` 400 with a description containing “field "quote_rich_texts" must not contain null”: Telegram sends “Bad Request: field "quote_rich_texts" must not contain null” (the error catalogue).

What to do: An item of quote_rich_texts of the reply_parameters is None (JSON null): give every quoted text as a str or a RichText object, never None.

```python
class FieldQuoteRichTextsMustNotContainNull(BadRequest)
```

## `FieldReceiverUserIdOrCallbackQueryIdMustBe`

Error (tgforge.errors). `error_code` 400 with a description containing “field "receiver_user_id" or "callback_query_id" must be specified”: Telegram sends “Bad Request: field "receiver_user_id" or "callback_query_id" must be specified” (the error catalogue).

What to do: ephemeral_message_parameters of a send method has another field set, such as EphemeralMessageParameters(replace_callback_query_message=True), but neither receiver_user_id nor callback_query_id (or both are 0): give receiver_user_id (the user who will receive the message) or callback_query_id (an ephemeral reply to that callback query). An EphemeralMessageParameters with no field set sends an ordinary message instead.

```python
class FieldReceiverUserIdOrCallbackQueryIdMustBe(BadRequest)
```

## `FileDownloadHasFailedOrWasCanceled`

Error (tgforge.errors). `error_code` 400 with a description containing “file download has failed or was canceled”: Telegram sends “Bad Request: file download has failed or was canceled” (the error catalogue).

What to do: tdlib's synchronous file download stopped unfinished; the Bot API server downloads for get_file asynchronously and reports its own failed download as WrongFileIdOrFileIsTemporarilyUnavailable, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class FileDownloadHasFailedOrWasCanceled(BadRequest)
```

## `FileIdInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “file_id_invalid”: Telegram sends “Bad Request: FILE_ID_INVALID” (the error catalogue).

What to do: Telegram's servers refused the file a file_id points to: use a file_id this bot received in an update, unchanged (file_ids are per bot, and a file_unique_id can't be used to send or download a file), or upload the file with InputFile.

```python
class FileIdInvalid(BadRequest)
```

## `FileIdNotSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “file_id not specified”: Telegram sends “Bad Request: file_id not specified” (the error catalogue).

What to do: get_file was called with an empty file_id: pass the file_id of a file from an update, such as message.document.file_id or the file_id of the last PhotoSize in message.photo.

```python
class FileIdNotSpecified(BadRequest)
```

## `FileIsTooBig`

Error (tgforge.errors). `error_code` 400 with a description containing “file is too big”.

What to do: getFile serves files up to 20 MB, so the bot cannot download this one from Telegram's servers: a local Bot API server (base_url=) has no such limit.

```python
class FileIsTooBig(BadRequest)
```

## `FileMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “file must be non-empty”: Telegram sends “Bad Request: file must be non-empty” (the error catalogue).

What to do: The file to upload is 0 bytes: check the bytes you pass, and for a stream seek(0) after reading it, because an InputFile reads a stream from its current position, so a stream already read to its end uploads nothing.

```python
class FileMustBeNonEmpty(BadRequest)
```

## `FileMustBeRegularFile`

Error (tgforge.errors). `error_code` 400 with a description containing “file must be a regular file”: Telegram sends “Bad Request: file must be a regular file” (the error catalogue).

What to do: The local path the Bot API server was given (a file:// URI on a local Bot API server) is a directory or a special file, not a regular file: give the path of the file itself.

```python
class FileMustBeRegularFile(BadRequest)
```

## `FileMustHaveNonEmptyPath`

Error (tgforge.errors). `error_code` 400 with a description containing “file must have non-empty path”: Telegram sends “Bad Request: file must have non-empty path” (the error catalogue).

What to do: A local file reached the Bot API server with an empty path, e.g. a file:// URI without one given to a local Bot API server: pass the file's absolute path on the server's machine after file://, or upload it with InputFile.

```python
class FileMustHaveNonEmptyPath(BadRequest)
```

## `FileNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “file not found”: Telegram sends “Bad Request: file not found” (the error catalogue).

What to do: tdlib knows no file with the internal id it was given: send the request again, and if it repeats, take the file_id anew from an update or upload the file with InputFile.

```python
class FileNotFound(BadRequest)
```

## `FileOfSize`

Error (tgforge.errors). `error_code` 400 with a description containing “file of size”: Telegram sends “Bad Request: file of size … bytes is too big…; the maximum size is … bytes” (the error catalogue).

What to do: A file is bigger than Telegram takes for its kind (its size and the maximum, in bytes, are in the message): compress or downscale it.

```python
class FileOfSize(BadRequest)
```

## `FilePart1Missing`

Error (tgforge.errors). `error_code` 400 with a description containing “file_part_1_missing”: Telegram sends “Bad Request: FILE_PART_1_MISSING” (the error catalogue).

What to do: Telegram lost a part of the file the Bot API server uploaded in parts for this request (the parts are the server's, not the bot's): send the request again; if it repeats, the Bot API server in use is the cause.

```python
class FilePart1Missing(BadRequest)
```

## `FilePartInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “file_part_invalid”: Telegram sends “Bad Request: FILE_PART_INVALID” (the error catalogue).

What to do: Telegram refused the number of an upload part the Bot API server sent for this file (the parts are the server's, not the bot's): send the request again; if it repeats, try a smaller file or another Bot API server.

```python
class FilePartInvalid(BadRequest)
```

## `FilePartLengthInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “file_part_length_invalid”: Telegram sends “Bad Request: FILE_PART_LENGTH_INVALID” (the error catalogue).

What to do: Telegram refused the size of an upload part the Bot API server sent for this file (the parts are the server's, not the bot's): send the request again; if it repeats, try a smaller file or another Bot API server.

```python
class FilePartLengthInvalid(BadRequest)
```

## `FileSizeHasChanged`

Error (tgforge.errors). `error_code` 400 with a description containing “file size has changed”: Telegram sends “Bad Request: file size has changed” (the error catalogue).

What to do: The local file's size changed while the Bot API server was uploading it (a file:// URI on a local Bot API server): finish writing the file before you call the method, and leave it alone until the method returns.

```python
class FileSizeHasChanged(BadRequest)
```

## `FileSourceIsNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “file source is not found”: Telegram sends “Bad Request: file source is not found” (the error catalogue).

What to do: tdlib had to refresh the file reference inside a file_id (it expires) and knows no message or other source the file came from: use a file_id from a recent update, or upload the file again with InputFile.

```python
class FileSourceIsNotFound(BadRequest)
```

## `FileWasModified`

Error (tgforge.errors). `error_code` 400 with a description containing “file was modified”: Telegram sends “Bad Request: file was modified” (the error catalogue).

What to do: The local file's modification time changed while the Bot API server was uploading it (a file:// URI on a local Bot API server): write a new file to a fresh path and pass that, rather than rewriting the one being sent.

```python
class FileWasModified(BadRequest)
```

## `FirstFileIdIsInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “first file_id is invalid”: Telegram sends “Bad Request: first file_id is invalid” (the error catalogue).

What to do: tdlib was asked to join two records of one file without a valid first id, an internal error of the Bot API server's tdlib: send the request again; if it keeps failing, upload the file with InputFile rather than reusing its file_id.

```python
class FirstFileIdIsInvalid(BadRequest)
```

## `FirstNameMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “first name must be encoded in utf-8”: Telegram sends “Bad Request: first name must be encoded in UTF-8” (the error catalogue).

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the first_name of a contact arrived as JSON text written outside tgforge: results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InlineQueryResultContact or InputContactMessageContent, passed as a str, e.g. made with json.dumps, whose first_name holds a \uD800-\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult and InputContactMessageContent objects, or a first_name of plain text. For send_contact's own first_name, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class FirstNameMustBeEncodedInUtf8(BadRequest)
```

## `Forbidden`

Error (tgforge.errors). `error_code` 403: the bot may not act in this chat or towards this user.

What to do: The bot was blocked, removed or never allowed here: stop sending to this chat until that changes.

```python
class Forbidden(TelegramError)
```

## `FormSubmitDuplicate`

Error (tgforge.errors). `error_code` 400 with a description containing “form_submit_duplicate”: Telegram sends “Bad Request: FORM_SUBMIT_DUPLICATE” (the error catalogue).

What to do: Telegram's code for a payment form submitted a second time (FORM_SUBMIT_DUPLICATE): send_gift, upgrade_gift, transfer_gift and transfer_business_account_stars pay through such a form, and this payment was already submitted once, so check whether the earlier request went through before you repeat it.

```python
class FormSubmitDuplicate(BadRequest)
```

## `FrozenMethodInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “frozen_method_invalid”: Telegram sends “Bad Request: FROZEN_METHOD_INVALID” (the error catalogue).

What to do: Telegram's servers refused the method because the account making the request is frozen (FROZEN_METHOD_INVALID, sent as code 406 and answered as a 400 by the Bot API server): a bot sees this only while Telegram keeps its own account frozen, which the bot's code can't change.

```python
class FrozenMethodInvalid(BadRequest)
```

## `FrozenParticipantMissing`

Error (tgforge.errors). `error_code` 400 with a description containing “frozen_participant_missing”: Telegram sends “Bad Request: FROZEN_PARTICIPANT_MISSING” (the error catalogue).

What to do: Telegram's servers refused the chat because the account making the request is frozen and can't access it (FROZEN_PARTICIPANT_MISSING): a bot sees this only while Telegram keeps its own account frozen, which the bot's code can't change.

```python
class FrozenParticipantMissing(BadRequest)
```

## `GameScoreCantBeSet`

Error (tgforge.errors). `error_code` 400 with a description containing “game score can't be set”: Telegram sends “Bad Request: game score can't be set” (the error catalogue).

What to do: The message of set_game_score is not a game the bot may score: pass chat_id and message_id of a game message the bot sent itself with send_game (not another kind of message, nor a game sent through another bot's inline mode); in a channel the bot must also still be allowed to edit that post.

```python
class GameScoreCantBeSet(BadRequest)
```

## `GameShortNameMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “game short name must be encoded in utf-8”: Telegram sends “Bad Request: game short name must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in game_short_name of send_game: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class GameShortNameMustBeEncodedInUtf8(BadRequest)
```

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

What to do: tdlib was asked to hide the member list of a channel, whose subscribers are hidden anyway; only user accounts change these settings and tdlib refuses those requests to bots first, so no Bot API method is known to cause it.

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

## `HashIsntValidBase64EncodedString`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse passportelementerror: …hash isn't a valid base64-encoded string”, the text of `CantParsePassportElementError` around “Bad Request: hash isn't a valid base64-encoded string” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: A hash of a PassportElementError (errors of set_passport_data_errors: its element_hash, data_hash, file_hash or an item of file_hashes) is not valid base64: pass each hash as Telegram gave it, base64-encoded, such as the hash of the EncryptedPassportElement, or the data_hash or file_hash of the decrypted credentials.

```python
class HashIsntValidBase64EncodedString(CantParsePassportElementError)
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

What to do: tdlib got a photo height outside 0-10000; the Bot API server passes no height for a photo and keeps a video's height (used for its cover) within 0-10000, so a bot sees this only from a modified Bot API server; ask its operator.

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
