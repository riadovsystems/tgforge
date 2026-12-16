# Errors (3)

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

## `InvalidSendDateSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid send date specified”: Telegram sends “Bad Request: invalid send date specified” (the error catalogue).

What to do: The date of a delayed send is not a valid Unix time: pass whole seconds since the epoch; ordinary messages of a bot cannot be delayed, only a suggested post's send_date can be set.

```python
class InvalidSendDateSpecified(BadRequest)
```

## `InvalidSubscriptionPricingSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid subscription pricing specified”: Telegram sends “Bad Request: invalid subscription pricing specified” (the error catalogue).

What to do: create_chat_subscription_invite_link got a subscription_period or subscription_price that tdlib refuses: pass subscription_period=2592000 (30 days) and a subscription_price within its documented range (1-10000 Stars).

```python
class InvalidSubscriptionPricingSpecified(BadRequest)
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

## `InvalidTopicIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid topic identifier specified”: Telegram sends “Bad Request: invalid topic identifier specified” (the error catalogue).

What to do: tdlib got a forum topic id that is not valid for the message's topic; the Bot API server checks message_thread_id itself first (MessageThreadNotFound) and passes only valid ids, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class InvalidTopicIdentifierSpecified(BadRequest)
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

## `InviteLinkMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “invite link must be non-empty”: Telegram sends “Bad Request: invite link must be non-empty” (the error catalogue).

What to do: edit_chat_invite_link, edit_chat_subscription_invite_link or revoke_chat_invite_link got an empty invite_link: pass the ChatInviteLink.invite_link of a link the bot created.

```python
class InviteLinkMustBeNonEmpty(BadRequest)
```

## `InviteRequestDeclined`

Error (tgforge.errors). `error_code` 400 with a description containing “invite_request_declined”: Telegram sends “Bad Request: INVITE_REQUEST_DECLINED” (the error catalogue).

What to do: Telegram's servers answered a join of the chat with INVITE_REQUEST_DECLINED: an administrator declined the request to join. Only users join chats (a bot is added), so the Bot API's methods never cause this: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class InviteRequestDeclined(BadRequest)
```

## `InviteRequestSent`

Error (tgforge.errors). `error_code` 400 with a description containing “invite_request_sent”: Telegram sends “Bad Request: INVITE_REQUEST_SENT” (the error catalogue).

What to do: Telegram's servers answered a join of the chat with INVITE_REQUEST_SENT: the join waits for an administrator's approval. Only users join chats, by an invite link or a username (a bot is added), so the Bot API's methods never cause this: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class InviteRequestSent(BadRequest)
```

## `IsReservedAndMustBeEscapedWithPreceding`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: …is reserved and must be escaped with the preceding '\”, the text of `CantParseEntities` around “Bad Request: character '…' is reserved and must be escaped with the preceding '\'”, or that text alone (the error catalogue).

What to do: In MarkdownV2 the characters _*[]()~`>#+-=|{}.! must be escaped with "\" when they are plain text: escape them (a helper over the text), or use parse_mode="HTML".

```python
class IsReservedAndMustBeEscapedWithPreceding(CantParseEntities)
```

## `JoinGuardTimeout`

Error (tgforge.errors). `error_code` 400 with a description containing “join_guard_timeout”: Telegram sends “Bad Request: JOIN_GUARD_TIMEOUT” (the error catalogue).

What to do: Telegram's servers answered a join of the chat with JOIN_GUARD_TIMEOUT. Only users join chats (a bot is added), so the Bot API's methods never cause this: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class JoinGuardTimeout(BadRequest)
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

## `MessageIsNotPoll`

Error (tgforge.errors). `error_code` 400 with a description containing “message is not a poll”: Telegram sends “Bad Request: message is not a poll” (the error catalogue).

What to do: stop_poll got the id of a message that is not a poll: pass the message_id of the Message send_poll returned, in the same chat.

```python
class MessageIsNotPoll(BadRequest)
```
