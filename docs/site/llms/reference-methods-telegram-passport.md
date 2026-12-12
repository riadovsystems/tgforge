# Bot API methods: Telegram Passport

The Bot API methods of the section "Telegram Passport" of the official docs, in their order, on `Bot`; on `AsyncBot` the same methods take the same parameters and are awaited. Each is the Bot API name in snake_case.

## `set_passport_data_errors`

Bot API method setPassportDataErrors; awaited on AsyncBot. Informs a user that some of the Telegram Passport elements they provided contain errors.

```python
bot.set_passport_data_errors(user_id: int, errors: Sequence[PassportElementError]) -> Literal[True]
```
