## State

`context.state` (a `str` or `None`) and `context.data` (a `dict`) belong to the update's user in that chat, are saved
after the handler returns (not when it raises), and are matched by the `state=` filter: a name, a list of names, `""`
for no state, `"*"` for any. Outside a handler, `bot.state(user_id=…)` (`.get()`, `.set(...)`, `.clear()`,
`.get_data()`, `.update_data(...)`) reads and writes the storage directly. State lives in memory by default;
`storage=SqliteStorage("bot.sqlite3")` (from `tgforge.state`) keeps dialogs across restarts. `bot.data` is a plain
`dict` for bot-wide objects (configuration, a database pool), never stored.
