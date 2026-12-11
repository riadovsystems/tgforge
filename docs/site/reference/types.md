# Types

Every type of the Bot API in the order of the official docs, as its constructor: the fields with their types (`from` is `from_user`). Import them from `tgforge.types`.

### `Update` { #Update }

Type (tgforge.types).

```python
class Update
Update(
    *,
    update_id: int,
    message: Message | None = None,
    edited_message: Message | None = None,
    channel_post: Message | None = None,
    edited_channel_post: Message | None = None,
    business_connection: BusinessConnection | None = None,
    business_message: Message | None = None,
    edited_business_message: Message | None = None,
    deleted_business_messages: BusinessMessagesDeleted | None = None,
    guest_message: Message | None = None,
    message_reaction: MessageReactionUpdated | None = None,
    message_reaction_count: MessageReactionCountUpdated | None = None,
    inline_query: InlineQuery | None = None,
    chosen_inline_result: ChosenInlineResult | None = None,
    callback_query: CallbackQuery | None = None,
    widget_query: WidgetQuery | None = None,
    shared_widget_query: SharedWidgetQuery | None = None,
    shipping_query: ShippingQuery | None = None,
    pre_checkout_query: PreCheckoutQuery | None = None,
    purchased_paid_media: PaidMediaPurchased | None = None,
    poll: Poll | None = None,
    poll_answer: PollAnswer | None = None,
    my_chat_member: ChatMemberUpdated | None = None,
    chat_member: ChatMemberUpdated | None = None,
    chat_join_request: ChatJoinRequest | None = None,
    chat_boost: ChatBoostUpdated | None = None,
    removed_chat_boost: ChatBoostRemoved | None = None,
    managed_bot: ManagedBotUpdated | None = None,
    subscription: BotSubscriptionUpdated | None = None,
    stopped_message_generation: MessageGenerationStopped | None = None,
)
```

This object represents an incoming update. At most one of the optional fields can be present in any given update.

[Bot API docs](https://core.telegram.org/bots/api#update)

### `WebhookInfo` { #WebhookInfo }

Type (tgforge.types).

```python
class WebhookInfo
WebhookInfo(
    *,
    url: str,
    has_custom_certificate: bool,
    pending_update_count: int,
    ip_address: str | None = None,
    last_error_date: int | None = None,
    last_error_message: str | None = None,
    last_synchronization_error_date: int | None = None,
    max_connections: int | None = None,
    allowed_updates: list[str] | None = None,
)
```

Describes the current status of a webhook.

[Bot API docs](https://core.telegram.org/bots/api#webhookinfo)

### `BotFullInfo` { #BotFullInfo }

Type (tgforge.types).

```python
class BotFullInfo
BotFullInfo(
    *,
    id: int,
    is_bot: Literal[True],
    first_name: str,
    username: str | None = None,
    active_usernames: list[str] | None = None,
    can_join_groups: bool,
    can_read_all_group_messages: bool,
    supports_guest_queries: bool,
    supports_inline_queries: bool,
    inline_query_placeholder: str | None = None,
    needs_inline_query_location: bool,
    can_connect_to_business: bool,
    has_main_web_app: bool,
    has_topics_enabled: bool,
    allows_users_to_create_topics: bool,
    has_topic_sidebar: bool,
    can_manage_bots: bool,
    supports_join_request_queries: bool,
)
```

This object contains full information about the bot itself.

[Bot API docs](https://core.telegram.org/bots/api#botfullinfo)

### `User` { #User }

Type (tgforge.types).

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

This object represents a Telegram user or bot.

[Bot API docs](https://core.telegram.org/bots/api#user)

### `Chat` { #Chat }

Type (tgforge.types).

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

This object represents a chat.

[Bot API docs](https://core.telegram.org/bots/api#chat)

### `ChatFullInfo` { #ChatFullInfo }

Type (tgforge.types).

```python
class ChatFullInfo
ChatFullInfo(
    *,
    id: int,
    type: Literal['private', 'group', 'supergroup', 'channel'] | str,
    title: str | None = None,
    username: str | None = None,
    first_name: str | None = None,
    last_name: str | None = None,
    is_forum: Literal[True] | None = None,
    is_direct_messages: Literal[True] | None = None,
    accent_color_id: int,
    max_reaction_count: int,
    photo: ChatPhoto | None = None,
    active_usernames: list[str] | None = None,
    birthdate: Birthdate | None = None,
    business_intro: BusinessIntro | None = None,
    business_location: BusinessLocation | None = None,
    business_opening_hours: BusinessOpeningHours | None = None,
    personal_chat: Chat | None = None,
    parent_chat: Chat | None = None,
    available_reactions: list[ReactionTypeEmoji | ReactionTypeCustomEmoji | ReactionTypePaid] | None = None,
    background_custom_emoji_id: str | None = None,
    profile_accent_color_id: int | None = None,
    profile_background_custom_emoji_id: str | None = None,
    emoji_status_custom_emoji_id: str | None = None,
    emoji_status_expiration_date: int | None = None,
    bio: str | None = None,
    has_private_forwards: Literal[True] | None = None,
    has_restricted_voice_and_video_messages: Literal[True] | None = None,
    join_to_send_messages: Literal[True] | None = None,
    join_by_request: Literal[True] | None = None,
    description: str | None = None,
    invite_link: str | None = None,
    pinned_message: Message | None = None,
    permissions: ChatPermissions | None = None,
    accepted_gift_types: AcceptedGiftTypes,
    can_send_paid_media: Literal[True] | None = None,
    slow_mode_delay: int | None = None,
    unrestrict_boost_count: int | None = None,
    message_auto_delete_time: int | None = None,
    has_aggressive_anti_spam_enabled: Literal[True] | None = None,
    has_hidden_members: Literal[True] | None = None,
    has_protected_content: Literal[True] | None = None,
    has_visible_history: Literal[True] | None = None,
    sticker_set_name: str | None = None,
    can_set_sticker_set: Literal[True] | None = None,
    custom_emoji_sticker_set_name: str | None = None,
    linked_chat_id: int | None = None,
    location: ChatLocation | None = None,
    rating: UserRating | None = None,
    first_profile_audio: Audio | None = None,
    unique_gift_colors: UniqueGiftColors | None = None,
    paid_message_star_count: int | None = None,
    guard_bot: User | None = None,
    community: Community | None = None,
    ton_wallet_card: TonWalletCard | None = None,
    share_theme: ChatShareThemeEmoji | ChatShareThemeUniqueGift | None = None,
)
```

This object contains full information about a chat.

[Bot API docs](https://core.telegram.org/bots/api#chatfullinfo)

### `Message` { #Message }

Type (tgforge.types).

```python
class Message
Message(
    *,
    message_id: int,
    message_thread_id: int | None = None,
    direct_messages_topic: DirectMessagesTopic | None = None,
    from_user: User | None = None,
    sender_chat: Chat | None = None,
    sender_boost_count: int | None = None,
    sender_business_bot: User | None = None,
    sender_tag: str | None = None,
    receiver_user: User | None = None,
    ephemeral_message_id: int | None = None,
    date: int,
    guest_query_id: str | None = None,
    business_connection_id: str | None = None,
    chat: Chat,
    forward_origin: MessageOriginUser | MessageOriginHiddenUser | MessageOriginChat | MessageOriginChannel | None = None,
    is_topic_message: Literal[True] | None = None,
    is_automatic_forward: Literal[True] | None = None,
    reply_to_message: Message | None = None,
    external_reply: ExternalReplyInfo | None = None,
    quote: TextQuote | None = None,
    reply_to_story: Story | None = None,
    reply_to_checklist_task_id: int | None = None,
    reply_to_poll_option_id: str | None = None,
    via_bot: User | None = None,
    guest_bot_caller_user: User | None = None,
    guest_bot_caller_chat: Chat | None = None,
    edit_date: int | None = None,
    has_protected_content: Literal[True] | None = None,
    is_from_offline: Literal[True] | None = None,
    is_paid_post: Literal[True] | None = None,
    media_group_id: str | None = None,
    author_signature: str | None = None,
    paid_star_count: int | None = None,
    text: str | None = None,
    entities: list[MessageEntity] | None = None,
    link_preview_options: LinkPreviewOptions | None = None,
    suggested_post_info: SuggestedPostInfo | None = None,
    effect_id: str | None = None,
    rich_message: RichMessage | None = None,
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
    caption: str | None = None,
    caption_entities: list[MessageEntity] | None = None,
    show_caption_above_media: Literal[True] | None = None,
    has_media_spoiler: Literal[True] | None = None,
    checklist: Checklist | None = None,
    contact: Contact | None = None,
    dice: Dice | None = None,
    game: Game | None = None,
    poll: Poll | None = None,
    venue: Venue | None = None,
    location: Location | None = None,
    new_chat_members: list[User] | None = None,
    left_chat_member: User | None = None,
    chat_owner_left: ChatOwnerLeft | None = None,
    chat_owner_changed: ChatOwnerChanged | None = None,
    new_chat_title: str | None = None,
    new_chat_photo: list[PhotoSize] | None = None,
    delete_chat_photo: Literal[True] | None = None,
    group_chat_created: Literal[True] | None = None,
    supergroup_chat_created: Literal[True] | None = None,
    channel_chat_created: Literal[True] | None = None,
    message_auto_delete_timer_changed: MessageAutoDeleteTimerChanged | None = None,
    migrate_to_chat_id: int | None = None,
    migrate_from_chat_id: int | None = None,
    pinned_message: MaybeInaccessibleMessage | None = None,
    invoice: Invoice | None = None,
    successful_payment: SuccessfulPayment | None = None,
    refunded_payment: RefundedPayment | None = None,
    users_shared: UsersShared | None = None,
    chat_shared: ChatShared | None = None,
    gift: GiftInfo | None = None,
    unique_gift: UniqueGiftInfo | None = None,
    gift_upgrade_sent: GiftInfo | None = None,
    connected_website: str | None = None,
    write_access_allowed: WriteAccessAllowed | None = None,
    passport_data: PassportData | None = None,
    proximity_alert_triggered: ProximityAlertTriggered | None = None,
    boost_added: ChatBoostAdded | None = None,
    chat_background_set: ChatBackground | None = None,
    checklist_tasks_done: ChecklistTasksDone | None = None,
    checklist_tasks_added: ChecklistTasksAdded | None = None,
    community_chat_added: CommunityChatAdded | None = None,
    community_chat_joined: CommunityChatJoined | None = None,
    community_chat_removed: CommunityChatRemoved | None = None,
    direct_message_price_changed: DirectMessagePriceChanged | None = None,
    forum_topic_created: ForumTopicCreated | None = None,
    forum_topic_edited: ForumTopicEdited | None = None,
    forum_topic_closed: ForumTopicClosed | None = None,
    forum_topic_reopened: ForumTopicReopened | None = None,
    general_forum_topic_hidden: GeneralForumTopicHidden | None = None,
    general_forum_topic_unhidden: GeneralForumTopicUnhidden | None = None,
    giveaway_created: GiveawayCreated | None = None,
    giveaway: Giveaway | None = None,
    giveaway_winners: GiveawayWinners | None = None,
    giveaway_completed: GiveawayCompleted | None = None,
    managed_bot_created: ManagedBotCreated | None = None,
    paid_message_price_changed: PaidMessagePriceChanged | None = None,
    paid_messages_waived: PaidMessagesWaived | None = None,
    poll_option_added: PollOptionAdded | None = None,
    poll_option_deleted: PollOptionDeleted | None = None,
    suggested_post_approved: SuggestedPostApproved | None = None,
    suggested_post_approval_failed: SuggestedPostApprovalFailed | None = None,
    suggested_post_declined: SuggestedPostDeclined | None = None,
    suggested_post_paid: SuggestedPostPaid | None = None,
    suggested_post_refunded: SuggestedPostRefunded | None = None,
    ton_wallet_transfer: TonWalletTransfer | None = None,
    video_chat_scheduled: VideoChatScheduled | None = None,
    video_chat_started: VideoChatStarted | None = None,
    video_chat_ended: VideoChatEnded | None = None,
    video_chat_participants_invited: VideoChatParticipantsInvited | None = None,
    web_app_data: WebAppData | None = None,
    reply_markup: InlineKeyboardMarkup | None = None,
)
```

This object represents a message.

[Bot API docs](https://core.telegram.org/bots/api#message)

### `MessageId` { #MessageId }

Type (tgforge.types).

```python
class MessageId
MessageId(*, message_id: int)
```

This object represents a unique message identifier.

[Bot API docs](https://core.telegram.org/bots/api#messageid)

### `InaccessibleMessage` { #InaccessibleMessage }

Type (tgforge.types).

```python
class InaccessibleMessage
InaccessibleMessage(*, chat: Chat, message_id: int, date: int)
```

This object describes a message that was deleted or is otherwise inaccessible to the bot.

[Bot API docs](https://core.telegram.org/bots/api#inaccessiblemessage)

### `MaybeInaccessibleMessage` { #MaybeInaccessibleMessage }

Type (tgforge.types).

```python
class MaybeInaccessibleMessage
MaybeInaccessibleMessage()
```

This object describes a message that can be inaccessible to the bot. It can be one of

- [`Message`](#Message)
- [`InaccessibleMessage`](#InaccessibleMessage)

[Bot API docs](https://core.telegram.org/bots/api#maybeinaccessiblemessage)

### `MessageEntity` { #MessageEntity }

Type (tgforge.types).

```python
class MessageEntity
MessageEntity(
    *,
    type: Literal['mention', 'hashtag', 'cashtag', 'bot_command', 'url', 'email', 'phone_number', 'bank_card_number', 'ton_address', 'bold', 'italic', 'underline', 'strikethrough', 'spoiler', 'blockquote', 'expandable_blockquote', 'code', 'pre', 'text_link', 'text_mention', 'custom_emoji', 'date_time'] | str,
    offset: int,
    length: int,
    url: str | None = None,
    user: User | None = None,
    language: str | None = None,
    custom_emoji_id: str | None = None,
    unix_time: int | None = None,
    date_time_format: str | None = None,
)
```

This object represents one special entity in a text message. For example, hashtags, usernames, URLs, etc.

[Bot API docs](https://core.telegram.org/bots/api#messageentity)

### `TextQuote` { #TextQuote }

Type (tgforge.types).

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

This object contains information about the quoted part of a message that is replied to by the given message.

[Bot API docs](https://core.telegram.org/bots/api#textquote)

### `ExternalReplyInfo` { #ExternalReplyInfo }

Type (tgforge.types).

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

This object contains information about a message that is being replied to, which may come from another chat or forum topic.

[Bot API docs](https://core.telegram.org/bots/api#externalreplyinfo)

### `ReplyParameters` { #ReplyParameters }

Type (tgforge.types).

```python
class ReplyParameters
ReplyParameters(
    *,
    message_id: int | None = None,
    chat_id: int | str | None = None,
    ephemeral_message_id: int | None = None,
    allow_sending_without_reply: bool | None = None,
    quote: str | None = None,
    quote_parse_mode: str | None = None,
    quote_entities: list[MessageEntity] | None = None,
    quote_rich_texts: list[RichText] | None = None,
    quote_position: int | None = None,
    checklist_task_id: int | None = None,
    poll_option_id: str | None = None,
)
```

Describes reply parameters for the message that is being sent.

[Bot API docs](https://core.telegram.org/bots/api#replyparameters)

### `EphemeralMessageParameters` { #EphemeralMessageParameters }

Type (tgforge.types).

```python
class EphemeralMessageParameters
EphemeralMessageParameters(
    *,
    receiver_user_id: int | None = None,
    callback_query_id: str | None = None,
    replace_callback_query_message: bool | None = None,
)
```

Describes the parameters of an ephemeral message to be sent.

[Bot API docs](https://core.telegram.org/bots/api#ephemeralmessageparameters)

### `MessageOrigin` { #MessageOrigin }

Type (tgforge.types).

```python
MessageOrigin = MessageOriginUser | MessageOriginHiddenUser | MessageOriginChat | MessageOriginChannel
```

This object describes the origin of a message. It can be one of

- [`MessageOriginUser`](#MessageOriginUser)
- [`MessageOriginHiddenUser`](#MessageOriginHiddenUser)
- [`MessageOriginChat`](#MessageOriginChat)
- [`MessageOriginChannel`](#MessageOriginChannel)

[Bot API docs](https://core.telegram.org/bots/api#messageorigin)

### `MessageOriginUser` { #MessageOriginUser }

Type (tgforge.types).

```python
class MessageOriginUser
MessageOriginUser(*, date: int, sender_user: User)
```

The message was originally sent by a known user.

[Bot API docs](https://core.telegram.org/bots/api#messageoriginuser)

### `MessageOriginHiddenUser` { #MessageOriginHiddenUser }

Type (tgforge.types).

```python
class MessageOriginHiddenUser
MessageOriginHiddenUser(*, date: int, sender_user_name: str)
```

The message was originally sent by an unknown user.

[Bot API docs](https://core.telegram.org/bots/api#messageoriginhiddenuser)

### `MessageOriginChat` { #MessageOriginChat }

Type (tgforge.types).

```python
class MessageOriginChat
MessageOriginChat(*, date: int, sender_chat: Chat, author_signature: str | None = None)
```

The message was originally sent on behalf of a chat to a group chat.

[Bot API docs](https://core.telegram.org/bots/api#messageoriginchat)

### `MessageOriginChannel` { #MessageOriginChannel }

Type (tgforge.types).

```python
class MessageOriginChannel
MessageOriginChannel(*, date: int, chat: Chat, message_id: int, author_signature: str | None = None)
```

The message was originally sent to a channel chat.

[Bot API docs](https://core.telegram.org/bots/api#messageoriginchannel)

### `PhotoSize` { #PhotoSize }

Type (tgforge.types).

```python
class PhotoSize
PhotoSize(*, file_id: str, file_unique_id: str, width: int, height: int, file_size: int | None = None)
```

This object represents one size of a photo or a file / sticker thumbnail.

[Bot API docs](https://core.telegram.org/bots/api#photosize)

### `Animation` { #Animation }

Type (tgforge.types).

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

This object represents an animation file (GIF or H.264/MPEG-4 AVC video without sound).

[Bot API docs](https://core.telegram.org/bots/api#animation)

### `Audio` { #Audio }

Type (tgforge.types).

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

This object represents an audio file to be treated as music by the Telegram clients.

[Bot API docs](https://core.telegram.org/bots/api#audio)

### `Document` { #Document }

Type (tgforge.types).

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

This object represents a general file (as opposed to photos, voice messages and audio files).

[Bot API docs](https://core.telegram.org/bots/api#document)

### `LivePhoto` { #LivePhoto }

Type (tgforge.types).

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

This object represents a live photo.

[Bot API docs](https://core.telegram.org/bots/api#livephoto)

### `Story` { #Story }

Type (tgforge.types).

```python
class Story
Story(*, chat: Chat, id: int)
```

This object represents a story.

[Bot API docs](https://core.telegram.org/bots/api#story)

### `VideoQuality` { #VideoQuality }

Type (tgforge.types).

```python
class VideoQuality
VideoQuality(*, file_id: str, file_unique_id: str, width: int, height: int, codec: str, file_size: int | None = None)
```

This object represents a video file of a specific quality.

[Bot API docs](https://core.telegram.org/bots/api#videoquality)

### `Video` { #Video }

Type (tgforge.types).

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

This object represents a video file.

[Bot API docs](https://core.telegram.org/bots/api#video)

### `VideoNote` { #VideoNote }

Type (tgforge.types).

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

This object represents a video message.

[Bot API docs](https://core.telegram.org/bots/api#videonote)

### `Voice` { #Voice }

Type (tgforge.types).

```python
class Voice
Voice(*, file_id: str, file_unique_id: str, duration: int, mime_type: str | None = None, file_size: int | None = None)
```

This object represents a voice note.

[Bot API docs](https://core.telegram.org/bots/api#voice)

### `Widget` { #Widget }

Type (tgforge.types).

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

This object describes an HTML widget.

[Bot API docs](https://core.telegram.org/bots/api#widget)

### `PaidMediaInfo` { #PaidMediaInfo }

Type (tgforge.types).

```python
class PaidMediaInfo
PaidMediaInfo(
    *,
    star_count: int,
    paid_media: list[PaidMediaLivePhoto | PaidMediaPhoto | PaidMediaPreview | PaidMediaVideo],
)
```

Describes the paid media added to a message.

[Bot API docs](https://core.telegram.org/bots/api#paidmediainfo)

### `PaidMedia` { #PaidMedia }

Type (tgforge.types).

```python
PaidMedia = PaidMediaLivePhoto | PaidMediaPhoto | PaidMediaPreview | PaidMediaVideo
```

This object describes paid media. Currently, it can be one of

- [`PaidMediaLivePhoto`](#PaidMediaLivePhoto)
- [`PaidMediaPhoto`](#PaidMediaPhoto)
- [`PaidMediaPreview`](#PaidMediaPreview)
- [`PaidMediaVideo`](#PaidMediaVideo)

[Bot API docs](https://core.telegram.org/bots/api#paidmedia)

### `PaidMediaLivePhoto` { #PaidMediaLivePhoto }

Type (tgforge.types).

```python
class PaidMediaLivePhoto
PaidMediaLivePhoto(*, live_photo: LivePhoto)
```

The paid media is a live photo.

[Bot API docs](https://core.telegram.org/bots/api#paidmedialivephoto)

### `PaidMediaPhoto` { #PaidMediaPhoto }

Type (tgforge.types).

```python
class PaidMediaPhoto
PaidMediaPhoto(*, photo: list[PhotoSize])
```

The paid media is a photo.

[Bot API docs](https://core.telegram.org/bots/api#paidmediaphoto)

### `PaidMediaPreview` { #PaidMediaPreview }

Type (tgforge.types).

```python
class PaidMediaPreview
PaidMediaPreview(*, width: int | None = None, height: int | None = None, duration: int | None = None)
```

The paid media isn't available before the payment.

[Bot API docs](https://core.telegram.org/bots/api#paidmediapreview)

### `PaidMediaVideo` { #PaidMediaVideo }

Type (tgforge.types).

```python
class PaidMediaVideo
PaidMediaVideo(*, video: Video)
```

The paid media is a video.

[Bot API docs](https://core.telegram.org/bots/api#paidmediavideo)

### `Contact` { #Contact }

Type (tgforge.types).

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

This object represents a phone contact.

[Bot API docs](https://core.telegram.org/bots/api#contact)

### `Dice` { #Dice }

Type (tgforge.types).

```python
class Dice
Dice(*, emoji: str, value: int)
```

This object represents an animated emoji that displays a random value.

[Bot API docs](https://core.telegram.org/bots/api#dice)

### `Link` { #Link }

Type (tgforge.types).

```python
class Link
Link(*, url: str)
```

Represents an HTTP link.

[Bot API docs](https://core.telegram.org/bots/api#link)

### `PollMedia` { #PollMedia }

Type (tgforge.types).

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

At most one of the optional fields can be present in any given object.

[Bot API docs](https://core.telegram.org/bots/api#pollmedia)

### `InputPollMedia` { #InputPollMedia }

Type (tgforge.types).

```python
InputPollMedia = (
    InputMediaAnimation
    | InputMediaAudio
    | InputMediaDocument
    | InputMediaLivePhoto
    | InputMediaLocation
    | InputMediaPhoto
    | InputMediaVenue
    | InputMediaVideo
)
```

This object represents the content of a poll description or a quiz explanation to be sent. It should be one of

- [`InputMediaAnimation`](#InputMediaAnimation)
- [`InputMediaAudio`](#InputMediaAudio)
- [`InputMediaDocument`](#InputMediaDocument)
- [`InputMediaLivePhoto`](#InputMediaLivePhoto)
- [`InputMediaLocation`](#InputMediaLocation)
- [`InputMediaPhoto`](#InputMediaPhoto)
- [`InputMediaVenue`](#InputMediaVenue)
- [`InputMediaVideo`](#InputMediaVideo)

[Bot API docs](https://core.telegram.org/bots/api#inputpollmedia)

### `InputPollOptionMedia` { #InputPollOptionMedia }

Type (tgforge.types).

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

This object represents the content of a poll option to be sent. It should be one of

- [`InputMediaAnimation`](#InputMediaAnimation)
- [`InputMediaLink`](#InputMediaLink)
- [`InputMediaLivePhoto`](#InputMediaLivePhoto)
- [`InputMediaLocation`](#InputMediaLocation)
- [`InputMediaPhoto`](#InputMediaPhoto)
- [`InputMediaSticker`](#InputMediaSticker)
- [`InputMediaVenue`](#InputMediaVenue)
- [`InputMediaVideo`](#InputMediaVideo)

[Bot API docs](https://core.telegram.org/bots/api#inputpolloptionmedia)

### `PollOption` { #PollOption }

Type (tgforge.types).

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

This object contains information about one answer option in a poll.

[Bot API docs](https://core.telegram.org/bots/api#polloption)

### `InputPollOption` { #InputPollOption }

Type (tgforge.types).

```python
class InputPollOption
InputPollOption(
    *,
    text: str,
    text_parse_mode: str | None = None,
    text_entities: list[MessageEntity] | None = None,
    media: InputMediaAnimation | InputMediaLink | InputMediaLivePhoto | InputMediaLocation | InputMediaPhoto | InputMediaSticker | InputMediaVenue | InputMediaVideo | None = None,
)
```

This object contains information about one answer option in a poll to be sent.

[Bot API docs](https://core.telegram.org/bots/api#inputpolloption)

### `PollAnswer` { #PollAnswer }

Type (tgforge.types).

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

This object represents an answer of a user in a non-anonymous poll.

[Bot API docs](https://core.telegram.org/bots/api#pollanswer)

### `Poll` { #Poll }

Type (tgforge.types).

```python
class Poll
Poll(
    *,
    id: str,
    question: str,
    question_entities: list[MessageEntity] | None = None,
    options: list[PollOption],
    total_voter_count: int,
    is_closed: bool,
    is_anonymous: bool,
    type: Literal['regular', 'quiz'] | str,
    allows_multiple_answers: bool,
    allows_revoting: bool,
    members_only: bool,
    country_codes: list[str] | None = None,
    correct_option_ids: list[int] | None = None,
    explanation: str | None = None,
    explanation_entities: list[MessageEntity] | None = None,
    explanation_media: PollMedia | None = None,
    open_period: int | None = None,
    close_date: int | None = None,
    description: str | None = None,
    description_entities: list[MessageEntity] | None = None,
    media: PollMedia | None = None,
)
```

This object contains information about a poll.

[Bot API docs](https://core.telegram.org/bots/api#poll)

### `ChecklistTask` { #ChecklistTask }

Type (tgforge.types).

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

Describes a task in a checklist.

[Bot API docs](https://core.telegram.org/bots/api#checklisttask)

### `Checklist` { #Checklist }

Type (tgforge.types).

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

Describes a checklist.

[Bot API docs](https://core.telegram.org/bots/api#checklist)

### `InputChecklistTask` { #InputChecklistTask }

Type (tgforge.types).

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

Describes a task to add to a checklist.

[Bot API docs](https://core.telegram.org/bots/api#inputchecklisttask)

### `InputChecklist` { #InputChecklist }

Type (tgforge.types).

```python
class InputChecklist
InputChecklist(
    *,
    title: str,
    parse_mode: str | None = None,
    title_entities: list[MessageEntity] | None = None,
    tasks: list[InputChecklistTask],
    others_can_add_tasks: bool | None = None,
    others_can_mark_tasks_as_done: bool | None = None,
)
```

Describes a checklist to create.

[Bot API docs](https://core.telegram.org/bots/api#inputchecklist)

### `Location` { #Location }

Type (tgforge.types).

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

This object represents a point on the map.

[Bot API docs](https://core.telegram.org/bots/api#location)

### `Venue` { #Venue }

Type (tgforge.types).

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

This object represents a venue.

[Bot API docs](https://core.telegram.org/bots/api#venue)

### `WebAppData` { #WebAppData }

Type (tgforge.types).

```python
class WebAppData
WebAppData(*, data: str, button_text: str)
```

Describes data sent from a Web App to the bot.

[Bot API docs](https://core.telegram.org/bots/api#webappdata)

### `ProximityAlertTriggered` { #ProximityAlertTriggered }

Type (tgforge.types).

```python
class ProximityAlertTriggered
ProximityAlertTriggered(*, traveler: User, watcher: User, distance: int)
```

This object represents the content of a service message, sent whenever a user in the chat triggers a proximity alert set by another user.

[Bot API docs](https://core.telegram.org/bots/api#proximityalerttriggered)

### `MessageAutoDeleteTimerChanged` { #MessageAutoDeleteTimerChanged }

Type (tgforge.types).

```python
class MessageAutoDeleteTimerChanged
MessageAutoDeleteTimerChanged(*, message_auto_delete_time: int)
```

This object represents a service message about a change in auto-delete timer settings.

[Bot API docs](https://core.telegram.org/bots/api#messageautodeletetimerchanged)

### `ManagedBotCreated` { #ManagedBotCreated }

Type (tgforge.types).

```python
class ManagedBotCreated
ManagedBotCreated(*, bot: User)
```

This object contains information about the bot that was created to be managed by the current bot.

[Bot API docs](https://core.telegram.org/bots/api#managedbotcreated)

### `ManagedBotUpdated` { #ManagedBotUpdated }

Type (tgforge.types).

```python
class ManagedBotUpdated
ManagedBotUpdated(*, user: User, bot: User)
```

This object contains information about the creation, token update, or owner update of a bot that is managed by the current bot.

[Bot API docs](https://core.telegram.org/bots/api#managedbotupdated)

### `BotSubscriptionUpdated` { #BotSubscriptionUpdated }

Type (tgforge.types).

```python
class BotSubscriptionUpdated
BotSubscriptionUpdated(*, user: User, invoice_payload: str, state: Literal['canceled', 'active', 'failed'] | str)
```

This object contains information about changes to a user payment subscription toward the current bot.

[Bot API docs](https://core.telegram.org/bots/api#botsubscriptionupdated)

### `MessageGenerationStopped` { #MessageGenerationStopped }

Type (tgforge.types).

```python
class MessageGenerationStopped
MessageGenerationStopped(*, chat: Chat, message_thread_id: int | None = None, draft_id: int)
```

This object describes an update about a user stopping message generation.

[Bot API docs](https://core.telegram.org/bots/api#messagegenerationstopped)

### `PollOptionAdded` { #PollOptionAdded }

Type (tgforge.types).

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

Describes a service message about an option added to a poll.

[Bot API docs](https://core.telegram.org/bots/api#polloptionadded)

### `PollOptionDeleted` { #PollOptionDeleted }

Type (tgforge.types).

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

Describes a service message about an option deleted from a poll.

[Bot API docs](https://core.telegram.org/bots/api#polloptiondeleted)

### `ChatBoostAdded` { #ChatBoostAdded }

Type (tgforge.types).

```python
class ChatBoostAdded
ChatBoostAdded(*, boost_count: int)
```

This object represents a service message about a user boosting a chat.

[Bot API docs](https://core.telegram.org/bots/api#chatboostadded)

### `BackgroundFill` { #BackgroundFill }

Type (tgforge.types).

```python
BackgroundFill = BackgroundFillSolid | BackgroundFillGradient | BackgroundFillFreeformGradient
```

This object describes the way a background is filled based on the selected colors. Currently, it can be one of

- [`BackgroundFillSolid`](#BackgroundFillSolid)
- [`BackgroundFillGradient`](#BackgroundFillGradient)
- [`BackgroundFillFreeformGradient`](#BackgroundFillFreeformGradient)

[Bot API docs](https://core.telegram.org/bots/api#backgroundfill)

### `BackgroundFillSolid` { #BackgroundFillSolid }

Type (tgforge.types).

```python
class BackgroundFillSolid
BackgroundFillSolid(*, color: int)
```

The background is filled using the selected color.

[Bot API docs](https://core.telegram.org/bots/api#backgroundfillsolid)

### `BackgroundFillGradient` { #BackgroundFillGradient }

Type (tgforge.types).

```python
class BackgroundFillGradient
BackgroundFillGradient(*, top_color: int, bottom_color: int, rotation_angle: int)
```

The background is a gradient fill.

[Bot API docs](https://core.telegram.org/bots/api#backgroundfillgradient)

### `BackgroundFillFreeformGradient` { #BackgroundFillFreeformGradient }

Type (tgforge.types).

```python
class BackgroundFillFreeformGradient
BackgroundFillFreeformGradient(*, colors: list[int])
```

The background is a freeform gradient that rotates after every message in the chat.

[Bot API docs](https://core.telegram.org/bots/api#backgroundfillfreeformgradient)

### `BackgroundType` { #BackgroundType }

Type (tgforge.types).

```python
BackgroundType = BackgroundTypeFill | BackgroundTypeWallpaper | BackgroundTypePattern | BackgroundTypeChatTheme
```

This object describes the type of a background. Currently, it can be one of

- [`BackgroundTypeFill`](#BackgroundTypeFill)
- [`BackgroundTypeWallpaper`](#BackgroundTypeWallpaper)
- [`BackgroundTypePattern`](#BackgroundTypePattern)
- [`BackgroundTypeChatTheme`](#BackgroundTypeChatTheme)

[Bot API docs](https://core.telegram.org/bots/api#backgroundtype)

### `BackgroundTypeFill` { #BackgroundTypeFill }

Type (tgforge.types).

```python
class BackgroundTypeFill
BackgroundTypeFill(
    *,
    fill: BackgroundFillSolid | BackgroundFillGradient | BackgroundFillFreeformGradient,
    dark_theme_dimming: int,
)
```

The background is automatically filled based on the selected colors.

[Bot API docs](https://core.telegram.org/bots/api#backgroundtypefill)

### `BackgroundTypeWallpaper` { #BackgroundTypeWallpaper }

Type (tgforge.types).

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

The background is a wallpaper in the JPEG format.

[Bot API docs](https://core.telegram.org/bots/api#backgroundtypewallpaper)

### `BackgroundTypePattern` { #BackgroundTypePattern }

Type (tgforge.types).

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

The background is a .PNG or .TGV (gzipped subset of SVG with MIME type “application/x-tgwallpattern”) pattern to be combined with the background fill chosen by the user.

[Bot API docs](https://core.telegram.org/bots/api#backgroundtypepattern)

### `BackgroundTypeChatTheme` { #BackgroundTypeChatTheme }

Type (tgforge.types).

```python
class BackgroundTypeChatTheme
BackgroundTypeChatTheme(*, theme_name: str)
```

The background is taken directly from a built-in chat theme.

[Bot API docs](https://core.telegram.org/bots/api#backgroundtypechattheme)

### `ChatBackground` { #ChatBackground }

Type (tgforge.types).

```python
class ChatBackground
ChatBackground(*, type: BackgroundTypeFill | BackgroundTypeWallpaper | BackgroundTypePattern | BackgroundTypeChatTheme)
```

This object represents a chat background.

[Bot API docs](https://core.telegram.org/bots/api#chatbackground)

### `ChecklistTasksDone` { #ChecklistTasksDone }

Type (tgforge.types).

```python
class ChecklistTasksDone
ChecklistTasksDone(
    *,
    checklist_message: Message | None = None,
    marked_as_done_task_ids: list[int] | None = None,
    marked_as_not_done_task_ids: list[int] | None = None,
)
```

Describes a service message about checklist tasks marked as done or not done.

[Bot API docs](https://core.telegram.org/bots/api#checklisttasksdone)

### `ChecklistTasksAdded` { #ChecklistTasksAdded }

Type (tgforge.types).

```python
class ChecklistTasksAdded
ChecklistTasksAdded(*, checklist_message: Message | None = None, tasks: list[ChecklistTask])
```

Describes a service message about tasks added to a checklist.

[Bot API docs](https://core.telegram.org/bots/api#checklisttasksadded)

### `CommunityChatAdded` { #CommunityChatAdded }

Type (tgforge.types).

```python
class CommunityChatAdded
CommunityChatAdded(*, community: Community)
```

Describes a service message about a chat or a bot being added to a community.

[Bot API docs](https://core.telegram.org/bots/api#communitychatadded)

### `CommunityChatJoined` { #CommunityChatJoined }

Type (tgforge.types).

```python
class CommunityChatJoined
CommunityChatJoined(*, community: Community)
```

Describes a service message about a chat being joined by a user from a community.

[Bot API docs](https://core.telegram.org/bots/api#communitychatjoined)

### `CommunityChatRemoved` { #CommunityChatRemoved }

Type (tgforge.types).

```python
class CommunityChatRemoved
CommunityChatRemoved()
```

Describes a service message about a chat or a bot being removed from a community. Currently holds no information.

[Bot API docs](https://core.telegram.org/bots/api#communitychatremoved)

### `ForumTopicCreated` { #ForumTopicCreated }

Type (tgforge.types).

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

This object represents a service message about a new forum topic created in the chat.

[Bot API docs](https://core.telegram.org/bots/api#forumtopiccreated)

### `ForumTopicClosed` { #ForumTopicClosed }

Type (tgforge.types).

```python
class ForumTopicClosed
ForumTopicClosed()
```

This object represents a service message about a forum topic closed in the chat. Currently holds no information.

[Bot API docs](https://core.telegram.org/bots/api#forumtopicclosed)

### `ForumTopicEdited` { #ForumTopicEdited }

Type (tgforge.types).

```python
class ForumTopicEdited
ForumTopicEdited(*, name: str | None = None, icon_custom_emoji_id: str | None = None)
```

This object represents a service message about an edited forum topic.

[Bot API docs](https://core.telegram.org/bots/api#forumtopicedited)

### `ForumTopicReopened` { #ForumTopicReopened }

Type (tgforge.types).

```python
class ForumTopicReopened
ForumTopicReopened()
```

This object represents a service message about a forum topic reopened in the chat. Currently holds no information.

[Bot API docs](https://core.telegram.org/bots/api#forumtopicreopened)

### `GeneralForumTopicHidden` { #GeneralForumTopicHidden }

Type (tgforge.types).

```python
class GeneralForumTopicHidden
GeneralForumTopicHidden()
```

This object represents a service message about the General forum topic hidden in the chat. Currently holds no information.

[Bot API docs](https://core.telegram.org/bots/api#generalforumtopichidden)

### `GeneralForumTopicUnhidden` { #GeneralForumTopicUnhidden }

Type (tgforge.types).

```python
class GeneralForumTopicUnhidden
GeneralForumTopicUnhidden()
```

This object represents a service message about the General forum topic unhidden in the chat. Currently holds no information.

[Bot API docs](https://core.telegram.org/bots/api#generalforumtopicunhidden)

### `SharedUser` { #SharedUser }

Type (tgforge.types).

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

This object contains information about a user that was shared with the bot using a KeyboardButtonRequestUsers button.

[Bot API docs](https://core.telegram.org/bots/api#shareduser)

### `UsersShared` { #UsersShared }

Type (tgforge.types).

```python
class UsersShared
UsersShared(*, request_id: int, users: list[SharedUser])
```

This object contains information about the users whose identifiers were shared with the bot using a KeyboardButtonRequestUsers button.

[Bot API docs](https://core.telegram.org/bots/api#usersshared)

### `ChatShared` { #ChatShared }

Type (tgforge.types).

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

This object contains information about a chat that was shared with the bot using a KeyboardButtonRequestChat button.

[Bot API docs](https://core.telegram.org/bots/api#chatshared)

### `WriteAccessAllowed` { #WriteAccessAllowed }

Type (tgforge.types).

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

This object represents a service message about a user allowing a bot to write messages after adding it to the attachment menu, launching a Web App from a link, or accepting an explicit request from a Web App sent by the method requestWriteAccess, or about a user being invited to the private chat with the bot by the owner of the bot.

[Bot API docs](https://core.telegram.org/bots/api#writeaccessallowed)

### `VideoChatScheduled` { #VideoChatScheduled }

Type (tgforge.types).

```python
class VideoChatScheduled
VideoChatScheduled(*, start_date: int)
```

This object represents a service message about a video chat scheduled in the chat.

[Bot API docs](https://core.telegram.org/bots/api#videochatscheduled)

### `VideoChatStarted` { #VideoChatStarted }

Type (tgforge.types).

```python
class VideoChatStarted
VideoChatStarted()
```

This object represents a service message about a video chat started in the chat. Currently holds no information.

[Bot API docs](https://core.telegram.org/bots/api#videochatstarted)

### `VideoChatEnded` { #VideoChatEnded }

Type (tgforge.types).

```python
class VideoChatEnded
VideoChatEnded(*, duration: int)
```

This object represents a service message about a video chat ended in the chat.

[Bot API docs](https://core.telegram.org/bots/api#videochatended)

### `VideoChatParticipantsInvited` { #VideoChatParticipantsInvited }

Type (tgforge.types).

```python
class VideoChatParticipantsInvited
VideoChatParticipantsInvited(*, users: list[User])
```

This object represents a service message about new members invited to a video chat.

[Bot API docs](https://core.telegram.org/bots/api#videochatparticipantsinvited)

### `PaidMessagePriceChanged` { #PaidMessagePriceChanged }

Type (tgforge.types).

```python
class PaidMessagePriceChanged
PaidMessagePriceChanged(*, paid_message_star_count: int)
```

Describes a service message about a change in the price of paid messages within a chat.

[Bot API docs](https://core.telegram.org/bots/api#paidmessagepricechanged)

### `DirectMessagePriceChanged` { #DirectMessagePriceChanged }

Type (tgforge.types).

```python
class DirectMessagePriceChanged
DirectMessagePriceChanged(*, are_direct_messages_enabled: bool, direct_message_star_count: int | None = None)
```

Describes a service message about a change in the price of direct messages sent to a channel chat.

[Bot API docs](https://core.telegram.org/bots/api#directmessagepricechanged)

### `SuggestedPostApproved` { #SuggestedPostApproved }

Type (tgforge.types).

```python
class SuggestedPostApproved
SuggestedPostApproved(
    *,
    suggested_post_message: Message | None = None,
    price: SuggestedPostPrice | None = None,
    send_date: int,
)
```

Describes a service message about the approval of a suggested post.

[Bot API docs](https://core.telegram.org/bots/api#suggestedpostapproved)

### `SuggestedPostApprovalFailed` { #SuggestedPostApprovalFailed }

Type (tgforge.types).

```python
class SuggestedPostApprovalFailed
SuggestedPostApprovalFailed(*, suggested_post_message: Message | None = None, price: SuggestedPostPrice)
```

Describes a service message about the failed approval of a suggested post. Currently, only caused by insufficient user funds at the time of approval.

[Bot API docs](https://core.telegram.org/bots/api#suggestedpostapprovalfailed)

### `SuggestedPostDeclined` { #SuggestedPostDeclined }

Type (tgforge.types).

```python
class SuggestedPostDeclined
SuggestedPostDeclined(*, suggested_post_message: Message | None = None, comment: str | None = None)
```

Describes a service message about the rejection of a suggested post.

[Bot API docs](https://core.telegram.org/bots/api#suggestedpostdeclined)

### `SuggestedPostPaid` { #SuggestedPostPaid }

Type (tgforge.types).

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

Describes a service message about a successful payment for a suggested post.

[Bot API docs](https://core.telegram.org/bots/api#suggestedpostpaid)

### `SuggestedPostRefunded` { #SuggestedPostRefunded }

Type (tgforge.types).

```python
class SuggestedPostRefunded
SuggestedPostRefunded(
    *,
    suggested_post_message: Message | None = None,
    reason: Literal['post_deleted', 'payment_refunded'] | str,
)
```

Describes a service message about a payment refund for a suggested post.

[Bot API docs](https://core.telegram.org/bots/api#suggestedpostrefunded)

### `PaidMessagesWaived` { #PaidMessagesWaived }

Type (tgforge.types).

```python
class PaidMessagesWaived
PaidMessagesWaived()
```

Describes a service message about the sender of the message using a link of the other user, which allows sending messages to the user without paying Telegram Stars. Currently holds no information.

[Bot API docs](https://core.telegram.org/bots/api#paidmessageswaived)

### `TonWalletTransfer` { #TonWalletTransfer }

Type (tgforge.types).

```python
class TonWalletTransfer
TonWalletTransfer(*, transaction_id: str, peer_address: str, amount: str, comment: str | None = None)
```

Describes a service message about a transfer with a TON wallet.

[Bot API docs](https://core.telegram.org/bots/api#tonwallettransfer)

### `GiveawayCreated` { #GiveawayCreated }

Type (tgforge.types).

```python
class GiveawayCreated
GiveawayCreated(*, prize_star_count: int | None = None)
```

This object represents a service message about the creation of a scheduled giveaway.

[Bot API docs](https://core.telegram.org/bots/api#giveawaycreated)

### `Giveaway` { #Giveaway }

Type (tgforge.types).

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

This object represents a message about a scheduled giveaway.

[Bot API docs](https://core.telegram.org/bots/api#giveaway)

### `GiveawayWinners` { #GiveawayWinners }

Type (tgforge.types).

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

This object represents a message about the completion of a giveaway with public winners.

[Bot API docs](https://core.telegram.org/bots/api#giveawaywinners)

### `GiveawayCompleted` { #GiveawayCompleted }

Type (tgforge.types).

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

This object represents a service message about the completion of a giveaway without public winners.

[Bot API docs](https://core.telegram.org/bots/api#giveawaycompleted)

### `LinkPreviewOptions` { #LinkPreviewOptions }

Type (tgforge.types).

```python
class LinkPreviewOptions
LinkPreviewOptions(
    *,
    is_disabled: bool | None = None,
    url: str | None = None,
    prefer_small_media: bool | None = None,
    prefer_large_media: bool | None = None,
    show_above_text: bool | None = None,
)
```

Describes the options used for link preview generation.

[Bot API docs](https://core.telegram.org/bots/api#linkpreviewoptions)

### `SuggestedPostPrice` { #SuggestedPostPrice }

Type (tgforge.types).

```python
class SuggestedPostPrice
SuggestedPostPrice(*, currency: Literal['XTR', 'TON'] | str, amount: int)
```

Describes the price of a suggested post.

[Bot API docs](https://core.telegram.org/bots/api#suggestedpostprice)

### `SuggestedPostInfo` { #SuggestedPostInfo }

Type (tgforge.types).

```python
class SuggestedPostInfo
SuggestedPostInfo(
    *,
    state: Literal['pending', 'approved', 'declined'] | str,
    price: SuggestedPostPrice | None = None,
    send_date: int | None = None,
)
```

Contains information about a suggested post.

[Bot API docs](https://core.telegram.org/bots/api#suggestedpostinfo)

### `SuggestedPostParameters` { #SuggestedPostParameters }

Type (tgforge.types).

```python
class SuggestedPostParameters
SuggestedPostParameters(*, price: SuggestedPostPrice | None = None, send_date: int | None = None)
```

Contains parameters of a post that is being suggested by the bot.

[Bot API docs](https://core.telegram.org/bots/api#suggestedpostparameters)

### `DirectMessagesTopic` { #DirectMessagesTopic }

Type (tgforge.types).

```python
class DirectMessagesTopic
DirectMessagesTopic(*, topic_id: int, user: User | None = None)
```

Describes a topic of a direct messages chat.

[Bot API docs](https://core.telegram.org/bots/api#directmessagestopic)

### `UserProfilePhotos` { #UserProfilePhotos }

Type (tgforge.types).

```python
class UserProfilePhotos
UserProfilePhotos(*, total_count: int, photos: list[list[PhotoSize]])
```

This object represents a user's profile pictures.

[Bot API docs](https://core.telegram.org/bots/api#userprofilephotos)

### `UserProfileAudios` { #UserProfileAudios }

Type (tgforge.types).

```python
class UserProfileAudios
UserProfileAudios(*, total_count: int, audios: list[Audio])
```

This object represents the audios displayed on a user's profile.

[Bot API docs](https://core.telegram.org/bots/api#userprofileaudios)

### `File` { #File }

Type (tgforge.types).

```python
class File
File(*, file_id: str, file_unique_id: str, file_size: int | None = None, file_path: str | None = None)
```

This object represents a file ready to be downloaded. The file can be downloaded via the link <https://api.telegram.org/file/bot>&lt;token>/&lt;file_path>. It is guaranteed that the link will be valid for at least 1 hour. When the link expires, a new one can be requested by calling getFile.

The maximum file size to download is 20 MB

[Bot API docs](https://core.telegram.org/bots/api#file)

### `WebAppInfo` { #WebAppInfo }

Type (tgforge.types).

```python
class WebAppInfo
WebAppInfo(*, url: str)
```

Describes a Web App.

[Bot API docs](https://core.telegram.org/bots/api#webappinfo)

### `ReplyKeyboardMarkup` { #ReplyKeyboardMarkup }

Type (tgforge.types).

```python
class ReplyKeyboardMarkup
ReplyKeyboardMarkup(
    *,
    keyboard: list[list[KeyboardButton]],
    is_persistent: bool | None = None,
    resize_keyboard: bool | None = None,
    one_time_keyboard: bool | None = None,
    input_field_placeholder: str | None = None,
    selective: bool | None = None,
    force_reply: bool | None = None,
)
```

This object represents a custom keyboard with reply options (see Introduction to bots for details and examples). Not supported in channels and for messages sent on behalf of a business account.

[Bot API docs](https://core.telegram.org/bots/api#replykeyboardmarkup)

### `KeyboardButton` { #KeyboardButton }

Type (tgforge.types).

```python
class KeyboardButton
KeyboardButton(
    *,
    text: str,
    icon_custom_emoji_id: str | None = None,
    style: Literal['danger', 'success', 'primary'] | str | None = None,
    request_users: KeyboardButtonRequestUsers | None = None,
    request_chat: KeyboardButtonRequestChat | None = None,
    request_managed_bot: KeyboardButtonRequestManagedBot | None = None,
    request_contact: bool | None = None,
    request_location: bool | None = None,
    request_poll: KeyboardButtonPollType | None = None,
    web_app: WebAppInfo | None = None,
)
```

This object represents one button of the reply keyboard. At most one of the fields other than text, icon_custom_emoji_id, and style must be used to specify the type of the button. For simple text buttons, String can be used instead of this object to specify the button text.

[Bot API docs](https://core.telegram.org/bots/api#keyboardbutton)

### `KeyboardButtonRequestUsers` { #KeyboardButtonRequestUsers }

Type (tgforge.types).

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

This object defines the criteria used to request suitable users. Information about the selected users will be shared with the bot when the corresponding button is pressed. More about requesting users »

[Bot API docs](https://core.telegram.org/bots/api#keyboardbuttonrequestusers)

### `KeyboardButtonRequestChat` { #KeyboardButtonRequestChat }

Type (tgforge.types).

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

This object defines the criteria used to request a suitable chat. Information about the selected chat will be shared with the bot when the corresponding button is pressed. The bot will be granted the requested rights in the chat if appropriate. More about requesting chats ».

[Bot API docs](https://core.telegram.org/bots/api#keyboardbuttonrequestchat)

### `KeyboardButtonRequestManagedBot` { #KeyboardButtonRequestManagedBot }

Type (tgforge.types).

```python
class KeyboardButtonRequestManagedBot
KeyboardButtonRequestManagedBot(
    *,
    request_id: int,
    suggested_name: str | None = None,
    suggested_username: str | None = None,
)
```

This object defines the parameters for the creation of a managed bot. Information about the created bot will be shared with the bot using the update managed_bot and a Message with the field managed_bot_created.

[Bot API docs](https://core.telegram.org/bots/api#keyboardbuttonrequestmanagedbot)

### `KeyboardButtonPollType` { #KeyboardButtonPollType }

Type (tgforge.types).

```python
class KeyboardButtonPollType
KeyboardButtonPollType(*, type: str | None = None)
```

This object represents the type of a poll, which is allowed to be created and sent when the corresponding button is pressed.

[Bot API docs](https://core.telegram.org/bots/api#keyboardbuttonpolltype)

### `ReplyKeyboardRemove` { #ReplyKeyboardRemove }

Type (tgforge.types).

```python
class ReplyKeyboardRemove
ReplyKeyboardRemove(*, remove_keyboard: Literal[True], selective: bool | None = None)
```

Upon receiving a message with this object, Telegram clients will remove the current custom keyboard and display the default letter-keyboard. By default, custom keyboards are displayed until a new keyboard is sent by a bot. An exception is made for one-time keyboards that are hidden immediately after the user presses a button (see ReplyKeyboardMarkup). Not supported in channels and for messages sent on behalf of a business account.

[Bot API docs](https://core.telegram.org/bots/api#replykeyboardremove)

### `InlineKeyboardMarkup` { #InlineKeyboardMarkup }

Type (tgforge.types).

```python
class InlineKeyboardMarkup
InlineKeyboardMarkup(*, inline_keyboard: list[list[InlineKeyboardButton]], force_reply: bool | None = None)
```

This object represents an inline keyboard that appears right next to the message it belongs to.

[Bot API docs](https://core.telegram.org/bots/api#inlinekeyboardmarkup)

### `InlineKeyboardButton` { #InlineKeyboardButton }

Type (tgforge.types).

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

This object represents one button of an inline keyboard. Exactly one of the fields other than text, icon_custom_emoji_id, and style must be used to specify the type of the button.

[Bot API docs](https://core.telegram.org/bots/api#inlinekeyboardbutton)

### `LoginUrl` { #LoginUrl }

Type (tgforge.types).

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

This object represents a parameter of the inline keyboard button used to automatically authorize a user. It serves as a great replacement for the Telegram Login Widget when the user is coming from Telegram. All the user needs to do is tap/click a button and confirm that they want to log in:

Sample bot: @DiscussBot

[Bot API docs](https://core.telegram.org/bots/api#loginurl)

### `SwitchInlineQueryChosenChat` { #SwitchInlineQueryChosenChat }

Type (tgforge.types).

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

This object represents an inline button that switches the current user to inline mode in a chosen chat, with an optional default inline query.

[Bot API docs](https://core.telegram.org/bots/api#switchinlinequerychosenchat)

### `CopyTextButton` { #CopyTextButton }

Type (tgforge.types).

```python
class CopyTextButton
CopyTextButton(*, text: str)
```

This object represents an inline keyboard button that copies specified text to the clipboard.

[Bot API docs](https://core.telegram.org/bots/api#copytextbutton)

### `DisabledButton` { #DisabledButton }

Type (tgforge.types).

```python
class DisabledButton
DisabledButton()
```

This object represents a disabled button which does nothing. Currently holds no information.

[Bot API docs](https://core.telegram.org/bots/api#disabledbutton)

### `CallbackQuery` { #CallbackQuery }

Type (tgforge.types).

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

This object represents an incoming callback query from a callback button in an inline keyboard or in a rich message. If the button that originated the query belongs to a message sent by the bot, the field message will be present, unless the field inline_message_id is used instead as specified by the parameter callback_query_mode of the method setMySettings. If the button belongs to a message sent via the bot (in inline mode), the field inline_message_id will be present. Exactly one of the fields data or game_short_name will be present.

NOTE: After the user presses a callback button, Telegram clients will display a progress bar until you call answerCallbackQuery. It is, therefore, necessary to react by calling answerCallbackQuery even if no notification to the user is needed (e.g., without specifying any of the optional parameters).

[Bot API docs](https://core.telegram.org/bots/api#callbackquery)

### `WidgetQueryType` { #WidgetQueryType }

Type (tgforge.types).

```python
WidgetQueryType = WidgetQueryTypeData | WidgetQueryTypeSignData | WidgetQueryTypeSentTransaction
```

This object describes the type of a query from a widget. Currently, it can be one of

- [`WidgetQueryTypeData`](#WidgetQueryTypeData)
- [`WidgetQueryTypeSignData`](#WidgetQueryTypeSignData)
- [`WidgetQueryTypeSentTransaction`](#WidgetQueryTypeSentTransaction)

[Bot API docs](https://core.telegram.org/bots/api#widgetquerytype)

### `WidgetQueryTypeData` { #WidgetQueryTypeData }

Type (tgforge.types).

```python
class WidgetQueryTypeData
WidgetQueryTypeData(*, wallet_card: TonWalletCard | None = None)
```

The query contains data for the bot.

[Bot API docs](https://core.telegram.org/bots/api#widgetquerytypedata)

### `WidgetQueryTypeSignData` { #WidgetQueryTypeSignData }

Type (tgforge.types).

```python
class WidgetQueryTypeSignData
WidgetQueryTypeSignData(*, wallet: WidgetQueryWallet, sign_data: str)
```

The query contains data signed by a TON wallet of the user who sent the query. The data is signed for the domain bot&lt;bot_id>, where &lt;bot_id> is the identifier of the bot.

[Bot API docs](https://core.telegram.org/bots/api#widgetquerytypesigndata)

### `WidgetQueryTypeSentTransaction` { #WidgetQueryTypeSentTransaction }

Type (tgforge.types).

```python
class WidgetQueryTypeSentTransaction
WidgetQueryTypeSentTransaction(*, wallet: WidgetQueryWallet, msg_hash: str)
```

The query notifies the bot about a transaction sent from a TON wallet of the user who sent the query.

[Bot API docs](https://core.telegram.org/bots/api#widgetquerytypesenttransaction)

### `WidgetQueryWallet` { #WidgetQueryWallet }

Type (tgforge.types).

```python
class WidgetQueryWallet
WidgetQueryWallet(*, address: str, amount: str, public_key: str | None = None, state_init: str | None = None)
```

This object describes a TON wallet of the user, which is used in a query from a widget.

[Bot API docs](https://core.telegram.org/bots/api#widgetquerywallet)

### `WidgetQuery` { #WidgetQuery }

Type (tgforge.types).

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

This object represents an incoming query from a widget in a message sent by the bot or via the bot. Use answerWidgetQuery to answer the query. Each user can send at most 5 queries per 5 seconds to the bot from all its widgets.

[Bot API docs](https://core.telegram.org/bots/api#widgetquery)

### `SharedWidgetQuery` { #SharedWidgetQuery }

Type (tgforge.types).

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

This object represents an incoming query from a forwarded message with a shared widget created by the bot. Use answerWidgetQuery to answer the query. Each user can send at most 5 queries per 5 seconds to the bot from all its widgets.

[Bot API docs](https://core.telegram.org/bots/api#sharedwidgetquery)

### `ForceReply` { #ForceReply }

Type (tgforge.types).

```python
class ForceReply
ForceReply(*, force_reply: Literal[True], input_field_placeholder: str | None = None, selective: bool | None = None)
```

Upon receiving a message with this object, Telegram clients will display a reply interface to the user (act as if the user has selected the bot's message and tapped 'Reply'). This can be extremely useful if you want to create user-friendly step-by-step interfaces without having to sacrifice privacy mode. Not supported in channels and for messages sent on behalf of a business account.

Example: A poll bot for groups runs in privacy mode (only receives commands, replies to its messages and mentions). There could be two ways to create a new poll:

- Explain to the user how to send a command with parameters (e.g. /newpoll question answer1 answer2). May be appealing for hardcore users but lacks modern-day polish.
- Guide the user through a step-by-step process. 'Please send me your question', 'Cool, now let's add the first answer option', 'Great. Keep adding answer options, then send /done when you're ready'.

The last option is definitely more attractive. And if you use ForceReply in your bot's questions, it will receive the user's answers even if it only receives replies, commands and mentions - without any extra work for the user.

[Bot API docs](https://core.telegram.org/bots/api#forcereply)

### `Community` { #Community }

Type (tgforge.types).

```python
class Community
Community(*, id: int, name: str)
```

Represents a community (a group of chats).

[Bot API docs](https://core.telegram.org/bots/api#community)

### `ChatPhoto` { #ChatPhoto }

Type (tgforge.types).

```python
class ChatPhoto
ChatPhoto(*, small_file_id: str, small_file_unique_id: str, big_file_id: str, big_file_unique_id: str)
```

This object represents a chat photo.

[Bot API docs](https://core.telegram.org/bots/api#chatphoto)

### `ChatInviteLink` { #ChatInviteLink }

Type (tgforge.types).

```python
class ChatInviteLink
ChatInviteLink(
    *,
    invite_link: str,
    creator: User,
    creates_join_request: bool,
    is_primary: bool,
    is_revoked: bool,
    name: str | None = None,
    expire_date: int | None = None,
    member_limit: int | None = None,
    pending_join_request_count: int | None = None,
    subscription_period: int | None = None,
    subscription_price: int | None = None,
)
```

Represents an invite link for a chat.

[Bot API docs](https://core.telegram.org/bots/api#chatinvitelink)

### `ChatAdministratorRights` { #ChatAdministratorRights }

Type (tgforge.types).

```python
class ChatAdministratorRights
ChatAdministratorRights(
    *,
    is_anonymous: bool,
    can_manage_chat: bool,
    can_delete_messages: bool,
    can_manage_video_chats: bool,
    can_restrict_members: bool,
    can_promote_members: bool,
    can_change_info: bool,
    can_invite_users: bool,
    can_post_stories: bool,
    can_edit_stories: bool,
    can_delete_stories: bool,
    can_post_messages: bool | None = None,
    can_edit_messages: bool | None = None,
    can_pin_messages: bool | None = None,
    can_manage_topics: bool | None = None,
    can_manage_direct_messages: bool | None = None,
    can_manage_tags: bool | None = None,
    can_send_welcome_messages: bool,
)
```

Represents the rights of an administrator in a chat.

[Bot API docs](https://core.telegram.org/bots/api#chatadministratorrights)

### `ChatMemberUpdated` { #ChatMemberUpdated }

Type (tgforge.types).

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

This object represents changes in the status of a chat member.

[Bot API docs](https://core.telegram.org/bots/api#chatmemberupdated)

### `ChatMember` { #ChatMember }

Type (tgforge.types).

```python
ChatMember = (
    ChatMemberOwner
    | ChatMemberAdministrator
    | ChatMemberMember
    | ChatMemberRestricted
    | ChatMemberLeft
    | ChatMemberBanned
)
```

This object contains information about one member of a chat. Currently, the following 6 types of chat members are supported:

- [`ChatMemberOwner`](#ChatMemberOwner)
- [`ChatMemberAdministrator`](#ChatMemberAdministrator)
- [`ChatMemberMember`](#ChatMemberMember)
- [`ChatMemberRestricted`](#ChatMemberRestricted)
- [`ChatMemberLeft`](#ChatMemberLeft)
- [`ChatMemberBanned`](#ChatMemberBanned)

[Bot API docs](https://core.telegram.org/bots/api#chatmember)

### `ChatMemberOwner` { #ChatMemberOwner }

Type (tgforge.types).

```python
class ChatMemberOwner
ChatMemberOwner(*, user: User, is_anonymous: bool, custom_title: str | None = None)
```

Represents a chat member that owns the chat and has all administrator privileges.

[Bot API docs](https://core.telegram.org/bots/api#chatmemberowner)

### `ChatMemberAdministrator` { #ChatMemberAdministrator }

Type (tgforge.types).

```python
class ChatMemberAdministrator
ChatMemberAdministrator(
    *,
    user: User,
    can_be_edited: bool,
    is_anonymous: bool,
    can_manage_chat: bool,
    can_delete_messages: bool,
    can_manage_video_chats: bool,
    can_restrict_members: bool,
    can_promote_members: bool,
    can_change_info: bool,
    can_invite_users: bool,
    can_post_stories: bool,
    can_edit_stories: bool,
    can_delete_stories: bool,
    can_post_messages: bool | None = None,
    can_edit_messages: bool | None = None,
    can_pin_messages: bool | None = None,
    can_manage_topics: bool | None = None,
    can_manage_direct_messages: bool | None = None,
    can_manage_tags: bool | None = None,
    can_send_welcome_messages: bool,
    custom_title: str | None = None,
)
```

Represents a chat member that has some additional privileges.

[Bot API docs](https://core.telegram.org/bots/api#chatmemberadministrator)

### `ChatMemberMember` { #ChatMemberMember }

Type (tgforge.types).

```python
class ChatMemberMember
ChatMemberMember(*, tag: str | None = None, user: User, until_date: int | None = None)
```

Represents a chat member that has no additional privileges or restrictions.

[Bot API docs](https://core.telegram.org/bots/api#chatmembermember)

### `ChatMemberRestricted` { #ChatMemberRestricted }

Type (tgforge.types).

```python
class ChatMemberRestricted
ChatMemberRestricted(
    *,
    tag: str | None = None,
    user: User,
    is_member: bool,
    can_send_messages: bool,
    can_send_audios: bool,
    can_send_documents: bool,
    can_send_photos: bool,
    can_send_videos: bool,
    can_send_video_notes: bool,
    can_send_voice_notes: bool,
    can_send_polls: bool,
    can_send_other_messages: bool,
    can_add_web_page_previews: bool,
    can_react_to_messages: bool,
    can_edit_tag: bool,
    can_change_info: bool,
    can_invite_users: bool,
    can_pin_messages: bool,
    can_manage_topics: bool,
    until_date: int,
)
```

Represents a chat member that is under certain restrictions in the chat. Supergroups only.

[Bot API docs](https://core.telegram.org/bots/api#chatmemberrestricted)

### `ChatMemberLeft` { #ChatMemberLeft }

Type (tgforge.types).

```python
class ChatMemberLeft
ChatMemberLeft(*, user: User)
```

Represents a chat member that isn't currently a member of the chat, but may join it themselves.

[Bot API docs](https://core.telegram.org/bots/api#chatmemberleft)

### `ChatMemberBanned` { #ChatMemberBanned }

Type (tgforge.types).

```python
class ChatMemberBanned
ChatMemberBanned(*, user: User, until_date: int)
```

Represents a chat member that was banned in the chat and can't return to the chat or view chat messages.

[Bot API docs](https://core.telegram.org/bots/api#chatmemberbanned)

### `ChatJoinRequest` { #ChatJoinRequest }

Type (tgforge.types).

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

Represents a join request sent to a chat.

[Bot API docs](https://core.telegram.org/bots/api#chatjoinrequest)

### `ChatPermissions` { #ChatPermissions }

Type (tgforge.types).

```python
class ChatPermissions
ChatPermissions(
    *,
    can_send_messages: bool | None = None,
    can_send_audios: bool | None = None,
    can_send_documents: bool | None = None,
    can_send_photos: bool | None = None,
    can_send_videos: bool | None = None,
    can_send_video_notes: bool | None = None,
    can_send_voice_notes: bool | None = None,
    can_send_polls: bool | None = None,
    can_send_other_messages: bool | None = None,
    can_add_web_page_previews: bool | None = None,
    can_react_to_messages: bool | None = None,
    can_edit_tag: bool | None = None,
    can_change_info: bool | None = None,
    can_invite_users: bool | None = None,
    can_pin_messages: bool | None = None,
    can_manage_topics: bool | None = None,
)
```

Describes actions that a non-administrator user is allowed to take in a chat.

[Bot API docs](https://core.telegram.org/bots/api#chatpermissions)

### `Birthdate` { #Birthdate }

Type (tgforge.types).

```python
class Birthdate
Birthdate(*, day: int, month: int, year: int | None = None)
```

Describes the birthdate of a user.

[Bot API docs](https://core.telegram.org/bots/api#birthdate)

### `BusinessIntro` { #BusinessIntro }

Type (tgforge.types).

```python
class BusinessIntro
BusinessIntro(*, title: str | None = None, message: str | None = None, sticker: Sticker | None = None)
```

Contains information about the start page settings of a Telegram Business account.

[Bot API docs](https://core.telegram.org/bots/api#businessintro)

### `BusinessLocation` { #BusinessLocation }

Type (tgforge.types).

```python
class BusinessLocation
BusinessLocation(*, address: str, location: Location | None = None)
```

Contains information about the location of a Telegram Business account.

[Bot API docs](https://core.telegram.org/bots/api#businesslocation)

### `BusinessOpeningHoursInterval` { #BusinessOpeningHoursInterval }

Type (tgforge.types).

```python
class BusinessOpeningHoursInterval
BusinessOpeningHoursInterval(*, opening_minute: int, closing_minute: int)
```

Describes an interval of time during which a business is open.

[Bot API docs](https://core.telegram.org/bots/api#businessopeninghoursinterval)

### `BusinessOpeningHours` { #BusinessOpeningHours }

Type (tgforge.types).

```python
class BusinessOpeningHours
BusinessOpeningHours(*, time_zone_name: str, opening_hours: list[BusinessOpeningHoursInterval])
```

Describes the opening hours of a business.

[Bot API docs](https://core.telegram.org/bots/api#businessopeninghours)

### `UserRating` { #UserRating }

Type (tgforge.types).

```python
class UserRating
UserRating(*, level: int, rating: int, current_level_rating: int, next_level_rating: int | None = None)
```

This object describes the rating of a user based on their Telegram Star spending.

[Bot API docs](https://core.telegram.org/bots/api#userrating)

### `AreaPosition` { #AreaPosition }

Type (tgforge.types).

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

Describes the position of a rectangle area on a story media or a TON wallet card.

[Bot API docs](https://core.telegram.org/bots/api#areaposition)

### `TonNft` { #TonNft }

Type (tgforge.types).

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

This object represents an NFT in the TON blockchain.

[Bot API docs](https://core.telegram.org/bots/api#tonnft)

### `TonNftAttribute` { #TonNftAttribute }

Type (tgforge.types).

```python
class TonNftAttribute
TonNftAttribute(*, trait_type: str, value: str)
```

This object represents an attribute of an NFT in the TON blockchain.

[Bot API docs](https://core.telegram.org/bots/api#tonnftattribute)

### `TonWalletCardSticker` { #TonWalletCardSticker }

Type (tgforge.types).

```python
class TonWalletCardSticker
TonWalletCardSticker(*, position: AreaPosition, nft: TonNft)
```

This object describes a sticker on a TON wallet card.

[Bot API docs](https://core.telegram.org/bots/api#tonwalletcardsticker)

### `TonWalletCard` { #TonWalletCard }

Type (tgforge.types).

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

This object describes a TON wallet card, which is shown on the profile page of a user to everyone.

[Bot API docs](https://core.telegram.org/bots/api#tonwalletcard)

### `EmojiType` { #EmojiType }

Type (tgforge.types).

```python
EmojiType = EmojiTypeEmoji | EmojiTypeCustomEmoji
```

This object describes an emoji. Currently, it can be one of

- [`EmojiTypeEmoji`](#EmojiTypeEmoji)
- [`EmojiTypeCustomEmoji`](#EmojiTypeCustomEmoji)

[Bot API docs](https://core.telegram.org/bots/api#emojitype)

### `EmojiTypeEmoji` { #EmojiTypeEmoji }

Type (tgforge.types).

```python
class EmojiTypeEmoji
EmojiTypeEmoji(*, emoji: str)
```

A regular emoji.

[Bot API docs](https://core.telegram.org/bots/api#emojitypeemoji)

### `EmojiTypeCustomEmoji` { #EmojiTypeCustomEmoji }

Type (tgforge.types).

```python
class EmojiTypeCustomEmoji
EmojiTypeCustomEmoji(*, custom_emoji_id: str)
```

A custom emoji.

[Bot API docs](https://core.telegram.org/bots/api#emojitypecustomemoji)

### `ChatShareTheme` { #ChatShareTheme }

Type (tgforge.types).

```python
ChatShareTheme = ChatShareThemeEmoji | ChatShareThemeUniqueGift
```

This object describes the theme of the screen for sharing a link to a user or a chat. Currently, it can be one of

- [`ChatShareThemeEmoji`](#ChatShareThemeEmoji)
- [`ChatShareThemeUniqueGift`](#ChatShareThemeUniqueGift)

[Bot API docs](https://core.telegram.org/bots/api#chatsharetheme)

### `ChatShareThemeEmoji` { #ChatShareThemeEmoji }

Type (tgforge.types).

```python
class ChatShareThemeEmoji
ChatShareThemeEmoji(*, emojis: list[EmojiTypeEmoji | EmojiTypeCustomEmoji], background_backdrop_id: int | None = None)
```

The theme with emoji placed on a background.

[Bot API docs](https://core.telegram.org/bots/api#chatsharethemeemoji)

### `ChatShareThemeUniqueGift` { #ChatShareThemeUniqueGift }

Type (tgforge.types).

```python
class ChatShareThemeUniqueGift
ChatShareThemeUniqueGift(*, gift: UniqueGift)
```

The theme based on a unique gift owned by the user or the chat.

[Bot API docs](https://core.telegram.org/bots/api#chatsharethemeuniquegift)

### `ChatShareThemeBackdrops` { #ChatShareThemeBackdrops }

Type (tgforge.types).

```python
class ChatShareThemeBackdrops
ChatShareThemeBackdrops(*, backdrops: list[ChatShareThemeBackdrop])
```

This object contains a list of backdrops, which can be used as the background of a theme of the screen for sharing a link to a user or a chat.

[Bot API docs](https://core.telegram.org/bots/api#chatsharethemebackdrops)

### `ChatShareThemeBackdrop` { #ChatShareThemeBackdrop }

Type (tgforge.types).

```python
class ChatShareThemeBackdrop
ChatShareThemeBackdrop(*, id: int, name: str, colors: UniqueGiftBackdropColors)
```

This object describes a backdrop, which can be used as the background of a theme of the screen for sharing a link to a user or a chat.

[Bot API docs](https://core.telegram.org/bots/api#chatsharethemebackdrop)

### `LocationAddress` { #LocationAddress }

Type (tgforge.types).

```python
class LocationAddress
LocationAddress(*, country_code: str, state: str | None = None, city: str | None = None, street: str | None = None)
```

Describes the physical address of a location.

[Bot API docs](https://core.telegram.org/bots/api#locationaddress)

### `StoryAreaType` { #StoryAreaType }

Type (tgforge.types).

```python
StoryAreaType = (
    StoryAreaTypeLocation
    | StoryAreaTypeSuggestedReaction
    | StoryAreaTypeLink
    | StoryAreaTypeWeather
    | StoryAreaTypeUniqueGift
)
```

Describes the type of a clickable area on a story. Currently, it can be one of

- [`StoryAreaTypeLocation`](#StoryAreaTypeLocation)
- [`StoryAreaTypeSuggestedReaction`](#StoryAreaTypeSuggestedReaction)
- [`StoryAreaTypeLink`](#StoryAreaTypeLink)
- [`StoryAreaTypeWeather`](#StoryAreaTypeWeather)
- [`StoryAreaTypeUniqueGift`](#StoryAreaTypeUniqueGift)

[Bot API docs](https://core.telegram.org/bots/api#storyareatype)

### `StoryAreaTypeLocation` { #StoryAreaTypeLocation }

Type (tgforge.types).

```python
class StoryAreaTypeLocation
StoryAreaTypeLocation(*, latitude: float, longitude: float, address: LocationAddress | None = None)
```

Describes a story area pointing to a location. Currently, a story can have up to 10 location areas.

[Bot API docs](https://core.telegram.org/bots/api#storyareatypelocation)

### `StoryAreaTypeSuggestedReaction` { #StoryAreaTypeSuggestedReaction }

Type (tgforge.types).

```python
class StoryAreaTypeSuggestedReaction
StoryAreaTypeSuggestedReaction(
    *,
    reaction_type: ReactionTypeEmoji | ReactionTypeCustomEmoji | ReactionTypePaid,
    is_dark: bool | None = None,
    is_flipped: bool | None = None,
)
```

Describes a story area pointing to a suggested reaction. Currently, a story can have up to 5 suggested reaction areas.

[Bot API docs](https://core.telegram.org/bots/api#storyareatypesuggestedreaction)

### `StoryAreaTypeLink` { #StoryAreaTypeLink }

Type (tgforge.types).

```python
class StoryAreaTypeLink
StoryAreaTypeLink(*, url: str)
```

Describes a story area pointing to an HTTP or tg:// link. Currently, a story can have up to 3 link areas.

[Bot API docs](https://core.telegram.org/bots/api#storyareatypelink)

### `StoryAreaTypeWeather` { #StoryAreaTypeWeather }

Type (tgforge.types).

```python
class StoryAreaTypeWeather
StoryAreaTypeWeather(*, temperature: float, emoji: str, background_color: int)
```

Describes a story area containing weather information. Currently, a story can have up to 3 weather areas.

[Bot API docs](https://core.telegram.org/bots/api#storyareatypeweather)

### `StoryAreaTypeUniqueGift` { #StoryAreaTypeUniqueGift }

Type (tgforge.types).

```python
class StoryAreaTypeUniqueGift
StoryAreaTypeUniqueGift(*, name: str)
```

Describes a story area pointing to a unique gift. Currently, a story can have at most 1 unique gift area.

[Bot API docs](https://core.telegram.org/bots/api#storyareatypeuniquegift)

### `StoryArea` { #StoryArea }

Type (tgforge.types).

```python
class StoryArea
StoryArea(
    *,
    position: AreaPosition,
    type: StoryAreaTypeLocation | StoryAreaTypeSuggestedReaction | StoryAreaTypeLink | StoryAreaTypeWeather | StoryAreaTypeUniqueGift,
)
```

Describes a clickable area on a story media.

[Bot API docs](https://core.telegram.org/bots/api#storyarea)

### `ChatLocation` { #ChatLocation }

Type (tgforge.types).

```python
class ChatLocation
ChatLocation(*, location: Location, address: str)
```

Represents a location to which a chat is connected.

[Bot API docs](https://core.telegram.org/bots/api#chatlocation)

### `ReactionType` { #ReactionType }

Type (tgforge.types).

```python
ReactionType = ReactionTypeEmoji | ReactionTypeCustomEmoji | ReactionTypePaid
```

This object describes the type of a reaction. Currently, it can be one of

- [`ReactionTypeEmoji`](#ReactionTypeEmoji)
- [`ReactionTypeCustomEmoji`](#ReactionTypeCustomEmoji)
- [`ReactionTypePaid`](#ReactionTypePaid)

[Bot API docs](https://core.telegram.org/bots/api#reactiontype)

### `ReactionTypeEmoji` { #ReactionTypeEmoji }

Type (tgforge.types).

```python
class ReactionTypeEmoji
ReactionTypeEmoji(
    *,
    emoji: Literal['❤', '👍', '👎', '🔥', '🥰', '👏', '😁', '🤔', '🤯', '😱', '🤬', '😢', '🎉', '🤩', '🤮', '💩', '🙏', '👌', '🕊', '🤡', '🥱', '🥴', '😍', '🐳', '❤\u200d🔥', '🌚', '🌭', '💯', '🤣', '⚡', '🍌', '🏆', '💔', '🤨', '😐', '🍓', '🍾', '💋', '🖕', '😈', '😴', '😭', '🤓', '👻', '👨\u200d💻', '👀', '🎃', '🙈', '😇', '😨', '🤝', '✍', '🤗', '🫡', '🎅', '🎄', '☃', '💅', '🤪', '🗿', '🆒', '💘', '🙉', '🦄', '😘', '💊', '🙊', '😎', '👾', '🤷\u200d♂', '🤷', '🤷\u200d♀', '😡'] | str,
)
```

The reaction is based on an emoji.

[Bot API docs](https://core.telegram.org/bots/api#reactiontypeemoji)

### `ReactionTypeCustomEmoji` { #ReactionTypeCustomEmoji }

Type (tgforge.types).

```python
class ReactionTypeCustomEmoji
ReactionTypeCustomEmoji(*, custom_emoji_id: str)
```

The reaction is based on a custom emoji.

[Bot API docs](https://core.telegram.org/bots/api#reactiontypecustomemoji)

### `ReactionTypePaid` { #ReactionTypePaid }

Type (tgforge.types).

```python
class ReactionTypePaid
ReactionTypePaid()
```

The reaction is paid.

[Bot API docs](https://core.telegram.org/bots/api#reactiontypepaid)

### `ReactionCount` { #ReactionCount }

Type (tgforge.types).

```python
class ReactionCount
ReactionCount(*, type: ReactionTypeEmoji | ReactionTypeCustomEmoji | ReactionTypePaid, total_count: int)
```

Represents a reaction added to a message along with the number of times it was added.

[Bot API docs](https://core.telegram.org/bots/api#reactioncount)

### `MessageReactionUpdated` { #MessageReactionUpdated }

Type (tgforge.types).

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

This object represents a change of a reaction on a message performed by a user.

[Bot API docs](https://core.telegram.org/bots/api#messagereactionupdated)

### `MessageReactionCountUpdated` { #MessageReactionCountUpdated }

Type (tgforge.types).

```python
class MessageReactionCountUpdated
MessageReactionCountUpdated(*, chat: Chat, message_id: int, date: int, reactions: list[ReactionCount])
```

This object represents reaction changes on a message with anonymous reactions.

[Bot API docs](https://core.telegram.org/bots/api#messagereactioncountupdated)

### `ForumTopic` { #ForumTopic }

Type (tgforge.types).

```python
class ForumTopic
ForumTopic(
    *,
    message_thread_id: int,
    name: str,
    icon_color: int,
    icon_custom_emoji_id: str | None = None,
    is_name_implicit: Literal[True] | None = None,
)
```

This object represents a forum topic.

[Bot API docs](https://core.telegram.org/bots/api#forumtopic)

### `GiftBackground` { #GiftBackground }

Type (tgforge.types).

```python
class GiftBackground
GiftBackground(*, center_color: int, edge_color: int, text_color: int)
```

This object describes the background of a gift.

[Bot API docs](https://core.telegram.org/bots/api#giftbackground)

### `Gift` { #Gift }

Type (tgforge.types).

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

This object represents a gift that can be sent by the bot.

[Bot API docs](https://core.telegram.org/bots/api#gift)

### `Gifts` { #Gifts }

Type (tgforge.types).

```python
class Gifts
Gifts(*, gifts: list[Gift])
```

This object represents a list of gifts.

[Bot API docs](https://core.telegram.org/bots/api#gifts)

### `UniqueGiftModel` { #UniqueGiftModel }

Type (tgforge.types).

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

This object describes the model of a unique gift.

[Bot API docs](https://core.telegram.org/bots/api#uniquegiftmodel)

### `UniqueGiftSymbol` { #UniqueGiftSymbol }

Type (tgforge.types).

```python
class UniqueGiftSymbol
UniqueGiftSymbol(*, name: str, sticker: Sticker, rarity_per_mille: int)
```

This object describes the symbol shown on the pattern of a unique gift.

[Bot API docs](https://core.telegram.org/bots/api#uniquegiftsymbol)

### `UniqueGiftBackdropColors` { #UniqueGiftBackdropColors }

Type (tgforge.types).

```python
class UniqueGiftBackdropColors
UniqueGiftBackdropColors(*, center_color: int, edge_color: int, symbol_color: int, text_color: int)
```

This object describes the colors of the backdrop of a unique gift.

[Bot API docs](https://core.telegram.org/bots/api#uniquegiftbackdropcolors)

### `UniqueGiftBackdrop` { #UniqueGiftBackdrop }

Type (tgforge.types).

```python
class UniqueGiftBackdrop
UniqueGiftBackdrop(*, name: str, colors: UniqueGiftBackdropColors, rarity_per_mille: int)
```

This object describes the backdrop of a unique gift.

[Bot API docs](https://core.telegram.org/bots/api#uniquegiftbackdrop)

### `UniqueGiftColors` { #UniqueGiftColors }

Type (tgforge.types).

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

This object contains information about the color scheme for a user's name, message replies and link previews based on a unique gift.

[Bot API docs](https://core.telegram.org/bots/api#uniquegiftcolors)

### `UniqueGift` { #UniqueGift }

Type (tgforge.types).

```python
class UniqueGift
UniqueGift(
    *,
    gift_id: str,
    base_name: str,
    name: str,
    number: int,
    model: UniqueGiftModel,
    symbol: UniqueGiftSymbol,
    backdrop: UniqueGiftBackdrop,
    is_premium: Literal[True] | None = None,
    is_burned: Literal[True] | None = None,
    is_from_blockchain: Literal[True] | None = None,
    colors: UniqueGiftColors | None = None,
    publisher_chat: Chat | None = None,
)
```

This object describes a unique gift that was upgraded from a regular gift.

[Bot API docs](https://core.telegram.org/bots/api#uniquegift)

### `GiftInfo` { #GiftInfo }

Type (tgforge.types).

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

Describes a service message about a regular gift that was sent or received.

[Bot API docs](https://core.telegram.org/bots/api#giftinfo)

### `UniqueGiftInfo` { #UniqueGiftInfo }

Type (tgforge.types).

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

Describes a service message about a unique gift that was sent or received.

[Bot API docs](https://core.telegram.org/bots/api#uniquegiftinfo)

### `OwnedGift` { #OwnedGift }

Type (tgforge.types).

```python
OwnedGift = OwnedGiftRegular | OwnedGiftUnique
```

This object describes a gift received and owned by a user or a chat. Currently, it can be one of

- [`OwnedGiftRegular`](#OwnedGiftRegular)
- [`OwnedGiftUnique`](#OwnedGiftUnique)

[Bot API docs](https://core.telegram.org/bots/api#ownedgift)

### `OwnedGiftRegular` { #OwnedGiftRegular }

Type (tgforge.types).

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

Describes a regular gift owned by a user or a chat.

[Bot API docs](https://core.telegram.org/bots/api#ownedgiftregular)

### `OwnedGiftUnique` { #OwnedGiftUnique }

Type (tgforge.types).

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

Describes a unique gift received and owned by a user or a chat.

[Bot API docs](https://core.telegram.org/bots/api#ownedgiftunique)

### `OwnedGifts` { #OwnedGifts }

Type (tgforge.types).

```python
class OwnedGifts
OwnedGifts(*, total_count: int, gifts: list[OwnedGiftRegular | OwnedGiftUnique], next_offset: str | None = None)
```

Contains the list of gifts received and owned by a user or a chat.

[Bot API docs](https://core.telegram.org/bots/api#ownedgifts)

### `BotAccessSettings` { #BotAccessSettings }

Type (tgforge.types).

```python
class BotAccessSettings
BotAccessSettings(*, is_access_restricted: bool, added_users: list[User] | None = None)
```

This object describes the access settings of a bot.

[Bot API docs](https://core.telegram.org/bots/api#botaccesssettings)

### `AcceptedGiftTypes` { #AcceptedGiftTypes }

Type (tgforge.types).

```python
class AcceptedGiftTypes
AcceptedGiftTypes(
    *,
    unlimited_gifts: bool,
    limited_gifts: bool,
    unique_gifts: bool,
    premium_subscription: bool,
    gifts_from_channels: bool,
)
```

This object describes the types of gifts that can be gifted to a user or a chat.

[Bot API docs](https://core.telegram.org/bots/api#acceptedgifttypes)

### `StarAmount` { #StarAmount }

Type (tgforge.types).

```python
class StarAmount
StarAmount(*, amount: int, nanostar_amount: int | None = None)
```

Describes an amount of Telegram Stars.

[Bot API docs](https://core.telegram.org/bots/api#staramount)

### `BotCommand` { #BotCommand }

Type (tgforge.types).

```python
class BotCommand
BotCommand(*, command: str, description: str, is_ephemeral: bool | None = None)
```

This object represents a bot command.

[Bot API docs](https://core.telegram.org/bots/api#botcommand)

### `BotCommandScope` { #BotCommandScope }

Type (tgforge.types).

```python
BotCommandScope = (
    BotCommandScopeDefault
    | BotCommandScopeAllPrivateChats
    | BotCommandScopeAllGroupChats
    | BotCommandScopeAllChatAdministrators
    | BotCommandScopeChat
    | BotCommandScopeChatAdministrators
    | BotCommandScopeChatMember
)
```

This object represents the scope to which bot commands are applied. Currently, the following 7 scopes are supported:

- [`BotCommandScopeDefault`](#BotCommandScopeDefault)
- [`BotCommandScopeAllPrivateChats`](#BotCommandScopeAllPrivateChats)
- [`BotCommandScopeAllGroupChats`](#BotCommandScopeAllGroupChats)
- [`BotCommandScopeAllChatAdministrators`](#BotCommandScopeAllChatAdministrators)
- [`BotCommandScopeChat`](#BotCommandScopeChat)
- [`BotCommandScopeChatAdministrators`](#BotCommandScopeChatAdministrators)
- [`BotCommandScopeChatMember`](#BotCommandScopeChatMember)

[Bot API docs](https://core.telegram.org/bots/api#botcommandscope)

### `BotCommandScopeDefault` { #BotCommandScopeDefault }

Type (tgforge.types).

```python
class BotCommandScopeDefault
BotCommandScopeDefault()
```

Represents the default scope of bot commands. Default commands are used if no commands with a narrower scope are specified for the user.

[Bot API docs](https://core.telegram.org/bots/api#botcommandscopedefault)

### `BotCommandScopeAllPrivateChats` { #BotCommandScopeAllPrivateChats }

Type (tgforge.types).

```python
class BotCommandScopeAllPrivateChats
BotCommandScopeAllPrivateChats()
```

Represents the scope of bot commands, covering all private chats.

[Bot API docs](https://core.telegram.org/bots/api#botcommandscopeallprivatechats)

### `BotCommandScopeAllGroupChats` { #BotCommandScopeAllGroupChats }

Type (tgforge.types).

```python
class BotCommandScopeAllGroupChats
BotCommandScopeAllGroupChats()
```

Represents the scope of bot commands, covering all group and supergroup chats.

[Bot API docs](https://core.telegram.org/bots/api#botcommandscopeallgroupchats)

### `BotCommandScopeAllChatAdministrators` { #BotCommandScopeAllChatAdministrators }

Type (tgforge.types).

```python
class BotCommandScopeAllChatAdministrators
BotCommandScopeAllChatAdministrators()
```

Represents the scope of bot commands, covering all group and supergroup chat administrators.

[Bot API docs](https://core.telegram.org/bots/api#botcommandscopeallchatadministrators)

### `BotCommandScopeChat` { #BotCommandScopeChat }

Type (tgforge.types).

```python
class BotCommandScopeChat
BotCommandScopeChat(*, chat_id: int | str)
```

Represents the scope of bot commands, covering a specific chat.

[Bot API docs](https://core.telegram.org/bots/api#botcommandscopechat)

### `BotCommandScopeChatAdministrators` { #BotCommandScopeChatAdministrators }

Type (tgforge.types).

```python
class BotCommandScopeChatAdministrators
BotCommandScopeChatAdministrators(*, chat_id: int | str)
```

Represents the scope of bot commands, covering all administrators of a specific group or supergroup chat.

[Bot API docs](https://core.telegram.org/bots/api#botcommandscopechatadministrators)

### `BotCommandScopeChatMember` { #BotCommandScopeChatMember }

Type (tgforge.types).

```python
class BotCommandScopeChatMember
BotCommandScopeChatMember(*, chat_id: int | str, user_id: int)
```

Represents the scope of bot commands, covering a specific member of a group or supergroup chat.

[Bot API docs](https://core.telegram.org/bots/api#botcommandscopechatmember)

### `BotName` { #BotName }

Type (tgforge.types).

```python
class BotName
BotName(*, name: str)
```

This object represents the bot's name.

[Bot API docs](https://core.telegram.org/bots/api#botname)

### `BotDescription` { #BotDescription }

Type (tgforge.types).

```python
class BotDescription
BotDescription(*, description: str)
```

This object represents the bot's description.

[Bot API docs](https://core.telegram.org/bots/api#botdescription)

### `BotShortDescription` { #BotShortDescription }

Type (tgforge.types).

```python
class BotShortDescription
BotShortDescription(*, short_description: str)
```

This object represents the bot's short description.

[Bot API docs](https://core.telegram.org/bots/api#botshortdescription)

### `MenuButton` { #MenuButton }

Type (tgforge.types).

```python
MenuButton = MenuButtonCommands | MenuButtonWebApp | MenuButtonDefault
```

This object describes the bot's menu button in a private chat. It should be one of

If a menu button other than MenuButtonDefault is set for a private chat, then it is applied in the chat. Otherwise the default menu button is applied. By default, the menu button opens the list of bot commands.

- [`MenuButtonCommands`](#MenuButtonCommands)
- [`MenuButtonWebApp`](#MenuButtonWebApp)
- [`MenuButtonDefault`](#MenuButtonDefault)

[Bot API docs](https://core.telegram.org/bots/api#menubutton)

### `MenuButtonCommands` { #MenuButtonCommands }

Type (tgforge.types).

```python
class MenuButtonCommands
MenuButtonCommands()
```

Represents a menu button, which opens the bot's list of commands.

[Bot API docs](https://core.telegram.org/bots/api#menubuttoncommands)

### `MenuButtonWebApp` { #MenuButtonWebApp }

Type (tgforge.types).

```python
class MenuButtonWebApp
MenuButtonWebApp(*, text: str, web_app: WebAppInfo)
```

Represents a menu button, which launches a Web App.

[Bot API docs](https://core.telegram.org/bots/api#menubuttonwebapp)

### `MenuButtonDefault` { #MenuButtonDefault }

Type (tgforge.types).

```python
class MenuButtonDefault
MenuButtonDefault()
```

Describes that no specific value for the menu button was set.

[Bot API docs](https://core.telegram.org/bots/api#menubuttondefault)

### `ChatBoostSource` { #ChatBoostSource }

Type (tgforge.types).

```python
ChatBoostSource = ChatBoostSourcePremium | ChatBoostSourceGiftCode | ChatBoostSourceGiveaway
```

This object describes the source of a chat boost. It can be one of

- [`ChatBoostSourcePremium`](#ChatBoostSourcePremium)
- [`ChatBoostSourceGiftCode`](#ChatBoostSourceGiftCode)
- [`ChatBoostSourceGiveaway`](#ChatBoostSourceGiveaway)

[Bot API docs](https://core.telegram.org/bots/api#chatboostsource)

### `ChatBoostSourcePremium` { #ChatBoostSourcePremium }

Type (tgforge.types).

```python
class ChatBoostSourcePremium
ChatBoostSourcePremium(*, user: User)
```

The boost was obtained by subscribing to Telegram Premium or by gifting a Telegram Premium subscription to another user.

[Bot API docs](https://core.telegram.org/bots/api#chatboostsourcepremium)

### `ChatBoostSourceGiftCode` { #ChatBoostSourceGiftCode }

Type (tgforge.types).

```python
class ChatBoostSourceGiftCode
ChatBoostSourceGiftCode(*, user: User)
```

The boost was obtained by the creation of Telegram Premium gift codes to boost a chat. Each such code boosts the chat 4 times for the duration of the corresponding Telegram Premium subscription.

[Bot API docs](https://core.telegram.org/bots/api#chatboostsourcegiftcode)

### `ChatBoostSourceGiveaway` { #ChatBoostSourceGiveaway }

Type (tgforge.types).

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

The boost was obtained by the creation of a Telegram Premium or a Telegram Star giveaway. This boosts the chat 4 times for the duration of the corresponding Telegram Premium subscription for Telegram Premium giveaways and prize_star_count / 500 times for one year for Telegram Star giveaways.

[Bot API docs](https://core.telegram.org/bots/api#chatboostsourcegiveaway)

### `ChatBoost` { #ChatBoost }

Type (tgforge.types).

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

This object contains information about a chat boost.

[Bot API docs](https://core.telegram.org/bots/api#chatboost)

### `ChatBoostUpdated` { #ChatBoostUpdated }

Type (tgforge.types).

```python
class ChatBoostUpdated
ChatBoostUpdated(*, chat: Chat, boost: ChatBoost)
```

This object represents a boost added to a chat or changed.

[Bot API docs](https://core.telegram.org/bots/api#chatboostupdated)

### `ChatBoostRemoved` { #ChatBoostRemoved }

Type (tgforge.types).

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

This object represents a boost removed from a chat.

[Bot API docs](https://core.telegram.org/bots/api#chatboostremoved)

### `ChatOwnerLeft` { #ChatOwnerLeft }

Type (tgforge.types).

```python
class ChatOwnerLeft
ChatOwnerLeft(*, new_owner: User | None = None)
```

Describes a service message about the chat owner leaving the chat.

[Bot API docs](https://core.telegram.org/bots/api#chatownerleft)

### `ChatOwnerChanged` { #ChatOwnerChanged }

Type (tgforge.types).

```python
class ChatOwnerChanged
ChatOwnerChanged(*, new_owner: User)
```

Describes a service message about an ownership change in the chat.

[Bot API docs](https://core.telegram.org/bots/api#chatownerchanged)

### `UserChatBoosts` { #UserChatBoosts }

Type (tgforge.types).

```python
class UserChatBoosts
UserChatBoosts(*, boosts: list[ChatBoost])
```

This object represents a list of boosts added to a chat by a user.

[Bot API docs](https://core.telegram.org/bots/api#userchatboosts)

### `BusinessBotRights` { #BusinessBotRights }

Type (tgforge.types).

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

Represents the rights of a business bot.

[Bot API docs](https://core.telegram.org/bots/api#businessbotrights)

### `BusinessConnection` { #BusinessConnection }

Type (tgforge.types).

```python
class BusinessConnection
BusinessConnection(
    *,
    id: str,
    user: User,
    user_chat_id: int,
    date: int,
    rights: BusinessBotRights | None = None,
    is_enabled: bool,
)
```

Describes the connection of the bot with a business account.

[Bot API docs](https://core.telegram.org/bots/api#businessconnection)

### `BusinessMessagesDeleted` { #BusinessMessagesDeleted }

Type (tgforge.types).

```python
class BusinessMessagesDeleted
BusinessMessagesDeleted(*, business_connection_id: str, chat: Chat, message_ids: list[int])
```

This object is received when messages are deleted from a connected business account.

[Bot API docs](https://core.telegram.org/bots/api#businessmessagesdeleted)

### `SentWebAppMessage` { #SentWebAppMessage }

Type (tgforge.types).

```python
class SentWebAppMessage
SentWebAppMessage(*, inline_message_id: str | None = None)
```

Describes an inline message sent by a Web App on behalf of a user.

[Bot API docs](https://core.telegram.org/bots/api#sentwebappmessage)

### `SentGuestMessage` { #SentGuestMessage }

Type (tgforge.types).

```python
class SentGuestMessage
SentGuestMessage(*, inline_message_id: str)
```

Describes an inline message sent by a guest bot.

[Bot API docs](https://core.telegram.org/bots/api#sentguestmessage)

### `PreparedInlineMessage` { #PreparedInlineMessage }

Type (tgforge.types).

```python
class PreparedInlineMessage
PreparedInlineMessage(*, id: str, expiration_date: int)
```

Describes an inline message to be sent by a user of a Mini App.

[Bot API docs](https://core.telegram.org/bots/api#preparedinlinemessage)

### `PreparedKeyboardButton` { #PreparedKeyboardButton }

Type (tgforge.types).

```python
class PreparedKeyboardButton
PreparedKeyboardButton(*, id: str)
```

Describes a keyboard button to be used by a user of a Mini App.

[Bot API docs](https://core.telegram.org/bots/api#preparedkeyboardbutton)

### `ResponseParameters` { #ResponseParameters }

Type (tgforge.types).

```python
class ResponseParameters
ResponseParameters(*, migrate_to_chat_id: int | None = None, retry_after: int | None = None)
```

Describes why a request was unsuccessful.

[Bot API docs](https://core.telegram.org/bots/api#responseparameters)

### `InputMedia` { #InputMedia }

Type (tgforge.types).

```python
InputMedia = (
    InputMediaAnimation
    | InputMediaAudio
    | InputMediaDocument
    | InputMediaLivePhoto
    | InputMediaPhoto
    | InputMediaVideo
)
```

This object represents the content of a media message to be sent. It should be one of

- [`InputMediaAnimation`](#InputMediaAnimation)
- [`InputMediaAudio`](#InputMediaAudio)
- [`InputMediaDocument`](#InputMediaDocument)
- [`InputMediaLivePhoto`](#InputMediaLivePhoto)
- [`InputMediaPhoto`](#InputMediaPhoto)
- [`InputMediaVideo`](#InputMediaVideo)

[Bot API docs](https://core.telegram.org/bots/api#inputmedia)

### `InputMediaAnimation` { #InputMediaAnimation }

Type (tgforge.types).

```python
class InputMediaAnimation
InputMediaAnimation(
    *,
    media: InputFile | str,
    thumbnail: InputFile | str | None = None,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: list[MessageEntity] | None = None,
    show_caption_above_media: bool | None = None,
    width: int | None = None,
    height: int | None = None,
    duration: int | None = None,
    has_spoiler: bool | None = None,
)
```

Represents an animation file (GIF or H.264/MPEG-4 AVC video without sound) to be sent.

[Bot API docs](https://core.telegram.org/bots/api#inputmediaanimation)

### `InputMediaAudio` { #InputMediaAudio }

Type (tgforge.types).

```python
class InputMediaAudio
InputMediaAudio(
    *,
    media: InputFile | str,
    thumbnail: InputFile | str | None = None,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: list[MessageEntity] | None = None,
    duration: int | None = None,
    performer: str | None = None,
    title: str | None = None,
)
```

Represents an audio file to be treated as music to be sent.

[Bot API docs](https://core.telegram.org/bots/api#inputmediaaudio)

### `InputMediaDocument` { #InputMediaDocument }

Type (tgforge.types).

```python
class InputMediaDocument
InputMediaDocument(
    *,
    media: InputFile | str,
    thumbnail: InputFile | str | None = None,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: list[MessageEntity] | None = None,
    disable_content_type_detection: bool | None = None,
)
```

Represents a general file to be sent.

[Bot API docs](https://core.telegram.org/bots/api#inputmediadocument)

### `InputMediaLink` { #InputMediaLink }

Type (tgforge.types).

```python
class InputMediaLink
InputMediaLink(*, url: str)
```

Represents an HTTP link to be sent.

[Bot API docs](https://core.telegram.org/bots/api#inputmedialink)

### `InputMediaLivePhoto` { #InputMediaLivePhoto }

Type (tgforge.types).

```python
class InputMediaLivePhoto
InputMediaLivePhoto(
    *,
    media: InputFile | str,
    photo: InputFile | str,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: list[MessageEntity] | None = None,
    show_caption_above_media: bool | None = None,
    has_spoiler: bool | None = None,
)
```

Represents a live photo to be sent.

[Bot API docs](https://core.telegram.org/bots/api#inputmedialivephoto)

### `InputMediaLocation` { #InputMediaLocation }

Type (tgforge.types).

```python
class InputMediaLocation
InputMediaLocation(*, latitude: float, longitude: float, horizontal_accuracy: float | None = None)
```

Represents a location to be sent.

[Bot API docs](https://core.telegram.org/bots/api#inputmedialocation)

### `InputMediaPhoto` { #InputMediaPhoto }

Type (tgforge.types).

```python
class InputMediaPhoto
InputMediaPhoto(
    *,
    media: InputFile | str,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: list[MessageEntity] | None = None,
    show_caption_above_media: bool | None = None,
    has_spoiler: bool | None = None,
)
```

Represents a photo to be sent.

[Bot API docs](https://core.telegram.org/bots/api#inputmediaphoto)

### `InputMediaSticker` { #InputMediaSticker }

Type (tgforge.types).

```python
class InputMediaSticker
InputMediaSticker(*, media: InputFile | str, emoji: str | None = None)
```

Represents a sticker file to be sent.

[Bot API docs](https://core.telegram.org/bots/api#inputmediasticker)

### `InputMediaVenue` { #InputMediaVenue }

Type (tgforge.types).

```python
class InputMediaVenue
InputMediaVenue(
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

Represents a venue to be sent.

[Bot API docs](https://core.telegram.org/bots/api#inputmediavenue)

### `InputMediaVideo` { #InputMediaVideo }

Type (tgforge.types).

```python
class InputMediaVideo
InputMediaVideo(
    *,
    media: InputFile | str,
    thumbnail: InputFile | str | None = None,
    cover: InputFile | str | None = None,
    start_timestamp: int | None = None,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: list[MessageEntity] | None = None,
    show_caption_above_media: bool | None = None,
    width: int | None = None,
    height: int | None = None,
    duration: int | None = None,
    supports_streaming: bool | None = None,
    has_spoiler: bool | None = None,
)
```

Represents a video to be sent.

[Bot API docs](https://core.telegram.org/bots/api#inputmediavideo)

### `InputMediaVoiceNote` { #InputMediaVoiceNote }

Type (tgforge.types).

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

Represents a voice message file to be sent.

[Bot API docs](https://core.telegram.org/bots/api#inputmediavoicenote)

### `InputFile` { #InputFile }

Class (tgforge).

```python
class InputFile
InputFile(
    source: str | os.PathLike[str] | bytes | bytearray | memoryview | IO[bytes],
    *,
    filename: str | None = None,
    content_type: str | None = None,
)
```

The contents of a file to be uploaded with multipart/form-data.

`source` is one of:

- a path (`str` or `os.PathLike`): the file must exist now; it is opened, read and closed when the request is sent, so the file on disk at that moment is uploaded;
- `bytes` (or `bytearray` / `memoryview`): uploaded as is (copied now);
- a binary file-like object with `read()` (an `open(..., "rb")` file, `io.BytesIO`): read from its current position to the end when the request is sent; the bot never closes it, the caller does.

A path or a stream is read once per request, before the first attempt, so every retry sends the same contents; [`AsyncBot`](other-classes-and-functions.md#AsyncBot) reads it in a worker thread (`asyncio.to_thread`), so the event loop is never blocked by the read.

`filename` defaults to the path's name (for a stream, the name of its `name` attribute if it is a path), otherwise `"file"`. `content_type` defaults to the type of the filename extension (built-in table, the same on every machine), otherwise `"application/octet-stream"`.

A `file_id` or an HTTP URL is not an `InputFile`: pass it as a `str` to the method directly.

<https://core.telegram.org/bots/api#inputfile>

### `InputPaidMedia` { #InputPaidMedia }

Type (tgforge.types).

```python
InputPaidMedia = InputPaidMediaLivePhoto | InputPaidMediaPhoto | InputPaidMediaVideo
```

This object describes the paid media to be sent. Currently, it can be one of

- [`InputPaidMediaLivePhoto`](#InputPaidMediaLivePhoto)
- [`InputPaidMediaPhoto`](#InputPaidMediaPhoto)
- [`InputPaidMediaVideo`](#InputPaidMediaVideo)

[Bot API docs](https://core.telegram.org/bots/api#inputpaidmedia)

### `InputPaidMediaLivePhoto` { #InputPaidMediaLivePhoto }

Type (tgforge.types).

```python
class InputPaidMediaLivePhoto
InputPaidMediaLivePhoto(*, media: InputFile | str, photo: InputFile | str)
```

The paid media to send is a live photo.

[Bot API docs](https://core.telegram.org/bots/api#inputpaidmedialivephoto)

### `InputPaidMediaPhoto` { #InputPaidMediaPhoto }

Type (tgforge.types).

```python
class InputPaidMediaPhoto
InputPaidMediaPhoto(*, media: InputFile | str)
```

The paid media to send is a photo.

[Bot API docs](https://core.telegram.org/bots/api#inputpaidmediaphoto)

### `InputPaidMediaVideo` { #InputPaidMediaVideo }

Type (tgforge.types).

```python
class InputPaidMediaVideo
InputPaidMediaVideo(
    *,
    media: InputFile | str,
    thumbnail: InputFile | str | None = None,
    cover: InputFile | str | None = None,
    start_timestamp: int | None = None,
    width: int | None = None,
    height: int | None = None,
    duration: int | None = None,
    supports_streaming: bool | None = None,
)
```

The paid media to send is a video.

[Bot API docs](https://core.telegram.org/bots/api#inputpaidmediavideo)

### `InputProfilePhoto` { #InputProfilePhoto }

Type (tgforge.types).

```python
InputProfilePhoto = InputProfilePhotoStatic | InputProfilePhotoAnimated
```

This object describes a profile photo to set. Currently, it can be one of

- [`InputProfilePhotoStatic`](#InputProfilePhotoStatic)
- [`InputProfilePhotoAnimated`](#InputProfilePhotoAnimated)

[Bot API docs](https://core.telegram.org/bots/api#inputprofilephoto)

### `InputProfilePhotoStatic` { #InputProfilePhotoStatic }

Type (tgforge.types).

```python
class InputProfilePhotoStatic
InputProfilePhotoStatic(*, photo: InputFile | str)
```

A static profile photo in the .JPG format.

[Bot API docs](https://core.telegram.org/bots/api#inputprofilephotostatic)

### `InputProfilePhotoAnimated` { #InputProfilePhotoAnimated }

Type (tgforge.types).

```python
class InputProfilePhotoAnimated
InputProfilePhotoAnimated(*, animation: InputFile | str, main_frame_timestamp: float | None = None)
```

An animated profile photo in the MPEG4 format.

[Bot API docs](https://core.telegram.org/bots/api#inputprofilephotoanimated)

### `InputStoryContent` { #InputStoryContent }

Type (tgforge.types).

```python
InputStoryContent = InputStoryContentPhoto | InputStoryContentVideo
```

This object describes the content of a story to post. Currently, it can be one of

- [`InputStoryContentPhoto`](#InputStoryContentPhoto)
- [`InputStoryContentVideo`](#InputStoryContentVideo)

[Bot API docs](https://core.telegram.org/bots/api#inputstorycontent)

### `InputStoryContentPhoto` { #InputStoryContentPhoto }

Type (tgforge.types).

```python
class InputStoryContentPhoto
InputStoryContentPhoto(*, photo: InputFile | str)
```

Describes a photo to post as a story.

[Bot API docs](https://core.telegram.org/bots/api#inputstorycontentphoto)

### `InputStoryContentVideo` { #InputStoryContentVideo }

Type (tgforge.types).

```python
class InputStoryContentVideo
InputStoryContentVideo(
    *,
    video: InputFile | str,
    duration: float | None = None,
    cover_frame_timestamp: float | None = None,
    is_animation: bool | None = None,
)
```

Describes a video to post as a story.

[Bot API docs](https://core.telegram.org/bots/api#inputstorycontentvideo)

### `Sticker` { #Sticker }

Type (tgforge.types).

```python
class Sticker
Sticker(
    *,
    file_id: str,
    file_unique_id: str,
    type: Literal['regular', 'mask', 'custom_emoji'] | str,
    width: int,
    height: int,
    is_animated: bool,
    is_video: bool,
    thumbnail: PhotoSize | None = None,
    emoji: str | None = None,
    set_name: str | None = None,
    premium_animation: File | None = None,
    mask_position: MaskPosition | None = None,
    custom_emoji_id: str | None = None,
    needs_repainting: Literal[True] | None = None,
    file_size: int | None = None,
)
```

This object represents a sticker.

[Bot API docs](https://core.telegram.org/bots/api#sticker)

### `StickerSet` { #StickerSet }

Type (tgforge.types).

```python
class StickerSet
StickerSet(
    *,
    name: str,
    title: str,
    sticker_type: Literal['regular', 'mask', 'custom_emoji'] | str,
    stickers: list[Sticker],
    thumbnail: PhotoSize | None = None,
)
```

This object represents a sticker set.

[Bot API docs](https://core.telegram.org/bots/api#stickerset)

### `MaskPosition` { #MaskPosition }

Type (tgforge.types).

```python
class MaskPosition
MaskPosition(*, point: Literal['forehead', 'eyes', 'mouth', 'chin'] | str, x_shift: float, y_shift: float, scale: float)
```

This object describes the position on faces where a mask should be placed by default.

[Bot API docs](https://core.telegram.org/bots/api#maskposition)

### `InputSticker` { #InputSticker }

Type (tgforge.types).

```python
class InputSticker
InputSticker(
    *,
    sticker: InputFile | str,
    format: Literal['static', 'animated', 'video'] | str,
    emoji_list: list[str],
    mask_position: MaskPosition | None = None,
    keywords: list[str] | None = None,
)
```

This object describes a sticker to be added to a sticker set.

[Bot API docs](https://core.telegram.org/bots/api#inputsticker)

### `RichMessage` { #RichMessage }

Type (tgforge.types).

```python
class RichMessage
RichMessage(
    *,
    blocks: list[RichBlockParagraph | RichBlockSectionHeading | RichBlockPreformatted | RichBlockFooter | RichBlockDivider | RichBlockMathematicalExpression | RichBlockAnchor | RichBlockList | RichBlockBlockQuotation | RichBlockExpandableBlockQuotation | RichBlockPullQuotation | RichBlockCollage | RichBlockSlideshow | RichBlockTable | RichBlockDetails | RichBlockMap | RichBlockButtons | RichBlockAnimation | RichBlockAudio | RichBlockDocument | RichBlockPhoto | RichBlockVideo | RichBlockVoiceNote | RichBlockThinking],
    is_rtl: bool | None = None,
)
```

Rich formatted message.

[Bot API docs](https://core.telegram.org/bots/api#richmessage)

### `InputRichMessage` { #InputRichMessage }

Type (tgforge.types).

```python
class InputRichMessage
InputRichMessage(
    *,
    blocks: list[InputRichBlockParagraph | InputRichBlockSectionHeading | InputRichBlockPreformatted | InputRichBlockFooter | InputRichBlockDivider | InputRichBlockMathematicalExpression | InputRichBlockAnchor | InputRichBlockList | InputRichBlockBlockQuotation | InputRichBlockExpandableBlockQuotation | InputRichBlockPullQuotation | InputRichBlockCollage | InputRichBlockSlideshow | InputRichBlockTable | InputRichBlockDetails | InputRichBlockMap | InputRichBlockButtons | InputRichBlockAnimation | InputRichBlockAudio | InputRichBlockDocument | InputRichBlockPhoto | InputRichBlockVideo | InputRichBlockVoiceNote | InputRichBlockThinking] | None = None,
    html: str | None = None,
    markdown: str | None = None,
    media: list[InputRichMessageMedia] | None = None,
    is_rtl: bool | None = None,
    skip_entity_detection: bool | None = None,
)
```

Describes a rich message to be sent. Exactly one of the fields html, markdown, or blocks must be used.

[Bot API docs](https://core.telegram.org/bots/api#inputrichmessage)

### `InputRichMessageMedia` { #InputRichMessageMedia }

Type (tgforge.types).

```python
class InputRichMessageMedia
InputRichMessageMedia(
    *,
    id: str,
    media: InputMediaAnimation | InputMediaAudio | InputMediaDocument | InputMediaPhoto | InputMediaVideo | InputMediaVoiceNote,
)
```

Describes a media element embedded in an outgoing rich message.

[Bot API docs](https://core.telegram.org/bots/api#inputrichmessagemedia)

### `RichMessageButton` { #RichMessageButton }

Type (tgforge.types).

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

This object represents a button in a RichMessage. Exactly one of the fields other than text and style must be used to specify the type of the button.

[Bot API docs](https://core.telegram.org/bots/api#richmessagebutton)

### `RichText` { #RichText }

Type (tgforge.types).

```python
class RichText
RichText()
```

This object represents a rich formatted text. Currently, it can be either a String for plain text, an Array of RichText, or any of the following types:

- [`RichTextBold`](#RichTextBold)
- [`RichTextItalic`](#RichTextItalic)
- [`RichTextUnderline`](#RichTextUnderline)
- [`RichTextStrikethrough`](#RichTextStrikethrough)
- [`RichTextSpoiler`](#RichTextSpoiler)
- [`RichTextDateTime`](#RichTextDateTime)
- [`RichTextTextMention`](#RichTextTextMention)
- [`RichTextSubscript`](#RichTextSubscript)
- [`RichTextSuperscript`](#RichTextSuperscript)
- [`RichTextMarked`](#RichTextMarked)
- [`RichTextCode`](#RichTextCode)
- [`RichTextCustomEmoji`](#RichTextCustomEmoji)
- [`RichTextMathematicalExpression`](#RichTextMathematicalExpression)
- [`RichTextUrl`](#RichTextUrl)
- [`RichTextEmailAddress`](#RichTextEmailAddress)
- [`RichTextPhoneNumber`](#RichTextPhoneNumber)
- [`RichTextBankCardNumber`](#RichTextBankCardNumber)
- [`RichTextTonAddress`](#RichTextTonAddress)
- [`RichTextMention`](#RichTextMention)
- [`RichTextHashtag`](#RichTextHashtag)
- [`RichTextCashtag`](#RichTextCashtag)
- [`RichTextBotCommand`](#RichTextBotCommand)
- [`RichTextButton`](#RichTextButton)
- [`RichTextAnchor`](#RichTextAnchor)
- [`RichTextAnchorLink`](#RichTextAnchorLink)
- [`RichTextReference`](#RichTextReference)
- [`RichTextReferenceLink`](#RichTextReferenceLink)

[Bot API docs](https://core.telegram.org/bots/api#richtext)

### `RichTextBold` { #RichTextBold }

Type (tgforge.types).

```python
class RichTextBold
RichTextBold(*, text: RichText)
```

A bold text.

[Bot API docs](https://core.telegram.org/bots/api#richtextbold)

### `RichTextItalic` { #RichTextItalic }

Type (tgforge.types).

```python
class RichTextItalic
RichTextItalic(*, text: RichText)
```

An italicized text.

[Bot API docs](https://core.telegram.org/bots/api#richtextitalic)

### `RichTextUnderline` { #RichTextUnderline }

Type (tgforge.types).

```python
class RichTextUnderline
RichTextUnderline(*, text: RichText)
```

An underlined text.

[Bot API docs](https://core.telegram.org/bots/api#richtextunderline)

### `RichTextStrikethrough` { #RichTextStrikethrough }

Type (tgforge.types).

```python
class RichTextStrikethrough
RichTextStrikethrough(*, text: RichText)
```

A strikethrough text.

[Bot API docs](https://core.telegram.org/bots/api#richtextstrikethrough)

### `RichTextSpoiler` { #RichTextSpoiler }

Type (tgforge.types).

```python
class RichTextSpoiler
RichTextSpoiler(*, text: RichText)
```

A text covered by a spoiler.

[Bot API docs](https://core.telegram.org/bots/api#richtextspoiler)

### `RichTextDateTime` { #RichTextDateTime }

Type (tgforge.types).

```python
class RichTextDateTime
RichTextDateTime(*, text: RichText, unix_time: int, date_time_format: str)
```

Formatted date and time.

[Bot API docs](https://core.telegram.org/bots/api#richtextdatetime)

### `RichTextTextMention` { #RichTextTextMention }

Type (tgforge.types).

```python
class RichTextTextMention
RichTextTextMention(*, text: RichText, user: User)
```

A mention of a Telegram user by their identifier.

[Bot API docs](https://core.telegram.org/bots/api#richtexttextmention)

### `RichTextSubscript` { #RichTextSubscript }

Type (tgforge.types).

```python
class RichTextSubscript
RichTextSubscript(*, text: RichText)
```

A subscript text.

[Bot API docs](https://core.telegram.org/bots/api#richtextsubscript)

### `RichTextSuperscript` { #RichTextSuperscript }

Type (tgforge.types).

```python
class RichTextSuperscript
RichTextSuperscript(*, text: RichText)
```

A superscript text.

[Bot API docs](https://core.telegram.org/bots/api#richtextsuperscript)

### `RichTextMarked` { #RichTextMarked }

Type (tgforge.types).

```python
class RichTextMarked
RichTextMarked(*, text: RichText)
```

A marked text.

[Bot API docs](https://core.telegram.org/bots/api#richtextmarked)

### `RichTextCode` { #RichTextCode }

Type (tgforge.types).

```python
class RichTextCode
RichTextCode(*, text: RichText)
```

A monowidth text.

[Bot API docs](https://core.telegram.org/bots/api#richtextcode)

### `RichTextCustomEmoji` { #RichTextCustomEmoji }

Type (tgforge.types).

```python
class RichTextCustomEmoji
RichTextCustomEmoji(*, custom_emoji_id: str, alternative_text: str)
```

A custom emoji.

[Bot API docs](https://core.telegram.org/bots/api#richtextcustomemoji)

### `RichTextMathematicalExpression` { #RichTextMathematicalExpression }

Type (tgforge.types).

```python
class RichTextMathematicalExpression
RichTextMathematicalExpression(*, expression: str)
```

A mathematical expression.

[Bot API docs](https://core.telegram.org/bots/api#richtextmathematicalexpression)

### `RichTextUrl` { #RichTextUrl }

Type (tgforge.types).

```python
class RichTextUrl
RichTextUrl(*, text: RichText, url: str)
```

A text with a link.

[Bot API docs](https://core.telegram.org/bots/api#richtexturl)

### `RichTextEmailAddress` { #RichTextEmailAddress }

Type (tgforge.types).

```python
class RichTextEmailAddress
RichTextEmailAddress(*, text: RichText, email_address: str)
```

A text with an email address.

[Bot API docs](https://core.telegram.org/bots/api#richtextemailaddress)

### `RichTextPhoneNumber` { #RichTextPhoneNumber }

Type (tgforge.types).

```python
class RichTextPhoneNumber
RichTextPhoneNumber(*, text: RichText, phone_number: str)
```

A text with a phone number.

[Bot API docs](https://core.telegram.org/bots/api#richtextphonenumber)

### `RichTextBankCardNumber` { #RichTextBankCardNumber }

Type (tgforge.types).

```python
class RichTextBankCardNumber
RichTextBankCardNumber(*, text: RichText, bank_card_number: str)
```

A text with a bank card number.

[Bot API docs](https://core.telegram.org/bots/api#richtextbankcardnumber)

### `RichTextTonAddress` { #RichTextTonAddress }

Type (tgforge.types).

```python
class RichTextTonAddress
RichTextTonAddress(*, text: RichText, address: str)
```

An address in the TON blockchain.

[Bot API docs](https://core.telegram.org/bots/api#richtexttonaddress)

### `RichTextMention` { #RichTextMention }

Type (tgforge.types).

```python
class RichTextMention
RichTextMention(*, text: RichText, username: str)
```

A mention by a username.

[Bot API docs](https://core.telegram.org/bots/api#richtextmention)

### `RichTextHashtag` { #RichTextHashtag }

Type (tgforge.types).

```python
class RichTextHashtag
RichTextHashtag(*, text: RichText, hashtag: str)
```

A hashtag.

[Bot API docs](https://core.telegram.org/bots/api#richtexthashtag)

### `RichTextCashtag` { #RichTextCashtag }

Type (tgforge.types).

```python
class RichTextCashtag
RichTextCashtag(*, text: RichText, cashtag: str)
```

A cashtag.

[Bot API docs](https://core.telegram.org/bots/api#richtextcashtag)

### `RichTextBotCommand` { #RichTextBotCommand }

Type (tgforge.types).

```python
class RichTextBotCommand
RichTextBotCommand(*, text: RichText, bot_command: str)
```

A bot command.

[Bot API docs](https://core.telegram.org/bots/api#richtextbotcommand)

### `RichTextButton` { #RichTextButton }

Type (tgforge.types).

```python
class RichTextButton
RichTextButton(*, button: RichMessageButton)
```

A button.

[Bot API docs](https://core.telegram.org/bots/api#richtextbutton)

### `RichTextAnchor` { #RichTextAnchor }

Type (tgforge.types).

```python
class RichTextAnchor
RichTextAnchor(*, name: str)
```

An anchor.

[Bot API docs](https://core.telegram.org/bots/api#richtextanchor)

### `RichTextAnchorLink` { #RichTextAnchorLink }

Type (tgforge.types).

```python
class RichTextAnchorLink
RichTextAnchorLink(*, text: RichText, anchor_name: str)
```

A link to an anchor.

[Bot API docs](https://core.telegram.org/bots/api#richtextanchorlink)

### `RichTextReference` { #RichTextReference }

Type (tgforge.types).

```python
class RichTextReference
RichTextReference(*, text: RichText, name: str)
```

A reference.

[Bot API docs](https://core.telegram.org/bots/api#richtextreference)

### `RichTextReferenceLink` { #RichTextReferenceLink }

Type (tgforge.types).

```python
class RichTextReferenceLink
RichTextReferenceLink(*, text: RichText, reference_name: str)
```

A link to a reference.

[Bot API docs](https://core.telegram.org/bots/api#richtextreferencelink)

### `RichBlockCaption` { #RichBlockCaption }

Type (tgforge.types).

```python
class RichBlockCaption
RichBlockCaption(*, text: RichText, credit: RichText | None = None)
```

Caption of a rich formatted block.

[Bot API docs](https://core.telegram.org/bots/api#richblockcaption)

### `RichBlockTableCell` { #RichBlockTableCell }

Type (tgforge.types).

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

Cell in a table.

[Bot API docs](https://core.telegram.org/bots/api#richblocktablecell)

### `RichBlockListItem` { #RichBlockListItem }

Type (tgforge.types).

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

An item of a list.

[Bot API docs](https://core.telegram.org/bots/api#richblocklistitem)

### `RichBlock` { #RichBlock }

Type (tgforge.types).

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

This object represents a block in a rich formatted message. Currently, it can be any of the following types:

- [`RichBlockParagraph`](#RichBlockParagraph)
- [`RichBlockSectionHeading`](#RichBlockSectionHeading)
- [`RichBlockPreformatted`](#RichBlockPreformatted)
- [`RichBlockFooter`](#RichBlockFooter)
- [`RichBlockDivider`](#RichBlockDivider)
- [`RichBlockMathematicalExpression`](#RichBlockMathematicalExpression)
- [`RichBlockAnchor`](#RichBlockAnchor)
- [`RichBlockList`](#RichBlockList)
- [`RichBlockBlockQuotation`](#RichBlockBlockQuotation)
- [`RichBlockExpandableBlockQuotation`](#RichBlockExpandableBlockQuotation)
- [`RichBlockPullQuotation`](#RichBlockPullQuotation)
- [`RichBlockCollage`](#RichBlockCollage)
- [`RichBlockSlideshow`](#RichBlockSlideshow)
- [`RichBlockTable`](#RichBlockTable)
- [`RichBlockDetails`](#RichBlockDetails)
- [`RichBlockMap`](#RichBlockMap)
- [`RichBlockButtons`](#RichBlockButtons)
- [`RichBlockAnimation`](#RichBlockAnimation)
- [`RichBlockAudio`](#RichBlockAudio)
- [`RichBlockDocument`](#RichBlockDocument)
- [`RichBlockPhoto`](#RichBlockPhoto)
- [`RichBlockVideo`](#RichBlockVideo)
- [`RichBlockVoiceNote`](#RichBlockVoiceNote)
- [`RichBlockThinking`](#RichBlockThinking)

[Bot API docs](https://core.telegram.org/bots/api#richblock)

### `RichBlockParagraph` { #RichBlockParagraph }

Type (tgforge.types).

```python
class RichBlockParagraph
RichBlockParagraph(*, text: RichText)
```

A text paragraph, corresponding to the HTML tag &lt;p>.

[Bot API docs](https://core.telegram.org/bots/api#richblockparagraph)

### `RichBlockSectionHeading` { #RichBlockSectionHeading }

Type (tgforge.types).

```python
class RichBlockSectionHeading
RichBlockSectionHeading(*, text: RichText, size: int)
```

A section heading, corresponding to the HTML tags &lt;h1>, &lt;h2>, &lt;h3>, &lt;h4>, &lt;h5>, or &lt;h6>.

[Bot API docs](https://core.telegram.org/bots/api#richblocksectionheading)

### `RichBlockPreformatted` { #RichBlockPreformatted }

Type (tgforge.types).

```python
class RichBlockPreformatted
RichBlockPreformatted(*, text: RichText, language: str | None = None)
```

A preformatted text block, corresponding to the nested HTML tags &lt;pre> and &lt;code>.

[Bot API docs](https://core.telegram.org/bots/api#richblockpreformatted)

### `RichBlockFooter` { #RichBlockFooter }

Type (tgforge.types).

```python
class RichBlockFooter
RichBlockFooter(*, text: RichText)
```

A footer, corresponding to the HTML tag &lt;footer>.

[Bot API docs](https://core.telegram.org/bots/api#richblockfooter)

### `RichBlockDivider` { #RichBlockDivider }

Type (tgforge.types).

```python
class RichBlockDivider
RichBlockDivider()
```

A divider, corresponding to the HTML tag &lt;hr/>.

[Bot API docs](https://core.telegram.org/bots/api#richblockdivider)

### `RichBlockMathematicalExpression` { #RichBlockMathematicalExpression }

Type (tgforge.types).

```python
class RichBlockMathematicalExpression
RichBlockMathematicalExpression(*, expression: str)
```

A block with a mathematical expression in LaTeX format, corresponding to the custom HTML tag &lt;tg-math-block>.

[Bot API docs](https://core.telegram.org/bots/api#richblockmathematicalexpression)

### `RichBlockAnchor` { #RichBlockAnchor }

Type (tgforge.types).

```python
class RichBlockAnchor
RichBlockAnchor(*, name: str)
```

A block with an anchor, corresponding to the HTML tag &lt;a> with the attribute name.

[Bot API docs](https://core.telegram.org/bots/api#richblockanchor)

### `RichBlockList` { #RichBlockList }

Type (tgforge.types).

```python
class RichBlockList
RichBlockList(*, items: list[RichBlockListItem])
```

A list of blocks, corresponding to the HTML tag &lt;ul> or &lt;ol> with multiple nested tags &lt;li>.

[Bot API docs](https://core.telegram.org/bots/api#richblocklist)

### `RichBlockBlockQuotation` { #RichBlockBlockQuotation }

Type (tgforge.types).

```python
class RichBlockBlockQuotation
RichBlockBlockQuotation(
    *,
    blocks: list[RichBlockParagraph | RichBlockSectionHeading | RichBlockPreformatted | RichBlockFooter | RichBlockDivider | RichBlockMathematicalExpression | RichBlockAnchor | RichBlockList | RichBlockBlockQuotation | RichBlockExpandableBlockQuotation | RichBlockPullQuotation | RichBlockCollage | RichBlockSlideshow | RichBlockTable | RichBlockDetails | RichBlockMap | RichBlockButtons | RichBlockAnimation | RichBlockAudio | RichBlockDocument | RichBlockPhoto | RichBlockVideo | RichBlockVoiceNote | RichBlockThinking],
    credit: RichText | None = None,
)
```

A block quotation, corresponding to the HTML tag &lt;blockquote>.

[Bot API docs](https://core.telegram.org/bots/api#richblockblockquotation)

### `RichBlockExpandableBlockQuotation` { #RichBlockExpandableBlockQuotation }

Type (tgforge.types).

```python
class RichBlockExpandableBlockQuotation
RichBlockExpandableBlockQuotation(
    *,
    blocks: list[RichBlockParagraph | RichBlockSectionHeading | RichBlockPreformatted | RichBlockFooter | RichBlockDivider | RichBlockMathematicalExpression | RichBlockAnchor | RichBlockList | RichBlockBlockQuotation | RichBlockExpandableBlockQuotation | RichBlockPullQuotation | RichBlockCollage | RichBlockSlideshow | RichBlockTable | RichBlockDetails | RichBlockMap | RichBlockButtons | RichBlockAnimation | RichBlockAudio | RichBlockDocument | RichBlockPhoto | RichBlockVideo | RichBlockVoiceNote | RichBlockThinking],
    credit: RichText | None = None,
)
```

A block quotation, corresponding to the HTML tag &lt;blockquote> with the custom attribute "expandable".

[Bot API docs](https://core.telegram.org/bots/api#richblockexpandableblockquotation)

### `RichBlockPullQuotation` { #RichBlockPullQuotation }

Type (tgforge.types).

```python
class RichBlockPullQuotation
RichBlockPullQuotation(*, text: RichText, credit: RichText | None = None)
```

A quotation with centered text, loosely corresponding to the HTML tag &lt;aside>.

[Bot API docs](https://core.telegram.org/bots/api#richblockpullquotation)

### `RichBlockCollage` { #RichBlockCollage }

Type (tgforge.types).

```python
class RichBlockCollage
RichBlockCollage(
    *,
    blocks: list[RichBlockParagraph | RichBlockSectionHeading | RichBlockPreformatted | RichBlockFooter | RichBlockDivider | RichBlockMathematicalExpression | RichBlockAnchor | RichBlockList | RichBlockBlockQuotation | RichBlockExpandableBlockQuotation | RichBlockPullQuotation | RichBlockCollage | RichBlockSlideshow | RichBlockTable | RichBlockDetails | RichBlockMap | RichBlockButtons | RichBlockAnimation | RichBlockAudio | RichBlockDocument | RichBlockPhoto | RichBlockVideo | RichBlockVoiceNote | RichBlockThinking],
    caption: RichBlockCaption | None = None,
)
```

A collage, corresponding to the custom HTML tag &lt;tg-collage>.

[Bot API docs](https://core.telegram.org/bots/api#richblockcollage)

### `RichBlockSlideshow` { #RichBlockSlideshow }

Type (tgforge.types).

```python
class RichBlockSlideshow
RichBlockSlideshow(
    *,
    blocks: list[RichBlockParagraph | RichBlockSectionHeading | RichBlockPreformatted | RichBlockFooter | RichBlockDivider | RichBlockMathematicalExpression | RichBlockAnchor | RichBlockList | RichBlockBlockQuotation | RichBlockExpandableBlockQuotation | RichBlockPullQuotation | RichBlockCollage | RichBlockSlideshow | RichBlockTable | RichBlockDetails | RichBlockMap | RichBlockButtons | RichBlockAnimation | RichBlockAudio | RichBlockDocument | RichBlockPhoto | RichBlockVideo | RichBlockVoiceNote | RichBlockThinking],
    caption: RichBlockCaption | None = None,
)
```

A slideshow, corresponding to the custom HTML tag &lt;tg-slideshow>.

[Bot API docs](https://core.telegram.org/bots/api#richblockslideshow)

### `RichBlockTable` { #RichBlockTable }

Type (tgforge.types).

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

A table, corresponding to the HTML tag &lt;table>.

[Bot API docs](https://core.telegram.org/bots/api#richblocktable)

### `RichBlockDetails` { #RichBlockDetails }

Type (tgforge.types).

```python
class RichBlockDetails
RichBlockDetails(
    *,
    summary: RichText,
    blocks: list[RichBlockParagraph | RichBlockSectionHeading | RichBlockPreformatted | RichBlockFooter | RichBlockDivider | RichBlockMathematicalExpression | RichBlockAnchor | RichBlockList | RichBlockBlockQuotation | RichBlockExpandableBlockQuotation | RichBlockPullQuotation | RichBlockCollage | RichBlockSlideshow | RichBlockTable | RichBlockDetails | RichBlockMap | RichBlockButtons | RichBlockAnimation | RichBlockAudio | RichBlockDocument | RichBlockPhoto | RichBlockVideo | RichBlockVoiceNote | RichBlockThinking],
    is_open: Literal[True] | None = None,
)
```

An expandable block for details disclosure, corresponding to the HTML tag &lt;details>.

[Bot API docs](https://core.telegram.org/bots/api#richblockdetails)

### `RichBlockMap` { #RichBlockMap }

Type (tgforge.types).

```python
class RichBlockMap
RichBlockMap(*, location: Location, zoom: int, width: int, height: int, caption: RichBlockCaption | None = None)
```

A block with a map, corresponding to the custom HTML tag &lt;tg-map>.

[Bot API docs](https://core.telegram.org/bots/api#richblockmap)

### `RichBlockButtons` { #RichBlockButtons }

Type (tgforge.types).

```python
class RichBlockButtons
RichBlockButtons(*, buttons: list[RichMessageButton], align: Literal['left', 'center', 'right'] | str | None = None)
```

A block containing a list of buttons that are shown in one row, corresponding to the custom HTML tag &lt;tg-button-row>.

[Bot API docs](https://core.telegram.org/bots/api#richblockbuttons)

### `RichBlockAnimation` { #RichBlockAnimation }

Type (tgforge.types).

```python
class RichBlockAnimation
RichBlockAnimation(
    *,
    animation: Animation,
    has_spoiler: Literal[True] | None = None,
    caption: RichBlockCaption | None = None,
)
```

A block with an animation, corresponding to the HTML tag &lt;video>.

[Bot API docs](https://core.telegram.org/bots/api#richblockanimation)

### `RichBlockAudio` { #RichBlockAudio }

Type (tgforge.types).

```python
class RichBlockAudio
RichBlockAudio(*, audio: Audio, caption: RichBlockCaption | None = None)
```

A block with a music file, corresponding to the HTML tag &lt;audio>.

[Bot API docs](https://core.telegram.org/bots/api#richblockaudio)

### `RichBlockDocument` { #RichBlockDocument }

Type (tgforge.types).

```python
class RichBlockDocument
RichBlockDocument(*, document: Document, caption: RichBlockCaption | None = None)
```

A block with a general file, corresponding to the custom HTML tag &lt;tg-document>.

[Bot API docs](https://core.telegram.org/bots/api#richblockdocument)

### `RichBlockPhoto` { #RichBlockPhoto }

Type (tgforge.types).

```python
class RichBlockPhoto
RichBlockPhoto(
    *,
    photo: list[PhotoSize],
    has_spoiler: Literal[True] | None = None,
    caption: RichBlockCaption | None = None,
)
```

A block with a photo, corresponding to the HTML tag &lt;img>.

[Bot API docs](https://core.telegram.org/bots/api#richblockphoto)

### `RichBlockVideo` { #RichBlockVideo }

Type (tgforge.types).

```python
class RichBlockVideo
RichBlockVideo(*, video: Video, has_spoiler: Literal[True] | None = None, caption: RichBlockCaption | None = None)
```

A block with a video, corresponding to the HTML tag &lt;video>.

[Bot API docs](https://core.telegram.org/bots/api#richblockvideo)

### `RichBlockVoiceNote` { #RichBlockVoiceNote }

Type (tgforge.types).

```python
class RichBlockVoiceNote
RichBlockVoiceNote(*, voice_note: Voice, caption: RichBlockCaption | None = None)
```

A block with a voice note, corresponding to the HTML tag &lt;audio>.

[Bot API docs](https://core.telegram.org/bots/api#richblockvoicenote)

### `RichBlockThinking` { #RichBlockThinking }

Type (tgforge.types).

```python
class RichBlockThinking
RichBlockThinking(*, text: RichText)
```

A block with a “Thinking…” placeholder, corresponding to the custom HTML tag &lt;tg-thinking>. The block may be used only in sendRichMessageDraft; therefore, it can't be received in messages. See <https://t.me/addemoji/AIActions> for examples of custom emoji that are recommended for usage in the block.

[Bot API docs](https://core.telegram.org/bots/api#richblockthinking)

### `InputRichBlockListItem` { #InputRichBlockListItem }

Type (tgforge.types).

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

An item of a list to be sent.

[Bot API docs](https://core.telegram.org/bots/api#inputrichblocklistitem)

### `InputRichBlock` { #InputRichBlock }

Type (tgforge.types).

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

This object represents a block in a rich formatted message to be sent. Currently, it can be any of the following types:

- [`InputRichBlockParagraph`](#InputRichBlockParagraph)
- [`InputRichBlockSectionHeading`](#InputRichBlockSectionHeading)
- [`InputRichBlockPreformatted`](#InputRichBlockPreformatted)
- [`InputRichBlockFooter`](#InputRichBlockFooter)
- [`InputRichBlockDivider`](#InputRichBlockDivider)
- [`InputRichBlockMathematicalExpression`](#InputRichBlockMathematicalExpression)
- [`InputRichBlockAnchor`](#InputRichBlockAnchor)
- [`InputRichBlockList`](#InputRichBlockList)
- [`InputRichBlockBlockQuotation`](#InputRichBlockBlockQuotation)
- [`InputRichBlockExpandableBlockQuotation`](#InputRichBlockExpandableBlockQuotation)
- [`InputRichBlockPullQuotation`](#InputRichBlockPullQuotation)
- [`InputRichBlockCollage`](#InputRichBlockCollage)
- [`InputRichBlockSlideshow`](#InputRichBlockSlideshow)
- [`InputRichBlockTable`](#InputRichBlockTable)
- [`InputRichBlockDetails`](#InputRichBlockDetails)
- [`InputRichBlockMap`](#InputRichBlockMap)
- [`InputRichBlockButtons`](#InputRichBlockButtons)
- [`InputRichBlockAnimation`](#InputRichBlockAnimation)
- [`InputRichBlockAudio`](#InputRichBlockAudio)
- [`InputRichBlockDocument`](#InputRichBlockDocument)
- [`InputRichBlockPhoto`](#InputRichBlockPhoto)
- [`InputRichBlockVideo`](#InputRichBlockVideo)
- [`InputRichBlockVoiceNote`](#InputRichBlockVoiceNote)
- [`InputRichBlockThinking`](#InputRichBlockThinking)

[Bot API docs](https://core.telegram.org/bots/api#inputrichblock)

### `InputRichBlockParagraph` { #InputRichBlockParagraph }

Type (tgforge.types).

```python
class InputRichBlockParagraph
InputRichBlockParagraph(*, text: RichText)
```

A text paragraph, corresponding to the HTML tag &lt;p>.

[Bot API docs](https://core.telegram.org/bots/api#inputrichblockparagraph)

### `InputRichBlockSectionHeading` { #InputRichBlockSectionHeading }

Type (tgforge.types).

```python
class InputRichBlockSectionHeading
InputRichBlockSectionHeading(*, text: RichText, size: int)
```

A section heading, corresponding to the HTML tags &lt;h1>, &lt;h2>, &lt;h3>, &lt;h4>, &lt;h5>, or &lt;h6>.

[Bot API docs](https://core.telegram.org/bots/api#inputrichblocksectionheading)

### `InputRichBlockPreformatted` { #InputRichBlockPreformatted }

Type (tgforge.types).

```python
class InputRichBlockPreformatted
InputRichBlockPreformatted(*, text: RichText, language: str | None = None)
```

A preformatted text block, corresponding to the nested HTML tags &lt;pre> and &lt;code>.

[Bot API docs](https://core.telegram.org/bots/api#inputrichblockpreformatted)

### `InputRichBlockFooter` { #InputRichBlockFooter }

Type (tgforge.types).

```python
class InputRichBlockFooter
InputRichBlockFooter(*, text: RichText)
```

A footer, corresponding to the HTML tag &lt;footer>.

[Bot API docs](https://core.telegram.org/bots/api#inputrichblockfooter)

### `InputRichBlockDivider` { #InputRichBlockDivider }

Type (tgforge.types).

```python
class InputRichBlockDivider
InputRichBlockDivider()
```

A divider, corresponding to the HTML tag &lt;hr/>.

[Bot API docs](https://core.telegram.org/bots/api#inputrichblockdivider)

### `InputRichBlockMathematicalExpression` { #InputRichBlockMathematicalExpression }

Type (tgforge.types).

```python
class InputRichBlockMathematicalExpression
InputRichBlockMathematicalExpression(*, expression: str)
```

A block with a mathematical expression in LaTeX format, corresponding to the custom HTML tag &lt;tg-math-block>.

[Bot API docs](https://core.telegram.org/bots/api#inputrichblockmathematicalexpression)

### `InputRichBlockAnchor` { #InputRichBlockAnchor }

Type (tgforge.types).

```python
class InputRichBlockAnchor
InputRichBlockAnchor(*, name: str)
```

A block with an anchor, corresponding to the HTML tag &lt;a> with the attribute name.

[Bot API docs](https://core.telegram.org/bots/api#inputrichblockanchor)

### `InputRichBlockList` { #InputRichBlockList }

Type (tgforge.types).

```python
class InputRichBlockList
InputRichBlockList(*, items: list[InputRichBlockListItem])
```

A list of blocks, corresponding to the HTML tag &lt;ul> or &lt;ol> with multiple nested tags &lt;li>.

[Bot API docs](https://core.telegram.org/bots/api#inputrichblocklist)

### `InputRichBlockBlockQuotation` { #InputRichBlockBlockQuotation }

Type (tgforge.types).

```python
class InputRichBlockBlockQuotation
InputRichBlockBlockQuotation(
    *,
    blocks: list[InputRichBlockParagraph | InputRichBlockSectionHeading | InputRichBlockPreformatted | InputRichBlockFooter | InputRichBlockDivider | InputRichBlockMathematicalExpression | InputRichBlockAnchor | InputRichBlockList | InputRichBlockBlockQuotation | InputRichBlockExpandableBlockQuotation | InputRichBlockPullQuotation | InputRichBlockCollage | InputRichBlockSlideshow | InputRichBlockTable | InputRichBlockDetails | InputRichBlockMap | InputRichBlockButtons | InputRichBlockAnimation | InputRichBlockAudio | InputRichBlockDocument | InputRichBlockPhoto | InputRichBlockVideo | InputRichBlockVoiceNote | InputRichBlockThinking],
    credit: RichText | None = None,
)
```

A block quotation, corresponding to the HTML tag &lt;blockquote>.

[Bot API docs](https://core.telegram.org/bots/api#inputrichblockblockquotation)

### `InputRichBlockExpandableBlockQuotation` { #InputRichBlockExpandableBlockQuotation }

Type (tgforge.types).

```python
class InputRichBlockExpandableBlockQuotation
InputRichBlockExpandableBlockQuotation(
    *,
    blocks: list[InputRichBlockParagraph | InputRichBlockSectionHeading | InputRichBlockPreformatted | InputRichBlockFooter | InputRichBlockDivider | InputRichBlockMathematicalExpression | InputRichBlockAnchor | InputRichBlockList | InputRichBlockBlockQuotation | InputRichBlockExpandableBlockQuotation | InputRichBlockPullQuotation | InputRichBlockCollage | InputRichBlockSlideshow | InputRichBlockTable | InputRichBlockDetails | InputRichBlockMap | InputRichBlockButtons | InputRichBlockAnimation | InputRichBlockAudio | InputRichBlockDocument | InputRichBlockPhoto | InputRichBlockVideo | InputRichBlockVoiceNote | InputRichBlockThinking],
    credit: RichText | None = None,
)
```

A block quotation, corresponding to the HTML tag &lt;blockquote> with the custom attribute "expandable".

[Bot API docs](https://core.telegram.org/bots/api#inputrichblockexpandableblockquotation)

### `InputRichBlockPullQuotation` { #InputRichBlockPullQuotation }

Type (tgforge.types).

```python
class InputRichBlockPullQuotation
InputRichBlockPullQuotation(*, text: RichText, credit: RichText | None = None)
```

A quotation with centered text, loosely corresponding to the HTML tag &lt;aside>.

[Bot API docs](https://core.telegram.org/bots/api#inputrichblockpullquotation)

### `InputRichBlockCollage` { #InputRichBlockCollage }

Type (tgforge.types).

```python
class InputRichBlockCollage
InputRichBlockCollage(
    *,
    blocks: list[InputRichBlockParagraph | InputRichBlockSectionHeading | InputRichBlockPreformatted | InputRichBlockFooter | InputRichBlockDivider | InputRichBlockMathematicalExpression | InputRichBlockAnchor | InputRichBlockList | InputRichBlockBlockQuotation | InputRichBlockExpandableBlockQuotation | InputRichBlockPullQuotation | InputRichBlockCollage | InputRichBlockSlideshow | InputRichBlockTable | InputRichBlockDetails | InputRichBlockMap | InputRichBlockButtons | InputRichBlockAnimation | InputRichBlockAudio | InputRichBlockDocument | InputRichBlockPhoto | InputRichBlockVideo | InputRichBlockVoiceNote | InputRichBlockThinking],
    caption: RichBlockCaption | None = None,
)
```

A collage, corresponding to the custom HTML tag &lt;tg-collage>.

[Bot API docs](https://core.telegram.org/bots/api#inputrichblockcollage)

### `InputRichBlockSlideshow` { #InputRichBlockSlideshow }

Type (tgforge.types).

```python
class InputRichBlockSlideshow
InputRichBlockSlideshow(
    *,
    blocks: list[InputRichBlockParagraph | InputRichBlockSectionHeading | InputRichBlockPreformatted | InputRichBlockFooter | InputRichBlockDivider | InputRichBlockMathematicalExpression | InputRichBlockAnchor | InputRichBlockList | InputRichBlockBlockQuotation | InputRichBlockExpandableBlockQuotation | InputRichBlockPullQuotation | InputRichBlockCollage | InputRichBlockSlideshow | InputRichBlockTable | InputRichBlockDetails | InputRichBlockMap | InputRichBlockButtons | InputRichBlockAnimation | InputRichBlockAudio | InputRichBlockDocument | InputRichBlockPhoto | InputRichBlockVideo | InputRichBlockVoiceNote | InputRichBlockThinking],
    caption: RichBlockCaption | None = None,
)
```

A slideshow, corresponding to the custom HTML tag &lt;tg-slideshow>.

[Bot API docs](https://core.telegram.org/bots/api#inputrichblockslideshow)

### `InputRichBlockTable` { #InputRichBlockTable }

Type (tgforge.types).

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

A table, corresponding to the HTML tag &lt;table>.

[Bot API docs](https://core.telegram.org/bots/api#inputrichblocktable)

### `InputRichBlockDetails` { #InputRichBlockDetails }

Type (tgforge.types).

```python
class InputRichBlockDetails
InputRichBlockDetails(
    *,
    summary: RichText,
    blocks: list[InputRichBlockParagraph | InputRichBlockSectionHeading | InputRichBlockPreformatted | InputRichBlockFooter | InputRichBlockDivider | InputRichBlockMathematicalExpression | InputRichBlockAnchor | InputRichBlockList | InputRichBlockBlockQuotation | InputRichBlockExpandableBlockQuotation | InputRichBlockPullQuotation | InputRichBlockCollage | InputRichBlockSlideshow | InputRichBlockTable | InputRichBlockDetails | InputRichBlockMap | InputRichBlockButtons | InputRichBlockAnimation | InputRichBlockAudio | InputRichBlockDocument | InputRichBlockPhoto | InputRichBlockVideo | InputRichBlockVoiceNote | InputRichBlockThinking],
    is_open: Literal[True] | None = None,
)
```

An expandable block for details disclosure, corresponding to the HTML tag &lt;details>.

[Bot API docs](https://core.telegram.org/bots/api#inputrichblockdetails)

### `InputRichBlockMap` { #InputRichBlockMap }

Type (tgforge.types).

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

A block with a map, corresponding to the custom HTML tag &lt;tg-map>. The map's width and height must not exceed 10000 in total. The width and height ratio must be at most 20.

[Bot API docs](https://core.telegram.org/bots/api#inputrichblockmap)

### `InputRichBlockButtons` { #InputRichBlockButtons }

Type (tgforge.types).

```python
class InputRichBlockButtons
InputRichBlockButtons(
    *,
    buttons: list[RichMessageButton],
    align: Literal['left', 'center', 'right'] | str | None = None,
)
```

A block containing a list of buttons that are shown in one row, corresponding to the custom HTML tag &lt;tg-button-row>.

[Bot API docs](https://core.telegram.org/bots/api#inputrichblockbuttons)

### `InputRichBlockAnimation` { #InputRichBlockAnimation }

Type (tgforge.types).

```python
class InputRichBlockAnimation
InputRichBlockAnimation(*, animation: InputMediaAnimation, caption: RichBlockCaption | None = None)
```

A block with an animation, corresponding to the HTML tag &lt;video>.

[Bot API docs](https://core.telegram.org/bots/api#inputrichblockanimation)

### `InputRichBlockAudio` { #InputRichBlockAudio }

Type (tgforge.types).

```python
class InputRichBlockAudio
InputRichBlockAudio(*, audio: InputMediaAudio, caption: RichBlockCaption | None = None)
```

A block with a music file, corresponding to the HTML tag &lt;audio>.

[Bot API docs](https://core.telegram.org/bots/api#inputrichblockaudio)

### `InputRichBlockDocument` { #InputRichBlockDocument }

Type (tgforge.types).

```python
class InputRichBlockDocument
InputRichBlockDocument(*, document: InputMediaDocument, caption: RichBlockCaption | None = None)
```

A block with a general file, corresponding to the custom HTML tag &lt;tg-document>.

[Bot API docs](https://core.telegram.org/bots/api#inputrichblockdocument)

### `InputRichBlockPhoto` { #InputRichBlockPhoto }

Type (tgforge.types).

```python
class InputRichBlockPhoto
InputRichBlockPhoto(*, photo: InputMediaPhoto, caption: RichBlockCaption | None = None)
```

A block with a photo, corresponding to the HTML tag &lt;img>.

[Bot API docs](https://core.telegram.org/bots/api#inputrichblockphoto)

### `InputRichBlockVideo` { #InputRichBlockVideo }

Type (tgforge.types).

```python
class InputRichBlockVideo
InputRichBlockVideo(*, video: InputMediaVideo, caption: RichBlockCaption | None = None)
```

A block with a video, corresponding to the HTML tag &lt;video>.

[Bot API docs](https://core.telegram.org/bots/api#inputrichblockvideo)

### `InputRichBlockVoiceNote` { #InputRichBlockVoiceNote }

Type (tgforge.types).

```python
class InputRichBlockVoiceNote
InputRichBlockVoiceNote(*, voice_note: InputMediaVoiceNote, caption: RichBlockCaption | None = None)
```

A block with a voice note, corresponding to the HTML tag &lt;audio>.

[Bot API docs](https://core.telegram.org/bots/api#inputrichblockvoicenote)

### `InputRichBlockThinking` { #InputRichBlockThinking }

Type (tgforge.types).

```python
class InputRichBlockThinking
InputRichBlockThinking(*, text: RichText)
```

A block with a “Thinking…” placeholder, corresponding to the custom HTML tag &lt;tg-thinking>. The block may be used only in sendRichMessageDraft; therefore, it can't be received in messages. See <https://t.me/addemoji/AIActions> for examples of custom emoji that are recommended for usage in the block.

[Bot API docs](https://core.telegram.org/bots/api#inputrichblockthinking)

### `InlineQuery` { #InlineQuery }

Type (tgforge.types).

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

This object represents an incoming inline query. When the user sends an empty query, your bot could return some default or trending results.

[Bot API docs](https://core.telegram.org/bots/api#inlinequery)

### `InlineQueryResultsButton` { #InlineQueryResultsButton }

Type (tgforge.types).

```python
class InlineQueryResultsButton
InlineQueryResultsButton(*, text: str, web_app: WebAppInfo | None = None, start_parameter: str | None = None)
```

This object represents a button to be shown above inline query results. You must use exactly one of the optional fields.

[Bot API docs](https://core.telegram.org/bots/api#inlinequeryresultsbutton)

### `InlineQueryResult` { #InlineQueryResult }

Type (tgforge.types).

```python
InlineQueryResult = (
    InlineQueryResultCachedAudio
    | InlineQueryResultCachedDocument
    | InlineQueryResultCachedGif
    | InlineQueryResultCachedMpeg4Gif
    | InlineQueryResultCachedPhoto
    | InlineQueryResultCachedSticker
    | InlineQueryResultCachedVideo
    | InlineQueryResultCachedVoice
    | InlineQueryResultArticle
    | InlineQueryResultAudio
    | InlineQueryResultContact
    | InlineQueryResultGame
    | InlineQueryResultDocument
    | InlineQueryResultGif
    | InlineQueryResultLocation
    | InlineQueryResultMpeg4Gif
    | InlineQueryResultPhoto
    | InlineQueryResultVenue
    | InlineQueryResultVideo
    | InlineQueryResultVoice
)
```

This object represents one result of an inline query. Telegram clients currently support results of the following 20 types:

Note: All URLs passed in inline query results will be available to end users and therefore must be assumed to be public.

- [`InlineQueryResultCachedAudio`](#InlineQueryResultCachedAudio)
- [`InlineQueryResultCachedDocument`](#InlineQueryResultCachedDocument)
- [`InlineQueryResultCachedGif`](#InlineQueryResultCachedGif)
- [`InlineQueryResultCachedMpeg4Gif`](#InlineQueryResultCachedMpeg4Gif)
- [`InlineQueryResultCachedPhoto`](#InlineQueryResultCachedPhoto)
- [`InlineQueryResultCachedSticker`](#InlineQueryResultCachedSticker)
- [`InlineQueryResultCachedVideo`](#InlineQueryResultCachedVideo)
- [`InlineQueryResultCachedVoice`](#InlineQueryResultCachedVoice)
- [`InlineQueryResultArticle`](#InlineQueryResultArticle)
- [`InlineQueryResultAudio`](#InlineQueryResultAudio)
- [`InlineQueryResultContact`](#InlineQueryResultContact)
- [`InlineQueryResultGame`](#InlineQueryResultGame)
- [`InlineQueryResultDocument`](#InlineQueryResultDocument)
- [`InlineQueryResultGif`](#InlineQueryResultGif)
- [`InlineQueryResultLocation`](#InlineQueryResultLocation)
- [`InlineQueryResultMpeg4Gif`](#InlineQueryResultMpeg4Gif)
- [`InlineQueryResultPhoto`](#InlineQueryResultPhoto)
- [`InlineQueryResultVenue`](#InlineQueryResultVenue)
- [`InlineQueryResultVideo`](#InlineQueryResultVideo)
- [`InlineQueryResultVoice`](#InlineQueryResultVoice)

[Bot API docs](https://core.telegram.org/bots/api#inlinequeryresult)

### `InlineQueryResultArticle` { #InlineQueryResultArticle }

Type (tgforge.types).

```python
class InlineQueryResultArticle
InlineQueryResultArticle(
    *,
    id: str,
    title: str,
    input_message_content: InputTextMessageContent | InputRichMessageContent | InputLocationMessageContent | InputVenueMessageContent | InputContactMessageContent | InputInvoiceMessageContent | InputWidgetMessageContent | InputSharedWidgetMessageContent,
    reply_markup: InlineKeyboardMarkup | None = None,
    url: str | None = None,
    description: str | None = None,
    thumbnail_url: str | None = None,
    thumbnail_width: int | None = None,
    thumbnail_height: int | None = None,
)
```

Represents a link to an article or web page.

[Bot API docs](https://core.telegram.org/bots/api#inlinequeryresultarticle)

### `InlineQueryResultPhoto` { #InlineQueryResultPhoto }

Type (tgforge.types).

```python
class InlineQueryResultPhoto
InlineQueryResultPhoto(
    *,
    id: str,
    photo_url: str,
    thumbnail_url: str,
    photo_width: int | None = None,
    photo_height: int | None = None,
    title: str | None = None,
    description: str | None = None,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: list[MessageEntity] | None = None,
    show_caption_above_media: bool | None = None,
    reply_markup: InlineKeyboardMarkup | None = None,
    input_message_content: InputTextMessageContent | InputRichMessageContent | InputLocationMessageContent | InputVenueMessageContent | InputContactMessageContent | InputInvoiceMessageContent | InputWidgetMessageContent | InputSharedWidgetMessageContent | None = None,
)
```

Represents a link to a photo. By default, this photo will be sent by the user with an optional caption. Alternatively, you can use input_message_content to send a message with the specified content instead of the photo.

[Bot API docs](https://core.telegram.org/bots/api#inlinequeryresultphoto)

### `InlineQueryResultGif` { #InlineQueryResultGif }

Type (tgforge.types).

```python
class InlineQueryResultGif
InlineQueryResultGif(
    *,
    id: str,
    gif_url: str,
    gif_width: int | None = None,
    gif_height: int | None = None,
    gif_duration: int | None = None,
    thumbnail_url: str,
    thumbnail_mime_type: Literal['image/jpeg', 'image/gif', 'video/mp4'] | str | None = None,
    title: str | None = None,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: list[MessageEntity] | None = None,
    show_caption_above_media: bool | None = None,
    reply_markup: InlineKeyboardMarkup | None = None,
    input_message_content: InputTextMessageContent | InputRichMessageContent | InputLocationMessageContent | InputVenueMessageContent | InputContactMessageContent | InputInvoiceMessageContent | InputWidgetMessageContent | InputSharedWidgetMessageContent | None = None,
)
```

Represents a link to an animated GIF file. By default, this animated GIF file will be sent by the user with an optional caption. Alternatively, you can use input_message_content to send a message with the specified content instead of the animation.

[Bot API docs](https://core.telegram.org/bots/api#inlinequeryresultgif)

### `InlineQueryResultMpeg4Gif` { #InlineQueryResultMpeg4Gif }

Type (tgforge.types).

```python
class InlineQueryResultMpeg4Gif
InlineQueryResultMpeg4Gif(
    *,
    id: str,
    mpeg4_url: str,
    mpeg4_width: int | None = None,
    mpeg4_height: int | None = None,
    mpeg4_duration: int | None = None,
    thumbnail_url: str,
    thumbnail_mime_type: Literal['image/jpeg', 'image/gif', 'video/mp4'] | str | None = None,
    title: str | None = None,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: list[MessageEntity] | None = None,
    show_caption_above_media: bool | None = None,
    reply_markup: InlineKeyboardMarkup | None = None,
    input_message_content: InputTextMessageContent | InputRichMessageContent | InputLocationMessageContent | InputVenueMessageContent | InputContactMessageContent | InputInvoiceMessageContent | InputWidgetMessageContent | InputSharedWidgetMessageContent | None = None,
)
```

Represents a link to a video animation (H.264/MPEG-4 AVC video without sound). By default, this animated MPEG-4 file will be sent by the user with an optional caption. Alternatively, you can use input_message_content to send a message with the specified content instead of the animation.

[Bot API docs](https://core.telegram.org/bots/api#inlinequeryresultmpeg4gif)

### `InlineQueryResultVideo` { #InlineQueryResultVideo }

Type (tgforge.types).

```python
class InlineQueryResultVideo
InlineQueryResultVideo(
    *,
    id: str,
    video_url: str,
    mime_type: Literal['text/html', 'video/mp4'] | str,
    thumbnail_url: str,
    title: str,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: list[MessageEntity] | None = None,
    show_caption_above_media: bool | None = None,
    video_width: int | None = None,
    video_height: int | None = None,
    video_duration: int | None = None,
    description: str | None = None,
    reply_markup: InlineKeyboardMarkup | None = None,
    input_message_content: InputTextMessageContent | InputRichMessageContent | InputLocationMessageContent | InputVenueMessageContent | InputContactMessageContent | InputInvoiceMessageContent | InputWidgetMessageContent | InputSharedWidgetMessageContent | None = None,
)
```

Represents a link to a page containing an embedded video player or a video file. By default, this video file will be sent by the user with an optional caption. Alternatively, you can use input_message_content to send a message with the specified content instead of the video.

If an InlineQueryResultVideo message contains an embedded video (e.g., YouTube), you must replace its content using input_message_content.

[Bot API docs](https://core.telegram.org/bots/api#inlinequeryresultvideo)

### `InlineQueryResultAudio` { #InlineQueryResultAudio }

Type (tgforge.types).

```python
class InlineQueryResultAudio
InlineQueryResultAudio(
    *,
    id: str,
    audio_url: str,
    title: str,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: list[MessageEntity] | None = None,
    performer: str | None = None,
    audio_duration: int | None = None,
    reply_markup: InlineKeyboardMarkup | None = None,
    input_message_content: InputTextMessageContent | InputRichMessageContent | InputLocationMessageContent | InputVenueMessageContent | InputContactMessageContent | InputInvoiceMessageContent | InputWidgetMessageContent | InputSharedWidgetMessageContent | None = None,
)
```

Represents a link to an MP3 audio file. By default, this audio file will be sent by the user. Alternatively, you can use input_message_content to send a message with the specified content instead of the audio.

[Bot API docs](https://core.telegram.org/bots/api#inlinequeryresultaudio)

### `InlineQueryResultVoice` { #InlineQueryResultVoice }

Type (tgforge.types).

```python
class InlineQueryResultVoice
InlineQueryResultVoice(
    *,
    id: str,
    voice_url: str,
    title: str,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: list[MessageEntity] | None = None,
    voice_duration: int | None = None,
    reply_markup: InlineKeyboardMarkup | None = None,
    input_message_content: InputTextMessageContent | InputRichMessageContent | InputLocationMessageContent | InputVenueMessageContent | InputContactMessageContent | InputInvoiceMessageContent | InputWidgetMessageContent | InputSharedWidgetMessageContent | None = None,
)
```

Represents a link to a voice recording in an .OGG container encoded with OPUS. By default, this voice recording will be sent by the user. Alternatively, you can use input_message_content to send a message with the specified content instead of the voice message.

[Bot API docs](https://core.telegram.org/bots/api#inlinequeryresultvoice)

### `InlineQueryResultDocument` { #InlineQueryResultDocument }

Type (tgforge.types).

```python
class InlineQueryResultDocument
InlineQueryResultDocument(
    *,
    id: str,
    title: str,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: list[MessageEntity] | None = None,
    document_url: str,
    mime_type: Literal['application/pdf', 'application/zip'] | str,
    description: str | None = None,
    reply_markup: InlineKeyboardMarkup | None = None,
    input_message_content: InputTextMessageContent | InputRichMessageContent | InputLocationMessageContent | InputVenueMessageContent | InputContactMessageContent | InputInvoiceMessageContent | InputWidgetMessageContent | InputSharedWidgetMessageContent | None = None,
    thumbnail_url: str | None = None,
    thumbnail_width: int | None = None,
    thumbnail_height: int | None = None,
)
```

Represents a link to a file. By default, this file will be sent by the user with an optional caption. Alternatively, you can use input_message_content to send a message with the specified content instead of the file. Currently, only .PDF and .ZIP files can be sent using this method.

[Bot API docs](https://core.telegram.org/bots/api#inlinequeryresultdocument)

### `InlineQueryResultLocation` { #InlineQueryResultLocation }

Type (tgforge.types).

```python
class InlineQueryResultLocation
InlineQueryResultLocation(
    *,
    id: str,
    latitude: float,
    longitude: float,
    title: str,
    horizontal_accuracy: float | None = None,
    live_period: int | None = None,
    heading: int | None = None,
    proximity_alert_radius: int | None = None,
    reply_markup: InlineKeyboardMarkup | None = None,
    input_message_content: InputTextMessageContent | InputRichMessageContent | InputLocationMessageContent | InputVenueMessageContent | InputContactMessageContent | InputInvoiceMessageContent | InputWidgetMessageContent | InputSharedWidgetMessageContent | None = None,
    thumbnail_url: str | None = None,
    thumbnail_width: int | None = None,
    thumbnail_height: int | None = None,
)
```

Represents a location on a map. By default, the location will be sent by the user. Alternatively, you can use input_message_content to send a message with the specified content instead of the location.

[Bot API docs](https://core.telegram.org/bots/api#inlinequeryresultlocation)

### `InlineQueryResultVenue` { #InlineQueryResultVenue }

Type (tgforge.types).

```python
class InlineQueryResultVenue
InlineQueryResultVenue(
    *,
    id: str,
    latitude: float,
    longitude: float,
    title: str,
    address: str,
    foursquare_id: str | None = None,
    foursquare_type: str | None = None,
    google_place_id: str | None = None,
    google_place_type: str | None = None,
    reply_markup: InlineKeyboardMarkup | None = None,
    input_message_content: InputTextMessageContent | InputRichMessageContent | InputLocationMessageContent | InputVenueMessageContent | InputContactMessageContent | InputInvoiceMessageContent | InputWidgetMessageContent | InputSharedWidgetMessageContent | None = None,
    thumbnail_url: str | None = None,
    thumbnail_width: int | None = None,
    thumbnail_height: int | None = None,
)
```

Represents a venue. By default, the venue will be sent by the user. Alternatively, you can use input_message_content to send a message with the specified content instead of the venue.

[Bot API docs](https://core.telegram.org/bots/api#inlinequeryresultvenue)

### `InlineQueryResultContact` { #InlineQueryResultContact }

Type (tgforge.types).

```python
class InlineQueryResultContact
InlineQueryResultContact(
    *,
    id: str,
    phone_number: str,
    first_name: str,
    last_name: str | None = None,
    vcard: str | None = None,
    reply_markup: InlineKeyboardMarkup | None = None,
    input_message_content: InputTextMessageContent | InputRichMessageContent | InputLocationMessageContent | InputVenueMessageContent | InputContactMessageContent | InputInvoiceMessageContent | InputWidgetMessageContent | InputSharedWidgetMessageContent | None = None,
    thumbnail_url: str | None = None,
    thumbnail_width: int | None = None,
    thumbnail_height: int | None = None,
)
```

Represents a contact with a phone number. By default, this contact will be sent by the user. Alternatively, you can use input_message_content to send a message with the specified content instead of the contact.

[Bot API docs](https://core.telegram.org/bots/api#inlinequeryresultcontact)

### `InlineQueryResultGame` { #InlineQueryResultGame }

Type (tgforge.types).

```python
class InlineQueryResultGame
InlineQueryResultGame(*, id: str, game_short_name: str, reply_markup: InlineKeyboardMarkup | None = None)
```

Represents a Game.

[Bot API docs](https://core.telegram.org/bots/api#inlinequeryresultgame)

### `InlineQueryResultCachedPhoto` { #InlineQueryResultCachedPhoto }

Type (tgforge.types).

```python
class InlineQueryResultCachedPhoto
InlineQueryResultCachedPhoto(
    *,
    id: str,
    photo_file_id: str,
    title: str | None = None,
    description: str | None = None,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: list[MessageEntity] | None = None,
    show_caption_above_media: bool | None = None,
    reply_markup: InlineKeyboardMarkup | None = None,
    input_message_content: InputTextMessageContent | InputRichMessageContent | InputLocationMessageContent | InputVenueMessageContent | InputContactMessageContent | InputInvoiceMessageContent | InputWidgetMessageContent | InputSharedWidgetMessageContent | None = None,
)
```

Represents a link to a photo stored on the Telegram servers. By default, this photo will be sent by the user with an optional caption. Alternatively, you can use input_message_content to send a message with the specified content instead of the photo.

[Bot API docs](https://core.telegram.org/bots/api#inlinequeryresultcachedphoto)

### `InlineQueryResultCachedGif` { #InlineQueryResultCachedGif }

Type (tgforge.types).

```python
class InlineQueryResultCachedGif
InlineQueryResultCachedGif(
    *,
    id: str,
    gif_file_id: str,
    title: str | None = None,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: list[MessageEntity] | None = None,
    show_caption_above_media: bool | None = None,
    reply_markup: InlineKeyboardMarkup | None = None,
    input_message_content: InputTextMessageContent | InputRichMessageContent | InputLocationMessageContent | InputVenueMessageContent | InputContactMessageContent | InputInvoiceMessageContent | InputWidgetMessageContent | InputSharedWidgetMessageContent | None = None,
)
```

Represents a link to an animated GIF file stored on the Telegram servers. By default, this animated GIF file will be sent by the user with an optional caption. Alternatively, you can use input_message_content to send a message with the specified content instead of the animation.

[Bot API docs](https://core.telegram.org/bots/api#inlinequeryresultcachedgif)

### `InlineQueryResultCachedMpeg4Gif` { #InlineQueryResultCachedMpeg4Gif }

Type (tgforge.types).

```python
class InlineQueryResultCachedMpeg4Gif
InlineQueryResultCachedMpeg4Gif(
    *,
    id: str,
    mpeg4_file_id: str,
    title: str | None = None,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: list[MessageEntity] | None = None,
    show_caption_above_media: bool | None = None,
    reply_markup: InlineKeyboardMarkup | None = None,
    input_message_content: InputTextMessageContent | InputRichMessageContent | InputLocationMessageContent | InputVenueMessageContent | InputContactMessageContent | InputInvoiceMessageContent | InputWidgetMessageContent | InputSharedWidgetMessageContent | None = None,
)
```

Represents a link to a video animation (H.264/MPEG-4 AVC video without sound) stored on the Telegram servers. By default, this animated MPEG-4 file will be sent by the user with an optional caption. Alternatively, you can use input_message_content to send a message with the specified content instead of the animation.

[Bot API docs](https://core.telegram.org/bots/api#inlinequeryresultcachedmpeg4gif)

### `InlineQueryResultCachedSticker` { #InlineQueryResultCachedSticker }

Type (tgforge.types).

```python
class InlineQueryResultCachedSticker
InlineQueryResultCachedSticker(
    *,
    id: str,
    sticker_file_id: str,
    reply_markup: InlineKeyboardMarkup | None = None,
    input_message_content: InputTextMessageContent | InputRichMessageContent | InputLocationMessageContent | InputVenueMessageContent | InputContactMessageContent | InputInvoiceMessageContent | InputWidgetMessageContent | InputSharedWidgetMessageContent | None = None,
)
```

Represents a link to a sticker stored on the Telegram servers. By default, this sticker will be sent by the user. Alternatively, you can use input_message_content to send a message with the specified content instead of the sticker.

[Bot API docs](https://core.telegram.org/bots/api#inlinequeryresultcachedsticker)

### `InlineQueryResultCachedDocument` { #InlineQueryResultCachedDocument }

Type (tgforge.types).

```python
class InlineQueryResultCachedDocument
InlineQueryResultCachedDocument(
    *,
    id: str,
    title: str,
    document_file_id: str,
    description: str | None = None,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: list[MessageEntity] | None = None,
    reply_markup: InlineKeyboardMarkup | None = None,
    input_message_content: InputTextMessageContent | InputRichMessageContent | InputLocationMessageContent | InputVenueMessageContent | InputContactMessageContent | InputInvoiceMessageContent | InputWidgetMessageContent | InputSharedWidgetMessageContent | None = None,
)
```

Represents a link to a file stored on the Telegram servers. By default, this file will be sent by the user with an optional caption. Alternatively, you can use input_message_content to send a message with the specified content instead of the file.

[Bot API docs](https://core.telegram.org/bots/api#inlinequeryresultcacheddocument)

### `InlineQueryResultCachedVideo` { #InlineQueryResultCachedVideo }

Type (tgforge.types).

```python
class InlineQueryResultCachedVideo
InlineQueryResultCachedVideo(
    *,
    id: str,
    video_file_id: str,
    title: str,
    description: str | None = None,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: list[MessageEntity] | None = None,
    show_caption_above_media: bool | None = None,
    reply_markup: InlineKeyboardMarkup | None = None,
    input_message_content: InputTextMessageContent | InputRichMessageContent | InputLocationMessageContent | InputVenueMessageContent | InputContactMessageContent | InputInvoiceMessageContent | InputWidgetMessageContent | InputSharedWidgetMessageContent | None = None,
)
```

Represents a link to a video file stored on the Telegram servers. By default, this video file will be sent by the user with an optional caption. Alternatively, you can use input_message_content to send a message with the specified content instead of the video.

[Bot API docs](https://core.telegram.org/bots/api#inlinequeryresultcachedvideo)

### `InlineQueryResultCachedVoice` { #InlineQueryResultCachedVoice }

Type (tgforge.types).

```python
class InlineQueryResultCachedVoice
InlineQueryResultCachedVoice(
    *,
    id: str,
    voice_file_id: str,
    title: str,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: list[MessageEntity] | None = None,
    reply_markup: InlineKeyboardMarkup | None = None,
    input_message_content: InputTextMessageContent | InputRichMessageContent | InputLocationMessageContent | InputVenueMessageContent | InputContactMessageContent | InputInvoiceMessageContent | InputWidgetMessageContent | InputSharedWidgetMessageContent | None = None,
)
```

Represents a link to a voice message stored on the Telegram servers. By default, this voice message will be sent by the user. Alternatively, you can use input_message_content to send a message with the specified content instead of the voice message.

[Bot API docs](https://core.telegram.org/bots/api#inlinequeryresultcachedvoice)

### `InlineQueryResultCachedAudio` { #InlineQueryResultCachedAudio }

Type (tgforge.types).

```python
class InlineQueryResultCachedAudio
InlineQueryResultCachedAudio(
    *,
    id: str,
    audio_file_id: str,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: list[MessageEntity] | None = None,
    reply_markup: InlineKeyboardMarkup | None = None,
    input_message_content: InputTextMessageContent | InputRichMessageContent | InputLocationMessageContent | InputVenueMessageContent | InputContactMessageContent | InputInvoiceMessageContent | InputWidgetMessageContent | InputSharedWidgetMessageContent | None = None,
)
```

Represents a link to an MP3 audio file stored on the Telegram servers. By default, this audio file will be sent by the user. Alternatively, you can use input_message_content to send a message with the specified content instead of the audio.

[Bot API docs](https://core.telegram.org/bots/api#inlinequeryresultcachedaudio)

### `InputMessageContent` { #InputMessageContent }

Type (tgforge.types).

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

This object represents the content of a message to be sent as a result of an inline query. Telegram clients currently support the following types:

- [`InputTextMessageContent`](#InputTextMessageContent)
- [`InputRichMessageContent`](#InputRichMessageContent)
- [`InputLocationMessageContent`](#InputLocationMessageContent)
- [`InputVenueMessageContent`](#InputVenueMessageContent)
- [`InputContactMessageContent`](#InputContactMessageContent)
- [`InputInvoiceMessageContent`](#InputInvoiceMessageContent)
- [`InputWidgetMessageContent`](#InputWidgetMessageContent)
- [`InputSharedWidgetMessageContent`](#InputSharedWidgetMessageContent)

[Bot API docs](https://core.telegram.org/bots/api#inputmessagecontent)

### `InputTextMessageContent` { #InputTextMessageContent }

Type (tgforge.types).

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

Represents the content of a text message to be sent as the result of an inline query.

[Bot API docs](https://core.telegram.org/bots/api#inputtextmessagecontent)

### `InputRichMessageContent` { #InputRichMessageContent }

Type (tgforge.types).

```python
class InputRichMessageContent
InputRichMessageContent(*, rich_message: InputRichMessage)
```

Represents the content of a rich message to be sent as the result of an inline query.

[Bot API docs](https://core.telegram.org/bots/api#inputrichmessagecontent)

### `InputLocationMessageContent` { #InputLocationMessageContent }

Type (tgforge.types).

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

Represents the content of a location message to be sent as the result of an inline query.

[Bot API docs](https://core.telegram.org/bots/api#inputlocationmessagecontent)

### `InputVenueMessageContent` { #InputVenueMessageContent }

Type (tgforge.types).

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

Represents the content of a venue message to be sent as the result of an inline query.

[Bot API docs](https://core.telegram.org/bots/api#inputvenuemessagecontent)

### `InputContactMessageContent` { #InputContactMessageContent }

Type (tgforge.types).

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

Represents the content of a contact message to be sent as the result of an inline query.

[Bot API docs](https://core.telegram.org/bots/api#inputcontactmessagecontent)

### `InputInvoiceMessageContent` { #InputInvoiceMessageContent }

Type (tgforge.types).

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

Represents the content of an invoice message to be sent as the result of an inline query.

[Bot API docs](https://core.telegram.org/bots/api#inputinvoicemessagecontent)

### `InputWidgetMessageContent` { #InputWidgetMessageContent }

Type (tgforge.types).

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

Represents the content of a message with an HTML widget to be sent as the result of an inline query. Currently, widgets can't be sent in response to inline queries in the production environment.

[Bot API docs](https://core.telegram.org/bots/api#inputwidgetmessagecontent)

### `InputSharedWidgetMessageContent` { #InputSharedWidgetMessageContent }

Type (tgforge.types).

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

Represents the content of a message with a shared widget to be sent as the result of an inline query. Currently, widgets can't be sent in response to inline queries in the production environment.

[Bot API docs](https://core.telegram.org/bots/api#inputsharedwidgetmessagecontent)

### `ChosenInlineResult` { #ChosenInlineResult }

Type (tgforge.types).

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

Represents a result of an inline query that was chosen by the user and sent to their chat partner.

Note: It is necessary to enable inline feedback via @BotFather or using the parameter inline_feedback_share_denominator of the method setMySettings in order to receive these objects in updates.

[Bot API docs](https://core.telegram.org/bots/api#choseninlineresult)

### `LabeledPrice` { #LabeledPrice }

Type (tgforge.types).

```python
class LabeledPrice
LabeledPrice(*, label: str, amount: int)
```

This object represents a portion of the price for goods or services.

[Bot API docs](https://core.telegram.org/bots/api#labeledprice)

### `Invoice` { #Invoice }

Type (tgforge.types).

```python
class Invoice
Invoice(*, title: str, description: str, start_parameter: str, currency: str, total_amount: int)
```

This object contains basic information about an invoice.

[Bot API docs](https://core.telegram.org/bots/api#invoice)

### `ShippingAddress` { #ShippingAddress }

Type (tgforge.types).

```python
class ShippingAddress
ShippingAddress(*, country_code: str, state: str, city: str, street_line1: str, street_line2: str, post_code: str)
```

This object represents a shipping address.

[Bot API docs](https://core.telegram.org/bots/api#shippingaddress)

### `OrderInfo` { #OrderInfo }

Type (tgforge.types).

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

This object represents information about an order.

[Bot API docs](https://core.telegram.org/bots/api#orderinfo)

### `ShippingOption` { #ShippingOption }

Type (tgforge.types).

```python
class ShippingOption
ShippingOption(*, id: str, title: str, prices: list[LabeledPrice])
```

This object represents one shipping option.

[Bot API docs](https://core.telegram.org/bots/api#shippingoption)

### `SuccessfulPayment` { #SuccessfulPayment }

Type (tgforge.types).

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

This object contains basic information about a successful payment. Note that if the buyer initiates a chargeback with the relevant payment provider following this transaction, the funds may be debited from your balance. This is outside of Telegram's control.

[Bot API docs](https://core.telegram.org/bots/api#successfulpayment)

### `RefundedPayment` { #RefundedPayment }

Type (tgforge.types).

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

This object contains basic information about a refunded payment.

[Bot API docs](https://core.telegram.org/bots/api#refundedpayment)

### `ShippingQuery` { #ShippingQuery }

Type (tgforge.types).

```python
class ShippingQuery
ShippingQuery(*, id: str, from_user: User, invoice_payload: str, shipping_address: ShippingAddress)
```

This object contains information about an incoming shipping query.

[Bot API docs](https://core.telegram.org/bots/api#shippingquery)

### `PreCheckoutQuery` { #PreCheckoutQuery }

Type (tgforge.types).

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

This object contains information about an incoming pre-checkout query.

[Bot API docs](https://core.telegram.org/bots/api#precheckoutquery)

### `PaidMediaPurchased` { #PaidMediaPurchased }

Type (tgforge.types).

```python
class PaidMediaPurchased
PaidMediaPurchased(*, from_user: User, paid_media_payload: str)
```

This object contains information about a paid media purchase.

[Bot API docs](https://core.telegram.org/bots/api#paidmediapurchased)

### `RevenueWithdrawalState` { #RevenueWithdrawalState }

Type (tgforge.types).

```python
RevenueWithdrawalState = RevenueWithdrawalStatePending | RevenueWithdrawalStateSucceeded | RevenueWithdrawalStateFailed
```

This object describes the state of a revenue withdrawal operation. Currently, it can be one of

- [`RevenueWithdrawalStatePending`](#RevenueWithdrawalStatePending)
- [`RevenueWithdrawalStateSucceeded`](#RevenueWithdrawalStateSucceeded)
- [`RevenueWithdrawalStateFailed`](#RevenueWithdrawalStateFailed)

[Bot API docs](https://core.telegram.org/bots/api#revenuewithdrawalstate)

### `RevenueWithdrawalStatePending` { #RevenueWithdrawalStatePending }

Type (tgforge.types).

```python
class RevenueWithdrawalStatePending
RevenueWithdrawalStatePending()
```

The withdrawal is in progress.

[Bot API docs](https://core.telegram.org/bots/api#revenuewithdrawalstatepending)

### `RevenueWithdrawalStateSucceeded` { #RevenueWithdrawalStateSucceeded }

Type (tgforge.types).

```python
class RevenueWithdrawalStateSucceeded
RevenueWithdrawalStateSucceeded(*, date: int, url: str)
```

The withdrawal succeeded.

[Bot API docs](https://core.telegram.org/bots/api#revenuewithdrawalstatesucceeded)

### `RevenueWithdrawalStateFailed` { #RevenueWithdrawalStateFailed }

Type (tgforge.types).

```python
class RevenueWithdrawalStateFailed
RevenueWithdrawalStateFailed()
```

The withdrawal failed and the transaction was refunded.

[Bot API docs](https://core.telegram.org/bots/api#revenuewithdrawalstatefailed)

### `AffiliateInfo` { #AffiliateInfo }

Type (tgforge.types).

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

Contains information about the affiliate that received a commission via this transaction.

[Bot API docs](https://core.telegram.org/bots/api#affiliateinfo)

### `TransactionPartner` { #TransactionPartner }

Type (tgforge.types).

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

This object describes the source of a transaction, or its recipient for outgoing transactions. Currently, it can be one of

- [`TransactionPartnerUser`](#TransactionPartnerUser)
- [`TransactionPartnerChat`](#TransactionPartnerChat)
- [`TransactionPartnerAffiliateProgram`](#TransactionPartnerAffiliateProgram)
- [`TransactionPartnerFragment`](#TransactionPartnerFragment)
- [`TransactionPartnerTelegramAds`](#TransactionPartnerTelegramAds)
- [`TransactionPartnerTelegramApi`](#TransactionPartnerTelegramApi)
- [`TransactionPartnerOther`](#TransactionPartnerOther)

[Bot API docs](https://core.telegram.org/bots/api#transactionpartner)

### `TransactionPartnerUser` { #TransactionPartnerUser }

Type (tgforge.types).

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

Describes a transaction with a user.

[Bot API docs](https://core.telegram.org/bots/api#transactionpartneruser)

### `TransactionPartnerChat` { #TransactionPartnerChat }

Type (tgforge.types).

```python
class TransactionPartnerChat
TransactionPartnerChat(*, chat: Chat, gift: Gift | None = None)
```

Describes a transaction with a chat.

[Bot API docs](https://core.telegram.org/bots/api#transactionpartnerchat)

### `TransactionPartnerAffiliateProgram` { #TransactionPartnerAffiliateProgram }

Type (tgforge.types).

```python
class TransactionPartnerAffiliateProgram
TransactionPartnerAffiliateProgram(*, sponsor_user: User | None = None, commission_per_mille: int)
```

Describes the affiliate program that issued the affiliate commission received via this transaction.

[Bot API docs](https://core.telegram.org/bots/api#transactionpartneraffiliateprogram)

### `TransactionPartnerFragment` { #TransactionPartnerFragment }

Type (tgforge.types).

```python
class TransactionPartnerFragment
TransactionPartnerFragment(
    *,
    withdrawal_state: RevenueWithdrawalStatePending | RevenueWithdrawalStateSucceeded | RevenueWithdrawalStateFailed | None = None,
)
```

Describes a withdrawal transaction with Fragment.

[Bot API docs](https://core.telegram.org/bots/api#transactionpartnerfragment)

### `TransactionPartnerTelegramAds` { #TransactionPartnerTelegramAds }

Type (tgforge.types).

```python
class TransactionPartnerTelegramAds
TransactionPartnerTelegramAds()
```

Describes a withdrawal transaction to the Telegram Ads platform.

[Bot API docs](https://core.telegram.org/bots/api#transactionpartnertelegramads)

### `TransactionPartnerTelegramApi` { #TransactionPartnerTelegramApi }

Type (tgforge.types).

```python
class TransactionPartnerTelegramApi
TransactionPartnerTelegramApi(*, request_count: int)
```

Describes a transaction with payment for paid broadcasting.

[Bot API docs](https://core.telegram.org/bots/api#transactionpartnertelegramapi)

### `TransactionPartnerOther` { #TransactionPartnerOther }

Type (tgforge.types).

```python
class TransactionPartnerOther
TransactionPartnerOther()
```

Describes a transaction with an unknown source or recipient.

[Bot API docs](https://core.telegram.org/bots/api#transactionpartnerother)

### `StarTransaction` { #StarTransaction }

Type (tgforge.types).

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

Describes a Telegram Star transaction. Note that if the buyer initiates a chargeback with the payment provider from whom they acquired Stars (e.g., Apple, Google) following this transaction, the refunded Stars will be deducted from the bot's balance. This is outside of Telegram's control.

[Bot API docs](https://core.telegram.org/bots/api#startransaction)

### `StarTransactions` { #StarTransactions }

Type (tgforge.types).

```python
class StarTransactions
StarTransactions(*, transactions: list[StarTransaction])
```

Contains a list of Telegram Star transactions.

[Bot API docs](https://core.telegram.org/bots/api#startransactions)

### `PassportData` { #PassportData }

Type (tgforge.types).

```python
class PassportData
PassportData(*, data: list[EncryptedPassportElement], credentials: EncryptedCredentials)
```

Describes Telegram Passport data shared with the bot by the user.

[Bot API docs](https://core.telegram.org/bots/api#passportdata)

### `PassportFile` { #PassportFile }

Type (tgforge.types).

```python
class PassportFile
PassportFile(*, file_id: str, file_unique_id: str, file_size: int, file_date: int)
```

This object represents a file uploaded to Telegram Passport. Currently all Telegram Passport files are in JPEG format when decrypted and don't exceed 10MB.

[Bot API docs](https://core.telegram.org/bots/api#passportfile)

### `EncryptedPassportElement` { #EncryptedPassportElement }

Type (tgforge.types).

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

Describes documents or other Telegram Passport elements shared with the bot by the user.

[Bot API docs](https://core.telegram.org/bots/api#encryptedpassportelement)

### `EncryptedCredentials` { #EncryptedCredentials }

Type (tgforge.types).

```python
class EncryptedCredentials
EncryptedCredentials(*, data: str, hash: str, secret: str)
```

Describes data required for decrypting and authenticating EncryptedPassportElement. See the Telegram Passport Documentation for a complete description of the data decryption and authentication processes.

[Bot API docs](https://core.telegram.org/bots/api#encryptedcredentials)

### `PassportElementError` { #PassportElementError }

Type (tgforge.types).

```python
PassportElementError = (
    PassportElementErrorDataField
    | PassportElementErrorFrontSide
    | PassportElementErrorReverseSide
    | PassportElementErrorSelfie
    | PassportElementErrorFile
    | PassportElementErrorFiles
    | PassportElementErrorTranslationFile
    | PassportElementErrorTranslationFiles
    | PassportElementErrorUnspecified
)
```

This object represents an error in the Telegram Passport element which was submitted that should be resolved by the user. It should be one of:

- [`PassportElementErrorDataField`](#PassportElementErrorDataField)
- [`PassportElementErrorFrontSide`](#PassportElementErrorFrontSide)
- [`PassportElementErrorReverseSide`](#PassportElementErrorReverseSide)
- [`PassportElementErrorSelfie`](#PassportElementErrorSelfie)
- [`PassportElementErrorFile`](#PassportElementErrorFile)
- [`PassportElementErrorFiles`](#PassportElementErrorFiles)
- [`PassportElementErrorTranslationFile`](#PassportElementErrorTranslationFile)
- [`PassportElementErrorTranslationFiles`](#PassportElementErrorTranslationFiles)
- [`PassportElementErrorUnspecified`](#PassportElementErrorUnspecified)

[Bot API docs](https://core.telegram.org/bots/api#passportelementerror)

### `PassportElementErrorDataField` { #PassportElementErrorDataField }

Type (tgforge.types).

```python
class PassportElementErrorDataField
PassportElementErrorDataField(
    *,
    type: Literal['personal_details', 'passport', 'driver_license', 'identity_card', 'internal_passport', 'address'] | str,
    field_name: str,
    data_hash: str,
    message: str,
)
```

Represents an issue in one of the data fields that was provided by the user. The error is considered resolved when the field's value changes.

[Bot API docs](https://core.telegram.org/bots/api#passportelementerrordatafield)

### `PassportElementErrorFrontSide` { #PassportElementErrorFrontSide }

Type (tgforge.types).

```python
class PassportElementErrorFrontSide
PassportElementErrorFrontSide(
    *,
    type: Literal['passport', 'driver_license', 'identity_card', 'internal_passport'] | str,
    file_hash: str,
    message: str,
)
```

Represents an issue with the front side of a document. The error is considered resolved when the file with the front side of the document changes.

[Bot API docs](https://core.telegram.org/bots/api#passportelementerrorfrontside)

### `PassportElementErrorReverseSide` { #PassportElementErrorReverseSide }

Type (tgforge.types).

```python
class PassportElementErrorReverseSide
PassportElementErrorReverseSide(*, type: Literal['driver_license', 'identity_card'] | str, file_hash: str, message: str)
```

Represents an issue with the reverse side of a document. The error is considered resolved when the file with the reverse side of the document changes.

[Bot API docs](https://core.telegram.org/bots/api#passportelementerrorreverseside)

### `PassportElementErrorSelfie` { #PassportElementErrorSelfie }

Type (tgforge.types).

```python
class PassportElementErrorSelfie
PassportElementErrorSelfie(
    *,
    type: Literal['passport', 'driver_license', 'identity_card', 'internal_passport'] | str,
    file_hash: str,
    message: str,
)
```

Represents an issue with the selfie with a document. The error is considered resolved when the file with the selfie changes.

[Bot API docs](https://core.telegram.org/bots/api#passportelementerrorselfie)

### `PassportElementErrorFile` { #PassportElementErrorFile }

Type (tgforge.types).

```python
class PassportElementErrorFile
PassportElementErrorFile(
    *,
    type: Literal['utility_bill', 'bank_statement', 'rental_agreement', 'passport_registration', 'temporary_registration'] | str,
    file_hash: str,
    message: str,
)
```

Represents an issue with a document scan. The error is considered resolved when the file with the document scan changes.

[Bot API docs](https://core.telegram.org/bots/api#passportelementerrorfile)

### `PassportElementErrorFiles` { #PassportElementErrorFiles }

Type (tgforge.types).

```python
class PassportElementErrorFiles
PassportElementErrorFiles(
    *,
    type: Literal['utility_bill', 'bank_statement', 'rental_agreement', 'passport_registration', 'temporary_registration'] | str,
    file_hashes: list[str],
    message: str,
)
```

Represents an issue with a list of scans. The error is considered resolved when the list of files containing the scans changes.

[Bot API docs](https://core.telegram.org/bots/api#passportelementerrorfiles)

### `PassportElementErrorTranslationFile` { #PassportElementErrorTranslationFile }

Type (tgforge.types).

```python
class PassportElementErrorTranslationFile
PassportElementErrorTranslationFile(
    *,
    type: Literal['passport', 'driver_license', 'identity_card', 'internal_passport', 'utility_bill', 'bank_statement', 'rental_agreement', 'passport_registration', 'temporary_registration'] | str,
    file_hash: str,
    message: str,
)
```

Represents an issue with one of the files that constitute the translation of a document. The error is considered resolved when the file changes.

[Bot API docs](https://core.telegram.org/bots/api#passportelementerrortranslationfile)

### `PassportElementErrorTranslationFiles` { #PassportElementErrorTranslationFiles }

Type (tgforge.types).

```python
class PassportElementErrorTranslationFiles
PassportElementErrorTranslationFiles(
    *,
    type: Literal['passport', 'driver_license', 'identity_card', 'internal_passport', 'utility_bill', 'bank_statement', 'rental_agreement', 'passport_registration', 'temporary_registration'] | str,
    file_hashes: list[str],
    message: str,
)
```

Represents an issue with the translated version of a document. The error is considered resolved when a file with the document translation changes.

[Bot API docs](https://core.telegram.org/bots/api#passportelementerrortranslationfiles)

### `PassportElementErrorUnspecified` { #PassportElementErrorUnspecified }

Type (tgforge.types).

```python
class PassportElementErrorUnspecified
PassportElementErrorUnspecified(*, type: str, element_hash: str, message: str)
```

Represents an issue in an unspecified place. The error is considered resolved when new data is added.

[Bot API docs](https://core.telegram.org/bots/api#passportelementerrorunspecified)

### `Game` { #Game }

Type (tgforge.types).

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

This object represents a game. Use BotFather to create and edit games; their short names will act as unique identifiers.

[Bot API docs](https://core.telegram.org/bots/api#game)

### `CallbackGame` { #CallbackGame }

Type (tgforge.types).

```python
class CallbackGame
CallbackGame()
```

A placeholder, currently holds no information. Use BotFather to set up your game.

[Bot API docs](https://core.telegram.org/bots/api#callbackgame)

### `GameHighScore` { #GameHighScore }

Type (tgforge.types).

```python
class GameHighScore
GameHighScore(*, position: int, user: User, score: int)
```

This object represents one row of the high scores table for a game.

[Bot API docs](https://core.telegram.org/bots/api#gamehighscore)
