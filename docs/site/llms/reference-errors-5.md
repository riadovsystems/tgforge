# Errors (5)

## `LocationInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “location_invalid”: Telegram sends “Bad Request: LOCATION_INVALID” (the error catalogue).

What to do: Telegram's servers refused the file location a file_id holds: take the file_id anew from an update that carries the file, or upload the file again with InputFile.

```python
class LocationInvalid(BadRequest)
```

## `LocationMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “location must be non-empty”: Telegram sends “Bad Request: location must be non-empty” (the error catalogue).

What to do: tdlib got an InlineQueryResultLocation without its point; the Bot API server always builds one from latitude and longitude, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class LocationMustBeNonEmpty(BadRequest)
```

## `ManagedBotsCanBeRequestedInPrivateChatsOnly`

Error (tgforge.errors). `error_code` 400 with a description containing “managed bots can be requested in private chats only”: Telegram sends “Bad Request: managed bots can be requested in private chats only” (the error catalogue).

What to do: A reply keyboard button with request_managed_bot was sent to a group, a supergroup or a channel's direct messages chat: such buttons work only in private chats with the bot, so send that keyboard to a private chat, or leave request_managed_bot out.

```python
class ManagedBotsCanBeRequestedInPrivateChatsOnly(BadRequest)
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

## `MsgIdInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “msg_id_invalid”: Telegram sends “Bad Request: MSG_ID_INVALID” (the error catalogue).

What to do: Telegram's servers rejected a message identifier of the request (MSG_ID_INVALID): the id names no message of that chat as the server sees it; never reuse a message_id across chats or after the message was deleted.

```python
class MsgIdInvalid(BadRequest)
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
