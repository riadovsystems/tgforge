# Errors (2)

## `CorrectQuizOptionListMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “correct quiz option list must be non-empty”: Telegram sends “Bad Request: correct quiz option list must be non-empty” (the error catalogue).

What to do: A quiz (type="quiz") was sent without correct_option_ids: give the 0-based indexes of its correct options, at least one, or send a regular poll.

```python
class CorrectQuizOptionListMustBeNonEmpty(BadRequest)
```

## `CustomEmojiAlternativeTextMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “custom emoji alternative text must be encoded in utf-8”: Telegram sends “Bad Request: custom emoji alternative text must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in RichTextCustomEmoji.alternative_text: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class CustomEmojiAlternativeTextMustBeEncodedInUtf8(BadRequest)
```

## `DataInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “data_invalid”: Telegram sends “Bad Request: DATA_INVALID” (the error catalogue).

What to do: Telegram's servers rejected data the request refers to (DATA_INVALID), on a request about a message: check that chat_id and message_id still name an existing message of that chat.

```python
class DataInvalid(BadRequest)
```

## `DiceEmojiMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “dice emoji must be encoded in utf-8”: Telegram sends “Bad Request: dice emoji must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the emoji of send_dice: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class DiceEmojiMustBeEncodedInUtf8(BadRequest)
```

## `DimensionsOfPhotoAreTooBig`

Error (tgforge.errors). `error_code` 400 with a description containing “dimensions of the photo are too big”: Telegram sends “Bad Request: dimensions of the photo are too big” (the error catalogue).

What to do: The photo's width and height together are over the limit (the Bot API documents 10000 pixels in total): downscale the image, or send it with send_document.

```python
class DimensionsOfPhotoAreTooBig(BadRequest)
```

## `DocumentMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “document must be non-empty”: Telegram sends “Bad Request: document must be non-empty” (the error catalogue).

What to do: tdlib got the document with no file in it; the Bot API server rejects a missing or empty document itself ("there is no document in the request"), also in the media of an InputMedia, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class DocumentMustBeNonEmpty(BadRequest)
```

## `DownloadLimitMustBeNonNegative`

Error (tgforge.errors). `error_code` 400 with a description containing “download limit must be non-negative”: Telegram sends “Bad Request: download limit must be non-negative” (the error catalogue).

What to do: Only tdlib's file download with a negative limit gives this; get_file makes the Bot API server download the whole file, so a bot sees it only from a modified Bot API server; ask its operator.

```python
class DownloadLimitMustBeNonNegative(BadRequest)
```

## `DownloadOffsetMustBeNonNegative`

Error (tgforge.errors). `error_code` 400 with a description containing “download offset must be non-negative”: Telegram sends “Bad Request: download offset must be non-negative” (the error catalogue).

What to do: Only tdlib's file download with a negative offset gives this; get_file makes the Bot API server download the file from its start, so a bot sees it only from a modified Bot API server; ask its operator.

```python
class DownloadOffsetMustBeNonNegative(BadRequest)
```

## `EmptyAttributeNameInTag`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: empty attribute name in the tag”, the text of `CantParseEntities` around “Bad Request: empty attribute name in the tag "…" at byte offset …”, or that text alone (the error catalogue).

What to do: An HTML tag has an attribute without a name (such as a stray "=" or quote): write attributes as name="value", e.g. <a href="https://example.com">.

```python
class EmptyAttributeNameInTag(CantParseEntities)
```

## `EntityBeginningAtUtf16Offset`

Error (tgforge.errors). `error_code` 400 with a description containing “entity beginning at utf-16 offset”: Telegram sends “Bad Request: entity beginning at UTF-16 offset … ends after the end of the text at UTF-16 offset …” or “Bad Request: entity beginning at UTF-16 offset … ends in a middle of a UTF-16 symbol at byte offset …” (the error catalogue).

What to do: An entity of entities= ends past the end of the text or inside a character: offset and length count UTF-16 code units (a character outside the BMP, as most emoji, counts 2), so measure with len(text.encode("utf-16-le")) // 2, not len(text).

```python
class EntityBeginningAtUtf16Offset(BadRequest)
```

## `EntityBeginsAfterEndOfTextAtUtf16Offset`

Error (tgforge.errors). `error_code` 400 with a description containing “entity begins after the end of the text at utf-16 offset”: Telegram sends “Bad Request: entity begins after the end of the text at UTF-16 offset …” (the error catalogue).

What to do: An entity's offset lies beyond the end of the text: entities= must describe the text sent with them, so rebuild them whenever the text is trimmed, translated or otherwise changed.

```python
class EntityBeginsAfterEndOfTextAtUtf16Offset(BadRequest)
```

## `EntityBeginsInMiddleOfUtf16SymbolAtByteOffset`

Error (tgforge.errors). `error_code` 400 with a description containing “entity begins in a middle of a utf-16 symbol at byte offset”: Telegram sends “Bad Request: entity begins in a middle of a UTF-16 symbol at byte offset …” (the error catalogue).

What to do: An entity starts between the two halves of a surrogate pair (an emoji or another character outside the BMP): convert a Python str index to UTF-16 code units before using it as offset.

```python
class EntityBeginsInMiddleOfUtf16SymbolAtByteOffset(BadRequest)
```

## `EntityBoundsInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “entity_bounds_invalid”: Telegram sends “Bad Request: ENTITY_BOUNDS_INVALID” (the error catalogue).

What to do: Telegram's servers rejected the bounds of the entities (ENTITY_BOUNDS_INVALID): an entity is empty or does not fit the text as sent; recompute offset and length in UTF-16 units after the final edit of the text.

```python
class EntityBoundsInvalid(BadRequest)
```

## `EntityMustContainTgEmojiOrTgTimeUrl`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: the entity must contain a tg://emoji or tg://time url”, the text of `CantParseEntities` around “Bad Request: the entity must contain a tg://emoji or tg://time URL”, or that text alone (the error catalogue).

What to do: An entity written as "!", [text] and then (url) must link to tg://emoji?id=... (a custom emoji) or tg://time?unix=... (a date): write any other link without the leading "!".

```python
class EntityMustContainTgEmojiOrTgTimeUrl(CantParseEntities)
```

## `ExtendedMediaCantBeAddedToInvoice`

Error (tgforge.errors). `error_code` 400 with a description containing “extended media can't be added to the invoice”: Telegram sends “Bad Request: extended media can't be added to the invoice” (the error catalogue).

What to do: tdlib got paid media for an invoice that belongs to no chat (one of create_invoice_link); the Bot API server never adds paid media to an invoice, so a bot sees this only from a modified Bot API server; ask its operator. To sell media, use send_paid_media.

```python
class ExtendedMediaCantBeAddedToInvoice(BadRequest)
```

## `ExtendedMediaInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “extended_media_invalid”: Telegram sends “Bad Request: EXTENDED_MEDIA_INVALID” (the error catalogue).

What to do: Telegram's servers refused a paid media item as unusable: give send_paid_media only InputPaidMediaPhoto, InputPaidMediaLivePhoto and InputPaidMediaVideo items whose media is a photo or a video of that kind.

```python
class ExtendedMediaInvalid(BadRequest)
```

## `FailedToFindAnimation`

Error (tgforge.errors). `error_code` 400 with a description containing “failed to find the animation”: Telegram sends “Bad Request: failed to find the animation” (the error catalogue).

What to do: Only saving or removing a saved animation (GIF) of a user account gives this, when tdlib could not refresh its file; bots have no saved animations, so a bot sees it only from a modified Bot API server; ask its operator.

```python
class FailedToFindAnimation(BadRequest)
```

## `FailedToGetUrlContent`

Error (tgforge.errors). `error_code` 400 with a description containing “failed to get http url content”.

What to do: Telegram could not download the URL passed as a file: make it publicly reachable over HTTP(S), or upload the file itself with InputFile.

```python
class FailedToGetUrlContent(BadRequest)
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

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the first_name of a contact: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class FirstNameMustBeEncodedInUtf8(BadRequest)
```

## `Forbidden`

Error (tgforge.errors). `error_code` 403: the bot may not act in this chat or towards this user.

What to do: The bot was blocked, removed or never allowed here: stop sending to this chat until that changes.

```python
class Forbidden(TelegramError)
```

## `FrozenParticipantMissing`

Error (tgforge.errors). `error_code` 400 with a description containing “frozen_participant_missing”: Telegram sends “Bad Request: FROZEN_PARTICIPANT_MISSING” (the error catalogue).

What to do: Telegram's servers refused the chat because the account making the request is frozen and can't access it (FROZEN_PARTICIPANT_MISSING): a bot sees this only while Telegram keeps its own account frozen, which the bot's code can't change.

```python
class FrozenParticipantMissing(BadRequest)
```

## `GenerationHasAlreadyBeenFinished`

Error (tgforge.errors). `error_code` 400 with a description containing “generation has already been finished”: Telegram sends “Bad Request: generation has already been finished” (the error catalogue).

What to do: Only tdlib's file generation requests (a generated file already finished) give this, and the Bot API's methods never call them: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class GenerationHasAlreadyBeenFinished(BadRequest)
```

## `GroupChatWasDeleted`

Error (tgforge.errors). `error_code` 403 with a description containing “the group chat was deleted”: Telegram sends “Forbidden: the group chat was deleted” (the error catalogue).

What to do: The basic group was deleted (deactivated without an upgrade to a supergroup): it takes no more requests, so stop sending there and drop its chat_id.

```python
class GroupChatWasDeleted(Forbidden)
```

## `GroupNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “group not found”: Telegram sends “Bad Request: group not found” (the error catalogue).

What to do: tdlib did not know the basic group of the request: use the chat_id an update of that group gave, and after its upgrade to a supergroup the new chat_id (migrate_to_chat_id of ChatMigrated).

```python
class GroupNotFound(BadRequest)
```

## `HaveNoAccessToChat`

Error (tgforge.errors). `error_code` 400 with a description containing “have no access to the chat”: Telegram sends “Bad Request: have no access to the chat” (the error catalogue).

What to do: The bot lost its access to this chat or never had it (not a member, or a private chat): have the bot added to the chat again, or stop calling methods for it.

```python
class HaveNoAccessToChat(BadRequest)
```

## `HaveNoAccessToUser`

Error (tgforge.errors). `error_code` 400 with a description containing “have no access to the user”: Telegram sends “Bad Request: have no access to the user” (the error catalogue).

What to do: The bot has no access to this user: Telegram lets a bot use a user only once it has seen them (a message, a callback query, a chat member update); take user_id from such an update, as for create_new_sticker_set's owner.

```python
class HaveNoAccessToUser(BadRequest)
```

## `HeightOfPhotoIsTooBig`

Error (tgforge.errors). `error_code` 400 with a description containing “height of the photo is too big”: Telegram sends “Bad Request: height of the photo is too big” (the error catalogue).

What to do: Telegram took the photo's height as out of range: downscale the image (the Bot API documents width + height at most 10000) or send it with send_document.

```python
class HeightOfPhotoIsTooBig(BadRequest)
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

## `InputThumbnailNotSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “inputthumbnail not specified”: Telegram sends “Bad Request: inputThumbnail not specified” (the error catalogue).

What to do: tdlib got a thumbnail with no file in it; the Bot API server passes a thumbnail only when one was uploaded, and tdlib drops a thumbnail it can't use rather than failing, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class InputThumbnailNotSpecified(BadRequest)
```

## `InvalidBasicGroupIdentifier`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid basic group identifier”: Telegram sends “Bad Request: invalid basic group identifier” (the error catalogue).

What to do: tdlib got a basic group id that is not a valid one: pass a basic group's chat_id exactly as an update gave it, never one made by hand, and after an upgrade the supergroup's chat_id.

```python
class InvalidBasicGroupIdentifier(BadRequest)
```

## `InvalidChatIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid chat identifier specified”: Telegram sends “Bad Request: invalid chat identifier specified” (the error catalogue).

What to do: tdlib got a chat id that is not a valid one (such as 0): pass every chat id, a sender_chat_id included, exactly as an update gave it, never one made by hand.

```python
class InvalidChatIdentifierSpecified(BadRequest)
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

## `InvalidFileHttpUrlSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid file http url specified”: Telegram sends “Bad Request: invalid file HTTP URL specified: …” (the error catalogue).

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

## `IsReservedAndMustBeEscapedWithPreceding`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: …is reserved and must be escaped with the preceding '\”, the text of `CantParseEntities` around “Bad Request: character '…' is reserved and must be escaped with the preceding '\'”, or that text alone (the error catalogue).

What to do: In MarkdownV2 the characters _*[]()~`>#+-=|{}.! must be escaped with "\" when they are plain text: escape them (a helper over the text), or use parse_mode="HTML".

```python
class IsReservedAndMustBeEscapedWithPreceding(CantParseEntities)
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

What to do: tdlib got a limit of 0 or less: give a method's limit as 1 or more, within the range its documentation states (1-20 for get_user_personal_chat_messages, for one).

```python
class LimitMustBePositive(BadRequest)
```

## `LinkPreviewUrlMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “link preview url must be encoded in utf-8”: Telegram sends “Bad Request: link preview URL must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in link_preview_options.url: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class LinkPreviewUrlMustBeEncodedInUtf8(BadRequest)
```

## `LiveLocationMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “live location must be non-empty”: Telegram sends “Bad Request: live location must be non-empty” (the error catalogue).

What to do: tdlib got a live location with no point in it; the Bot API server always builds one from latitude and longitude, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class LiveLocationMustBeNonEmpty(BadRequest)
```

## `LocationInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “location_invalid”: Telegram sends “Bad Request: LOCATION_INVALID” (the error catalogue).

What to do: Telegram's servers refused the file location a file_id holds: take the file_id anew from an update that carries the file, or upload the file again with InputFile.

```python
class LocationInvalid(BadRequest)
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
