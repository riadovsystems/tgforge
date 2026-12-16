# Errors (8)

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

## `MessageHasNoFile`

Error (tgforge.errors). `error_code` 400 with a description containing “message has no file”: Telegram sends “Bad Request: message has no file” (the error catalogue).

What to do: tdlib could not build the media of a game or story business message; a game the bot sends with business_connection_id always has it, and the Bot API server sends no story messages, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class MessageHasNoFile(BadRequest)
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

## `MessageIdentifierIsNotSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “message identifier is not specified”: Telegram sends “Bad Request: message identifier is not specified” (the error catalogue).

What to do: An edit_message_… method (edit_message_text, edit_message_caption, edit_message_media, edit_message_live_location, stop_message_live_location, edit_message_widget_data, edit_message_reply_markup), set_game_score or get_game_high_scores got neither chat_id and message_id nor a non-empty inline_message_id. Pass chat_id and message_id for a message in a chat, or the inline_message_id of the update (CallbackQuery, ChosenInlineResult) for a message sent via inline mode.

```python
class MessageIdentifierIsNotSpecified(BadRequest)
```

## `MessageIdentifierMustBeNumber`

Error (tgforge.errors). `error_code` 400 with a description containing “message identifier must be a number”: Telegram sends “Bad Request: message identifier must be a Number” (the error catalogue).

What to do: An item of message_ids of forward_messages, copy_messages, delete_messages or delete_business_messages is neither a number nor a str (a Message object or None, for example): pass the int ids, such as message.message_id for each message.

```python
class MessageIdentifierMustBeNumber(BadRequest)
```

## `MessageIdentifiersAreNotSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “message identifiers are not specified”: Telegram sends “Bad Request: message identifiers are not specified” (the error catalogue).

What to do: message_ids of forward_messages, copy_messages, delete_messages or delete_business_messages is missing or an empty str, or an empty list in forward_messages or copy_messages: pass a list of 1-100 message ids, such as [message.message_id].

```python
class MessageIdentifiersAreNotSpecified(BadRequest)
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

## `MessageIsNotAnimatedEmojiMessage`

Error (tgforge.errors). `error_code` 400 with a description containing “message is not an animated emoji message”: Telegram sends “Bad Request: message is not an animated emoji message” (the error catalogue).

What to do: Only clicking an animated emoji in a message (a user account's action) gives this, for a message that is no animated emoji; no Bot API method does it, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class MessageIsNotAnimatedEmojiMessage(BadRequest)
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

## `MessageToGetGameHighScoresNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “message to get game high scores not found”: Telegram sends “Bad Request: message to get game high scores not found” (the error catalogue).

What to do: get_game_high_scores found no message_id in chat_id (deleted, of another chat, or message_id missing): pass chat_id and message_id of the game message the bot sent, or only inline_message_id for a game sent in inline mode.

```python
class MessageToGetGameHighScoresNotFound(BadRequest)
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

## `MessageToSetGameScoreNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “message to set game score not found”: Telegram sends “Bad Request: message to set game score not found” (the error catalogue).

What to do: set_game_score found no message_id in chat_id (deleted, of another chat, or message_id missing): pass chat_id and message_id of the game message the bot sent, or only inline_message_id for a game sent in inline mode.

```python
class MessageToSetGameScoreNotFound(BadRequest)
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

## `MessageWithWidgetToEditNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “message with widget to edit not found”: Telegram sends “Bad Request: message with widget to edit not found” (the error catalogue).

What to do: edit_message_widget_data found no message_id in chat_id: ids are counted per chat, the message may have been deleted, or the bot is no longer a member of the supergroup or channel; for a widget sent in inline mode, pass inline_message_id instead.

```python
class MessageWithWidgetToEditNotFound(BadRequest)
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

## `MethodIsAvailableOnlyInGroupsAndSupergroups`

Error (tgforge.errors). `error_code` 400 with a description containing “method is available only in groups and supergroups”: Telegram sends “Bad Request: method is available only in groups and supergroups” (the error catalogue).

What to do: set_chat_administrator_custom_title or set_chat_member_tag got the chat_id of a private chat or a channel: custom titles and member tags exist in groups and supergroups only, so pass such a chat.

```python
class MethodIsAvailableOnlyInGroupsAndSupergroups(BadRequest)
```

## `MethodIsAvailableOnlyInSupergroupAndChannelChats`

Error (tgforge.errors). `error_code` 400 with a description containing “method is available only in supergroup and channel chats”: Telegram sends “Bad Request: method is available only in supergroup and channel chats” (the error catalogue).

What to do: promote_chat_member or unban_chat_member got the chat_id of a basic group or a private chat: the Bot API server takes these methods for supergroups and channels only. A basic group becomes a supergroup when its owner upgrades it, under a new chat id (Message.migrate_to_chat_id).

```python
class MethodIsAvailableOnlyInSupergroupAndChannelChats(BadRequest)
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

## `ObjectExpectedAsAcceptedGiftTypes`

Error (tgforge.errors). `error_code` 400 with a description containing “object expected as accepted gift types”: Telegram sends “Bad Request: object expected as accepted gift types” (the error catalogue).

What to do: accepted_gift_types of set_business_account_gift_settings is JSON but no object (a list, a number, a JSON string or a boolean). tgforge sends an AcceptedGiftTypes as an object but a str as it is, so a str holding other JSON or a value of another type was passed (bot.call()): pass an AcceptedGiftTypes.

```python
class ObjectExpectedAsAcceptedGiftTypes(BadRequest)
```

## `ObjectExpectedAsEphemeralMessageParameters`

Error (tgforge.errors). `error_code` 400 with a description containing “object expected as ephemeralmessageparameters”: Telegram sends “Bad Request: object expected as EphemeralMessageParameters” (the error catalogue).

What to do: ephemeral_message_parameters of a send method is JSON but no object (a list, a number, a JSON string or a boolean). tgforge sends an EphemeralMessageParameters as an object but a str as it is, so a str holding other JSON or a value of another type was passed (bot.call()): pass an EphemeralMessageParameters with receiver_user_id or callback_query_id.

```python
class ObjectExpectedAsEphemeralMessageParameters(BadRequest)
```

## `ObjectExpectedAsInputRichBlockListItem`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inputrichblock: …object expected as inputrichblocklistitem”, the text of `CantParseInputRichBlock` around “Bad Request: object expected as InputRichBlockListItem” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: An item of items of an InputRichBlockList is no JSON object (a str, for example); the text comes after "Can't parse InputRichBlock: Can't parse InputRichBlockListItem: ", this class too. Pass InputRichBlockListItem objects with their blocks. In a result of answer_inline_query the text raises CantParseInlineQueryResult.

```python
class ObjectExpectedAsInputRichBlockListItem(CantParseInputRichBlock)
```

## `ObjectExpectedAsInputRichMessageBlock`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inputrichblock: …object expected as inputrichmessageblock”, the text of `CantParseInputRichBlock` around “Bad Request: object expected as InputRichMessageBlock” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: A block in blocks of an InputRichMessage, or of a block or list item that holds blocks, is no JSON object (a str, for example): pass InputRichBlock objects, such as InputRichBlockParagraph(text="Hello"). In a result of answer_inline_query the text raises CantParseInlineQueryResult.

```python
class ObjectExpectedAsInputRichMessageBlock(CantParseInputRichBlock)
```

## `ObjectExpectedAsLinkPreviewOptions`

Error (tgforge.errors). `error_code` 400 with a description containing “object expected as link preview options”: Telegram sends “Bad Request: object expected as link preview options” (the error catalogue).

What to do: link_preview_options of send_message, edit_message_text or edit_ephemeral_message_text is JSON but no object (a list, a number, a JSON string or a boolean such as true). tgforge sends a LinkPreviewOptions as an object but a str as it is, so a str holding other JSON or a value of another type was passed (bot.call()): pass a LinkPreviewOptions, such as LinkPreviewOptions(is_disabled=True).

```python
class ObjectExpectedAsLinkPreviewOptions(BadRequest)
```

## `ObjectExpectedAsPermissions`

Error (tgforge.errors). `error_code` 400 with a description containing “object expected as permissions”: Telegram sends “Bad Request: object expected as permissions” (the error catalogue).

What to do: permissions of set_chat_permissions or restrict_chat_member is JSON but no object (a list, a number, a JSON string or a boolean). tgforge sends a ChatPermissions as an object but a str as it is, so a str holding other JSON or a value of another type was passed (bot.call()): pass a ChatPermissions.

```python
class ObjectExpectedAsPermissions(BadRequest)
```

## `ObjectExpectedAsProfilePhoto`

Error (tgforge.errors). `error_code` 400 with a description containing “object expected as profile photo”: Telegram sends “Bad Request: object expected as profile photo” (the error catalogue).

What to do: photo of set_my_profile_photo or set_business_account_profile_photo is JSON but no object (a list, a number, a JSON string or a boolean). tgforge sends an InputProfilePhoto as an object but a str as it is, so a str holding other JSON or a value of another type was passed (bot.call()): pass an InputProfilePhotoStatic or InputProfilePhotoAnimated with an InputFile.

```python
class ObjectExpectedAsProfilePhoto(BadRequest)
```

## `ObjectExpectedAsReplyMarkup`

Error (tgforge.errors). `error_code` 400 with a description containing “object expected as reply markup”: Telegram sends “Bad Request: object expected as reply markup” (the error catalogue).

What to do: reply_markup is JSON but no object: a list of rows or buttons, a number or a JSON string. tgforge sends its markup types as objects, so a list, a str holding other JSON or a value of another type was passed (bot.call()): wrap the rows in InlineKeyboardMarkup(inline_keyboard=rows) or ReplyKeyboardMarkup(keyboard=rows), or pass a ReplyKeyboardRemove or ForceReply.

```python
class ObjectExpectedAsReplyMarkup(BadRequest)
```

## `ObjectExpectedAsReplyParameters`

Error (tgforge.errors). `error_code` 400 with a description containing “object expected as reply parameters”: Telegram sends “Bad Request: object expected as reply parameters” (the error catalogue).

What to do: reply_parameters of a send method is JSON but no object: a bare message id (a number), a list or a JSON string. tgforge sends a ReplyParameters as an object but a str as it is, so a str holding other JSON or a value of another type was passed (bot.call()): pass ReplyParameters(message_id=message.message_id).

```python
class ObjectExpectedAsReplyParameters(BadRequest)
```

## `ObjectExpectedAsRichMessage`

Error (tgforge.errors). `error_code` 400 with a description containing “object expected as rich message”: Telegram sends “Bad Request: object expected as rich message” (the error catalogue).

What to do: rich_message of send_rich_message, send_rich_message_draft, edit_message_text or edit_ephemeral_message_text is JSON but no object (a list of blocks, a number or a JSON string). tgforge sends an InputRichMessage as an object but a str as it is, so a str holding other JSON or a value of another type was passed (bot.call()): pass an InputRichMessage with its blocks, markdown or html.

```python
class ObjectExpectedAsRichMessage(BadRequest)
```

## `ObjectExpectedAsStoryContent`

Error (tgforge.errors). `error_code` 400 with a description containing “object expected as story content”: Telegram sends “Bad Request: object expected as story content” (the error catalogue).

What to do: content of post_story or edit_story is JSON but no object (a list, a number, a JSON string or a boolean). tgforge sends an InputStoryContent as an object but a str as it is, so a str holding other JSON or a value of another type was passed (bot.call()): pass an InputStoryContentPhoto or InputStoryContentVideo with an InputFile.

```python
class ObjectExpectedAsStoryContent(BadRequest)
```

## `ObjectExpectedAsSuggestedPostParameters`

Error (tgforge.errors). `error_code` 400 with a description containing “object expected as suggested post parameters”: Telegram sends “Bad Request: object expected as suggested post parameters” (the error catalogue).

What to do: suggested_post_parameters of a send, copy or forward method is JSON but no object (a list, a number, a JSON string or a boolean). tgforge sends a SuggestedPostParameters as an object but a str as it is, so a str holding other JSON or a value of another type was passed (bot.call()): pass a SuggestedPostParameters.

```python
class ObjectExpectedAsSuggestedPostParameters(BadRequest)
```

## `ObjectExpectedAsSuggestedPostPrice`

Error (tgforge.errors). `error_code` 400 with a description containing “object expected as suggested post price”: Telegram sends “Bad Request: object expected as suggested post price” (the error catalogue).

What to do: The Bot API server reads the price of a SuggestedPostParameters only when it is a JSON object and answers any other price with "Field "price" must be of type Object" first, so the Bot API never returns it.

```python
class ObjectExpectedAsSuggestedPostPrice(BadRequest)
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

## `OnlyOwnerCanEditTheirCustomTitle`

Error (tgforge.errors). `error_code` 400 with a description containing “only the owner can edit their custom title”: Telegram sends “Bad Request: only the owner can edit their custom title” (the error catalogue).

What to do: user_id of set_chat_administrator_custom_title is the chat's owner: no bot can set the owner's custom title, only the owner in a Telegram app. Set titles of administrators the bot may edit, such as those it promoted.

```python
class OnlyOwnerCanEditTheirCustomTitle(BadRequest)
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

## `ParameterCurrencyIsRequired`

Error (tgforge.errors). `error_code` 400 with a description containing “parameter "currency" is required”: Telegram sends “Bad Request: parameter "currency" is required” (the error catalogue).

What to do: currency of send_invoice or create_invoice_link is an empty str (or missing: tgforge leaves out a None): pass a three-letter ISO 4217 code, or "XTR" for payments in Telegram Stars.

```python
class ParameterCurrencyIsRequired(BadRequest)
```

## `ParameterCustomEmojiIdsIsRequired`

Error (tgforge.errors). `error_code` 400 with a description containing “parameter "custom_emoji_ids" is required”: Telegram sends “Bad Request: parameter "custom_emoji_ids" is required” (the error catalogue).

What to do: custom_emoji_ids of get_custom_emoji_stickers is missing or an empty str (tgforge leaves out a None; a list is sent as JSON, an empty one too): pass a list of custom emoji ids as str, such as entity.custom_emoji_id.

```python
class ParameterCustomEmojiIdsIsRequired(BadRequest)
```

## `ParameterDescriptionIsRequired`

Error (tgforge.errors). `error_code` 400 with a description containing “parameter "description" is required”: Telegram sends “Bad Request: parameter "description" is required” (the error catalogue).

What to do: description of send_invoice or create_invoice_link is an empty str (or missing: tgforge leaves out a None): pass the product description.

```python
class ParameterDescriptionIsRequired(BadRequest)
```

## `ParameterErrorMessageIsRequired`

Error (tgforge.errors). `error_code` 400 with a description containing “parameter "error_message" is required”: Telegram sends “Bad Request: parameter "error_message" is required” (the error catalogue).

What to do: answer_shipping_query or answer_pre_checkout_query was called with ok=False and no error_message (or an empty one): pass the reason the order can't go on, which Telegram shows to the user, or ok=True.

```python
class ParameterErrorMessageIsRequired(BadRequest)
```

## `ParameterFirstNameIsRequired`

Error (tgforge.errors). `error_code` 400 with a description containing “parameter "first_name" is required”: Telegram sends “Bad Request: parameter "first_name" is required” (the error catalogue).

What to do: first_name of send_contact or set_business_account_name is an empty str (or missing: tgforge leaves out a None): pass a non-empty first name.

```python
class ParameterFirstNameIsRequired(BadRequest)
```
