# Types: Inline mode

The types that a method of the section "Inline mode" of the Bot API docs is the first to take or return, with the members of such a union, in the order of the docs, as their constructors: the fields with their types (`from` is `from_user`). Import them from `tgforge.types`.

## `InlineQueryResultsButton`

Type (tgforge.types). This object represents a button to be shown above inline query results.

```python
class InlineQueryResultsButton
InlineQueryResultsButton(*, text: str, web_app: WebAppInfo | None = None, start_parameter: str | None = None)
```
