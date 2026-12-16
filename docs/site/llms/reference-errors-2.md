# Errors (2)

## `CantForceVideoProcessing`

Error (tgforge.errors). `error_code` 400 with a description containing “can't force video processing”: Telegram sends “Bad Request: can't force video processing” (the error catalogue).

What to do: Waiting for a video to be processed before posting is a scheduling option of user accounts: a bot sends the video right away, without any scheduling state.

```python
class CantForceVideoProcessing(BadRequest)
```

## `CantForwardMessagesAsBusiness`

Error (tgforge.errors). `error_code` 400 with a description containing “can't forward messages as business”: Telegram sends “Bad Request: can't forward messages as business” (the error catalogue).

What to do: forward_message or copy_message got a business_connection_id, which neither method documents: messages can't be forwarded or copied on behalf of a business account, so send the content anew with the send method of its kind (send_message, send_photo, …) and business_connection_id.

```python
class CantForwardMessagesAsBusiness(BadRequest)
```

## `CantForwardMessagesToSpecificMessageThread`

Error (tgforge.errors). `error_code` 400 with a description containing “can't forward messages to a specific message thread”: Telegram sends “Bad Request: can't forward messages to a specific message thread” (the error catalogue).

What to do: message_thread_id was given for a chat where forwarding into a thread is not possible: pass it only for a topic of a forum supergroup or of a bot's private chat with topics, and leave it out for any other chat.

```python
class CantForwardMessagesToSpecificMessageThread(BadRequest)
```

## `CantForwardNegativeNumberOfMessages`

Error (tgforge.errors). `error_code` 400 with a description containing “can't forward negative number of messages”: Telegram sends “Bad Request: can't forward negative number of messages” (the error catalogue).

What to do: tdlib was asked to add a member to a basic group with a negative number of earlier messages to show them; the Bot API's methods never add members, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class CantForwardNegativeNumberOfMessages(BadRequest)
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

## `CantInviteMembersToPrivateChat`

Error (tgforge.errors). `error_code` 400 with a description containing “can't invite members to a private chat”: Telegram sends “Bad Request: can't invite members to a private chat” (the error catalogue).

What to do: An invite link method (export_chat_invite_link, create_chat_invite_link, edit_chat_invite_link, create_chat_subscription_invite_link, edit_chat_subscription_invite_link or revoke_chat_invite_link) got a private chat's chat_id: invite links exist for groups, supergroups and channels only.

```python
class CantInviteMembersToPrivateChat(BadRequest)
```

## `CantLeaveChannelDirectMessagesChatsLeaveParentChatInstead`

Error (tgforge.errors). `error_code` 400 with a description containing “can't leave channel direct messages chats; leave the parent chat instead”: Telegram sends “Bad Request: can't leave channel direct messages chats; leave the parent chat instead” (the error catalogue).

What to do: leave_chat got the chat_id of a channel's direct messages chat (Chat.is_direct_messages), which can't be left by itself: leave its parent channel (ChatFullInfo.parent_chat) instead.

```python
class CantLeaveChannelDirectMessagesChatsLeaveParentChatInstead(BadRequest)
```

## `CantLeavePrivateChats`

Error (tgforge.errors). `error_code` 400 with a description containing “can't leave private chats”: Telegram sends “Bad Request: can't leave private chats” (the error catalogue).

What to do: tdlib refused to leave a private chat while deleting a chat folder together with its chats, a user-only feature; the Bot API's methods never cause this (leave_chat for a private chat fails with ChatMemberStatusCantBeChangedInPrivateChats), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class CantLeavePrivateChats(BadRequest)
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

## `CantParseAcceptedGiftTypesJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse accepted gift types json object”: Telegram sends “Bad Request: can't parse accepted gift types JSON object” (the error catalogue).

What to do: accepted_gift_types of set_business_account_gift_settings is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass an AcceptedGiftTypes.

```python
class CantParseAcceptedGiftTypesJsonObject(BadRequest)
```

## `CantParseAddedUserIdsJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse added_user_ids json object”: Telegram sends “Bad Request: can't parse added_user_ids JSON object” (the error catalogue).

What to do: added_user_ids of set_managed_bot_access_settings is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of int user ids (up to 10), not a str such as "1,2".

```python
class CantParseAddedUserIdsJsonObject(BadRequest)
```

## `CantParseBotCommand`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse botcommand: ”: Telegram sends “Bad Request: can't parse BotCommand: …” (the error catalogue).

What to do: An item of commands of set_my_commands is no valid BotCommand; the text after the colon says why: no command or description, or a field of another type (an item that is no JSON object raises its subclass ExpectedObject). Pass a list of BotCommand objects, which always send both fields; a field error means a hand-built dict or str was sent (bot.call()).

```python
class CantParseBotCommand(BadRequest)
```

## `CantParseBotCommandScope`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse botcommandscope: ”: Telegram sends “Bad Request: can't parse BotCommandScope: …” (the error catalogue).

What to do: scope of set_my_commands, get_my_commands or delete_my_commands is JSON but no valid BotCommandScope; the text after the colon says why: a missing chat_id (BotCommandScopeChat, BotCommandScopeChatAdministrators, BotCommandScopeChatMember) or user_id, or a user_id of 0 or less (an unknown type raises its subclass UnsupportedTypeSpecified, an empty chat_id EmptyChatIdSpecified, a scope that is no JSON object BotCommandScopeMustBeObject). Pass one of the BotCommandScope types with its fields set.

```python
class CantParseBotCommandScope(BadRequest)
```

## `CantParseBotCommandScopeJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse botcommandscope json object”: Telegram sends “Bad Request: can't parse BotCommandScope JSON object” (the error catalogue).

What to do: scope of set_my_commands, get_my_commands or delete_my_commands is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass one of the BotCommandScope types (BotCommandScopeChat, BotCommandScopeAllPrivateChats, …) or leave scope out for the default scope.

```python
class CantParseBotCommandScopeJsonObject(BadRequest)
```

## `CantParseChatAdministratorRights`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse chatadministratorrights: ”: Telegram sends “Bad Request: can't parse ChatAdministratorRights: …” (the error catalogue).

What to do: rights of set_my_default_administrator_rights is JSON but no valid ChatAdministratorRights: one of its fields is not a boolean (the text after the colon says which; rights that are no JSON object raise its subclass ChatAdministratorRightsMustBeObject). A ChatAdministratorRights always sends booleans, so a hand-built dict or str was sent (bot.call()): pass a ChatAdministratorRights.

```python
class CantParseChatAdministratorRights(BadRequest)
```

## `CantParseChatAdministratorRightsJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse chatadministratorrights json object”: Telegram sends “Bad Request: can't parse ChatAdministratorRights JSON object” (the error catalogue).

What to do: rights of set_my_default_administrator_rights is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a ChatAdministratorRights, or leave rights out to clear the default rights.

```python
class CantParseChatAdministratorRightsJsonObject(BadRequest)
```

## `CantParseChatPermissions`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse chat permissions: ”: Telegram sends “Bad Request: can't parse chat permissions: …” (the error catalogue).

What to do: permissions of set_chat_permissions or restrict_chat_member is a JSON object, but one of its fields is not a boolean (the text after the colon names it). A ChatPermissions always sends booleans, so a hand-built dict or str was sent (bot.call()): pass a ChatPermissions.

```python
class CantParseChatPermissions(BadRequest)
```

## `CantParseCommandsJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse commands json object”: Telegram sends “Bad Request: can't parse commands JSON object” (the error catalogue).

What to do: commands of set_my_commands is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of BotCommand objects.

```python
class CantParseCommandsJsonObject(BadRequest)
```

## `CantParseCorrectOptionIdentifiersJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse correct option identifiers json object”: Telegram sends “Bad Request: can't parse correct option identifiers JSON object” (the error catalogue).

What to do: correct_option_ids of a quiz sent with send_poll is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of the 0-based indexes of the correct options, such as [0].

```python
class CantParseCorrectOptionIdentifiersJsonObject(BadRequest)
```

## `CantParseCountryCodesJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse country_codes json object”: Telegram sends “Bad Request: can't parse country_codes JSON object” (the error catalogue).

What to do: country_codes of send_poll is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of two-letter country codes, such as ["US"], not a bare "US".

```python
class CantParseCountryCodesJsonObject(BadRequest)
```

## `CantParseCustomEmojiIdentifiersJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse custom emoji identifiers json object”: Telegram sends “Bad Request: can't parse custom emoji identifiers JSON object” (the error catalogue).

What to do: custom_emoji_ids of get_custom_emoji_stickers is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of custom_emoji_id str values (a bare id, all digits, gets "Expected an Array of custom emoji identifiers" instead).

```python
class CantParseCustomEmojiIdentifiersJsonObject(BadRequest)
```

## `CantParseEmojiList`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse emoji list: ”: Telegram sends “Bad Request: can't parse emoji list: …” (the error catalogue).

What to do: emoji_list of set_sticker_emoji_list is JSON but no valid list of emoji; the text after the colon says why: no JSON array (an empty list raises its subclass EmojiListMustBeNonEmpty, more than 20 items TooManyEmojiSpecified, an item that is not a str EmojiMustBeString, an item that is not one Unicode emoji ExpectedUnicodeEmoji). Pass a list of 1-20 emoji, such as ["👍"].

```python
class CantParseEmojiList(BadRequest)
```

## `CantParseEmojiListJsonArray`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse emoji list json array”: Telegram sends “Bad Request: can't parse emoji list JSON array” (the error catalogue).

What to do: emoji_list of set_sticker_emoji_list is missing (only bot.call() can leave it out) or not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of 1-20 emoji, even for one, not a bare str holding an emoji.

```python
class CantParseEmojiListJsonArray(BadRequest)
```

## `CantParseEntities`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities”.

What to do: The text is not valid for parse_mode: escape <, > and & in HTML (special characters in MarkdownV2) and close every tag; the description names the byte offset.

```python
class CantParseEntities(BadRequest)
```

## `CantParseEphemeralMessageParametersJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse ephemeralmessageparameters json object”: Telegram sends “Bad Request: can't parse EphemeralMessageParameters JSON object” (the error catalogue).

What to do: ephemeral_message_parameters of a send method is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass an EphemeralMessageParameters.

```python
class CantParseEphemeralMessageParametersJsonObject(BadRequest)
```

## `CantParseErrorsJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse errors json object”: Telegram sends “Bad Request: can't parse errors JSON object” (the error catalogue).

What to do: errors of set_passport_data_errors is missing (only bot.call() can leave it out) or not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of PassportElementError objects (PassportElementErrorDataField, …).

```python
class CantParseErrorsJsonObject(BadRequest)
```

## `CantParseInlineKeyboardButton`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inlinekeyboardbutton: ”: Telegram sends “Bad Request: can't parse InlineKeyboardButton: …” (the error catalogue).

What to do: A button of the inline_keyboard of an InlineKeyboardMarkup (reply_markup) is no valid InlineKeyboardButton; the text after the colon says why: no text, a button with text only (an inline button needs one action field, such as callback_data or url), or an unknown style (an invalid login_url bot_username raises its subclass LoginUrlBotUsernameIsInvalid, a button that is no JSON object InlineKeyboardButtonMustBeObject). Give each InlineKeyboardButton text and exactly one action field. In the reply_markup of a result of answer_inline_query the text comes inside "Can't parse InlineQueryResult: …" and raises CantParseInlineQueryResult, the outermost wrapper.

```python
class CantParseInlineKeyboardButton(BadRequest)
```

## `CantParseInlineQueryResult`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inlinequeryresult: ”: Telegram sends “Bad Request: can't parse InlineQueryResult: …” (the error catalogue).

What to do: An item of results of answer_inline_query is no valid InlineQueryResult; the text after the colon says which field and why: a missing field, or an item of its reply_markup, caption_entities or input_message_content (the entities, prices or suggested tip amounts of the content, the blocks or media of a rich message) whose own "Can't parse …: …" text follows, such as "Can't parse InlineKeyboardButton: …": they all raise this class, the outermost wrapper (an item that is no JSON object raises its subclass InlineQueryResultMustBeObject, an unknown type IsUnsupportedForInlineQueryResult, an article whose input_message_content holds no content InputMessageContentIsNotSpecified, and an invoice payload that is no valid UTF-8 InputInvoiceMessageContentPayloadMustBeEncodedIn). Pass InlineQueryResult objects with their required fields set. A text that can't be parsed with parse_mode raises CantParseEntities, and an empty legacy message_text field (no input_message_content) MessageTextIsEmpty.

```python
class CantParseInlineQueryResult(BadRequest)
```

## `CantParseInlineQueryResultsButton`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inline query results button: ”: Telegram sends “Bad Request: can't parse inline query results button: …” (the error catalogue).

What to do: button of answer_inline_query is JSON but no valid InlineQueryResultsButton; the text after the colon says why: no text, or a web_app without url (a button that is no JSON object raises its subclass InlineQueryResultsButtonMustBeObject, one with neither start_parameter nor web_app InlineQueryResultsButtonMustHaveExactlyOneOptional). Pass an InlineQueryResultsButton with text and exactly one of start_parameter or web_app.

```python
class CantParseInlineQueryResultsButton(BadRequest)
```

## `CantParseInlineQueryResultsButtonJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inline query results button json object”: Telegram sends “Bad Request: can't parse inline query results button JSON object” (the error catalogue).

What to do: button of answer_inline_query is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass an InlineQueryResultsButton.

```python
class CantParseInlineQueryResultsButtonJsonObject(BadRequest)
```

## `CantParseInputChecklist`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inputchecklist: ”: Telegram sends “Bad Request: can't parse InputChecklist: …” (the error catalogue).

What to do: checklist of send_checklist or edit_message_checklist is JSON but no valid InputChecklist; the text after the colon says why: no JSON object, no title or tasks, a title_entities item that can't be parsed, or a task ("Can't parse InputChecklistTask: …" follows: no JSON object, no id or text, or a text_entities item that can't be parsed); a parse_mode error raises CantParseEntities. Pass an InputChecklist with a title and a list of InputChecklistTask objects, each with an id and a text.

Also sent only inside its text, with no class of its own: “can't parse InputChecklistTask: …”. What to do: An item of tasks of an InputChecklist is no valid InputChecklistTask (no JSON object, no id or text, or a text_entities item that can't be parsed). The Bot API server reads tasks only inside checklist of send_checklist and edit_message_checklist, so this text comes only after "Can't parse InputChecklist: ": give each InputChecklistTask an id and a text.

```python
class CantParseInputChecklist(BadRequest)
```

## `CantParseInputChecklistJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inputchecklist json object”: Telegram sends “Bad Request: can't parse InputChecklist JSON object” (the error catalogue).

What to do: checklist of send_checklist or edit_message_checklist is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass an InputChecklist.

```python
class CantParseInputChecklistJsonObject(BadRequest)
```

## `CantParseInputMedia`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inputmedia: ”: Telegram sends “Bad Request: can't parse InputMedia: …” (the error catalogue).

What to do: An item of media of send_media_group, or media of edit_message_media or edit_ephemeral_message_media, is no valid InputMedia; the text after the colon says why: "media not found" (media is empty, or an attach:// name whose file is not in the request: pass a file_id, a URL or an InputFile), "Photo not found" (the photo of an InputMediaLivePhoto, the same way), a type the method does not take, or a caption_entities item that can't be parsed ("Can't parse MessageEntity: …" follows: pass MessageEntity objects with offset, length and type). A caption parse_mode error raises CantParseEntities.

```python
class CantParseInputMedia(BadRequest)
```

## `CantParseInputMediaJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse input media json object”: Telegram sends “Bad Request: can't parse input media JSON object” (the error catalogue).

What to do: media of edit_message_media or edit_ephemeral_message_media is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass one InputMedia object (InputMediaPhoto, InputMediaVideo, …).

```python
class CantParseInputMediaJsonObject(BadRequest)
```

## `CantParseInputPaidMedia`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inputpaidmedia: ”: Telegram sends “Bad Request: can't parse InputPaidMedia: …” (the error catalogue).

What to do: An item of media of send_paid_media (or the paid_media / extended_media of send_invoice, which the Bot API docs don't list, reachable only with bot.call()) is no valid InputPaidMedia; the text after the colon says why: "media not found" (media is empty, or an attach:// name whose file is not in the request: pass a file_id, a URL or an InputFile), "Photo not found" (the photo of an InputPaidMediaLivePhoto, the same way), or an unknown type.

```python
class CantParseInputPaidMedia(BadRequest)
```

## `CantParseInputPaidMediaJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse input paid media json object”: Telegram sends “Bad Request: can't parse input paid media JSON object” (the error catalogue).

What to do: paid_media (or extended_media) of sendInvoice or createInvoiceLink, parameters the Bot API server reads though its docs don't list them (tgforge's send_invoice and create_invoice_link don't take them; only bot.call() sends them), is not valid JSON: pass one InputPaidMedia object there, not a str that is not JSON text.

```python
class CantParseInputPaidMediaJsonObject(BadRequest)
```

## `CantParseInputPollMediaJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inputpollmedia json object”: Telegram sends “Bad Request: can't parse InputPollMedia JSON object” (the error catalogue).

What to do: media or explanation_media of send_poll is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass one InputPollMedia object (InputMediaPhoto, InputMediaLocation, …).

```python
class CantParseInputPollMediaJsonObject(BadRequest)
```

## `CantParseInputPollOption`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inputpolloption: ”: Telegram sends “Bad Request: can't parse InputPollOption: …” (the error catalogue).

What to do: An item of options of send_poll is no valid InputPollOption; the text after the colon says why: no text, or a text_entities item that can't be parsed (a text_parse_mode error raises CantParseEntities, its media its subclass FailedToParsePollOptionMedia, and an item that is neither a str nor a JSON object its subclass ExpectedInputPollOptionToBeObject). Pass InputPollOption objects with their text set.

```python
class CantParseInputPollOption(BadRequest)
```

## `CantParseInputRichBlock`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inputrichblock: ”: Telegram sends “Bad Request: can't parse InputRichBlock: …” (the error catalogue).

What to do: A block of an InputRichMessage (rich_message of send_rich_message, send_rich_message_draft, edit_message_text, edit_ephemeral_message_text, or an InputRichMessageContent of the one result of save_prepared_inline_message, answer_web_app_query or answer_guest_query), or a block nested in one, is no valid InputRichBlock; the text after the colon says which field and why, also for a list item, a table cell or a button of a block ("Can't parse InputRichBlockListItem: …", "Can't parse PageBlockTableCell: …" or "Can't parse RichMessageButton: …" follows): they all raise this class, the outermost wrapper. Pass InputRichBlock objects with their required fields set: each InputRichBlockListItem with its blocks, each RichBlockTableCell with an align of left, center or right and a valign of top, middle or bottom, each RichMessageButton with text and exactly one action field. A block, a list item, a caption, a table cell or a button that is no JSON object raises its subclass ObjectExpectedAsInputRichMessageBlock, ObjectExpectedAsInputRichBlockListItem, RichBlockCaptionMustBeObject, RichBlockTableCellMustBeObject or InlineButtonMustBeObject; an align or a valign of another value InvalidHorizontalAlignmentSpecified or InvalidVerticalAlignmentSpecified, the media of a media block of another type UnexpectedMediaType, a RichText of an unknown type UnsupportedRichTextType, and a RichText that is a number or a boolean InvalidRichTextSpecified, a login_url with a bot_username BotUsernameMustBeEmptyForLoginUrlButtonsInRich, the items of a list block that are no list ExpectedArrayOfInputRichBlockListItem, and a row of a table's cells that is no list ExpectedArrayOfPageBlockTableCell. A block inside answer_inline_query's results raises CantParseInlineQueryResult.

Also sent only inside its text, with no class of its own: “can't parse InputRichBlockListItem: …”. What to do: An item of items of an InputRichBlockList is no valid InputRichBlockListItem (one of its blocks; an item that is no JSON object raises the subclass ObjectExpectedAsInputRichBlockListItem). The Bot API server reads list items only inside a block of an InputRichMessage, so this text comes only after "Can't parse InputRichBlock: " (in a result of answer_inline_query that text comes inside "Can't parse InlineQueryResult: …" in turn): give each InputRichBlockListItem its blocks.

Also sent only inside its text, with no class of its own: “can't parse PageBlockTableCell: …”. What to do: A cell of cells of an InputRichBlockTable is no valid RichBlockTableCell (a field of its text; an align other than left, center and right, a valign other than top, middle and bottom, or a cell that is no JSON object raises the subclass InvalidHorizontalAlignmentSpecified, InvalidVerticalAlignmentSpecified or RichBlockTableCellMustBeObject). The Bot API server reads table cells only inside a block of an InputRichMessage, so this text comes only after "Can't parse InputRichBlock: " (in a result of answer_inline_query that text comes inside "Can't parse InlineQueryResult: …" in turn): pass RichBlockTableCell objects.

Also sent only inside its text, with no class of its own: “can't parse RichMessageButton: …”. What to do: A button of buttons of an InputRichBlockButtons is no valid RichMessageButton (its text, an unknown style, or a button with no action field; a button that is no JSON object raises the subclass InlineButtonMustBeObject, a bot_username in a login_url BotUsernameMustBeEmptyForLoginUrlButtonsInRich). The Bot API server reads these buttons only inside a block of an InputRichMessage, so this text comes only after "Can't parse InputRichBlock: " (in a result of answer_inline_query that text comes inside "Can't parse InlineQueryResult: …" in turn): give each RichMessageButton text and exactly one action field.

```python
class CantParseInputRichBlock(BadRequest)
```

## `CantParseInputRichMessageMedia`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inputrichmessagemedia: ”: Telegram sends “Bad Request: can't parse InputRichMessageMedia: …” (the error catalogue).

What to do: An item of media of an InputRichMessage given as markdown or html is no valid InputRichMessageMedia; the text after the colon says why: no JSON object, no id or media, or its media ("media not found": empty, or an attach:// name whose file is not in the request). Give each InputRichMessageMedia an id and its media. Inside answer_inline_query's results the text raises CantParseInlineQueryResult, the outermost wrapper.

```python
class CantParseInputRichMessageMedia(BadRequest)
```

## `CantParseInputSticker`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inputsticker: ”: Telegram sends “Bad Request: can't parse InputSticker: …” (the error catalogue).

What to do: An item of stickers of create_new_sticker_set is no valid InputSticker; the text after the colon says why: an item that is no JSON object (a file_id str, for example), "sticker not found" (sticker is empty, or an attach:// name whose file is not in the request), an unknown format, an emoji_list that is empty, longer than 20 or holds no Unicode emoji, an invalid mask_position, or a keyword that is not a str. Pass InputSticker objects with sticker, format and emoji_list set.

```python
class CantParseInputSticker(BadRequest)
```

## `CantParseInputStoryArea`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inputstoryarea: ”: Telegram sends “Bad Request: can't parse InputStoryArea: …” (the error catalogue).

What to do: An item of areas of post_story or edit_story is no valid StoryArea; the text after the colon says why: no JSON object, a missing position field, or the reaction_type of a suggested reaction ("can't parse ReactionType: …" follows: no emoji or custom_emoji_id, or a type other than emoji and custom_emoji); an unknown area type raises its subclass InvalidStoryAreaTypeSpecified, and a background_color of a weather area outside 0-0xFFFFFFFF InvalidBackgroundColorSpecified. Pass StoryArea objects with their position and type set, a suggested reaction with a ReactionTypeEmoji or ReactionTypeCustomEmoji.

```python
class CantParseInputStoryArea(BadRequest)
```

## `CantParseJsonEncodedInlineQueryResults`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse json encoded inline query results: ”: Telegram sends “Bad Request: can't parse JSON encoded inline query results: …” (the error catalogue).

What to do: results of answer_inline_query is not valid JSON (the text after the colon is the JSON parser's reason); tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of InlineQueryResult objects (InlineQueryResultArticle, InlineQueryResultPhoto, …).

```python
class CantParseJsonEncodedInlineQueryResults(BadRequest)
```

## `CantParseJsonEncodedWebViewQueryResults`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse json encoded web view query results”: Telegram sends “Bad Request: can't parse JSON encoded web view query results …” (the error catalogue).

What to do: result of answer_web_app_query, answer_guest_query or save_prepared_inline_message is not valid JSON (the JSON parser's reason follows); tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass one InlineQueryResult object.

```python
class CantParseJsonEncodedWebViewQueryResults(BadRequest)
```

## `CantParseKeyboardButtonJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse keyboard button json object”: Telegram sends “Bad Request: can't parse keyboard button JSON object” (the error catalogue).

What to do: button of save_prepared_keyboard_button is missing (only bot.call() can leave it out) or not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a KeyboardButton with request_users, request_chat or request_managed_bot.

```python
class CantParseKeyboardButtonJsonObject(BadRequest)
```

## `CantParseKeywordsJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse keywords json object”: Telegram sends “Bad Request: can't parse keywords JSON object” (the error catalogue).

What to do: keywords of set_sticker_keywords is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of str, even for one keyword, not a bare str.

```python
class CantParseKeywordsJsonObject(BadRequest)
```

## `CantParseLabeledPrice`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse labeledprice: ”: Telegram sends “Bad Request: can't parse LabeledPrice: …” (the error catalogue).

What to do: An item of prices of send_invoice or create_invoice_link (or of an InputInvoiceMessageContent of the one result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) is no valid LabeledPrice; the text after the colon says why: no label or amount (an empty label raises its subclass LabeledPriceLabelMustBeNonEmpty, an item that is no JSON object LabeledPriceMustBeObject). Pass LabeledPrice objects with a non-empty label and an int amount. The prices of a ShippingOption raise CantParseShippingOption, and those of a result of answer_inline_query CantParseInlineQueryResult, the outermost wrapper.

```python
class CantParseLabeledPrice(BadRequest)
```

## `CantParseLinkPreviewOptionsJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse link preview options json object”: Telegram sends “Bad Request: can't parse link preview options JSON object” (the error catalogue).

What to do: link_preview_options of send_message, edit_message_text or edit_ephemeral_message_text is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a LinkPreviewOptions.

```python
class CantParseLinkPreviewOptionsJsonObject(BadRequest)
```

## `CantParseMaskPosition`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse mask position: ”: Telegram sends “Bad Request: can't parse mask position: …” (the error catalogue).

What to do: mask_position of set_sticker_mask_position is JSON but no valid MaskPosition; the text after the colon says why: no point, x_shift, y_shift or scale, or one of another type (a mask_position that is no JSON object raises its subclass MaskPositionMustBeObject, a point other than forehead, eyes, mouth and chin WrongPointSpecifiedInMaskPosition). Pass a MaskPosition, or leave mask_position out to remove it.

```python
class CantParseMaskPosition(BadRequest)
```

## `CantParseMaskPositionJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse mask position json object”: Telegram sends “Bad Request: can't parse mask position JSON object” (the error catalogue).

What to do: mask_position of set_sticker_mask_position (or of the old png_sticker form of add_sticker_to_set, replace_sticker_in_set and create_new_sticker_set, which only bot.call() sends) is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a MaskPosition, or leave it out to remove the mask position.

```python
class CantParseMaskPositionJsonObject(BadRequest)
```

## `CantParseMaxTipAmountAsNumber`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse "max_tip_amount" as number”: Telegram sends “Bad Request: can't parse "max_tip_amount" as Number” (the error catalogue).

What to do: max_tip_amount of send_invoice or create_invoice_link is no plain integer as the Bot API server reads it: a float (100.0 too), a boolean, a str such as "1.45" or "10 USD", or a number outside the int64 range. tgforge sends an int as its digits: pass an int in the smallest units of the currency, such as 145 for US$ 1.45.

```python
class CantParseMaxTipAmountAsNumber(BadRequest)
```

## `CantParseMediaJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse media json object”: Telegram sends “Bad Request: can't parse media JSON object” (the error catalogue).

What to do: media of send_media_group is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of 2-10 InputMedia objects (InputMediaPhoto, InputMediaVideo, …).

```python
class CantParseMediaJsonObject(BadRequest)
```

## `CantParseMenuButton`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse menu button: ”: Telegram sends “Bad Request: can't parse menu button: …” (the error catalogue).

What to do: menu_button of set_chat_menu_button is JSON but no valid MenuButton; the text after the colon says why: a MenuButtonWebApp without text or web_app (an unknown type raises its subclass MenuButtonHasUnsupportedType, a menu_button that is no JSON object MenuButtonMustBeObject). Pass MenuButtonCommands, MenuButtonWebApp or MenuButtonDefault.

```python
class CantParseMenuButton(BadRequest)
```

## `CantParseMenuButtonJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse menu button json object”: Telegram sends “Bad Request: can't parse menu button JSON object” (the error catalogue).

What to do: menu_button of set_chat_menu_button is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass MenuButtonCommands, MenuButtonWebApp or MenuButtonDefault, or leave it out for the default button.

```python
class CantParseMenuButtonJsonObject(BadRequest)
```

## `CantParseMessageEntity`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse messageentity: ”: Telegram sends “Bad Request: can't parse MessageEntity: …” (the error catalogue).

What to do: An item of an entities parameter of the method (entities, caption_entities, question_entities, …) is no valid MessageEntity; the text after the colon says why: no JSON object, no offset or length, an unknown type, or a field its type needs (url, user, custom_emoji_id, unix_time, date_time_format) missing or not valid. Pass MessageEntity objects with offset, length and type. The entities of an InputMedia, an InputPollOption, an InputChecklist or its tasks, or a result of answer_inline_query come inside that object's text and raise its class instead, the outermost wrapper.

```python
class CantParseMessageEntity(BadRequest)
```

## `CantParseMessageIdentifierAsNumber`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse message identifier as a number”: Telegram sends “Bad Request: can't parse message identifier as a Number” (the error catalogue).

What to do: An item of message_ids of forward_messages, copy_messages, delete_messages or delete_business_messages is a number or a str that is no plain 32-bit integer: a float (5.0 too), a str such as "5a", or an int over 2147483647 (an item that is neither a number nor a str raises MessageIdentifierMustBeNumber). Pass the int ids as a Message gave them, such as message.message_id.

```python
class CantParseMessageIdentifierAsNumber(BadRequest)
```

## `CantParseMessageIdsJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse message_ids json object”: Telegram sends “Bad Request: can't parse message_ids JSON object” (the error catalogue).

What to do: message_ids of forward_messages, copy_messages, delete_messages or delete_business_messages is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed, such as "1,2" (a bare id, all digits, gets "Expected an Array of message identifiers" instead): pass a list of int ids, such as [message.message_id].

```python
class CantParseMessageIdsJsonObject(BadRequest)
```

## `CantParseOptionsJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse options json object”: Telegram sends “Bad Request: can't parse options JSON object” (the error catalogue).

What to do: options of send_poll is missing (only bot.call() can leave it out) or not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of InputPollOption objects.

```python
class CantParseOptionsJsonObject(BadRequest)
```

## `CantParsePaidMediaJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse paid media json object”: Telegram sends “Bad Request: can't parse paid media JSON object” (the error catalogue).

What to do: media of send_paid_media is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of InputPaidMedia objects (InputPaidMediaPhoto, InputPaidMediaVideo, …).

```python
class CantParsePaidMediaJsonObject(BadRequest)
```

## `CantParsePassportElementError`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse passportelementerror: ”: Telegram sends “Bad Request: can't parse PassportElementError: …” (the error catalogue).

What to do: An item of errors of set_passport_data_errors is no valid PassportElementError; the text after the colon says why: no JSON object, or a missing field, such as message or the hash of its source (an unknown type raises its subclass WrongTelegramPassportElementTypeSpecified, an unknown source WrongSourceSpecified, a hash that is not valid base64 HashIsntValidBase64EncodedString, an item of file_hashes that is not a str HashMustBeString). Pass PassportElementError objects with their source, type, message and hashes as received.

```python
class CantParsePassportElementError(BadRequest)
```

## `CantParsePermissionsJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse permissions json object”: Telegram sends “Bad Request: can't parse permissions JSON object” (the error catalogue).

What to do: permissions of set_chat_permissions or restrict_chat_member is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a ChatPermissions.

```python
class CantParsePermissionsJsonObject(BadRequest)
```

## `CantParsePhotoJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse photo json object”: Telegram sends “Bad Request: can't parse photo JSON object” (the error catalogue).

What to do: photo of set_my_profile_photo or set_business_account_profile_photo is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass InputProfilePhotoStatic or InputProfilePhotoAnimated, with the file inside it.

```python
class CantParsePhotoJsonObject(BadRequest)
```

## `CantParsePreparedKeyboardButton`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse keyboard button: ”: Telegram sends “Bad Request: can't parse keyboard button: …” (the error catalogue).

What to do: button of save_prepared_keyboard_button is JSON but no valid KeyboardButton; the text after the colon says why: neither a str nor a JSON object, no text, or an unknown style. Pass a KeyboardButton with its text and one of request_users, request_chat or request_managed_bot set.

```python
class CantParsePreparedKeyboardButton(BadRequest)
```

## `CantParsePricesJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse prices json object”: Telegram sends “Bad Request: can't parse prices JSON object” (the error catalogue).

What to do: prices of send_invoice or create_invoice_link is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of LabeledPrice objects.

```python
class CantParsePricesJsonObject(BadRequest)
```

## `CantParseReactionType`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse reactiontype: ”: Telegram sends “Bad Request: can't parse ReactionType: …” (the error catalogue).

What to do: An item of reaction of set_message_reaction is no valid ReactionType; the text after the colon says why: no JSON object, or no emoji or custom_emoji_id (a type other than emoji and custom_emoji raises its subclass InvalidReactionTypeSpecified). Pass ReactionTypeEmoji or ReactionTypeCustomEmoji. The reaction_type of a suggested reaction story area comes inside "Can't parse InputStoryArea: …" and raises CantParseInputStoryArea for every reason, the outermost wrapper.

```python
class CantParseReactionType(BadRequest)
```

## `CantParseReactionTypesJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse reaction types json object”: Telegram sends “Bad Request: can't parse reaction types JSON object” (the error catalogue).

What to do: reaction of set_message_reaction is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of ReactionType objects (ReactionTypeEmoji, ReactionTypeCustomEmoji, …), not a bare emoji str.

```python
class CantParseReactionTypesJsonObject(BadRequest)
```
