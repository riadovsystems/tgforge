# Errors (9)

## `ParameterChecklistIsRequired`

Error (tgforge.errors). `error_code` 400 with a description containing “parameter "checklist" is required”: Telegram sends “Bad Request: parameter "checklist" is required” (the error catalogue).

What to do: checklist of send_checklist or edit_message_checklist is missing (tgforge leaves out a None) or an empty str: pass an InputChecklist with its title and tasks.

```python
class ParameterChecklistIsRequired(BadRequest)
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

## `ParameterExtendedMediaIsRequired`

Error (tgforge.errors). `error_code` 400 with a description containing “parameter "extended_media" is required”: Telegram sends “Bad Request: parameter "extended_media" is required” (the error catalogue).

What to do: The Bot API server never returns this at 5df614c: it reads extended_media of sendInvoice or createInvoiceLink (a parameter its docs don't list, which tgforge's send_invoice and create_invoice_link don't take; only bot.call() sends it) only when it is non-empty, and an empty one is ignored.

```python
class ParameterExtendedMediaIsRequired(BadRequest)
```

## `ParameterFirstNameIsRequired`

Error (tgforge.errors). `error_code` 400 with a description containing “parameter "first_name" is required”: Telegram sends “Bad Request: parameter "first_name" is required” (the error catalogue).

What to do: first_name of send_contact or set_business_account_name is an empty str (or missing: tgforge leaves out a None): pass a non-empty first name.

```python
class ParameterFirstNameIsRequired(BadRequest)
```

## `ParameterFromChatIdIsRequired`

Error (tgforge.errors). `error_code` 400 with a description containing “parameter "from_chat_id" is required”: Telegram sends “Bad Request: parameter "from_chat_id" is required” (the error catalogue).

What to do: from_chat_id of forward_message, forward_messages, copy_message, copy_messages or repost_story is an empty str (or missing: tgforge leaves out a None): pass the id or @username of the chat the message or story comes from, such as message.chat.id.

```python
class ParameterFromChatIdIsRequired(BadRequest)
```

## `ParameterGameShortNameIsRequired`

Error (tgforge.errors). `error_code` 400 with a description containing “parameter "game_short_name" is required”: Telegram sends “Bad Request: parameter "game_short_name" is required” (the error catalogue).

What to do: game_short_name of send_game is an empty str (or missing: tgforge leaves out a None): pass the short name of a game set up for the bot via @BotFather.

```python
class ParameterGameShortNameIsRequired(BadRequest)
```

## `ParameterHtmlIsRequired`

Error (tgforge.errors). `error_code` 400 with a description containing “parameter "html" is required”: Telegram sends “Bad Request: parameter "html" is required” (the error catalogue).

What to do: html of send_widget is an empty str (or missing: tgforge leaves out a None): pass the HTML of the widget.

```python
class ParameterHtmlIsRequired(BadRequest)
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

## `ParameterMediaIsRequired`

Error (tgforge.errors). `error_code` 400 with a description containing “parameter "media" is required”: Telegram sends “Bad Request: parameter "media" is required” (the error catalogue).

What to do: media of send_media_group, send_paid_media, edit_message_media or edit_ephemeral_message_media is missing (tgforge leaves out a None) or an empty str: pass the media, a list of InputMedia objects for send_media_group, of InputPaidMedia objects for send_paid_media, one InputMedia object for the edits.

```python
class ParameterMediaIsRequired(BadRequest)
```

## `ParameterMethodIsRequired`

Error (tgforge.errors). `error_code` 400 with a description containing “parameter "method" is required”: Telegram sends “Bad Request: parameter "method" is required” (the error catalogue).

What to do: The Bot API server's sendCustomRequest, which the Bot API docs don't list and tgforge has no method for, got no method parameter: only bot.call("sendCustomRequest", …) sends it, and it needs a non-empty method.

```python
class ParameterMethodIsRequired(BadRequest)
```

## `ParameterOffsetMustBeNonNegative`

Error (tgforge.errors). `error_code` 400 with a description containing “parameter offset must be non-negative”: Telegram sends “Bad Request: parameter offset must be non-negative” (the error catalogue).

What to do: The offset of a list was negative: get_user_profile_photos and get_user_profile_audios take an offset of 0 or more (the number of photos or audios to skip); tdlib's lists of members and stickers get theirs from the Bot API server itself.

```python
class ParameterOffsetMustBeNonNegative(BadRequest)
```

## `ParameterPaidMediaIsRequired`

Error (tgforge.errors). `error_code` 400 with a description containing “parameter "paid_media" is required”: Telegram sends “Bad Request: parameter "paid_media" is required” (the error catalogue).

What to do: The Bot API server never returns this at 5df614c: it reads paid_media of sendInvoice or createInvoiceLink (a parameter its docs don't list, which tgforge's send_invoice and create_invoice_link don't take; only bot.call() sends it) only when it is non-empty, and an empty one is ignored.

```python
class ParameterPaidMediaIsRequired(BadRequest)
```

## `ParameterPayloadIsRequired`

Error (tgforge.errors). `error_code` 400 with a description containing “parameter "payload" is required”: Telegram sends “Bad Request: parameter "payload" is required” (the error catalogue).

What to do: payload of send_invoice or create_invoice_link is an empty str (or missing: tgforge leaves out a None): pass a non-empty bot-defined payload, such as an order id, which comes back in the SuccessfulPayment.

```python
class ParameterPayloadIsRequired(BadRequest)
```

## `ParameterPhoneNumberIsRequired`

Error (tgforge.errors). `error_code` 400 with a description containing “parameter "phone_number" is required”: Telegram sends “Bad Request: parameter "phone_number" is required” (the error catalogue).

What to do: phone_number of send_contact is an empty str (or missing: tgforge leaves out a None): pass the contact's phone number.

```python
class ParameterPhoneNumberIsRequired(BadRequest)
```

## `ParameterPricesIsRequired`

Error (tgforge.errors). `error_code` 400 with a description containing “parameter "prices" is required”: Telegram sends “Bad Request: parameter "prices" is required” (the error catalogue).

What to do: prices of send_invoice or create_invoice_link is missing (tgforge leaves out a None) or an empty str; a list is sent as JSON, an empty one too. Pass a list of LabeledPrice, such as [LabeledPrice(label="Total", amount=500)].

```python
class ParameterPricesIsRequired(BadRequest)
```

## `ParameterShippingOptionsIsRequired`

Error (tgforge.errors). `error_code` 400 with a description containing “parameter "shipping_options" is required”: Telegram sends “Bad Request: parameter "shipping_options" is required” (the error catalogue).

What to do: answer_shipping_query was called with ok=True and no shipping_options (or an empty str): pass the list of ShippingOption objects available for the address, or ok=False with an error_message.

```python
class ParameterShippingOptionsIsRequired(BadRequest)
```

## `ParameterShowCaptionAboveMediaMustBeSameForAll`

Error (tgforge.errors). `error_code` 400 with a description containing “parameter show_caption_above_media must be the same for all messages”: Telegram sends “Bad Request: parameter show_caption_above_media must be the same for all messages” (the error catalogue).

What to do: The items of the send_media_group album disagree on show_caption_above_media: give every InputMedia item of the album the same value, or leave it out of all of them.

```python
class ParameterShowCaptionAboveMediaMustBeSameForAll(BadRequest)
```

## `ParameterTelegramPaymentChargeIdIsRequired`

Error (tgforge.errors). `error_code` 400 with a description containing “parameter "telegram_payment_charge_id" is required”: Telegram sends “Bad Request: parameter "telegram_payment_charge_id" is required” (the error catalogue).

What to do: telegram_payment_charge_id of refund_star_payment is an empty str (or missing: tgforge leaves out a None): pass the telegram_payment_charge_id of the SuccessfulPayment to refund.

```python
class ParameterTelegramPaymentChargeIdIsRequired(BadRequest)
```

## `ParameterTitleIsRequired`

Error (tgforge.errors). `error_code` 400 with a description containing “parameter "title" is required”: Telegram sends “Bad Request: parameter "title" is required” (the error catalogue).

What to do: title of send_invoice or create_invoice_link is an empty str (or missing: tgforge leaves out a None): pass the product name.

```python
class ParameterTitleIsRequired(BadRequest)
```

## `ParameterWebAppUrlIsRequired`

Error (tgforge.errors). `error_code` 400 with a description containing “parameter "web_app_url" is required”: Telegram sends “Bad Request: parameter "web_app_url" is required” (the error catalogue).

What to do: web_app_url of send_chat_join_request_web_app is an empty str (or missing: tgforge leaves out a None): pass the HTTPS URL of the Mini App to show to the user.

```python
class ParameterWebAppUrlIsRequired(BadRequest)
```

## `ParseModeMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “parse mode must be non-empty”: Telegram sends “Bad Request: parse mode must be non-empty” (the error catalogue).

What to do: The text reached Telegram's parser without a parse mode: pass parse_mode="HTML", "MarkdownV2" or "Markdown", or leave it out and give the formatting as entities instead.

```python
class ParseModeMustBeNonEmpty(BadRequest)
```

## `PayloadMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “the payload must be encoded in utf-8”: Telegram sends “Bad Request: the payload must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so the Bot API server got invalid UTF-8 in the payload of send_invoice or create_invoice_link: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class PayloadMustBeEncodedInUtf8(BadRequest)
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

## `PersistentTimestampInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “persistent_timestamp_invalid”: Telegram sends “Bad Request: PERSISTENT_TIMESTAMP_INVALID” (the error catalogue).

What to do: Telegram's servers refused a request for a channel's missed updates (PERSISTENT_TIMESTAMP_INVALID); tdlib makes that request on its own, never for a Bot API method, so a bot is not expected to see it.

```python
class PersistentTimestampInvalid(BadRequest)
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

## `PhotoIsntSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “photo isn't specified”: Telegram sends “Bad Request: photo isn't specified” (the error catalogue).

What to do: photo of set_my_profile_photo or set_business_account_profile_photo is missing or an empty str (tgforge leaves out a None): pass an InputProfilePhotoStatic or InputProfilePhotoAnimated with an InputFile.

```python
class PhotoIsntSpecified(BadRequest)
```

## `PhotoMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “photo must be non-empty”: Telegram sends “Bad Request: photo must be non-empty” (the error catalogue).

What to do: tdlib got the photo with no file in it; the Bot API server rejects a missing or empty photo itself ("there is no photo in the request"), also in the media of an InputMedia, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class PhotoMustBeNonEmpty(BadRequest)
```

## `PhotoMustBeUploadedAsFile`

Error (tgforge.errors). `error_code` 400 with a description containing “photo must be uploaded as a file”: Telegram sends “Bad Request: photo must be uploaded as a file” (the error catalogue).

What to do: The photo of an InputProfilePhotoStatic, or the animation of an InputProfilePhotoAnimated (photo of set_my_profile_photo or set_business_account_profile_photo), is a str (a file_id or a URL) or an attach:// name whose file is not in the request: a profile photo can't be reused, so pass an InputFile, which tgforge sends as a file part of its own.

```python
class PhotoMustBeUploadedAsFile(BadRequest)
```

## `PhotoMustBeUploadedAsInputFile`

Error (tgforge.errors). `error_code` 400 with a description containing “photo must be uploaded as an inputfile”: Telegram sends “Bad Request: photo must be uploaded as an InputFile” (the error catalogue).

What to do: photo of set_chat_photo is a str (a file_id or a URL) or an attach:// name whose file is not in the request: a chat photo must be a new upload, so pass an InputFile.

```python
class PhotoMustBeUploadedAsInputFile(BadRequest)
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

## `PollMustHaveAtLeastOneAnswerOption`

Error (tgforge.errors). `error_code` 400 with a description containing “poll must have at least one answer option”: Telegram sends “Bad Request: poll must have at least one answer option” (the error catalogue).

What to do: send_poll's options is empty: give 1-12 InputPollOption items, each with a text of 1-100 characters.

```python
class PollMustHaveAtLeastOneAnswerOption(BadRequest)
```

## `PollOptionLinkMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “poll option link must be non-empty”: Telegram sends “Bad Request: poll option link must be non-empty” (the error catalogue).

What to do: The InputMediaLink of a poll option has an empty url: give it the HTTP URL to show, or leave the option's media out.

```python
class PollOptionLinkMustBeNonEmpty(BadRequest)
```

## `PollOptionMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “poll option must be non-empty”: Telegram sends “Bad Request: poll option must be non-empty” (the error catalogue).

What to do: An option of send_poll reached Telegram without content: make every item of options an InputPollOption with a text of 1-100 characters, never None.

```python
class PollOptionMustBeNonEmpty(BadRequest)
```

## `PollOptionsLengthMustNotExceed`

Error (tgforge.errors). `error_code` 400 with a description containing “poll options length must not exceed”: Telegram sends “Bad Request: poll options length must not exceed …” (the error catalogue).

What to do: An InputPollOption.text is longer than the limit in the message (1-100 characters): shorten the option, and put the details into the question or the poll's description.

```python
class PollOptionsLengthMustNotExceed(BadRequest)
```

## `PollQuestionLengthMustNotExceed`

Error (tgforge.errors). `error_code` 400 with a description containing “poll question length must not exceed”: Telegram sends “Bad Request: poll question length must not exceed …” (the error catalogue).

What to do: send_poll's question is longer than the limit in the message (1-300 characters): shorten it, and put the rest into description (0-1024 characters).

```python
class PollQuestionLengthMustNotExceed(BadRequest)
```

## `PollTypeMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “poll type must be non-empty”: Telegram sends “Bad Request: poll type must be non-empty” (the error catalogue).

What to do: The poll reached Telegram without a type: pass type="regular" or type="quiz" to send_poll, or leave type out for a regular poll.

```python
class PollTypeMustBeNonEmpty(BadRequest)
```

## `PollVotersCanBeRestrictedOnlyInChannelChats`

Error (tgforge.errors). `error_code` 400 with a description containing “poll voters can be restricted only in channel chats”: Telegram sends “Bad Request: poll voters can be restricted only in channel chats” (the error catalogue).

What to do: send_poll got country_codes for a chat that is not a channel: voters can be limited by country in channel chats only, so leave country_codes out elsewhere.

```python
class PollVotersCanBeRestrictedOnlyInChannelChats(BadRequest)
```

## `PollsCantBeSentToChannelDirectMessagesChats`

Error (tgforge.errors). `error_code` 400 with a description containing “polls can't be sent to channel direct messages chats”: Telegram sends “Bad Request: polls can't be sent to channel direct messages chats” (the error catalogue).

What to do: A channel's direct messages chat (Chat.is_direct_messages) takes no polls: send_poll got its chat_id, or forward_message(s) or copy_message(s) would put a poll there; send the poll to another chat.

```python
class PollsCantBeSentToChannelDirectMessagesChats(BadRequest)
```

## `PollsCantBeSentToPrivateChat`

Error (tgforge.errors). `error_code` 400 with a description containing “polls can't be sent to the private chat”: Telegram sends “Bad Request: polls can't be sent to the private chat” (the error catalogue).

What to do: tdlib refuses polls a user account sends to another user's private chat; bots may send polls to private chats, so a bot doesn't get this from the standard Bot API server; ask the operator of the one in use.

```python
class PollsCantBeSentToPrivateChat(BadRequest)
```

## `PostalCodeMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “postal code must be encoded in utf-8”: Telegram sends “Bad Request: postal code must be encoded in UTF-8” (the error catalogue).

What to do: tdlib checks the postal code of an address only in what a user sends (order info for a payment, a Telegram Passport address); no Bot API method sends an address, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class PostalCodeMustBeEncodedInUtf8(BadRequest)
```

## `PremiumAccountRequired`

Error (tgforge.errors). `error_code` 400 with a description containing “premium_account_required”: Telegram sends “Bad Request: PREMIUM_ACCOUNT_REQUIRED” (the error catalogue).

What to do: Telegram's code for an action that only a Telegram Premium account may take (PREMIUM_ACCOUNT_REQUIRED), which tdlib knows from posting stories: the account the request acts for lacks Telegram Premium, which the bot can't change, so leave the action out for that account.

```python
class PremiumAccountRequired(BadRequest)
```

## `PricePartLabelMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “price part label must be encoded in utf-8”: Telegram sends “Bad Request: price part label must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the label of a LabeledPrice: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class PricePartLabelMustBeEncodedInUtf8(BadRequest)
```

## `PricePartMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “price part must be non-empty”: Telegram sends “Bad Request: price part must be non-empty” (the error catalogue).

What to do: tdlib got an empty item in the prices of an invoice or a shipping option; the Bot API server builds every LabeledPrice it accepts (and answers a malformed one itself), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class PricePartMustBeNonEmpty(BadRequest)
```

## `PriorityMustBeBetween1And32`

Error (tgforge.errors). `error_code` 400 with a description containing “priority must be between 1 and 32”: Telegram sends “Bad Request: priority must be between 1 and 32” (the error catalogue).

What to do: Only a tdlib file download or upload with a priority out of 1-32 gives this; the Bot API server sets the priority itself (no method takes one), so a bot sees it only from a modified Bot API server; ask its operator.

```python
class PriorityMustBeBetween1And32(BadRequest)
```

## `ProfileTabMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “profile tab must be non-empty”: Telegram sends “Bad Request: profile tab must be non-empty” (the error catalogue).

What to do: tdlib got no profile tab where it needs one; the Bot API's methods never set a chat's profile tabs: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class ProfileTabMustBeNonEmpty(BadRequest)
```

## `QueryIsTooOld`

Error (tgforge.errors). `error_code` 400 with a description containing “query is too old”.

What to do: The callback or inline query was answered too late or more than once: answer it right away, before any slow work, and only once.

```python
class QueryIsTooOld(BadRequest)
```

## `QuoteTextInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “quote_text_invalid”: Telegram sends “Bad Request: QUOTE_TEXT_INVALID” (the error catalogue).

What to do: reply_parameters.quote is not part of the message replied to: copy it exactly from that message's text (as shown, after entity parsing), with quote_position as its UTF-16 offset.

```python
class QuoteTextInvalid(BadRequest)
```

## `ReactionSenderNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “reaction sender not found”: Telegram sends “Bad Request: reaction sender not found” (the error catalogue).

What to do: The user_id or actor_chat_id of delete_message_reaction or delete_all_message_reactions names a user or chat tdlib does not know: take it from the user or actor_chat of the message_reaction update that reported it.

```python
class ReactionSenderNotFound(BadRequest)
```

## `ReceiveEntityWithIncorrectLength`

Error (tgforge.errors). `error_code` 400 with a description containing “receive an entity with incorrect length”: Telegram sends “Bad Request: receive an entity with incorrect length …” (the error catalogue).

What to do: An entity of entities= has a negative length, or one over 1000000: give each entity its length in UTF-16 code units, within the text.

```python
class ReceiveEntityWithIncorrectLength(BadRequest)
```

## `ReceiveEntityWithIncorrectOffset`

Error (tgforge.errors). `error_code` 400 with a description containing “receive an entity with incorrect offset”: Telegram sends “Bad Request: receive an entity with incorrect offset …” (the error catalogue).

What to do: An entity of entities= has a negative offset, or one over 1000000: offsets count UTF-16 code units from the start of the text, the first character being 0.

```python
class ReceiveEntityWithIncorrectOffset(BadRequest)
```

## `ReferenceNameMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “reference name must be encoded in utf-8”: Telegram sends “Bad Request: reference name must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in a reference name (RichTextReference.name or RichTextReferenceLink.reference_name): the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class ReferenceNameMustBeEncodedInUtf8(BadRequest)
```

## `RemoteFileIdentifierMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “remote file identifier must be non-empty”: Telegram sends “Bad Request: remote file identifier must be non-empty” (the error catalogue).

What to do: An empty str was given as a file_id: pass the file_id of a file from an update, or upload the file with InputFile.

```python
class RemoteFileIdentifierMustBeNonEmpty(BadRequest)
```

## `RepeatedScheduledMessagesArentSupported`

Error (tgforge.errors). `error_code` 400 with a description containing “repeated scheduled messages aren't supported”: Telegram sends “Bad Request: repeated scheduled messages aren't supported” (the error catalogue).

What to do: Repeating scheduled messages are not supported for this chat or sender: send every occurrence yourself from a periodic job.

```python
class RepeatedScheduledMessagesArentSupported(BadRequest)
```

## `ReplyMarkupInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “reply_markup_invalid”: Telegram sends “Bad Request: REPLY_MARKUP_INVALID” (the error catalogue).

What to do: Telegram's servers rejected reply_markup (REPLY_MARKUP_INVALID): an empty keyboard or row, or a button this chat or method cannot have (request_contact in a group, a reply keyboard on an inline message); check every button.

```python
class ReplyMarkupInvalid(BadRequest)
```

## `ReplyMarkupIsTooLong`

Error (tgforge.errors). `error_code` 400 with a description containing “reply markup is too long”: Telegram sends “Bad Request: reply markup is too long” (the error catalogue).

What to do: The keyboard exceeds the size Telegram accepts for reply_markup: use fewer buttons and shorter texts and callback_data, or show it in pages with pagination().

```python
class ReplyMarkupIsTooLong(BadRequest)
```

## `ReplyMessageNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “message to be replied not found”.

What to do: The message to reply to was deleted or is in another chat: check reply_parameters, or set allow_sending_without_reply=True to send anyway.

```python
class ReplyMessageNotFound(BadRequest)
```

## `ReplyToMonoforumPeerInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “reply_to_monoforum_peer_invalid”: Telegram sends “Bad Request: REPLY_TO_MONOFORUM_PEER_INVALID” (the error catalogue).

What to do: The replied message belongs to another topic of the channel's direct messages chat: reply only to messages of the same direct_messages_topic_id, or leave reply_parameters out.

```python
class ReplyToMonoforumPeerInvalid(BadRequest)
```

## `ResultIsFalse`

Error (tgforge.errors). `error_code` 400 with a description containing “result is false”: Telegram sends “Bad Request: result is false” (the error catalogue).

What to do: Telegram's servers answered false to reordering the pinned chats or the installed sticker sets, actions of a user account; tdlib refuses them to bots and never passes this answer on to a request, so the Bot API never returns it.

```python
class ResultIsFalse(BadRequest)
```

## `ResultIsntSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “result isn't specified”: Telegram sends “Bad Request: result isn't specified” (the error catalogue).

What to do: result of save_prepared_inline_message, answer_web_app_query or answer_guest_query is missing or an empty str (tgforge leaves out a None): pass one InlineQueryResult.

```python
class ResultIsntSpecified(BadRequest)
```

## `RichBlockCaptionMustBeObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inputrichblock: …richblockcaption must be an object”, the text of `CantParseInputRichBlock` around “Bad Request: richBlockCaption must be an object” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: The caption of a collage, slideshow, map or media block of an InputRichMessage is no JSON object (a str, for example): pass a RichBlockCaption, such as RichBlockCaption(text="A view of the bay"); only a table takes a RichText as its caption. In a result of answer_inline_query the text raises CantParseInlineQueryResult.

```python
class RichBlockCaptionMustBeObject(CantParseInputRichBlock)
```

## `RichBlockTableCellMustBeObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inputrichblock: …richblocktablecell must be an object”, the text of `CantParseInputRichBlock` around “Bad Request: richBlockTableCell must be an object” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: A cell in cells of an InputRichBlockTable is no JSON object (a str, for example); the text comes after "Can't parse InputRichBlock: Can't parse PageBlockTableCell: ", this class too. Pass rows of RichBlockTableCell objects, such as [[RichBlockTableCell(text="A1", align="left", valign="top")]]. In a result of answer_inline_query the text raises CantParseInlineQueryResult.

```python
class RichBlockTableCellMustBeObject(CantParseInputRichBlock)
```

## `RichMessageMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “rich message must be non-empty”: Telegram sends “Bad Request: rich message must be non-empty” (the error catalogue).

What to do: rich_message of send_rich_message or send_rich_message_draft is missing or an empty str (of edit_message_text or edit_ephemeral_message_text an empty str), or an InputRichMessage has none of blocks, markdown and html, such as InputRichMessage(): give it exactly one of them. In the InputRichMessageContent of a result of answer_inline_query the text raises CantParseInlineQueryResult; tdlib's own check of the same text is never reached, the Bot API server always sends one of them.

```python
class RichMessageMustBeNonEmpty(BadRequest)
```

## `RichTextEmailAddressMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “rich text email address must be encoded in utf-8”: Telegram sends “Bad Request: rich text email address must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in RichTextEmailAddress.email_address: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class RichTextEmailAddressMustBeEncodedInUtf8(BadRequest)
```

## `RichTextMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “rich text must be encoded in utf-8”: Telegram sends “Bad Request: rich text must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in a plain-text part of a RichText of the rich message: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class RichTextMustBeEncodedInUtf8(BadRequest)
```

## `RichTextPhoneNumberMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “rich text phone number must be encoded in utf-8”: Telegram sends “Bad Request: rich text phone number must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in RichTextPhoneNumber.phone_number: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class RichTextPhoneNumberMustBeEncodedInUtf8(BadRequest)
```

## `RichTextUrlMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “rich text url must be encoded in utf-8”: Telegram sends “Bad Request: rich text URL must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in RichTextUrl.url: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class RichTextUrlMustBeEncodedInUtf8(BadRequest)
```

## `RightsNotModified`

Error (tgforge.errors). `error_code` 400 with a description containing “rights_not_modified”: Telegram sends “Bad Request: RIGHTS_NOT_MODIFIED” (the error catalogue).

What to do: Telegram's code for administrator rights that are already set (RIGHTS_NOT_MODIFIED); tdlib answers set_my_default_administrator_rights with success in that case, so the Bot API is not known to return it. If a method does, the rights it would set are already in place: nothing needs changing.

```python
class RightsNotModified(BadRequest)
```

## `SaveDraftFailed`

Error (tgforge.errors). `error_code` 400 with a description containing “save draft failed”: Telegram sends “Bad Request: save draft failed” (the error catalogue).

What to do: Telegram's servers did not save the draft: if it came from send_message_draft or send_rich_message_draft, skip that update of the preview (a draft is temporary anyway) and send the final message as usual.

```python
class SaveDraftFailed(BadRequest)
```

## `ScheduleTooMuch`

Error (tgforge.errors). `error_code` 400 with a description containing “schedule_too_much”: Telegram sends “Bad Request: SCHEDULE_TOO_MUCH” (the error catalogue).

What to do: The chat already holds as many scheduled messages as Telegram allows (SCHEDULE_TOO_MUCH): let some go out or delete them before scheduling more.

```python
class ScheduleTooMuch(BadRequest)
```

## `ScheduledMessageCantBePinned`

Error (tgforge.errors). `error_code` 400 with a description containing “scheduled message can't be pinned”: Telegram sends “Bad Request: scheduled message can't be pinned” (the error catalogue).

What to do: tdlib got a scheduled message's id to pin; the Bot API server passes every message_id of pin_chat_message as a sent message's id, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class ScheduledMessageCantBePinned(BadRequest)
```

## `SecretTokenContainsIllegalCharacters`

Error (tgforge.errors). `error_code` 400 with a description containing “secret token contains illegal characters”: Telegram sends “Bad Request: secret token contains illegal characters” (the error catalogue).

What to do: secret_token of set_webhook may contain only A-Z, a-z, 0-9, _ and -: make one with secrets.token_urlsafe(), or encode other data with base64.urlsafe_b64encode and the trailing "=" stripped.

```python
class SecretTokenContainsIllegalCharacters(BadRequest)
```

## `SecretTokenIsTooLong`

Error (tgforge.errors). `error_code` 400 with a description containing “secret token is too long”: Telegram sends “Bad Request: secret token is too long” (the error catalogue).

What to do: secret_token of set_webhook is longer than 256 bytes: use 1-256 of the characters A-Z, a-z, 0-9, _ and -, e.g. secrets.token_urlsafe(32).

```python
class SecretTokenIsTooLong(BadRequest)
```

## `SendAsPeerInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “send_as_peer_invalid”: Telegram sends “Bad Request: SEND_AS_PEER_INVALID” (the error catalogue).

What to do: The identity the message is sent as (SEND_AS_PEER_INVALID) may not post in this chat: a bot posts as itself, or as the channel in a channel, so drop any other sender.

```python
class SendAsPeerInvalid(BadRequest)
```

## `SendDateIsTooFarInFuture`

Error (tgforge.errors). `error_code` 400 with a description containing “send date is too far in the future”: Telegram sends “Bad Request: send date is too far in the future” (the error catalogue).

What to do: The send date lies further ahead than Telegram keeps scheduled messages: choose a nearer date, or hold the message in your own queue until closer to the time.

```python
class SendDateIsTooFarInFuture(BadRequest)
```

## `SenderChatIdIsEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “sender_chat_id is empty”: Telegram sends “Bad Request: sender_chat_id is empty” (the error catalogue).

What to do: ban_chat_sender_chat or unban_chat_sender_chat had no sender_chat_id, or an empty one: pass the id of the channel or group to ban or unban, an int as the sender_chat of its message gave it.

```python
class SenderChatIdIsEmpty(BadRequest)
```

## `SenderChatIdIsNotValidInteger`

Error (tgforge.errors). `error_code` 400 with a description containing “sender_chat_id is not a valid integer”: Telegram sends “Bad Request: sender_chat_id is not a valid Integer” (the error catalogue).

What to do: The sender_chat_id of ban_chat_sender_chat or unban_chat_sender_chat is not an integer: pass the channel's or group's id as an int (such as message.sender_chat.id), never a "@username".

```python
class SenderChatIdIsNotValidInteger(BadRequest)
```

## `SenderChatMustBeSupergroupOrChannel`

Error (tgforge.errors). `error_code` 400 with a description containing “sender chat must be a supergroup or channel”: Telegram sends “Bad Request: sender chat must be a supergroup or channel” (the error catalogue).

What to do: tdlib got a local message whose sender chat is neither a supergroup nor a channel; the Bot API's methods never add local messages: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class SenderChatMustBeSupergroupOrChannel(BadRequest)
```

## `SendingOfInternalDatabaseFilesIsForbidden`

Error (tgforge.errors). `error_code` 400 with a description containing “sending of internal database files is forbidden”: Telegram sends “Bad Request: sending of internal database files is forbidden” (the error catalogue).

What to do: The file:// URI given to the local Bot API server names one of the server's own database files, which it never uploads: copy the file you meant to send out of the server's working directory, or upload it with InputFile.

```python
class SendingOfInternalDatabaseFilesIsForbidden(BadRequest)
```

## `SentMessageContentMustBeExplicitlySpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “sent message content must be explicitly specified”: Telegram sends “Bad Request: sent message content must be explicitly specified” (the error catalogue).

What to do: tdlib raises this for an inline query result without media whose message was left to be its media, but its earlier checks never let such a result through (its message is then built only from an InputMessageContent), so the Bot API never returns it.

```python
class SentMessageContentMustBeExplicitlySpecified(BadRequest)
```

## `ServerError`

Error (tgforge.errors). `error_code` 500–599: a failure on Telegram's side.

What to do: Retry later with a backoff; the request itself may be fine.

```python
class ServerError(TelegramError)
```

## `ServiceMessagesCantBePinned`

Error (tgforge.errors). `error_code` 400 with a description containing “service messages can't be pinned”: Telegram sends “Bad Request: service messages can't be pinned” (the error catalogue).

What to do: pin_chat_message got the message_id of a service message (a member joined, the title changed, a message was pinned, ...), which can't be pinned: pin an ordinary message of the chat.

```python
class ServiceMessagesCantBePinned(BadRequest)
```

## `ShippingOptionIdentifierMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “shipping option identifier must be encoded in utf-8”: Telegram sends “Bad Request: shipping option identifier must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the id of a ShippingOption: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class ShippingOptionIdentifierMustBeEncodedInUtf8(BadRequest)
```

## `ShippingOptionIdentifierMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse shippingoption: …shippingoption identifier must be non-empty”, the text of `CantParseShippingOption` around “Bad Request: shippingOption identifier must be non-empty” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: An item of shipping_options of answer_shipping_query has an empty id: give each ShippingOption an id, which comes back as the shipping_option_id of the order.

```python
class ShippingOptionIdentifierMustBeNonEmpty(CantParseShippingOption)
```
