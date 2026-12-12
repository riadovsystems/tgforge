# Types: other

The types that no method takes or returns itself (parts of other types) and any other public type, by name, as their constructors: the fields with their types (`from` is `from_user`). Import them from `tgforge.types`.

## `AffiliateInfo`

Type (tgforge.types). Contains information about the affiliate that received a commission via this transaction.

```python
class AffiliateInfo
AffiliateInfo(
    *,
    affiliate_user: User | None = None,
    affiliate_chat: Chat | None = None,
    commission_per_mille: int,
    amount: int,
    nanostar_amount: int | None = None,
)
```

## `Animation`

Type (tgforge.types). This object represents an animation file (GIF or H.264/MPEG-4 AVC video without sound).

```python
class Animation
Animation(
    *,
    file_id: str,
    file_unique_id: str,
    width: int,
    height: int,
    duration: int,
    thumbnail: PhotoSize | None = None,
    file_name: str | None = None,
    mime_type: str | None = None,
    file_size: int | None = None,
)
```

## `AreaPosition`

Type (tgforge.types). Describes the position of a rectangle area on a story media or a TON wallet card.

```python
class AreaPosition
AreaPosition(
    *,
    x_percentage: float,
    y_percentage: float,
    width_percentage: float,
    height_percentage: float,
    rotation_angle: float,
    corner_radius_percentage: float,
)
```

## `Audio`

Type (tgforge.types). This object represents an audio file to be treated as music by the Telegram clients.

```python
class Audio
Audio(
    *,
    file_id: str,
    file_unique_id: str,
    duration: int,
    performer: str | None = None,
    title: str | None = None,
    file_name: str | None = None,
    mime_type: str | None = None,
    file_size: int | None = None,
    thumbnail: PhotoSize | None = None,
)
```

## `BackgroundFill`

Type (tgforge.types). This object describes the way a background is filled based on the selected colors.

```python
BackgroundFill = BackgroundFillSolid | BackgroundFillGradient | BackgroundFillFreeformGradient
```

## `BackgroundFillFreeformGradient`

Type (tgforge.types). The background is a freeform gradient that rotates after every message in the chat.

```python
class BackgroundFillFreeformGradient
BackgroundFillFreeformGradient(*, colors: list[int])
```

## `BackgroundFillGradient`

Type (tgforge.types). The background is a gradient fill.

```python
class BackgroundFillGradient
BackgroundFillGradient(*, top_color: int, bottom_color: int, rotation_angle: int)
```

## `BackgroundFillSolid`

Type (tgforge.types). The background is filled using the selected color.

```python
class BackgroundFillSolid
BackgroundFillSolid(*, color: int)
```

## `BackgroundType`

Type (tgforge.types). This object describes the type of a background.

```python
BackgroundType = BackgroundTypeFill | BackgroundTypeWallpaper | BackgroundTypePattern | BackgroundTypeChatTheme
```

## `BackgroundTypeChatTheme`

Type (tgforge.types). The background is taken directly from a built-in chat theme.

```python
class BackgroundTypeChatTheme
BackgroundTypeChatTheme(*, theme_name: str)
```

## `BackgroundTypeFill`

Type (tgforge.types). The background is automatically filled based on the selected colors.

```python
class BackgroundTypeFill
BackgroundTypeFill(
    *,
    fill: BackgroundFillSolid | BackgroundFillGradient | BackgroundFillFreeformGradient,
    dark_theme_dimming: int,
)
```

## `BackgroundTypePattern`

Type (tgforge.types). The background is a .PNG or .TGV (gzipped subset of SVG with MIME type “application/x-tgwallpattern”) pattern to be combined with the background fill chosen by the user.

```python
class BackgroundTypePattern
BackgroundTypePattern(
    *,
    document: Document,
    fill: BackgroundFillSolid | BackgroundFillGradient | BackgroundFillFreeformGradient,
    intensity: int,
    is_inverted: Literal[True] | None = None,
    is_moving: Literal[True] | None = None,
)
```

## `BackgroundTypeWallpaper`

Type (tgforge.types). The background is a wallpaper in the JPEG format.

```python
class BackgroundTypeWallpaper
BackgroundTypeWallpaper(
    *,
    document: Document,
    dark_theme_dimming: int,
    is_blurred: Literal[True] | None = None,
    is_moving: Literal[True] | None = None,
)
```

## `Birthdate`

Type (tgforge.types). Describes the birthdate of a user.

```python
class Birthdate
Birthdate(*, day: int, month: int, year: int | None = None)
```

## `BotSubscriptionUpdated`

Type (tgforge.types). This object contains information about changes to a user payment subscription toward the current bot.

```python
class BotSubscriptionUpdated
BotSubscriptionUpdated(*, user: User, invoice_payload: str, state: Literal['canceled', 'active', 'failed'] | str)
```

## `BusinessBotRights`

Type (tgforge.types). Represents the rights of a business bot.

```python
class BusinessBotRights
BusinessBotRights(
    *,
    can_reply: Literal[True] | None = None,
    can_read_messages: Literal[True] | None = None,
    can_delete_sent_messages: Literal[True] | None = None,
    can_delete_all_messages: Literal[True] | None = None,
    can_edit_name: Literal[True] | None = None,
    can_edit_bio: Literal[True] | None = None,
    can_edit_profile_photo: Literal[True] | None = None,
    can_edit_username: Literal[True] | None = None,
    can_change_gift_settings: Literal[True] | None = None,
    can_view_gifts_and_stars: Literal[True] | None = None,
    can_convert_gifts_to_stars: Literal[True] | None = None,
    can_transfer_and_upgrade_gifts: Literal[True] | None = None,
    can_transfer_stars: Literal[True] | None = None,
    can_manage_stories: Literal[True] | None = None,
)
```

## `BusinessIntro`

Type (tgforge.types). Contains information about the start page settings of a Telegram Business account.

```python
class BusinessIntro
BusinessIntro(*, title: str | None = None, message: str | None = None, sticker: Sticker | None = None)
```

## `BusinessLocation`

Type (tgforge.types). Contains information about the location of a Telegram Business account.

```python
class BusinessLocation
BusinessLocation(*, address: str, location: Location | None = None)
```

## `BusinessMessagesDeleted`

Type (tgforge.types). This object is received when messages are deleted from a connected business account.

```python
class BusinessMessagesDeleted
BusinessMessagesDeleted(*, business_connection_id: str, chat: Chat, message_ids: list[int])
```

## `BusinessOpeningHours`

Type (tgforge.types). Describes the opening hours of a business.

```python
class BusinessOpeningHours
BusinessOpeningHours(*, time_zone_name: str, opening_hours: list[BusinessOpeningHoursInterval])
```

## `BusinessOpeningHoursInterval`

Type (tgforge.types). Describes an interval of time during which a business is open.

```python
class BusinessOpeningHoursInterval
BusinessOpeningHoursInterval(*, opening_minute: int, closing_minute: int)
```

## `CallbackGame`

Type (tgforge.types). A placeholder, currently holds no information.

```python
class CallbackGame
CallbackGame()
```

## `CallbackQuery`

Type (tgforge.types). This object represents an incoming callback query from a callback button in an inline keyboard or in a rich message.

```python
class CallbackQuery
CallbackQuery(
    *,
    id: str,
    from_user: User,
    message: MaybeInaccessibleMessage | None = None,
    inline_message_id: str | None = None,
    chat_instance: str,
    data: str | None = None,
    game_short_name: str | None = None,
)
```

## `Chat`

Type (tgforge.types). This object represents a chat.

```python
class Chat
Chat(
    *,
    id: int,
    type: Literal['private', 'group', 'supergroup', 'channel'] | str,
    title: str | None = None,
    username: str | None = None,
    first_name: str | None = None,
    last_name: str | None = None,
    is_forum: Literal[True] | None = None,
    is_direct_messages: Literal[True] | None = None,
)
```

## `ChatBackground`

Type (tgforge.types). This object represents a chat background.

```python
class ChatBackground
ChatBackground(*, type: BackgroundTypeFill | BackgroundTypeWallpaper | BackgroundTypePattern | BackgroundTypeChatTheme)
```

## `ChatBoost`

Type (tgforge.types). This object contains information about a chat boost.

```python
class ChatBoost
ChatBoost(
    *,
    boost_id: str,
    add_date: int,
    expiration_date: int,
    source: ChatBoostSourcePremium | ChatBoostSourceGiftCode | ChatBoostSourceGiveaway,
)
```

## `ChatBoostAdded`

Type (tgforge.types). This object represents a service message about a user boosting a chat.

```python
class ChatBoostAdded
ChatBoostAdded(*, boost_count: int)
```

## `ChatBoostRemoved`

Type (tgforge.types). This object represents a boost removed from a chat.

```python
class ChatBoostRemoved
ChatBoostRemoved(
    *,
    chat: Chat,
    boost_id: str,
    remove_date: int,
    source: ChatBoostSourcePremium | ChatBoostSourceGiftCode | ChatBoostSourceGiveaway,
)
```

## `ChatBoostSource`

Type (tgforge.types). This object describes the source of a chat boost.

```python
ChatBoostSource = ChatBoostSourcePremium | ChatBoostSourceGiftCode | ChatBoostSourceGiveaway
```

## `ChatBoostSourceGiftCode`

Type (tgforge.types). The boost was obtained by the creation of Telegram Premium gift codes to boost a chat.

```python
class ChatBoostSourceGiftCode
ChatBoostSourceGiftCode(*, user: User)
```

## `ChatBoostSourceGiveaway`

Type (tgforge.types). The boost was obtained by the creation of a Telegram Premium or a Telegram Star giveaway.

```python
class ChatBoostSourceGiveaway
ChatBoostSourceGiveaway(
    *,
    giveaway_message_id: int,
    user: User | None = None,
    prize_star_count: int | None = None,
    is_unclaimed: Literal[True] | None = None,
)
```

## `ChatBoostSourcePremium`

Type (tgforge.types). The boost was obtained by subscribing to Telegram Premium or by gifting a Telegram Premium subscription to another user.

```python
class ChatBoostSourcePremium
ChatBoostSourcePremium(*, user: User)
```

## `ChatBoostUpdated`

Type (tgforge.types). This object represents a boost added to a chat or changed.

```python
class ChatBoostUpdated
ChatBoostUpdated(*, chat: Chat, boost: ChatBoost)
```

## `ChatJoinRequest`

Type (tgforge.types). Represents a join request sent to a chat.

```python
class ChatJoinRequest
ChatJoinRequest(
    *,
    chat: Chat,
    from_user: User,
    user_chat_id: int,
    date: int,
    bio: str | None = None,
    invite_link: ChatInviteLink | None = None,
    query_id: str | None = None,
)
```

## `ChatLocation`

Type (tgforge.types). Represents a location to which a chat is connected.

```python
class ChatLocation
ChatLocation(*, location: Location, address: str)
```

## `ChatMemberUpdated`

Type (tgforge.types). This object represents changes in the status of a chat member.

```python
class ChatMemberUpdated
ChatMemberUpdated(
    *,
    chat: Chat,
    from_user: User,
    date: int,
    old_chat_member: ChatMemberOwner | ChatMemberAdministrator | ChatMemberMember | ChatMemberRestricted | ChatMemberLeft | ChatMemberBanned,
    new_chat_member: ChatMemberOwner | ChatMemberAdministrator | ChatMemberMember | ChatMemberRestricted | ChatMemberLeft | ChatMemberBanned,
    invite_link: ChatInviteLink | None = None,
    via_join_request: bool | None = None,
    via_chat_folder_invite_link: bool | None = None,
)
```

## `ChatOwnerChanged`

Type (tgforge.types). Describes a service message about an ownership change in the chat.

```python
class ChatOwnerChanged
ChatOwnerChanged(*, new_owner: User)
```

## `ChatOwnerLeft`

Type (tgforge.types). Describes a service message about the chat owner leaving the chat.

```python
class ChatOwnerLeft
ChatOwnerLeft(*, new_owner: User | None = None)
```

## `ChatPhoto`

Type (tgforge.types). This object represents a chat photo.

```python
class ChatPhoto
ChatPhoto(*, small_file_id: str, small_file_unique_id: str, big_file_id: str, big_file_unique_id: str)
```

## `ChatShareTheme`

Type (tgforge.types). This object describes the theme of the screen for sharing a link to a user or a chat.

```python
ChatShareTheme = ChatShareThemeEmoji | ChatShareThemeUniqueGift
```

## `ChatShareThemeBackdrop`

Type (tgforge.types). This object describes a backdrop, which can be used as the background of a theme of the screen for sharing a link to a user or a chat.

```python
class ChatShareThemeBackdrop
ChatShareThemeBackdrop(*, id: int, name: str, colors: UniqueGiftBackdropColors)
```

## `ChatShareThemeEmoji`

Type (tgforge.types). The theme with emoji placed on a background.

```python
class ChatShareThemeEmoji
ChatShareThemeEmoji(*, emojis: list[EmojiTypeEmoji | EmojiTypeCustomEmoji], background_backdrop_id: int | None = None)
```

## `ChatShareThemeUniqueGift`

Type (tgforge.types). The theme based on a unique gift owned by the user or the chat.

```python
class ChatShareThemeUniqueGift
ChatShareThemeUniqueGift(*, gift: UniqueGift)
```

## `ChatShared`

Type (tgforge.types). This object contains information about a chat that was shared with the bot using a KeyboardButtonRequestChat button.

```python
class ChatShared
ChatShared(
    *,
    request_id: int,
    chat_id: int,
    title: str | None = None,
    username: str | None = None,
    photo: list[PhotoSize] | None = None,
)
```

## `Checklist`

Type (tgforge.types). Describes a checklist.

```python
class Checklist
Checklist(
    *,
    title: str,
    title_entities: list[MessageEntity] | None = None,
    tasks: list[ChecklistTask],
    others_can_add_tasks: Literal[True] | None = None,
    others_can_mark_tasks_as_done: Literal[True] | None = None,
)
```

## `ChecklistTask`

Type (tgforge.types). Describes a task in a checklist.

```python
class ChecklistTask
ChecklistTask(
    *,
    id: int,
    text: str,
    text_entities: list[MessageEntity] | None = None,
    completed_by_user: User | None = None,
    completed_by_chat: Chat | None = None,
    completion_date: int | None = None,
)
```

## `ChecklistTasksAdded`

Type (tgforge.types). Describes a service message about tasks added to a checklist.

```python
class ChecklistTasksAdded
ChecklistTasksAdded(*, checklist_message: Message | None = None, tasks: list[ChecklistTask])
```

## `ChecklistTasksDone`

Type (tgforge.types). Describes a service message about checklist tasks marked as done or not done.

```python
class ChecklistTasksDone
ChecklistTasksDone(
    *,
    checklist_message: Message | None = None,
    marked_as_done_task_ids: list[int] | None = None,
    marked_as_not_done_task_ids: list[int] | None = None,
)
```

## `ChosenInlineResult`

Type (tgforge.types). Represents a result of an inline query that was chosen by the user and sent to their chat partner.

```python
class ChosenInlineResult
ChosenInlineResult(
    *,
    result_id: str,
    from_user: User,
    location: Location | None = None,
    inline_message_id: str | None = None,
    query: str,
)
```

## `Community`

Type (tgforge.types). Represents a community (a group of chats).

```python
class Community
Community(*, id: int, name: str)
```

## `CommunityChatAdded`

Type (tgforge.types). Describes a service message about a chat or a bot being added to a community.

```python
class CommunityChatAdded
CommunityChatAdded(*, community: Community)
```

## `CommunityChatJoined`

Type (tgforge.types). Describes a service message about a chat being joined by a user from a community.

```python
class CommunityChatJoined
CommunityChatJoined(*, community: Community)
```

## `CommunityChatRemoved`

Type (tgforge.types). Describes a service message about a chat or a bot being removed from a community.

```python
class CommunityChatRemoved
CommunityChatRemoved()
```

## `Contact`

Type (tgforge.types). This object represents a phone contact.

```python
class Contact
Contact(
    *,
    phone_number: str,
    first_name: str,
    last_name: str | None = None,
    user_id: int | None = None,
    vcard: str | None = None,
)
```

## `CopyTextButton`

Type (tgforge.types). This object represents an inline keyboard button that copies specified text to the clipboard.

```python
class CopyTextButton
CopyTextButton(*, text: str)
```

## `Dice`

Type (tgforge.types). This object represents an animated emoji that displays a random value.

```python
class Dice
Dice(*, emoji: str, value: int)
```

## `DirectMessagePriceChanged`

Type (tgforge.types). Describes a service message about a change in the price of direct messages sent to a channel chat.

```python
class DirectMessagePriceChanged
DirectMessagePriceChanged(*, are_direct_messages_enabled: bool, direct_message_star_count: int | None = None)
```

## `DirectMessagesTopic`

Type (tgforge.types). Describes a topic of a direct messages chat.

```python
class DirectMessagesTopic
DirectMessagesTopic(*, topic_id: int, user: User | None = None)
```

## `DisabledButton`

Type (tgforge.types). This object represents a disabled button which does nothing.

```python
class DisabledButton
DisabledButton()
```

## `Document`

Type (tgforge.types). This object represents a general file (as opposed to photos, voice messages and audio files).

```python
class Document
Document(
    *,
    file_id: str,
    file_unique_id: str,
    thumbnail: PhotoSize | None = None,
    file_name: str | None = None,
    mime_type: str | None = None,
    file_size: int | None = None,
)
```

## `EmojiType`

Type (tgforge.types). This object describes an emoji.

```python
EmojiType = EmojiTypeEmoji | EmojiTypeCustomEmoji
```

## `EmojiTypeCustomEmoji`

Type (tgforge.types). A custom emoji.

```python
class EmojiTypeCustomEmoji
EmojiTypeCustomEmoji(*, custom_emoji_id: str)
```

## `EmojiTypeEmoji`

Type (tgforge.types). A regular emoji.

```python
class EmojiTypeEmoji
EmojiTypeEmoji(*, emoji: str)
```

## `EncryptedCredentials`

Type (tgforge.types). Describes data required for decrypting and authenticating EncryptedPassportElement.

```python
class EncryptedCredentials
EncryptedCredentials(*, data: str, hash: str, secret: str)
```

## `EncryptedPassportElement`

Type (tgforge.types). Describes documents or other Telegram Passport elements shared with the bot by the user.

```python
class EncryptedPassportElement
EncryptedPassportElement(
    *,
    type: Literal['personal_details', 'passport', 'driver_license', 'identity_card', 'internal_passport', 'address', 'utility_bill', 'bank_statement', 'rental_agreement', 'passport_registration', 'temporary_registration', 'phone_number', 'email'] | str,
    data: str | None = None,
    phone_number: str | None = None,
    email: str | None = None,
    files: list[PassportFile] | None = None,
    front_side: PassportFile | None = None,
    reverse_side: PassportFile | None = None,
    selfie: PassportFile | None = None,
    translation: list[PassportFile] | None = None,
    hash: str,
)
```

## `ExternalReplyInfo`

Type (tgforge.types). This object contains information about a message that is being replied to, which may come from another chat or forum topic.

```python
class ExternalReplyInfo
ExternalReplyInfo(
    *,
    origin: MessageOriginUser | MessageOriginHiddenUser | MessageOriginChat | MessageOriginChannel,
    chat: Chat | None = None,
    message_id: int | None = None,
    link_preview_options: LinkPreviewOptions | None = None,
    animation: Animation | None = None,
    audio: Audio | None = None,
    document: Document | None = None,
    live_photo: LivePhoto | None = None,
    paid_media: PaidMediaInfo | None = None,
    photo: list[PhotoSize] | None = None,
    sticker: Sticker | None = None,
    story: Story | None = None,
    video: Video | None = None,
    video_note: VideoNote | None = None,
    voice: Voice | None = None,
    widget: Widget | None = None,
    has_media_spoiler: Literal[True] | None = None,
    checklist: Checklist | None = None,
    contact: Contact | None = None,
    dice: Dice | None = None,
    game: Game | None = None,
    giveaway: Giveaway | None = None,
    giveaway_winners: GiveawayWinners | None = None,
    invoice: Invoice | None = None,
    location: Location | None = None,
    poll: Poll | None = None,
    venue: Venue | None = None,
)
```

## `ForumTopicClosed`

Type (tgforge.types). This object represents a service message about a forum topic closed in the chat.

```python
class ForumTopicClosed
ForumTopicClosed()
```

## `ForumTopicCreated`

Type (tgforge.types). This object represents a service message about a new forum topic created in the chat.

```python
class ForumTopicCreated
ForumTopicCreated(
    *,
    name: str,
    icon_color: int,
    icon_custom_emoji_id: str | None = None,
    is_name_implicit: Literal[True] | None = None,
)
```

## `ForumTopicEdited`

Type (tgforge.types). This object represents a service message about an edited forum topic.

```python
class ForumTopicEdited
ForumTopicEdited(*, name: str | None = None, icon_custom_emoji_id: str | None = None)
```

## `ForumTopicReopened`

Type (tgforge.types). This object represents a service message about a forum topic reopened in the chat.

```python
class ForumTopicReopened
ForumTopicReopened()
```

## `Game`

Type (tgforge.types). This object represents a game.

```python
class Game
Game(
    *,
    title: str,
    description: str,
    photo: list[PhotoSize],
    text: str | None = None,
    text_entities: list[MessageEntity] | None = None,
    animation: Animation | None = None,
)
```

## `GeneralForumTopicHidden`

Type (tgforge.types). This object represents a service message about the General forum topic hidden in the chat.

```python
class GeneralForumTopicHidden
GeneralForumTopicHidden()
```

## `GeneralForumTopicUnhidden`

Type (tgforge.types). This object represents a service message about the General forum topic unhidden in the chat.

```python
class GeneralForumTopicUnhidden
GeneralForumTopicUnhidden()
```

## `Gift`

Type (tgforge.types). This object represents a gift that can be sent by the bot.

```python
class Gift
Gift(
    *,
    id: str,
    sticker: Sticker,
    star_count: int,
    upgrade_star_count: int | None = None,
    is_premium: Literal[True] | None = None,
    has_colors: Literal[True] | None = None,
    total_count: int | None = None,
    remaining_count: int | None = None,
    personal_total_count: int | None = None,
    personal_remaining_count: int | None = None,
    background: GiftBackground | None = None,
    unique_gift_variant_count: int | None = None,
    publisher_chat: Chat | None = None,
)
```

## `GiftBackground`

Type (tgforge.types). This object describes the background of a gift.

```python
class GiftBackground
GiftBackground(*, center_color: int, edge_color: int, text_color: int)
```

## `GiftInfo`

Type (tgforge.types). Describes a service message about a regular gift that was sent or received.

```python
class GiftInfo
GiftInfo(
    *,
    gift: Gift,
    owned_gift_id: str | None = None,
    convert_star_count: int | None = None,
    prepaid_upgrade_star_count: int | None = None,
    is_upgrade_separate: Literal[True] | None = None,
    can_be_upgraded: Literal[True] | None = None,
    text: str | None = None,
    entities: list[MessageEntity] | None = None,
    is_private: Literal[True] | None = None,
    unique_gift_number: int | None = None,
)
```

## `Giveaway`

Type (tgforge.types). This object represents a message about a scheduled giveaway.

```python
class Giveaway
Giveaway(
    *,
    chats: list[Chat],
    winners_selection_date: int,
    winner_count: int,
    only_new_members: Literal[True] | None = None,
    has_public_winners: Literal[True] | None = None,
    prize_description: str | None = None,
    country_codes: list[str] | None = None,
    prize_star_count: int | None = None,
    premium_subscription_month_count: int | None = None,
)
```

## `GiveawayCompleted`

Type (tgforge.types). This object represents a service message about the completion of a giveaway without public winners.

```python
class GiveawayCompleted
GiveawayCompleted(
    *,
    winner_count: int,
    unclaimed_prize_count: int | None = None,
    giveaway_message: Message | None = None,
    is_star_giveaway: Literal[True] | None = None,
)
```

## `GiveawayCreated`

Type (tgforge.types). This object represents a service message about the creation of a scheduled giveaway.

```python
class GiveawayCreated
GiveawayCreated(*, prize_star_count: int | None = None)
```

## `GiveawayWinners`

Type (tgforge.types). This object represents a message about the completion of a giveaway with public winners.

```python
class GiveawayWinners
GiveawayWinners(
    *,
    chat: Chat,
    giveaway_message_id: int,
    winners_selection_date: int,
    winner_count: int,
    winners: list[User],
    additional_chat_count: int | None = None,
    prize_star_count: int | None = None,
    premium_subscription_month_count: int | None = None,
    unclaimed_prize_count: int | None = None,
    only_new_members: Literal[True] | None = None,
    was_refunded: Literal[True] | None = None,
    prize_description: str | None = None,
)
```

## `InaccessibleMessage`

Type (tgforge.types). This object describes a message that was deleted or is otherwise inaccessible to the bot.

```python
class InaccessibleMessage
InaccessibleMessage(*, chat: Chat, message_id: int, date: int)
```

## `InlineKeyboardButton`

Type (tgforge.types). This object represents one button of an inline keyboard.

```python
class InlineKeyboardButton
InlineKeyboardButton(
    *,
    text: str,
    icon_custom_emoji_id: str | None = None,
    style: Literal['danger', 'success', 'primary'] | str | None = None,
    url: str | None = None,
    callback_data: str | None = None,
    web_app: WebAppInfo | None = None,
    login_url: LoginUrl | None = None,
    switch_inline_query: str | None = None,
    switch_inline_query_current_chat: str | None = None,
    switch_inline_query_chosen_chat: SwitchInlineQueryChosenChat | None = None,
    copy_text: CopyTextButton | None = None,
    callback_game: CallbackGame | None = None,
    pay: bool | None = None,
    disabled: DisabledButton | None = None,
)
```

## `InlineQuery`

Type (tgforge.types). This object represents an incoming inline query.

```python
class InlineQuery
InlineQuery(
    *,
    id: str,
    from_user: User,
    query: str,
    offset: str,
    chat_type: Literal['sender', 'private', 'group', 'supergroup', 'channel'] | str | None = None,
    location: Location | None = None,
)
```

## `InputChecklistTask`

Type (tgforge.types). Describes a task to add to a checklist.

```python
class InputChecklistTask
InputChecklistTask(
    *,
    id: int,
    text: str,
    parse_mode: str | None = None,
    text_entities: list[MessageEntity] | None = None,
)
```

## `InputContactMessageContent`

Type (tgforge.types). Represents the content of a contact message to be sent as the result of an inline query.

```python
class InputContactMessageContent
InputContactMessageContent(
    *,
    phone_number: str,
    first_name: str,
    last_name: str | None = None,
    vcard: str | None = None,
)
```

## `InputInvoiceMessageContent`

Type (tgforge.types). Represents the content of an invoice message to be sent as the result of an inline query.

```python
class InputInvoiceMessageContent
InputInvoiceMessageContent(
    *,
    title: str,
    description: str,
    payload: str,
    provider_token: str | None = None,
    currency: str,
    prices: list[LabeledPrice],
    max_tip_amount: int | None = None,
    suggested_tip_amounts: list[int] | None = None,
    provider_data: str | None = None,
    photo_url: str | None = None,
    photo_size: int | None = None,
    photo_width: int | None = None,
    photo_height: int | None = None,
    need_name: bool | None = None,
    need_phone_number: bool | None = None,
    need_email: bool | None = None,
    need_shipping_address: bool | None = None,
    send_phone_number_to_provider: bool | None = None,
    send_email_to_provider: bool | None = None,
    is_flexible: bool | None = None,
)
```

## `InputLocationMessageContent`

Type (tgforge.types). Represents the content of a location message to be sent as the result of an inline query.

```python
class InputLocationMessageContent
InputLocationMessageContent(
    *,
    latitude: float,
    longitude: float,
    horizontal_accuracy: float | None = None,
    live_period: int | None = None,
    heading: int | None = None,
    proximity_alert_radius: int | None = None,
)
```

## `InputMediaLink`

Type (tgforge.types). Represents an HTTP link to be sent.

```python
class InputMediaLink
InputMediaLink(*, url: str)
```

## `InputMediaSticker`

Type (tgforge.types). Represents a sticker file to be sent.

```python
class InputMediaSticker
InputMediaSticker(*, media: InputFile | str, emoji: str | None = None)
```

## `InputMediaVoiceNote`

Type (tgforge.types). Represents a voice message file to be sent.

```python
class InputMediaVoiceNote
InputMediaVoiceNote(
    *,
    type: Literal['voice_note'] | str,
    media: InputFile | str,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: list[MessageEntity] | None = None,
    duration: int | None = None,
)
```

## `InputMessageContent`

Type (tgforge.types). This object represents the content of a message to be sent as a result of an inline query.

```python
InputMessageContent = (
    InputTextMessageContent
    | InputRichMessageContent
    | InputLocationMessageContent
    | InputVenueMessageContent
    | InputContactMessageContent
    | InputInvoiceMessageContent
    | InputWidgetMessageContent
    | InputSharedWidgetMessageContent
)
```

## `InputPollOptionMedia`

Type (tgforge.types). This object represents the content of a poll option to be sent.

```python
InputPollOptionMedia = (
    InputMediaAnimation
    | InputMediaLink
    | InputMediaLivePhoto
    | InputMediaLocation
    | InputMediaPhoto
    | InputMediaSticker
    | InputMediaVenue
    | InputMediaVideo
)
```

## `InputRichBlock`

Type (tgforge.types). This object represents a block in a rich formatted message to be sent.

```python
InputRichBlock = (
    InputRichBlockParagraph
    | InputRichBlockSectionHeading
    | InputRichBlockPreformatted
    | InputRichBlockFooter
    | InputRichBlockDivider
    | InputRichBlockMathematicalExpression
    | InputRichBlockAnchor
    | InputRichBlockList
    | InputRichBlockBlockQuotation
    | InputRichBlockExpandableBlockQuotation
    | InputRichBlockPullQuotation
    | InputRichBlockCollage
    | InputRichBlockSlideshow
    | InputRichBlockTable
    | InputRichBlockDetails
    | InputRichBlockMap
    | InputRichBlockButtons
    | InputRichBlockAnimation
    | InputRichBlockAudio
    | InputRichBlockDocument
    | InputRichBlockPhoto
    | InputRichBlockVideo
    | InputRichBlockVoiceNote
    | InputRichBlockThinking
)
```

## `InputRichBlockAnchor`

Type (tgforge.types). A block with an anchor, corresponding to the HTML tag <a> with the attribute name.

```python
class InputRichBlockAnchor
InputRichBlockAnchor(*, name: str)
```

## `InputRichBlockAnimation`

Type (tgforge.types). A block with an animation, corresponding to the HTML tag <video>.

```python
class InputRichBlockAnimation
InputRichBlockAnimation(*, animation: InputMediaAnimation, caption: RichBlockCaption | None = None)
```

## `InputRichBlockAudio`

Type (tgforge.types). A block with a music file, corresponding to the HTML tag <audio>.

```python
class InputRichBlockAudio
InputRichBlockAudio(*, audio: InputMediaAudio, caption: RichBlockCaption | None = None)
```

## `InputRichBlockBlockQuotation`

Type (tgforge.types). A block quotation, corresponding to the HTML tag <blockquote>.

```python
class InputRichBlockBlockQuotation
InputRichBlockBlockQuotation(
    *,
    blocks: list[InputRichBlockParagraph | InputRichBlockSectionHeading | InputRichBlockPreformatted | InputRichBlockFooter | InputRichBlockDivider | InputRichBlockMathematicalExpression | InputRichBlockAnchor | InputRichBlockList | InputRichBlockBlockQuotation | InputRichBlockExpandableBlockQuotation | InputRichBlockPullQuotation | InputRichBlockCollage | InputRichBlockSlideshow | InputRichBlockTable | InputRichBlockDetails | InputRichBlockMap | InputRichBlockButtons | InputRichBlockAnimation | InputRichBlockAudio | InputRichBlockDocument | InputRichBlockPhoto | InputRichBlockVideo | InputRichBlockVoiceNote | InputRichBlockThinking],
    credit: RichText | None = None,
)
```

## `InputRichBlockButtons`

Type (tgforge.types). A block containing a list of buttons that are shown in one row, corresponding to the custom HTML tag <tg-button-row>.

```python
class InputRichBlockButtons
InputRichBlockButtons(
    *,
    buttons: list[RichMessageButton],
    align: Literal['left', 'center', 'right'] | str | None = None,
)
```

## `InputRichBlockCollage`

Type (tgforge.types). A collage, corresponding to the custom HTML tag <tg-collage>.

```python
class InputRichBlockCollage
InputRichBlockCollage(
    *,
    blocks: list[InputRichBlockParagraph | InputRichBlockSectionHeading | InputRichBlockPreformatted | InputRichBlockFooter | InputRichBlockDivider | InputRichBlockMathematicalExpression | InputRichBlockAnchor | InputRichBlockList | InputRichBlockBlockQuotation | InputRichBlockExpandableBlockQuotation | InputRichBlockPullQuotation | InputRichBlockCollage | InputRichBlockSlideshow | InputRichBlockTable | InputRichBlockDetails | InputRichBlockMap | InputRichBlockButtons | InputRichBlockAnimation | InputRichBlockAudio | InputRichBlockDocument | InputRichBlockPhoto | InputRichBlockVideo | InputRichBlockVoiceNote | InputRichBlockThinking],
    caption: RichBlockCaption | None = None,
)
```

## `InputRichBlockDetails`

Type (tgforge.types). An expandable block for details disclosure, corresponding to the HTML tag <details>.

```python
class InputRichBlockDetails
InputRichBlockDetails(
    *,
    summary: RichText,
    blocks: list[InputRichBlockParagraph | InputRichBlockSectionHeading | InputRichBlockPreformatted | InputRichBlockFooter | InputRichBlockDivider | InputRichBlockMathematicalExpression | InputRichBlockAnchor | InputRichBlockList | InputRichBlockBlockQuotation | InputRichBlockExpandableBlockQuotation | InputRichBlockPullQuotation | InputRichBlockCollage | InputRichBlockSlideshow | InputRichBlockTable | InputRichBlockDetails | InputRichBlockMap | InputRichBlockButtons | InputRichBlockAnimation | InputRichBlockAudio | InputRichBlockDocument | InputRichBlockPhoto | InputRichBlockVideo | InputRichBlockVoiceNote | InputRichBlockThinking],
    is_open: Literal[True] | None = None,
)
```

## `InputRichBlockDivider`

Type (tgforge.types). A divider, corresponding to the HTML tag <hr/>.

```python
class InputRichBlockDivider
InputRichBlockDivider()
```

## `InputRichBlockDocument`

Type (tgforge.types). A block with a general file, corresponding to the custom HTML tag <tg-document>.

```python
class InputRichBlockDocument
InputRichBlockDocument(*, document: InputMediaDocument, caption: RichBlockCaption | None = None)
```

## `InputRichBlockExpandableBlockQuotation`

Type (tgforge.types). A block quotation, corresponding to the HTML tag <blockquote> with the custom attribute "expandable".

```python
class InputRichBlockExpandableBlockQuotation
InputRichBlockExpandableBlockQuotation(
    *,
    blocks: list[InputRichBlockParagraph | InputRichBlockSectionHeading | InputRichBlockPreformatted | InputRichBlockFooter | InputRichBlockDivider | InputRichBlockMathematicalExpression | InputRichBlockAnchor | InputRichBlockList | InputRichBlockBlockQuotation | InputRichBlockExpandableBlockQuotation | InputRichBlockPullQuotation | InputRichBlockCollage | InputRichBlockSlideshow | InputRichBlockTable | InputRichBlockDetails | InputRichBlockMap | InputRichBlockButtons | InputRichBlockAnimation | InputRichBlockAudio | InputRichBlockDocument | InputRichBlockPhoto | InputRichBlockVideo | InputRichBlockVoiceNote | InputRichBlockThinking],
    credit: RichText | None = None,
)
```

## `InputRichBlockFooter`

Type (tgforge.types). A footer, corresponding to the HTML tag <footer>.

```python
class InputRichBlockFooter
InputRichBlockFooter(*, text: RichText)
```

## `InputRichBlockList`

Type (tgforge.types). A list of blocks, corresponding to the HTML tag <ul> or <ol> with multiple nested tags <li>.

```python
class InputRichBlockList
InputRichBlockList(*, items: list[InputRichBlockListItem])
```

## `InputRichBlockListItem`

Type (tgforge.types). An item of a list to be sent.

```python
class InputRichBlockListItem
InputRichBlockListItem(
    *,
    blocks: list[InputRichBlockParagraph | InputRichBlockSectionHeading | InputRichBlockPreformatted | InputRichBlockFooter | InputRichBlockDivider | InputRichBlockMathematicalExpression | InputRichBlockAnchor | InputRichBlockList | InputRichBlockBlockQuotation | InputRichBlockExpandableBlockQuotation | InputRichBlockPullQuotation | InputRichBlockCollage | InputRichBlockSlideshow | InputRichBlockTable | InputRichBlockDetails | InputRichBlockMap | InputRichBlockButtons | InputRichBlockAnimation | InputRichBlockAudio | InputRichBlockDocument | InputRichBlockPhoto | InputRichBlockVideo | InputRichBlockVoiceNote | InputRichBlockThinking],
    has_checkbox: Literal[True] | None = None,
    is_checked: Literal[True] | None = None,
    value: int | None = None,
    type: Literal['a', 'A', 'i', 'I', '1'] | str | None = None,
)
```

## `InputRichBlockMap`

Type (tgforge.types). A block with a map, corresponding to the custom HTML tag <tg-map>.

```python
class InputRichBlockMap
InputRichBlockMap(
    *,
    location: Location,
    zoom: int | None = None,
    width: int | None = None,
    height: int | None = None,
    caption: RichBlockCaption | None = None,
)
```

## `InputRichBlockMathematicalExpression`

Type (tgforge.types). A block with a mathematical expression in LaTeX format, corresponding to the custom HTML tag <tg-math-block>.

```python
class InputRichBlockMathematicalExpression
InputRichBlockMathematicalExpression(*, expression: str)
```

## `InputRichBlockParagraph`

Type (tgforge.types). A text paragraph, corresponding to the HTML tag <p>.

```python
class InputRichBlockParagraph
InputRichBlockParagraph(*, text: RichText)
```

## `InputRichBlockPhoto`

Type (tgforge.types). A block with a photo, corresponding to the HTML tag <img>.

```python
class InputRichBlockPhoto
InputRichBlockPhoto(*, photo: InputMediaPhoto, caption: RichBlockCaption | None = None)
```

## `InputRichBlockPreformatted`

Type (tgforge.types). A preformatted text block, corresponding to the nested HTML tags <pre> and <code>.

```python
class InputRichBlockPreformatted
InputRichBlockPreformatted(*, text: RichText, language: str | None = None)
```

## `InputRichBlockPullQuotation`

Type (tgforge.types). A quotation with centered text, loosely corresponding to the HTML tag <aside>.

```python
class InputRichBlockPullQuotation
InputRichBlockPullQuotation(*, text: RichText, credit: RichText | None = None)
```

## `InputRichBlockSectionHeading`

Type (tgforge.types). A section heading, corresponding to the HTML tags <h1>, <h2>, <h3>, <h4>, <h5>, or <h6>.

```python
class InputRichBlockSectionHeading
InputRichBlockSectionHeading(*, text: RichText, size: int)
```

## `InputRichBlockSlideshow`

Type (tgforge.types). A slideshow, corresponding to the custom HTML tag <tg-slideshow>.

```python
class InputRichBlockSlideshow
InputRichBlockSlideshow(
    *,
    blocks: list[InputRichBlockParagraph | InputRichBlockSectionHeading | InputRichBlockPreformatted | InputRichBlockFooter | InputRichBlockDivider | InputRichBlockMathematicalExpression | InputRichBlockAnchor | InputRichBlockList | InputRichBlockBlockQuotation | InputRichBlockExpandableBlockQuotation | InputRichBlockPullQuotation | InputRichBlockCollage | InputRichBlockSlideshow | InputRichBlockTable | InputRichBlockDetails | InputRichBlockMap | InputRichBlockButtons | InputRichBlockAnimation | InputRichBlockAudio | InputRichBlockDocument | InputRichBlockPhoto | InputRichBlockVideo | InputRichBlockVoiceNote | InputRichBlockThinking],
    caption: RichBlockCaption | None = None,
)
```

## `InputRichBlockTable`

Type (tgforge.types). A table, corresponding to the HTML tag <table>.

```python
class InputRichBlockTable
InputRichBlockTable(
    *,
    cells: list[list[RichBlockTableCell]],
    is_bordered: Literal[True] | None = None,
    is_striped: Literal[True] | None = None,
    is_compact: Literal[True] | None = None,
    caption: RichText | None = None,
)
```

## `InputRichBlockThinking`

Type (tgforge.types). A block with a “Thinking…” placeholder, corresponding to the custom HTML tag <tg-thinking>.

```python
class InputRichBlockThinking
InputRichBlockThinking(*, text: RichText)
```

## `InputRichBlockVideo`

Type (tgforge.types). A block with a video, corresponding to the HTML tag <video>.

```python
class InputRichBlockVideo
InputRichBlockVideo(*, video: InputMediaVideo, caption: RichBlockCaption | None = None)
```

## `InputRichBlockVoiceNote`

Type (tgforge.types). A block with a voice note, corresponding to the HTML tag <audio>.

```python
class InputRichBlockVoiceNote
InputRichBlockVoiceNote(*, voice_note: InputMediaVoiceNote, caption: RichBlockCaption | None = None)
```

## `InputRichMessageContent`

Type (tgforge.types). Represents the content of a rich message to be sent as the result of an inline query.

```python
class InputRichMessageContent
InputRichMessageContent(*, rich_message: InputRichMessage)
```

## `InputRichMessageMedia`

Type (tgforge.types). Describes a media element embedded in an outgoing rich message.

```python
class InputRichMessageMedia
InputRichMessageMedia(
    *,
    id: str,
    media: InputMediaAnimation | InputMediaAudio | InputMediaDocument | InputMediaPhoto | InputMediaVideo | InputMediaVoiceNote,
)
```

## `InputSharedWidgetMessageContent`

Type (tgforge.types). Represents the content of a message with a shared widget to be sent as the result of an inline query.

```python
class InputSharedWidgetMessageContent
InputSharedWidgetMessageContent(
    *,
    widget_id: str,
    chat_data: str | None = None,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: list[MessageEntity] | None = None,
    show_caption_above_media: bool | None = None,
)
```

## `InputTextMessageContent`

Type (tgforge.types). Represents the content of a text message to be sent as the result of an inline query.

```python
class InputTextMessageContent
InputTextMessageContent(
    *,
    message_text: str,
    parse_mode: str | None = None,
    entities: list[MessageEntity] | None = None,
    link_preview_options: LinkPreviewOptions | None = None,
)
```

## `InputVenueMessageContent`

Type (tgforge.types). Represents the content of a venue message to be sent as the result of an inline query.

```python
class InputVenueMessageContent
InputVenueMessageContent(
    *,
    latitude: float,
    longitude: float,
    title: str,
    address: str,
    foursquare_id: str | None = None,
    foursquare_type: str | None = None,
    google_place_id: str | None = None,
    google_place_type: str | None = None,
)
```

## `InputWidgetMessageContent`

Type (tgforge.types). Represents the content of a message with an HTML widget to be sent as the result of an inline query.

```python
class InputWidgetMessageContent
InputWidgetMessageContent(
    *,
    html: str,
    width: int | None = None,
    height: int | None = None,
    public_data: str | None = None,
    chat_data: str | None = None,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: list[MessageEntity] | None = None,
    show_caption_above_media: bool | None = None,
    allow_queries: bool | None = None,
    is_shared: bool | None = None,
)
```

## `Invoice`

Type (tgforge.types). This object contains basic information about an invoice.

```python
class Invoice
Invoice(*, title: str, description: str, start_parameter: str, currency: str, total_amount: int)
```

## `KeyboardButtonPollType`

Type (tgforge.types). This object represents the type of a poll, which is allowed to be created and sent when the corresponding button is pressed.

```python
class KeyboardButtonPollType
KeyboardButtonPollType(*, type: str | None = None)
```

## `KeyboardButtonRequestChat`

Type (tgforge.types). This object defines the criteria used to request a suitable chat.

```python
class KeyboardButtonRequestChat
KeyboardButtonRequestChat(
    *,
    request_id: int,
    chat_is_channel: bool,
    chat_is_forum: bool | None = None,
    chat_has_username: bool | None = None,
    chat_is_created: bool | None = None,
    user_administrator_rights: ChatAdministratorRights | None = None,
    bot_administrator_rights: ChatAdministratorRights | None = None,
    bot_is_member: bool | None = None,
    request_title: bool | None = None,
    request_username: bool | None = None,
    request_photo: bool | None = None,
)
```

## `KeyboardButtonRequestManagedBot`

Type (tgforge.types). This object defines the parameters for the creation of a managed bot.

```python
class KeyboardButtonRequestManagedBot
KeyboardButtonRequestManagedBot(
    *,
    request_id: int,
    suggested_name: str | None = None,
    suggested_username: str | None = None,
)
```

## `KeyboardButtonRequestUsers`

Type (tgforge.types). This object defines the criteria used to request suitable users.

```python
class KeyboardButtonRequestUsers
KeyboardButtonRequestUsers(
    *,
    request_id: int,
    user_is_bot: bool | None = None,
    user_is_premium: bool | None = None,
    max_quantity: int | None = None,
    request_name: bool | None = None,
    request_username: bool | None = None,
    request_photo: bool | None = None,
)
```

## `Link`

Type (tgforge.types). Represents an HTTP link.

```python
class Link
Link(*, url: str)
```

## `LivePhoto`

Type (tgforge.types). This object represents a live photo.

```python
class LivePhoto
LivePhoto(
    *,
    photo: list[PhotoSize] | None = None,
    file_id: str,
    file_unique_id: str,
    width: int,
    height: int,
    duration: int,
    mime_type: str | None = None,
    file_size: int | None = None,
)
```

## `Location`

Type (tgforge.types). This object represents a point on the map.

```python
class Location
Location(
    *,
    latitude: float,
    longitude: float,
    horizontal_accuracy: float | None = None,
    live_period: int | None = None,
    heading: int | None = None,
    proximity_alert_radius: int | None = None,
)
```

## `LocationAddress`

Type (tgforge.types). Describes the physical address of a location.

```python
class LocationAddress
LocationAddress(*, country_code: str, state: str | None = None, city: str | None = None, street: str | None = None)
```

## `LoginUrl`

Type (tgforge.types). This object represents a parameter of the inline keyboard button used to automatically authorize a user.

```python
class LoginUrl
LoginUrl(
    *,
    url: str,
    forward_text: str | None = None,
    bot_username: str | None = None,
    request_write_access: bool | None = None,
)
```

## `ManagedBotCreated`

Type (tgforge.types). This object contains information about the bot that was created to be managed by the current bot.

```python
class ManagedBotCreated
ManagedBotCreated(*, bot: User)
```

## `ManagedBotUpdated`

Type (tgforge.types). This object contains information about the creation, token update, or owner update of a bot that is managed by the current bot.

```python
class ManagedBotUpdated
ManagedBotUpdated(*, user: User, bot: User)
```

## `MaybeInaccessibleMessage`

Type (tgforge.types). This object describes a message that can be inaccessible to the bot.

```python
class MaybeInaccessibleMessage
MaybeInaccessibleMessage()
```

## `MessageAutoDeleteTimerChanged`

Type (tgforge.types). This object represents a service message about a change in auto-delete timer settings.

```python
class MessageAutoDeleteTimerChanged
MessageAutoDeleteTimerChanged(*, message_auto_delete_time: int)
```

## `MessageGenerationStopped`

Type (tgforge.types). This object describes an update about a user stopping message generation.

```python
class MessageGenerationStopped
MessageGenerationStopped(*, chat: Chat, message_thread_id: int | None = None, draft_id: int)
```

## `MessageOrigin`

Type (tgforge.types). This object describes the origin of a message.

```python
MessageOrigin = MessageOriginUser | MessageOriginHiddenUser | MessageOriginChat | MessageOriginChannel
```

## `MessageOriginChannel`

Type (tgforge.types). The message was originally sent to a channel chat.

```python
class MessageOriginChannel
MessageOriginChannel(*, date: int, chat: Chat, message_id: int, author_signature: str | None = None)
```

## `MessageOriginChat`

Type (tgforge.types). The message was originally sent on behalf of a chat to a group chat.

```python
class MessageOriginChat
MessageOriginChat(*, date: int, sender_chat: Chat, author_signature: str | None = None)
```

## `MessageOriginHiddenUser`

Type (tgforge.types). The message was originally sent by an unknown user.

```python
class MessageOriginHiddenUser
MessageOriginHiddenUser(*, date: int, sender_user_name: str)
```
