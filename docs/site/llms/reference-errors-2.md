# Errors (2)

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

## `CantUseWebFileAsAudio`

Error (tgforge.errors). `error_code` 400 with a description containing “can't use web file as an audio”: Telegram sends “Bad Request: can't use web file as an audio” (the error catalogue).

What to do: An HTTP URL was given as an audio file where Telegram needs one stored on its servers (send_audio itself takes URLs): upload with InputFile or pass a file_id.

```python
class CantUseWebFileAsAudio(BadRequest)
```

## `CantUseWebPhotoAsProfilePhoto`

Error (tgforge.errors). `error_code` 400 with a description containing “can't use web photo as profile photo”: Telegram sends “Bad Request: can't use web photo as profile photo” (the error catalogue).

What to do: An HTTP URL was given as a chat or profile photo: set_chat_photo and the InputProfilePhoto types of set_my_profile_photo and set_business_account_profile_photo take only a new upload, so download the image and pass it as InputFile.

```python
class CantUseWebPhotoAsProfilePhoto(BadRequest)
```

## `CaptionIsTooLong`

Error (tgforge.errors). `error_code` 400 with a description containing “message caption is too long”.

What to do: A caption is limited to 1024 characters after entity parsing: shorten it, or send the rest as a separate text message.

```python
class CaptionIsTooLong(BadRequest)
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

What to do: tdlib was asked to delete the history of a chat whose history can't be deleted; no Bot API method deletes a chat's history (delete_messages deletes the messages given), so a bot sees this only from a modified Bot API server; ask its operator.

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
