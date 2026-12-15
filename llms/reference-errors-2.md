# Errors (2)

## `ChatIsNotAForum`

Error (tgforge.errors). `error_code` 400 with a description containing “chat is not a forum”: Telegram sends “Bad Request: chat is not a forum” (the error catalogue).

What to do: tdlib got a forum topic for a chat without topics; the Bot API server picks the kind of topic from the chat itself (a forum topic only in a forum) and answers a wrong message_thread_id with MessageThreadNotFound, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class ChatIsNotAForum(BadRequest)
```

## `ChatIsNotAccessible`

Error (tgforge.errors). `error_code` 400 with a description containing “chat is not accessible”: Telegram sends “Bad Request: chat is not accessible” (the error catalogue).

What to do: tdlib can't read or change this chat's messages, as the bot has no access to the chat (not a member, removed, or a private chat): have the bot added to it, or drop the chat_id.

```python
class ChatIsNotAccessible(BadRequest)
```

## `ChatIsNotAdministeredChannelDirectMessagesChat`

Error (tgforge.errors). `error_code` 400 with a description containing “chat is not an administered channel direct messages chat”: Telegram sends “Bad Request: chat is not an administered channel direct messages chat” (the error catalogue).

What to do: direct_messages_topic_id was given for a channel's direct messages chat the bot does not manage: only an administrator of the parent channel sends to its topics; make the bot one, or send without the topic.

```python
class ChatIsNotAdministeredChannelDirectMessagesChat(BadRequest)
```

## `ChatIsNotInChatList`

Error (tgforge.errors). `error_code` 400 with a description containing “chat is not in the chat list”: Telegram sends “Bad Request: chat is not in the chat list” (the error catalogue).

What to do: tdlib got a chat for a chat list (main, archive or a folder) that does not hold it; chat lists are a user account's, never named by the Bot API's methods, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class ChatIsNotInChatList(BadRequest)
```

## `ChatIsNotSavedMessagesChat`

Error (tgforge.errors). `error_code` 400 with a description containing “chat is not the saved messages chat”: Telegram sends “Bad Request: chat is not the Saved Messages chat” (the error catalogue).

What to do: tdlib got a Saved Messages topic for another chat; bots have no Saved Messages and the Bot API server never passes such a topic, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class ChatIsNotSavedMessagesChat(BadRequest)
```

## `ChatIsNotSupergroupForum`

Error (tgforge.errors). `error_code` 400 with a description containing “the chat is not a supergroup forum”: Telegram sends “Bad Request: the chat is not a supergroup forum” (the error catalogue).

What to do: chat_id of the forum topic method is not a forum supergroup (it is a basic group, a channel, or a private chat where this method does not apply): pass the chat_id of a supergroup with Chat.is_forum set.

```python
class ChatIsNotSupergroupForum(BadRequest)
```

## `ChatListNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “chat list not found”: Telegram sends “Bad Request: chat list not found” (the error catalogue).

What to do: tdlib got a chat list (main, archive or a folder) it does not have; chat lists belong to user accounts and the Bot API's methods never name one: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class ChatListNotFound(BadRequest)
```

## `ChatMigrated`

Error (tgforge.errors). `error_code` 400 with a description containing “group chat was upgraded to a supergroup chat”.

What to do: The group became a supergroup: use error.migrate_to_chat_id as the new chat_id and store it instead of the old one.

```python
class ChatMigrated(BadRequest)
```

## `ChatNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “chat not found”.

What to do: The chat_id is wrong, or the bot is not in that chat (never added or removed); a user must start the bot before it can write to them.

```python
class ChatNotFound(BadRequest)
```

## `ChatNotModified`

Error (tgforge.errors). `error_code` 400 with a description containing “chat_not_modified”: Telegram sends “Bad Request: CHAT_NOT_MODIFIED” (the error catalogue).

What to do: The chat already has what the request sets (CHAT_NOT_MODIFIED), as when set_chat_permissions gets the permissions the chat has: skip a call that would change nothing, or ignore this error.

```python
class ChatNotModified(BadRequest)
```

## `ChatToCopyMessageFromNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “chat to copy message from not found”: Telegram sends “Bad Request: chat to copy message from not found” (the error catalogue).

What to do: The from_chat_id of copy_message names a chat tdlib does not know: pass the chat_id of the update that brought the message, not an id made by hand or taken from another bot.

```python
class ChatToCopyMessageFromNotFound(BadRequest)
```

## `ChatToForwardMessagesFromNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “chat to forward messages from not found”: Telegram sends “Bad Request: chat to forward messages from not found” (the error catalogue).

What to do: The from_chat_id of forward_message, forward_messages or copy_messages names a chat tdlib does not know: pass the chat_id of the update that brought the messages.

```python
class ChatToForwardMessagesFromNotFound(BadRequest)
```

## `ChatToForwardMessagesToNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “chat to forward messages to not found”: Telegram sends “Bad Request: chat to forward messages to not found” (the error catalogue).

What to do: The chat_id to forward or copy the messages to names a chat tdlib does not know: use the id of a chat the bot is in, or of a user who started it, as an update gave it.

```python
class ChatToForwardMessagesToNotFound(BadRequest)
```

## `ChecklistMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “checklist must be non-empty”: Telegram sends “Bad Request: checklist must be non-empty” (the error catalogue).

What to do: The checklist reached Telegram empty: pass send_checklist or edit_message_checklist an InputChecklist with a title and tasks, never None.

```python
class ChecklistMustBeNonEmpty(BadRequest)
```

## `ChecklistMustHaveAtLeast1Task`

Error (tgforge.errors). `error_code` 400 with a description containing “checklist must have at least 1 task”: Telegram sends “Bad Request: checklist must have at least 1 task” (the error catalogue).

What to do: InputChecklist.tasks is empty: a checklist needs 1-30 tasks, each an InputChecklistTask with its own positive id.

```python
class ChecklistMustHaveAtLeast1Task(BadRequest)
```

## `ChecklistMustHaveAtMost`

Error (tgforge.errors). `error_code` 400 with a description containing “checklist must have at most”: Telegram sends “Bad Request: checklist must have at most … tasks” (the error catalogue).

What to do: InputChecklist.tasks holds more tasks than the number in the message (the Bot API documents 1-30): split them into several checklists.

```python
class ChecklistMustHaveAtMost(BadRequest)
```

## `ChecklistTaskIdentifierMustBePositive`

Error (tgforge.errors). `error_code` 400 with a description containing “checklist task identifier must be positive”: Telegram sends “Bad Request: checklist task identifier must be positive” (the error catalogue).

What to do: An InputChecklistTask.id is 0 or negative: number the tasks from 1, each id unique among the tasks of the checklist.

```python
class ChecklistTaskIdentifierMustBePositive(BadRequest)
```

## `ChecklistTaskMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “checklist task must be non-empty”: Telegram sends “Bad Request: checklist task must be non-empty” (the error catalogue).

What to do: An item of InputChecklist.tasks reached Telegram without content: give every item an InputChecklistTask with a positive id and a text of 1-100 characters.

```python
class ChecklistTaskMustBeNonEmpty(BadRequest)
```

## `ChecklistTaskTextLengthMustNotExceed`

Error (tgforge.errors). `error_code` 400 with a description containing “checklist task text length must not exceed”: Telegram sends “Bad Request: checklist task text length must not exceed …” (the error catalogue).

What to do: The text of an InputChecklistTask is longer than the limit in the message (1-100 characters after entities parsing): shorten it, or split the task in two.

```python
class ChecklistTaskTextLengthMustNotExceed(BadRequest)
```

## `ChecklistTitleLengthMustNotExceed`

Error (tgforge.errors). `error_code` 400 with a description containing “checklist title length must not exceed”: Telegram sends “Bad Request: checklist title length must not exceed …” (the error catalogue).

What to do: InputChecklist.title is longer than the limit in the message (1-255 characters after entities parsing): shorten the title and move the details into the tasks.

```python
class ChecklistTitleLengthMustNotExceed(BadRequest)
```

## `Conflict`

Error (tgforge.errors). `error_code` 409: another way of receiving updates is active for this bot.

What to do: Run one bot instance, and use either long polling or a webhook, not both.

```python
class Conflict(TelegramError)
```

## `ContactMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “contact must be non-empty”: Telegram sends “Bad Request: contact must be non-empty” (the error catalogue).

What to do: tdlib got a contact with no data at all; the Bot API server always builds one from the phone_number and first_name given, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class ContactMustBeNonEmpty(BadRequest)
```

## `CorrectQuizOptionListMustBeIncreasing`

Error (tgforge.errors). `error_code` 400 with a description containing “correct quiz option list must be increasing”: Telegram sends “Bad Request: correct quiz option list must be increasing” (the error catalogue).

What to do: send_poll's correct_option_ids must be strictly increasing 0-based option indexes: pass sorted(set(ids)) instead of an unsorted list or one with repeats.

```python
class CorrectQuizOptionListMustBeIncreasing(BadRequest)
```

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

## `InvalidForumTopicIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid forum topic identifier specified”: Telegram sends “Bad Request: invalid forum topic identifier specified” (the error catalogue).

What to do: tdlib got a forum topic id that is no valid one: pass message_thread_id exactly as ForumTopic.message_thread_id or a topic message gave it, never one made by hand.

```python
class InvalidForumTopicIdentifierSpecified(BadRequest)
```

## `InvalidIconColorSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid icon color specified”: Telegram sends “Bad Request: invalid icon color specified” (the error catalogue).

What to do: create_forum_topic got an icon_color Telegram does not offer: pass one of 7322096 (0x6FB9F0), 16766590 (0xFFD67E), 13338331 (0xCB86DB), 9367192 (0x8EEE98), 16749490 (0xFF93B2) or 16478047 (0xFB6F5F), or leave it out.

```python
class InvalidIconColorSpecified(BadRequest)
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

## `InvalidMessageThreadIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid message thread identifier specified”: Telegram sends “Bad Request: invalid message thread identifier specified” (the error catalogue).

What to do: tdlib got a message thread id that is not valid; the Bot API server checks message_thread_id first (a wrong one gets MessageThreadNotFound) and passes only valid ids, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class InvalidMessageThreadIdentifierSpecified(BadRequest)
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
