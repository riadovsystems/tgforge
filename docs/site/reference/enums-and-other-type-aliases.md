# Enums and other type aliases

The `Literal` values of enum fields (`tgforge.enums`) and the update aliases (`tgforge.updates`).

### `AnswerChatJoinRequestQueryResult` { #AnswerChatJoinRequestQueryResult }

Type alias (tgforge.enums).

```python
AnswerChatJoinRequestQueryResult = Literal['approve', 'decline', 'queue']
```

Values of `answerChatJoinRequestQuery.result`.

[Bot API docs](https://core.telegram.org/bots/api#answerchatjoinrequestquery)

### `BotSubscriptionUpdatedState` { #BotSubscriptionUpdatedState }

Type alias (tgforge.enums).

```python
BotSubscriptionUpdatedState = Literal['canceled', 'active', 'failed']
```

Values of `BotSubscriptionUpdated.state`.

[Bot API docs](https://core.telegram.org/bots/api#botsubscriptionupdated)

### `ChatFullInfoType` { #ChatFullInfoType }

Type alias (tgforge.enums).

```python
ChatFullInfoType = Literal['private', 'group', 'supergroup', 'channel']
```

Values of `ChatFullInfo.type`: same as [`ChatType`](#ChatType).

[Bot API docs](https://core.telegram.org/bots/api#chatfullinfo)

### `ChatType` { #ChatType }

Type alias (tgforge.enums).

```python
ChatType = Literal['private', 'group', 'supergroup', 'channel']
```

Values of `Chat.type`, `ChatFullInfo.type`.

[Bot API docs](https://core.telegram.org/bots/api#chat)

### `CreateNewStickerSetStickerType` { #CreateNewStickerSetStickerType }

Type alias (tgforge.enums).

```python
CreateNewStickerSetStickerType = Literal['regular', 'mask', 'custom_emoji']
```

Values of `createNewStickerSet.sticker_type`: same as [`StickerType`](#StickerType).

[Bot API docs](https://core.telegram.org/bots/api#createnewstickerset)

### `EncryptedPassportElementType` { #EncryptedPassportElementType }

Type alias (tgforge.enums).

```python
EncryptedPassportElementType = Literal['personal_details', 'passport', 'driver_license', 'identity_card', 'internal_passport', 'address', 'utility_bill', 'bank_statement', 'rental_agreement', 'passport_registration', 'temporary_registration', 'phone_number', 'email']
```

Values of `EncryptedPassportElement.type`.

[Bot API docs](https://core.telegram.org/bots/api#encryptedpassportelement)

### `InlineKeyboardButtonStyle` { #InlineKeyboardButtonStyle }

Type alias (tgforge.enums).

```python
InlineKeyboardButtonStyle = Literal['danger', 'success', 'primary']
```

Values of `InlineKeyboardButton.style`: same as [`KeyboardButtonStyle`](#KeyboardButtonStyle).

[Bot API docs](https://core.telegram.org/bots/api#inlinekeyboardbutton)

### `InlineQueryChatType` { #InlineQueryChatType }

Type alias (tgforge.enums).

```python
InlineQueryChatType = Literal['sender', 'private', 'group', 'supergroup', 'channel']
```

Values of `InlineQuery.chat_type`: same as [`WidgetQueryChatType`](#WidgetQueryChatType).

[Bot API docs](https://core.telegram.org/bots/api#inlinequery)

### `InlineQueryResultDocumentMimeType` { #InlineQueryResultDocumentMimeType }

Type alias (tgforge.enums).

```python
InlineQueryResultDocumentMimeType = Literal['application/pdf', 'application/zip']
```

Values of `InlineQueryResultDocument.mime_type`.

[Bot API docs](https://core.telegram.org/bots/api#inlinequeryresultdocument)

### `InlineQueryResultGifThumbnailMimeType` { #InlineQueryResultGifThumbnailMimeType }

Type alias (tgforge.enums).

```python
InlineQueryResultGifThumbnailMimeType = Literal['image/jpeg', 'image/gif', 'video/mp4']
```

Values of `InlineQueryResultGif.thumbnail_mime_type`, `InlineQueryResultMpeg4Gif.thumbnail_mime_type`.

[Bot API docs](https://core.telegram.org/bots/api#inlinequeryresultgif)

### `InlineQueryResultMpeg4GifThumbnailMimeType` { #InlineQueryResultMpeg4GifThumbnailMimeType }

Type alias (tgforge.enums).

```python
InlineQueryResultMpeg4GifThumbnailMimeType = Literal['image/jpeg', 'image/gif', 'video/mp4']
```

Values of `InlineQueryResultMpeg4Gif.thumbnail_mime_type`: same as [`InlineQueryResultGifThumbnailMimeType`](#InlineQueryResultGifThumbnailMimeType).

[Bot API docs](https://core.telegram.org/bots/api#inlinequeryresultmpeg4gif)

### `InlineQueryResultVideoMimeType` { #InlineQueryResultVideoMimeType }

Type alias (tgforge.enums).

```python
InlineQueryResultVideoMimeType = Literal['text/html', 'video/mp4']
```

Values of `InlineQueryResultVideo.mime_type`.

[Bot API docs](https://core.telegram.org/bots/api#inlinequeryresultvideo)

### `InputMediaVoiceNoteType` { #InputMediaVoiceNoteType }

Type alias (tgforge.enums).

```python
InputMediaVoiceNoteType = Literal['voice_note']
```

Values of `InputMediaVoiceNote.type`.

[Bot API docs](https://core.telegram.org/bots/api#inputmediavoicenote)

### `InputRichBlockButtonsAlign` { #InputRichBlockButtonsAlign }

Type alias (tgforge.enums).

```python
InputRichBlockButtonsAlign = Literal['left', 'center', 'right']
```

Values of `InputRichBlockButtons.align`: same as [`RichBlockTableCellAlign`](#RichBlockTableCellAlign).

[Bot API docs](https://core.telegram.org/bots/api#inputrichblockbuttons)

### `InputRichBlockListItemType` { #InputRichBlockListItemType }

Type alias (tgforge.enums).

```python
InputRichBlockListItemType = Literal['a', 'A', 'i', 'I', '1']
```

Values of `InputRichBlockListItem.type`: same as [`RichBlockListItemType`](#RichBlockListItemType).

[Bot API docs](https://core.telegram.org/bots/api#inputrichblocklistitem)

### `InputStickerFormat` { #InputStickerFormat }

Type alias (tgforge.enums).

```python
InputStickerFormat = Literal['static', 'animated', 'video']
```

Values of `InputSticker.format`, `uploadStickerFile.sticker_format`, `setStickerSetThumbnail.format`.

[Bot API docs](https://core.telegram.org/bots/api#inputsticker)

### `KeyboardButtonStyle` { #KeyboardButtonStyle }

Type alias (tgforge.enums).

```python
KeyboardButtonStyle = Literal['danger', 'success', 'primary']
```

Values of `KeyboardButton.style`, `InlineKeyboardButton.style`.

[Bot API docs](https://core.telegram.org/bots/api#keyboardbutton)

### `MaskPositionPoint` { #MaskPositionPoint }

Type alias (tgforge.enums).

```python
MaskPositionPoint = Literal['forehead', 'eyes', 'mouth', 'chin']
```

Values of `MaskPosition.point`.

[Bot API docs](https://core.telegram.org/bots/api#maskposition)

### `MessageContent` { #MessageContent }

Type alias (tgforge.enums).

```python
MessageContent = Literal['text', 'rich_message', 'animation', 'audio', 'document', 'live_photo', 'paid_media', 'photo', 'sticker', 'story', 'video', 'video_note', 'voice', 'widget', 'checklist', 'contact', 'dice', 'game', 'poll', 'venue', 'location', 'new_chat_members', 'left_chat_member', 'chat_owner_left', 'chat_owner_changed', 'new_chat_title', 'new_chat_photo', 'delete_chat_photo', 'group_chat_created', 'supergroup_chat_created', 'channel_chat_created', 'message_auto_delete_timer_changed', 'migrate_to_chat_id', 'migrate_from_chat_id', 'pinned_message', 'invoice', 'successful_payment', 'refunded_payment', 'users_shared', 'chat_shared', 'gift', 'unique_gift', 'gift_upgrade_sent', 'connected_website', 'write_access_allowed', 'passport_data', 'proximity_alert_triggered', 'boost_added', 'chat_background_set', 'checklist_tasks_done', 'checklist_tasks_added', 'community_chat_added', 'community_chat_joined', 'community_chat_removed', 'direct_message_price_changed', 'forum_topic_created', 'forum_topic_edited', 'forum_topic_closed', 'forum_topic_reopened', 'general_forum_topic_hidden', 'general_forum_topic_unhidden', 'giveaway_created', 'giveaway', 'giveaway_winners', 'giveaway_completed', 'managed_bot_created', 'paid_message_price_changed', 'paid_messages_waived', 'poll_option_added', 'poll_option_deleted', 'suggested_post_approved', 'suggested_post_approval_failed', 'suggested_post_declined', 'suggested_post_paid', 'suggested_post_refunded', 'ton_wallet_transfer', 'video_chat_scheduled', 'video_chat_started', 'video_chat_ended', 'video_chat_participants_invited', 'web_app_data']
```

Content fields of [`Message`](types.md#Message): a message has the content `name` when its field `name` is set. The values of the `content=` handler filter.

### `MessageEntityType` { #MessageEntityType }

Type alias (tgforge.enums).

```python
MessageEntityType = Literal['mention', 'hashtag', 'cashtag', 'bot_command', 'url', 'email', 'phone_number', 'bank_card_number', 'ton_address', 'bold', 'italic', 'underline', 'strikethrough', 'spoiler', 'blockquote', 'expandable_blockquote', 'code', 'pre', 'text_link', 'text_mention', 'custom_emoji', 'date_time']
```

Values of `MessageEntity.type`.

[Bot API docs](https://core.telegram.org/bots/api#messageentity)

### `PassportElementErrorDataFieldType` { #PassportElementErrorDataFieldType }

Type alias (tgforge.enums).

```python
PassportElementErrorDataFieldType = Literal['personal_details', 'passport', 'driver_license', 'identity_card', 'internal_passport', 'address']
```

Values of `PassportElementErrorDataField.type`.

[Bot API docs](https://core.telegram.org/bots/api#passportelementerrordatafield)

### `PassportElementErrorFileType` { #PassportElementErrorFileType }

Type alias (tgforge.enums).

```python
PassportElementErrorFileType = Literal['utility_bill', 'bank_statement', 'rental_agreement', 'passport_registration', 'temporary_registration']
```

Values of `PassportElementErrorFile.type`, `PassportElementErrorFiles.type`.

[Bot API docs](https://core.telegram.org/bots/api#passportelementerrorfile)

### `PassportElementErrorFilesType` { #PassportElementErrorFilesType }

Type alias (tgforge.enums).

```python
PassportElementErrorFilesType = Literal['utility_bill', 'bank_statement', 'rental_agreement', 'passport_registration', 'temporary_registration']
```

Values of `PassportElementErrorFiles.type`: same as [`PassportElementErrorFileType`](#PassportElementErrorFileType).

[Bot API docs](https://core.telegram.org/bots/api#passportelementerrorfiles)

### `PassportElementErrorFrontSideType` { #PassportElementErrorFrontSideType }

Type alias (tgforge.enums).

```python
PassportElementErrorFrontSideType = Literal['passport', 'driver_license', 'identity_card', 'internal_passport']
```

Values of `PassportElementErrorFrontSide.type`, `PassportElementErrorSelfie.type`.

[Bot API docs](https://core.telegram.org/bots/api#passportelementerrorfrontside)

### `PassportElementErrorReverseSideType` { #PassportElementErrorReverseSideType }

Type alias (tgforge.enums).

```python
PassportElementErrorReverseSideType = Literal['driver_license', 'identity_card']
```

Values of `PassportElementErrorReverseSide.type`.

[Bot API docs](https://core.telegram.org/bots/api#passportelementerrorreverseside)

### `PassportElementErrorSelfieType` { #PassportElementErrorSelfieType }

Type alias (tgforge.enums).

```python
PassportElementErrorSelfieType = Literal['passport', 'driver_license', 'identity_card', 'internal_passport']
```

Values of `PassportElementErrorSelfie.type`: same as [`PassportElementErrorFrontSideType`](#PassportElementErrorFrontSideType).

[Bot API docs](https://core.telegram.org/bots/api#passportelementerrorselfie)

### `PassportElementErrorTranslationFileType` { #PassportElementErrorTranslationFileType }

Type alias (tgforge.enums).

```python
PassportElementErrorTranslationFileType = Literal['passport', 'driver_license', 'identity_card', 'internal_passport', 'utility_bill', 'bank_statement', 'rental_agreement', 'passport_registration', 'temporary_registration']
```

Values of `PassportElementErrorTranslationFile.type`, `PassportElementErrorTranslationFiles.type`.

[Bot API docs](https://core.telegram.org/bots/api#passportelementerrortranslationfile)

### `PassportElementErrorTranslationFilesType` { #PassportElementErrorTranslationFilesType }

Type alias (tgforge.enums).

```python
PassportElementErrorTranslationFilesType = Literal['passport', 'driver_license', 'identity_card', 'internal_passport', 'utility_bill', 'bank_statement', 'rental_agreement', 'passport_registration', 'temporary_registration']
```

Values of `PassportElementErrorTranslationFiles.type`: same as [`PassportElementErrorTranslationFileType`](#PassportElementErrorTranslationFileType).

[Bot API docs](https://core.telegram.org/bots/api#passportelementerrortranslationfiles)

### `PollType` { #PollType }

Type alias (tgforge.enums).

```python
PollType = Literal['regular', 'quiz']
```

Values of `Poll.type`, `sendPoll.type`.

[Bot API docs](https://core.telegram.org/bots/api#poll)

### `ReactionTypeEmojiEmoji` { #ReactionTypeEmojiEmoji }

Type alias (tgforge.enums).

```python
ReactionTypeEmojiEmoji = Literal['❤', '👍', '👎', '🔥', '🥰', '👏', '😁', '🤔', '🤯', '😱', '🤬', '😢', '🎉', '🤩', '🤮', '💩', '🙏', '👌', '🕊', '🤡', '🥱', '🥴', '😍', '🐳', '❤\u200d🔥', '🌚', '🌭', '💯', '🤣', '⚡', '🍌', '🏆', '💔', '🤨', '😐', '🍓', '🍾', '💋', '🖕', '😈', '😴', '😭', '🤓', '👻', '👨\u200d💻', '👀', '🎃', '🙈', '😇', '😨', '🤝', '✍', '🤗', '🫡', '🎅', '🎄', '☃', '💅', '🤪', '🗿', '🆒', '💘', '🙉', '🦄', '😘', '💊', '🙊', '😎', '👾', '🤷\u200d♂', '🤷', '🤷\u200d♀', '😡']
```

Values of `ReactionTypeEmoji.emoji`.

[Bot API docs](https://core.telegram.org/bots/api#reactiontypeemoji)

### `RefundedPaymentCurrency` { #RefundedPaymentCurrency }

Type alias (tgforge.enums).

```python
RefundedPaymentCurrency = Literal['XTR']
```

Values of `RefundedPayment.currency`.

[Bot API docs](https://core.telegram.org/bots/api#refundedpayment)

### `RichBlockButtonsAlign` { #RichBlockButtonsAlign }

Type alias (tgforge.enums).

```python
RichBlockButtonsAlign = Literal['left', 'center', 'right']
```

Values of `RichBlockButtons.align`: same as [`RichBlockTableCellAlign`](#RichBlockTableCellAlign).

[Bot API docs](https://core.telegram.org/bots/api#richblockbuttons)

### `RichBlockListItemType` { #RichBlockListItemType }

Type alias (tgforge.enums).

```python
RichBlockListItemType = Literal['a', 'A', 'i', 'I', '1']
```

Values of `RichBlockListItem.type`, `InputRichBlockListItem.type`.

[Bot API docs](https://core.telegram.org/bots/api#richblocklistitem)

### `RichBlockTableCellAlign` { #RichBlockTableCellAlign }

Type alias (tgforge.enums).

```python
RichBlockTableCellAlign = Literal['left', 'center', 'right']
```

Values of `RichBlockTableCell.align`, `RichBlockButtons.align`, `InputRichBlockButtons.align`.

[Bot API docs](https://core.telegram.org/bots/api#richblocktablecell)

### `RichBlockTableCellValign` { #RichBlockTableCellValign }

Type alias (tgforge.enums).

```python
RichBlockTableCellValign = Literal['top', 'middle', 'bottom']
```

Values of `RichBlockTableCell.valign`.

[Bot API docs](https://core.telegram.org/bots/api#richblocktablecell)

### `RichMessageButtonStyle` { #RichMessageButtonStyle }

Type alias (tgforge.enums).

```python
RichMessageButtonStyle = Literal['danger', 'success', 'primary', 'link']
```

Values of `RichMessageButton.style`.

[Bot API docs](https://core.telegram.org/bots/api#richmessagebutton)

### `SendDiceEmoji` { #SendDiceEmoji }

Type alias (tgforge.enums).

```python
SendDiceEmoji = Literal['🎲', '🎯', '🏀', '⚽', '🎳', '🎰']
```

Values of `sendDice.emoji`.

[Bot API docs](https://core.telegram.org/bots/api#senddice)

### `SendPollType` { #SendPollType }

Type alias (tgforge.enums).

```python
SendPollType = Literal['regular', 'quiz']
```

Values of `sendPoll.type`: same as [`PollType`](#PollType).

[Bot API docs](https://core.telegram.org/bots/api#sendpoll)

### `SetMySettingsCallbackQueryMode` { #SetMySettingsCallbackQueryMode }

Type alias (tgforge.enums).

```python
SetMySettingsCallbackQueryMode = Literal['default', 'auto', 'inline']
```

Values of `setMySettings.callback_query_mode`.

[Bot API docs](https://core.telegram.org/bots/api#setmysettings)

### `SetStickerSetThumbnailFormat` { #SetStickerSetThumbnailFormat }

Type alias (tgforge.enums).

```python
SetStickerSetThumbnailFormat = Literal['static', 'animated', 'video']
```

Values of `setStickerSetThumbnail.format`: same as [`InputStickerFormat`](#InputStickerFormat).

[Bot API docs](https://core.telegram.org/bots/api#setstickersetthumbnail)

### `StickerSetStickerType` { #StickerSetStickerType }

Type alias (tgforge.enums).

```python
StickerSetStickerType = Literal['regular', 'mask', 'custom_emoji']
```

Values of `StickerSet.sticker_type`: same as [`StickerType`](#StickerType).

[Bot API docs](https://core.telegram.org/bots/api#stickerset)

### `StickerType` { #StickerType }

Type alias (tgforge.enums).

```python
StickerType = Literal['regular', 'mask', 'custom_emoji']
```

Values of `Sticker.type`, `StickerSet.sticker_type`, `createNewStickerSet.sticker_type`.

[Bot API docs](https://core.telegram.org/bots/api#sticker)

### `SuggestedPostInfoState` { #SuggestedPostInfoState }

Type alias (tgforge.enums).

```python
SuggestedPostInfoState = Literal['pending', 'approved', 'declined']
```

Values of `SuggestedPostInfo.state`.

[Bot API docs](https://core.telegram.org/bots/api#suggestedpostinfo)

### `SuggestedPostPaidCurrency` { #SuggestedPostPaidCurrency }

Type alias (tgforge.enums).

```python
SuggestedPostPaidCurrency = Literal['XTR', 'TON']
```

Values of `SuggestedPostPaid.currency`, `SuggestedPostPrice.currency`, `UniqueGiftInfo.last_resale_currency`.

[Bot API docs](https://core.telegram.org/bots/api#suggestedpostpaid)

### `SuggestedPostPriceCurrency` { #SuggestedPostPriceCurrency }

Type alias (tgforge.enums).

```python
SuggestedPostPriceCurrency = Literal['XTR', 'TON']
```

Values of `SuggestedPostPrice.currency`: same as [`SuggestedPostPaidCurrency`](#SuggestedPostPaidCurrency).

[Bot API docs](https://core.telegram.org/bots/api#suggestedpostprice)

### `SuggestedPostRefundedReason` { #SuggestedPostRefundedReason }

Type alias (tgforge.enums).

```python
SuggestedPostRefundedReason = Literal['post_deleted', 'payment_refunded']
```

Values of `SuggestedPostRefunded.reason`.

[Bot API docs](https://core.telegram.org/bots/api#suggestedpostrefunded)

### `TransactionPartnerUserTransactionType` { #TransactionPartnerUserTransactionType }

Type alias (tgforge.enums).

```python
TransactionPartnerUserTransactionType = Literal['invoice_payment', 'paid_media_payment', 'gift_purchase', 'premium_purchase', 'business_account_transfer']
```

Values of `TransactionPartnerUser.transaction_type`.

[Bot API docs](https://core.telegram.org/bots/api#transactionpartneruser)

### `UniqueGiftInfoLastResaleCurrency` { #UniqueGiftInfoLastResaleCurrency }

Type alias (tgforge.enums).

```python
UniqueGiftInfoLastResaleCurrency = Literal['XTR', 'TON']
```

Values of `UniqueGiftInfo.last_resale_currency`: same as [`SuggestedPostPaidCurrency`](#SuggestedPostPaidCurrency).

[Bot API docs](https://core.telegram.org/bots/api#uniquegiftinfo)

### `UniqueGiftInfoOrigin` { #UniqueGiftInfoOrigin }

Type alias (tgforge.enums).

```python
UniqueGiftInfoOrigin = Literal['upgrade', 'transfer', 'resale', 'gifted_upgrade', 'offer']
```

Values of `UniqueGiftInfo.origin`.

[Bot API docs](https://core.telegram.org/bots/api#uniquegiftinfo)

### `UniqueGiftModelRarity` { #UniqueGiftModelRarity }

Type alias (tgforge.enums).

```python
UniqueGiftModelRarity = Literal['uncommon', 'rare', 'epic', 'legendary']
```

Values of `UniqueGiftModel.rarity`.

[Bot API docs](https://core.telegram.org/bots/api#uniquegiftmodel)

### `UploadStickerFileStickerFormat` { #UploadStickerFileStickerFormat }

Type alias (tgforge.enums).

```python
UploadStickerFileStickerFormat = Literal['static', 'animated', 'video']
```

Values of `uploadStickerFile.sticker_format`: same as [`InputStickerFormat`](#InputStickerFormat).

[Bot API docs](https://core.telegram.org/bots/api#uploadstickerfile)

### `WidgetQueryChatType` { #WidgetQueryChatType }

Type alias (tgforge.enums).

```python
WidgetQueryChatType = Literal['sender', 'private', 'group', 'supergroup', 'channel']
```

Values of `WidgetQuery.chat_type`, `InlineQuery.chat_type`.

[Bot API docs](https://core.telegram.org/bots/api#widgetquery)

### `UpdateKind` { #UpdateKind }

Type alias (tgforge.updates).

```python
UpdateKind = Literal['message', 'edited_message', 'channel_post', 'edited_channel_post', 'business_connection', 'business_message', 'edited_business_message', 'deleted_business_messages', 'guest_message', 'message_reaction', 'message_reaction_count', 'inline_query', 'chosen_inline_result', 'callback_query', 'widget_query', 'shared_widget_query', 'shipping_query', 'pre_checkout_query', 'purchased_paid_media', 'poll', 'poll_answer', 'my_chat_member', 'chat_member', 'chat_join_request', 'chat_boost', 'removed_chat_boost', 'managed_bot', 'subscription', 'stopped_message_generation']
```

Kinds of update in docs order: the optional fields of [`Update`](types.md#Update).

### `UpdateKindPayload` { #UpdateKindPayload }

Type alias (tgforge.updates).

```python
UpdateKindPayload = (
    tuple[Literal['message'], Message]
    | tuple[Literal['edited_message'], Message]
    | tuple[Literal['channel_post'], Message]
    | tuple[Literal['edited_channel_post'], Message]
    | tuple[Literal['business_connection'], BusinessConnection]
    | tuple[Literal['business_message'], Message]
    | tuple[Literal['edited_business_message'], Message]
    | tuple[Literal['deleted_business_messages'], BusinessMessagesDeleted]
    | tuple[Literal['guest_message'], Message]
    | tuple[Literal['message_reaction'], MessageReactionUpdated]
    | tuple[Literal['message_reaction_count'], MessageReactionCountUpdated]
    | tuple[Literal['inline_query'], InlineQuery]
    | tuple[Literal['chosen_inline_result'], ChosenInlineResult]
    | tuple[Literal['callback_query'], CallbackQuery]
    | tuple[Literal['widget_query'], WidgetQuery]
    | tuple[Literal['shared_widget_query'], SharedWidgetQuery]
    | tuple[Literal['shipping_query'], ShippingQuery]
    | tuple[Literal['pre_checkout_query'], PreCheckoutQuery]
    | tuple[Literal['purchased_paid_media'], PaidMediaPurchased]
    | tuple[Literal['poll'], Poll]
    | tuple[Literal['poll_answer'], PollAnswer]
    | tuple[Literal['my_chat_member'], ChatMemberUpdated]
    | tuple[Literal['chat_member'], ChatMemberUpdated]
    | tuple[Literal['chat_join_request'], ChatJoinRequest]
    | tuple[Literal['chat_boost'], ChatBoostUpdated]
    | tuple[Literal['removed_chat_boost'], ChatBoostRemoved]
    | tuple[Literal['managed_bot'], ManagedBotUpdated]
    | tuple[Literal['subscription'], BotSubscriptionUpdated]
    | tuple[Literal['stopped_message_generation'], MessageGenerationStopped]
)
```

`(kind, payload)` of one update; the kind tells the payload type apart. A type checker narrows the payload by the kind in `match` (`case ("message", message):`) or on `item[0] == "message"`, but not after unpacking into two variables.
