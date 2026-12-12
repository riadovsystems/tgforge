# Enums and other type aliases

The `Literal` values of enum fields (`tgforge.enums`) and the update aliases (`tgforge.updates`).

## `AnswerChatJoinRequestQueryResult`

Type alias (tgforge.enums). Values of `answerChatJoinRequestQuery.result`.

```python
AnswerChatJoinRequestQueryResult = Literal['approve', 'decline', 'queue']
```

## `BotSubscriptionUpdatedState`

Type alias (tgforge.enums). Values of `BotSubscriptionUpdated.state`.

```python
BotSubscriptionUpdatedState = Literal['canceled', 'active', 'failed']
```

## `ChatFullInfoType`

Type alias (tgforge.enums). Values of `ChatFullInfo.type`: same as `ChatType`.

```python
ChatFullInfoType = Literal['private', 'group', 'supergroup', 'channel']
```

## `ChatType`

Type alias (tgforge.enums). Values of `Chat.type`, `ChatFullInfo.type`.

```python
ChatType = Literal['private', 'group', 'supergroup', 'channel']
```

## `CreateNewStickerSetStickerType`

Type alias (tgforge.enums). Values of `createNewStickerSet.sticker_type`: same as `StickerType`.

```python
CreateNewStickerSetStickerType = Literal['regular', 'mask', 'custom_emoji']
```

## `EncryptedPassportElementType`

Type alias (tgforge.enums). Values of `EncryptedPassportElement.type`.

```python
EncryptedPassportElementType = Literal['personal_details', 'passport', 'driver_license', 'identity_card', 'internal_passport', 'address', 'utility_bill', 'bank_statement', 'rental_agreement', 'passport_registration', 'temporary_registration', 'phone_number', 'email']
```

## `InlineKeyboardButtonStyle`

Type alias (tgforge.enums). Values of `InlineKeyboardButton.style`: same as `KeyboardButtonStyle`.

```python
InlineKeyboardButtonStyle = Literal['danger', 'success', 'primary']
```

## `InlineQueryChatType`

Type alias (tgforge.enums). Values of `InlineQuery.chat_type`: same as `WidgetQueryChatType`.

```python
InlineQueryChatType = Literal['sender', 'private', 'group', 'supergroup', 'channel']
```

## `InlineQueryResultDocumentMimeType`

Type alias (tgforge.enums). Values of `InlineQueryResultDocument.mime_type`.

```python
InlineQueryResultDocumentMimeType = Literal['application/pdf', 'application/zip']
```

## `InlineQueryResultGifThumbnailMimeType`

Type alias (tgforge.enums). Values of `InlineQueryResultGif.thumbnail_mime_type`, `InlineQueryResultMpeg4Gif.thumbnail_mime_type`.

```python
InlineQueryResultGifThumbnailMimeType = Literal['image/jpeg', 'image/gif', 'video/mp4']
```

## `InlineQueryResultMpeg4GifThumbnailMimeType`

Type alias (tgforge.enums). Values of `InlineQueryResultMpeg4Gif.thumbnail_mime_type`: same as `InlineQueryResultGifThumbnailMimeType`.

```python
InlineQueryResultMpeg4GifThumbnailMimeType = Literal['image/jpeg', 'image/gif', 'video/mp4']
```

## `InlineQueryResultVideoMimeType`

Type alias (tgforge.enums). Values of `InlineQueryResultVideo.mime_type`.

```python
InlineQueryResultVideoMimeType = Literal['text/html', 'video/mp4']
```

## `InputMediaVoiceNoteType`

Type alias (tgforge.enums). Values of `InputMediaVoiceNote.type`.

```python
InputMediaVoiceNoteType = Literal['voice_note']
```

## `InputRichBlockButtonsAlign`

Type alias (tgforge.enums). Values of `InputRichBlockButtons.align`: same as `RichBlockTableCellAlign`.

```python
InputRichBlockButtonsAlign = Literal['left', 'center', 'right']
```

## `InputRichBlockListItemType`

Type alias (tgforge.enums). Values of `InputRichBlockListItem.type`: same as `RichBlockListItemType`.

```python
InputRichBlockListItemType = Literal['a', 'A', 'i', 'I', '1']
```

## `InputStickerFormat`

Type alias (tgforge.enums). Values of `InputSticker.format`, `uploadStickerFile.sticker_format`, `setStickerSetThumbnail.format`.

```python
InputStickerFormat = Literal['static', 'animated', 'video']
```

## `KeyboardButtonStyle`

Type alias (tgforge.enums). Values of `KeyboardButton.style`, `InlineKeyboardButton.style`.

```python
KeyboardButtonStyle = Literal['danger', 'success', 'primary']
```

## `MaskPositionPoint`

Type alias (tgforge.enums). Values of `MaskPosition.point`.

```python
MaskPositionPoint = Literal['forehead', 'eyes', 'mouth', 'chin']
```

## `MessageContent`

Type alias (tgforge.enums). Content fields of `Message`: a message has the content `name` when its field `name` is set.

```python
MessageContent = Literal['text', 'rich_message', 'animation', 'audio', 'document', 'live_photo', 'paid_media', 'photo', 'sticker', 'story', 'video', 'video_note', 'voice', 'widget', 'checklist', 'contact', 'dice', 'game', 'poll', 'venue', 'location', 'new_chat_members', 'left_chat_member', 'chat_owner_left', 'chat_owner_changed', 'new_chat_title', 'new_chat_photo', 'delete_chat_photo', 'group_chat_created', 'supergroup_chat_created', 'channel_chat_created', 'message_auto_delete_timer_changed', 'migrate_to_chat_id', 'migrate_from_chat_id', 'pinned_message', 'invoice', 'successful_payment', 'refunded_payment', 'users_shared', 'chat_shared', 'gift', 'unique_gift', 'gift_upgrade_sent', 'connected_website', 'write_access_allowed', 'passport_data', 'proximity_alert_triggered', 'boost_added', 'chat_background_set', 'checklist_tasks_done', 'checklist_tasks_added', 'community_chat_added', 'community_chat_joined', 'community_chat_removed', 'direct_message_price_changed', 'forum_topic_created', 'forum_topic_edited', 'forum_topic_closed', 'forum_topic_reopened', 'general_forum_topic_hidden', 'general_forum_topic_unhidden', 'giveaway_created', 'giveaway', 'giveaway_winners', 'giveaway_completed', 'managed_bot_created', 'paid_message_price_changed', 'paid_messages_waived', 'poll_option_added', 'poll_option_deleted', 'suggested_post_approved', 'suggested_post_approval_failed', 'suggested_post_declined', 'suggested_post_paid', 'suggested_post_refunded', 'ton_wallet_transfer', 'video_chat_scheduled', 'video_chat_started', 'video_chat_ended', 'video_chat_participants_invited', 'web_app_data']
```

## `MessageEntityType`

Type alias (tgforge.enums). Values of `MessageEntity.type`.

```python
MessageEntityType = Literal['mention', 'hashtag', 'cashtag', 'bot_command', 'url', 'email', 'phone_number', 'bank_card_number', 'ton_address', 'bold', 'italic', 'underline', 'strikethrough', 'spoiler', 'blockquote', 'expandable_blockquote', 'code', 'pre', 'text_link', 'text_mention', 'custom_emoji', 'date_time']
```

## `PassportElementErrorDataFieldType`

Type alias (tgforge.enums). Values of `PassportElementErrorDataField.type`.

```python
PassportElementErrorDataFieldType = Literal['personal_details', 'passport', 'driver_license', 'identity_card', 'internal_passport', 'address']
```

## `PassportElementErrorFileType`

Type alias (tgforge.enums). Values of `PassportElementErrorFile.type`, `PassportElementErrorFiles.type`.

```python
PassportElementErrorFileType = Literal['utility_bill', 'bank_statement', 'rental_agreement', 'passport_registration', 'temporary_registration']
```

## `PassportElementErrorFilesType`

Type alias (tgforge.enums). Values of `PassportElementErrorFiles.type`: same as `PassportElementErrorFileType`.

```python
PassportElementErrorFilesType = Literal['utility_bill', 'bank_statement', 'rental_agreement', 'passport_registration', 'temporary_registration']
```

## `PassportElementErrorFrontSideType`

Type alias (tgforge.enums). Values of `PassportElementErrorFrontSide.type`, `PassportElementErrorSelfie.type`.

```python
PassportElementErrorFrontSideType = Literal['passport', 'driver_license', 'identity_card', 'internal_passport']
```

## `PassportElementErrorReverseSideType`

Type alias (tgforge.enums). Values of `PassportElementErrorReverseSide.type`.

```python
PassportElementErrorReverseSideType = Literal['driver_license', 'identity_card']
```

## `PassportElementErrorSelfieType`

Type alias (tgforge.enums). Values of `PassportElementErrorSelfie.type`: same as `PassportElementErrorFrontSideType`.

```python
PassportElementErrorSelfieType = Literal['passport', 'driver_license', 'identity_card', 'internal_passport']
```

## `PassportElementErrorTranslationFileType`

Type alias (tgforge.enums). Values of `PassportElementErrorTranslationFile.type`, `PassportElementErrorTranslationFiles.type`.

```python
PassportElementErrorTranslationFileType = Literal['passport', 'driver_license', 'identity_card', 'internal_passport', 'utility_bill', 'bank_statement', 'rental_agreement', 'passport_registration', 'temporary_registration']
```

## `PassportElementErrorTranslationFilesType`

Type alias (tgforge.enums). Values of `PassportElementErrorTranslationFiles.type`: same as `PassportElementErrorTranslationFileType`.

```python
PassportElementErrorTranslationFilesType = Literal['passport', 'driver_license', 'identity_card', 'internal_passport', 'utility_bill', 'bank_statement', 'rental_agreement', 'passport_registration', 'temporary_registration']
```

## `PollType`

Type alias (tgforge.enums). Values of `Poll.type`, `sendPoll.type`.

```python
PollType = Literal['regular', 'quiz']
```

## `ReactionTypeEmojiEmoji`

Type alias (tgforge.enums). Values of `ReactionTypeEmoji.emoji`.

```python
ReactionTypeEmojiEmoji = Literal['❤', '👍', '👎', '🔥', '🥰', '👏', '😁', '🤔', '🤯', '😱', '🤬', '😢', '🎉', '🤩', '🤮', '💩', '🙏', '👌', '🕊', '🤡', '🥱', '🥴', '😍', '🐳', '❤\u200d🔥', '🌚', '🌭', '💯', '🤣', '⚡', '🍌', '🏆', '💔', '🤨', '😐', '🍓', '🍾', '💋', '🖕', '😈', '😴', '😭', '🤓', '👻', '👨\u200d💻', '👀', '🎃', '🙈', '😇', '😨', '🤝', '✍', '🤗', '🫡', '🎅', '🎄', '☃', '💅', '🤪', '🗿', '🆒', '💘', '🙉', '🦄', '😘', '💊', '🙊', '😎', '👾', '🤷\u200d♂', '🤷', '🤷\u200d♀', '😡']
```

## `RefundedPaymentCurrency`

Type alias (tgforge.enums). Values of `RefundedPayment.currency`.

```python
RefundedPaymentCurrency = Literal['XTR']
```

## `RichBlockButtonsAlign`

Type alias (tgforge.enums). Values of `RichBlockButtons.align`: same as `RichBlockTableCellAlign`.

```python
RichBlockButtonsAlign = Literal['left', 'center', 'right']
```

## `RichBlockListItemType`

Type alias (tgforge.enums). Values of `RichBlockListItem.type`, `InputRichBlockListItem.type`.

```python
RichBlockListItemType = Literal['a', 'A', 'i', 'I', '1']
```

## `RichBlockTableCellAlign`

Type alias (tgforge.enums). Values of `RichBlockTableCell.align`, `RichBlockButtons.align`, `InputRichBlockButtons.align`.

```python
RichBlockTableCellAlign = Literal['left', 'center', 'right']
```

## `RichBlockTableCellValign`

Type alias (tgforge.enums). Values of `RichBlockTableCell.valign`.

```python
RichBlockTableCellValign = Literal['top', 'middle', 'bottom']
```

## `RichMessageButtonStyle`

Type alias (tgforge.enums). Values of `RichMessageButton.style`.

```python
RichMessageButtonStyle = Literal['danger', 'success', 'primary', 'link']
```

## `SendDiceEmoji`

Type alias (tgforge.enums). Values of `sendDice.emoji`.

```python
SendDiceEmoji = Literal['🎲', '🎯', '🏀', '⚽', '🎳', '🎰']
```

## `SendPollType`

Type alias (tgforge.enums). Values of `sendPoll.type`: same as `PollType`.

```python
SendPollType = Literal['regular', 'quiz']
```

## `SetMySettingsCallbackQueryMode`

Type alias (tgforge.enums). Values of `setMySettings.callback_query_mode`.

```python
SetMySettingsCallbackQueryMode = Literal['default', 'auto', 'inline']
```

## `SetStickerSetThumbnailFormat`

Type alias (tgforge.enums). Values of `setStickerSetThumbnail.format`: same as `InputStickerFormat`.

```python
SetStickerSetThumbnailFormat = Literal['static', 'animated', 'video']
```

## `StickerSetStickerType`

Type alias (tgforge.enums). Values of `StickerSet.sticker_type`: same as `StickerType`.

```python
StickerSetStickerType = Literal['regular', 'mask', 'custom_emoji']
```

## `StickerType`

Type alias (tgforge.enums). Values of `Sticker.type`, `StickerSet.sticker_type`, `createNewStickerSet.sticker_type`.

```python
StickerType = Literal['regular', 'mask', 'custom_emoji']
```

## `SuggestedPostInfoState`

Type alias (tgforge.enums). Values of `SuggestedPostInfo.state`.

```python
SuggestedPostInfoState = Literal['pending', 'approved', 'declined']
```

## `SuggestedPostPaidCurrency`

Type alias (tgforge.enums). Values of `SuggestedPostPaid.currency`, `SuggestedPostPrice.currency`, `UniqueGiftInfo.last_resale_currency`.

```python
SuggestedPostPaidCurrency = Literal['XTR', 'TON']
```

## `SuggestedPostPriceCurrency`

Type alias (tgforge.enums). Values of `SuggestedPostPrice.currency`: same as `SuggestedPostPaidCurrency`.

```python
SuggestedPostPriceCurrency = Literal['XTR', 'TON']
```

## `SuggestedPostRefundedReason`

Type alias (tgforge.enums). Values of `SuggestedPostRefunded.reason`.

```python
SuggestedPostRefundedReason = Literal['post_deleted', 'payment_refunded']
```

## `TransactionPartnerUserTransactionType`

Type alias (tgforge.enums). Values of `TransactionPartnerUser.transaction_type`.

```python
TransactionPartnerUserTransactionType = Literal['invoice_payment', 'paid_media_payment', 'gift_purchase', 'premium_purchase', 'business_account_transfer']
```

## `UniqueGiftInfoLastResaleCurrency`

Type alias (tgforge.enums). Values of `UniqueGiftInfo.last_resale_currency`: same as `SuggestedPostPaidCurrency`.

```python
UniqueGiftInfoLastResaleCurrency = Literal['XTR', 'TON']
```

## `UniqueGiftInfoOrigin`

Type alias (tgforge.enums). Values of `UniqueGiftInfo.origin`.

```python
UniqueGiftInfoOrigin = Literal['upgrade', 'transfer', 'resale', 'gifted_upgrade', 'offer']
```

## `UniqueGiftModelRarity`

Type alias (tgforge.enums). Values of `UniqueGiftModel.rarity`.

```python
UniqueGiftModelRarity = Literal['uncommon', 'rare', 'epic', 'legendary']
```

## `UploadStickerFileStickerFormat`

Type alias (tgforge.enums). Values of `uploadStickerFile.sticker_format`: same as `InputStickerFormat`.

```python
UploadStickerFileStickerFormat = Literal['static', 'animated', 'video']
```

## `WidgetQueryChatType`

Type alias (tgforge.enums). Values of `WidgetQuery.chat_type`, `InlineQuery.chat_type`.

```python
WidgetQueryChatType = Literal['sender', 'private', 'group', 'supergroup', 'channel']
```

## `UpdateKind`

Type alias (tgforge.updates). Kinds of update in docs order: the optional fields of `Update`.

```python
UpdateKind = Literal['message', 'edited_message', 'channel_post', 'edited_channel_post', 'business_connection', 'business_message', 'edited_business_message', 'deleted_business_messages', 'guest_message', 'message_reaction', 'message_reaction_count', 'inline_query', 'chosen_inline_result', 'callback_query', 'widget_query', 'shared_widget_query', 'shipping_query', 'pre_checkout_query', 'purchased_paid_media', 'poll', 'poll_answer', 'my_chat_member', 'chat_member', 'chat_join_request', 'chat_boost', 'removed_chat_boost', 'managed_bot', 'subscription', 'stopped_message_generation']
```

## `UpdateKindPayload`

Type alias (tgforge.updates). `(kind, payload)` of one update; the kind tells the payload type apart.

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
