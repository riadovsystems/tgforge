# Bot API methods: Available methods (2)

## `verify_user`

Bot API method verifyUser; awaited on AsyncBot. Verifies a user on behalf of the organization which is represented by the bot.

```python
bot.verify_user(
    user_id: int,
    *,
    custom_description: str | None = None,
    custom_description_parse_mode: str | None = None,
    custom_description_entities: Sequence[MessageEntity] | None = None,
) -> Literal[True]
```

## `verify_chat`

Bot API method verifyChat; awaited on AsyncBot. Verifies a chat on behalf of the organization which is represented by the bot.

```python
bot.verify_chat(
    chat_id: int | str,
    *,
    custom_description: str | None = None,
    custom_description_parse_mode: str | None = None,
    custom_description_entities: Sequence[MessageEntity] | None = None,
) -> Literal[True]
```

## `remove_user_verification`

Bot API method removeUserVerification; awaited on AsyncBot. Removes verification from a user who is currently verified on behalf of the organization represented by the bot.

```python
bot.remove_user_verification(user_id: int) -> Literal[True]
```

## `remove_chat_verification`

Bot API method removeChatVerification; awaited on AsyncBot. Removes verification from a chat that is currently verified on behalf of the organization represented by the bot.

```python
bot.remove_chat_verification(chat_id: int | str) -> Literal[True]
```

## `read_business_message`

Bot API method readBusinessMessage; awaited on AsyncBot. Marks an incoming message as read on behalf of a business account.

```python
bot.read_business_message(business_connection_id: str, chat_id: int, message_id: int) -> Literal[True]
```

## `delete_business_messages`

Bot API method deleteBusinessMessages; awaited on AsyncBot. Deletes messages on behalf of a business account.

```python
bot.delete_business_messages(business_connection_id: str, message_ids: Sequence[int]) -> Literal[True]
```

## `set_business_account_name`

Bot API method setBusinessAccountName; awaited on AsyncBot. Changes the first and last name of a managed business account.

```python
bot.set_business_account_name(
    business_connection_id: str,
    first_name: str,
    *,
    last_name: str | None = None,
) -> Literal[True]
```

## `set_business_account_username`

Bot API method setBusinessAccountUsername; awaited on AsyncBot. Changes the username of a managed business account.

```python
bot.set_business_account_username(business_connection_id: str, username: str | None = None) -> Literal[True]
```

## `set_business_account_bio`

Bot API method setBusinessAccountBio; awaited on AsyncBot. Changes the bio of a managed business account.

```python
bot.set_business_account_bio(business_connection_id: str, bio: str | None = None) -> Literal[True]
```

## `set_business_account_profile_photo`

Bot API method setBusinessAccountProfilePhoto; awaited on AsyncBot. Changes the profile photo of a managed business account.

```python
bot.set_business_account_profile_photo(
    business_connection_id: str,
    photo: InputProfilePhoto,
    *,
    is_public: bool | None = None,
) -> Literal[True]
```

## `remove_business_account_profile_photo`

Bot API method removeBusinessAccountProfilePhoto; awaited on AsyncBot. Removes the current profile photo of a managed business account.

```python
bot.remove_business_account_profile_photo(
    business_connection_id: str,
    *,
    is_public: bool | None = None,
) -> Literal[True]
```

## `set_business_account_gift_settings`

Bot API method setBusinessAccountGiftSettings; awaited on AsyncBot. Changes the privacy settings pertaining to incoming gifts in a managed business account.

```python
bot.set_business_account_gift_settings(
    business_connection_id: str,
    show_gift_button: bool,
    accepted_gift_types: AcceptedGiftTypes,
) -> Literal[True]
```

## `get_business_account_star_balance`

Bot API method getBusinessAccountStarBalance; awaited on AsyncBot. Returns the amount of Telegram Stars owned by a managed business account.

```python
bot.get_business_account_star_balance(business_connection_id: str) -> StarAmount
```

## `transfer_business_account_stars`

Bot API method transferBusinessAccountStars; awaited on AsyncBot. Transfers Telegram Stars from the business account balance to the bot's balance.

```python
bot.transfer_business_account_stars(business_connection_id: str, star_count: int) -> Literal[True]
```

## `get_business_account_gifts`

Bot API method getBusinessAccountGifts; awaited on AsyncBot. Returns the gifts received and owned by a managed business account.

```python
bot.get_business_account_gifts(
    business_connection_id: str,
    *,
    exclude_unsaved: bool | None = None,
    exclude_saved: bool | None = None,
    exclude_unlimited: bool | None = None,
    exclude_limited_upgradable: bool | None = None,
    exclude_limited_non_upgradable: bool | None = None,
    exclude_unique: bool | None = None,
    exclude_from_blockchain: bool | None = None,
    sort_by_price: bool | None = None,
    offset: str | None = None,
    limit: int | None = None,
) -> OwnedGifts
```

## `get_user_gifts`

Bot API method getUserGifts; awaited on AsyncBot. Returns the gifts owned and hosted by a user.

```python
bot.get_user_gifts(
    user_id: int,
    *,
    exclude_unlimited: bool | None = None,
    exclude_limited_upgradable: bool | None = None,
    exclude_limited_non_upgradable: bool | None = None,
    exclude_from_blockchain: bool | None = None,
    exclude_unique: bool | None = None,
    sort_by_price: bool | None = None,
    offset: str | None = None,
    limit: int | None = None,
) -> OwnedGifts
```

## `get_chat_gifts`

Bot API method getChatGifts; awaited on AsyncBot. Returns the gifts owned by a chat.

```python
bot.get_chat_gifts(
    chat_id: int | str,
    *,
    exclude_unsaved: bool | None = None,
    exclude_saved: bool | None = None,
    exclude_unlimited: bool | None = None,
    exclude_limited_upgradable: bool | None = None,
    exclude_limited_non_upgradable: bool | None = None,
    exclude_from_blockchain: bool | None = None,
    exclude_unique: bool | None = None,
    sort_by_price: bool | None = None,
    offset: str | None = None,
    limit: int | None = None,
) -> OwnedGifts
```

## `get_unique_gift`

Bot API method getUniqueGift; awaited on AsyncBot. Use this method to get information about a unique gift by its name.

```python
bot.get_unique_gift(name: str) -> UniqueGift
```

## `convert_gift_to_stars`

Bot API method convertGiftToStars; awaited on AsyncBot. Converts a given regular gift to Telegram Stars.

```python
bot.convert_gift_to_stars(business_connection_id: str, owned_gift_id: str) -> Literal[True]
```

## `upgrade_gift`

Bot API method upgradeGift; awaited on AsyncBot. Upgrades a given regular gift to a unique gift.

```python
bot.upgrade_gift(
    business_connection_id: str,
    owned_gift_id: str,
    *,
    keep_original_details: bool | None = None,
    star_count: int | None = None,
) -> Literal[True]
```

## `transfer_gift`

Bot API method transferGift; awaited on AsyncBot. Transfers an owned unique gift to another user.

```python
bot.transfer_gift(
    business_connection_id: str,
    owned_gift_id: str,
    new_owner_chat_id: int,
    *,
    star_count: int | None = None,
) -> Literal[True]
```

## `delete_business_account_gift`

Bot API method deleteBusinessAccountGift; awaited on AsyncBot. Deletes a regular gift owned by a managed business account without receiving Telegram Stars for it.

```python
bot.delete_business_account_gift(business_connection_id: str, owned_gift_id: str) -> Literal[True]
```

## `post_story`

Bot API method postStory; awaited on AsyncBot. Posts a story on behalf of a managed business account.

```python
bot.post_story(
    business_connection_id: str,
    content: InputStoryContent,
    active_period: int,
    *,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: Sequence[MessageEntity] | None = None,
    areas: Sequence[StoryArea] | None = None,
    post_to_chat_page: bool | None = None,
    protect_content: bool | None = None,
) -> Story
```

## `repost_story`

Bot API method repostStory; awaited on AsyncBot. Reposts a story on behalf of a business account from another business account.

```python
bot.repost_story(
    business_connection_id: str,
    from_chat_id: int,
    from_story_id: int,
    active_period: int,
    *,
    post_to_chat_page: bool | None = None,
    protect_content: bool | None = None,
) -> Story
```

## `edit_story`

Bot API method editStory; awaited on AsyncBot. Edits a story previously posted by the bot on behalf of a managed business account.

```python
bot.edit_story(
    business_connection_id: str,
    story_id: int,
    content: InputStoryContent,
    *,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: Sequence[MessageEntity] | None = None,
    areas: Sequence[StoryArea] | None = None,
) -> Story
```

## `delete_story`

Bot API method deleteStory; awaited on AsyncBot. Deletes a story previously posted by the bot on behalf of a managed business account.

```python
bot.delete_story(business_connection_id: str, story_id: int) -> Literal[True]
```

## `answer_web_app_query`

Bot API method answerWebAppQuery; awaited on AsyncBot. Use this method to set the result of an interaction with a Web App and send a corresponding message on behalf of the user to the chat from which the query originated.

```python
bot.answer_web_app_query(web_app_query_id: str, result: InlineQueryResult) -> SentWebAppMessage
```

## `save_prepared_inline_message`

Bot API method savePreparedInlineMessage; awaited on AsyncBot. Stores a message that can be sent by a user of a Mini App.

```python
bot.save_prepared_inline_message(
    user_id: int,
    result: InlineQueryResult,
    *,
    allow_user_chats: bool | None = None,
    allow_bot_chats: bool | None = None,
    allow_group_chats: bool | None = None,
    allow_channel_chats: bool | None = None,
) -> PreparedInlineMessage
```

## `save_prepared_keyboard_button`

Bot API method savePreparedKeyboardButton; awaited on AsyncBot. Stores a keyboard button that can be used by a user within a Mini App.

```python
bot.save_prepared_keyboard_button(user_id: int, button: KeyboardButton) -> PreparedKeyboardButton
```
