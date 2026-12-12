# Types: Available methods

The types that a method of the section "Available methods" of the Bot API docs is the first to take or return, with the members of such a union, in the order of the docs, as their constructors: the fields with their types (`from` is `from_user`). Import them from `tgforge.types`.

## `BotFullInfo`

Type (tgforge.types). This object contains full information about the bot itself.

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

## `ChatFullInfo`

Type (tgforge.types). This object contains full information about a chat.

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

## `Message`

Type (tgforge.types). This object represents a message.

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

## `MessageId`

Type (tgforge.types). This object represents a unique message identifier.

```python
class MessageId
MessageId(*, message_id: int)
```

## `MessageEntity`

Type (tgforge.types). This object represents one special entity in a text message.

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

## `ReplyParameters`

Type (tgforge.types). Describes reply parameters for the message that is being sent.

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

## `EphemeralMessageParameters`

Type (tgforge.types). Describes the parameters of an ephemeral message to be sent.

```python
class EphemeralMessageParameters
EphemeralMessageParameters(
    *,
    receiver_user_id: int | None = None,
    callback_query_id: str | None = None,
    replace_callback_query_message: bool | None = None,
)
```

## `Story`

Type (tgforge.types). This object represents a story.

```python
class Story
Story(*, chat: Chat, id: int)
```

## `InputPollMedia`

Type (tgforge.types). This object represents the content of a poll description or a quiz explanation to be sent.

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

## `InputPollOption`

Type (tgforge.types). This object contains information about one answer option in a poll to be sent.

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

## `InputChecklist`

Type (tgforge.types). Describes a checklist to create.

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

## `LinkPreviewOptions`

Type (tgforge.types). Describes the options used for link preview generation.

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

## `SuggestedPostParameters`

Type (tgforge.types). Contains parameters of a post that is being suggested by the bot.

```python
class SuggestedPostParameters
SuggestedPostParameters(*, price: SuggestedPostPrice | None = None, send_date: int | None = None)
```

## `UserProfilePhotos`

Type (tgforge.types). This object represents a user's profile pictures.

```python
class UserProfilePhotos
UserProfilePhotos(*, total_count: int, photos: list[list[PhotoSize]])
```

## `UserProfileAudios`

Type (tgforge.types). This object represents the audios displayed on a user's profile.

```python
class UserProfileAudios
UserProfileAudios(*, total_count: int, audios: list[Audio])
```

## `File`

Type (tgforge.types). This object represents a file ready to be downloaded.

```python
class File
File(*, file_id: str, file_unique_id: str, file_size: int | None = None, file_path: str | None = None)
```

## `ReplyKeyboardMarkup`

Type (tgforge.types). This object represents a custom keyboard with reply options (see Introduction to bots for details and examples).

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

## `KeyboardButton`

Type (tgforge.types). This object represents one button of the reply keyboard.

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

## `ReplyKeyboardRemove`

Type (tgforge.types). Upon receiving a message with this object, Telegram clients will remove the current custom keyboard and display the default letter-keyboard.

```python
class ReplyKeyboardRemove
ReplyKeyboardRemove(*, remove_keyboard: Literal[True], selective: bool | None = None)
```

## `InlineKeyboardMarkup`

Type (tgforge.types). This object represents an inline keyboard that appears right next to the message it belongs to.

```python
class InlineKeyboardMarkup
InlineKeyboardMarkup(*, inline_keyboard: list[list[InlineKeyboardButton]], force_reply: bool | None = None)
```

## `ForceReply`

Type (tgforge.types). Upon receiving a message with this object, Telegram clients will display a reply interface to the user (act as if the user has selected the bot's message and tapped 'Reply').

```python
class ForceReply
ForceReply(*, force_reply: Literal[True], input_field_placeholder: str | None = None, selective: bool | None = None)
```

## `ChatInviteLink`

Type (tgforge.types). Represents an invite link for a chat.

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

## `ChatAdministratorRights`

Type (tgforge.types). Represents the rights of an administrator in a chat.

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

## `ChatMember`

Type (tgforge.types). This object contains information about one member of a chat.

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

## `ChatMemberOwner`

Type (tgforge.types). Represents a chat member that owns the chat and has all administrator privileges.

```python
class ChatMemberOwner
ChatMemberOwner(*, user: User, is_anonymous: bool, custom_title: str | None = None)
```

## `ChatMemberAdministrator`

Type (tgforge.types). Represents a chat member that has some additional privileges.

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

## `ChatMemberMember`

Type (tgforge.types). Represents a chat member that has no additional privileges or restrictions.

```python
class ChatMemberMember
ChatMemberMember(*, tag: str | None = None, user: User, until_date: int | None = None)
```

## `ChatMemberRestricted`

Type (tgforge.types). Represents a chat member that is under certain restrictions in the chat.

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

## `ChatMemberLeft`

Type (tgforge.types). Represents a chat member that isn't currently a member of the chat, but may join it themselves.

```python
class ChatMemberLeft
ChatMemberLeft(*, user: User)
```

## `ChatMemberBanned`

Type (tgforge.types). Represents a chat member that was banned in the chat and can't return to the chat or view chat messages.

```python
class ChatMemberBanned
ChatMemberBanned(*, user: User, until_date: int)
```

## `ChatPermissions`

Type (tgforge.types). Describes actions that a non-administrator user is allowed to take in a chat.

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

## `ChatShareThemeBackdrops`

Type (tgforge.types). This object contains a list of backdrops, which can be used as the background of a theme of the screen for sharing a link to a user or a chat.

```python
class ChatShareThemeBackdrops
ChatShareThemeBackdrops(*, backdrops: list[ChatShareThemeBackdrop])
```

## `StoryArea`

Type (tgforge.types). Describes a clickable area on a story media.

```python
class StoryArea
StoryArea(
    *,
    position: AreaPosition,
    type: StoryAreaTypeLocation | StoryAreaTypeSuggestedReaction | StoryAreaTypeLink | StoryAreaTypeWeather | StoryAreaTypeUniqueGift,
)
```

## `ReactionType`

Type (tgforge.types). This object describes the type of a reaction.

```python
ReactionType = ReactionTypeEmoji | ReactionTypeCustomEmoji | ReactionTypePaid
```

## `ReactionTypeEmoji`

Type (tgforge.types). The reaction is based on an emoji.

```python
class ReactionTypeEmoji
ReactionTypeEmoji(
    *,
    emoji: Literal['❤', '👍', '👎', '🔥', '🥰', '👏', '😁', '🤔', '🤯', '😱', '🤬', '😢', '🎉', '🤩', '🤮', '💩', '🙏', '👌', '🕊', '🤡', '🥱', '🥴', '😍', '🐳', '❤\u200d🔥', '🌚', '🌭', '💯', '🤣', '⚡', '🍌', '🏆', '💔', '🤨', '😐', '🍓', '🍾', '💋', '🖕', '😈', '😴', '😭', '🤓', '👻', '👨\u200d💻', '👀', '🎃', '🙈', '😇', '😨', '🤝', '✍', '🤗', '🫡', '🎅', '🎄', '☃', '💅', '🤪', '🗿', '🆒', '💘', '🙉', '🦄', '😘', '💊', '🙊', '😎', '👾', '🤷\u200d♂', '🤷', '🤷\u200d♀', '😡'] | str,
)
```

## `ReactionTypeCustomEmoji`

Type (tgforge.types). The reaction is based on a custom emoji.

```python
class ReactionTypeCustomEmoji
ReactionTypeCustomEmoji(*, custom_emoji_id: str)
```

## `ReactionTypePaid`

Type (tgforge.types). The reaction is paid.

```python
class ReactionTypePaid
ReactionTypePaid()
```

## `ForumTopic`

Type (tgforge.types). This object represents a forum topic.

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

## `Gifts`

Type (tgforge.types). This object represents a list of gifts.

```python
class Gifts
Gifts(*, gifts: list[Gift])
```

## `UniqueGift`

Type (tgforge.types). This object describes a unique gift that was upgraded from a regular gift.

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

## `OwnedGifts`

Type (tgforge.types). Contains the list of gifts received and owned by a user or a chat.

```python
class OwnedGifts
OwnedGifts(*, total_count: int, gifts: list[OwnedGiftRegular | OwnedGiftUnique], next_offset: str | None = None)
```

## `BotAccessSettings`

Type (tgforge.types). This object describes the access settings of a bot.

```python
class BotAccessSettings
BotAccessSettings(*, is_access_restricted: bool, added_users: list[User] | None = None)
```

## `AcceptedGiftTypes`

Type (tgforge.types). This object describes the types of gifts that can be gifted to a user or a chat.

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

## `StarAmount`

Type (tgforge.types). Describes an amount of Telegram Stars.

```python
class StarAmount
StarAmount(*, amount: int, nanostar_amount: int | None = None)
```

## `BotCommand`

Type (tgforge.types). This object represents a bot command.

```python
class BotCommand
BotCommand(*, command: str, description: str, is_ephemeral: bool | None = None)
```

## `BotCommandScope`

Type (tgforge.types). This object represents the scope to which bot commands are applied.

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

## `BotCommandScopeDefault`

Type (tgforge.types). Represents the default scope of bot commands.

```python
class BotCommandScopeDefault
BotCommandScopeDefault()
```

## `BotCommandScopeAllPrivateChats`

Type (tgforge.types). Represents the scope of bot commands, covering all private chats.

```python
class BotCommandScopeAllPrivateChats
BotCommandScopeAllPrivateChats()
```

## `BotCommandScopeAllGroupChats`

Type (tgforge.types). Represents the scope of bot commands, covering all group and supergroup chats.

```python
class BotCommandScopeAllGroupChats
BotCommandScopeAllGroupChats()
```

## `BotCommandScopeAllChatAdministrators`

Type (tgforge.types). Represents the scope of bot commands, covering all group and supergroup chat administrators.

```python
class BotCommandScopeAllChatAdministrators
BotCommandScopeAllChatAdministrators()
```

## `BotCommandScopeChat`

Type (tgforge.types). Represents the scope of bot commands, covering a specific chat.

```python
class BotCommandScopeChat
BotCommandScopeChat(*, chat_id: int | str)
```

## `BotCommandScopeChatAdministrators`

Type (tgforge.types). Represents the scope of bot commands, covering all administrators of a specific group or supergroup chat.

```python
class BotCommandScopeChatAdministrators
BotCommandScopeChatAdministrators(*, chat_id: int | str)
```

## `BotCommandScopeChatMember`

Type (tgforge.types). Represents the scope of bot commands, covering a specific member of a group or supergroup chat.

```python
class BotCommandScopeChatMember
BotCommandScopeChatMember(*, chat_id: int | str, user_id: int)
```

## `BotName`

Type (tgforge.types). This object represents the bot's name.

```python
class BotName
BotName(*, name: str)
```

## `BotDescription`

Type (tgforge.types). This object represents the bot's description.

```python
class BotDescription
BotDescription(*, description: str)
```

## `BotShortDescription`

Type (tgforge.types). This object represents the bot's short description.

```python
class BotShortDescription
BotShortDescription(*, short_description: str)
```

## `MenuButton`

Type (tgforge.types). This object describes the bot's menu button in a private chat.

```python
MenuButton = MenuButtonCommands | MenuButtonWebApp | MenuButtonDefault
```

## `MenuButtonCommands`

Type (tgforge.types). Represents a menu button, which opens the bot's list of commands.

```python
class MenuButtonCommands
MenuButtonCommands()
```

## `MenuButtonWebApp`

Type (tgforge.types). Represents a menu button, which launches a Web App.

```python
class MenuButtonWebApp
MenuButtonWebApp(*, text: str, web_app: WebAppInfo)
```

## `MenuButtonDefault`

Type (tgforge.types). Describes that no specific value for the menu button was set.

```python
class MenuButtonDefault
MenuButtonDefault()
```

## `UserChatBoosts`

Type (tgforge.types). This object represents a list of boosts added to a chat by a user.

```python
class UserChatBoosts
UserChatBoosts(*, boosts: list[ChatBoost])
```

## `BusinessConnection`

Type (tgforge.types). Describes the connection of the bot with a business account.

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

## `SentWebAppMessage`

Type (tgforge.types). Describes an inline message sent by a Web App on behalf of a user.

```python
class SentWebAppMessage
SentWebAppMessage(*, inline_message_id: str | None = None)
```

## `SentGuestMessage`

Type (tgforge.types). Describes an inline message sent by a guest bot.

```python
class SentGuestMessage
SentGuestMessage(*, inline_message_id: str)
```

## `PreparedInlineMessage`

Type (tgforge.types). Describes an inline message to be sent by a user of a Mini App.

```python
class PreparedInlineMessage
PreparedInlineMessage(*, id: str, expiration_date: int)
```

## `PreparedKeyboardButton`

Type (tgforge.types). Describes a keyboard button to be used by a user of a Mini App.

```python
class PreparedKeyboardButton
PreparedKeyboardButton(*, id: str)
```

## `InputMediaAnimation`

Type (tgforge.types). Represents an animation file (GIF or H.264/MPEG-4 AVC video without sound) to be sent.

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

## `InputMediaAudio`

Type (tgforge.types). Represents an audio file to be treated as music to be sent.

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

## `InputMediaDocument`

Type (tgforge.types). Represents a general file to be sent.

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

## `InputMediaLivePhoto`

Type (tgforge.types). Represents a live photo to be sent.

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

## `InputMediaLocation`

Type (tgforge.types). Represents a location to be sent.

```python
class InputMediaLocation
InputMediaLocation(*, latitude: float, longitude: float, horizontal_accuracy: float | None = None)
```

## `InputMediaPhoto`

Type (tgforge.types). Represents a photo to be sent.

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

## `InputMediaVenue`

Type (tgforge.types). Represents a venue to be sent.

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

## `InputMediaVideo`

Type (tgforge.types). Represents a video to be sent.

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

## `InputPaidMedia`

Type (tgforge.types). This object describes the paid media to be sent.

```python
InputPaidMedia = InputPaidMediaLivePhoto | InputPaidMediaPhoto | InputPaidMediaVideo
```

## `InputPaidMediaLivePhoto`

Type (tgforge.types). The paid media to send is a live photo.

```python
class InputPaidMediaLivePhoto
InputPaidMediaLivePhoto(*, media: InputFile | str, photo: InputFile | str)
```

## `InputPaidMediaPhoto`

Type (tgforge.types). The paid media to send is a photo.

```python
class InputPaidMediaPhoto
InputPaidMediaPhoto(*, media: InputFile | str)
```

## `InputPaidMediaVideo`

Type (tgforge.types). The paid media to send is a video.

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

## `InputProfilePhoto`

Type (tgforge.types). This object describes a profile photo to set.

```python
InputProfilePhoto = InputProfilePhotoStatic | InputProfilePhotoAnimated
```

## `InputProfilePhotoStatic`

Type (tgforge.types). A static profile photo in the .JPG format.

```python
class InputProfilePhotoStatic
InputProfilePhotoStatic(*, photo: InputFile | str)
```

## `InputProfilePhotoAnimated`

Type (tgforge.types). An animated profile photo in the MPEG4 format.

```python
class InputProfilePhotoAnimated
InputProfilePhotoAnimated(*, animation: InputFile | str, main_frame_timestamp: float | None = None)
```

## `InputStoryContent`

Type (tgforge.types). This object describes the content of a story to post.

```python
InputStoryContent = InputStoryContentPhoto | InputStoryContentVideo
```

## `InputStoryContentPhoto`

Type (tgforge.types). Describes a photo to post as a story.

```python
class InputStoryContentPhoto
InputStoryContentPhoto(*, photo: InputFile | str)
```

## `InputStoryContentVideo`

Type (tgforge.types). Describes a video to post as a story.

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

## `Sticker`

Type (tgforge.types). This object represents a sticker.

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

## `InlineQueryResult`

Type (tgforge.types). This object represents one result of an inline query.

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

## `InlineQueryResultArticle`

Type (tgforge.types). Represents a link to an article or web page.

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

## `InlineQueryResultPhoto`

Type (tgforge.types). Represents a link to a photo.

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

## `InlineQueryResultGif`

Type (tgforge.types). Represents a link to an animated GIF file.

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

## `InlineQueryResultMpeg4Gif`

Type (tgforge.types). Represents a link to a video animation (H.264/MPEG-4 AVC video without sound).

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

## `InlineQueryResultVideo`

Type (tgforge.types). Represents a link to a page containing an embedded video player or a video file.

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

## `InlineQueryResultAudio`

Type (tgforge.types). Represents a link to an MP3 audio file.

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

## `InlineQueryResultVoice`

Type (tgforge.types). Represents a link to a voice recording in an .OGG container encoded with OPUS.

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

## `InlineQueryResultDocument`

Type (tgforge.types). Represents a link to a file.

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

## `InlineQueryResultLocation`

Type (tgforge.types). Represents a location on a map.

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

## `InlineQueryResultVenue`

Type (tgforge.types). Represents a venue.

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

## `InlineQueryResultContact`

Type (tgforge.types). Represents a contact with a phone number.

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

## `InlineQueryResultGame`

Type (tgforge.types). Represents a Game.

```python
class InlineQueryResultGame
InlineQueryResultGame(*, id: str, game_short_name: str, reply_markup: InlineKeyboardMarkup | None = None)
```

## `InlineQueryResultCachedPhoto`

Type (tgforge.types). Represents a link to a photo stored on the Telegram servers.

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

## `InlineQueryResultCachedGif`

Type (tgforge.types). Represents a link to an animated GIF file stored on the Telegram servers.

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
