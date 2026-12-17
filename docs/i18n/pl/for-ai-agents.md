<!-- source: for-ai-agents.md sha256:55023fec4a145f5eb2b94c2d283de86680e5bd8722a5998f04caee8b7c9c583d -->

# Dla agentów AI { #for-ai-agents }

Agent piszący bota (albo człowiek, który dopiero poznaje tgforge) ma wszystko offline, dla zainstalowanej wersji:

- `python -m tgforge agents -o AGENTS.md` zapisuje do projektu bota przewodnik dla agentów piszących boty
  ([przewodnik](https://tgforge.riadov.app/guide/), `src/tgforge/AGENTS.md` w pakiecie): model działania, kompletny
  bot, przyjęte wzorce i to, czego nie robić. `python -m tgforge agents` go wypisuje.
- `python -m tgforge doc <name>` wypisuje sygnaturę, każdy parametr, napisany ręcznie przykład i link do dokumentacji Bot API dla
  metody (`send_message`, także `sendMessage`), skrótu, atrybutu bota, dekoratora, typu, wyliczenia, błędu lub
  funkcji pomocniczej; przy literówce podaje najbliższe nazwy.
- [`llms.txt`](https://tgforge.riadov.app/llms.txt) (llmstxt.org) to spis treści małych plików Markdown, po jednym na temat, każdy najwyżej 48 KB:
  sekcja przewodnika, strona tej witryny albo część dokumentacji referencyjnej (metody jednej sekcji dokumentacji Bot
  API, typy, które przyjmują lub zwracają, błędy, …), więc model czyta tylko to, czego potrzebuje;
  [`llms-full.txt`](https://tgforge.riadov.app/llms-full.txt) to wszystkie w jednym pliku.
- [`examples/`](https://github.com/riadovsystems/tgforge/tree/main/examples) zawiera kompletne boty (komendy
  i klawiatury, dialogi ze stanem, `AsyncBot`, routery, albumy i pobieranie plików, webhooki, rozsyłki, tryb inline),
  każdy sterowany testem z `MockBot` i sprawdzany przez pyright w trybie strict w CI.
- Odpowiedź z błędem mówi, co zrobić (`ChatNotFound`: "The chat_id is wrong, or the bot is not in that chat; …"),
  a atrybut z literówką wskazuje właściwy (`bot.sendMessage` → "did you mean bot.send_message?").
