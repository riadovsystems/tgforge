# Errors (11)

## `TopicHasNoDrafts`

Error (tgforge.errors). `error_code` 400 with a description containing “topic has no drafts”: Telegram sends “Bad Request: topic has no drafts” (the error catalogue).

What to do: The topic the draft was meant for cannot hold drafts: if this comes from send_message_draft or send_rich_message_draft with message_thread_id, leave the draft out and send the final message directly.

```python
class TopicHasNoDrafts(BadRequest)
```

## `TopicNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “topic not found”: Telegram sends “Bad Request: topic not found” (the error catalogue).

What to do: direct_messages_topic_id names no topic of this channel's direct messages chat (gone, or of another chat): take it from Message.direct_messages_topic.topic_id of a message in that chat.

```python
class TopicNotFound(BadRequest)
```

## `TopicNotModified`

Error (tgforge.errors). `error_code` 400 with a description containing “topic_not_modified”: Telegram sends “Bad Request: TOPIC_NOT_MODIFIED” (the error catalogue).

What to do: The topic already is as the request asks (TOPIC_NOT_MODIFIED), as when edit_forum_topic gets the topic's current name and icon: skip a call that would change nothing, or ignore this error.

```python
class TopicNotModified(BadRequest)
```

## `TotalPriceIsTooBig`

Error (tgforge.errors). `error_code` 400 with a description containing “total price is too big”: Telegram sends “Bad Request: total price is too big” (the error catalogue).

What to do: The LabeledPrice amounts of the prices of send_invoice, create_invoice_link, an InputInvoiceMessageContent or a ShippingOption add up to over 999999999999 in the smallest units of the currency: lower them.

```python
class TotalPriceIsTooBig(BadRequest)
```

## `TotalPriceMustBePositive`

Error (tgforge.errors). `error_code` 400 with a description containing “total price must be positive”: Telegram sends “Bad Request: total price must be positive” (the error catalogue).

What to do: The LabeledPrice amounts of the prices of send_invoice, create_invoice_link, an InputInvoiceMessageContent or a ShippingOption add up to 0 or less (a negative amount, such as a discount, outweighs the rest): make their sum positive.

```python
class TotalPriceMustBePositive(BadRequest)
```

## `TrendingStickerSetsWereUpdated`

Error (tgforge.errors). `error_code` 400 with a description containing “trending sticker sets were updated”: Telegram sends “Bad Request: trending sticker sets were updated” (the error catalogue).

What to do: tdlib's list of trending sticker sets (a list for user accounts) changed while more of it was being loaded; no Bot API method asks for trending sticker sets, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class TrendingStickerSetsWereUpdated(BadRequest)
```

## `TriedToSendTooManyStoriesAboveDailyLimit`

Error (tgforge.errors). `error_code` 400 with a description containing “tried to send too many stories above daily limit”: Telegram sends “Bad Request: tried to send too many stories above daily limit” (the error catalogue).

What to do: tdlib gives each story it posts a temporary identifier, counted per chat since the Bot API server started, and ran out of them after about 147 million stories posted for the same business account; the count starts again when the Bot API server restarts.

```python
class TriedToSendTooManyStoriesAboveDailyLimit(BadRequest)
```

## `TypeMustBeNonNull`

Error (tgforge.errors). `error_code` 400 with a description containing “type must be non-null”: Telegram sends “Bad Request: type must be non-null” (the error catalogue).

What to do: tdlib got a chat or profile photo made from a sticker, without the type of that sticker; no Bot API method sets such a photo, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class TypeMustBeNonNull(BadRequest)
```

## `UnallowedCharactersInStartParameterAreUsed`

Error (tgforge.errors). `error_code` 400 with a description containing “unallowed characters in start_parameter are used”: Telegram sends “Bad Request: unallowed characters in start_parameter are used” (the error catalogue).

What to do: The start_parameter of answer_inline_query's InlineQueryResultsButton may contain only A-Z, a-z, 0-9, _ and -: encode other data, e.g. with base64.urlsafe_b64encode and the trailing "=" stripped.

```python
class UnallowedCharactersInStartParameterAreUsed(BadRequest)
```

## `UnallowedChatSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “unallowed chat specified”: Telegram sends “Bad Request: unallowed chat specified” (the error catalogue).

What to do: tdlib was asked for the Telegram Stars of a chat that is neither a user nor a channel; get_my_star_balance and get_star_transactions always ask for the bot's own, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class UnallowedChatSpecified(BadRequest)
```

## `UnallowedDocumentMimeType`

Error (tgforge.errors). `error_code` 400 with a description containing “unallowed document mime type”: Telegram sends “Bad Request: unallowed document MIME type” (the error catalogue).

What to do: An InlineQueryResultDocument given by document_url has a mime_type other than "application/pdf" or "application/zip", the only files Telegram sends by URL in inline mode: fix mime_type, or send another kind of file as an InlineQueryResultCachedDocument with the file_id of an uploaded copy.

```python
class UnallowedDocumentMimeType(BadRequest)
```

## `UnallowedInlineMessageContentType`

Error (tgforge.errors). `error_code` 400 with a description containing “unallowed inline message content type”: Telegram sends “Bad Request: unallowed inline message content type” (the error catalogue).

What to do: tdlib got an inline query result whose message is a kind it can't send for that result; the Bot API server builds only the kinds tdlib takes (the InputMessageContent types and the result's own media), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class UnallowedInlineMessageContentType(BadRequest)
```

## `UnallowedMediaSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “unallowed media specified”: Telegram sends “Bad Request: unallowed media specified” (the error catalogue).

What to do: A media item of the rich message is of a kind or source Telegram does not allow there: use the InputMedia types InputRichMessageMedia.media lists, and in send_rich_message_draft only files already on Telegram (a file_id).

```python
class UnallowedMediaSpecified(BadRequest)
```

## `UnallowedMessageContentSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “unallowed message content specified”: Telegram sends “Bad Request: unallowed message content specified” (the error catalogue).

What to do: This kind of content is not allowed where it is going (an inline or business message, an album, paid media, an edit that changes the kind of message): send it with the method made for that content.

```python
class UnallowedMessageContentSpecified(BadRequest)
```

## `UnallowedVideoMimeType`

Error (tgforge.errors). `error_code` 400 with a description containing “unallowed video mime type”: Telegram sends “Bad Request: unallowed video MIME type” (the error catalogue).

What to do: An InlineQueryResultVideo given by video_url has a mime_type other than "video/mp4" or "text/html" (a page with an embedded player): fix mime_type, or send the video as an InlineQueryResultCachedVideo with the file_id of an uploaded copy.

```python
class UnallowedVideoMimeType(BadRequest)
```

## `Unauthorized`

Error (tgforge.errors). `error_code` 401: the bot token is not accepted.

What to do: The token is wrong or was revoked: copy the current token from @BotFather.

```python
class Unauthorized(TelegramError)
```

## `UnclosedEndTagAtByteOffset`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: unclosed end tag at byte offset”, the text of `CantParseEntities` around “Bad Request: unclosed end tag at byte offset …”, or that text alone (the error catalogue).

What to do: A closing HTML tag is cut off before its ">": finish it (</b>), or escape "<" as &lt; where it is plain text.

```python
class UnclosedEndTagAtByteOffset(CantParseEntities)
```

## `UnclosedStartTag`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: unclosed start tag”, the text of `CantParseEntities` around “Bad Request: unclosed start tag "…" at byte offset …”, or that text alone (the error catalogue).

What to do: An HTML start tag with attributes is cut off before its ">" (a missing quote or bracket): finish it, e.g. <a href="https://example.com">.

```python
class UnclosedStartTag(CantParseEntities)
```

## `UnclosedStartTagAtByteOffset`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: unclosed start tag at byte offset”, the text of `CantParseEntities` around “Bad Request: unclosed start tag at byte offset …”, or that text alone (the error catalogue).

What to do: An opening HTML tag is cut off before its ">": finish it, or escape "<" as &lt; (and ">" as &gt;) where the text means them literally.

```python
class UnclosedStartTagAtByteOffset(CantParseEntities)
```

## `UnexpectedConversionType`

Error (tgforge.errors). `error_code` 400 with a description containing “unexpected conversion type”: Telegram sends “Bad Request: unexpected conversion type” (the error catalogue).

What to do: The file_id is one of a thumbnail tdlib generates itself, naming a conversion tdlib does not take (only its map and audio cover thumbnails): pass such a file_id exactly as received; this one was changed or made elsewhere.

```python
class UnexpectedConversionType(BadRequest)
```

## `UnexpectedEndOfNameTokenAtByteOffset`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: unexpected end of name token at byte offset”, the text of `CantParseEntities` around “Bad Request: unexpected end of name token at byte offset …”, or that text alone (the error catalogue).

What to do: An HTML attribute name or value is cut off at the end of the text: complete the tag and quote its attribute values.

```python
class UnexpectedEndOfNameTokenAtByteOffset(CantParseEntities)
```

## `UnexpectedEndTagAtByteOffset`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: unexpected end tag at byte offset”, the text of `CantParseEntities` around “Bad Request: unexpected end tag at byte offset …”, or that text alone (the error catalogue).

What to do: A closing HTML tag has no matching opening tag: remove it, or add the opening tag before it.

```python
class UnexpectedEndTagAtByteOffset(CantParseEntities)
```

## `UnexpectedMediaType`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inputrichblock: …unexpected media type”, the text of `CantParseInputRichBlock` around “Bad Request: unexpected media type "…" for block "…"” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: The media of a media block of an InputRichMessage has a type other than the block's: an InputRichBlockPhoto takes an InputMediaPhoto, an InputRichBlockVideo an InputMediaVideo, and so on, and the type of an InputMediaVoiceNote must be "voice_note". Pass the InputMedia class of the block. In a result of answer_inline_query it raises CantParseInlineQueryResult.

```python
class UnexpectedMediaType(CantParseInputRichBlock)
```

## `UnknownChatIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “unknown chat identifier specified”: Telegram sends “Bad Request: unknown chat identifier specified” (the error catalogue).

What to do: A chat given as a sender (actor_chat_id of delete_message_reaction or delete_all_message_reactions) is not a chat the bot knows: take the id from an update, e.g. MessageReactionUpdated.actor_chat.id.

```python
class UnknownChatIdentifierSpecified(BadRequest)
```

## `UnknownGenerationId`

Error (tgforge.errors). `error_code` 400 with a description containing “unknown generation_id”: Telegram sends “Bad Request: unknown generation_id” (the error catalogue).

What to do: Only tdlib's file generation requests (a generation_id tdlib does not know) give this, and the Bot API's methods never call them: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class UnknownGenerationId(BadRequest)
```

## `UnknownProfilePhotoIdSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “unknown profile photo id specified”: Telegram sends “Bad Request: unknown profile photo ID specified” (the error catalogue).

What to do: tdlib got, as the account's new profile photo, the id of a previous profile photo it does not know; set_my_profile_photo sends only a new upload, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class UnknownProfilePhotoIdSpecified(BadRequest)
```

## `UnknownProfilePhotoIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “unknown profile photo identifier specified”: Telegram sends “Bad Request: unknown profile photo identifier specified” (the error catalogue).

What to do: tdlib got, as a chat's new photo, the id of a previous profile photo it does not know; set_chat_photo sends only a new upload, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class UnknownProfilePhotoIdentifierSpecified(BadRequest)
```

## `UnknownUserIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “unknown user identifier specified”: Telegram sends “Bad Request: unknown user identifier specified” (the error catalogue).

What to do: The user_id names a user the bot has not met, so Telegram cannot resolve it: use the id of a user from an update the bot received (a message, a reaction), as an int.

```python
class UnknownUserIdentifierSpecified(BadRequest)
```

## `UnmatchedEndTagAtByteOffset`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: unmatched end tag at byte offset”, the text of `CantParseEntities` around “Bad Request: unmatched end tag at byte offset …, expected "</…>", found "</…>"”, or that text alone (the error catalogue).

What to do: HTML tags are closed in the wrong order: close the most recently opened tag first (<b><i>x</i></b>, not <b><i>x</b></i>).

```python
class UnmatchedEndTagAtByteOffset(CantParseEntities)
```

## `UnsupportedCallbackQueryModeSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “unsupported callback query mode specified”: Telegram sends “Bad Request: unsupported callback query mode specified” (the error catalogue).

What to do: callback_query_mode of set_my_settings is none of "default", "auto" and "inline" (the Bot API server compares them case-sensitively, and an empty str fails too): pass one of them, or leave callback_query_mode out to keep the current mode.

```python
class UnsupportedCallbackQueryModeSpecified(BadRequest)
```

## `UnsupportedParseMode`

Error (tgforge.errors). `error_code` 400 with a description containing “unsupported parse_mode”: Telegram sends “Bad Request: unsupported parse_mode” (the error catalogue).

What to do: A parse_mode (question_parse_mode, explanation_parse_mode, text_parse_mode and the like too, or the default of Bot(parse_mode=…)) is none of "HTML", "MarkdownV2" and "Markdown" (the Bot API server ignores their case; "none" or an empty str means no parse mode) while its text is not empty: pass one of them, such as parse_mode="HTML". Inside the text of an object the server parses (the caption of an InputMedia, an InputPollOption, an InputChecklist, a result of answer_inline_query) it raises that object's "Can't parse …" class instead.

```python
class UnsupportedParseMode(BadRequest)
```

## `UnsupportedPollTypeSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “unsupported poll type specified”: Telegram sends “Bad Request: unsupported poll type specified” (the error catalogue).

What to do: type of send_poll is neither "regular" nor "quiz" (the Bot API server compares them case-sensitively): pass one of them, or leave type out for a regular poll.

```python
class UnsupportedPollTypeSpecified(BadRequest)
```

## `UnsupportedRichTextType`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inputrichblock: …unsupported rich text type”, the text of `CantParseInputRichBlock` around “Bad Request: unsupported rich text type” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: A RichText given as an object has a type that is no RichText type. The RichText classes send their type themselves, so a hand-built dict was sent (bot.call()): pass a str, a list, or one of the RichText classes, such as RichTextBold. In a block of an InputRichMessage the text comes inside "Can't parse InputRichBlock: …", and in quote_rich_texts of the reply_parameters alone: this class both ways; in a result of answer_inline_query it raises CantParseInlineQueryResult.

```python
class UnsupportedRichTextType(CantParseInputRichBlock)
```

## `UnsupportedStartTag`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: unsupported start tag”, the text of `CantParseEntities` around “Bad Request: unsupported start tag "…" at byte offset …”, or that text alone (the error catalogue).

What to do: The HTML tag is not one Telegram supports: use only b, strong, i, em, u, ins, s, strike, del, span class="tg-spoiler", tg-spoiler, a, tg-emoji, tg-time, code, pre and blockquote, and escape other "<" as &lt;.

```python
class UnsupportedStartTag(CantParseEntities)
```

## `UnsupportedStickerTypeSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “unsupported sticker type specified”: Telegram sends “Bad Request: unsupported sticker type specified” (the error catalogue).

What to do: sticker_type of create_new_sticker_set is none of "regular", "mask" and "custom_emoji" (the Bot API server compares them case-sensitively): pass one of them, or leave sticker_type out for regular stickers.

```python
class UnsupportedStickerTypeSpecified(BadRequest)
```

## `UnsupportedTargetChatSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “unsupported target chat specified”: Telegram sends “Bad Request: unsupported target chat specified” (the error catalogue).

What to do: tdlib got a switch-inline button whose target is an internal link, which tdlib refuses; the Bot API server never builds such a button, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class UnsupportedTargetChatSpecified(BadRequest)
```

## `UnsupportedTypeSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse botcommandscope: …unsupported type specified”, the text of `CantParseBotCommandScope` around “Bad Request: unsupported type specified” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: The type of scope of set_my_commands, get_my_commands or delete_my_commands is no BotCommandScope type. The BotCommandScope classes send their type themselves, so a hand-built dict or str was sent (bot.call()): pass one of them, such as BotCommandScopeAllGroupChats(). A MessageEntity of an unknown type gets the same text inside "Can't parse MessageEntity: …", which raises CantParseMessageEntity.

```python
class UnsupportedTypeSpecified(CantParseBotCommandScope)
```

## `UrlMustBeInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “url must be in utf-8”: Telegram sends “Bad Request: URL must be in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in an HTTP URL given as a file: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class UrlMustBeInUtf8(BadRequest)
```

## `UseDraftMessageContentInputRichMessageInsteadOf`

Error (tgforge.errors). `error_code` 400 with a description containing “use draftmessagecontentinputrichmessage instead of draftmessagecontentrichmessage”: Telegram sends “Bad Request: use draftMessageContentInputRichMessage instead of draftMessageContentRichMessage” (the error catalogue).

What to do: tdlib got a received rich message (draftMessageContentRichMessage) as the content of a draft, where it takes only the input form; the Bot API server builds that form itself, so a bot's request should never cause it: report it, with the request, to the operator of the Bot API server.

```python
class UseDraftMessageContentInputRichMessageInsteadOf(BadRequest)
```

## `UserBotInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “user_bot_invalid”: Telegram sends “Bad Request: USER_BOT_INVALID” (the error catalogue).

What to do: Telegram's servers refused the request with USER_BOT_INVALID, a code about the user or bot account the request names: check the user_id the call passed.

```python
class UserBotInvalid(BadRequest)
```

## `UserDeactivated`

Error (tgforge.errors). `error_code` 403 with a description containing “user is deactivated”.

What to do: The user's account was deleted: remove them from your recipients.

```python
class UserDeactivated(Forbidden)
```

## `UserDeleted`

Error (tgforge.errors). `error_code` 400 with a description containing “user_deleted”: Telegram sends “Bad Request: USER_DELETED” (the error catalogue).

What to do: Telegram's servers say the user deleted their account (USER_DELETED): the bot can't reach them any more; remove their user_id from your recipients.

```python
class UserDeleted(BadRequest)
```

## `UserIdentifierMustBeNumber`

Error (tgforge.errors). `error_code` 400 with a description containing “user identifier must be a number”: Telegram sends “Bad Request: user identifier must be a Number” (the error catalogue).

What to do: An item of added_user_ids of set_managed_bot_access_settings is neither a number nor a str (a User object or None, for example): pass the int ids of the users, such as user.id.

```python
class UserIdentifierMustBeNumber(BadRequest)
```

## `UserIdentifiersAreNotSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “user identifiers are not specified”: Telegram sends “Bad Request: user identifiers are not specified” (the error catalogue).

What to do: added_user_ids of set_managed_bot_access_settings was sent as an empty str with is_access_restricted True. A list is sent as JSON, an empty one too, so only a hand-built value or bot.call() sends this: pass a list of up to 10 user ids, or leave added_user_ids out.

```python
class UserIdentifiersAreNotSpecified(BadRequest)
```

## `UserIsAdministrator`

Error (tgforge.errors). `error_code` 400 with a description containing “user is an administrator of the chat”.

What to do: Administrators cannot be restricted or banned: demote the user first (a bot can demote only administrators it promoted).

```python
class UserIsAdministrator(BadRequest)
```

## `UserIsBannedFromChat`

Error (tgforge.errors). `error_code` 400 with a description containing “user is banned from the chat”: Telegram sends “Bad Request: user is banned from the chat” (the error catalogue).

What to do: tdlib was asked to add the account itself to (join) a basic group it is banned from; the Bot API's methods never add members or join chats, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class UserIsBannedFromChat(BadRequest)
```

## `UserIsBot`

Error (tgforge.errors). `error_code` 400 with a description containing “user_is_bot”: Telegram sends “Bad Request: USER_IS_BOT” (the error catalogue).

What to do: Telegram's servers refused the request because the user it names is a bot (USER_IS_BOT): bots can't message other bots, so send only to users, whose User.is_bot is False.

```python
class UserIsBot(BadRequest)
```

## `UserIsDeleted`

Error (tgforge.errors). `error_code` 400 with a description containing “user is deleted”: Telegram sends “Bad Request: user is deleted” (the error catalogue).

What to do: The user the request names has deleted their Telegram account: nothing can be done with them any more; remove the user_id from your records.

```python
class UserIsDeleted(BadRequest)
```

## `UserIsInaccessible`

Error (tgforge.errors). `error_code` 400 with a description containing “user is inaccessible”: Telegram sends “Bad Request: user is inaccessible” (the error catalogue).

What to do: tdlib has no access to the user of the request, as the bot has not seen them in an update: take user_id from an update in which that user appeared, such as a message of theirs.

```python
class UserIsInaccessible(BadRequest)
```

## `UserIsNotAdministrator`

Error (tgforge.errors). `error_code` 400 with a description containing “user is not an administrator”: Telegram sends “Bad Request: user is not an administrator” (the error catalogue).

What to do: user_id of set_chat_administrator_custom_title is no administrator of the chat (a member, a restricted or banned user, or one not in the chat): promote the user with promote_chat_member first, then set the title.

```python
class UserIsNotAdministrator(BadRequest)
```

## `UserIsNotBot`

Error (tgforge.errors). `error_code` 400 with a description containing “user is not a bot”: Telegram sends “Bad Request: user is not a bot” (the error catalogue).

What to do: The request names a user account where tdlib needs a bot: pass the user_id of a bot there (a User whose is_bot is True).

```python
class UserIsNotBot(BadRequest)
```

## `UserNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “user not found”.

What to do: The user_id is wrong or unknown to the bot: take ids from updates the bot received, not from other bots or clients.

```python
class UserNotFound(BadRequest)
```

## `UserNotParticipant`

Error (tgforge.errors). `error_code` 400 with a description containing “user_not_participant”: Telegram sends “Bad Request: USER_NOT_PARTICIPANT” (the error catalogue).

What to do: Telegram's servers say the user, or the bot itself, is not a member of the chat (USER_NOT_PARTICIPANT): check the membership with get_chat_member, and skip the call for someone who already left.

```python
class UserNotParticipant(BadRequest)
```

## `UserPermissionDenied`

Error (tgforge.errors). `error_code` 400 with a description containing “user_permission_denied”: Telegram sends “Bad Request: USER_PERMISSION_DENIED” (the error catalogue).

What to do: Telegram's servers say the user did not give the bot the permission the request needs (USER_PERMISSION_DENIED), as set_user_emoji_status needs: the user must first allow it in the bot's Mini App (requestEmojiStatusAccess).

```python
class UserPermissionDenied(BadRequest)
```

## `UserPrivacyRestricted`

Error (tgforge.errors). `error_code` 400 with a description containing “user_privacy_restricted”: Telegram sends “Bad Request: USER_PRIVACY_RESTRICTED” (the error catalogue).

What to do: The request would add the user to the chat, which the user's privacy settings don't allow (USER_PRIVACY_RESTRICTED): have the user join by themselves first, by an invite link from create_chat_invite_link, then call the method again.

```python
class UserPrivacyRestricted(BadRequest)
```

## `UserRestrictedReceivingOfVideoNoteMessages`

Error (tgforge.errors). `error_code` 400 with a description containing “user restricted receiving of video note messages”: Telegram sends “Bad Request: user restricted receiving of video note messages” (the error catalogue).

What to do: The user's privacy settings do not let the bot send video notes to them: send the clip with send_video instead, or as a document.

```python
class UserRestrictedReceivingOfVideoNoteMessages(BadRequest)
```

## `UserRestrictedReceivingOfVoiceNoteMessages`

Error (tgforge.errors). `error_code` 400 with a description containing “user restricted receiving of voice note messages”: Telegram sends “Bad Request: user restricted receiving of voice note messages” (the error catalogue).

What to do: The user's privacy settings do not let the bot send voice messages to them: send the recording with send_audio or send_document instead, or write the message as text.

```python
class UserRestrictedReceivingOfVoiceNoteMessages(BadRequest)
```

## `UsernameIsInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “username is invalid”: Telegram sends “Bad Request: username is invalid” (the error catalogue).

What to do: set_business_account_username got a username Telegram doesn't allow: 5-32 Latin letters, digits and underscores, starting with a letter, with no "__" and no "_" at the end, and not starting with admin, telegram, support, security, settings, contacts, service or telegraph; or pass an empty one to remove the username.

```python
class UsernameIsInvalid(BadRequest)
```

## `UsersCanBeRequestedInPrivateChatsOnly`

Error (tgforge.errors). `error_code` 400 with a description containing “users can be requested in private chats only”: Telegram sends “Bad Request: users can be requested in private chats only” (the error catalogue).

What to do: A reply keyboard button with request_users was sent to a group, a supergroup or a channel's direct messages chat: such buttons work only in private chats with the bot, so send that keyboard to a private chat, or leave request_users out.

```python
class UsersCanBeRequestedInPrivateChatsOnly(BadRequest)
```

## `VCardMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “vcard must be encoded in utf-8”: Telegram sends “Bad Request: vCard must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the vcard of a contact: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class VCardMustBeEncodedInUtf8(BadRequest)
```

## `VenueAddressMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “venue address must be encoded in utf-8”: Telegram sends “Bad Request: venue address must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the address of a venue: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class VenueAddressMustBeEncodedInUtf8(BadRequest)
```

## `VenueIdentifierMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “venue identifier must be encoded in utf-8”: Telegram sends “Bad Request: venue identifier must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the foursquare_id or google_place_id of a venue: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class VenueIdentifierMustBeEncodedInUtf8(BadRequest)
```

## `VenueMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “venue must be non-empty”: Telegram sends “Bad Request: venue must be non-empty” (the error catalogue).

What to do: tdlib got a venue with no data at all; the Bot API server always builds one from the latitude, longitude, title and address given, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class VenueMustBeNonEmpty(BadRequest)
```

## `VenueProviderMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “venue provider must be encoded in utf-8”: Telegram sends “Bad Request: venue provider must be encoded in UTF-8” (the error catalogue).

What to do: The Bot API server sets a venue's provider itself ("foursquare" or "gplaces", from the fields given), so invalid UTF-8 in it comes only from a modified Bot API server; ask its operator.

```python
class VenueProviderMustBeEncodedInUtf8(BadRequest)
```

## `VenueTitleMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “venue title must be encoded in utf-8”: Telegram sends “Bad Request: venue title must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the title of a venue: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class VenueTitleMustBeEncodedInUtf8(BadRequest)
```

## `VenueTypeMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “venue type must be encoded in utf-8”: Telegram sends “Bad Request: venue type must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the foursquare_type or google_place_type of a venue: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class VenueTypeMustBeEncodedInUtf8(BadRequest)
```

## `VideoMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “video must be non-empty”: Telegram sends “Bad Request: video must be non-empty” (the error catalogue).

What to do: tdlib got the video with no file in it; the Bot API server rejects a missing or empty video itself ("there is no video in the request"), also in the media of an InputMedia, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class VideoMustBeNonEmpty(BadRequest)
```

## `VideoNoteMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “video note must be non-empty”: Telegram sends “Bad Request: video note must be non-empty” (the error catalogue).

What to do: tdlib got the video note with no file in it; the Bot API server rejects a missing or empty video note itself ("there is no video note in the request"), also in the media of an InputMedia, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class VideoNoteMustBeNonEmpty(BadRequest)
```

## `VideoStickerMustBeUploadedAsInputFile`

Error (tgforge.errors). `error_code` 400 with a description containing “video sticker must be uploaded as an inputfile”: Telegram sends “Bad Request: video sticker must be uploaded as an InputFile” (the error catalogue).

What to do: create_new_sticker_set without stickers, or add_sticker_to_set or replace_sticker_in_set without sticker, took the old form of these methods (webm_sticker, which the Bot API docs no longer list: bot.call() only), and its webm_sticker is a str (a file_id or a URL) or an attach:// name whose file is not in the request: that form takes a video sticker as a new upload only. Pass an InputSticker with format "video" in sticker or stickers.

```python
class VideoStickerMustBeUploadedAsInputFile(BadRequest)
```

## `VideoStickersCantBeUploadedByUrl`

Error (tgforge.errors). `error_code` 400 with a description containing “video stickers can't be uploaded by url”: Telegram sends “Bad Request: video stickers can't be uploaded by URL” (the error catalogue).

What to do: A "video" sticker (an InputSticker, or the thumbnail of set_sticker_set_thumbnail) was given as an HTTP URL, which Telegram doesn't fetch for .WEBM files: upload the file as an InputFile, or pass the file_id of one already on Telegram's servers.

```python
class VideoStickersCantBeUploadedByUrl(BadRequest)
```

## `VoiceNoteMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “voice note must be non-empty”: Telegram sends “Bad Request: voice note must be non-empty” (the error catalogue).

What to do: tdlib got the voice message with no file in it; the Bot API server rejects a missing or empty voice itself ("there is no voice in the request"), also in the media of an InputMedia, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class VoiceNoteMustBeNonEmpty(BadRequest)
```

## `WebAppButtonsCanBeUsedInPrivateChatsOnly`

Error (tgforge.errors). `error_code` 400 with a description containing “web app buttons can be used in private chats only”: Telegram sends “Bad Request: web App buttons can be used in private chats only” (the error catalogue).

What to do: A reply keyboard button with web_app was sent to a group, a supergroup or a channel's direct messages chat: such buttons work only in private chats with the bot, so send that keyboard to a private chat, or leave web_app out.

```python
class WebAppButtonsCanBeUsedInPrivateChatsOnly(BadRequest)
```

## `WebhookActive`

Error (tgforge.errors). `error_code` 409 with a description containing “can't use getupdates method while webhook is active”.

What to do: A webhook is set for this bot: call delete_webhook before long polling, or keep receiving updates through the webhook.

```python
class WebhookActive(Conflict)
```

## `WidgetChatDataMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “widget chat data must be encoded in utf-8”: Telegram sends “Bad Request: widget chat data must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the chat_data of a widget (send_widget, send_shared_widget, InputWidgetMessageContent, InputSharedWidgetMessageContent): the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class WidgetChatDataMustBeEncodedInUtf8(BadRequest)
```

## `WidgetHtmlCodeMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “widget html code must be encoded in utf-8”: Telegram sends “Bad Request: widget HTML code must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the html of send_widget or InputWidgetMessageContent: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class WidgetHtmlCodeMustBeEncodedInUtf8(BadRequest)
```

## `WidgetHtmlCodeMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “widget html code must be non-empty”: Telegram sends “Bad Request: widget HTML code must be non-empty” (the error catalogue).

What to do: The html of an InputWidgetMessageContent is empty: give the widget's HTML code, 1-32768 bytes (send_widget refuses an empty html itself).

```python
class WidgetHtmlCodeMustBeNonEmpty(BadRequest)
```

## `WidgetPublicDataMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “widget public data must be encoded in utf-8”: Telegram sends “Bad Request: widget public data must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the public_data of send_widget or InputWidgetMessageContent: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class WidgetPublicDataMustBeEncodedInUtf8(BadRequest)
```

## `WidthOfPhotoIsTooBig`

Error (tgforge.errors). `error_code` 400 with a description containing “width of the photo is too big”: Telegram sends “Bad Request: width of the photo is too big” (the error catalogue).

What to do: Telegram took the photo's width as out of range: downscale the image (the Bot API documents width + height at most 10000) or send it with send_document.

```python
class WidthOfPhotoIsTooBig(BadRequest)
```

## `WrongAnimationMimeTypeSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong animation mime type specified”: Telegram sends “Bad Request: wrong animation MIME type specified” (the error catalogue).

What to do: tdlib got an animation result whose MIME type is neither "image/gif" nor "video/mp4"; the Bot API server sets it itself (InlineQueryResultGif, InlineQueryResultMpeg4Gif), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class WrongAnimationMimeTypeSpecified(BadRequest)
```

## `WrongCountryCodeSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong country code specified”: Telegram sends “Bad Request: wrong country code specified” (the error catalogue).

What to do: tdlib checks country codes (two capital letters) only in what a user sends (order info for a payment, Telegram Passport data); no Bot API method sends one, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class WrongCountryCodeSpecified(BadRequest)
```

## `WrongCoverTimestampSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong cover timestamp specified”: Telegram sends “Bad Request: wrong cover timestamp specified” (the error catalogue).

What to do: The cover_frame_timestamp of an InputStoryContentVideo (post_story, edit_story) is negative: pass the time in seconds of a frame of the video, or leave it out for the first frame.

```python
class WrongCoverTimestampSpecified(BadRequest)
```

## `WrongDirectMessagesTopicIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong direct messages topic identifier specified”: Telegram sends “Bad Request: wrong direct messages topic identifier specified” (the error catalogue).

What to do: Telegram's servers refused direct_messages_topic_id (REPLY_TO_MONOFORUM_PEER_INVALID): it names no user of the channel's direct messages chat; pass the topic_id of a DirectMessagesTopic from a message of that chat.

```python
class WrongDirectMessagesTopicIdentifierSpecified(BadRequest)
```

## `WrongFileIdOrFileIsTemporarilyUnavailable`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong file_id or the file is temporarily unavailable”: Telegram sends “Bad Request: wrong file_id or the file is temporarily unavailable” (the error catalogue).

What to do: The Bot API server's download of the file for get_file stopped unfinished (a download that started and then stopped ends so): call get_file again later; if it keeps failing, the file_id is not one this bot can download (file_ids are per bot).

```python
class WrongFileIdOrFileIsTemporarilyUnavailable(BadRequest)
```

## `WrongFileIdentifier`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong file identifier/http url specified”.

What to do: The file_id is malformed or belongs to another bot, or Telegram could not download the URL: upload the file itself with InputFile.

```python
class WrongFileIdentifier(BadRequest)
```

## `WrongFileType`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong file type”: Telegram sends “Bad Request: wrong file type” (the error catalogue).

What to do: Telegram found the file to be of another kind than the method takes (an audio, or a sticker of the sticker_format given): send a file of the kind the parameter names, or a file of another kind with send_document.

```python
class WrongFileType(BadRequest)
```

## `WrongGameShortNameSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong game short name specified”: Telegram sends “Bad Request: wrong game short name specified” (the error catalogue).

What to do: game_short_name of send_game names no game of this bot (Telegram's servers answered MEDIA_EMPTY): create the game with @BotFather and pass its short name exactly.

```python
class WrongGameShortNameSpecified(BadRequest)
```

## `WrongHttpUrlSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong http url specified”: Telegram sends “Bad Request: wrong HTTP URL specified” (the error catalogue).

What to do: Telegram's servers refused the HTTP URL given as a file as no valid web address: pass a full http:// or https:// URL of a publicly reachable file, or download the file yourself and upload it with InputFile.

```python
class WrongHttpUrlSpecified(BadRequest)
```

## `WrongInvoiceInformationSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong invoice information specified”: Telegram sends “Bad Request: wrong invoice information specified” (the error catalogue).

What to do: Telegram's servers refused the invoice of send_invoice as a whole (MEDIA_EMPTY), naming no parameter: compare each of its parameters with its documented rules (for payments in Telegram Stars: currency="XTR", exactly one LabeledPrice and an empty provider_token).

```python
class WrongInvoiceInformationSpecified(BadRequest)
```

## `WrongLiveLocationHeadingSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong live location heading specified”: Telegram sends “Bad Request: wrong live location heading specified” (the error catalogue).

What to do: A live location's heading must be 1-360 degrees: fix the heading of send_location or InputLocationMessageContent, or leave it out when there is no direction.

```python
class WrongLiveLocationHeadingSpecified(BadRequest)
```

## `WrongLiveLocationPeriodSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong live location period specified”: Telegram sends “Bad Request: wrong live location period specified” (the error catalogue).

What to do: A live location's live_period must be 60-86400 seconds, or 0x7FFFFFFF (2147483647) for one that can be edited indefinitely: fix the live_period of send_location or InputLocationMessageContent, or leave it out for a plain location.

```python
class WrongLiveLocationPeriodSpecified(BadRequest)
```

## `WrongLiveLocationProximityAlertRadiusSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong live location proximity alert radius specified”: Telegram sends “Bad Request: wrong live location proximity alert radius specified” (the error catalogue).

What to do: tdlib refused the proximity_alert_radius of a live location: give 1-100000 meters, the range the Bot API documents, in send_location or InputLocationMessageContent, or leave it out for no proximity alerts.

```python
class WrongLiveLocationProximityAlertRadiusSpecified(BadRequest)
```

## `WrongMainFrameTimestampSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong main frame timestamp specified”: Telegram sends “Bad Request: wrong main frame timestamp specified” (the error catalogue).

What to do: main_frame_timestamp of the InputProfilePhotoAnimated is negative: pass the second of the frame to show, 0.0 or more, or leave it unset.

```python
class WrongMainFrameTimestampSpecified(BadRequest)
```

## `WrongMediaToEditSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong media to edit specified”: Telegram sends “Bad Request: wrong media to edit specified” (the error catalogue).

What to do: tdlib got no media preview to replace in an edit of a bot's media previews; media previews are managed only by user accounts (tdlib refuses a bot's request for them first), so the Bot API never returns it.

```python
class WrongMediaToEditSpecified(BadRequest)
```
