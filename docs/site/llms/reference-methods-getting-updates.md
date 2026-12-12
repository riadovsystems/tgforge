# Bot API methods: Getting updates

The Bot API methods of the section "Getting updates" of the official docs, in their order, on `Bot`; on `AsyncBot` the same methods take the same parameters and are awaited. Each is the Bot API name in snake_case.

## `get_updates`

Bot API method getUpdates; awaited on AsyncBot. Use this method to receive incoming updates using long polling (wiki).

```python
bot.get_updates(
    *,
    offset: int | None = None,
    limit: int | None = None,
    timeout: int | None = None,
    allowed_updates: list[str] | None = None,
) -> list[Update]
```

## `set_webhook`

Bot API method setWebhook; awaited on AsyncBot. Use this method to specify a URL and receive incoming updates via an outgoing webhook.

```python
bot.set_webhook(
    url: str,
    *,
    certificate: InputFile | None = None,
    ip_address: str | None = None,
    max_connections: int | None = None,
    allowed_updates: list[str] | None = None,
    drop_pending_updates: bool | None = None,
    secret_token: str | None = None,
) -> Literal[True]
```

## `delete_webhook`

Bot API method deleteWebhook; awaited on AsyncBot. Use this method to remove webhook integration if you decide to switch back to getUpdates.

```python
bot.delete_webhook(*, drop_pending_updates: bool | None = None) -> Literal[True]
```

## `get_webhook_info`

Bot API method getWebhookInfo; awaited on AsyncBot. Use this method to get the current webhook status.

```python
bot.get_webhook_info() -> WebhookInfo
```
