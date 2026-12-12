# Bot API methods: Available methods

The Bot API methods of the section "Available methods" of the official docs, in their order, on `Bot`; on `AsyncBot` the same methods take the same parameters and are awaited. Each is the Bot API name in snake_case.

## `get_me`

Bot API method getMe; awaited on AsyncBot. A simple method for testing your bot's authentication token.

```python
bot.get_me() -> BotFullInfo
```

## `log_out`

Bot API method logOut; awaited on AsyncBot. Use this method to log out from the cloud Bot API server before launching the bot locally.

```python
bot.log_out() -> Literal[True]
```

## `close`

Bot API method close; awaited on AsyncBot. Use this method to close the bot instance before moving it from one local server to another.

```python
bot.close() -> Literal[True]
```

## `send_message`

Bot API method sendMessage; awaited on AsyncBot. Use this method to send text messages.

```python
bot.send_message(
    chat_id: int | str | None,
    text: str,
    *,
    business_connection_id: str | None = None,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    ephemeral_message_parameters: EphemeralMessageParameters | None = None,
    parse_mode: str | None = None,
    entities: Sequence[MessageEntity] | None = None,
    link_preview_options: LinkPreviewOptions | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    allow_paid_broadcast: bool | None = None,
    message_effect_id: str | None = None,
    suggested_post_parameters: SuggestedPostParameters | None = None,
    reply_parameters: ReplyParameters | None = None,
    reply_markup: InlineKeyboardMarkup | ReplyKeyboardMarkup | ReplyKeyboardRemove | ForceReply | None = None,
    split: bool = False,
) -> Message | list[Message]
```

## `forward_message`

Bot API method forwardMessage; awaited on AsyncBot. Use this method to forward messages of any kind.

```python
bot.forward_message(
    chat_id: int | str,
    from_chat_id: int | str,
    message_id: int,
    *,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    video_start_timestamp: int | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    message_effect_id: str | None = None,
    suggested_post_parameters: SuggestedPostParameters | None = None,
) -> Message
```

## `forward_messages`

Bot API method forwardMessages; awaited on AsyncBot. Use this method to forward multiple messages of any kind.

```python
bot.forward_messages(
    chat_id: int | str,
    from_chat_id: int | str,
    message_ids: Sequence[int],
    *,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
) -> list[MessageId]
```

## `copy_message`

Bot API method copyMessage; awaited on AsyncBot. Use this method to copy messages of any kind.

```python
bot.copy_message(
    chat_id: int | str,
    from_chat_id: int | str,
    message_id: int,
    *,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    video_start_timestamp: int | None = None,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: Sequence[MessageEntity] | None = None,
    show_caption_above_media: bool | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    allow_paid_broadcast: bool | None = None,
    message_effect_id: str | None = None,
    suggested_post_parameters: SuggestedPostParameters | None = None,
    reply_parameters: ReplyParameters | None = None,
    reply_markup: InlineKeyboardMarkup | ReplyKeyboardMarkup | ReplyKeyboardRemove | ForceReply | None = None,
) -> MessageId
```

## `copy_messages`

Bot API method copyMessages; awaited on AsyncBot. Use this method to copy messages of any kind.

```python
bot.copy_messages(
    chat_id: int | str,
    from_chat_id: int | str,
    message_ids: Sequence[int],
    *,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    remove_caption: bool | None = None,
) -> list[MessageId]
```

## `send_photo`

Bot API method sendPhoto; awaited on AsyncBot. Use this method to send photos.

```python
bot.send_photo(
    chat_id: int | str | None,
    photo: InputFile | str,
    *,
    business_connection_id: str | None = None,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    ephemeral_message_parameters: EphemeralMessageParameters | None = None,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: Sequence[MessageEntity] | None = None,
    show_caption_above_media: bool | None = None,
    has_spoiler: bool | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    allow_paid_broadcast: bool | None = None,
    message_effect_id: str | None = None,
    suggested_post_parameters: SuggestedPostParameters | None = None,
    reply_parameters: ReplyParameters | None = None,
    reply_markup: InlineKeyboardMarkup | ReplyKeyboardMarkup | ReplyKeyboardRemove | ForceReply | None = None,
    split: bool = False,
) -> Message | list[Message]
```

## `send_live_photo`

Bot API method sendLivePhoto; awaited on AsyncBot. Use this method to send live photos.

```python
bot.send_live_photo(
    chat_id: int | str | None,
    live_photo: InputFile | str,
    photo: InputFile | str,
    *,
    business_connection_id: str | None = None,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    ephemeral_message_parameters: EphemeralMessageParameters | None = None,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: Sequence[MessageEntity] | None = None,
    show_caption_above_media: bool | None = None,
    has_spoiler: bool | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    allow_paid_broadcast: bool | None = None,
    message_effect_id: str | None = None,
    suggested_post_parameters: SuggestedPostParameters | None = None,
    reply_parameters: ReplyParameters | None = None,
    reply_markup: InlineKeyboardMarkup | ReplyKeyboardMarkup | ReplyKeyboardRemove | ForceReply | None = None,
    split: bool = False,
) -> Message | list[Message]
```

## `send_audio`

Bot API method sendAudio; awaited on AsyncBot. Use this method to send audio files, if you want Telegram clients to display them in the music player.

```python
bot.send_audio(
    chat_id: int | str | None,
    audio: InputFile | str,
    *,
    business_connection_id: str | None = None,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    ephemeral_message_parameters: EphemeralMessageParameters | None = None,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: Sequence[MessageEntity] | None = None,
    duration: int | None = None,
    performer: str | None = None,
    title: str | None = None,
    thumbnail: InputFile | str | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    allow_paid_broadcast: bool | None = None,
    message_effect_id: str | None = None,
    suggested_post_parameters: SuggestedPostParameters | None = None,
    reply_parameters: ReplyParameters | None = None,
    reply_markup: InlineKeyboardMarkup | ReplyKeyboardMarkup | ReplyKeyboardRemove | ForceReply | None = None,
    split: bool = False,
) -> Message | list[Message]
```

## `send_document`

Bot API method sendDocument; awaited on AsyncBot. Use this method to send general files.

```python
bot.send_document(
    chat_id: int | str | None,
    document: InputFile | str,
    *,
    business_connection_id: str | None = None,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    ephemeral_message_parameters: EphemeralMessageParameters | None = None,
    thumbnail: InputFile | str | None = None,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: Sequence[MessageEntity] | None = None,
    disable_content_type_detection: bool | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    allow_paid_broadcast: bool | None = None,
    message_effect_id: str | None = None,
    suggested_post_parameters: SuggestedPostParameters | None = None,
    reply_parameters: ReplyParameters | None = None,
    reply_markup: InlineKeyboardMarkup | ReplyKeyboardMarkup | ReplyKeyboardRemove | ForceReply | None = None,
    split: bool = False,
) -> Message | list[Message]
```

## `send_video`

Bot API method sendVideo; awaited on AsyncBot. Use this method to send video files; Telegram clients support MPEG4 videos (other formats may be sent as Document).

```python
bot.send_video(
    chat_id: int | str | None,
    video: InputFile | str,
    *,
    business_connection_id: str | None = None,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    ephemeral_message_parameters: EphemeralMessageParameters | None = None,
    duration: int | None = None,
    width: int | None = None,
    height: int | None = None,
    thumbnail: InputFile | str | None = None,
    cover: InputFile | str | None = None,
    start_timestamp: int | None = None,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: Sequence[MessageEntity] | None = None,
    show_caption_above_media: bool | None = None,
    has_spoiler: bool | None = None,
    supports_streaming: bool | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    allow_paid_broadcast: bool | None = None,
    message_effect_id: str | None = None,
    suggested_post_parameters: SuggestedPostParameters | None = None,
    reply_parameters: ReplyParameters | None = None,
    reply_markup: InlineKeyboardMarkup | ReplyKeyboardMarkup | ReplyKeyboardRemove | ForceReply | None = None,
    split: bool = False,
) -> Message | list[Message]
```

## `send_animation`

Bot API method sendAnimation; awaited on AsyncBot. Use this method to send animation files (GIF or H.264/MPEG-4 AVC video without sound).

```python
bot.send_animation(
    chat_id: int | str | None,
    animation: InputFile | str,
    *,
    business_connection_id: str | None = None,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    ephemeral_message_parameters: EphemeralMessageParameters | None = None,
    duration: int | None = None,
    width: int | None = None,
    height: int | None = None,
    thumbnail: InputFile | str | None = None,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: Sequence[MessageEntity] | None = None,
    show_caption_above_media: bool | None = None,
    has_spoiler: bool | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    allow_paid_broadcast: bool | None = None,
    message_effect_id: str | None = None,
    suggested_post_parameters: SuggestedPostParameters | None = None,
    reply_parameters: ReplyParameters | None = None,
    reply_markup: InlineKeyboardMarkup | ReplyKeyboardMarkup | ReplyKeyboardRemove | ForceReply | None = None,
    split: bool = False,
) -> Message | list[Message]
```

## `send_voice`

Bot API method sendVoice; awaited on AsyncBot. Use this method to send audio files, if you want Telegram clients to display the file as a playable voice message.

```python
bot.send_voice(
    chat_id: int | str | None,
    voice: InputFile | str,
    *,
    business_connection_id: str | None = None,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    ephemeral_message_parameters: EphemeralMessageParameters | None = None,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: Sequence[MessageEntity] | None = None,
    duration: int | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    allow_paid_broadcast: bool | None = None,
    message_effect_id: str | None = None,
    suggested_post_parameters: SuggestedPostParameters | None = None,
    reply_parameters: ReplyParameters | None = None,
    reply_markup: InlineKeyboardMarkup | ReplyKeyboardMarkup | ReplyKeyboardRemove | ForceReply | None = None,
    split: bool = False,
) -> Message | list[Message]
```

## `send_video_note`

Bot API method sendVideoNote; awaited on AsyncBot. Use this method to send a rounded square MPEG4 video up to 1 minute long.

```python
bot.send_video_note(
    chat_id: int | str | None,
    video_note: InputFile | str,
    *,
    business_connection_id: str | None = None,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    ephemeral_message_parameters: EphemeralMessageParameters | None = None,
    duration: int | None = None,
    length: int | None = None,
    thumbnail: InputFile | str | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    allow_paid_broadcast: bool | None = None,
    message_effect_id: str | None = None,
    suggested_post_parameters: SuggestedPostParameters | None = None,
    reply_parameters: ReplyParameters | None = None,
    reply_markup: InlineKeyboardMarkup | ReplyKeyboardMarkup | ReplyKeyboardRemove | ForceReply | None = None,
) -> Message
```

## `send_widget`

Bot API method sendWidget; awaited on AsyncBot. Use this method to send a message with an HTML widget.

```python
bot.send_widget(
    chat_id: int | str,
    html: str,
    *,
    message_thread_id: int | None = None,
    width: int | None = None,
    height: int | None = None,
    public_data: str | None = None,
    chat_data: str | None = None,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: Sequence[MessageEntity] | None = None,
    show_caption_above_media: bool | None = None,
    allow_queries: bool | None = None,
    is_shared: bool | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    allow_paid_broadcast: bool | None = None,
    message_effect_id: str | None = None,
    reply_parameters: ReplyParameters | None = None,
    reply_markup: InlineKeyboardMarkup | ReplyKeyboardMarkup | ReplyKeyboardRemove | ForceReply | None = None,
    split: bool = False,
) -> Message | list[Message]
```

## `send_shared_widget`

Bot API method sendSharedWidget; awaited on AsyncBot. Use this method to resend a shared widget created by the bot.

```python
bot.send_shared_widget(
    chat_id: int | str,
    widget_id: str,
    *,
    message_thread_id: int | None = None,
    chat_data: str | None = None,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: Sequence[MessageEntity] | None = None,
    show_caption_above_media: bool | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    allow_paid_broadcast: bool | None = None,
    message_effect_id: str | None = None,
    reply_parameters: ReplyParameters | None = None,
    reply_markup: InlineKeyboardMarkup | ReplyKeyboardMarkup | ReplyKeyboardRemove | ForceReply | None = None,
    split: bool = False,
) -> Message | list[Message]
```

## `send_paid_media`

Bot API method sendPaidMedia; awaited on AsyncBot. Use this method to send paid media.

```python
bot.send_paid_media(
    chat_id: int | str,
    star_count: int,
    media: Sequence[InputPaidMedia],
    *,
    business_connection_id: str | None = None,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    payload: str | None = None,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: Sequence[MessageEntity] | None = None,
    show_caption_above_media: bool | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    allow_paid_broadcast: bool | None = None,
    suggested_post_parameters: SuggestedPostParameters | None = None,
    reply_parameters: ReplyParameters | None = None,
    reply_markup: InlineKeyboardMarkup | ReplyKeyboardMarkup | ReplyKeyboardRemove | ForceReply | None = None,
    split: bool = False,
) -> Message | list[Message]
```

## `send_media_group`

Bot API method sendMediaGroup; awaited on AsyncBot. Use this method to send a group of photos, live photos, videos, documents or audios as an album.

```python
bot.send_media_group(
    chat_id: int | str,
    media: Sequence[InputMediaAudio | InputMediaDocument | InputMediaLivePhoto | InputMediaPhoto | InputMediaVideo],
    *,
    business_connection_id: str | None = None,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    allow_paid_broadcast: bool | None = None,
    message_effect_id: str | None = None,
    reply_parameters: ReplyParameters | None = None,
) -> list[Message]
```

## `send_location`

Bot API method sendLocation; awaited on AsyncBot. Use this method to send a point on the map.

```python
bot.send_location(
    chat_id: int | str | None,
    latitude: float,
    longitude: float,
    *,
    business_connection_id: str | None = None,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    ephemeral_message_parameters: EphemeralMessageParameters | None = None,
    horizontal_accuracy: float | None = None,
    live_period: int | None = None,
    heading: int | None = None,
    proximity_alert_radius: int | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    allow_paid_broadcast: bool | None = None,
    message_effect_id: str | None = None,
    suggested_post_parameters: SuggestedPostParameters | None = None,
    reply_parameters: ReplyParameters | None = None,
    reply_markup: InlineKeyboardMarkup | ReplyKeyboardMarkup | ReplyKeyboardRemove | ForceReply | None = None,
) -> Message
```

## `send_venue`

Bot API method sendVenue; awaited on AsyncBot. Use this method to send information about a venue.

```python
bot.send_venue(
    chat_id: int | str | None,
    latitude: float,
    longitude: float,
    title: str,
    address: str,
    *,
    business_connection_id: str | None = None,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    ephemeral_message_parameters: EphemeralMessageParameters | None = None,
    foursquare_id: str | None = None,
    foursquare_type: str | None = None,
    google_place_id: str | None = None,
    google_place_type: str | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    allow_paid_broadcast: bool | None = None,
    message_effect_id: str | None = None,
    suggested_post_parameters: SuggestedPostParameters | None = None,
    reply_parameters: ReplyParameters | None = None,
    reply_markup: InlineKeyboardMarkup | ReplyKeyboardMarkup | ReplyKeyboardRemove | ForceReply | None = None,
) -> Message
```

## `send_contact`

Bot API method sendContact; awaited on AsyncBot. Use this method to send phone contacts.

```python
bot.send_contact(
    chat_id: int | str | None,
    phone_number: str,
    first_name: str,
    *,
    business_connection_id: str | None = None,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    ephemeral_message_parameters: EphemeralMessageParameters | None = None,
    last_name: str | None = None,
    vcard: str | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    allow_paid_broadcast: bool | None = None,
    message_effect_id: str | None = None,
    suggested_post_parameters: SuggestedPostParameters | None = None,
    reply_parameters: ReplyParameters | None = None,
    reply_markup: InlineKeyboardMarkup | ReplyKeyboardMarkup | ReplyKeyboardRemove | ForceReply | None = None,
) -> Message
```

## `send_poll`

Bot API method sendPoll; awaited on AsyncBot. Use this method to send a native poll.

```python
bot.send_poll(
    chat_id: int | str,
    question: str,
    options: Sequence[InputPollOption],
    *,
    business_connection_id: str | None = None,
    message_thread_id: int | None = None,
    question_parse_mode: str | None = None,
    question_entities: Sequence[MessageEntity] | None = None,
    is_anonymous: bool | None = None,
    type: SendPollType | None = None,
    allows_multiple_answers: bool | None = None,
    allows_revoting: bool | None = None,
    shuffle_options: bool | None = None,
    allow_adding_options: bool | None = None,
    hide_results_until_closes: bool | None = None,
    members_only: bool | None = None,
    country_codes: list[str] | None = None,
    correct_option_ids: Sequence[int] | None = None,
    explanation: str | None = None,
    explanation_parse_mode: str | None = None,
    explanation_entities: Sequence[MessageEntity] | None = None,
    explanation_media: InputPollMedia | None = None,
    open_period: int | None = None,
    close_date: int | None = None,
    is_closed: bool | None = None,
    description: str | None = None,
    description_parse_mode: str | None = None,
    description_entities: Sequence[MessageEntity] | None = None,
    media: InputPollMedia | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    allow_paid_broadcast: bool | None = None,
    message_effect_id: str | None = None,
    reply_parameters: ReplyParameters | None = None,
    reply_markup: InlineKeyboardMarkup | ReplyKeyboardMarkup | ReplyKeyboardRemove | ForceReply | None = None,
) -> Message
```

## `send_checklist`

Bot API method sendChecklist; awaited on AsyncBot. Use this method to send a checklist on behalf of a connected business account.

```python
bot.send_checklist(
    business_connection_id: str,
    chat_id: int | str,
    checklist: InputChecklist,
    *,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    message_effect_id: str | None = None,
    reply_parameters: ReplyParameters | None = None,
    reply_markup: InlineKeyboardMarkup | None = None,
) -> Message
```

## `send_dice`

Bot API method sendDice; awaited on AsyncBot. Use this method to send an animated emoji that will display a random value.

```python
bot.send_dice(
    chat_id: int | str,
    *,
    business_connection_id: str | None = None,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    emoji: SendDiceEmoji | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    allow_paid_broadcast: bool | None = None,
    message_effect_id: str | None = None,
    suggested_post_parameters: SuggestedPostParameters | None = None,
    reply_parameters: ReplyParameters | None = None,
    reply_markup: InlineKeyboardMarkup | ReplyKeyboardMarkup | ReplyKeyboardRemove | ForceReply | None = None,
) -> Message
```

## `send_message_draft`

Bot API method sendMessageDraft; awaited on AsyncBot. Use this method to stream a partial message to a user while the message is being generated.

```python
bot.send_message_draft(
    chat_id: int,
    draft_id: int,
    text: str | None = None,
    *,
    message_thread_id: int | None = None,
    parse_mode: str | None = None,
    entities: Sequence[MessageEntity] | None = None,
    can_stop: bool | None = None,
    keep_on_stop: bool | None = None,
) -> Literal[True]
```

## `send_chat_action`

Bot API method sendChatAction; awaited on AsyncBot. Use this method when you need to tell the user that something is happening on the bot's side.

```python
bot.send_chat_action(
    chat_id: int | str,
    action: str,
    *,
    business_connection_id: str | None = None,
    message_thread_id: int | None = None,
) -> Literal[True]
```

## `set_message_reaction`

Bot API method setMessageReaction; awaited on AsyncBot. Use this method to change the chosen reactions on a message.

```python
bot.set_message_reaction(
    chat_id: int | str,
    message_id: int,
    reaction: Sequence[ReactionType] | None = None,
    *,
    is_big: bool | None = None,
) -> Literal[True]
```

## `get_user_profile_photos`

Bot API method getUserProfilePhotos; awaited on AsyncBot. Use this method to get a list of profile pictures for a user.

```python
bot.get_user_profile_photos(user_id: int, *, offset: int | None = None, limit: int | None = None) -> UserProfilePhotos
```

## `get_user_profile_audios`

Bot API method getUserProfileAudios; awaited on AsyncBot. Use this method to get a list of profile audios for a user.

```python
bot.get_user_profile_audios(user_id: int, *, offset: int | None = None, limit: int | None = None) -> UserProfileAudios
```

## `set_user_emoji_status`

Bot API method setUserEmojiStatus; awaited on AsyncBot. Changes the emoji status for a given user that previously allowed the bot to manage their emoji status via the Mini App method requestEmojiStatusAccess.

```python
bot.set_user_emoji_status(
    user_id: int,
    *,
    emoji_status_custom_emoji_id: str | None = None,
    emoji_status_expiration_date: int | None = None,
) -> Literal[True]
```

## `get_file`

Bot API method getFile; awaited on AsyncBot. Use this method to get basic information about a file and prepare it for downloading.

```python
bot.get_file(file_id: str) -> File
```

## `ban_chat_member`

Bot API method banChatMember; awaited on AsyncBot. Use this method to ban a user in a group, a supergroup or a channel.

```python
bot.ban_chat_member(
    chat_id: int | str,
    user_id: int,
    *,
    until_date: int | None = None,
    revoke_messages: bool | None = None,
) -> Literal[True]
```

## `unban_chat_member`

Bot API method unbanChatMember; awaited on AsyncBot. Use this method to unban a previously banned user in a supergroup or channel.

```python
bot.unban_chat_member(chat_id: int | str, user_id: int, *, only_if_banned: bool | None = None) -> Literal[True]
```

## `restrict_chat_member`

Bot API method restrictChatMember; awaited on AsyncBot. Use this method to restrict a user in a supergroup.

```python
bot.restrict_chat_member(
    chat_id: int | str,
    user_id: int,
    permissions: ChatPermissions,
    *,
    use_independent_chat_permissions: bool | None = None,
    until_date: int | None = None,
) -> Literal[True]
```

## `promote_chat_member`

Bot API method promoteChatMember; awaited on AsyncBot. Use this method to promote or demote a user in a supergroup or a channel.

```python
bot.promote_chat_member(
    chat_id: int | str,
    user_id: int,
    *,
    is_anonymous: bool | None = None,
    can_manage_chat: bool | None = None,
    can_delete_messages: bool | None = None,
    can_manage_video_chats: bool | None = None,
    can_restrict_members: bool | None = None,
    can_promote_members: bool | None = None,
    can_change_info: bool | None = None,
    can_invite_users: bool | None = None,
    can_post_stories: bool | None = None,
    can_edit_stories: bool | None = None,
    can_delete_stories: bool | None = None,
    can_post_messages: bool | None = None,
    can_edit_messages: bool | None = None,
    can_pin_messages: bool | None = None,
    can_manage_topics: bool | None = None,
    can_manage_direct_messages: bool | None = None,
    can_manage_tags: bool | None = None,
    can_send_welcome_messages: bool | None = None,
) -> Literal[True]
```

## `set_chat_administrator_custom_title`

Bot API method setChatAdministratorCustomTitle; awaited on AsyncBot. Use this method to set a custom title for an administrator in a supergroup promoted by the bot.

```python
bot.set_chat_administrator_custom_title(chat_id: int | str, user_id: int, custom_title: str) -> Literal[True]
```

## `set_chat_member_tag`

Bot API method setChatMemberTag; awaited on AsyncBot. Use this method to set a tag for a regular member in a group or a supergroup.

```python
bot.set_chat_member_tag(chat_id: int | str, user_id: int, tag: str | None = None) -> Literal[True]
```

## `ban_chat_sender_chat`

Bot API method banChatSenderChat; awaited on AsyncBot. Use this method to ban a channel chat in a supergroup or a channel.

```python
bot.ban_chat_sender_chat(chat_id: int | str, sender_chat_id: int) -> Literal[True]
```

## `unban_chat_sender_chat`

Bot API method unbanChatSenderChat; awaited on AsyncBot. Use this method to unban a previously banned channel chat in a supergroup or channel.

```python
bot.unban_chat_sender_chat(chat_id: int | str, sender_chat_id: int) -> Literal[True]
```

## `set_chat_permissions`

Bot API method setChatPermissions; awaited on AsyncBot. Use this method to set default chat permissions for all members.

```python
bot.set_chat_permissions(
    chat_id: int | str,
    permissions: ChatPermissions,
    *,
    use_independent_chat_permissions: bool | None = None,
) -> Literal[True]
```

## `export_chat_invite_link`

Bot API method exportChatInviteLink; awaited on AsyncBot. Use this method to generate a new primary invite link for a chat; any previously generated primary link is revoked.

```python
bot.export_chat_invite_link(chat_id: int | str) -> str
```

## `create_chat_invite_link`

Bot API method createChatInviteLink; awaited on AsyncBot. Use this method to create an additional invite link for a chat.

```python
bot.create_chat_invite_link(
    chat_id: int | str,
    *,
    name: str | None = None,
    expire_date: int | None = None,
    member_limit: int | None = None,
    creates_join_request: bool | None = None,
) -> ChatInviteLink
```

## `edit_chat_invite_link`

Bot API method editChatInviteLink; awaited on AsyncBot. Use this method to edit a non-primary invite link created by the bot.

```python
bot.edit_chat_invite_link(
    chat_id: int | str,
    invite_link: str,
    *,
    name: str | None = None,
    expire_date: int | None = None,
    member_limit: int | None = None,
    creates_join_request: bool | None = None,
) -> ChatInviteLink
```

## `create_chat_subscription_invite_link`

Bot API method createChatSubscriptionInviteLink; awaited on AsyncBot. Use this method to create a subscription invite link for a channel chat.

```python
bot.create_chat_subscription_invite_link(
    chat_id: int | str,
    subscription_period: int,
    subscription_price: int,
    *,
    name: str | None = None,
) -> ChatInviteLink
```

## `edit_chat_subscription_invite_link`

Bot API method editChatSubscriptionInviteLink; awaited on AsyncBot. Use this method to edit a subscription invite link created by the bot.

```python
bot.edit_chat_subscription_invite_link(
    chat_id: int | str,
    invite_link: str,
    *,
    name: str | None = None,
) -> ChatInviteLink
```

## `revoke_chat_invite_link`

Bot API method revokeChatInviteLink; awaited on AsyncBot. Use this method to revoke an invite link created by the bot.

```python
bot.revoke_chat_invite_link(chat_id: int | str, invite_link: str) -> ChatInviteLink
```

## `approve_chat_join_request`

Bot API method approveChatJoinRequest; awaited on AsyncBot. Use this method to approve a chat join request.

```python
bot.approve_chat_join_request(chat_id: int | str, user_id: int) -> Literal[True]
```

## `decline_chat_join_request`

Bot API method declineChatJoinRequest; awaited on AsyncBot. Use this method to decline a chat join request.

```python
bot.decline_chat_join_request(chat_id: int | str, user_id: int) -> Literal[True]
```

## `answer_chat_join_request_query`

Bot API method answerChatJoinRequestQuery; awaited on AsyncBot. Use this method to process a received chat join request query.

```python
bot.answer_chat_join_request_query(
    chat_join_request_query_id: str,
    result: AnswerChatJoinRequestQueryResult,
) -> Literal[True]
```

## `send_chat_join_request_web_app`

Bot API method sendChatJoinRequestWebApp; awaited on AsyncBot. Use this method to process a received chat join request query by showing a Mini App to the user before deciding the outcome.

```python
bot.send_chat_join_request_web_app(chat_join_request_query_id: str, web_app_url: str) -> Literal[True]
```

## `set_chat_photo`

Bot API method setChatPhoto; awaited on AsyncBot. Use this method to set a new profile photo for the chat.

```python
bot.set_chat_photo(chat_id: int | str, photo: InputFile) -> Literal[True]
```

## `delete_chat_photo`

Bot API method deleteChatPhoto; awaited on AsyncBot. Use this method to delete a chat photo.

```python
bot.delete_chat_photo(chat_id: int | str) -> Literal[True]
```

## `set_chat_title`

Bot API method setChatTitle; awaited on AsyncBot. Use this method to change the title of a chat.

```python
bot.set_chat_title(chat_id: int | str, title: str) -> Literal[True]
```

## `set_chat_description`

Bot API method setChatDescription; awaited on AsyncBot. Use this method to change the description of a group, a supergroup or a channel.

```python
bot.set_chat_description(chat_id: int | str, description: str | None = None) -> Literal[True]
```

## `pin_chat_message`

Bot API method pinChatMessage; awaited on AsyncBot. Use this method to add a message to the list of pinned messages in a chat.

```python
bot.pin_chat_message(
    chat_id: int | str,
    message_id: int,
    *,
    business_connection_id: str | None = None,
    disable_notification: bool | None = None,
) -> Literal[True]
```

## `unpin_chat_message`

Bot API method unpinChatMessage; awaited on AsyncBot. Use this method to remove a message from the list of pinned messages in a chat.

```python
bot.unpin_chat_message(
    chat_id: int | str,
    message_id: int | None = None,
    *,
    business_connection_id: str | None = None,
) -> Literal[True]
```

## `unpin_all_chat_messages`

Bot API method unpinAllChatMessages; awaited on AsyncBot. Use this method to clear the list of pinned messages in a chat.

```python
bot.unpin_all_chat_messages(chat_id: int | str) -> Literal[True]
```

## `leave_chat`

Bot API method leaveChat; awaited on AsyncBot. Use this method for your bot to leave a group, supergroup or channel.

```python
bot.leave_chat(chat_id: int | str) -> Literal[True]
```

## `get_chat`

Bot API method getChat; awaited on AsyncBot. Use this method to get up-to-date information about the chat.

```python
bot.get_chat(chat_id: int | str) -> ChatFullInfo
```

## `get_chat_administrators`

Bot API method getChatAdministrators; awaited on AsyncBot. Use this method to get a list of administrators in a chat.

```python
bot.get_chat_administrators(chat_id: int | str, *, return_bots: bool | None = None) -> list[ChatMember]
```

## `get_chat_member_count`

Bot API method getChatMemberCount; awaited on AsyncBot. Use this method to get the number of members in a chat.

```python
bot.get_chat_member_count(chat_id: int | str) -> int
```

## `get_chat_member`

Bot API method getChatMember; awaited on AsyncBot. Use this method to get information about a member of a chat.

```python
bot.get_chat_member(chat_id: int | str, user_id: int) -> ChatMember
```

## `get_chat_share_theme_backdrops`

Bot API method getChatShareThemeBackdrops; awaited on AsyncBot. Use this method to get the list of backdrops, which can be used as the background of a theme of the screen for sharing a link to a user or a chat.

```python
bot.get_chat_share_theme_backdrops() -> ChatShareThemeBackdrops
```

## `get_user_personal_chat_messages`

Bot API method getUserPersonalChatMessages; awaited on AsyncBot. Use this method to get the last messages from the personal chat (i.e., the chat currently added to their profile) of a given user.

```python
bot.get_user_personal_chat_messages(user_id: int, *, limit: int) -> list[Message]
```

## `set_chat_sticker_set`

Bot API method setChatStickerSet; awaited on AsyncBot. Use this method to set a new group sticker set for a supergroup.

```python
bot.set_chat_sticker_set(chat_id: int | str, sticker_set_name: str) -> Literal[True]
```

## `delete_chat_sticker_set`

Bot API method deleteChatStickerSet; awaited on AsyncBot. Use this method to delete a group sticker set from a supergroup.

```python
bot.delete_chat_sticker_set(chat_id: int | str) -> Literal[True]
```

## `get_forum_topic_icon_stickers`

Bot API method getForumTopicIconStickers; awaited on AsyncBot. Use this method to get custom emoji stickers, which can be used as a forum topic icon by any user.

```python
bot.get_forum_topic_icon_stickers() -> list[Sticker]
```

## `create_forum_topic`

Bot API method createForumTopic; awaited on AsyncBot. Use this method to create a topic in a forum supergroup chat or a private chat with a user.

```python
bot.create_forum_topic(
    chat_id: int | str,
    name: str,
    *,
    icon_color: int | None = None,
    icon_custom_emoji_id: str | None = None,
) -> ForumTopic
```

## `edit_forum_topic`

Bot API method editForumTopic; awaited on AsyncBot. Use this method to edit the name and icon of a topic in a forum supergroup chat or a private chat with a user.

```python
bot.edit_forum_topic(
    chat_id: int | str,
    message_thread_id: int,
    *,
    name: str | None = None,
    icon_custom_emoji_id: str | None = None,
) -> Literal[True]
```

## `close_forum_topic`

Bot API method closeForumTopic; awaited on AsyncBot. Use this method to close an open topic in a forum supergroup chat.

```python
bot.close_forum_topic(chat_id: int | str, message_thread_id: int) -> Literal[True]
```

## `reopen_forum_topic`

Bot API method reopenForumTopic; awaited on AsyncBot. Use this method to reopen a closed topic in a forum supergroup chat.

```python
bot.reopen_forum_topic(chat_id: int | str, message_thread_id: int) -> Literal[True]
```

## `delete_forum_topic`

Bot API method deleteForumTopic; awaited on AsyncBot. Use this method to delete a forum topic along with all its messages in a forum supergroup chat or a private chat with a user.

```python
bot.delete_forum_topic(chat_id: int | str, message_thread_id: int) -> Literal[True]
```

## `unpin_all_forum_topic_messages`

Bot API method unpinAllForumTopicMessages; awaited on AsyncBot. Use this method to clear the list of pinned messages in a forum topic in a forum supergroup chat or a private chat with a user.

```python
bot.unpin_all_forum_topic_messages(chat_id: int | str, message_thread_id: int) -> Literal[True]
```

## `edit_general_forum_topic`

Bot API method editGeneralForumTopic; awaited on AsyncBot. Use this method to edit the name of the 'General' topic in a forum supergroup chat.

```python
bot.edit_general_forum_topic(chat_id: int | str, name: str) -> Literal[True]
```

## `close_general_forum_topic`

Bot API method closeGeneralForumTopic; awaited on AsyncBot. Use this method to close an open 'General' topic in a forum supergroup chat.

```python
bot.close_general_forum_topic(chat_id: int | str) -> Literal[True]
```

## `reopen_general_forum_topic`

Bot API method reopenGeneralForumTopic; awaited on AsyncBot. Use this method to reopen a closed 'General' topic in a forum supergroup chat.

```python
bot.reopen_general_forum_topic(chat_id: int | str) -> Literal[True]
```

## `hide_general_forum_topic`

Bot API method hideGeneralForumTopic; awaited on AsyncBot. Use this method to hide the 'General' topic in a forum supergroup chat.

```python
bot.hide_general_forum_topic(chat_id: int | str) -> Literal[True]
```

## `unhide_general_forum_topic`

Bot API method unhideGeneralForumTopic; awaited on AsyncBot. Use this method to unhide the 'General' topic in a forum supergroup chat.

```python
bot.unhide_general_forum_topic(chat_id: int | str) -> Literal[True]
```

## `unpin_all_general_forum_topic_messages`

Bot API method unpinAllGeneralForumTopicMessages; awaited on AsyncBot. Use this method to clear the list of pinned messages in a General forum topic.

```python
bot.unpin_all_general_forum_topic_messages(chat_id: int | str) -> Literal[True]
```

## `answer_callback_query`

Bot API method answerCallbackQuery; awaited on AsyncBot. Use this method to send answers to callback queries sent from inline keyboards or rich messages.

```python
bot.answer_callback_query(
    callback_query_id: str,
    text: str | None = None,
    *,
    show_alert: bool | None = None,
    url: str | None = None,
    cache_time: int | None = None,
) -> Literal[True]
```

## `answer_widget_query`

Bot API method answerWidgetQuery; awaited on AsyncBot. Use this method to send an answer to a query from a widget.

```python
bot.answer_widget_query(widget_query_id: str, data: str | None = None) -> Literal[True]
```

## `answer_guest_query`

Bot API method answerGuestQuery; awaited on AsyncBot. Use this method to reply to a received guest message.

```python
bot.answer_guest_query(guest_query_id: str, result: InlineQueryResult) -> SentGuestMessage
```

## `get_user_chat_boosts`

Bot API method getUserChatBoosts; awaited on AsyncBot. Use this method to get the list of boosts added to a chat by a user.

```python
bot.get_user_chat_boosts(chat_id: int | str, user_id: int) -> UserChatBoosts
```

## `get_business_connection`

Bot API method getBusinessConnection; awaited on AsyncBot. Use this method to get information about the connection of the bot with a business account.

```python
bot.get_business_connection(business_connection_id: str) -> BusinessConnection
```

## `get_managed_bot_token`

Bot API method getManagedBotToken; awaited on AsyncBot. Use this method to get the token of a managed bot.

```python
bot.get_managed_bot_token(user_id: int) -> str
```

## `replace_managed_bot_token`

Bot API method replaceManagedBotToken; awaited on AsyncBot. Use this method to revoke the current token of a managed bot and generate a new one.

```python
bot.replace_managed_bot_token(user_id: int) -> str
```

## `get_managed_bot_access_settings`

Bot API method getManagedBotAccessSettings; awaited on AsyncBot. Use this method to get the access settings of a managed bot.

```python
bot.get_managed_bot_access_settings(user_id: int) -> BotAccessSettings
```

## `set_managed_bot_access_settings`

Bot API method setManagedBotAccessSettings; awaited on AsyncBot. Use this method to change the access settings of a managed bot.

```python
bot.set_managed_bot_access_settings(
    user_id: int,
    is_access_restricted: bool,
    *,
    added_user_ids: Sequence[int] | None = None,
) -> Literal[True]
```

## `set_my_settings`

Bot API method setMySettings; awaited on AsyncBot. Use this method to change the settings of the bot.

```python
bot.set_my_settings(
    *,
    supports_inline_queries: bool | None = None,
    inline_query_placeholder: str | None = None,
    needs_inline_query_location: bool | None = None,
    inline_feedback_share_denominator: int | None = None,
    can_join_groups: bool | None = None,
    can_read_all_group_messages: bool | None = None,
    can_connect_to_business: bool | None = None,
    can_manage_bots: bool | None = None,
    supports_guest_queries: bool | None = None,
    supports_join_request_queries: bool | None = None,
    has_topics_enabled: bool | None = None,
    allows_users_to_create_topics: bool | None = None,
    has_topic_sidebar: bool | None = None,
    can_communicate_with_bots: bool | None = None,
    callback_query_mode: SetMySettingsCallbackQueryMode | None = None,
) -> Literal[True]
```

## `set_my_commands`

Bot API method setMyCommands; awaited on AsyncBot. Use this method to change the list of the bot's commands.

```python
bot.set_my_commands(
    commands: Sequence[BotCommand],
    *,
    scope: BotCommandScope | None = None,
    language_code: str | None = None,
) -> Literal[True]
```

## `delete_my_commands`

Bot API method deleteMyCommands; awaited on AsyncBot. Use this method to delete the list of the bot's commands for the given scope and user language.

```python
bot.delete_my_commands(*, scope: BotCommandScope | None = None, language_code: str | None = None) -> Literal[True]
```

## `get_my_commands`

Bot API method getMyCommands; awaited on AsyncBot. Use this method to get the current list of the bot's commands for the given scope and user language.

```python
bot.get_my_commands(*, scope: BotCommandScope | None = None, language_code: str | None = None) -> list[BotCommand]
```

## `set_my_name`

Bot API method setMyName; awaited on AsyncBot. Use this method to change the bot's name.

```python
bot.set_my_name(name: str | None = None, *, language_code: str | None = None) -> Literal[True]
```

## `get_my_name`

Bot API method getMyName; awaited on AsyncBot. Use this method to get the current bot name for the given user language.

```python
bot.get_my_name(*, language_code: str | None = None) -> BotName
```

## `set_my_description`

Bot API method setMyDescription; awaited on AsyncBot. Use this method to change the bot's description, which is shown in the chat with the bot if the chat is empty.

```python
bot.set_my_description(description: str | None = None, *, language_code: str | None = None) -> Literal[True]
```

## `get_my_description`

Bot API method getMyDescription; awaited on AsyncBot. Use this method to get the current bot description for the given user language.

```python
bot.get_my_description(*, language_code: str | None = None) -> BotDescription
```

## `set_my_short_description`

Bot API method setMyShortDescription; awaited on AsyncBot. Use this method to change the bot's short description, which is shown on the bot's profile page and is sent together with the link when users share the bot.

```python
bot.set_my_short_description(short_description: str | None = None, *, language_code: str | None = None) -> Literal[True]
```

## `get_my_short_description`

Bot API method getMyShortDescription; awaited on AsyncBot. Use this method to get the current bot short description for the given user language.

```python
bot.get_my_short_description(*, language_code: str | None = None) -> BotShortDescription
```

## `set_my_profile_photo`

Bot API method setMyProfilePhoto; awaited on AsyncBot. Changes the profile photo of the bot.

```python
bot.set_my_profile_photo(photo: InputProfilePhoto) -> Literal[True]
```

## `remove_my_profile_photo`

Bot API method removeMyProfilePhoto; awaited on AsyncBot. Removes the profile photo of the bot.

```python
bot.remove_my_profile_photo() -> Literal[True]
```

## `set_chat_menu_button`

Bot API method setChatMenuButton; awaited on AsyncBot. Use this method to change the bot's menu button in a private chat, or the default menu button.

```python
bot.set_chat_menu_button(chat_id: int | None = None, menu_button: MenuButton | None = None) -> Literal[True]
```

## `get_chat_menu_button`

Bot API method getChatMenuButton; awaited on AsyncBot. Use this method to get the current value of the bot's menu button in a private chat, or the default menu button.

```python
bot.get_chat_menu_button(chat_id: int | None = None) -> MenuButton
```

## `set_my_default_administrator_rights`

Bot API method setMyDefaultAdministratorRights; awaited on AsyncBot. Use this method to change the default administrator rights requested by the bot when it's added as an administrator to groups or channels.

```python
bot.set_my_default_administrator_rights(
    rights: ChatAdministratorRights | None = None,
    *,
    for_channels: bool | None = None,
) -> Literal[True]
```

## `get_my_default_administrator_rights`

Bot API method getMyDefaultAdministratorRights; awaited on AsyncBot. Use this method to get the current default administrator rights of the bot.

```python
bot.get_my_default_administrator_rights(*, for_channels: bool | None = None) -> ChatAdministratorRights
```

## `get_available_gifts`

Bot API method getAvailableGifts; awaited on AsyncBot. Returns the list of gifts that can be sent by the bot to users and channel chats.

```python
bot.get_available_gifts() -> Gifts
```

## `send_gift`

Bot API method sendGift; awaited on AsyncBot. Sends a gift to the given user or channel chat.

```python
bot.send_gift(
    gift_id: str,
    user_id: int | None = None,
    chat_id: int | str | None = None,
    *,
    pay_for_upgrade: bool | None = None,
    text: str | None = None,
    text_parse_mode: str | None = None,
    text_entities: Sequence[MessageEntity] | None = None,
) -> Literal[True]
```

## `gift_premium_subscription`

Bot API method giftPremiumSubscription; awaited on AsyncBot. Gifts a Telegram Premium subscription to the given user.

```python
bot.gift_premium_subscription(
    user_id: int,
    month_count: int,
    star_count: int,
    *,
    text: str | None = None,
    text_parse_mode: str | None = None,
    text_entities: Sequence[MessageEntity] | None = None,
) -> Literal[True]
```
