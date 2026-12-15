# Errors (3)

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

What to do: tdlib got a local message without a sender; no Bot API method adds local messages, so a bot sees this only from a modified Bot API server; ask its operator.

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

What to do: stop_poll could not read the poll back after stopping it (the message was deleted or changed meanwhile): the poll is most likely stopped already; check the chat instead of retrying.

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

What to do: No sender was given where the method needs one: delete_message_reaction and delete_all_message_reactions take user_id for a user's reactions or actor_chat_id for a chat's; pass one of them.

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

What to do: copy_message / copy_messages found no message_id in from_chat_id: ids are counted per chat, so pass the chat the message was sent in as from_chat_id; the message may also have been deleted since the bot saw it.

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

What to do: delete_message_reaction / delete_all_message_reactions found no message_id in chat_id: the message was deleted or belongs to another chat; nothing is left to remove, so this can usually be ignored.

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

What to do: forward_message / forward_messages found no message_id in from_chat_id: take the id and from_chat_id from the same Message (message.chat.id, message.message_id); in a private chat the user may have deleted it.

```python
class MessageToForwardNotFound(BadRequest)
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

## `MessageToUnpinNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “message to unpin not found”: Telegram sends “Bad Request: message to unpin not found” (the error catalogue).

What to do: unpin_chat_message got a message_id that is no message of chat_id (deleted, or of another chat): leave message_id out to unpin the most recent pinned message, or take it from ChatFullInfo.pinned_message (get_chat).

```python
class MessageToUnpinNotFound(BadRequest)
```

## `MessageTooLong`

Error (tgforge.errors). `error_code` 400 with a description containing “message_too_long”: Telegram sends “Bad Request: MESSAGE_TOO_LONG” (the error catalogue).

What to do: Telegram's servers found the text too long (MESSAGE_TOO_LONG) in a request not checked before sending, such as an album's caption: shorten it, or send the rest as a separate message.

```python
class MessageTooLong(BadRequest)
```

## `MessageWasNotForwarded`

Error (tgforge.errors). `error_code` 400 with a description containing “message was not forwarded”: Telegram sends “Bad Request: message was not forwarded” (the error catalogue).

What to do: Telegram's servers accepted the forward but sent back no new message for it, as when the source message was deleted or became unavailable at that moment: check that it still exists in from_chat_id before forwarding again.

```python
class MessageWasNotForwarded(BadRequest)
```

## `MessageWasNotSent`

Error (tgforge.errors). `error_code` 400 with a description containing “message was not sent”: Telegram sends “Bad Request: message was not sent” (the error catalogue).

What to do: Telegram answered the send without the new message, so it did not go out: retry once; if it repeats, the content is filtered in that chat (its rules, slow mode, the bot's rights).

```python
class MessageWasNotSent(BadRequest)
```

## `MessageWithPollToStopNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “message with poll to stop not found”: Telegram sends “Bad Request: message with poll to stop not found” (the error catalogue).

What to do: stop_poll found no message_id in chat_id: the poll message was deleted or belongs to another chat; take both from the Message that send_poll returned.

```python
class MessageWithPollToStopNotFound(BadRequest)
```

## `MessagesCanBeScheduledTillOnlineOnlyInPrivateChats`

Error (tgforge.errors). `error_code` 400 with a description containing “messages can be scheduled till online only in private chats”: Telegram sends “Bad Request: messages can be scheduled till online only in private chats” (the error catalogue).

What to do: "Send when online" waits for one user, so it exists in private chats only: send to groups and channels immediately.

```python
class MessagesCanBeScheduledTillOnlineOnlyInPrivateChats(BadRequest)
```

## `MessagesCanSelfDestructOnlyInPrivateChats`

Error (tgforge.errors). `error_code` 400 with a description containing “messages can self-destruct only in private chats”: Telegram sends “Bad Request: messages can self-destruct only in private chats” (the error catalogue).

What to do: tdlib got media set to self-destruct for a chat that is not a private one; the Bot API server never marks media so, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class MessagesCanSelfDestructOnlyInPrivateChats(BadRequest)
```
