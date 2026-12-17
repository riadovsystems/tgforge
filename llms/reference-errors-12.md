# Errors (12)

## `UseDraftMessageContentInputRichMessageInsteadOf`

Error (tgforge.errors). `error_code` 400 with a description containing “use draftmessagecontentinputrichmessage instead of draftmessagecontentrichmessage”: Telegram sends “Bad Request: use draftMessageContentInputRichMessage instead of draftMessageContentRichMessage” (the error catalogue).

What to do: Only saving a chat draft of a user account (tdlib's setChatDraftMessage) with a received rich message gives this, a request tdlib refuses to bots, so no Bot API method is known to cause it.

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

What to do: Telegram's servers refused the request because a user it names is a bot (USER_IS_BOT) where only a human is accepted: check the user_id (or user ids) passed and give a user whose User.is_bot is False. (A message to a bot's private chat gives CantSendToBots instead.)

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

What to do: Telegram's servers say the user did not give the bot a permission the request needs (USER_PERMISSION_DENIED). set_user_emoji_status reports this as NotEnoughRightsToChangeUserEmojiStatus, and no other Bot API method is known to return the raw code; if one does, the user it names has not granted the bot that request's permission.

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

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the vcard of a contact arrived as JSON text written outside tgforge: results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InlineQueryResultContact or InputContactMessageContent, passed as a str, e.g. made with json.dumps, whose vcard holds a \uD800-\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult and InputContactMessageContent objects, or a vcard of plain text. For send_contact's own vcard, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class VCardMustBeEncodedInUtf8(BadRequest)
```

## `VenueAddressMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “venue address must be encoded in utf-8”: Telegram sends “Bad Request: venue address must be encoded in UTF-8” (the error catalogue).

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the address of a venue arrived as JSON text written outside tgforge: results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InlineQueryResultVenue or InputVenueMessageContent, or the media, explanation_media or an InputPollOption's media of send_poll holding an InputMediaVenue, passed as a str, e.g. made with json.dumps, whose address holds a \uD800-\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult, InputVenueMessageContent and InputMediaVenue objects, or an address of plain text. For send_venue's own address, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class VenueAddressMustBeEncodedInUtf8(BadRequest)
```

## `VenueIdentifierMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “venue identifier must be encoded in utf-8”: Telegram sends “Bad Request: venue identifier must be encoded in UTF-8” (the error catalogue).

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the foursquare_id or google_place_id of a venue arrived as JSON text written outside tgforge: results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InlineQueryResultVenue or InputVenueMessageContent, or the media, explanation_media or an InputPollOption's media of send_poll holding an InputMediaVenue, passed as a str, e.g. made with json.dumps, whose foursquare_id or google_place_id holds a \uD800-\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult, InputVenueMessageContent and InputMediaVenue objects, or ids of plain text. For send_venue's own ids, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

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

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the title of a venue arrived as JSON text written outside tgforge: results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InlineQueryResultVenue or InputVenueMessageContent, or the media, explanation_media or an InputPollOption's media of send_poll holding an InputMediaVenue, passed as a str, e.g. made with json.dumps, whose title holds a \uD800-\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult, InputVenueMessageContent and InputMediaVenue objects, or a title of plain text. For send_venue's own title, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class VenueTitleMustBeEncodedInUtf8(BadRequest)
```

## `VenueTypeMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “venue type must be encoded in utf-8”: Telegram sends “Bad Request: venue type must be encoded in UTF-8” (the error catalogue).

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the foursquare_type or google_place_type of a venue arrived as JSON text written outside tgforge: results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InlineQueryResultVenue or InputVenueMessageContent, or the media, explanation_media or an InputPollOption's media of send_poll holding an InputMediaVenue, passed as a str, e.g. made with json.dumps, whose foursquare_type or google_place_type holds a \uD800-\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult, InputVenueMessageContent and InputMediaVenue objects, or types of plain text. For send_venue's own types, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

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

What to do: In chat_data of send_widget or send_shared_widget: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between. In the chat_data of an InputWidgetMessageContent or InputSharedWidgetMessageContent: tgforge encodes every str it gets as valid UTF-8 too, so it arrived as JSON text written outside tgforge: results of answer_inline_query (or result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) passed as a str, e.g. made with json.dumps, whose chat_data holds a \uD800-\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult objects, or chat_data of plain text.

```python
class WidgetChatDataMustBeEncodedInUtf8(BadRequest)
```

## `WidgetHtmlCodeMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “widget html code must be encoded in utf-8”: Telegram sends “Bad Request: widget HTML code must be encoded in UTF-8” (the error catalogue).

What to do: In html of send_widget: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between. In the html of an InputWidgetMessageContent: tgforge encodes every str it gets as valid UTF-8 too, so it arrived as JSON text written outside tgforge: results of answer_inline_query (or result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) passed as a str, e.g. made with json.dumps, whose html holds a \uD800-\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult objects, or html of plain text.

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

What to do: In public_data of send_widget: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between. In the public_data of an InputWidgetMessageContent: tgforge encodes every str it gets as valid UTF-8 too, so it arrived as JSON text written outside tgforge: results of answer_inline_query (or result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) passed as a str, e.g. made with json.dumps, whose public_data holds a \uD800-\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult objects, or public_data of plain text.

```python
class WidgetPublicDataMustBeEncodedInUtf8(BadRequest)
```

## `WidthOfPhotoIsTooBig`

Error (tgforge.errors). `error_code` 400 with a description containing “width of the photo is too big”: Telegram sends “Bad Request: width of the photo is too big” (the error catalogue).

What to do: tdlib got a photo width outside 0-10000; the Bot API server passes no width for a photo and keeps a video's width (used for its cover) within 0-10000, so a bot sees this only from a modified Bot API server; ask its operator.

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

What to do: tdlib checks country codes (two capital letters) only in what a user account sends (order info for a payment, Telegram Passport data); tdlib refuses such requests to bots before the check, so no Bot API method is known to cause it.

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

What to do: Telegram took the uploaded sticker file (of upload_sticker_file, or a new sticker or thumbnail of a sticker set) for another kind of document than the sticker_format given: convert the file to that format, or pass the format the file has.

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

What to do: A live location's heading must be 1-360 degrees: fix the heading of send_location, edit_message_live_location, InputLocationMessageContent or InlineQueryResultLocation, or leave it out when there is no direction.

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

What to do: tdlib refused the proximity_alert_radius of a live location: give 1-100000 meters, the range the Bot API documents, in send_location, edit_message_live_location, InputLocationMessageContent or InlineQueryResultLocation, or leave it out for no proximity alerts.

```python
class WrongLiveLocationProximityAlertRadiusSpecified(BadRequest)
```

## `WrongMainFrameTimestampSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong main frame timestamp specified”: Telegram sends “Bad Request: wrong main frame timestamp specified” (the error catalogue).

What to do: main_frame_timestamp of the InputProfilePhotoAnimated (set_my_profile_photo, set_business_account_profile_photo) is below 0.0 or above 10.0: pass the second of the frame to show, 0.0-10.0, or leave it unset.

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

## `WrongParameterActionInRequest`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong parameter action in request”: Telegram sends “Bad Request: wrong parameter action in request” (the error catalogue).

What to do: action of send_chat_action is none of the actions the Bot API server knows: typing, upload_photo, record_video, upload_video, record_voice, upload_voice, upload_document, choose_sticker, find_location, record_video_note and upload_video_note, and the undocumented cancel and old names record_audio, upload_audio and pick_up_location (it ignores their case, but not surrounding spaces; an empty action fails too): pass a documented one, such as action="typing".

```python
class WrongParameterActionInRequest(BadRequest)
```

## `WrongPhoneNumberSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong phone number specified”: Telegram sends “Bad Request: wrong phone number specified” (the error catalogue).

What to do: Telegram's servers rejected the contact sent with send_contact, without more detail: check that phone_number is a real phone number.

```python
class WrongPhoneNumberSpecified(BadRequest)
```

## `WrongPointSpecifiedInMaskPosition`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse mask position: …wrong point specified in maskposition”, the text of `CantParseMaskPosition` around “Bad Request: wrong point specified in MaskPosition” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: The point of mask_position of set_sticker_mask_position (or of the legacy png_sticker form of the sticker methods, bot.call() only) is none of "forehead", "eyes", "mouth" and "chin" (the Bot API server ignores their case and surrounding spaces): pass a MaskPosition with one of them. The mask_position of an InputSticker gets the same text inside "Can't parse sticker: …" or "Can't parse InputSticker: …", which raise CantParseSticker and CantParseInputSticker.

```python
class WrongPointSpecifiedInMaskPosition(CantParseMaskPosition)
```

## `WrongPollDataSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong poll data specified”: Telegram sends “Bad Request: wrong poll data specified” (the error catalogue).

What to do: Telegram's servers rejected the poll as sent without naming the part at fault: compare the question, the options, the quiz fields and any media with the limits documented for send_poll.

```python
class WrongPollDataSpecified(BadRequest)
```

## `WrongPollMessageSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong poll message specified”: Telegram sends “Bad Request: wrong poll message specified” (the error catalogue).

What to do: tdlib got a poll message that is scheduled or not yet sent; the Bot API server passes only ids of sent messages, so a bot sees this only from a modified Bot API server; ask its operator.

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

What to do: tdlib got a scheduled message's id for a group call, payment receipt or giveaway request, requests of user accounts that tdlib refuses to bots first, so no Bot API method is known to cause it.

```python
class WrongScheduledMessageIdentifier(BadRequest)
```

## `WrongSenderUser`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong sender user”: Telegram sends “Bad Request: wrong sender user” (the error catalogue).

What to do: tdlib refused the sender user given for a local message; only user accounts add local messages and tdlib refuses that request to bots first, so no Bot API method is known to cause it.

```python
class WrongSenderUser(BadRequest)
```

## `WrongSourceSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse passportelementerror: …wrong source specified”, the text of `CantParsePassportElementError` around “Bad Request: wrong source specified” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: The source of a PassportElementError (errors of set_passport_data_errors) is none of "data", "front_side", "reverse_side", "selfie", "file", "files", "translation_file", "translation_files" and "unspecified". The PassportElementError classes send their source themselves, so a hand-built dict was sent (bot.call()): pass one of them.

```python
class WrongSourceSpecified(CantParsePassportElementError)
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

What to do: set_sticker_position_in_set got a negative position, or none (only bot.call() can leave it out): pass the new zero-based position of the sticker in the set, 0 or more.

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

## `WrongTelegramPassportElementTypeSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse passportelementerror: …wrong telegram passport element type specified”, the text of `CantParsePassportElementError` around “Bad Request: wrong Telegram Passport element type specified” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: The type of a PassportElementError (errors of set_passport_data_errors) is no Telegram Passport element type (personal_details, passport, driver_license, identity_card, internal_passport, address, utility_bill, bank_statement, rental_agreement, passport_registration, temporary_registration, phone_number or email; the Bot API server compares them case-sensitively): pass the type of the element with the error, such as EncryptedPassportElement.type.

```python
class WrongTelegramPassportElementTypeSpecified(CantParsePassportElementError)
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

What to do: send_video_note's length (the side of the square video in pixels) is above 640, the most tdlib accepts: leave length unset, or pass the real side of the video.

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
