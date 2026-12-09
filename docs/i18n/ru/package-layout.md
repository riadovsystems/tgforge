<!-- source: package-layout.md sha256:4cb1fd8ee540b718a5b813135d57f004cf12e873dbbe765c0f2caac1ede65d55 -->

# Структура пакета { #package-layout }

На верхнем уровне только `Bot`, `AsyncBot`, `InputFile` и версия; всё остальное — в `tgforge.types`, `tgforge.errors`,
`tgforge.enums`, `tgforge.updates`, `tgforge.router`, `tgforge.webhook`, `tgforge.context` (`Context`),
`tgforge.state` (хранилища и объекты `bot.state(...)`), `tgforge.state.redis` (с extra `redis`),
`tgforge.utils.html`, `tgforge.utils.keyboards`, `tgforge.utils.broadcast` (`BroadcastReport`) и `tgforge.testing`
(`MockBot`, `AsyncMockBot`). Метод, которого tgforge ещё не знает, вызывается одной строкой:
`bot.call("newMethod", chat_id=CHAT_ID)` возвращает обычный декодированный JSON.
