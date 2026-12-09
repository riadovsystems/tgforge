<!-- source: package-layout.md sha256:4cb1fd8ee540b718a5b813135d57f004cf12e873dbbe765c0f2caac1ede65d55 -->

# Структура пакета { #package-layout }

На верхньому рівні лише `Bot`, `AsyncBot`, `InputFile` і версія; усе інше — у `tgforge.types`, `tgforge.errors`,
`tgforge.enums`, `tgforge.updates`, `tgforge.router`, `tgforge.webhook`, `tgforge.context` (`Context`),
`tgforge.state` (сховища й дескриптори `bot.state(...)`), `tgforge.state.redis` (з extra `redis`),
`tgforge.utils.html`, `tgforge.utils.keyboards`, `tgforge.utils.broadcast` (`BroadcastReport`) і `tgforge.testing`
(`MockBot`, `AsyncMockBot`). Метод, якого tgforge ще не знає, — це один виклик: `bot.call("newMethod", chat_id=CHAT_ID)`
повертає звичайний декодований JSON.
