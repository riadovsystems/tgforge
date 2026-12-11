<!-- source: package-layout.md sha256:4cb1fd8ee540b718a5b813135d57f004cf12e873dbbe765c0f2caac1ede65d55 -->

# Struktura pakietu { #package-layout }

Najwyższy poziom zawiera tylko `Bot`, `AsyncBot`, `InputFile` i wersję; wszystko inne jest w `tgforge.types`,
`tgforge.errors`, `tgforge.enums`, `tgforge.updates`, `tgforge.router`, `tgforge.webhook`, `tgforge.context`
(`Context`), `tgforge.state` (magazyny i uchwyty `bot.state(...)`), `tgforge.state.redis` (z extra `redis`),
`tgforge.utils.html`, `tgforge.utils.keyboards`, `tgforge.utils.broadcast` (`BroadcastReport`) i `tgforge.testing`
(`MockBot`, `AsyncMockBot`). Metoda, której tgforge jeszcze nie zna, jest o jedno wywołanie dalej:
`bot.call("newMethod", chat_id=CHAT_ID)` zwraca zwykły zdekodowany JSON.
