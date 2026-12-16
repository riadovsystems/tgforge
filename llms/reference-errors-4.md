# Errors (4)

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

## `CommunityNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “community not found”: Telegram sends “Bad Request: community not found” (the error catalogue).

What to do: tdlib could not load a community it was asked about; communities are read and managed only by user accounts (tdlib refuses a bot's community requests first), so the Bot API never returns it.

```python
class CommunityNotFound(BadRequest)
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

## `CorrectOptionIdentifierMustBeOfTypeNumber`

Error (tgforge.errors). `error_code` 400 with a description containing “correct option identifier must be of type number”: Telegram sends “Bad Request: correct option identifier must be of type Number” (the error catalogue).

What to do: An item of correct_option_ids of send_poll (a quiz) is not a JSON number; the Bot API server takes no str here, not even one of digits. tgforge sends a list of int as numbers, so a str or another value was passed (a hand-built list or bot.call()): pass the 0-based int positions of the correct options.

```python
class CorrectOptionIdentifierMustBeOfTypeNumber(BadRequest)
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

## `CustomEmojiIdentifierMustBeOfTypeString`

Error (tgforge.errors). `error_code` 400 with a description containing “custom emoji identifier must be of type string”: Telegram sends “Bad Request: custom emoji identifier must be of type String” (the error catalogue).

What to do: An item of custom_emoji_ids of get_custom_emoji_stickers is not a str: the Bot API server takes these ids only as JSON strings, so an id passed as an int gets this error. Pass each id as a str, as received in MessageEntity.custom_emoji_id or Sticker.custom_emoji_id.

```python
class CustomEmojiIdentifierMustBeOfTypeString(BadRequest)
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

## `EmojiListMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse emoji list: …emoji list must be non-empty”, the text of `CantParseEmojiList` around “Bad Request: emoji list must be non-empty” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: emoji_list of set_sticker_emoji_list is an empty list: pass 1-20 emoji, such as ["👍"]. The empty emoji_list of an InputSticker gets the same text inside "Can't parse sticker: …" or "Can't parse InputSticker: …", which raise CantParseSticker and CantParseInputSticker.

```python
class EmojiListMustBeNonEmpty(CantParseEmojiList)
```

## `EmojiMustBeString`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse emoji list: …emoji must be a string”, the text of `CantParseEmojiList` around “Bad Request: emoji must be a string” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: An item of emoji_list of set_sticker_emoji_list is not a str (a number or None, for example): pass a list of 1-20 emoji, such as ["👍"]. The emoji_list of an InputSticker gets the same text inside "Can't parse sticker: …" or "Can't parse InputSticker: …", which raise CantParseSticker and CantParseInputSticker.

```python
class EmojiMustBeString(CantParseEmojiList)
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

## `EmptyChatIdSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse botcommandscope: …empty chat_id specified”, the text of `CantParseBotCommandScope` around “Bad Request: empty chat_id specified” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: The chat_id of a BotCommandScopeChat, BotCommandScopeChatAdministrators or BotCommandScopeChatMember (scope of set_my_commands, get_my_commands or delete_my_commands) is an empty str: pass the chat's int id or @username.

```python
class EmptyChatIdSpecified(CantParseBotCommandScope)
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

## `ExpectedInputPollOptionToBeObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inputpolloption: …expected inputpolloption to be an object”, the text of `CantParseInputPollOption` around “Bad Request: expected InputPollOption to be an Object” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: An item of options of send_poll is neither a str nor a JSON object (a number, None or a list): pass InputPollOption objects, such as InputPollOption(text="Yes").

```python
class ExpectedInputPollOptionToBeObject(CantParseInputPollOption)
```

## `ExpectedObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse botcommand: …expected an object”, the text of `CantParseBotCommand` around “Bad Request: expected an Object” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: An item of commands of set_my_commands is no JSON object (a str such as "/start", a number or a list): pass BotCommand objects, such as BotCommand(command="start", description="Start the bot"). The other parsers send the same text for an item that is no object inside their own text, which raises their class: an entity (CantParseMessageEntity), an item of errors (CantParsePassportElementError), reaction (CantParseReactionType), areas (CantParseInputStoryArea), media (CantParseInputMedia, CantParseInputPaidMedia, CantParseInputRichMessageMedia, FailedToParseInputPollMedia, FailedToParsePollOptionMedia) or a checklist (CantParseInputChecklist), or the outermost wrapper around them.

```python
class ExpectedObject(CantParseBotCommand)
```

## `ExpectedUnicodeEmoji`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse emoji list: …expected a unicode emoji”, the text of `CantParseEmojiList` around “Bad Request: expected a Unicode emoji” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: An item of emoji_list of set_sticker_emoji_list is not one Unicode emoji (a word, an emoticon such as ":)", or two emoji in one str): pass each emoji as an item of its own, such as ["👍", "🔥"]. The emoji_list of an InputSticker gets the same text inside "Can't parse sticker: …" or "Can't parse InputSticker: …", which raise CantParseSticker and CantParseInputSticker.

```python
class ExpectedUnicodeEmoji(CantParseEmojiList)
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

## `FailedToParseInputPollMedia`

Error (tgforge.errors). `error_code` 400 with a description containing “failed to parse inputpollmedia: ”: Telegram sends “Bad Request: failed to parse InputPollMedia: …” (the error catalogue).

What to do: media or explanation_media of send_poll is JSON but no valid InputPollMedia; the text after the colon says what is wrong ("media not found": media is empty or names an attach:// part missing from the request). Pass one of the InputPollMedia types with its media set; a link or a sticker is media of an InputPollOption only.

```python
class FailedToParseInputPollMedia(BadRequest)
```

## `FailedToParsePollOptionMedia`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inputpolloption: …failed to parse poll option media”, the text of `CantParseInputPollOption` around “Bad Request: failed to parse poll option media: …” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: The media of an InputPollOption in options of send_poll is no valid InputPollOptionMedia; the text after the colon says why ("media not found": media is empty or an attach:// name whose file is not in the request). Pass one of the InputPollOptionMedia types with its media set; an audio or a document is media of the poll itself (media of send_poll), not of an option.

```python
class FailedToParsePollOptionMedia(CantParseInputPollOption)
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

## `FieldKeywordsMustBeArray`

Error (tgforge.errors). `error_code` 400 with a description containing “field "keywords" must be an array”: Telegram sends “Bad Request: field "keywords" must be an Array” (the error catalogue).

What to do: keywords of set_sticker_keywords is JSON but no list (a number, a JSON string or an object). tgforge sends a list of str as a JSON array but a str as it is, so a str holding other JSON (a str of digits, for example) or a value of another type was passed: pass a list of str, such as ["cat"], or leave keywords out to remove them.

```python
class FieldKeywordsMustBeArray(BadRequest)
```

## `FieldPhoneNumberMustContainValidPhoneNumber`

Error (tgforge.errors). `error_code` 400 with a description containing “field "phone_number" must contain a valid phone number”: Telegram sends “Bad Request: field "phone_number" must contain a valid phone number” (the error catalogue).

What to do: An InlineQueryResultContact has an empty phone_number, or only spaces: give the contact's phone number.

```python
class FieldPhoneNumberMustContainValidPhoneNumber(BadRequest)
```

## `FieldQuoteRichTextsMustBeArray`

Error (tgforge.errors). `error_code` 400 with a description containing “field "quote_rich_texts" must be an array”: Telegram sends “Bad Request: field "quote_rich_texts" must be an Array” (the error catalogue).

What to do: quote_rich_texts of the reply_parameters is not a list (a single str or RichText given alone, for example): pass a list with one RichText for each quoted text, such as ["quoted words"]. A ReplyParameters takes a list there, so only a value of another type, a hand-built dict or bot.call() sends anything else.

```python
class FieldQuoteRichTextsMustBeArray(BadRequest)
```

## `FieldQuoteRichTextsMustNotContainNull`

Error (tgforge.errors). `error_code` 400 with a description containing “field "quote_rich_texts" must not contain null”: Telegram sends “Bad Request: field "quote_rich_texts" must not contain null” (the error catalogue).

What to do: An item of quote_rich_texts of the reply_parameters is None (JSON null): give every quoted text as a str or a RichText object, never None.

```python
class FieldQuoteRichTextsMustNotContainNull(BadRequest)
```

## `FieldReceiverUserIdOrCallbackQueryIdMustBe`

Error (tgforge.errors). `error_code` 400 with a description containing “field "receiver_user_id" or "callback_query_id" must be specified”: Telegram sends “Bad Request: field "receiver_user_id" or "callback_query_id" must be specified” (the error catalogue).

What to do: ephemeral_message_parameters of a send method has another field set, such as EphemeralMessageParameters(replace_callback_query_message=True), but neither receiver_user_id nor callback_query_id (or both are 0): give receiver_user_id (the user who will receive the message) or callback_query_id (an ephemeral reply to that callback query). An EphemeralMessageParameters with no field set sends an ordinary message instead.

```python
class FieldReceiverUserIdOrCallbackQueryIdMustBe(BadRequest)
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
