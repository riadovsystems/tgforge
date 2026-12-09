# Package layout

*Эта страница ещё не переведена на русский, поэтому ниже — английский оригинал.*

The top level holds only `Bot`, `AsyncBot`, `InputFile` and the version; everything else is in `tgforge.types`,
`tgforge.errors`, `tgforge.enums`, `tgforge.updates`, `tgforge.router`, `tgforge.webhook`, `tgforge.context`
(`Context`), `tgforge.state` (the storages and the `bot.state(...)` handles), `tgforge.state.redis` (with the
`redis` extra), `tgforge.utils.html`, `tgforge.utils.keyboards`, `tgforge.utils.broadcast` (`BroadcastReport`) and
`tgforge.testing` (`MockBot`, `AsyncMockBot`). A method that tgforge does not know yet is one call away: `bot.call("newMethod", chat_id=CHAT_ID)` returns the plain
decoded JSON.
