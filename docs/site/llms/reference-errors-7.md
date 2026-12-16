# Errors (7)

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

## `MessagesCantBeExplicitlySentToSavedMessagesTopic`

Error (tgforge.errors). `error_code` 400 with a description containing “messages can't be explicitly sent to a saved messages topic”: Telegram sends “Bad Request: messages can't be explicitly sent to a Saved Messages topic” (the error catalogue).

What to do: tdlib was asked to send into a Saved Messages topic, which takes no message sent to it directly; the Bot API server never sends there, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class MessagesCantBeExplicitlySentToSavedMessagesTopic(BadRequest)
```

## `MessagesCantBePinnedOnlyForSelfInChat`

Error (tgforge.errors). `error_code` 400 with a description containing “messages can't be pinned only for self in the chat”: Telegram sends “Bad Request: messages can't be pinned only for self in the chat” (the error catalogue).

What to do: tdlib was asked to pin a message for the bot alone, which only a private chat allows; pin_chat_message always pins for everyone, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class MessagesCantBePinnedOnlyForSelfInChat(BadRequest)
```

## `MessagesMustNotBeSentToSelf`

Error (tgforge.errors). `error_code` 400 with a description containing “messages must not be sent to self”: Telegram sends “Bad Request: messages must not be sent to self” (the error catalogue).

What to do: A method called with business_connection_id got the business account's own chat as chat_id (BusinessConnection.user_chat_id): business messages go to the account's chats with other users, so pass the chat.id of the business message instead.

```python
class MessagesMustNotBeSentToSelf(BadRequest)
```

## `MethodCanBeUsedToSetThumbnailOnlyForCustomEmoji`

Error (tgforge.errors). `error_code` 400 with a description containing “the method can be used to set thumbnail only for custom emoji sticker sets”: Telegram sends “Bad Request: the method can be used to set thumbnail only for custom emoji sticker sets” (the error catalogue).

What to do: set_custom_emoji_sticker_set_thumbnail was called for a regular or mask sticker set: set the thumbnail of those with set_sticker_set_thumbnail.

```python
class MethodCanBeUsedToSetThumbnailOnlyForCustomEmoji(BadRequest)
```

## `MethodCantBeUsedToSetThumbnailOfCustomEmojiSticker`

Error (tgforge.errors). `error_code` 400 with a description containing “the method can't be used to set thumbnail of custom emoji sticker sets”: Telegram sends “Bad Request: the method can't be used to set thumbnail of custom emoji sticker sets” (the error catalogue).

What to do: set_sticker_set_thumbnail was called for a custom emoji sticker set: use set_custom_emoji_sticker_set_thumbnail with the custom_emoji_id of a sticker of the set.

```python
class MethodCantBeUsedToSetThumbnailOfCustomEmojiSticker(BadRequest)
```

## `MethodForSupergroupsOnly`

Error (tgforge.errors). `error_code` 400 with a description containing “method is available only in supergroups”.

What to do: This method works in supergroups only, not in basic groups: upgrade the group to a supergroup and use its new chat id.

```python
class MethodForSupergroupsOnly(BadRequest)
```

## `MethodNotFound`

Error (tgforge.errors). `error_code` 404 with a description containing “method not found”: Telegram sends “Not Found: method not found” (the error catalogue).

What to do: The Bot API server knows no method of that name: check the name passed to bot.call(), the docs name such as "sendMessage"; or, when base_url points to your own Bot API server, update that server: it is older than the Bot API version that added the method.

```python
class MethodNotFound(NotFound)
```

## `MsgIdInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “msg_id_invalid”: Telegram sends “Bad Request: MSG_ID_INVALID” (the error catalogue).

What to do: Telegram's servers rejected a message identifier of the request (MSG_ID_INVALID): the id names no message of that chat as the server sees it; never reuse a message_id across chats or after the message was deleted.

```python
class MsgIdInvalid(BadRequest)
```

## `MsgWaitFailed`

Error (tgforge.errors). `error_code` 400 with a description containing “msg_wait_failed”: Telegram sends “Bad Request: MSG_WAIT_FAILED” (the error catalogue).

What to do: Telegram's servers didn't run a request because one it had to wait for failed (MSG_WAIT_FAILED); tdlib sends such requests again itself, so a bot is not expected to see it; if it does, send the request again.

```python
class MsgWaitFailed(BadRequest)
```

## `MsgWaitTimeout`

Error (tgforge.errors). `error_code` 400 with a description containing “msg_wait_timeout”: Telegram sends “Bad Request: MSG_WAIT_TIMEOUT” (the error catalogue).

What to do: Telegram's servers didn't run a request because one it had to wait for took too long (MSG_WAIT_TIMEOUT); tdlib sends such requests again itself, so a bot is not expected to see it; if it does, send the request again.

```python
class MsgWaitTimeout(BadRequest)
```

## `MtprotoClusterInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “mtproto_cluster_invalid”: Telegram sends “Bad Request: MTPROTO_CLUSTER_INVALID” (the error catalogue).

What to do: Telegram's servers refused the data center a file_id names for its file: pass the file_id exactly as received; if it was, upload the file again with InputFile.

```python
class MtprotoClusterInvalid(BadRequest)
```

## `NameMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “name must be non-empty”: Telegram sends “Bad Request: name must be non-empty” (the error catalogue).

What to do: The topic name is empty, or only spaces once Telegram trims it: create_forum_topic and edit_general_forum_topic take 1-128 characters; edit_forum_topic keeps the current name when name is left out.

```python
class NameMustBeNonEmpty(BadRequest)
```

## `NeedAdministratorRightsInChannelChat`

Error (tgforge.errors). `error_code` 400 with a description containing “need administrator rights in the channel chat”: Telegram sends “Bad Request: need administrator rights in the channel chat” (the error catalogue).

What to do: The bot may not post in this channel: make it an administrator with the can_post_messages right.

```python
class NeedAdministratorRightsInChannelChat(BadRequest)
```

## `NeedFullLocalOrGenerate`

Error (tgforge.errors). `error_code` 400 with a description containing “need full local (or generate, or inactive remote) location for upload”: Telegram sends “Bad Request: need full local (or generate, or inactive remote) location for upload” (the error catalogue).

What to do: Telegram had to upload a file anew but holds neither its contents nor a way to fetch them (a file_id that cannot be reused here): pass the file's contents as InputFile.

```python
class NeedFullLocalOrGenerate(BadRequest)
```

## `NeedOwnerRightsInGroupChat`

Error (tgforge.errors). `error_code` 400 with a description containing “need owner rights in the group chat”: Telegram sends “Bad Request: need owner rights in the group chat” (the error catalogue).

What to do: tdlib needs a basic group's creator rights to change its administrators, which a bot never has; the Bot API server answers every basic-group request that would get here itself first, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class NeedOwnerRightsInGroupChat(BadRequest)
```

## `NewFilesCantBeUploadedUsingMethod`

Error (tgforge.errors). `error_code` 400 with a description containing “new files can't be uploaded using the method”: Telegram sends “Bad Request: new files can't be uploaded using the method” (the error catalogue).

What to do: This method takes only files already on Telegram, not a new upload: pass the file_id of a file sent before (from the Message that carried it) instead of an InputFile.

```python
class NewFilesCantBeUploadedUsingMethod(BadRequest)
```

## `NewPermissionsMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “new permissions must be non-empty”: Telegram sends “Bad Request: new permissions must be non-empty” (the error catalogue).

What to do: tdlib got no permissions object for the chat; the Bot API server builds one from the permissions of set_chat_permissions, or fails first when it can't parse them, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class NewPermissionsMustBeNonEmpty(BadRequest)
```

## `NewProfilePhotoMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “new profile photo must be non-empty”: Telegram sends “Bad Request: new profile photo must be non-empty” (the error catalogue).

What to do: tdlib got no new profile photo for the bot; the Bot API server rejects a set_my_profile_photo without a photo itself ("photo isn't specified"), so a bot sees this only from a modified Bot API server; ask its operator. To remove the photo, call remove_my_profile_photo.

```python
class NewProfilePhotoMustBeNonEmpty(BadRequest)
```

## `NoLocation`

Error (tgforge.errors). `error_code` 400 with a description containing “no location”: Telegram sends “Bad Request: no location” (the error catalogue).

What to do: tdlib found no location of the file where it needed one, an internal state of the Bot API server's tdlib: send the request again; if it repeats, take the file_id anew from an update or upload the file with InputFile.

```python
class NoLocation(BadRequest)
```

## `NoTextToEdit`

Error (tgforge.errors). `error_code` 400 with a description containing “there is no text in the message to edit”.

What to do: The message has no text (a photo, a document, ...): edit its caption with edit_message_caption, or its media with edit_message_media.

```python
class NoTextToEdit(BadRequest)
```

## `NoWriteAccess`

Error (tgforge.errors). `error_code` 400 with a description containing “have no write access to the chat”.

What to do: The bot may not write in this chat (it is restricted, or only administrators may post): make it an administrator or lift the restriction.

```python
class NoWriteAccess(BadRequest)
```

## `NonAnonymousPollsCantBeSentToChannelChats`

Error (tgforge.errors). `error_code` 400 with a description containing “non-anonymous polls can't be sent to channel chats”: Telegram sends “Bad Request: non-anonymous polls can't be sent to channel chats” (the error catalogue).

What to do: Polls in channels are always anonymous: send_poll got is_anonymous=False for a channel (leave it out or pass True there), or forward_message(s) or copy_message(s) would put a non-anonymous poll into a channel.

```python
class NonAnonymousPollsCantBeSentToChannelChats(BadRequest)
```

## `NotEnoughRights`

Error (tgforge.errors). `error_code` 400 with a description containing “not enough rights”.

What to do: The bot lacks a right this call needs: make it an administrator with that right, or relax the chat's member permissions.

```python
class NotEnoughRights(BadRequest)
```

## `NotEnoughRightsToChangeUserEmojiStatus`

Error (tgforge.errors). `error_code` 403 with a description containing “not enough rights to change the user's emoji status”: Telegram sends “Forbidden: not enough rights to change the user's emoji status” (the error catalogue).

What to do: set_user_emoji_status works only for a user who allowed the bot to manage their emoji status: ask for that in the bot's Mini App (its requestEmojiStatusAccess method), then retry once the user agreed.

```python
class NotEnoughRightsToChangeUserEmojiStatus(Forbidden)
```

## `NotEnoughRightsToSend`

Error (tgforge.errors). `error_code` 400 with a description containing “not enough rights to send”.

What to do: The chat's permissions forbid the bot this kind of message (text, photos, ...): ask an administrator to allow it, or make the bot an administrator.

```python
class NotEnoughRightsToSend(BadRequest)
```

## `NotFound`

Error (tgforge.errors). `error_code` 404: the method or the token in the request URL does not exist.

What to do: Check the method name and the token; a local Bot API server needs the right base_url.

```python
class NotFound(TelegramError)
```

## `NotInChat`

Error (tgforge.errors). `error_code` 400 with a description containing “not in the chat”: Telegram sends “Bad Request: not in the chat” (the error catalogue).

What to do: The bot is no longer a member of this basic group (it left or was removed), so it can't change the status of other members there: have it added back as an administrator, or drop the call.

```python
class NotInChat(BadRequest)
```

## `OldStickerMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “old sticker must be non-empty”: Telegram sends “Bad Request: old sticker must be non-empty” (the error catalogue).

What to do: tdlib got replace_sticker_in_set without the sticker to replace; the Bot API server answers an empty old_sticker itself ("Sticker is not specified"), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class OldStickerMustBeNonEmpty(BadRequest)
```

## `OnlyCustomEmojiStickersSupportRepainting`

Error (tgforge.errors). `error_code` 400 with a description containing “only custom emoji stickers support repainting”: Telegram sends “Bad Request: only custom emoji stickers support repainting” (the error catalogue).

What to do: create_new_sticker_set got needs_repainting=True for a set whose sticker_type isn't "custom_emoji": leave needs_repainting out, or create a custom emoji set.

```python
class OnlyCustomEmojiStickersSupportRepainting(BadRequest)
```

## `OtherChatsCanOnlyBeBannedOrUnbanned`

Error (tgforge.errors). `error_code` 400 with a description containing “other chats can only be banned or unbanned”: Telegram sends “Bad Request: other chats can only be banned or unbanned” (the error catalogue).

What to do: tdlib was asked to give a chat (a channel) a member status other than banned or left; the Bot API's methods only ban and unban sender chats (ban_chat_sender_chat, unban_chat_sender_chat), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class OtherChatsCanOnlyBeBannedOrUnbanned(BadRequest)
```

## `PaidMediaCanBeSentOnlyInChannelChats`

Error (tgforge.errors). `error_code` 400 with a description containing “paid media can be sent only in channel chats”: Telegram sends “Bad Request: paid media can be sent only in channel chats” (the error catalogue).

What to do: tdlib makes this check for user accounts only (a bot sends paid media to any chat send_paid_media takes), so a bot sees this only from a modified Bot API server that runs a user account; ask its operator.

```python
class PaidMediaCanBeSentOnlyInChannelChats(BadRequest)
```

## `PaidMediaMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “paid media must be non-empty”: Telegram sends “Bad Request: paid media must be non-empty” (the error catalogue).

What to do: tdlib got an empty paid media item; the Bot API server builds every InputPaidMedia it accepts (and answers a malformed one itself), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class PaidMediaMustBeNonEmpty(BadRequest)
```

## `PaidMediaTypeMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “paid media type must be non-empty”: Telegram sends “Bad Request: paid media type must be non-empty” (the error catalogue).

What to do: tdlib got a paid media item without its kind; the Bot API server always sets it from the type of the InputPaidMediaPhoto, InputPaidMediaLivePhoto or InputPaidMediaVideo item, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class PaidMediaTypeMustBeNonEmpty(BadRequest)
```

## `ParameterLimitMustBeNonNegative`

Error (tgforge.errors). `error_code` 400 with a description containing “parameter limit must be non-negative”: Telegram sends “Bad Request: parameter limit must be non-negative” (the error catalogue).

What to do: tdlib got a negative limit for a list of chat members or stickers; the Bot API server sets those lists' limits itself and never takes them from a bot, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class ParameterLimitMustBeNonNegative(BadRequest)
```

## `ParameterLimitMustBePositive`

Error (tgforge.errors). `error_code` 400 with a description containing “parameter limit must be positive”: Telegram sends “Bad Request: parameter limit must be positive” (the error catalogue).

What to do: tdlib got a limit of 0 or less for a list of profile photos, profile audios or chat members; the Bot API server keeps the limit of get_user_profile_photos and get_user_profile_audios within 1-100 itself, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class ParameterLimitMustBePositive(BadRequest)
```

## `ParameterOffsetMustBeNonNegative`

Error (tgforge.errors). `error_code` 400 with a description containing “parameter offset must be non-negative”: Telegram sends “Bad Request: parameter offset must be non-negative” (the error catalogue).

What to do: The offset of a list was negative: get_user_profile_photos and get_user_profile_audios take an offset of 0 or more (the number of photos or audios to skip); tdlib's lists of members and stickers get theirs from the Bot API server itself.

```python
class ParameterOffsetMustBeNonNegative(BadRequest)
```

## `ParameterShowCaptionAboveMediaMustBeSameForAll`

Error (tgforge.errors). `error_code` 400 with a description containing “parameter show_caption_above_media must be the same for all messages”: Telegram sends “Bad Request: parameter show_caption_above_media must be the same for all messages” (the error catalogue).

What to do: The items of the send_media_group album disagree on show_caption_above_media: give every InputMedia item of the album the same value, or leave it out of all of them.

```python
class ParameterShowCaptionAboveMediaMustBeSameForAll(BadRequest)
```

## `ParseModeMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “parse mode must be non-empty”: Telegram sends “Bad Request: parse mode must be non-empty” (the error catalogue).

What to do: The text reached Telegram's parser without a parse mode: pass parse_mode="HTML", "MarkdownV2" or "Markdown", or leave it out and give the formatting as entities instead.

```python
class ParseModeMustBeNonEmpty(BadRequest)
```

## `PeerIdInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “peer_id_invalid”.

What to do: The chat_id is not a chat the bot can reach: take it from an update the bot received; a user must start the bot first, and the bot must be a member of a group or channel.

```python
class PeerIdInvalid(BadRequest)
```

## `PerformerMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “performer must be encoded in utf-8”: Telegram sends “Bad Request: performer must be encoded in UTF-8” (the error catalogue).

What to do: Only tdlib's album covers of audio files give this, when an audio's performer is not valid UTF-8; tdlib makes them for user accounts only and skips one it can't make, so the Bot API's methods never return it: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class PerformerMustBeEncodedInUtf8(BadRequest)
```

## `PersistentTimestampInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “persistent_timestamp_invalid”: Telegram sends “Bad Request: PERSISTENT_TIMESTAMP_INVALID” (the error catalogue).

What to do: Telegram's servers refused a request for a channel's missed updates (PERSISTENT_TIMESTAMP_INVALID); tdlib makes that request on its own, never for a Bot API method, so a bot is not expected to see it.

```python
class PersistentTimestampInvalid(BadRequest)
```

## `PhoneNumberCanBeRequestedInPrivateChatsOnly`

Error (tgforge.errors). `error_code` 400 with a description containing “phone number can be requested in private chats only”: Telegram sends “Bad Request: phone number can be requested in private chats only” (the error catalogue).

What to do: A reply keyboard button with request_contact was sent to a group, a supergroup or a channel's direct messages chat: such buttons work only in private chats with the bot, so send that keyboard to a private chat, or leave request_contact out.

```python
class PhoneNumberCanBeRequestedInPrivateChatsOnly(BadRequest)
```

## `PhoneNumberMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “phone number must be encoded in utf-8”: Telegram sends “Bad Request: phone number must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the phone_number of a contact: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class PhoneNumberMustBeEncodedInUtf8(BadRequest)
```

## `PhotoCantBeDeleted`

Error (tgforge.errors). `error_code` 400 with a description containing “photo can't be deleted”: Telegram sends “Bad Request: photo can't be deleted” (the error catalogue).

What to do: Telegram removed no profile photo when asked to delete one: check the current photos with get_user_profile_photos, and remove again only if there still is one.

```python
class PhotoCantBeDeleted(BadRequest)
```

## `PhotoExtInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “photo_ext_invalid”: Telegram sends “Bad Request: PHOTO_EXT_INVALID” (the error catalogue).

What to do: Telegram's servers refused the photo's file extension: send a photo whose URL or InputFile filename ends in .jpg, .jpeg, .gif, .png, .tif or .bmp, or send any other file with send_document.

```python
class PhotoExtInvalid(BadRequest)
```

## `PhotoHasUnsupportedExtension`

Error (tgforge.errors). `error_code` 400 with a description containing “photo has unsupported extension.

What to do: The photo's URL or file name must end in one of the extensions the message lists: use such a URL, or upload the image with InputFile(data, filename="photo.jpg").

```python
class PhotoHasUnsupportedExtension(BadRequest)
```

## `PhotoMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “photo must be non-empty”: Telegram sends “Bad Request: photo must be non-empty” (the error catalogue).

What to do: tdlib got the photo with no file in it; the Bot API server rejects a missing or empty photo itself ("there is no photo in the request"), also in the media of an InputMedia, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class PhotoMustBeNonEmpty(BadRequest)
```

## `PollCanBeRequestedInPrivateChatsOnly`

Error (tgforge.errors). `error_code` 400 with a description containing “poll can be requested in private chats only”: Telegram sends “Bad Request: poll can be requested in private chats only” (the error catalogue).

What to do: A reply keyboard button with request_poll was sent to a group, a supergroup or a channel's direct messages chat: such buttons work only in private chats with the bot, so send that keyboard to a private chat, or leave request_poll out.

```python
class PollCanBeRequestedInPrivateChatsOnly(BadRequest)
```

## `PollCantBeStopped`

Error (tgforge.errors). `error_code` 400 with a description containing “poll can't be stopped”: Telegram sends “Bad Request: poll can't be stopped” (the error catalogue).

What to do: The poll is not one the bot may stop: stop_poll works on polls the bot sent itself, or, with business_connection_id, on polls sent on behalf of that business account.

```python
class PollCantBeStopped(BadRequest)
```

## `PollCantHaveMoreThan`

Error (tgforge.errors). `error_code` 400 with a description containing “poll can't have more than”: Telegram sends “Bad Request: poll can't have more than … options” (the error catalogue).

What to do: send_poll's options list is longer than the limit in the message (the Bot API documents 1-12 options): drop options, or split the question into two polls.

```python
class PollCantHaveMoreThan(BadRequest)
```

## `PollHasAlreadyBeenClosed`

Error (tgforge.errors). `error_code` 400 with a description containing “poll has already been closed”: Telegram sends “Bad Request: poll has already been closed” (the error catalogue).

What to do: The poll is closed already (stopped before, closed by open_period or close_date, or sent with is_closed=True): nothing is left to stop, so this can be ignored.

```python
class PollHasAlreadyBeenClosed(BadRequest)
```

## `PollMustHaveAtLeastOneAnswerOption`

Error (tgforge.errors). `error_code` 400 with a description containing “poll must have at least one answer option”: Telegram sends “Bad Request: poll must have at least one answer option” (the error catalogue).

What to do: send_poll's options is empty: give 1-12 InputPollOption items, each with a text of 1-100 characters.

```python
class PollMustHaveAtLeastOneAnswerOption(BadRequest)
```

## `PollOptionLinkMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “poll option link must be non-empty”: Telegram sends “Bad Request: poll option link must be non-empty” (the error catalogue).

What to do: The InputMediaLink of a poll option has an empty url: give it the HTTP URL to show, or leave the option's media out.

```python
class PollOptionLinkMustBeNonEmpty(BadRequest)
```

## `PollOptionMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “poll option must be non-empty”: Telegram sends “Bad Request: poll option must be non-empty” (the error catalogue).

What to do: An option of send_poll reached Telegram without content: make every item of options an InputPollOption with a text of 1-100 characters, never None.

```python
class PollOptionMustBeNonEmpty(BadRequest)
```

## `PollOptionsLengthMustNotExceed`

Error (tgforge.errors). `error_code` 400 with a description containing “poll options length must not exceed”: Telegram sends “Bad Request: poll options length must not exceed …” (the error catalogue).

What to do: An InputPollOption.text is longer than the limit in the message (1-100 characters): shorten the option, and put the details into the question or the poll's description.

```python
class PollOptionsLengthMustNotExceed(BadRequest)
```

## `PollQuestionLengthMustNotExceed`

Error (tgforge.errors). `error_code` 400 with a description containing “poll question length must not exceed”: Telegram sends “Bad Request: poll question length must not exceed …” (the error catalogue).

What to do: send_poll's question is longer than the limit in the message (1-300 characters): shorten it, and put the rest into description (0-1024 characters).

```python
class PollQuestionLengthMustNotExceed(BadRequest)
```

## `PollTypeMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “poll type must be non-empty”: Telegram sends “Bad Request: poll type must be non-empty” (the error catalogue).

What to do: The poll reached Telegram without a type: pass type="regular" or type="quiz" to send_poll, or leave type out for a regular poll.

```python
class PollTypeMustBeNonEmpty(BadRequest)
```

## `PollVotersCanBeRestrictedOnlyInChannelChats`

Error (tgforge.errors). `error_code` 400 with a description containing “poll voters can be restricted only in channel chats”: Telegram sends “Bad Request: poll voters can be restricted only in channel chats” (the error catalogue).

What to do: send_poll got country_codes for a chat that is not a channel: voters can be limited by country in channel chats only, so leave country_codes out elsewhere.

```python
class PollVotersCanBeRestrictedOnlyInChannelChats(BadRequest)
```

## `PollsCantBeSentToChannelDirectMessagesChats`

Error (tgforge.errors). `error_code` 400 with a description containing “polls can't be sent to channel direct messages chats”: Telegram sends “Bad Request: polls can't be sent to channel direct messages chats” (the error catalogue).

What to do: A channel's direct messages chat (Chat.is_direct_messages) takes no polls: send_poll got its chat_id, or forward_message(s) or copy_message(s) would put a poll there; send the poll to another chat.

```python
class PollsCantBeSentToChannelDirectMessagesChats(BadRequest)
```

## `PollsCantBeSentToPrivateChat`

Error (tgforge.errors). `error_code` 400 with a description containing “polls can't be sent to the private chat”: Telegram sends “Bad Request: polls can't be sent to the private chat” (the error catalogue).

What to do: tdlib refuses polls a user account sends to another user's private chat; bots may send polls to private chats, so a bot doesn't get this from the standard Bot API server; ask the operator of the one in use.

```python
class PollsCantBeSentToPrivateChat(BadRequest)
```

## `PostalCodeMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “postal code must be encoded in utf-8”: Telegram sends “Bad Request: postal code must be encoded in UTF-8” (the error catalogue).

What to do: tdlib checks the postal code of an address only in what a user sends (order info for a payment, a Telegram Passport address); no Bot API method sends an address, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class PostalCodeMustBeEncodedInUtf8(BadRequest)
```

## `PremiumAccountRequired`

Error (tgforge.errors). `error_code` 400 with a description containing “premium_account_required”: Telegram sends “Bad Request: PREMIUM_ACCOUNT_REQUIRED” (the error catalogue).

What to do: Telegram's code for an action that only a Telegram Premium account may take (PREMIUM_ACCOUNT_REQUIRED), which tdlib knows from posting stories: the account the request acts for lacks Telegram Premium, which the bot can't change, so leave the action out for that account.

```python
class PremiumAccountRequired(BadRequest)
```

## `PricePartLabelMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “price part label must be encoded in utf-8”: Telegram sends “Bad Request: price part label must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the label of a LabeledPrice: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class PricePartLabelMustBeEncodedInUtf8(BadRequest)
```

## `PricePartMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “price part must be non-empty”: Telegram sends “Bad Request: price part must be non-empty” (the error catalogue).

What to do: tdlib got an empty item in the prices of an invoice or a shipping option; the Bot API server builds every LabeledPrice it accepts (and answers a malformed one itself), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class PricePartMustBeNonEmpty(BadRequest)
```

## `PriorityMustBeBetween1And32`

Error (tgforge.errors). `error_code` 400 with a description containing “priority must be between 1 and 32”: Telegram sends “Bad Request: priority must be between 1 and 32” (the error catalogue).

What to do: Only a tdlib file download or upload with a priority out of 1-32 gives this; the Bot API server sets the priority itself (no method takes one), so a bot sees it only from a modified Bot API server; ask its operator.

```python
class PriorityMustBeBetween1And32(BadRequest)
```

## `ProfileTabMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “profile tab must be non-empty”: Telegram sends “Bad Request: profile tab must be non-empty” (the error catalogue).

What to do: tdlib got no profile tab where it needs one; the Bot API's methods never set a chat's profile tabs: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class ProfileTabMustBeNonEmpty(BadRequest)
```

## `QueryIsTooOld`

Error (tgforge.errors). `error_code` 400 with a description containing “query is too old”.

What to do: The callback or inline query was answered too late or more than once: answer it right away, before any slow work, and only once.

```python
class QueryIsTooOld(BadRequest)
```

## `QuoteTextInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “quote_text_invalid”: Telegram sends “Bad Request: QUOTE_TEXT_INVALID” (the error catalogue).

What to do: reply_parameters.quote is not part of the message replied to: copy it exactly from that message's text (as shown, after entity parsing), with quote_position as its UTF-16 offset.

```python
class QuoteTextInvalid(BadRequest)
```

## `ReactionSenderNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “reaction sender not found”: Telegram sends “Bad Request: reaction sender not found” (the error catalogue).

What to do: The user_id or actor_chat_id of delete_message_reaction or delete_all_message_reactions names a user or chat tdlib does not know: take it from the user or actor_chat of the message_reaction update that reported it.

```python
class ReactionSenderNotFound(BadRequest)
```

## `ReceiveEntityWithIncorrectLength`

Error (tgforge.errors). `error_code` 400 with a description containing “receive an entity with incorrect length”: Telegram sends “Bad Request: receive an entity with incorrect length …” (the error catalogue).

What to do: An entity of entities= has a negative length, or one over 1000000: give each entity its length in UTF-16 code units, within the text.

```python
class ReceiveEntityWithIncorrectLength(BadRequest)
```

## `ReceiveEntityWithIncorrectOffset`

Error (tgforge.errors). `error_code` 400 with a description containing “receive an entity with incorrect offset”: Telegram sends “Bad Request: receive an entity with incorrect offset …” (the error catalogue).

What to do: An entity of entities= has a negative offset, or one over 1000000: offsets count UTF-16 code units from the start of the text, the first character being 0.

```python
class ReceiveEntityWithIncorrectOffset(BadRequest)
```

## `ReferenceNameMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “reference name must be encoded in utf-8”: Telegram sends “Bad Request: reference name must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in a reference name (RichTextReference.name or RichTextReferenceLink.reference_name): the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class ReferenceNameMustBeEncodedInUtf8(BadRequest)
```

## `RemoteFileIdentifierMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “remote file identifier must be non-empty”: Telegram sends “Bad Request: remote file identifier must be non-empty” (the error catalogue).

What to do: An empty str was given as a file_id: pass the file_id of a file from an update, or upload the file with InputFile.

```python
class RemoteFileIdentifierMustBeNonEmpty(BadRequest)
```

## `RepeatedScheduledMessagesArentSupported`

Error (tgforge.errors). `error_code` 400 with a description containing “repeated scheduled messages aren't supported”: Telegram sends “Bad Request: repeated scheduled messages aren't supported” (the error catalogue).

What to do: Repeating scheduled messages are not supported for this chat or sender: send every occurrence yourself from a periodic job.

```python
class RepeatedScheduledMessagesArentSupported(BadRequest)
```

## `ReplyMarkupInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “reply_markup_invalid”: Telegram sends “Bad Request: REPLY_MARKUP_INVALID” (the error catalogue).

What to do: Telegram's servers rejected reply_markup (REPLY_MARKUP_INVALID): an empty keyboard or row, or a button this chat or method cannot have (request_contact in a group, a reply keyboard on an inline message); check every button.

```python
class ReplyMarkupInvalid(BadRequest)
```

## `ReplyMarkupIsTooLong`

Error (tgforge.errors). `error_code` 400 with a description containing “reply markup is too long”: Telegram sends “Bad Request: reply markup is too long” (the error catalogue).

What to do: The keyboard exceeds the size Telegram accepts for reply_markup: use fewer buttons and shorter texts and callback_data, or show it in pages with pagination().

```python
class ReplyMarkupIsTooLong(BadRequest)
```

## `ReplyMessageNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “message to be replied not found”.

What to do: The message to reply to was deleted or is in another chat: check reply_parameters, or set allow_sending_without_reply=True to send anyway.

```python
class ReplyMessageNotFound(BadRequest)
```

## `ReplyToMonoforumPeerInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “reply_to_monoforum_peer_invalid”: Telegram sends “Bad Request: REPLY_TO_MONOFORUM_PEER_INVALID” (the error catalogue).

What to do: The replied message belongs to another topic of the channel's direct messages chat: reply only to messages of the same direct_messages_topic_id, or leave reply_parameters out.

```python
class ReplyToMonoforumPeerInvalid(BadRequest)
```

## `ResultIsFalse`

Error (tgforge.errors). `error_code` 400 with a description containing “result is false”: Telegram sends “Bad Request: result is false” (the error catalogue).

What to do: Telegram's servers answered false to reordering the pinned chats or the installed sticker sets, actions of a user account; tdlib refuses them to bots and never passes this answer on to a request, so the Bot API never returns it.

```python
class ResultIsFalse(BadRequest)
```

## `RichTextEmailAddressMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “rich text email address must be encoded in utf-8”: Telegram sends “Bad Request: rich text email address must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in RichTextEmailAddress.email_address: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class RichTextEmailAddressMustBeEncodedInUtf8(BadRequest)
```

## `RichTextMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “rich text must be encoded in utf-8”: Telegram sends “Bad Request: rich text must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in a plain-text part of a RichText of the rich message: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class RichTextMustBeEncodedInUtf8(BadRequest)
```

## `RichTextPhoneNumberMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “rich text phone number must be encoded in utf-8”: Telegram sends “Bad Request: rich text phone number must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in RichTextPhoneNumber.phone_number: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class RichTextPhoneNumberMustBeEncodedInUtf8(BadRequest)
```

## `RichTextUrlMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “rich text url must be encoded in utf-8”: Telegram sends “Bad Request: rich text URL must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in RichTextUrl.url: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class RichTextUrlMustBeEncodedInUtf8(BadRequest)
```

## `RightsNotModified`

Error (tgforge.errors). `error_code` 400 with a description containing “rights_not_modified”: Telegram sends “Bad Request: RIGHTS_NOT_MODIFIED” (the error catalogue).

What to do: Telegram's code for administrator rights that are already set (RIGHTS_NOT_MODIFIED); tdlib answers set_my_default_administrator_rights with success in that case, so the Bot API is not known to return it. If a method does, the rights it would set are already in place: nothing needs changing.

```python
class RightsNotModified(BadRequest)
```

## `SaveDraftFailed`

Error (tgforge.errors). `error_code` 400 with a description containing “save draft failed”: Telegram sends “Bad Request: save draft failed” (the error catalogue).

What to do: Telegram's servers did not save the draft: if it came from send_message_draft or send_rich_message_draft, skip that update of the preview (a draft is temporary anyway) and send the final message as usual.

```python
class SaveDraftFailed(BadRequest)
```

## `ScheduleTooMuch`

Error (tgforge.errors). `error_code` 400 with a description containing “schedule_too_much”: Telegram sends “Bad Request: SCHEDULE_TOO_MUCH” (the error catalogue).

What to do: The chat already holds as many scheduled messages as Telegram allows (SCHEDULE_TOO_MUCH): let some go out or delete them before scheduling more.

```python
class ScheduleTooMuch(BadRequest)
```

## `ScheduledMessageCantBePinned`

Error (tgforge.errors). `error_code` 400 with a description containing “scheduled message can't be pinned”: Telegram sends “Bad Request: scheduled message can't be pinned” (the error catalogue).

What to do: tdlib got a scheduled message's id to pin; the Bot API server passes every message_id of pin_chat_message as a sent message's id, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class ScheduledMessageCantBePinned(BadRequest)
```

## `SecretTokenContainsIllegalCharacters`

Error (tgforge.errors). `error_code` 400 with a description containing “secret token contains illegal characters”: Telegram sends “Bad Request: secret token contains illegal characters” (the error catalogue).

What to do: secret_token of set_webhook may contain only A-Z, a-z, 0-9, _ and -: make one with secrets.token_urlsafe(), or encode other data with base64.urlsafe_b64encode and the trailing "=" stripped.

```python
class SecretTokenContainsIllegalCharacters(BadRequest)
```

## `SecretTokenIsTooLong`

Error (tgforge.errors). `error_code` 400 with a description containing “secret token is too long”: Telegram sends “Bad Request: secret token is too long” (the error catalogue).

What to do: secret_token of set_webhook is longer than 256 bytes: use 1-256 of the characters A-Z, a-z, 0-9, _ and -, e.g. secrets.token_urlsafe(32).

```python
class SecretTokenIsTooLong(BadRequest)
```

## `SendAsPeerInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “send_as_peer_invalid”: Telegram sends “Bad Request: SEND_AS_PEER_INVALID” (the error catalogue).

What to do: The identity the message is sent as (SEND_AS_PEER_INVALID) may not post in this chat: a bot posts as itself, or as the channel in a channel, so drop any other sender.

```python
class SendAsPeerInvalid(BadRequest)
```

## `SendDateIsTooFarInFuture`

Error (tgforge.errors). `error_code` 400 with a description containing “send date is too far in the future”: Telegram sends “Bad Request: send date is too far in the future” (the error catalogue).

What to do: The send date lies further ahead than Telegram keeps scheduled messages: choose a nearer date, or hold the message in your own queue until closer to the time.

```python
class SendDateIsTooFarInFuture(BadRequest)
```

## `SenderChatIdIsEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “sender_chat_id is empty”: Telegram sends “Bad Request: sender_chat_id is empty” (the error catalogue).

What to do: ban_chat_sender_chat or unban_chat_sender_chat had no sender_chat_id, or an empty one: pass the id of the channel or group to ban or unban, an int as the sender_chat of its message gave it.

```python
class SenderChatIdIsEmpty(BadRequest)
```

## `SenderChatIdIsNotValidInteger`

Error (tgforge.errors). `error_code` 400 with a description containing “sender_chat_id is not a valid integer”: Telegram sends “Bad Request: sender_chat_id is not a valid Integer” (the error catalogue).

What to do: The sender_chat_id of ban_chat_sender_chat or unban_chat_sender_chat is not an integer: pass the channel's or group's id as an int (such as message.sender_chat.id), never a "@username".

```python
class SenderChatIdIsNotValidInteger(BadRequest)
```

## `SenderChatMustBeSupergroupOrChannel`

Error (tgforge.errors). `error_code` 400 with a description containing “sender chat must be a supergroup or channel”: Telegram sends “Bad Request: sender chat must be a supergroup or channel” (the error catalogue).

What to do: tdlib got a local message whose sender chat is neither a supergroup nor a channel; the Bot API's methods never add local messages: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class SenderChatMustBeSupergroupOrChannel(BadRequest)
```

## `SendingOfInternalDatabaseFilesIsForbidden`

Error (tgforge.errors). `error_code` 400 with a description containing “sending of internal database files is forbidden”: Telegram sends “Bad Request: sending of internal database files is forbidden” (the error catalogue).

What to do: The file:// URI given to the local Bot API server names one of the server's own database files, which it never uploads: copy the file you meant to send out of the server's working directory, or upload it with InputFile.

```python
class SendingOfInternalDatabaseFilesIsForbidden(BadRequest)
```

## `SentMessageContentMustBeExplicitlySpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “sent message content must be explicitly specified”: Telegram sends “Bad Request: sent message content must be explicitly specified” (the error catalogue).

What to do: tdlib raises this for an inline query result without media whose message was left to be its media, but its earlier checks never let such a result through (its message is then built only from an InputMessageContent), so the Bot API never returns it.

```python
class SentMessageContentMustBeExplicitlySpecified(BadRequest)
```
