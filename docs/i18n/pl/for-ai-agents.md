<!-- source: for-ai-agents.md sha256:6556c3171888f1b6745a9e7b63e928faf5fca3e2a13f5b61c68345900f11e3de -->

# Dla agentów AI { #for-ai-agents }

Agent piszący bota (albo człowiek, który dopiero poznaje tgforge) ma wszystko offline, dla zainstalowanej wersji:

- `python -m tgforge agents -o AGENTS.md` zapisuje do projektu bota przewodnik dla agentów piszących boty
  ([przewodnik](https://tgforge.riadov.app/guide/), `src/tgforge/AGENTS.md` w pakiecie): model działania, kompletny
  bot, przyjęte wzorce i to, czego nie robić. `python -m tgforge agents` go wypisuje.
- `python -m tgforge doc <name>` wypisuje sygnaturę, każdy parametr, przykład i link do dokumentacji Bot API dla
  metody (`send_message`, także `sendMessage`), skrótu, atrybutu bota, dekoratora, typu, wyliczenia, błędu lub
  funkcji pomocniczej; przy literówce podaje najbliższe nazwy.
- [`llms.txt`](https://tgforge.riadov.app/llms.txt) to indeks dokumentacji (llmstxt.org);
  [`llms-full.txt`](https://tgforge.riadov.app/llms-full.txt) to przewodnik, ten README i dokumentacja referencyjna
  każdej metody, skrótu, typu, błędu i udogodnienia w jednym pliku.
- [`examples/`](https://github.com/riadovsystems/tgforge/tree/main/examples) zawiera kompletne boty (komendy
  i klawiatury, dialogi ze stanem, `AsyncBot`, routery, albumy i pobieranie plików, webhooki, rozsyłki, tryb inline),
  każdy sterowany testem z `MockBot` i sprawdzany przez pyright w trybie strict w CI.
- Odpowiedź z błędem mówi, co zrobić (`ChatNotFound`: "The chat_id is wrong, or the bot is not in that chat; …"),
  a atrybut z literówką wskazuje właściwy (`bot.sendMessage` → "did you mean bot.send_message?").
