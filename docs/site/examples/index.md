# Examples

Complete bots, each a script you run with your bot's token and each tested in CI with `MockBot`. Their sources are in [`examples/`](https://github.com/riadovsystems/tgforge/tree/main/examples) on GitHub.

- [`admin_broadcast.py`](admin_broadcast.md): Announcements: users subscribe in private, administrators of a staff group broadcast a post to all of them.
- [`async_bot.py`](async_bot.md): A dialog on `AsyncBot`: `async def` handlers, every call awaited, `context.state` / `context.data` as on `Bot`.
- [`commands_and_keyboard.py`](commands_and_keyboard.md): Commands, an inline keyboard and callback queries.
- [`dialog_with_state.py`](dialog_with_state.md): A dialog in steps: `context.state` names the step, `context.data` keeps the answers.
- [`echo.py`](echo.md): Echo bot: sends every text message back to its chat.
- [`inline_mode.py`](inline_mode.md): Inline mode: type `@your_bot green` in any chat and pick a tea card to send there.
- [`media_and_albums.py`](media_and_albums.md): Albums, downloads and uploads: a photo inbox.
- [`routers/`](routers.md): A bot split into modules: each module holds a `Router`, this entry point builds the bot and includes them.
- [`webhook.py`](webhook.md): Receiving updates with a webhook: the built-in server, or a view in your own web framework.
