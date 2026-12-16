# Errors (2)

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

## `CantParseBotCommandScopeJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse botcommandscope json object”: Telegram sends “Bad Request: can't parse BotCommandScope JSON object” (the error catalogue).

What to do: scope of set_my_commands, get_my_commands or delete_my_commands is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass one of the BotCommandScope types (BotCommandScopeChat, BotCommandScopeAllPrivateChats, …) or leave scope out for the default scope.

```python
class CantParseBotCommandScopeJsonObject(BadRequest)
```

## `CantParseChatAdministratorRightsJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse chatadministratorrights json object”: Telegram sends “Bad Request: can't parse ChatAdministratorRights JSON object” (the error catalogue).

What to do: rights of set_my_default_administrator_rights is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a ChatAdministratorRights, or leave rights out to clear the default rights.

```python
class CantParseChatAdministratorRightsJsonObject(BadRequest)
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

What to do: custom_emoji_ids of get_custom_emoji_stickers is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of custom_emoji_id str values, even for one, not a bare str.

```python
class CantParseCustomEmojiIdentifiersJsonObject(BadRequest)
```

## `CantParseEmojiListJsonArray`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse emoji list json array”: Telegram sends “Bad Request: can't parse emoji list JSON array” (the error catalogue).

What to do: emoji_list of set_sticker_emoji_list is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of 1-20 emoji, even for one, not a bare str holding an emoji.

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

## `CantParseInlineQueryResultsButtonJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inline query results button json object”: Telegram sends “Bad Request: can't parse inline query results button JSON object” (the error catalogue).

What to do: button of answer_inline_query is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass an InlineQueryResultsButton.

```python
class CantParseInlineQueryResultsButtonJsonObject(BadRequest)
```

## `CantParseInputChecklistJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inputchecklist json object”: Telegram sends “Bad Request: can't parse InputChecklist JSON object” (the error catalogue).

What to do: checklist of send_checklist or edit_message_checklist is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass an InputChecklist.

```python
class CantParseInputChecklistJsonObject(BadRequest)
```

## `CantParseInputMediaJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse input media json object”: Telegram sends “Bad Request: can't parse input media JSON object” (the error catalogue).

What to do: media of edit_message_media or edit_ephemeral_message_media is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass one InputMedia object (InputMediaPhoto, InputMediaVideo, …).

```python
class CantParseInputMediaJsonObject(BadRequest)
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

## `CantParseJsonEncodedInlineQueryResults`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse json encoded inline query results”: Telegram sends “Bad Request: can't parse JSON encoded inline query results: …” (the error catalogue).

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

## `CantParseLinkPreviewOptionsJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse link preview options json object”: Telegram sends “Bad Request: can't parse link preview options JSON object” (the error catalogue).

What to do: link_preview_options of send_message, edit_message_text or edit_ephemeral_message_text is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a LinkPreviewOptions.

```python
class CantParseLinkPreviewOptionsJsonObject(BadRequest)
```

## `CantParseMaskPositionJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse mask position json object”: Telegram sends “Bad Request: can't parse mask position JSON object” (the error catalogue).

What to do: mask_position of set_sticker_mask_position (or of the old png_sticker form of add_sticker_to_set and create_new_sticker_set, which only bot.call() sends) is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a MaskPosition, or leave it out to remove the mask position.

```python
class CantParseMaskPositionJsonObject(BadRequest)
```

## `CantParseMediaJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse media json object”: Telegram sends “Bad Request: can't parse media JSON object” (the error catalogue).

What to do: media of send_media_group is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of 2-10 InputMedia objects (InputMediaPhoto, InputMediaVideo, …).

```python
class CantParseMediaJsonObject(BadRequest)
```

## `CantParseMenuButtonJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse menu button json object”: Telegram sends “Bad Request: can't parse menu button JSON object” (the error catalogue).

What to do: menu_button of set_chat_menu_button is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass MenuButtonCommands, MenuButtonWebApp or MenuButtonDefault, or leave it out for the default button.

```python
class CantParseMenuButtonJsonObject(BadRequest)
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

## `CantParsePricesJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse prices json object”: Telegram sends “Bad Request: can't parse prices JSON object” (the error catalogue).

What to do: prices of send_invoice or create_invoice_link is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of LabeledPrice objects.

```python
class CantParsePricesJsonObject(BadRequest)
```

## `CantParseReactionTypesJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse reaction types json object”: Telegram sends “Bad Request: can't parse reaction types JSON object” (the error catalogue).

What to do: reaction of set_message_reaction is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of ReactionType objects (ReactionTypeEmoji, ReactionTypeCustomEmoji, …), not a bare emoji str.

```python
class CantParseReactionTypesJsonObject(BadRequest)
```

## `CantParseReplyKeyboardMarkupJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse reply keyboard markup json object”: Telegram sends “Bad Request: can't parse reply keyboard markup JSON object” (the error catalogue).

What to do: reply_markup is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass InlineKeyboardMarkup, ReplyKeyboardMarkup, ReplyKeyboardRemove or ForceReply (tgforge.utils.keyboards builds the keyboards).

```python
class CantParseReplyKeyboardMarkupJsonObject(BadRequest)
```

## `CantParseReplyParametersJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse reply parameters json object”: Telegram sends “Bad Request: can't parse reply parameters JSON object” (the error catalogue).

What to do: reply_parameters is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a ReplyParameters.

```python
class CantParseReplyParametersJsonObject(BadRequest)
```

## `CantParseRichMessageJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse rich message json object”: Telegram sends “Bad Request: can't parse rich message JSON object” (the error catalogue).

What to do: rich_message of send_rich_message, send_rich_message_draft, edit_message_text or edit_ephemeral_message_text is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass an InputRichMessage.

```python
class CantParseRichMessageJsonObject(BadRequest)
```

## `CantParseShippingOptionsJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse shipping options json object”: Telegram sends “Bad Request: can't parse shipping options JSON object” (the error catalogue).

What to do: shipping_options of answer_shipping_query is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of ShippingOption objects.

```python
class CantParseShippingOptionsJsonObject(BadRequest)
```

## `CantParseStickerJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse sticker json object”: Telegram sends “Bad Request: can't parse sticker JSON object” (the error catalogue).

What to do: sticker of add_sticker_to_set or replace_sticker_in_set is empty or not valid JSON: pass an InputSticker with the file inside it. An InputFile passed as sticker itself is sent as a file part, leaving the parameter empty, and a str is sent as it is, so it would have to be JSON text.

```python
class CantParseStickerJsonObject(BadRequest)
```

## `CantParseStickersJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse stickers json object”: Telegram sends “Bad Request: can't parse stickers JSON object” (the error catalogue).

What to do: stickers of create_new_sticker_set is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of InputSticker objects.

```python
class CantParseStickersJsonObject(BadRequest)
```

## `CantParseStoryAreasJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse story areas json object”: Telegram sends “Bad Request: can't parse story areas JSON object” (the error catalogue).

What to do: areas of post_story or edit_story is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of StoryArea objects.

```python
class CantParseStoryAreasJsonObject(BadRequest)
```

## `CantParseStoryContentJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse story content json object”: Telegram sends “Bad Request: can't parse story content JSON object” (the error catalogue).

What to do: content of post_story or edit_story is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass InputStoryContentPhoto or InputStoryContentVideo, with the file inside it.

```python
class CantParseStoryContentJsonObject(BadRequest)
```

## `CantParseSuggestedPostParametersJsonObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse suggested post parameters json object”: Telegram sends “Bad Request: can't parse suggested post parameters JSON object” (the error catalogue).

What to do: suggested_post_parameters of a send, copy or forward method is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a SuggestedPostParameters.

```python
class CantParseSuggestedPostParametersJsonObject(BadRequest)
```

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
