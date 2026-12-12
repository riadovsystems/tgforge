# Bot API methods: Games

The Bot API methods of the section "Games" of the official docs, in their order, on `Bot`; on `AsyncBot` the same methods take the same parameters and are awaited. Each is the Bot API name in snake_case.

## `send_game`

Bot API method sendGame; awaited on AsyncBot. Use this method to send a game.

```python
bot.send_game(
    chat_id: int | str,
    game_short_name: str,
    *,
    business_connection_id: str | None = None,
    message_thread_id: int | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    allow_paid_broadcast: bool | None = None,
    message_effect_id: str | None = None,
    reply_parameters: ReplyParameters | None = None,
    reply_markup: InlineKeyboardMarkup | None = None,
) -> Message
```

## `set_game_score`

Bot API method setGameScore; awaited on AsyncBot. Use this method to set the score of the specified user in a game message.

```python
bot.set_game_score(
    user_id: int,
    score: int,
    chat_id: int | None = None,
    message_id: int | None = None,
    *,
    force: bool | None = None,
    disable_edit_message: bool | None = None,
    inline_message_id: str | None = None,
) -> Message | Literal[True]
```

## `get_game_high_scores`

Bot API method getGameHighScores; awaited on AsyncBot. Use this method to get data for high score tables.

```python
bot.get_game_high_scores(
    user_id: int,
    chat_id: int | None = None,
    message_id: int | None = None,
    *,
    inline_message_id: str | None = None,
) -> list[GameHighScore]
```
