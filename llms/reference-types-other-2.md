# Types: other (2)

## `MessageOriginUser`

Type (tgforge.types). The message was originally sent by a known user.

```python
class MessageOriginUser
MessageOriginUser(*, date: int, sender_user: User)
```

## `MessageReactionCountUpdated`

Type (tgforge.types). This object represents reaction changes on a message with anonymous reactions.

```python
class MessageReactionCountUpdated
MessageReactionCountUpdated(*, chat: Chat, message_id: int, date: int, reactions: list[ReactionCount])
```

## `MessageReactionUpdated`

Type (tgforge.types). This object represents a change of a reaction on a message performed by a user.

```python
class MessageReactionUpdated
MessageReactionUpdated(
    *,
    chat: Chat,
    message_id: int,
    user: User | None = None,
    actor_chat: Chat | None = None,
    date: int,
    old_reaction: list[ReactionTypeEmoji | ReactionTypeCustomEmoji | ReactionTypePaid],
    new_reaction: list[ReactionTypeEmoji | ReactionTypeCustomEmoji | ReactionTypePaid],
)
```

## `OrderInfo`

Type (tgforge.types). This object represents information about an order.

```python
class OrderInfo
OrderInfo(
    *,
    name: str | None = None,
    phone_number: str | None = None,
    email: str | None = None,
    shipping_address: ShippingAddress | None = None,
)
```

## `OwnedGift`

Type (tgforge.types). This object describes a gift received and owned by a user or a chat.

```python
OwnedGift = OwnedGiftRegular | OwnedGiftUnique
```

## `OwnedGiftRegular`

Type (tgforge.types). Describes a regular gift owned by a user or a chat.

```python
class OwnedGiftRegular
OwnedGiftRegular(
    *,
    gift: Gift,
    owned_gift_id: str | None = None,
    sender_user: User | None = None,
    send_date: int,
    text: str | None = None,
    entities: list[MessageEntity] | None = None,
    is_private: Literal[True] | None = None,
    is_saved: Literal[True] | None = None,
    can_be_upgraded: Literal[True] | None = None,
    was_refunded: Literal[True] | None = None,
    convert_star_count: int | None = None,
    prepaid_upgrade_star_count: int | None = None,
    is_upgrade_separate: Literal[True] | None = None,
    unique_gift_number: int | None = None,
)
```

## `OwnedGiftUnique`

Type (tgforge.types). Describes a unique gift received and owned by a user or a chat.

```python
class OwnedGiftUnique
OwnedGiftUnique(
    *,
    gift: UniqueGift,
    owned_gift_id: str | None = None,
    sender_user: User | None = None,
    send_date: int,
    is_saved: Literal[True] | None = None,
    can_be_transferred: Literal[True] | None = None,
    transfer_star_count: int | None = None,
    next_transfer_date: int | None = None,
)
```

## `PaidMedia`

Type (tgforge.types). This object describes paid media.

```python
PaidMedia = PaidMediaLivePhoto | PaidMediaPhoto | PaidMediaPreview | PaidMediaVideo
```

## `PaidMediaInfo`

Type (tgforge.types). Describes the paid media added to a message.

```python
class PaidMediaInfo
PaidMediaInfo(
    *,
    star_count: int,
    paid_media: list[PaidMediaLivePhoto | PaidMediaPhoto | PaidMediaPreview | PaidMediaVideo],
)
```

## `PaidMediaLivePhoto`

Type (tgforge.types). The paid media is a live photo.

```python
class PaidMediaLivePhoto
PaidMediaLivePhoto(*, live_photo: LivePhoto)
```

## `PaidMediaPhoto`

Type (tgforge.types). The paid media is a photo.

```python
class PaidMediaPhoto
PaidMediaPhoto(*, photo: list[PhotoSize])
```

## `PaidMediaPreview`

Type (tgforge.types). The paid media isn't available before the payment.

```python
class PaidMediaPreview
PaidMediaPreview(*, width: int | None = None, height: int | None = None, duration: int | None = None)
```

## `PaidMediaPurchased`

Type (tgforge.types). This object contains information about a paid media purchase.

```python
class PaidMediaPurchased
PaidMediaPurchased(*, from_user: User, paid_media_payload: str)
```

## `PaidMediaVideo`

Type (tgforge.types). The paid media is a video.

```python
class PaidMediaVideo
PaidMediaVideo(*, video: Video)
```

## `PaidMessagePriceChanged`

Type (tgforge.types). Describes a service message about a change in the price of paid messages within a chat.

```python
class PaidMessagePriceChanged
PaidMessagePriceChanged(*, paid_message_star_count: int)
```

## `PaidMessagesWaived`

Type (tgforge.types). Describes a service message about the sender of the message using a link of the other user, which allows sending messages to the user without paying Telegram Stars.

```python
class PaidMessagesWaived
PaidMessagesWaived()
```

## `PassportData`

Type (tgforge.types). Describes Telegram Passport data shared with the bot by the user.

```python
class PassportData
PassportData(*, data: list[EncryptedPassportElement], credentials: EncryptedCredentials)
```

## `PassportFile`

Type (tgforge.types). This object represents a file uploaded to Telegram Passport.

```python
class PassportFile
PassportFile(*, file_id: str, file_unique_id: str, file_size: int, file_date: int)
```

## `PhotoSize`

Type (tgforge.types). This object represents one size of a photo or a file / sticker thumbnail.

```python
class PhotoSize
PhotoSize(*, file_id: str, file_unique_id: str, width: int, height: int, file_size: int | None = None)
```

## `PollAnswer`

Type (tgforge.types). This object represents an answer of a user in a non-anonymous poll.

```python
class PollAnswer
PollAnswer(
    *,
    poll_id: str,
    voter_chat: Chat | None = None,
    user: User | None = None,
    option_ids: list[int],
    option_persistent_ids: list[str],
)
```

## `PollMedia`

Type (tgforge.types). At most one of the optional fields can be present in any given object.

```python
class PollMedia
PollMedia(
    *,
    animation: Animation | None = None,
    audio: Audio | None = None,
    document: Document | None = None,
    link: Link | None = None,
    live_photo: LivePhoto | None = None,
    location: Location | None = None,
    photo: list[PhotoSize] | None = None,
    sticker: Sticker | None = None,
    venue: Venue | None = None,
    video: Video | None = None,
)
```

## `PollOption`

Type (tgforge.types). This object contains information about one answer option in a poll.

```python
class PollOption
PollOption(
    *,
    persistent_id: str,
    text: str,
    text_entities: list[MessageEntity] | None = None,
    media: PollMedia | None = None,
    voter_count: int,
    added_by_user: User | None = None,
    added_by_chat: Chat | None = None,
    addition_date: int | None = None,
)
```

## `PollOptionAdded`

Type (tgforge.types). Describes a service message about an option added to a poll.

```python
class PollOptionAdded
PollOptionAdded(
    *,
    poll_message: MaybeInaccessibleMessage | None = None,
    option_persistent_id: str,
    option_text: str,
    option_text_entities: list[MessageEntity] | None = None,
)
```

## `PollOptionDeleted`

Type (tgforge.types). Describes a service message about an option deleted from a poll.

```python
class PollOptionDeleted
PollOptionDeleted(
    *,
    poll_message: MaybeInaccessibleMessage | None = None,
    option_persistent_id: str,
    option_text: str,
    option_text_entities: list[MessageEntity] | None = None,
)
```

## `PreCheckoutQuery`

Type (tgforge.types). This object contains information about an incoming pre-checkout query.

```python
class PreCheckoutQuery
PreCheckoutQuery(
    *,
    id: str,
    from_user: User,
    currency: str,
    total_amount: int,
    invoice_payload: str,
    shipping_option_id: str | None = None,
    order_info: OrderInfo | None = None,
)
```

## `ProximityAlertTriggered`

Type (tgforge.types). This object represents the content of a service message, sent whenever a user in the chat triggers a proximity alert set by another user.

```python
class ProximityAlertTriggered
ProximityAlertTriggered(*, traveler: User, watcher: User, distance: int)
```

## `ReactionCount`

Type (tgforge.types). Represents a reaction added to a message along with the number of times it was added.

```python
class ReactionCount
ReactionCount(*, type: ReactionTypeEmoji | ReactionTypeCustomEmoji | ReactionTypePaid, total_count: int)
```

## `RefundedPayment`

Type (tgforge.types). This object contains basic information about a refunded payment.

```python
class RefundedPayment
RefundedPayment(
    *,
    currency: Literal['XTR'] | str,
    total_amount: int,
    invoice_payload: str,
    telegram_payment_charge_id: str,
    provider_payment_charge_id: str | None = None,
)
```

## `ResponseParameters`

Type (tgforge.types). Describes why a request was unsuccessful.

```python
class ResponseParameters
ResponseParameters(*, migrate_to_chat_id: int | None = None, retry_after: int | None = None)
```

## `RevenueWithdrawalState`

Type (tgforge.types). This object describes the state of a revenue withdrawal operation.

```python
RevenueWithdrawalState = RevenueWithdrawalStatePending | RevenueWithdrawalStateSucceeded | RevenueWithdrawalStateFailed
```

## `RevenueWithdrawalStateFailed`

Type (tgforge.types). The withdrawal failed and the transaction was refunded.

```python
class RevenueWithdrawalStateFailed
RevenueWithdrawalStateFailed()
```

## `RevenueWithdrawalStatePending`

Type (tgforge.types). The withdrawal is in progress.

```python
class RevenueWithdrawalStatePending
RevenueWithdrawalStatePending()
```

## `RevenueWithdrawalStateSucceeded`

Type (tgforge.types). The withdrawal succeeded.

```python
class RevenueWithdrawalStateSucceeded
RevenueWithdrawalStateSucceeded(*, date: int, url: str)
```

## `RichBlock`

Type (tgforge.types). This object represents a block in a rich formatted message.

```python
RichBlock = (
    RichBlockParagraph
    | RichBlockSectionHeading
    | RichBlockPreformatted
    | RichBlockFooter
    | RichBlockDivider
    | RichBlockMathematicalExpression
    | RichBlockAnchor
    | RichBlockList
    | RichBlockBlockQuotation
    | RichBlockExpandableBlockQuotation
    | RichBlockPullQuotation
    | RichBlockCollage
    | RichBlockSlideshow
    | RichBlockTable
    | RichBlockDetails
    | RichBlockMap
    | RichBlockButtons
    | RichBlockAnimation
    | RichBlockAudio
    | RichBlockDocument
    | RichBlockPhoto
    | RichBlockVideo
    | RichBlockVoiceNote
    | RichBlockThinking
)
```

## `RichBlockAnchor`

Type (tgforge.types). A block with an anchor, corresponding to the HTML tag <a> with the attribute name.

```python
class RichBlockAnchor
RichBlockAnchor(*, name: str)
```

## `RichBlockAnimation`

Type (tgforge.types). A block with an animation, corresponding to the HTML tag <video>.

```python
class RichBlockAnimation
RichBlockAnimation(
    *,
    animation: Animation,
    has_spoiler: Literal[True] | None = None,
    caption: RichBlockCaption | None = None,
)
```

## `RichBlockAudio`

Type (tgforge.types). A block with a music file, corresponding to the HTML tag <audio>.

```python
class RichBlockAudio
RichBlockAudio(*, audio: Audio, caption: RichBlockCaption | None = None)
```

## `RichBlockBlockQuotation`

Type (tgforge.types). A block quotation, corresponding to the HTML tag <blockquote>.

```python
class RichBlockBlockQuotation
RichBlockBlockQuotation(
    *,
    blocks: list[RichBlockParagraph | RichBlockSectionHeading | RichBlockPreformatted | RichBlockFooter | RichBlockDivider | RichBlockMathematicalExpression | RichBlockAnchor | RichBlockList | RichBlockBlockQuotation | RichBlockExpandableBlockQuotation | RichBlockPullQuotation | RichBlockCollage | RichBlockSlideshow | RichBlockTable | RichBlockDetails | RichBlockMap | RichBlockButtons | RichBlockAnimation | RichBlockAudio | RichBlockDocument | RichBlockPhoto | RichBlockVideo | RichBlockVoiceNote | RichBlockThinking],
    credit: RichText | None = None,
)
```

## `RichBlockButtons`

Type (tgforge.types). A block containing a list of buttons that are shown in one row, corresponding to the custom HTML tag <tg-button-row>.

```python
class RichBlockButtons
RichBlockButtons(*, buttons: list[RichMessageButton], align: Literal['left', 'center', 'right'] | str | None = None)
```

## `RichBlockCaption`

Type (tgforge.types). Caption of a rich formatted block.

```python
class RichBlockCaption
RichBlockCaption(*, text: RichText, credit: RichText | None = None)
```

## `RichBlockCollage`

Type (tgforge.types). A collage, corresponding to the custom HTML tag <tg-collage>.

```python
class RichBlockCollage
RichBlockCollage(
    *,
    blocks: list[RichBlockParagraph | RichBlockSectionHeading | RichBlockPreformatted | RichBlockFooter | RichBlockDivider | RichBlockMathematicalExpression | RichBlockAnchor | RichBlockList | RichBlockBlockQuotation | RichBlockExpandableBlockQuotation | RichBlockPullQuotation | RichBlockCollage | RichBlockSlideshow | RichBlockTable | RichBlockDetails | RichBlockMap | RichBlockButtons | RichBlockAnimation | RichBlockAudio | RichBlockDocument | RichBlockPhoto | RichBlockVideo | RichBlockVoiceNote | RichBlockThinking],
    caption: RichBlockCaption | None = None,
)
```

## `RichBlockDetails`

Type (tgforge.types). An expandable block for details disclosure, corresponding to the HTML tag <details>.

```python
class RichBlockDetails
RichBlockDetails(
    *,
    summary: RichText,
    blocks: list[RichBlockParagraph | RichBlockSectionHeading | RichBlockPreformatted | RichBlockFooter | RichBlockDivider | RichBlockMathematicalExpression | RichBlockAnchor | RichBlockList | RichBlockBlockQuotation | RichBlockExpandableBlockQuotation | RichBlockPullQuotation | RichBlockCollage | RichBlockSlideshow | RichBlockTable | RichBlockDetails | RichBlockMap | RichBlockButtons | RichBlockAnimation | RichBlockAudio | RichBlockDocument | RichBlockPhoto | RichBlockVideo | RichBlockVoiceNote | RichBlockThinking],
    is_open: Literal[True] | None = None,
)
```

## `RichBlockDivider`

Type (tgforge.types). A divider, corresponding to the HTML tag <hr/>.

```python
class RichBlockDivider
RichBlockDivider()
```

## `RichBlockDocument`

Type (tgforge.types). A block with a general file, corresponding to the custom HTML tag <tg-document>.

```python
class RichBlockDocument
RichBlockDocument(*, document: Document, caption: RichBlockCaption | None = None)
```

## `RichBlockExpandableBlockQuotation`

Type (tgforge.types). A block quotation, corresponding to the HTML tag <blockquote> with the custom attribute "expandable".

```python
class RichBlockExpandableBlockQuotation
RichBlockExpandableBlockQuotation(
    *,
    blocks: list[RichBlockParagraph | RichBlockSectionHeading | RichBlockPreformatted | RichBlockFooter | RichBlockDivider | RichBlockMathematicalExpression | RichBlockAnchor | RichBlockList | RichBlockBlockQuotation | RichBlockExpandableBlockQuotation | RichBlockPullQuotation | RichBlockCollage | RichBlockSlideshow | RichBlockTable | RichBlockDetails | RichBlockMap | RichBlockButtons | RichBlockAnimation | RichBlockAudio | RichBlockDocument | RichBlockPhoto | RichBlockVideo | RichBlockVoiceNote | RichBlockThinking],
    credit: RichText | None = None,
)
```

## `RichBlockFooter`

Type (tgforge.types). A footer, corresponding to the HTML tag <footer>.

```python
class RichBlockFooter
RichBlockFooter(*, text: RichText)
```

## `RichBlockList`

Type (tgforge.types). A list of blocks, corresponding to the HTML tag <ul> or <ol> with multiple nested tags <li>.

```python
class RichBlockList
RichBlockList(*, items: list[RichBlockListItem])
```

## `RichBlockListItem`

Type (tgforge.types). An item of a list.

```python
class RichBlockListItem
RichBlockListItem(
    *,
    label: str,
    blocks: list[RichBlockParagraph | RichBlockSectionHeading | RichBlockPreformatted | RichBlockFooter | RichBlockDivider | RichBlockMathematicalExpression | RichBlockAnchor | RichBlockList | RichBlockBlockQuotation | RichBlockExpandableBlockQuotation | RichBlockPullQuotation | RichBlockCollage | RichBlockSlideshow | RichBlockTable | RichBlockDetails | RichBlockMap | RichBlockButtons | RichBlockAnimation | RichBlockAudio | RichBlockDocument | RichBlockPhoto | RichBlockVideo | RichBlockVoiceNote | RichBlockThinking],
    has_checkbox: Literal[True] | None = None,
    is_checked: Literal[True] | None = None,
    value: int | None = None,
    type: Literal['a', 'A', 'i', 'I', '1'] | str | None = None,
)
```

## `RichBlockMap`

Type (tgforge.types). A block with a map, corresponding to the custom HTML tag <tg-map>.

```python
class RichBlockMap
RichBlockMap(*, location: Location, zoom: int, width: int, height: int, caption: RichBlockCaption | None = None)
```

## `RichBlockMathematicalExpression`

Type (tgforge.types). A block with a mathematical expression in LaTeX format, corresponding to the custom HTML tag <tg-math-block>.

```python
class RichBlockMathematicalExpression
RichBlockMathematicalExpression(*, expression: str)
```

## `RichBlockParagraph`

Type (tgforge.types). A text paragraph, corresponding to the HTML tag <p>.

```python
class RichBlockParagraph
RichBlockParagraph(*, text: RichText)
```

## `RichBlockPhoto`

Type (tgforge.types). A block with a photo, corresponding to the HTML tag <img>.

```python
class RichBlockPhoto
RichBlockPhoto(
    *,
    photo: list[PhotoSize],
    has_spoiler: Literal[True] | None = None,
    caption: RichBlockCaption | None = None,
)
```

## `RichBlockPreformatted`

Type (tgforge.types). A preformatted text block, corresponding to the nested HTML tags <pre> and <code>.

```python
class RichBlockPreformatted
RichBlockPreformatted(*, text: RichText, language: str | None = None)
```

## `RichBlockPullQuotation`

Type (tgforge.types). A quotation with centered text, loosely corresponding to the HTML tag <aside>.

```python
class RichBlockPullQuotation
RichBlockPullQuotation(*, text: RichText, credit: RichText | None = None)
```

## `RichBlockSectionHeading`

Type (tgforge.types). A section heading, corresponding to the HTML tags <h1>, <h2>, <h3>, <h4>, <h5>, or <h6>.

```python
class RichBlockSectionHeading
RichBlockSectionHeading(*, text: RichText, size: int)
```

## `RichBlockSlideshow`

Type (tgforge.types). A slideshow, corresponding to the custom HTML tag <tg-slideshow>.

```python
class RichBlockSlideshow
RichBlockSlideshow(
    *,
    blocks: list[RichBlockParagraph | RichBlockSectionHeading | RichBlockPreformatted | RichBlockFooter | RichBlockDivider | RichBlockMathematicalExpression | RichBlockAnchor | RichBlockList | RichBlockBlockQuotation | RichBlockExpandableBlockQuotation | RichBlockPullQuotation | RichBlockCollage | RichBlockSlideshow | RichBlockTable | RichBlockDetails | RichBlockMap | RichBlockButtons | RichBlockAnimation | RichBlockAudio | RichBlockDocument | RichBlockPhoto | RichBlockVideo | RichBlockVoiceNote | RichBlockThinking],
    caption: RichBlockCaption | None = None,
)
```

## `RichBlockTable`

Type (tgforge.types). A table, corresponding to the HTML tag <table>.

```python
class RichBlockTable
RichBlockTable(
    *,
    cells: list[list[RichBlockTableCell]],
    is_bordered: Literal[True] | None = None,
    is_striped: Literal[True] | None = None,
    is_compact: Literal[True] | None = None,
    caption: RichText | None = None,
)
```

## `RichBlockTableCell`

Type (tgforge.types). Cell in a table.

```python
class RichBlockTableCell
RichBlockTableCell(
    *,
    text: RichText | None = None,
    is_header: Literal[True] | None = None,
    colspan: int | None = None,
    rowspan: int | None = None,
    align: Literal['left', 'center', 'right'] | str,
    valign: Literal['top', 'middle', 'bottom'] | str,
)
```

## `RichBlockThinking`

Type (tgforge.types). A block with a “Thinking…” placeholder, corresponding to the custom HTML tag <tg-thinking>.

```python
class RichBlockThinking
RichBlockThinking(*, text: RichText)
```

## `RichBlockVideo`

Type (tgforge.types). A block with a video, corresponding to the HTML tag <video>.

```python
class RichBlockVideo
RichBlockVideo(*, video: Video, has_spoiler: Literal[True] | None = None, caption: RichBlockCaption | None = None)
```

## `RichBlockVoiceNote`

Type (tgforge.types). A block with a voice note, corresponding to the HTML tag <audio>.

```python
class RichBlockVoiceNote
RichBlockVoiceNote(*, voice_note: Voice, caption: RichBlockCaption | None = None)
```

## `RichMessage`

Type (tgforge.types). Rich formatted message.

```python
class RichMessage
RichMessage(
    *,
    blocks: list[RichBlockParagraph | RichBlockSectionHeading | RichBlockPreformatted | RichBlockFooter | RichBlockDivider | RichBlockMathematicalExpression | RichBlockAnchor | RichBlockList | RichBlockBlockQuotation | RichBlockExpandableBlockQuotation | RichBlockPullQuotation | RichBlockCollage | RichBlockSlideshow | RichBlockTable | RichBlockDetails | RichBlockMap | RichBlockButtons | RichBlockAnimation | RichBlockAudio | RichBlockDocument | RichBlockPhoto | RichBlockVideo | RichBlockVoiceNote | RichBlockThinking],
    is_rtl: bool | None = None,
)
```

## `RichMessageButton`

Type (tgforge.types). This object represents a button in a RichMessage.

```python
class RichMessageButton
RichMessageButton(
    *,
    text: RichText,
    style: Literal['danger', 'success', 'primary', 'link'] | str | None = None,
    url: str | None = None,
    callback_data: str | None = None,
    web_app: WebAppInfo | None = None,
    login_url: LoginUrl | None = None,
    switch_inline_query: str | None = None,
    switch_inline_query_current_chat: str | None = None,
    switch_inline_query_chosen_chat: SwitchInlineQueryChosenChat | None = None,
    copy_text: CopyTextButton | None = None,
    disabled: DisabledButton | None = None,
)
```

## `RichText`

Type (tgforge.types). This object represents a rich formatted text.

```python
class RichText
RichText()
```

## `RichTextAnchor`

Type (tgforge.types). An anchor.

```python
class RichTextAnchor
RichTextAnchor(*, name: str)
```

## `RichTextAnchorLink`

Type (tgforge.types). A link to an anchor.

```python
class RichTextAnchorLink
RichTextAnchorLink(*, text: RichText, anchor_name: str)
```

## `RichTextBankCardNumber`

Type (tgforge.types). A text with a bank card number.

```python
class RichTextBankCardNumber
RichTextBankCardNumber(*, text: RichText, bank_card_number: str)
```

## `RichTextBold`

Type (tgforge.types). A bold text.

```python
class RichTextBold
RichTextBold(*, text: RichText)
```

## `RichTextBotCommand`

Type (tgforge.types). A bot command.

```python
class RichTextBotCommand
RichTextBotCommand(*, text: RichText, bot_command: str)
```

## `RichTextButton`

Type (tgforge.types). A button.

```python
class RichTextButton
RichTextButton(*, button: RichMessageButton)
```

## `RichTextCashtag`

Type (tgforge.types). A cashtag.

```python
class RichTextCashtag
RichTextCashtag(*, text: RichText, cashtag: str)
```

## `RichTextCode`

Type (tgforge.types). A monowidth text.

```python
class RichTextCode
RichTextCode(*, text: RichText)
```

## `RichTextCustomEmoji`

Type (tgforge.types). A custom emoji.

```python
class RichTextCustomEmoji
RichTextCustomEmoji(*, custom_emoji_id: str, alternative_text: str)
```

## `RichTextDateTime`

Type (tgforge.types). Formatted date and time.

```python
class RichTextDateTime
RichTextDateTime(*, text: RichText, unix_time: int, date_time_format: str)
```

## `RichTextEmailAddress`

Type (tgforge.types). A text with an email address.

```python
class RichTextEmailAddress
RichTextEmailAddress(*, text: RichText, email_address: str)
```

## `RichTextHashtag`

Type (tgforge.types). A hashtag.

```python
class RichTextHashtag
RichTextHashtag(*, text: RichText, hashtag: str)
```

## `RichTextItalic`

Type (tgforge.types). An italicized text.

```python
class RichTextItalic
RichTextItalic(*, text: RichText)
```

## `RichTextMarked`

Type (tgforge.types). A marked text.

```python
class RichTextMarked
RichTextMarked(*, text: RichText)
```

## `RichTextMathematicalExpression`

Type (tgforge.types). A mathematical expression.

```python
class RichTextMathematicalExpression
RichTextMathematicalExpression(*, expression: str)
```

## `RichTextMention`

Type (tgforge.types). A mention by a username.

```python
class RichTextMention
RichTextMention(*, text: RichText, username: str)
```

## `RichTextPhoneNumber`

Type (tgforge.types). A text with a phone number.

```python
class RichTextPhoneNumber
RichTextPhoneNumber(*, text: RichText, phone_number: str)
```

## `RichTextReference`

Type (tgforge.types). A reference.

```python
class RichTextReference
RichTextReference(*, text: RichText, name: str)
```

## `RichTextReferenceLink`

Type (tgforge.types). A link to a reference.

```python
class RichTextReferenceLink
RichTextReferenceLink(*, text: RichText, reference_name: str)
```

## `RichTextSpoiler`

Type (tgforge.types). A text covered by a spoiler.

```python
class RichTextSpoiler
RichTextSpoiler(*, text: RichText)
```

## `RichTextStrikethrough`

Type (tgforge.types). A strikethrough text.

```python
class RichTextStrikethrough
RichTextStrikethrough(*, text: RichText)
```

## `RichTextSubscript`

Type (tgforge.types). A subscript text.

```python
class RichTextSubscript
RichTextSubscript(*, text: RichText)
```

## `RichTextSuperscript`

Type (tgforge.types). A superscript text.

```python
class RichTextSuperscript
RichTextSuperscript(*, text: RichText)
```

## `RichTextTextMention`

Type (tgforge.types). A mention of a Telegram user by their identifier.

```python
class RichTextTextMention
RichTextTextMention(*, text: RichText, user: User)
```

## `RichTextTonAddress`

Type (tgforge.types). An address in the TON blockchain.

```python
class RichTextTonAddress
RichTextTonAddress(*, text: RichText, address: str)
```

## `RichTextUnderline`

Type (tgforge.types). An underlined text.

```python
class RichTextUnderline
RichTextUnderline(*, text: RichText)
```

## `RichTextUrl`

Type (tgforge.types). A text with a link.

```python
class RichTextUrl
RichTextUrl(*, text: RichText, url: str)
```

## `SharedUser`

Type (tgforge.types). This object contains information about a user that was shared with the bot using a KeyboardButtonRequestUsers button.

```python
class SharedUser
SharedUser(
    *,
    user_id: int,
    first_name: str | None = None,
    last_name: str | None = None,
    username: str | None = None,
    photo: list[PhotoSize] | None = None,
)
```

## `SharedWidgetQuery`

Type (tgforge.types). This object represents an incoming query from a forwarded message with a shared widget created by the bot.

```python
class SharedWidgetQuery
SharedWidgetQuery(
    *,
    id: str,
    from_user: User,
    type: WidgetQueryTypeData | WidgetQueryTypeSignData | WidgetQueryTypeSentTransaction,
    data: str,
    widget_id: str,
)
```

## `ShippingAddress`

Type (tgforge.types). This object represents a shipping address.

```python
class ShippingAddress
ShippingAddress(*, country_code: str, state: str, city: str, street_line1: str, street_line2: str, post_code: str)
```

## `ShippingQuery`

Type (tgforge.types). This object contains information about an incoming shipping query.

```python
class ShippingQuery
ShippingQuery(*, id: str, from_user: User, invoice_payload: str, shipping_address: ShippingAddress)
```

## `StarTransaction`

Type (tgforge.types). Describes a Telegram Star transaction.

```python
class StarTransaction
StarTransaction(
    *,
    id: str,
    amount: int,
    nanostar_amount: int | None = None,
    date: int,
    source: TransactionPartnerUser | TransactionPartnerChat | TransactionPartnerAffiliateProgram | TransactionPartnerFragment | TransactionPartnerTelegramAds | TransactionPartnerTelegramApi | TransactionPartnerOther | None = None,
    receiver: TransactionPartnerUser | TransactionPartnerChat | TransactionPartnerAffiliateProgram | TransactionPartnerFragment | TransactionPartnerTelegramAds | TransactionPartnerTelegramApi | TransactionPartnerOther | None = None,
)
```

## `StoryAreaType`

Type (tgforge.types). Describes the type of a clickable area on a story.

```python
StoryAreaType = (
    StoryAreaTypeLocation
    | StoryAreaTypeSuggestedReaction
    | StoryAreaTypeLink
    | StoryAreaTypeWeather
    | StoryAreaTypeUniqueGift
)
```

## `StoryAreaTypeLink`

Type (tgforge.types). Describes a story area pointing to an HTTP or tg:// link.

```python
class StoryAreaTypeLink
StoryAreaTypeLink(*, url: str)
```

## `StoryAreaTypeLocation`

Type (tgforge.types). Describes a story area pointing to a location.

```python
class StoryAreaTypeLocation
StoryAreaTypeLocation(*, latitude: float, longitude: float, address: LocationAddress | None = None)
```

## `StoryAreaTypeSuggestedReaction`

Type (tgforge.types). Describes a story area pointing to a suggested reaction.

```python
class StoryAreaTypeSuggestedReaction
StoryAreaTypeSuggestedReaction(
    *,
    reaction_type: ReactionTypeEmoji | ReactionTypeCustomEmoji | ReactionTypePaid,
    is_dark: bool | None = None,
    is_flipped: bool | None = None,
)
```

## `StoryAreaTypeUniqueGift`

Type (tgforge.types). Describes a story area pointing to a unique gift.

```python
class StoryAreaTypeUniqueGift
StoryAreaTypeUniqueGift(*, name: str)
```

## `StoryAreaTypeWeather`

Type (tgforge.types). Describes a story area containing weather information.

```python
class StoryAreaTypeWeather
StoryAreaTypeWeather(*, temperature: float, emoji: str, background_color: int)
```

## `SuccessfulPayment`

Type (tgforge.types). This object contains basic information about a successful payment.

```python
class SuccessfulPayment
SuccessfulPayment(
    *,
    currency: str,
    total_amount: int,
    invoice_payload: str,
    subscription_expiration_date: int | None = None,
    is_recurring: Literal[True] | None = None,
    is_first_recurring: Literal[True] | None = None,
    shipping_option_id: str | None = None,
    order_info: OrderInfo | None = None,
    telegram_payment_charge_id: str,
    provider_payment_charge_id: str,
)
```

## `SuggestedPostApprovalFailed`

Type (tgforge.types). Describes a service message about the failed approval of a suggested post.

```python
class SuggestedPostApprovalFailed
SuggestedPostApprovalFailed(*, suggested_post_message: Message | None = None, price: SuggestedPostPrice)
```

## `SuggestedPostApproved`

Type (tgforge.types). Describes a service message about the approval of a suggested post.

```python
class SuggestedPostApproved
SuggestedPostApproved(
    *,
    suggested_post_message: Message | None = None,
    price: SuggestedPostPrice | None = None,
    send_date: int,
)
```

## `SuggestedPostDeclined`

Type (tgforge.types). Describes a service message about the rejection of a suggested post.

```python
class SuggestedPostDeclined
SuggestedPostDeclined(*, suggested_post_message: Message | None = None, comment: str | None = None)
```

## `SuggestedPostInfo`

Type (tgforge.types). Contains information about a suggested post.

```python
class SuggestedPostInfo
SuggestedPostInfo(
    *,
    state: Literal['pending', 'approved', 'declined'] | str,
    price: SuggestedPostPrice | None = None,
    send_date: int | None = None,
)
```

## `SuggestedPostPaid`

Type (tgforge.types). Describes a service message about a successful payment for a suggested post.

```python
class SuggestedPostPaid
SuggestedPostPaid(
    *,
    suggested_post_message: Message | None = None,
    currency: Literal['XTR', 'TON'] | str,
    amount: int | None = None,
    star_amount: StarAmount | None = None,
)
```

## `SuggestedPostPrice`

Type (tgforge.types). Describes the price of a suggested post.

```python
class SuggestedPostPrice
SuggestedPostPrice(*, currency: Literal['XTR', 'TON'] | str, amount: int)
```

## `SuggestedPostRefunded`

Type (tgforge.types). Describes a service message about a payment refund for a suggested post.

```python
class SuggestedPostRefunded
SuggestedPostRefunded(
    *,
    suggested_post_message: Message | None = None,
    reason: Literal['post_deleted', 'payment_refunded'] | str,
)
```

## `SwitchInlineQueryChosenChat`

Type (tgforge.types). This object represents an inline button that switches the current user to inline mode in a chosen chat, with an optional default inline query.

```python
class SwitchInlineQueryChosenChat
SwitchInlineQueryChosenChat(
    *,
    query: str | None = None,
    allow_user_chats: bool | None = None,
    allow_bot_chats: bool | None = None,
    allow_group_chats: bool | None = None,
    allow_channel_chats: bool | None = None,
)
```

## `TextQuote`

Type (tgforge.types). This object contains information about the quoted part of a message that is replied to by the given message.

```python
class TextQuote
TextQuote(
    *,
    text: str,
    entities: list[MessageEntity] | None = None,
    rich_texts: list[RichText] | None = None,
    position: int,
    is_manual: Literal[True] | None = None,
)
```

## `TonNft`

Type (tgforge.types). This object represents an NFT in the TON blockchain.

```python
class TonNft
TonNft(
    *,
    address: str,
    collection_address: str | None = None,
    index: str,
    name: str,
    description: str,
    attributes: list[TonNftAttribute] | None = None,
    gift: UniqueGift | None = None,
)
```

## `TonNftAttribute`

Type (tgforge.types). This object represents an attribute of an NFT in the TON blockchain.

```python
class TonNftAttribute
TonNftAttribute(*, trait_type: str, value: str)
```

## `TonWalletCard`

Type (tgforge.types). This object describes a TON wallet card, which is shown on the profile page of a user to everyone.

```python
class TonWalletCard
TonWalletCard(
    *,
    address: str,
    amount: str,
    stickers: list[TonWalletCardSticker],
    background_nft_address: str | None = None,
)
```

## `TonWalletCardSticker`

Type (tgforge.types). This object describes a sticker on a TON wallet card.

```python
class TonWalletCardSticker
TonWalletCardSticker(*, position: AreaPosition, nft: TonNft)
```

## `TonWalletTransfer`

Type (tgforge.types). Describes a service message about a transfer with a TON wallet.

```python
class TonWalletTransfer
TonWalletTransfer(*, transaction_id: str, peer_address: str, amount: str, comment: str | None = None)
```

## `TransactionPartner`

Type (tgforge.types). This object describes the source of a transaction, or its recipient for outgoing transactions.

```python
TransactionPartner = (
    TransactionPartnerUser
    | TransactionPartnerChat
    | TransactionPartnerAffiliateProgram
    | TransactionPartnerFragment
    | TransactionPartnerTelegramAds
    | TransactionPartnerTelegramApi
    | TransactionPartnerOther
)
```

## `TransactionPartnerAffiliateProgram`

Type (tgforge.types). Describes the affiliate program that issued the affiliate commission received via this transaction.

```python
class TransactionPartnerAffiliateProgram
TransactionPartnerAffiliateProgram(*, sponsor_user: User | None = None, commission_per_mille: int)
```

## `TransactionPartnerChat`

Type (tgforge.types). Describes a transaction with a chat.

```python
class TransactionPartnerChat
TransactionPartnerChat(*, chat: Chat, gift: Gift | None = None)
```

## `TransactionPartnerFragment`

Type (tgforge.types). Describes a withdrawal transaction with Fragment.

```python
class TransactionPartnerFragment
TransactionPartnerFragment(
    *,
    withdrawal_state: RevenueWithdrawalStatePending | RevenueWithdrawalStateSucceeded | RevenueWithdrawalStateFailed | None = None,
)
```

## `TransactionPartnerOther`

Type (tgforge.types). Describes a transaction with an unknown source or recipient.

```python
class TransactionPartnerOther
TransactionPartnerOther()
```

## `TransactionPartnerTelegramAds`

Type (tgforge.types). Describes a withdrawal transaction to the Telegram Ads platform.

```python
class TransactionPartnerTelegramAds
TransactionPartnerTelegramAds()
```

## `TransactionPartnerTelegramApi`

Type (tgforge.types). Describes a transaction with payment for paid broadcasting.

```python
class TransactionPartnerTelegramApi
TransactionPartnerTelegramApi(*, request_count: int)
```

## `TransactionPartnerUser`

Type (tgforge.types). Describes a transaction with a user.

```python
class TransactionPartnerUser
TransactionPartnerUser(
    *,
    transaction_type: Literal['invoice_payment', 'paid_media_payment', 'gift_purchase', 'premium_purchase', 'business_account_transfer'] | str,
    user: User,
    affiliate: AffiliateInfo | None = None,
    invoice_payload: str | None = None,
    subscription_period: int | None = None,
    paid_media: list[PaidMediaLivePhoto | PaidMediaPhoto | PaidMediaPreview | PaidMediaVideo] | None = None,
    paid_media_payload: str | None = None,
    gift: Gift | None = None,
    premium_subscription_duration: int | None = None,
)
```

## `UniqueGiftBackdrop`

Type (tgforge.types). This object describes the backdrop of a unique gift.

```python
class UniqueGiftBackdrop
UniqueGiftBackdrop(*, name: str, colors: UniqueGiftBackdropColors, rarity_per_mille: int)
```

## `UniqueGiftBackdropColors`

Type (tgforge.types). This object describes the colors of the backdrop of a unique gift.

```python
class UniqueGiftBackdropColors
UniqueGiftBackdropColors(*, center_color: int, edge_color: int, symbol_color: int, text_color: int)
```

## `UniqueGiftColors`

Type (tgforge.types). This object contains information about the color scheme for a user's name, message replies and link previews based on a unique gift.

```python
class UniqueGiftColors
UniqueGiftColors(
    *,
    model_custom_emoji_id: str,
    symbol_custom_emoji_id: str,
    light_theme_main_color: int,
    light_theme_other_colors: list[int],
    dark_theme_main_color: int,
    dark_theme_other_colors: list[int],
)
```

## `UniqueGiftInfo`

Type (tgforge.types). Describes a service message about a unique gift that was sent or received.

```python
class UniqueGiftInfo
UniqueGiftInfo(
    *,
    gift: UniqueGift,
    origin: Literal['upgrade', 'transfer', 'resale', 'gifted_upgrade', 'offer'] | str,
    text: str | None = None,
    entities: list[MessageEntity] | None = None,
    is_private: Literal[True] | None = None,
    last_resale_currency: Literal['XTR', 'TON'] | str | None = None,
    last_resale_amount: int | None = None,
    owned_gift_id: str | None = None,
    transfer_star_count: int | None = None,
    next_transfer_date: int | None = None,
)
```

## `UniqueGiftModel`

Type (tgforge.types). This object describes the model of a unique gift.

```python
class UniqueGiftModel
UniqueGiftModel(
    *,
    name: str,
    sticker: Sticker,
    rarity_per_mille: int,
    rarity: Literal['uncommon', 'rare', 'epic', 'legendary'] | str | None = None,
)
```

## `UniqueGiftSymbol`

Type (tgforge.types). This object describes the symbol shown on the pattern of a unique gift.

```python
class UniqueGiftSymbol
UniqueGiftSymbol(*, name: str, sticker: Sticker, rarity_per_mille: int)
```

## `User`

Type (tgforge.types). This object represents a Telegram user or bot.

```python
class User
User(
    *,
    id: int,
    is_bot: bool,
    first_name: str,
    last_name: str | None = None,
    username: str | None = None,
    language_code: str | None = None,
    is_premium: Literal[True] | None = None,
    added_to_attachment_menu: Literal[True] | None = None,
)
```

## `UserRating`

Type (tgforge.types). This object describes the rating of a user based on their Telegram Star spending.

```python
class UserRating
UserRating(*, level: int, rating: int, current_level_rating: int, next_level_rating: int | None = None)
```

## `UsersShared`

Type (tgforge.types). This object contains information about the users whose identifiers were shared with the bot using a KeyboardButtonRequestUsers button.

```python
class UsersShared
UsersShared(*, request_id: int, users: list[SharedUser])
```

## `Venue`

Type (tgforge.types). This object represents a venue.

```python
class Venue
Venue(
    *,
    location: Location,
    title: str,
    address: str,
    foursquare_id: str | None = None,
    foursquare_type: str | None = None,
    google_place_id: str | None = None,
    google_place_type: str | None = None,
)
```

## `Video`

Type (tgforge.types). This object represents a video file.

```python
class Video
Video(
    *,
    file_id: str,
    file_unique_id: str,
    width: int,
    height: int,
    duration: int,
    thumbnail: PhotoSize | None = None,
    cover: list[PhotoSize] | None = None,
    start_timestamp: int | None = None,
    qualities: list[VideoQuality] | None = None,
    file_name: str | None = None,
    mime_type: str | None = None,
    file_size: int | None = None,
)
```

## `VideoChatEnded`

Type (tgforge.types). This object represents a service message about a video chat ended in the chat.

```python
class VideoChatEnded
VideoChatEnded(*, duration: int)
```

## `VideoChatParticipantsInvited`

Type (tgforge.types). This object represents a service message about new members invited to a video chat.

```python
class VideoChatParticipantsInvited
VideoChatParticipantsInvited(*, users: list[User])
```

## `VideoChatScheduled`

Type (tgforge.types). This object represents a service message about a video chat scheduled in the chat.

```python
class VideoChatScheduled
VideoChatScheduled(*, start_date: int)
```

## `VideoChatStarted`

Type (tgforge.types). This object represents a service message about a video chat started in the chat.

```python
class VideoChatStarted
VideoChatStarted()
```

## `VideoNote`

Type (tgforge.types). This object represents a video message.

```python
class VideoNote
VideoNote(
    *,
    file_id: str,
    file_unique_id: str,
    length: int,
    duration: int,
    thumbnail: PhotoSize | None = None,
    file_size: int | None = None,
)
```

## `VideoQuality`

Type (tgforge.types). This object represents a video file of a specific quality.

```python
class VideoQuality
VideoQuality(*, file_id: str, file_unique_id: str, width: int, height: int, codec: str, file_size: int | None = None)
```

## `Voice`

Type (tgforge.types). This object represents a voice note.

```python
class Voice
Voice(*, file_id: str, file_unique_id: str, duration: int, mime_type: str | None = None, file_size: int | None = None)
```

## `WebAppData`

Type (tgforge.types). Describes data sent from a Web App to the bot.

```python
class WebAppData
WebAppData(*, data: str, button_text: str)
```

## `WebAppInfo`

Type (tgforge.types). Describes a Web App.

```python
class WebAppInfo
WebAppInfo(*, url: str)
```

## `Widget`

Type (tgforge.types). This object describes an HTML widget.

```python
class Widget
Widget(
    *,
    id: str | None = None,
    width: int | None = None,
    height: int | None = None,
    html: str,
    public_data: str | None = None,
    chat_data: str | None = None,
)
```

## `WidgetQuery`

Type (tgforge.types). This object represents an incoming query from a widget in a message sent by the bot or via the bot.

```python
class WidgetQuery
WidgetQuery(
    *,
    id: str,
    from_user: User,
    chat: Chat | None = None,
    message_id: int | None = None,
    inline_message_id: str | None = None,
    chat_instance: str,
    chat_type: Literal['sender', 'private', 'group', 'supergroup', 'channel'] | str | None = None,
    type: WidgetQueryTypeData | WidgetQueryTypeSignData | WidgetQueryTypeSentTransaction,
    data: str,
    widget_id: str | None = None,
)
```

## `WidgetQueryType`

Type (tgforge.types). This object describes the type of a query from a widget.

```python
WidgetQueryType = WidgetQueryTypeData | WidgetQueryTypeSignData | WidgetQueryTypeSentTransaction
```

## `WidgetQueryTypeData`

Type (tgforge.types). The query contains data for the bot.

```python
class WidgetQueryTypeData
WidgetQueryTypeData(*, wallet_card: TonWalletCard | None = None)
```

## `WidgetQueryTypeSentTransaction`

Type (tgforge.types). The query notifies the bot about a transaction sent from a TON wallet of the user who sent the query.

```python
class WidgetQueryTypeSentTransaction
WidgetQueryTypeSentTransaction(*, wallet: WidgetQueryWallet, msg_hash: str)
```

## `WidgetQueryTypeSignData`

Type (tgforge.types). The query contains data signed by a TON wallet of the user who sent the query.

```python
class WidgetQueryTypeSignData
WidgetQueryTypeSignData(*, wallet: WidgetQueryWallet, sign_data: str)
```

## `WidgetQueryWallet`

Type (tgforge.types). This object describes a TON wallet of the user, which is used in a query from a widget.

```python
class WidgetQueryWallet
WidgetQueryWallet(*, address: str, amount: str, public_key: str | None = None, state_init: str | None = None)
```

## `WriteAccessAllowed`

Type (tgforge.types). This object represents a service message about a user allowing a bot to write messages after adding it to the attachment menu, launching a Web App from a link, or accepting an explicit request from a Web App sent by the method requestWriteAccess, or about a user being invited to the private chat with the bot by the owner of the bot.

```python
class WriteAccessAllowed
WriteAccessAllowed(
    *,
    from_request: bool | None = None,
    web_app_name: str | None = None,
    from_attachment_menu: bool | None = None,
    inviter: User | None = None,
)
```
