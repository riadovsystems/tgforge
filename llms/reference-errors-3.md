# Errors (3)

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

## `ChecklistsCantBeSentToChannelChats`

Error (tgforge.errors). `error_code` 400 with a description containing “checklists can't be sent to channel chats”: Telegram sends “Bad Request: checklists can't be sent to channel chats” (the error catalogue).

What to do: A channel takes no checklists: send_checklist (with business_connection_id) got a channel's chat_id, or forward_message(s) or copy_message(s) would put a checklist message there; send the list as text instead.

```python
class ChecklistsCantBeSentToChannelChats(BadRequest)
```

## `ChecklistsCantBeSentToChannelDirectMessagesChats`

Error (tgforge.errors). `error_code` 400 with a description containing “checklists can't be sent to channel direct messages chats”: Telegram sends “Bad Request: checklists can't be sent to channel direct messages chats” (the error catalogue).

What to do: A channel's direct messages chat (Chat.is_direct_messages) takes no checklists: send_checklist got its chat_id, or forward_message(s) or copy_message(s) would put a checklist message there; send the list as text instead.

```python
class ChecklistsCantBeSentToChannelDirectMessagesChats(BadRequest)
```

## `CityMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “city must be encoded in utf-8”: Telegram sends “Bad Request: city must be encoded in UTF-8” (the error catalogue).

What to do: tdlib checks the city of an address only in what a user sends (order info for a payment, a Telegram Passport address); no Bot API method sends an address, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class CityMustBeEncodedInUtf8(BadRequest)
```

## `CommandDescriptionLengthMustNotExceed`

Error (tgforge.errors). `error_code` 400 with a description containing “command description length must not exceed”: Telegram sends “Bad Request: command description length must not exceed …” (the error catalogue).

What to do: The description of a BotCommand of set_my_commands is longer than 256 characters once the whitespace around it is stripped: shorten it.

```python
class CommandDescriptionLengthMustNotExceed(BadRequest)
```

## `CommandDescriptionMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “command description must be encoded in utf-8”: Telegram sends “Bad Request: command description must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the description of a BotCommand: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class CommandDescriptionMustBeEncodedInUtf8(BadRequest)
```

## `CommandDescriptionMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “command description must be non-empty”: Telegram sends “Bad Request: command description must be non-empty” (the error catalogue).

What to do: A BotCommand of set_my_commands has an empty description, or one of whitespace only: give every command a description of 1-256 characters.

```python
class CommandDescriptionMustBeNonEmpty(BadRequest)
```

## `CommandLengthMustNotExceed`

Error (tgforge.errors). `error_code` 400 with a description containing “command length must not exceed”: Telegram sends “Bad Request: command length must not exceed …” (the error catalogue).

What to do: The command of a BotCommand of set_my_commands is longer than 32 characters once the whitespace around it and a leading "/" are stripped: shorten it to 1-32 characters (lowercase English letters, digits and underscores).

```python
class CommandLengthMustNotExceed(BadRequest)
```

## `CommandMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “command must be encoded in utf-8”: Telegram sends “Bad Request: command must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the command of a BotCommand: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class CommandMustBeEncodedInUtf8(BadRequest)
```

## `CommandMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “command must be non-empty”: Telegram sends “Bad Request: command must be non-empty” (the error catalogue).

What to do: The command of a BotCommand of set_my_commands is empty once the whitespace around it and a leading "/" are stripped ("", " " or "/"): give it 1-32 characters (lowercase English letters, digits and underscores), without the "/".

```python
class CommandMustBeNonEmpty(BadRequest)
```

## `Conflict`

Error (tgforge.errors). `error_code` 409: another way of receiving updates is active for this bot.

What to do: Run one bot instance, and use either long polling or a webhook, not both.

```python
class Conflict(TelegramError)
```

## `ConnectionIedntifierMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “connection iedntifier must be non-empty”: Telegram sends “Bad Request: connection iedntifier must be non-empty” (the error catalogue).

What to do: tdlib got an empty business connection identifier; the Bot API server answers an empty business_connection_id itself with "business connection not found", so a bot sees this only from a modified Bot API server; ask its operator.

```python
class ConnectionIedntifierMustBeNonEmpty(BadRequest)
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

## `CountryCodeMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “country code must be encoded in utf-8”: Telegram sends “Bad Request: country code must be encoded in UTF-8” (the error catalogue).

What to do: tdlib checks country codes only in what a user sends (order info for a payment, Telegram Passport data); no Bot API method sends one, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class CountryCodeMustBeEncodedInUtf8(BadRequest)
```

## `CustomEmojiAlternativeTextMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “custom emoji alternative text must be encoded in utf-8”: Telegram sends “Bad Request: custom emoji alternative text must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in RichTextCustomEmoji.alternative_text: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class CustomEmojiAlternativeTextMustBeEncodedInUtf8(BadRequest)
```

## `CustomEmojiNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “custom emoji not found”: Telegram sends “Bad Request: custom emoji not found” (the error catalogue).

What to do: tdlib doesn't know the custom emoji of a chat or profile photo made from a custom emoji sticker; no Bot API method sets such a photo, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class CustomEmojiNotFound(BadRequest)
```

## `CustomTitleChangeForbidden`

Error (tgforge.errors). `error_code` 400 with a description containing “custom_title_change_forbidden”: Telegram sends “Bad Request: CUSTOM_TITLE_CHANGE_FORBIDDEN” (the error catalogue).

What to do: Telegram's servers refused the change of the custom title with CUSTOM_TITLE_CHANGE_FORBIDDEN, after the Bot API server's own check of the bot's rights over this administrator (set_chat_administrator_custom_title) had passed.

```python
class CustomTitleChangeForbidden(BadRequest)
```

## `CustomTitleEmojiNotAllowed`

Error (tgforge.errors). `error_code` 400 with a description containing “custom_title_emoji_not_allowed”: Telegram sends “Bad Request: CUSTOM_TITLE_EMOJI_NOT_ALLOWED” (the error catalogue).

What to do: custom_title of set_chat_administrator_custom_title contains an emoji (CUSTOM_TITLE_EMOJI_NOT_ALLOWED), which a custom title can't have: pass it without emoji.

```python
class CustomTitleEmojiNotAllowed(BadRequest)
```

## `CustomTitleInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “custom_title_invalid”: Telegram sends “Bad Request: CUSTOM_TITLE_INVALID” (the error catalogue).

What to do: Telegram's servers refused custom_title of set_chat_administrator_custom_title (CUSTOM_TITLE_INVALID): pass 0-16 characters without emoji.

```python
class CustomTitleInvalid(BadRequest)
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

## `EmojisMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “emojis must be encoded in utf-8”: Telegram sends “Bad Request: emojis must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the emoji_list of an InputSticker: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class EmojisMustBeEncodedInUtf8(BadRequest)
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

## `FailedToEditStory`

Error (tgforge.errors). `error_code` 400 with a description containing “failed to edit story”: Telegram sends “Bad Request: failed to edit story” (the error catalogue).

What to do: Telegram's answer to edit_story held no story, or another story than the one edited, which tdlib doesn't expect, so it reports the edit as failed although it may have been made; nothing in the request is known to cause it.

```python
class FailedToEditStory(BadRequest)
```

## `FailedToFindAnimation`

Error (tgforge.errors). `error_code` 400 with a description containing “failed to find the animation”: Telegram sends “Bad Request: failed to find the animation” (the error catalogue).

What to do: Only saving or removing a saved animation (GIF) of a user account gives this, when tdlib could not refresh its file; bots have no saved animations, so a bot sees it only from a modified Bot API server; ask its operator.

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

## `FieldPhoneNumberMustContainValidPhoneNumber`

Error (tgforge.errors). `error_code` 400 with a description containing “field "phone_number" must contain a valid phone number”: Telegram sends “Bad Request: field "phone_number" must contain a valid phone number” (the error catalogue).

What to do: An InlineQueryResultContact has an empty phone_number, or only spaces: give the contact's phone number.

```python
class FieldPhoneNumberMustContainValidPhoneNumber(BadRequest)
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

## `FormSubmitDuplicate`

Error (tgforge.errors). `error_code` 400 with a description containing “form_submit_duplicate”: Telegram sends “Bad Request: FORM_SUBMIT_DUPLICATE” (the error catalogue).

What to do: Telegram's code for a payment form submitted a second time (FORM_SUBMIT_DUPLICATE): send_gift, upgrade_gift, transfer_gift and transfer_business_account_stars pay through such a form, and this payment was already submitted once, so check whether the earlier request went through before you repeat it.

```python
class FormSubmitDuplicate(BadRequest)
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
