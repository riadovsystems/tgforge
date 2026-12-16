# Errors (4)

## `FailedToParseInputPollMedia`

Error (tgforge.errors). `error_code` 400 with a description containing “failed to parse inputpollmedia”: Telegram sends “Bad Request: failed to parse InputPollMedia: …” (the error catalogue).

What to do: media or explanation_media of send_poll is JSON but no valid InputPollMedia; the text after the colon says what is wrong ("media not found": media is empty or names an attach:// part missing from the request). Pass one of the InputPollMedia types with its media set; a link or a sticker is media of an InputPollOption only.

```python
class FailedToParseInputPollMedia(BadRequest)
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
