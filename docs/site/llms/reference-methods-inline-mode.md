# Bot API methods: Inline mode

The Bot API methods of the section "Inline mode" of the official docs, in their order, on `Bot`; on `AsyncBot` the same methods take the same parameters and are awaited. Each is the Bot API name in snake_case.

## `answer_inline_query`

Bot API method answerInlineQuery; awaited on AsyncBot. Use this method to send answers to an inline query.

```python
bot.answer_inline_query(
    inline_query_id: str,
    results: Sequence[InlineQueryResult],
    *,
    cache_time: int | None = None,
    is_personal: bool | None = None,
    next_offset: str | None = None,
    button: InlineQueryResultsButton | None = None,
) -> Literal[True]
```
