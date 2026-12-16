# Errors (3)

## `CantParseSuggestedTipAmountsJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse suggested_tip_amounts json object”: Telegram sends “Bad Request: can't parse suggested_tip_amounts JSON object” (the error catalogue).

What to do: suggested_tip_amounts of send_invoice or create_invoice_link is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of int amounts in the smallest units of the currency.

```python
class CantParseSuggestedTipAmountsJsonObject(BadRequest)
```

## `CantPromoteChatsToChatAdministrators`

Error (tgforge.errors). `error_code` 400 with a description containing “can't promote chats to chat administrators”: Telegram sends “Bad Request: can't promote chats to chat administrators” (the error catalogue).

What to do: tdlib was asked to make a chat (a channel) an administrator; promote_chat_member takes a user_id only, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class CantPromoteChatsToChatAdministrators(BadRequest)
```

## `CantPromoteMembersInChat`

Error (tgforge.errors). `error_code` 400 with a description containing “can't promote members in the chat”: Telegram sends “Bad Request: can't promote members in the chat” (the error catalogue).

What to do: Telegram doesn't let members of this chat be promoted, whatever the bot's rights: promote_chat_member works in supergroups and channels; a channel's direct messages chat (Chat.is_direct_messages) takes its administrators from its parent channel.

```python
class CantPromoteMembersInChat(BadRequest)
```

## `CantPromoteOrDemoteSelf`

Error (tgforge.errors). `error_code` 400 with a description containing “can't promote or demote self”: Telegram sends “Bad Request: can't promote or demote self” (the error catalogue).

What to do: tdlib was asked to change the bot's own administrator status in a basic group; the Bot API server stops such requests itself first, and tdlib checks for the group creator's rights, which a bot never has, before this, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class CantPromoteOrDemoteSelf(BadRequest)
```

## `CantPromoteSelf`

Error (tgforge.errors). `error_code` 400 with a description containing “can't promote self”: Telegram sends “Bad Request: can't promote self” (the error catalogue).

What to do: promote_chat_member got the bot's own user_id with a right set: a bot can't promote itself; the chat's owner, or an administrator with can_promote_members, gives the bot its rights.

```python
class CantPromoteSelf(BadRequest)
```

## `CantRemoveChatOwner`

Error (tgforge.errors). `error_code` 400 with a description containing “can't remove chat owner”: Telegram sends “Bad Request: can't remove chat owner” (the error catalogue).

What to do: The request would take the owner status away (promote_chat_member, restrict_chat_member, ban_chat_member or unban_chat_member got the owner's user_id): the owner stays the owner; skip a user whose get_chat_member status is ChatMemberOwner.

```python
class CantRemoveChatOwner(BadRequest)
```

## `CantReplaceVideoStartTimestamp`

Error (tgforge.errors). `error_code` 400 with a description containing “can't replace video start timestamp”: Telegram sends “Bad Request: can't replace video start timestamp” (the error catalogue).

What to do: tdlib got a copied message with a new video start timestamp as an album item or as the new media of an edit; the Bot API server sends the video_start_timestamp of copy_message and forward_message only with a single message, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class CantReplaceVideoStartTimestamp(BadRequest)
```

## `CantRestrictChat`

Error (tgforge.errors). `error_code` 400 with a description containing “can't restrict the chat”: Telegram sends “Bad Request: can't restrict the chat” (the error catalogue).

What to do: ban_chat_sender_chat or unban_chat_sender_chat got a basic group's chat_id as sender_chat_id: a basic group can't be banned or unbanned as a sender chat; pass the chat_id of a channel or a supergroup.

```python
class CantRestrictChat(BadRequest)
```

## `CantRestrictMembersInChatUsersMustBeBannedInCorrespondingChannelChat`

Error (tgforge.errors). `error_code` 400 with a description containing “can't restrict members in the chat; users must be banned in the corresponding channel chat”: Telegram sends “Bad Request: can't restrict members in the chat; users must be banned in the corresponding channel chat” (the error catalogue).

What to do: A member method got the chat_id of a channel's direct messages chat (Chat.is_direct_messages), whose members can't be restricted there: ban the user in its parent channel (ChatFullInfo.parent_chat) instead.

```python
class CantRestrictMembersInChatUsersMustBeBannedInCorrespondingChannelChat(BadRequest)
```

## `CantRestrictSelf`

Error (tgforge.errors). `error_code` 400 with a description containing “can't restrict self”: Telegram sends “Bad Request: can't restrict self” (the error catalogue).

What to do: restrict_chat_member or ban_chat_member got the bot's own user_id: a bot can't restrict or ban itself; pass another member's user_id (leave_chat makes the bot leave the chat).

```python
class CantRestrictSelf(BadRequest)
```

## `CantRestrictUsersInBasicGroupChats`

Error (tgforge.errors). `error_code` 400 with a description containing “can't restrict users in basic group chats”: Telegram sends “Bad Request: can't restrict users in basic group chats” (the error catalogue).

What to do: tdlib was asked to restrict a member of a basic group, which has no member restrictions; restrict_chat_member works in supergroups only and the Bot API server answers other chats itself first, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class CantRestrictUsersInBasicGroupChats(BadRequest)
```

## `CantReturnToKickedFromChat`

Error (tgforge.errors). `error_code` 400 with a description containing “can't return to kicked from chat”: Telegram sends “Bad Request: can't return to kicked from chat” (the error catalogue).

What to do: tdlib was asked to join a chat the account was banned from; a bot never joins a chat by itself (an administrator unbans it and adds it back), so the Bot API's methods never cause this: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class CantReturnToKickedFromChat(BadRequest)
```

## `CantScheduleMessagesInChannelDirectMessagesChats`

Error (tgforge.errors). `error_code` 400 with a description containing “can't schedule messages in channel direct messages chats”: Telegram sends “Bad Request: can't schedule messages in channel direct messages chats” (the error catalogue).

What to do: Messages to a channel's direct messages chat cannot be scheduled: send them at once, with direct_messages_topic_id naming the topic.

```python
class CantScheduleMessagesInChannelDirectMessagesChats(BadRequest)
```

## `CantSchedulePaidMessages`

Error (tgforge.errors). `error_code` 400 with a description containing “can't schedule paid messages”: Telegram sends “Bad Request: can't schedule paid messages” (the error catalogue).

What to do: A message that costs Stars to send cannot be scheduled: send it when it is due, paying its price then.

```python
class CantSchedulePaidMessages(BadRequest)
```

## `CantScheduledTillOnlineMessagesInChatWithSelf`

Error (tgforge.errors). `error_code` 400 with a description containing “can't scheduled till online messages in chat with self”: Telegram sends “Bad Request: can't scheduled till online messages in chat with self” (the error catalogue).

What to do: "Send when online" has no meaning in a chat with oneself, and bots cannot schedule anyway: drop the scheduling and send the message directly.

```python
class CantScheduledTillOnlineMessagesInChatWithSelf(BadRequest)
```

## `CantSendEmojiStickersInMessages`

Error (tgforge.errors). `error_code` 400 with a description containing “can't send emoji stickers in messages”: Telegram sends “Bad Request: can't send emoji stickers in messages” (the error catalogue).

What to do: The sticker given to send_sticker is a custom emoji sticker (Sticker.type "custom_emoji"), which can't be sent as a message of its own: send a regular or mask sticker instead.

```python
class CantSendEmojiStickersInMessages(BadRequest)
```

## `CantSendEncryptedFile`

Error (tgforge.errors). `error_code` 400 with a description containing “can't send encrypted file”: Telegram sends “Bad Request: can't send encrypted file” (the error catalogue).

What to do: tdlib refused an encrypted file (of a secret chat or of Telegram Passport) as an inline query result; tdlib refuses the file_id of such a file earlier, for its file type, so this text isn't expected from the Bot API: pass the file_id of a file the bot got in a Message or uploaded itself.

```python
class CantSendEncryptedFile(BadRequest)
```

## `CantSendMessageWithoutContent`

Error (tgforge.errors). `error_code` 400 with a description containing “can't send message without content”: Telegram sends “Bad Request: can't send message without content” (the error catalogue).

What to do: The send request carried no content at all: fill the method's content parameter (the text of send_message, the file of send_photo, ...) with a real value, not None.

```python
class CantSendMessageWithoutContent(BadRequest)
```

## `CantSendScheduledLiveLocationMessages`

Error (tgforge.errors). `error_code` 400 with a description containing “can't send scheduled live location messages”: Telegram sends “Bad Request: can't send scheduled live location messages” (the error catalogue).

What to do: A live location cannot be scheduled: send it when sharing should start, with live_period, then move it with edit_message_live_location.

```python
class CantSendScheduledLiveLocationMessages(BadRequest)
```

## `CantSendScheduledSelfDestructingMessages`

Error (tgforge.errors). `error_code` 400 with a description containing “can't send scheduled self-destructing messages”: Telegram sends “Bad Request: can't send scheduled self-destructing messages” (the error catalogue).

What to do: A self-destructing (view-once or timed) message cannot be scheduled: send it at the moment it is meant to be viewed.

```python
class CantSendScheduledSelfDestructingMessages(BadRequest)
```

## `CantSendSuggestedPostsWithMethod`

Error (tgforge.errors). `error_code` 400 with a description containing “can't send suggested posts with the method”: Telegram sends “Bad Request: can't send suggested posts with the method” (the error catalogue).

What to do: suggested_post_parameters reached a method that cannot send a suggested post: pass it only to the methods that document it (send_message, send_photo, copy_message, forward_message, ...).

```python
class CantSendSuggestedPostsWithMethod(BadRequest)
```

## `CantSendToBots`

Error (tgforge.errors). `error_code` 403 with a description containing “bot can't send messages to”.

What to do: Bots cannot message other bots: skip chat ids of bots (User.is_bot) when sending.

```python
class CantSendToBots(Forbidden)
```

## `CantSendWebFile`

Error (tgforge.errors). `error_code` 400 with a description containing “can't send web file”: Telegram sends “Bad Request: can't send web file” (the error catalogue).

What to do: The file_id of an inline query result names a web file, one Telegram only links to by its URL, which can't be sent by file_id: give the URL in the result's URL field (photo_url, document_url, …) or the file_id of a file stored on Telegram's servers.

```python
class CantSendWebFile(BadRequest)
```

## `CantSendWidgetsAsBusiness`

Error (tgforge.errors). `error_code` 400 with a description containing “can't send widgets as business”: Telegram sends “Bad Request: can't send widgets as business” (the error catalogue).

What to do: send_widget or send_shared_widget got a business_connection_id, which neither method documents: widgets can't be sent on behalf of a business account, so send them without business_connection_id.

```python
class CantSendWidgetsAsBusiness(BadRequest)
```

## `CantSetSupergroupStickerSet`

Error (tgforge.errors). `error_code` 400 with a description containing “can't set supergroup sticker set”: Telegram sends “Bad Request: can't set supergroup sticker set” (the error catalogue).

What to do: Telegram doesn't let this supergroup have a group sticker set now: call set_chat_sticker_set only when can_set_sticker_set of the chat's ChatFullInfo (get_chat) is True.

```python
class CantSetSupergroupStickerSet(BadRequest)
```

## `CantUnpinAllMessages`

Error (tgforge.errors). `error_code` 400 with a description containing “can't unpin all messages”: Telegram sends “Bad Request: can't unpin all messages” (the error catalogue).

What to do: Telegram refused to unpin every message of this chat or topic at once: unpin them one by one with unpin_chat_message and a message_id, after checking that the bot may pin messages there.

```python
class CantUnpinAllMessages(BadRequest)
```

## `CantUnrestrictSelf`

Error (tgforge.errors). `error_code` 400 with a description containing “can't unrestrict self”: Telegram sends “Bad Request: can't unrestrict self” (the error catalogue).

What to do: restrict_chat_member got the bot's own user_id with permissions that would lift its own restrictions: a bot can't unrestrict itself; an administrator of the chat changes the bot's permissions.

```python
class CantUnrestrictSelf(BadRequest)
```

## `CantUpdatePinnedMessage`

Error (tgforge.errors). `error_code` 400 with a description containing “can't update pinned message”: Telegram sends “Bad Request: can't update pinned message” (the error catalogue).

What to do: tdlib could not reach chat_id when pinning or unpinning the message (the bot was removed, or the chat became inaccessible meanwhile): check that the bot is still in the chat, then retry.

```python
class CantUpdatePinnedMessage(BadRequest)
```

## `CantUploadAudioFileEmptyFile`

Error (tgforge.errors). `error_code` 400 with a description containing “can't upload audio file: empty file”: Telegram sends “Bad Request: can't upload audio file: empty file” (the error catalogue).

What to do: Telegram found the uploaded audio file empty: check that the file or bytes you pass as InputFile hold the audio, and seek(0) a stream that was read before.

```python
class CantUploadAudioFileEmptyFile(BadRequest)
```

## `CantUploadAudioFileWrongFileType`

Error (tgforge.errors). `error_code` 400 with a description containing “can't upload audio file: wrong file type”: Telegram sends “Bad Request: can't upload audio file: wrong file type” (the error catalogue).

What to do: Telegram found the uploaded file not to be an audio file: send an audio file (such as MP3 or M4A) here, and a file of another kind with send_document.

```python
class CantUploadAudioFileWrongFileType(BadRequest)
```

## `CantUploadStickerFileEmptyFile`

Error (tgforge.errors). `error_code` 400 with a description containing “can't upload sticker file: empty file”: Telegram sends “Bad Request: can't upload sticker file: empty file” (the error catalogue).

What to do: Telegram's servers answered the upload of a sticker file (upload_sticker_file, a new file of an InputSticker or a set thumbnail) with an empty document instead of the file: check that the file, or what its URL serves, is a sticker file of the format given.

```python
class CantUploadStickerFileEmptyFile(BadRequest)
```

## `CantUploadStickerFileWrongFileType`

Error (tgforge.errors). `error_code` 400 with a description containing “can't upload sticker file: wrong file type”: Telegram sends “Bad Request: can't upload sticker file: wrong file type” (the error catalogue).

What to do: Telegram's servers answered the upload of a sticker file (upload_sticker_file, a new file of an InputSticker or a set thumbnail) with media other than a document: check that the file, or what its URL serves, is a sticker file of the format given.

```python
class CantUploadStickerFileWrongFileType(BadRequest)
```

## `CantUseAction`

Error (tgforge.errors). `error_code` 400 with a description containing “can't use the action”: Telegram sends “Bad Request: can't use the action” (the error catalogue).

What to do: tdlib refused to send the "speaking in a voice chat" action on behalf of a business account; send_chat_action never sends that action (no Bot API action maps to it), so the Bot API never returns it.

```python
class CantUseAction(BadRequest)
```

## `CantUseCallbackWithPasswordInlineButton`

Error (tgforge.errors). `error_code` 400 with a description containing “can't use callbackwithpassword inline button”: Telegram sends “Bad Request: can't use CallbackWithPassword inline button” (the error catalogue).

What to do: tdlib got an inline keyboard button of the kind that asks for the user's password before the callback query; the Bot API server never builds such a button from an InlineKeyboardButton, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class CantUseCallbackWithPasswordInlineButton(BadRequest)
```

## `CantUseEmptyStartParameter`

Error (tgforge.errors). `error_code` 400 with a description containing “can't use empty start_parameter”: Telegram sends “Bad Request: can't use empty start_parameter” (the error catalogue).

What to do: The InlineQueryResultsButton of answer_inline_query has an empty start_parameter: pass 1-64 characters, only A-Z, a-z, 0-9, _ and -, or a web_app instead.

```python
class CantUseEmptyStartParameter(BadRequest)
```

## `CantUseEncryptedFile`

Error (tgforge.errors). `error_code` 400 with a description containing “can't use encrypted file”: Telegram sends “Bad Request: can't use encrypted file” (the error catalogue).

What to do: The file given is an encrypted one (of a secret chat or Telegram Passport), which can't be sent this way: pass the file_id of an ordinary file, or upload the decrypted file with InputFile.

```python
class CantUseEncryptedFile(BadRequest)
```

## `CantUseFileOfType`

Error (tgforge.errors). `error_code` 400 with a description containing “can't use file of type”: Telegram sends “Bad Request: can't use file of type … as …” (the error catalogue).

What to do: The file_id is of a kind the parameter does not take (both kinds are in the message; a photo can't be sent as a document, nor a video as a photo): send the file_id where its kind fits, or upload the file with InputFile.

```python
class CantUseFileOfType(BadRequest)
```

## `CantUseForwardedMessage`

Error (tgforge.errors). `error_code` 400 with a description containing “can't use forwarded message”: Telegram sends “Bad Request: can't use forwarded message” (the error catalogue).

What to do: tdlib got a forwarded message as content without a copy request, which the Bot API's own methods never send: send the content with copy_message or the matching send_* method.

```python
class CantUseForwardedMessage(BadRequest)
```

## `CantUseInputChatPhotoPrevious`

Error (tgforge.errors). `error_code` 400 with a description containing “can't use inputchatphotoprevious”: Telegram sends “Bad Request: can't use inputChatPhotoPrevious” (the error catalogue).

What to do: tdlib got a previous photo (inputChatPhotoPrevious) where it does not take one; the Bot API's methods send only new uploads as chat and profile photos, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class CantUseInputChatPhotoPrevious(BadRequest)
```

## `CantUseInputFileId`

Error (tgforge.errors). `error_code` 400 with a description containing “can't use inputfileid”: Telegram sends “Bad Request: can't use inputFileId” (the error catalogue).

What to do: Telegram needs a new upload here and was given a file it already holds by its local id, which the Bot API server never sends for a file_id (see CantUseInputFileRemote): pass the file's contents as InputFile.

```python
class CantUseInputFileId(BadRequest)
```

## `CantUseInputFileRemote`

Error (tgforge.errors). `error_code` 400 with a description containing “can't use inputfileremote”: Telegram sends “Bad Request: can't use inputFileRemote” (the error catalogue).

What to do: Telegram needs a new upload here and was given a file_id or an HTTP URL (both reach it as a remote file): download the file if needed and pass its contents as InputFile.

```python
class CantUseInputFileRemote(BadRequest)
```

## `CantUseMediaOfSpecifiedTypeInAlbum`

Error (tgforge.errors). `error_code` 400 with a description containing “can't use the media of the specified type in the album”: Telegram sends “Bad Request: can't use the media of the specified type in the album” (the error catalogue).

What to do: Telegram's servers refused one of the media as an item of an album: group photos, live photos and videos together, audio files only with audio files and documents only with documents, and send a file Telegram will not group as a message of its own.

```python
class CantUseMediaOfSpecifiedTypeInAlbum(BadRequest)
```

## `CantUseMessageEffectsInChat`

Error (tgforge.errors). `error_code` 400 with a description containing “can't use message effects in the chat”: Telegram sends “Bad Request: can't use message effects in the chat” (the error catalogue).

What to do: message_effect_id works in private chats only: leave it out when sending to groups, supergroups and channels.

```python
class CantUseMessageEffectsInChat(BadRequest)
```

## `CantUseMessageEffectsInMethod`

Error (tgforge.errors). `error_code` 400 with a description containing “can't use message effects in the method”: Telegram sends “Bad Request: can't use message effects in the method” (the error catalogue).

What to do: This method cannot attach a message effect (forwards and copies keep none of their own): send the content with a send_* method that takes message_effect_id, or drop the effect.

```python
class CantUseMessageEffectsInMethod(BadRequest)
```

## `CantUseSpecifiedScopeInPrivateChats`

Error (tgforge.errors). `error_code` 400 with a description containing “can't use specified scope in private chats”: Telegram sends “Bad Request: can't use specified scope in private chats” (the error catalogue).

What to do: A BotCommandScopeChatAdministrators or BotCommandScopeChatMember scope of set_my_commands, delete_my_commands or get_my_commands names a private chat, which has no administrators or members to pick: use BotCommandScopeChat for a private chat, or pass a group or supergroup.

```python
class CantUseSpecifiedScopeInPrivateChats(BadRequest)
```

## `CantUseStory`

Error (tgforge.errors). `error_code` 400 with a description containing “can't use the story”: Telegram sends “Bad Request: can't use the story” (the error catalogue).

What to do: tdlib refused the identifier of a story that is not sent yet where only a sent story's is allowed (reactions to stories, story albums), which only user accounts use; the Bot API's story methods don't reach this check, so no Bot API method is known to cause it.

```python
class CantUseStory(BadRequest)
```

## `CantUseWebFile`

Error (tgforge.errors). `error_code` 400 with a description containing “can't use a web file”: Telegram sends “Bad Request: can't use a web file” (the error catalogue).

What to do: A media file of a business message (a send or edit method with business_connection_id) is one Telegram keeps only as a link to a file on the web, which business messages can't send: send the file as a new upload instead.

```python
class CantUseWebFile(BadRequest)
```

## `CantUseWebFileAsAudio`

Error (tgforge.errors). `error_code` 400 with a description containing “can't use web file as an audio”: Telegram sends “Bad Request: can't use web file as an audio” (the error catalogue).

What to do: An HTTP URL was given as an audio file where Telegram needs one stored on its servers (send_audio itself takes URLs): upload with InputFile or pass a file_id.

```python
class CantUseWebFileAsAudio(BadRequest)
```

## `CantUseWebFileToCreateSticker`

Error (tgforge.errors). `error_code` 400 with a description containing “can't use web file to create a sticker”: Telegram sends “Bad Request: can't use web file to create a sticker” (the error catalogue).

What to do: The file_id given for a sticker (an InputSticker, or the thumbnail of set_sticker_set_thumbnail) is of a web file, one Telegram keeps only as a link to another site: upload the file as an InputFile, or pass the file_id of a document stored on Telegram's servers.

```python
class CantUseWebFileToCreateSticker(BadRequest)
```

## `CantUseWebPhotoAsPreview`

Error (tgforge.errors). `error_code` 400 with a description containing “can't use web photo as a preview”: Telegram sends “Bad Request: can't use web photo as a preview” (the error catalogue).

What to do: tdlib refused a media preview of a bot that is a file on the web; media previews are added only by user accounts (tdlib refuses a bot's request for them first), so the Bot API never returns it.

```python
class CantUseWebPhotoAsPreview(BadRequest)
```

## `CantUseWebPhotoAsProfilePhoto`

Error (tgforge.errors). `error_code` 400 with a description containing “can't use web photo as profile photo”: Telegram sends “Bad Request: can't use web photo as profile photo” (the error catalogue).

What to do: An HTTP URL was given as a chat or profile photo: set_chat_photo and the InputProfilePhoto types of set_my_profile_photo and set_business_account_profile_photo take only a new upload, so download the image and pass it as InputFile.

```python
class CantUseWebPhotoAsProfilePhoto(BadRequest)
```

## `CantUseWebPhotoAsStory`

Error (tgforge.errors). `error_code` 400 with a description containing “can't use web photo as a story”: Telegram sends “Bad Request: can't use web photo as a story” (the error catalogue).

What to do: tdlib got a story photo or video that is a file on the web; the Bot API server takes the content of post_story and edit_story only as a new upload, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class CantUseWebPhotoAsStory(BadRequest)
```

## `CaptionIsTooLong`

Error (tgforge.errors). `error_code` 400 with a description containing “message caption is too long”.

What to do: A caption is limited to 1024 characters after entity parsing: shorten it, or send the rest as a separate text message.

```python
class CaptionIsTooLong(BadRequest)
```

## `CertificateSizeIsTooBig`

Error (tgforge.errors). `error_code` 400 with a description containing “certificate size is too big”: Telegram sends “Bad Request: certificate size is too big (… bytes)” (the error catalogue).

What to do: The certificate uploaded to set_webhook is larger than 3 MB (3145728 bytes), the limit of the Bot API server: upload only the public key certificate (a PEM file of a few KB), or leave certificate out when the webhook's certificate is signed by a trusted authority.

```python
class CertificateSizeIsTooBig(BadRequest)
```

## `ChannelDirectMessagesTopicMustBeSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “channel direct messages topic must be specified”: Telegram sends “Bad Request: channel direct messages topic must be specified” (the error catalogue).

What to do: A message to a channel's direct messages chat needs direct_messages_topic_id, the topic (user) it goes to: take it from Message.direct_messages_topic.topic_id of that user's message.

```python
class ChannelDirectMessagesTopicMustBeSpecified(BadRequest)
```

## `ChannelInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “channel_invalid”: Telegram sends “Bad Request: CHANNEL_INVALID” (the error catalogue).

What to do: Telegram's servers did not accept the channel or supergroup of the request (CHANNEL_INVALID): the bot does not know it or it no longer exists; use a chat_id from an update of that chat.

```python
class ChannelInvalid(BadRequest)
```

## `ChannelMonoforumUnsupported`

Error (tgforge.errors). `error_code` 400 with a description containing “channel_monoforum_unsupported”: Telegram sends “Bad Request: CHANNEL_MONOFORUM_UNSUPPORTED” (the error catalogue).

What to do: Telegram's servers refused the request for a channel direct messages chat, which does not support it (CHANNEL_MONOFORUM_UNSUPPORTED): such a chat can't be used for this call.

```python
class ChannelMonoforumUnsupported(BadRequest)
```

## `ChannelPostCantHaveUserAsSender`

Error (tgforge.errors). `error_code` 400 with a description containing “channel post can't have user as a sender”: Telegram sends “Bad Request: channel post can't have user as a sender” (the error catalogue).

What to do: tdlib got a local channel post with a user as its sender; the Bot API's methods never add local messages: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class ChannelPostCantHaveUserAsSender(BadRequest)
```

## `ChannelPrivate`

Error (tgforge.errors). `error_code` 400 with a description containing “channel_private”: Telegram sends “Bad Request: CHANNEL_PRIVATE” (the error catalogue).

What to do: Telegram's servers say the channel or supergroup is private and the bot is not in it (CHANNEL_PRIVATE): it was never added, or was removed or banned; have the bot added back before calling methods for that chat.

```python
class ChannelPrivate(BadRequest)
```

## `ChannelPublicGroupNa`

Error (tgforge.errors). `error_code` 400 with a description containing “channel_public_group_na”: Telegram sends “Bad Request: CHANNEL_PUBLIC_GROUP_NA” (the error catalogue).

What to do: Telegram's servers say this channel or supergroup is not available (CHANNEL_PUBLIC_GROUP_NA): the bot can't use it, so stop calling methods for that chat.

```python
class ChannelPublicGroupNa(BadRequest)
```

## `ChatActionsCantBeSentToChannelDirectMessagesChats`

Error (tgforge.errors). `error_code` 400 with a description containing “chat actions can't be sent to channel direct messages chats”: Telegram sends “Bad Request: chat actions can't be sent to channel direct messages chats” (the error catalogue).

What to do: send_chat_action got the chat_id of a channel's direct messages chat (Chat.is_direct_messages), which takes no chat actions: skip the call for such a chat.

```python
class ChatActionsCantBeSentToChannelDirectMessagesChats(BadRequest)
```

## `ChatAdminRequired`

Error (tgforge.errors). `error_code` 400 with a description containing “chat_admin_required”.

What to do: This call needs the bot to be an administrator of the chat: promote it with the right the method's docs name.

```python
class ChatAdminRequired(BadRequest)
```

## `ChatCantBeJoinedExplicitlySendMessageInstead`

Error (tgforge.errors). `error_code` 400 with a description containing “the chat can't be joined explicitly; send a message instead”: Telegram sends “Bad Request: the chat can't be joined explicitly; send a message instead” (the error catalogue).

What to do: tdlib was asked to join a chat that is entered only by sending a message to it; a bot never joins a chat by itself (it is added), so the Bot API's methods never cause this: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class ChatCantBeJoinedExplicitlySendMessageInstead(BadRequest)
```

## `ChatCantHaveJoinRequests`

Error (tgforge.errors). `error_code` 400 with a description containing “the chat can't have join requests”: Telegram sends “Bad Request: the chat can't have join requests” (the error catalogue).

What to do: approve_chat_join_request or decline_chat_join_request got the chat_id of a chat that has no join requests, such as a private chat: pass ChatJoinRequest.chat.id from the chat_join_request update.

```python
class ChatCantHaveJoinRequests(BadRequest)
```

## `ChatCantHaveWelcomeMessages`

Error (tgforge.errors). `error_code` 400 with a description containing “chat can't have welcome messages”: Telegram sends “Bad Request: chat can't have welcome messages” (the error catalogue).

What to do: This chat can't have welcome messages (its type doesn't allow them), so a bot can't manage or send them there, whatever its can_send_welcome_messages right: leave welcome messages out for this chat.

```python
class ChatCantHaveWelcomeMessages(BadRequest)
```

## `ChatDescriptionIsNotModified`

Error (tgforge.errors). `error_code` 400 with a description containing “chat description is not modified”: Telegram sends “Bad Request: chat description is not modified” (the error catalogue).

What to do: set_chat_description got the description the chat already has (CHAT_ABOUT_NOT_MODIFIED): skip a call that would change nothing, or ignore this error.

```python
class ChatDescriptionIsNotModified(BadRequest)
```

## `ChatDoesntHaveThreads`

Error (tgforge.errors). `error_code` 400 with a description containing “chat doesn't have threads”: Telegram sends “Bad Request: chat doesn't have threads” (the error catalogue).

What to do: tdlib got a message thread for a chat that has no threads; the Bot API server picks the kind of topic of message_thread_id from the chat itself and checks it first (MessageThreadNotFound), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class ChatDoesntHaveThreads(BadRequest)
```

## `ChatDoesntHaveTopics`

Error (tgforge.errors). `error_code` 400 with a description containing “chat doesn't have topics”: Telegram sends “Bad Request: chat doesn't have topics” (the error catalogue).

What to do: The request named a topic (message_thread_id) in a chat that has none: pass it only for a forum supergroup or a private chat with the bot's topics on, and leave it out for any other chat.

```python
class ChatDoesntHaveTopics(BadRequest)
```

## `ChatForwardsRestricted`

Error (tgforge.errors). `error_code` 400 with a description containing “chat_forwards_restricted”: Telegram sends “Bad Request: CHAT_FORWARDS_RESTRICTED” (the error catalogue).

What to do: Telegram's servers refused the request as the source chat protects its content (CHAT_FORWARDS_RESTRICTED): its messages can't be forwarded or copied, so send the content as a new message instead.

```python
class ChatForwardsRestricted(BadRequest)
```

## `ChatGuestSendForbidden`

Error (tgforge.errors). `error_code` 400 with a description containing “chat_guest_send_forbidden”: Telegram sends “Bad Request: CHAT_GUEST_SEND_FORBIDDEN” (the error catalogue).

What to do: Telegram's servers refused the message as the sender is not a member of this group (CHAT_GUEST_SEND_FORBIDDEN), where only members may write (ChatFullInfo.join_to_send_messages): add the bot to the group first.

```python
class ChatGuestSendForbidden(BadRequest)
```

## `ChatHistoryCantBeDeleted`

Error (tgforge.errors). `error_code` 400 with a description containing “chat history can't be deleted”: Telegram sends “Bad Request: chat history can't be deleted” (the error catalogue).

What to do: tdlib was asked to delete the history of a chat whose history can't be deleted; only user accounts delete a chat's history (tdlib refuses a bot's request for it first; delete_messages deletes the messages given), so the Bot API never returns it.

```python
class ChatHistoryCantBeDeleted(BadRequest)
```

## `ChatIdIsEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “chat_id is empty”: Telegram sends “Bad Request: chat_id is empty” (the error catalogue).

What to do: The request had no chat_id, or an empty one: pass the chat's id as an int, or "@username" for a public channel or supergroup.

```python
class ChatIdIsEmpty(BadRequest)
```

## `ChatInfoNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “chat info not found”: Telegram sends “Bad Request: chat info not found” (the error catalogue).

What to do: tdlib had no record of the basic group the request names: take the chat_id from an update of that group; if it became a supergroup, switch to the supergroup's chat_id, which ChatMigrated carries.

```python
class ChatInfoNotFound(BadRequest)
```

## `ChatIsDeactivated`

Error (tgforge.errors). `error_code` 400 with a description containing “chat is deactivated”: Telegram sends “Bad Request: chat is deactivated” (the error catalogue).

What to do: tdlib found the basic group deactivated, as a group becomes when upgraded to a supergroup or deleted; the Bot API server answers such a group itself first (ChatMigrated, GroupChatWasDeleted), so a bot sees this only right after the upgrade or deletion, or from a modified Bot API server: after an upgrade use the supergroup's chat_id (migrate_to_chat_id), after a deletion drop the chat_id.

```python
class ChatIsDeactivated(BadRequest)
```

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

## `ChatMemberStatusCantBeChangedInPrivateChats`

Error (tgforge.errors). `error_code` 400 with a description containing “chat member status can't be changed in private chats”: Telegram sends “Bad Request: chat member status can't be changed in private chats” (the error catalogue).

What to do: leave_chat or unban_chat_sender_chat got a private chat's chat_id: a bot can't leave a private chat, and a private chat has no sender chats to ban or unban; call these methods for groups, supergroups and channels only (unban_chat_sender_chat for supergroups and channels).

```python
class ChatMemberStatusCantBeChangedInPrivateChats(BadRequest)
```

## `ChatMemberTagCantBeChangedInPrivateChats`

Error (tgforge.errors). `error_code` 400 with a description containing “chat member tag can't be changed in private chats”: Telegram sends “Bad Request: chat member tag can't be changed in private chats” (the error catalogue).

What to do: tdlib was asked to set a member tag in a private chat; set_chat_member_tag works in groups and supergroups, and the Bot API server answers a private chat itself first, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class ChatMemberTagCantBeChangedInPrivateChats(BadRequest)
```

## `ChatMigrated`

Error (tgforge.errors). `error_code` 400 with a description containing “group chat was upgraded to a supergroup chat”.

What to do: The group became a supergroup: use error.migrate_to_chat_id as the new chat_id and store it instead of the old one.

```python
class ChatMigrated(BadRequest)
```

## `ChatMustBePrivateChat`

Error (tgforge.errors). `error_code` 400 with a description containing “chat must be a private chat”: Telegram sends “Bad Request: chat must be a private chat” (the error catalogue).

What to do: A method called with business_connection_id got a chat_id that is not a private chat's (a group, supergroup or channel id, or 0): a business account's messages are sent, edited, pinned and read only in its private chats, so pass the chat.id of the business message (a positive int).

```python
class ChatMustBePrivateChat(BadRequest)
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

## `ChatStickerSetCanBeSetOnlyForSupergroups`

Error (tgforge.errors). `error_code` 400 with a description containing “chat sticker set can be set only for supergroups”: Telegram sends “Bad Request: chat sticker set can be set only for supergroups” (the error catalogue).

What to do: tdlib got a channel for a group sticker set; the Bot API server answers set_chat_sticker_set and delete_chat_sticker_set itself for any chat but a supergroup ("method is available only in supergroups"), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class ChatStickerSetCanBeSetOnlyForSupergroups(BadRequest)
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

## `ChatsCanBeRequestedInPrivateChatsOnly`

Error (tgforge.errors). `error_code` 400 with a description containing “chats can be requested in private chats only”: Telegram sends “Bad Request: chats can be requested in private chats only” (the error catalogue).

What to do: A reply keyboard button with request_chat was sent to a group, a supergroup or a channel's direct messages chat: such buttons work only in private chats with the bot, so send that keyboard to a private chat, or leave request_chat out.

```python
class ChatsCanBeRequestedInPrivateChatsOnly(BadRequest)
```

## `ChatsCantBeMembersOfBasicGroups`

Error (tgforge.errors). `error_code` 400 with a description containing “chats can't be members of basic groups”: Telegram sends “Bad Request: chats can't be members of basic groups” (the error catalogue).

What to do: tdlib was asked to give a chat (a channel) a member status in a basic group; unban_chat_sender_chat asks for one tdlib accepts there and ban_chat_sender_chat gets its own error, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class ChatsCantBeMembersOfBasicGroups(BadRequest)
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
