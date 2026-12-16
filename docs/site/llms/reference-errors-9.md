# Errors (9)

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

## `UnsupportedStartTag`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: unsupported start tag”, the text of `CantParseEntities` around “Bad Request: unsupported start tag "…" at byte offset …”, or that text alone (the error catalogue).

What to do: The HTML tag is not one Telegram supports: use only b, strong, i, em, u, ins, s, strike, del, span class="tg-spoiler", tg-spoiler, a, tg-emoji, tg-time, code, pre and blockquote, and escape other "<" as &lt;.

```python
class UnsupportedStartTag(CantParseEntities)
```

## `UnsupportedTargetChatSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “unsupported target chat specified”: Telegram sends “Bad Request: unsupported target chat specified” (the error catalogue).

What to do: tdlib got a switch-inline button whose target is an internal link, which tdlib refuses; the Bot API server never builds such a button, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class UnsupportedTargetChatSpecified(BadRequest)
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

## `WrongMessageIdentifier`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong message identifier”: Telegram sends “Bad Request: wrong message identifier” (the error catalogue).

What to do: tdlib got a message identifier that is not one of a message on Telegram's servers; the Bot API server turns every message_id into such an identifier, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class WrongMessageIdentifier(BadRequest)
```

## `WrongMessageIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong message identifier specified”: Telegram sends “Bad Request: wrong message identifier specified” (the error catalogue).

What to do: tdlib got a message identifier that is not one of a message on Telegram's servers (of a business message, or of get_game_high_scores); the Bot API server turns every message_id into such an identifier, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class WrongMessageIdentifierSpecified(BadRequest)
```

## `WrongPhoneNumberSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong phone number specified”: Telegram sends “Bad Request: wrong phone number specified” (the error catalogue).

What to do: Telegram's servers rejected the contact sent with send_contact, without more detail: check that phone_number is a real phone number.

```python
class WrongPhoneNumberSpecified(BadRequest)
```

## `WrongPollDataSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong poll data specified”: Telegram sends “Bad Request: wrong poll data specified” (the error catalogue).

What to do: Telegram's servers rejected the poll as sent without naming the part at fault: compare the question, the options, the quiz fields and any media with the limits documented for send_poll.

```python
class WrongPollDataSpecified(BadRequest)
```

## `WrongPollMessageSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong poll message specified”: Telegram sends “Bad Request: wrong poll message specified” (the error catalogue).

What to do: Telegram cannot stop a poll in this message: stop_poll takes only a poll message already sent, by the message_id send_poll returned, in the same chat.

```python
class WrongPollMessageSpecified(BadRequest)
```

## `WrongRemoteFileIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong remote file identifier specified: ”: Telegram sends “Bad Request: wrong remote file identifier specified: …” (the error catalogue).

What to do: A str given as a file is neither an HTTP URL nor a file_id: it is not valid base64url (the text after the colon says what is wrong): pass the file_id exactly as received, or wrap a local file in InputFile(path).

```python
class WrongRemoteFileIdentifierSpecified(BadRequest)
```

## `WrongRemoteFileIdentifierSpecifiedCantUnserializeIt`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong remote file identifier specified: can't unserialize it”, the text of `WrongRemoteFileIdentifierSpecified` around “Bad Request: wrong remote file identifier specified: can't unserialize it”, or that text alone (the error catalogue).

What to do: The str given as a file decodes as base64url but holds no file tdlib can read: pass the file_id field exactly as received (not the file_unique_id, not cut or changed), or upload the file with InputFile.

```python
class WrongRemoteFileIdentifierSpecifiedCantUnserializeIt(WrongRemoteFileIdentifierSpecified)
```

## `WrongRemoteFileIdentifierSpecifiedCantUnserializeItWrong`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong remote file identifier specified: can't unserialize it.

What to do: The str given as a file decodes as base64url but does not end in the version mark of a file_id, so it is none: pass the file_id field (not the file_unique_id) exactly as received, or upload the file with InputFile.

```python
class WrongRemoteFileIdentifierSpecifiedCantUnserializeItWrong(WrongRemoteFileIdentifierSpecified)
```

## `WrongScheduledMessageIdentifier`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong scheduled message identifier”: Telegram sends “Bad Request: wrong scheduled message identifier” (the error catalogue).

What to do: tdlib got a scheduled message's id that is not one on Telegram's servers; the Bot API server turns every message_id into an ordinary message's id, never a scheduled one's, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class WrongScheduledMessageIdentifier(BadRequest)
```

## `WrongSenderUser`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong sender user”: Telegram sends “Bad Request: wrong sender user” (the error catalogue).

What to do: tdlib refused the sender user given for a local message; no Bot API method adds local messages, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class WrongSenderUser(BadRequest)
```

## `WrongStickerFileIdSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong sticker_file_id specified”: Telegram sends “Bad Request: wrong sticker_file_id specified” (the error catalogue).

What to do: The sticker_file_id of an InlineQueryResultCachedSticker contains a dot, so it was taken for a URL, and stickers can't be sent by URL in inline mode: pass the file_id of a sticker (Sticker.file_id).

```python
class WrongStickerFileIdSpecified(BadRequest)
```

## `WrongStickerFileSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong sticker file specified”: Telegram sends “Bad Request: wrong sticker file specified” (the error catalogue).

What to do: The sticker of set_sticker_position_in_set, delete_sticker_from_set, set_sticker_emoji_list, set_sticker_keywords or set_sticker_mask_position (or the old_sticker of replace_sticker_in_set) is not the file_id of a document stored on Telegram's servers (an HTTP URL, for one): pass the Sticker.file_id of a sticker of the set, as get_sticker_set returns it.

```python
class WrongStickerFileSpecified(BadRequest)
```

## `WrongStickerPositionSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong sticker position specified”: Telegram sends “Bad Request: wrong sticker position specified” (the error catalogue).

What to do: set_sticker_position_in_set got a negative position: pass the new zero-based position of the sticker in the set, 0 or more.

```python
class WrongStickerPositionSpecified(BadRequest)
```

## `WrongStoryFileSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong story file specified”: Telegram sends “Bad Request: wrong story file specified” (the error catalogue).

What to do: Telegram's servers refused the story of a story message the bot forwarded or copied (forward_message, forward_messages, copy_message, copy_messages) as empty or unusable (MEDIA_EMPTY): the story may have been deleted or be out of the bot's reach, so leave that message out.

```python
class WrongStoryFileSpecified(BadRequest)
```

## `WrongStoryIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong story identifier specified”: Telegram sends “Bad Request: wrong story identifier specified” (the error catalogue).

What to do: tdlib got a story identifier of a story that is not sent yet; the Bot API server reads story_id within the ids of sent stories, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class WrongStoryIdentifierSpecified(BadRequest)
```

## `WrongTransferPriceSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong transfer price specified”: Telegram sends “Bad Request: wrong transfer price specified” (the error catalogue).

What to do: transfer_gift got a star_count other than the price Telegram asks for transferring this gift: pass the gift's OwnedGiftUnique.transfer_star_count exactly. From transfer_business_account_stars, Telegram priced the transfer differently from its star_count, which tdlib doesn't expect and no change of the request is known to fix.

```python
class WrongTransferPriceSpecified(BadRequest)
```

## `WrongTypeOfWebPageContent`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong type of the web page content”: Telegram sends “Bad Request: wrong type of the web page content” (the error catalogue).

What to do: Telegram's servers found no usable media at the HTTP URL passed as a file (WEBPAGE_MEDIA_EMPTY): check that the URL serves the file itself, in a format the method accepts for URLs, or download it and upload it with InputFile.

```python
class WrongTypeOfWebPageContent(BadRequest)
```

## `WrongUpgradePriceSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong upgrade price specified”: Telegram sends “Bad Request: wrong upgrade price specified” (the error catalogue).

What to do: upgrade_gift got a star_count below the price Telegram asks for upgrading this gift: pass the gift's upgrade_star_count, or 0 when the upgrade is prepaid (prepaid_upgrade_star_count above 0).

```python
class WrongUpgradePriceSpecified(BadRequest)
```

## `WrongVenueLocationSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong venue location specified”: Telegram sends “Bad Request: wrong venue location specified” (the error catalogue).

What to do: The venue's latitude or longitude is out of range: give latitude within -90..90 and longitude within -180..180 (in send_venue, InputVenueMessageContent or InputMediaVenue).

```python
class WrongVenueLocationSpecified(BadRequest)
```

## `WrongVideoNoteLength`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong video note length”: Telegram sends “Bad Request: wrong video note length” (the error catalogue).

What to do: send_video_note's length (the side of the square video in pixels) is out of the range Telegram accepts, e.g. negative: leave length unset, or pass the real side of the video.

```python
class WrongVideoNoteLength(BadRequest)
```

## `error_class`

Function (tgforge.errors). The class for an error answer: the first row of `NAMED_ERRORS` with this `error_code` whose pattern the description contains (case-insensitive; a `…` in a pattern stands for any text), but among the rows of the wrappers from the error catalogue (“Can't parse InputMedia: …”) and the classes nested under them, the one found earliest in the description, the outermost wrapper; else the class for the code (`ServerError` for 500–599), else `TelegramError`.

```python
error_class(error_code: int, description: str) -> type[TelegramError]
```

## `error_for`

Function (tgforge.errors). The exception to raise for an error answer `{"ok": false, "error_code": …, "description": …}`.

```python
error_for(error_code: int, description: str, parameters: ResponseParameters | None = None) -> TelegramError
```
