# Errors

Every exception of `tgforge.errors`; a Bot API error answer is raised as the most specific one.

## `BadResponse`

Error (tgforge.errors). An answer arrived but is not a Bot API envelope (HTML from a proxy, an empty body, a 502 without JSON).

What to do: Something between the bot and the Bot API answered instead of it: check base_url and the proxy, or retry later if Telegram is down.

```python
class BadResponse(TransportError)
```

## `NetworkError`

Error (tgforge.errors). No answer arrived: the connection failed, was reset or was refused, or the proxy failed.

What to do: Check the network, the proxy and base_url; the request may or may not have reached Telegram.

```python
class NetworkError(TransportError)
```

## `TimedOut`

Error (tgforge.errors). A timeout of the HTTP client expired (connect, read, write or pool).

What to do: Telegram or the network is slow: retry later or give the bot a client with longer timeouts; the request may or may not have reached Telegram.

```python
class TimedOut(NetworkError)
```

## `TransportError`

Error (tgforge.errors). A request ended without a Bot API answer: a network failure, a timeout or an answer that is not an envelope.

What to do: Check the network, the proxy and base_url; repeating the request later may succeed.

```python
class TransportError
```

## `UndecodableResult`

Error (tgforge.errors). Telegram answered `ok`, but the `result` does not decode into the method's return type.

What to do: The call succeeded on Telegram's side, do not repeat it; error.raw holds the result as plain JSON. This release may be older than the Bot API: upgrade tgforge, or make this call with bot.call(...), which returns the result as plain JSON.

```python
class UndecodableResult
```

## `UndecodableUpdate`

Error (tgforge.errors). An update from Telegram that failed to decode, reported to the error handler.

What to do: This release may be older than the Bot API; upgrading tgforge usually fixes it.

```python
class UndecodableUpdate
```

## `AdministratorListIsInaccessible`

Error (tgforge.errors). `error_code` 400 with a description containing “administrator list is inaccessible”: Telegram sends “Bad Request: administrator list is inaccessible” (the error catalogue).

What to do: The bot may not get this chat's administrators (for a channel, only its administrators can): have the bot made an administrator of the chat, then call get_chat_administrators again.

```python
class AdministratorListIsInaccessible(BadRequest)
```

## `AggressiveAntiSpamChecksCanBeEnabledInSupergroups`

Error (tgforge.errors). `error_code` 400 with a description containing “aggressive anti-spam checks can be enabled in supergroups only”: Telegram sends “Bad Request: aggressive anti-spam checks can be enabled in supergroups only” (the error catalogue).

What to do: tdlib was asked to turn on aggressive anti-spam checks outside a supergroup; no Bot API method turns them on, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class AggressiveAntiSpamChecksCanBeEnabledInSupergroups(BadRequest)
```

## `AggressiveAntiSpamChecksCantBeEnabledInBroadcast`

Error (tgforge.errors). `error_code` 400 with a description containing “aggressive anti-spam checks can't be enabled in broadcast supergroups”: Telegram sends “Bad Request: aggressive anti-spam checks can't be enabled in broadcast supergroups” (the error catalogue).

What to do: tdlib was asked to turn on aggressive anti-spam checks in a channel, which can't have them; no Bot API method turns them on, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class AggressiveAntiSpamChecksCantBeEnabledInBroadcast(BadRequest)
```

## `AnchorNameMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “anchor name must be encoded in utf-8”: Telegram sends “Bad Request: anchor name must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in an anchor name (RichTextAnchor.name, RichTextAnchorLink.anchor_name or InputRichBlockAnchor.name): the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class AnchorNameMustBeEncodedInUtf8(BadRequest)
```

## `AnimationMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “animation must be non-empty”: Telegram sends “Bad Request: animation must be non-empty” (the error catalogue).

What to do: tdlib got the animation with no file in it; the Bot API server rejects a missing or empty animation itself ("there is no animation in the request"), also in the media of an InputMedia, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class AnimationMustBeNonEmpty(BadRequest)
```

## `AtLeastOneChatTypeMustBeAllowed`

Error (tgforge.errors). `error_code` 400 with a description containing “at least one chat type must be allowed”: Telegram sends “Bad Request: at least one chat type must be allowed” (the error catalogue).

What to do: No chat type is allowed: SwitchInlineQueryChosenChat and save_prepared_inline_message need at least one of allow_user_chats, allow_bot_chats, allow_group_chats and allow_channel_chats set to True.

```python
class AtLeastOneChatTypeMustBeAllowed(BadRequest)
```

## `AudioMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “audio must be non-empty”: Telegram sends “Bad Request: audio must be non-empty” (the error catalogue).

What to do: tdlib got the audio with no file in it; the Bot API server rejects a missing or empty audio itself ("there is no audio in the request"), also in the media of an InputMedia, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class AudioMustBeNonEmpty(BadRequest)
```

## `AudioPerformerMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “audio performer must be encoded in utf-8”: Telegram sends “Bad Request: audio performer must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the performer of send_audio or InputMediaAudio: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class AudioPerformerMustBeEncodedInUtf8(BadRequest)
```

## `AudioTitleMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “audio title must be encoded in utf-8”: Telegram sends “Bad Request: audio title must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the title of send_audio or InputMediaAudio: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class AudioTitleMustBeEncodedInUtf8(BadRequest)
```

## `BadRequest`

Error (tgforge.errors). `error_code` 400: Telegram rejected the request (a parameter, a missing right, a deleted message, …).

What to do: Check the parameters and the bot's rights against the docs of the method.

```python
class BadRequest(TelegramError)
```

## `BasicGroupIsTooSmall`

Error (tgforge.errors). `error_code` 400 with a description containing “the basic group is too small”: Telegram sends “Bad Request: the basic group is too small” (the error catalogue).

What to do: tdlib refused to hide the members of a basic group or turn on its aggressive anti-spam checks, as the group is too small for it; no Bot API method changes those settings, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class BasicGroupIsTooSmall(BadRequest)
```

## `BasicGroupNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “basic group not found”: Telegram sends “Bad Request: basic group not found” (the error catalogue).

What to do: tdlib did not know the basic group of a request about hiding members or aggressive anti-spam, settings only user accounts change; the Bot API's methods never cause it: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class BasicGroupNotFound(BadRequest)
```

## `BlockIsNotAllowed`

Error (tgforge.errors). `error_code` 400 with a description containing “block is not allowed”: Telegram sends “Bad Request: block is not allowed” (the error catalogue).

What to do: Telegram found a block where only inline rich text may stand, e.g. a block tag such as <tg-math-block> inside a heading, a table cell, a caption or a button of the html or markdown: move it to the top level of the message or into a block that holds blocks.

```python
class BlockIsNotAllowed(BadRequest)
```

## `BotBlocked`

Error (tgforge.errors). `error_code` 403 with a description containing “bot was blocked by the user”.

What to do: The user blocked the bot: stop sending to them (mark them inactive) until they unblock it, which a my_chat_member update reports.

```python
class BotBlocked(Forbidden)
```

## `BotKicked`

Error (tgforge.errors). `error_code` 403 with a description containing “bot was kicked from”.

What to do: The bot was removed from this chat: stop sending there until it is added back, which a my_chat_member update reports.

```python
class BotKicked(Forbidden)
```

## `BotNotMember`

Error (tgforge.errors). `error_code` 403 with a description containing “bot is not a member of”.

What to do: Add the bot to the chat first (as an administrator to post in a channel), then retry.

```python
class BotNotMember(Forbidden)
```

## `BotsCantSendScheduledMessages`

Error (tgforge.errors). `error_code` 400 with a description containing “bots can't send scheduled messages”: Telegram sends “Bad Request: bots can't send scheduled messages” (the error catalogue).

What to do: Bots cannot schedule messages: keep the schedule on your side (a job queue, cron or asyncio timer) and send the message when it is due.

```python
class BotsCantSendScheduledMessages(BadRequest)
```

## `ButtonDataInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “button_data_invalid”.

What to do: callback_data must be 1-64 bytes in UTF-8: shorten it, or keep the payload elsewhere and put only a key into the button.

```python
class ButtonDataInvalid(BadRequest)
```

## `ButtonMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “button must be non-empty”: Telegram sends “Bad Request: button must be non-empty” (the error catalogue).

What to do: A button of the rich message is missing (a RichTextButton without button, or an empty item of InputRichBlockButtons.buttons): give each a RichMessageButton with text and one action field, such as url.

```python
class ButtonMustBeNonEmpty(BadRequest)
```

## `ButtonUrlInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “button_url_invalid” or “inline keyboard button url”.

What to do: An inline button's url is not a valid link: use an absolute http://, https:// or tg:// URL without spaces.

```python
class ButtonUrlInvalid(BadRequest)
```

## `CantAccessChat`

Error (tgforge.errors). `error_code` 400 with a description containing “can't access the chat”: Telegram sends “Bad Request: can't access the chat” (the error catalogue).

What to do: The bot has no access to this chat: it is not a member (never added, removed or banned), or the chat is private or gone; have the bot added to the chat, or use the chat_id of a chat the bot is in.

```python
class CantAccessChat(BadRequest)
```

## `CantAccessChatToCopyMessageFrom`

Error (tgforge.errors). `error_code` 400 with a description containing “can't access the chat to copy message from”: Telegram sends “Bad Request: can't access the chat to copy message from” (the error catalogue).

What to do: The from_chat_id of copy_message names a chat the bot can't access any more (it left or was removed, or the chat is private): copy only from chats the bot is still in.

```python
class CantAccessChatToCopyMessageFrom(BadRequest)
```

## `CantAccessChatToForwardMessagesFrom`

Error (tgforge.errors). `error_code` 400 with a description containing “can't access the chat to forward messages from”: Telegram sends “Bad Request: can't access the chat to forward messages from” (the error catalogue).

What to do: The from_chat_id of forward_message, forward_messages or copy_messages names a chat the bot can't access (it left or was removed, or the chat is private): forward only from chats the bot is still in.

```python
class CantAccessChatToForwardMessagesFrom(BadRequest)
```

## `CantAccessTopic`

Error (tgforge.errors). `error_code` 400 with a description containing “can't access the topic”: Telegram sends “Bad Request: can't access the topic” (the error catalogue).

What to do: tdlib could not reach a topic to mark it (or its chat) as unread, a user account's action which no Bot API method does: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class CantAccessTopic(BadRequest)
```

## `CantAccessUser`

Error (tgforge.errors). `error_code` 400 with a description containing “can't access the user”: Telegram sends “Bad Request: can't access the user” (the error catalogue).

What to do: tdlib can't use the user the request names: the bot has not met them (no update from them) or their account is gone; take user_id from an update the bot received from that user.

```python
class CantAccessUser(BadRequest)
```

## `CantAddAnotherOwnerToChat`

Error (tgforge.errors). `error_code` 400 with a description containing “can't add another owner to the chat”: Telegram sends “Bad Request: can't add another owner to the chat” (the error catalogue).

What to do: tdlib was asked to make a member the chat's owner, which only an ownership transfer does; the Bot API server never asks for the owner status (promote_chat_member makes administrators), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class CantAddAnotherOwnerToChat(BadRequest)
```

## `CantAddChatsAsChatMembers`

Error (tgforge.errors). `error_code` 400 with a description containing “can't add chats as chat members”: Telegram sends “Bad Request: can't add chats as chat members” (the error catalogue).

What to do: tdlib was asked to make a chat (a channel) a member of the chat; the Bot API's methods only ban and unban sender chats (ban_chat_sender_chat, unban_chat_sender_chat): seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class CantAddChatsAsChatMembers(BadRequest)
```

## `CantAddLocalMessageToChat`

Error (tgforge.errors). `error_code` 400 with a description containing “can't add a local message to the chat”: Telegram sends “Bad Request: can't add a local message to the chat” (the error catalogue).

What to do: tdlib was asked to add a local message (one kept on this device only) to a chat that can't take it; no Bot API method adds local messages, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class CantAddLocalMessageToChat(BadRequest)
```

## `CantAddLocalMessageWithSpecifiedContent`

Error (tgforge.errors). `error_code` 400 with a description containing “can't add a local message with the specified content”: Telegram sends “Bad Request: can't add a local message with the specified content” (the error catalogue).

What to do: Only tdlib's addLocalMessage gives this (content it does not store as a local message), and the Bot API's methods never call it: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class CantAddLocalMessageWithSpecifiedContent(BadRequest)
```

## `CantAddLocalMessageWithoutContent`

Error (tgforge.errors). `error_code` 400 with a description containing “can't add local message without content”: Telegram sends “Bad Request: can't add local message without content” (the error catalogue).

What to do: Only tdlib's addLocalMessage gives this (a local message without content), and the Bot API's methods never call it: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class CantAddLocalMessageWithoutContent(BadRequest)
```

## `CantBeMixedWithOtherMediaTypes`

Error (tgforge.errors). `error_code` 400 with a description containing “can't be mixed with other media types”: Telegram sends “Bad Request: … can't be mixed with other media types” (the error catalogue).

What to do: The album of send_media_group mixes audio files or documents (the first word says which) with another kind: group audio files only with audio files, documents only with documents, and photos, live photos and videos together; send the rest as another album or message.

```python
class CantBeMixedWithOtherMediaTypes(BadRequest)
```

## `CantChangeChannelChatPermissions`

Error (tgforge.errors). `error_code` 400 with a description containing “can't change channel chat permissions”: Telegram sends “Bad Request: can't change channel chat permissions” (the error catalogue).

What to do: set_chat_permissions got a channel's chat_id: a channel has no default member permissions (only administrators post there); call it for groups and supergroups only.

```python
class CantChangeChannelChatPermissions(BadRequest)
```

## `CantChangeChatPhoto`

Error (tgforge.errors). `error_code` 400 with a description containing “can't change chat photo”: Telegram sends “Bad Request: can't change chat photo” (the error catalogue).

What to do: tdlib does not change the photo of this kind of chat: set_chat_photo works for groups, supergroups and channels (a private chat gives CantChangePrivateChatPhoto); check that chat_id names one of those.

```python
class CantChangeChatPhoto(BadRequest)
```

## `CantChangeMediaTypeInAlbum`

Error (tgforge.errors). `error_code` 400 with a description containing “can't change media type in the album”: Telegram sends “Bad Request: can't change media type in the album” (the error catalogue).

What to do: edit_message_media would change an item of an album from or to an audio or a document: an item of an audio album can become only another audio, one of a document album only another document, and a photo, live photo or video only one of those three.

```python
class CantChangeMediaTypeInAlbum(BadRequest)
```

## `CantChangeOwnerInBasicGroupChats`

Error (tgforge.errors). `error_code` 400 with a description containing “can't change owner in basic group chats”: Telegram sends “Bad Request: can't change owner in basic group chats” (the error catalogue).

What to do: tdlib was asked to give a member of a basic group the owner status; the Bot API server never asks for it (promote_chat_member makes administrators, in supergroups and channels only), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class CantChangeOwnerInBasicGroupChats(BadRequest)
```

## `CantChangePrivateChatAvailableReactions`

Error (tgforge.errors). `error_code` 400 with a description containing “can't change private chat available reactions”: Telegram sends “Bad Request: can't change private chat available reactions” (the error catalogue).

What to do: tdlib was asked to change the reactions allowed in a private chat; no Bot API method sets a chat's available reactions, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class CantChangePrivateChatAvailableReactions(BadRequest)
```

## `CantChangePrivateChatDescription`

Error (tgforge.errors). `error_code` 400 with a description containing “can't change private chat description”: Telegram sends “Bad Request: can't change private chat description” (the error catalogue).

What to do: set_chat_description got a private chat's chat_id: it sets the description of a group, supergroup or channel only; the bot's own description is set with set_my_description.

```python
class CantChangePrivateChatDescription(BadRequest)
```

## `CantChangePrivateChatPermissions`

Error (tgforge.errors). `error_code` 400 with a description containing “can't change private chat permissions”: Telegram sends “Bad Request: can't change private chat permissions” (the error catalogue).

What to do: set_chat_permissions got a private chat's chat_id: default member permissions exist in groups and supergroups only, so leave private chats out.

```python
class CantChangePrivateChatPermissions(BadRequest)
```

## `CantChangePrivateChatPhoto`

Error (tgforge.errors). `error_code` 400 with a description containing “can't change private chat photo”: Telegram sends “Bad Request: can't change private chat photo” (the error catalogue).

What to do: set_chat_photo was called for a private chat, whose photo is the user's own: the Bot API changes the photos of groups, supergroups and channels only; pass the chat_id of one of those.

```python
class CantChangePrivateChatPhoto(BadRequest)
```

## `CantChangePrivateChatTitle`

Error (tgforge.errors). `error_code` 400 with a description containing “can't change private chat title”: Telegram sends “Bad Request: can't change private chat title” (the error catalogue).

What to do: set_chat_title got a private chat's chat_id: only a group, supergroup or channel has a title a bot can set; a private chat shows the user's name.

```python
class CantChangePrivateChatTitle(BadRequest)
```

## `CantCopyMessage`

Error (tgforge.errors). `error_code` 400 with a description containing “can't copy message”: Telegram sends “Bad Request: can't copy message” (the error catalogue).

What to do: Telegram does not allow this message to be copied: service messages, paid media, giveaways, giveaway winners, invoices and widget messages never are; check the kind of the Message before calling copy_message, or send its content anew with the matching send_* method.

```python
class CantCopyMessage(BadRequest)
```

## `CantCopyMessageContent`

Error (tgforge.errors). `error_code` 400 with a description containing “can't copy message content”: Telegram sends “Bad Request: can't copy message content” (the error catalogue).

What to do: The message was found but its content cannot be duplicated, as a quiz poll whose correct_option_ids are not known to the bot (it did not send the quiz): rebuild such a quiz with send_poll instead of copying it.

```python
class CantCopyMessageContent(BadRequest)
```

## `CantDeleteChat`

Error (tgforge.errors). `error_code` 400 with a description containing “can't delete the chat”: Telegram sends “Bad Request: can't delete the chat” (the error catalogue).

What to do: tdlib was asked to delete a chat that can't be deleted; no Bot API method deletes chats or their history (leave_chat leaves a group or channel), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class CantDeleteChat(BadRequest)
```

## `CantDeleteChatHistoryWithoutRemovingChat`

Error (tgforge.errors). `error_code` 400 with a description containing “can't delete chat history without removing the chat”: Telegram sends “Bad Request: can't delete chat history without removing the chat” (the error catalogue).

What to do: tdlib was asked to clear the history of a chat while keeping it in the chat list, which this chat doesn't allow; no Bot API method clears a chat's history, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class CantDeleteChatHistoryWithoutRemovingChat(BadRequest)
```

## `CantDownloadOrGenerateFile`

Error (tgforge.errors). `error_code` 400 with a description containing “can't download or generate the file”: Telegram sends “Bad Request: can't download or generate the file” (the error catalogue).

What to do: tdlib holds neither a copy of the file on Telegram's servers to download nor a way to make it, so get_file can't fetch it: take the file_id anew from an update that carries the file and call get_file again.

```python
class CantDownloadOrGenerateFile(BadRequest)
```

## `CantEditChatAdministrators`

Error (tgforge.errors). `error_code` 400 with a description containing “can't edit chat administrators”: Telegram sends “Bad Request: can't edit chat administrators” (the error catalogue).

What to do: Telegram's servers did not confirm a change of a basic group's administrators; the Bot API server answers basic-group promotions itself first, and only the group's creator, never a bot, gets this far, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class CantEditChatAdministrators(BadRequest)
```

## `CantEditChatOwner`

Error (tgforge.errors). `error_code` 400 with a description containing “can't edit chat owner”: Telegram sends “Bad Request: can't edit chat owner” (the error catalogue).

What to do: tdlib refused to change the member record of the chat's owner, which a bot can't change: leave the user whose status is ChatMemberOwner out of the member methods.

```python
class CantEditChatOwner(BadRequest)
```

## `CantEditLiveLocationInScheduledMessage`

Error (tgforge.errors). `error_code` 400 with a description containing “can't edit live location in scheduled message”: Telegram sends “Bad Request: can't edit live location in scheduled message” (the error catalogue).

What to do: Only a scheduled live location message gives this, and bots can't schedule messages, so the Bot API's methods never cause it: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class CantEditLiveLocationInScheduledMessage(BadRequest)
```

## `CantEditMessageWithoutNewContent`

Error (tgforge.errors). `error_code` 400 with a description containing “can't edit message without new content”: Telegram sends “Bad Request: can't edit message without new content” (the error catalogue).

What to do: An edit carried no new content: edit_message_text needs the new text; to change only the keyboard, call edit_message_reply_markup instead.

```python
class CantEditMessageWithoutNewContent(BadRequest)
```

## `CantEnableSelfDestructionForMedia`

Error (tgforge.errors). `error_code` 400 with a description containing “can't enable self-destruction for media”: Telegram sends “Bad Request: can't enable self-destruction for media” (the error catalogue).

What to do: tdlib got media marked to self-destruct where it does not take that (the new media of an edit); the Bot API server never marks media so, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class CantEnableSelfDestructionForMedia(BadRequest)
```

## `CantFindEndOf`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: can't find end of”, the text of `CantParseEntities` around “Bad Request: can't find end of … entity at byte offset …”, or that text alone (the error catalogue).

What to do: A bold, italic, code or other entity opened in the text is never closed: add its closing mark (in MarkdownV2 the same character again), or escape the opening one if it was meant literally.

```python
class CantFindEndOf(CantParseEntities)
```

## `CantFindEndOfEntityStartingAtByteOffset`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: can't find end of the entity starting at byte offset”, the text of `CantParseEntities` around “Bad Request: can't find end of the entity starting at byte offset …”, or that text alone (the error catalogue).

What to do: A legacy Markdown entity (*, _, ` or [) is never closed: close it, or switch to parse_mode="MarkdownV2" or "HTML", where escaping is well defined.

```python
class CantFindEndOfEntityStartingAtByteOffset(CantParseEntities)
```

## `CantFindEndOfUrlAtByteOffset`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: can't find end of a url at byte offset”, the text of `CantParseEntities` around “Bad Request: can't find end of a URL at byte offset …”, or that text alone (the error catalogue).

What to do: A MarkdownV2 link, [text] and then (url), is missing its closing parenthesis: close it, and escape ")" and "\" inside the URL with a backslash.

```python
class CantFindEndOfUrlAtByteOffset(CantParseEntities)
```

## `CantFindEndTagCorrespondingToStartTag`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: can't find end tag corresponding to start tag”, the text of `CantParseEntities` around “Bad Request: can't find end tag corresponding to start tag "…"”, or that text alone (the error catalogue).

What to do: An HTML tag opened in the text has no closing tag: close every <b>, <i>, <a>, ... in the reverse order of opening, or escape "<" as &lt; where it is plain text.

```python
class CantFindEndTagCorrespondingToStartTag(CantParseEntities)
```

## `CantFindMessageToCopy`

Error (tgforge.errors). `error_code` 400 with a description containing “can't find message to copy”: Telegram sends “Bad Request: can't find message to copy” (the error catalogue).

What to do: The message to copy was no longer there when the copy was made, most likely deleted at that moment: treat it like a deleted message and skip it, as no retry can bring it back.

```python
class CantFindMessageToCopy(BadRequest)
```

## `CantFindPhoto`

Error (tgforge.errors). `error_code` 400 with a description containing “can't find the photo”: Telegram sends “Bad Request: can't find the photo” (the error catalogue).

What to do: Only making a previous profile photo of a user account the main one again gives this (tdlib could not refresh its file); the Bot API's methods only upload new profile photos, so a bot sees it only from a modified Bot API server; ask its operator.

```python
class CantFindPhoto(BadRequest)
```

## `CantFindRealFilePath`

Error (tgforge.errors). `error_code` 400 with a description containing “can't find real file path”: Telegram sends “Bad Request: can't find real file path” (the error catalogue).

What to do: The Bot API server found no file at the local path it was given, e.g. a file:// URI given to a local Bot API server: the path must exist on the server's machine (not the bot's), or upload the file with InputFile.

```python
class CantFindRealFilePath(BadRequest)
```

## `CantForceVideoProcessing`

Error (tgforge.errors). `error_code` 400 with a description containing “can't force video processing”: Telegram sends “Bad Request: can't force video processing” (the error catalogue).

What to do: Waiting for a video to be processed before posting is a scheduling option of user accounts: a bot sends the video right away, without any scheduling state.

```python
class CantForceVideoProcessing(BadRequest)
```

## `CantForwardMessagesToSpecificMessageThread`

Error (tgforge.errors). `error_code` 400 with a description containing “can't forward messages to a specific message thread”: Telegram sends “Bad Request: can't forward messages to a specific message thread” (the error catalogue).

What to do: message_thread_id was given for a chat where forwarding into a thread is not possible: pass it only for a topic of a forum supergroup or of a bot's private chat with topics, and leave it out for any other chat.

```python
class CantForwardMessagesToSpecificMessageThread(BadRequest)
```

## `CantForwardScheduledMessages`

Error (tgforge.errors). `error_code` 400 with a description containing “can't forward scheduled messages”: Telegram sends “Bad Request: can't forward scheduled messages” (the error catalogue).

What to do: A message of message_ids is a scheduled one, not posted yet: only sent messages can be forwarded, so forward it after it is posted, with the id of the posted message.

```python
class CantForwardScheduledMessages(BadRequest)
```

## `CantGetStatAboutFile`

Error (tgforge.errors). `error_code` 400 with a description containing “can't get stat about the file”: Telegram sends “Bad Request: can't get stat about the file” (the error catalogue).

What to do: The Bot API server could not read the size and date of the local file it was given (a file:// URI on a local Bot API server): make the file readable by the user the server runs as, or upload it with InputFile.

```python
class CantGetStatAboutFile(BadRequest)
```

## `CantInitiateConversation`

Error (tgforge.errors). `error_code` 403 with a description containing “bot can't initiate conversation with a user”.

What to do: Bots cannot write first: the user must open the bot and press Start (send /start) before the bot can message them.

```python
class CantInitiateConversation(Forbidden)
```

## `CantMergeFiles`

Error (tgforge.errors). `error_code` 400 with a description containing “can't merge files”: Telegram sends “Bad Request: can't merge files …/… and …/….

What to do: tdlib found two records of one file whose sizes differ (both are in the message) and could not join them: pass the file_id exactly as received in an update, or upload the file again with InputFile.

```python
class CantMergeFiles(BadRequest)
```

## `CantMergeFilesDifferentEncryptionKeys`

Error (tgforge.errors). `error_code` 400 with a description containing “can't merge files.

What to do: tdlib found two records of one file with different encryption keys and could not join them: pass the file_id exactly as received in the update that carried the file, or upload the file again with InputFile.

```python
class CantMergeFilesDifferentEncryptionKeys(BadRequest)
```

## `CantMergeFilesFirstIdentifierIsInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “can't merge files.

What to do: tdlib, joining two records of one file, found no file for the first id (both ids are in the message), an internal error of the Bot API server's tdlib: send the request again; if it repeats, upload the file with InputFile.

```python
class CantMergeFilesFirstIdentifierIsInvalid(BadRequest)
```

## `CantMergeFilesSecondIdentifierIsInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “can't merge files.

What to do: tdlib, joining two records of one file, found no file for the second id (both ids are in the message), an internal error of the Bot API server's tdlib: send the request again; if it repeats, pass the file as InputFile instead of a file_id.

```python
class CantMergeFilesSecondIdentifierIsInvalid(BadRequest)
```

## `CantParseEntities`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities”.

What to do: The text is not valid for parse_mode: escape <, > and & in HTML (special characters in MarkdownV2) and close every tag; the description names the byte offset.

```python
class CantParseEntities(BadRequest)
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

## `CantUnpinAllMessages`

Error (tgforge.errors). `error_code` 400 with a description containing “can't unpin all messages”: Telegram sends “Bad Request: can't unpin all messages” (the error catalogue).

What to do: Telegram refused to unpin every message of this chat or topic at once: unpin them one by one with unpin_chat_message and a message_id, after checking that the bot may pin messages there.

```python
class CantUnpinAllMessages(BadRequest)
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
