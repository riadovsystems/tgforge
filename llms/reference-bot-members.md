# Other bot members and decorators

The handler decorators, running the bot, routers, state and the conveniences on `Bot` / `AsyncBot`.

## `broadcast`

Bot member; awaited on AsyncBot. Send to many chats, one after another, and report who got it:

```python
bot.broadcast(
    chat_ids: Iterable[_ChatIdT],
    send: Callable[[_ChatIdT], object] | None = None,
    /,
    *,
    copy: Message | None = None,
) -> BroadcastReport
```

## `call`

Bot member; awaited on AsyncBot. Call any Bot API method by its name from the docs, e.g. one added to Telegram after this release.

```python
bot.call(method: str, /, **params: Any) -> Any
```

## `close_client`

Bot member; awaited on AsyncBot. Close the HTTP client if the bot created it; a client passed as `client=` is left open.

```python
bot.close_client() -> None
```

## `data`

Bot member. A plain `dict` for objects the whole bot shares (a database pool, configuration), the same object for the bot's lifetime: kept in this process only, never written to the storage and not locked.

```python
bot.data: dict[str, Any]
```

## `deep_link`

Bot member; awaited on AsyncBot. The `t.me` link that opens this bot with `/start <payload>`:

```python
bot.deep_link(payload: str | None = None, *, group: bool = False) -> str
```

## `download`

Bot member; awaited on AsyncBot. Download a file the bot received: its bytes, or, with `save_to=`, nothing, the file streamed there in chunks:

```python
bot.download(
    file: str | File | _HasFileId,
    /,
    *,
    save_to: str | os.PathLike[str] | IO[bytes] | None = None,
) -> bytes | None
```

## `health`

Bot member. The health of long polling now: a plain method on both bots, never awaited, callable from any thread (a health check, a watchdog, a handler):

```python
bot.health(*, window: float | None = None) -> HealthStatus
```

## `include`

Bot member. Add the handlers of `router` (and of the routers it includes) here, in their order.

```python
bot.include(router: Router, /) -> None
```

## `middleware`

Decorator. Register a middleware that wraps the handling of every update; use as `@bot.middleware`.

```python
bot.middleware(middleware: _Middleware, /) -> _Middleware
```

## `on_business_connection`

Decorator. Register a handler of `business_connection` updates: The bot was connected to or disconnected from a business account, or a user edited an existing connection with the bot

```python
bot.on_business_connection(
    *,
    state: str | Sequence[str] | None = None,
    func: Callable[[BusinessConnection], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_BusinessConnectionHandler], _BusinessConnectionHandler]
```

## `on_business_message`

Decorator. Register a handler of `business_message` updates: New message from a connected business account

```python
bot.on_business_message(
    *,
    chat_type: ChatType | Sequence[ChatType] | None = None,
    content: MessageContent | Sequence[MessageContent] | None = None,
    commands: str | Sequence[str] | None = None,
    text: str | Sequence[str] | None = None,
    regexp: str | re.Pattern[str] | Sequence[str | re.Pattern[str]] | None = None,
    state: str | Sequence[str] | None = None,
    admin_only: bool | None = None,
    func: Callable[[Message], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_MessageHandler], _MessageHandler]
```

## `on_callback_query`

Decorator. Register a handler of `callback_query` updates: New incoming callback query

```python
bot.on_callback_query(
    *,
    chat_type: ChatType | Sequence[ChatType] | None = None,
    data: str | Sequence[str] | None = None,
    prefix: str | Sequence[str] | None = None,
    state: str | Sequence[str] | None = None,
    admin_only: bool | None = None,
    func: Callable[[CallbackQuery], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_CallbackQueryHandler], _CallbackQueryHandler]
```

## `on_channel_post`

Decorator. Register a handler of `channel_post` updates: New incoming channel post of any kind - text, photo, sticker, etc.

```python
bot.on_channel_post(
    *,
    chat_type: ChatType | Sequence[ChatType] | None = None,
    content: MessageContent | Sequence[MessageContent] | None = None,
    commands: str | Sequence[str] | None = None,
    text: str | Sequence[str] | None = None,
    regexp: str | re.Pattern[str] | Sequence[str | re.Pattern[str]] | None = None,
    state: str | Sequence[str] | None = None,
    admin_only: bool | None = None,
    func: Callable[[Message], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_MessageHandler], _MessageHandler]
```

## `on_chat_boost`

Decorator. Register a handler of `chat_boost` updates: A chat boost was added or changed.

```python
bot.on_chat_boost(
    *,
    chat_type: ChatType | Sequence[ChatType] | None = None,
    func: Callable[[ChatBoostUpdated], object] | None = None,
) -> Callable[[_ChatBoostUpdatedHandler], _ChatBoostUpdatedHandler]
```

## `on_chat_join_request`

Decorator. Register a handler of `chat_join_request` updates: A request to join the chat has been sent.

```python
bot.on_chat_join_request(
    *,
    chat_type: ChatType | Sequence[ChatType] | None = None,
    state: str | Sequence[str] | None = None,
    func: Callable[[ChatJoinRequest], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_ChatJoinRequestHandler], _ChatJoinRequestHandler]
```

## `on_chat_member`

Decorator. Register a handler of `chat_member` updates: A chat member's status was updated in a chat.

```python
bot.on_chat_member(
    *,
    chat_type: ChatType | Sequence[ChatType] | None = None,
    state: str | Sequence[str] | None = None,
    func: Callable[[ChatMemberUpdated], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_ChatMemberUpdatedHandler], _ChatMemberUpdatedHandler]
```

## `on_chosen_inline_result`

Decorator. Register a handler of `chosen_inline_result` updates: The result of an inline query that was chosen by a user and sent to their chat partner.

```python
bot.on_chosen_inline_result(
    *,
    state: str | Sequence[str] | None = None,
    func: Callable[[ChosenInlineResult], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_ChosenInlineResultHandler], _ChosenInlineResultHandler]
```

## `on_deleted_business_messages`

Decorator. Register a handler of `deleted_business_messages` updates: Messages were deleted from a connected business account

```python
bot.on_deleted_business_messages(
    *,
    chat_type: ChatType | Sequence[ChatType] | None = None,
    func: Callable[[BusinessMessagesDeleted], object] | None = None,
) -> Callable[[_BusinessMessagesDeletedHandler], _BusinessMessagesDeletedHandler]
```

## `on_edited_business_message`

Decorator. Register a handler of `edited_business_message` updates: New version of a message from a connected business account

```python
bot.on_edited_business_message(
    *,
    chat_type: ChatType | Sequence[ChatType] | None = None,
    content: MessageContent | Sequence[MessageContent] | None = None,
    commands: str | Sequence[str] | None = None,
    text: str | Sequence[str] | None = None,
    regexp: str | re.Pattern[str] | Sequence[str | re.Pattern[str]] | None = None,
    state: str | Sequence[str] | None = None,
    admin_only: bool | None = None,
    func: Callable[[Message], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_MessageHandler], _MessageHandler]
```

## `on_edited_channel_post`

Decorator. Register a handler of `edited_channel_post` updates: New version of a channel post that is known to the bot and was edited.

```python
bot.on_edited_channel_post(
    *,
    chat_type: ChatType | Sequence[ChatType] | None = None,
    content: MessageContent | Sequence[MessageContent] | None = None,
    commands: str | Sequence[str] | None = None,
    text: str | Sequence[str] | None = None,
    regexp: str | re.Pattern[str] | Sequence[str | re.Pattern[str]] | None = None,
    state: str | Sequence[str] | None = None,
    admin_only: bool | None = None,
    func: Callable[[Message], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_MessageHandler], _MessageHandler]
```

## `on_edited_message`

Decorator. Register a handler of `edited_message` updates: New version of a message that is known to the bot and was edited.

```python
bot.on_edited_message(
    *,
    chat_type: ChatType | Sequence[ChatType] | None = None,
    content: MessageContent | Sequence[MessageContent] | None = None,
    commands: str | Sequence[str] | None = None,
    text: str | Sequence[str] | None = None,
    regexp: str | re.Pattern[str] | Sequence[str | re.Pattern[str]] | None = None,
    state: str | Sequence[str] | None = None,
    admin_only: bool | None = None,
    func: Callable[[Message], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_MessageHandler], _MessageHandler]
```

## `on_error`

Decorator. Register the error handler; use as `@bot.on_error`.

```python
bot.on_error(handler: _ErrorHandler, /) -> _ErrorHandler
```

## `on_guest_message`

Decorator. Register a handler of `guest_message` updates: New guest message.

```python
bot.on_guest_message(
    *,
    chat_type: ChatType | Sequence[ChatType] | None = None,
    content: MessageContent | Sequence[MessageContent] | None = None,
    commands: str | Sequence[str] | None = None,
    text: str | Sequence[str] | None = None,
    regexp: str | re.Pattern[str] | Sequence[str | re.Pattern[str]] | None = None,
    state: str | Sequence[str] | None = None,
    admin_only: bool | None = None,
    func: Callable[[Message], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_MessageHandler], _MessageHandler]
```

## `on_inline_query`

Decorator. Register a handler of `inline_query` updates: New incoming inline query

```python
bot.on_inline_query(
    *,
    chat_type: InlineQueryChatType | Sequence[InlineQueryChatType] | None = None,
    state: str | Sequence[str] | None = None,
    func: Callable[[InlineQuery], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_InlineQueryHandler], _InlineQueryHandler]
```

## `on_managed_bot`

Decorator. Register a handler of `managed_bot` updates: A new bot was created to be managed by the bot, or the token or owner of a managed bot was changed

```python
bot.on_managed_bot(
    *,
    state: str | Sequence[str] | None = None,
    func: Callable[[ManagedBotUpdated], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_ManagedBotUpdatedHandler], _ManagedBotUpdatedHandler]
```

## `on_message`

Decorator. Register a handler of `message` updates: New incoming message of any kind - text, photo, sticker, etc.

```python
bot.on_message(
    *,
    chat_type: ChatType | Sequence[ChatType] | None = None,
    content: MessageContent | Sequence[MessageContent] | None = None,
    commands: str | Sequence[str] | None = None,
    text: str | Sequence[str] | None = None,
    regexp: str | re.Pattern[str] | Sequence[str | re.Pattern[str]] | None = None,
    state: str | Sequence[str] | None = None,
    admin_only: bool | None = None,
    func: Callable[[Message], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_MessageHandler], _MessageHandler]
```

## `on_message_reaction`

Decorator. Register a handler of `message_reaction` updates: A reaction to a message was changed by a user.

```python
bot.on_message_reaction(
    *,
    chat_type: ChatType | Sequence[ChatType] | None = None,
    state: str | Sequence[str] | None = None,
    func: Callable[[MessageReactionUpdated], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_MessageReactionUpdatedHandler], _MessageReactionUpdatedHandler]
```

## `on_message_reaction_count`

Decorator. Register a handler of `message_reaction_count` updates: Reactions to a message with anonymous reactions were changed.

```python
bot.on_message_reaction_count(
    *,
    chat_type: ChatType | Sequence[ChatType] | None = None,
    func: Callable[[MessageReactionCountUpdated], object] | None = None,
) -> Callable[[_MessageReactionCountUpdatedHandler], _MessageReactionCountUpdatedHandler]
```

## `on_my_chat_member`

Decorator. Register a handler of `my_chat_member` updates: The bot's chat member status was updated in a chat.

```python
bot.on_my_chat_member(
    *,
    chat_type: ChatType | Sequence[ChatType] | None = None,
    state: str | Sequence[str] | None = None,
    func: Callable[[ChatMemberUpdated], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_ChatMemberUpdatedHandler], _ChatMemberUpdatedHandler]
```

## `on_poll`

Decorator. Register a handler of `poll` updates: New poll state.

```python
bot.on_poll(*, func: Callable[[Poll], object] | None = None) -> Callable[[_PollHandler], _PollHandler]
```

## `on_poll_answer`

Decorator. Register a handler of `poll_answer` updates: A user changed their answer in a non-anonymous poll.

```python
bot.on_poll_answer(
    *,
    state: str | Sequence[str] | None = None,
    func: Callable[[PollAnswer], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_PollAnswerHandler], _PollAnswerHandler]
```

## `on_pre_checkout_query`

Decorator. Register a handler of `pre_checkout_query` updates: New incoming pre-checkout query.

```python
bot.on_pre_checkout_query(
    *,
    state: str | Sequence[str] | None = None,
    func: Callable[[PreCheckoutQuery], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_PreCheckoutQueryHandler], _PreCheckoutQueryHandler]
```

## `on_purchased_paid_media`

Decorator. Register a handler of `purchased_paid_media` updates: A user purchased paid media with a non-empty payload sent by the bot in a non-channel chat

```python
bot.on_purchased_paid_media(
    *,
    state: str | Sequence[str] | None = None,
    func: Callable[[PaidMediaPurchased], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_PaidMediaPurchasedHandler], _PaidMediaPurchasedHandler]
```

## `on_removed_chat_boost`

Decorator. Register a handler of `removed_chat_boost` updates: A boost was removed from a chat.

```python
bot.on_removed_chat_boost(
    *,
    chat_type: ChatType | Sequence[ChatType] | None = None,
    func: Callable[[ChatBoostRemoved], object] | None = None,
) -> Callable[[_ChatBoostRemovedHandler], _ChatBoostRemovedHandler]
```

## `on_shared_widget_query`

Decorator. Register a handler of `shared_widget_query` updates: New incoming query from a forwarded message with a shared widget

```python
bot.on_shared_widget_query(
    *,
    state: str | Sequence[str] | None = None,
    func: Callable[[SharedWidgetQuery], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_SharedWidgetQueryHandler], _SharedWidgetQueryHandler]
```

## `on_shipping_query`

Decorator. Register a handler of `shipping_query` updates: New incoming shipping query.

```python
bot.on_shipping_query(
    *,
    state: str | Sequence[str] | None = None,
    func: Callable[[ShippingQuery], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_ShippingQueryHandler], _ShippingQueryHandler]
```

## `on_stopped_message_generation`

Decorator. Register a handler of `stopped_message_generation` updates: A user asked the bot to stop the generation of a message

```python
bot.on_stopped_message_generation(
    *,
    chat_type: ChatType | Sequence[ChatType] | None = None,
    func: Callable[[MessageGenerationStopped], object] | None = None,
) -> Callable[[_MessageGenerationStoppedHandler], _MessageGenerationStoppedHandler]
```

## `on_subscription`

Decorator. Register a handler of `subscription` updates: User payment subscription has changed

```python
bot.on_subscription(
    *,
    state: str | Sequence[str] | None = None,
    func: Callable[[BotSubscriptionUpdated], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_BotSubscriptionUpdatedHandler], _BotSubscriptionUpdatedHandler]
```

## `on_throttled`

Decorator. Register the handler of throttled updates; use as `@bot.on_throttled`.

```python
bot.on_throttled(handler: _ThrottledHandler, /) -> _ThrottledHandler
```

## `on_widget_query`

Decorator. Register a handler of `widget_query` updates: New incoming query from a widget in a message sent by the bot or via the bot

```python
bot.on_widget_query(
    *,
    chat_type: WidgetQueryChatType | Sequence[WidgetQueryChatType] | None = None,
    state: str | Sequence[str] | None = None,
    func: Callable[[WidgetQuery], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_WidgetQueryHandler], _WidgetQueryHandler]
```

## `process_update`

Bot member; awaited on AsyncBot. Dispatch one update received by a webhook; for a web framework's view.

```python
bot.process_update(data: bytes | bytearray | str | dict[str, Any] | Update, /) -> None
```

## `run_in_background`

Bot member. Run `function(*args, **kwargs)` in a daemon thread of its own and return its `Future` at once; a plain method, callable from a handler or anywhere.

```python
bot.run_in_background(function: Callable[_P, _T], /, *args: _P.args, **kwargs: _P.kwargs) -> Future[_T]
```

## `run_polling`

Bot member; awaited on AsyncBot. Receive updates with long polling and dispatch them until `stop_polling` is called.

```python
bot.run_polling(
    *,
    timeout: int = 10,
    allowed_updates: Sequence[str] | None = None,
    workers: int = 2,
    health_port: int | None = None,
    health_host: str = '127.0.0.1',
    health_window: float | None = None,
) -> None
```

## `run_webhook`

Bot member; awaited on AsyncBot. Receive updates with a webhook served by a built-in HTTP server until `stop_webhook` is called; standard library only, meant to run behind a reverse proxy that terminates HTTPS.

```python
bot.run_webhook(
    url: str,
    *,
    host: str = '127.0.0.1',
    port: int = 8080,
    path: str | None = None,
    secret_token: str | None = None,
    allowed_updates: Sequence[str] | None = None,
    workers: int = 2,
    ssl_context: ssl.SSLContext | None = None,
) -> None
```

## `state`

Bot member. The state and data of one user in one chat: a handle whose methods read and write the bot's storage directly, usable anywhere (handlers, admin tools, schedulers, other threads).

```python
bot.state(obj: object = None, /, *, user_id: int | None = None, chat_id: int | None = None) -> StateHandle
```

## `stop_polling`

Bot member. Make a running `run_polling` return; a plain method on both bots, callable from a handler, another thread or (on `AsyncBot`) another task.

```python
bot.stop_polling() -> None
```

## `stop_webhook`

Bot member. Make a running `run_webhook` return; a plain method on both bots, callable from a handler, another thread or (on `AsyncBot`) another task.

```python
bot.stop_webhook() -> None
```
