<!-- source: index.md sha256:630f0d6a99118ae35ecf22bb662ebe1ee9459f5a0f005dbb80ec869820202d35 -->

# tgforge { #tgforge }

**Telegram Bot API dla Pythona — całe API, w pełni typowane, aktualizowane w dniu, w którym Telegram wydaje nową wersję.**

**Dokumentacja:** [tgforge.riadov.app](https://tgforge.riadov.app): przewodnik, osobna strona dla każdego tematu,
dokumentacja referencyjna wszystkich nazw i przykłady; przewodnik i strony tematów są dostępne także po ukraińsku,
rosyjsku i polsku (menu języków w nagłówku strony).

> ⚠️ Wczesna faza rozwoju (alfa): nazwy i zachowanie mogą się jeszcze zmieniać między wydaniami. Co już działa:
> wszystkie metody i typy Bot API, wygenerowane z dokumentacji, w synchronicznym `Bot` i asynchronicznym `AsyncBot`;
> wysyłanie plików; typowane błędy; metody-skróty takie jak `bot.reply_to(message, …)`; dispatcher (handlery
> z filtrami, routery, middleware, obsługa błędów, long polling i webhooki); kontekst aktualizacji i stan per
> użytkownik w pamięci, SQLite lub Redis; udogodnienia (wartości domyślne dla całego bota, ponawianie po ograniczeniu
> flood, bezpieczna edycja, automatyczne odpowiedzi na callbacki, dzielenie długich tekstów, funkcje pomocnicze do HTML
> i klawiatur, albumy, deep linki, pobieranie plików, praca w tle, rozsyłki, ograniczanie częstotliwości); `MockBot`
> do testów; pomoc dla agentów AI (przewodnik dołączony do pakietu, `llms.txt`, offline'owa dokumentacja referencyjna
> `doc`, testowane przykłady); strona dokumentacji i codzienna automatyczna aktualizacja (nowa wersja Bot API staje
> się pull requestem w dniu wydania).
> Plan rozwoju: [docs/dev/ROADMAP.md](https://github.com/riadovsystems/tgforge/blob/main/docs/dev/ROADMAP.md).

## Dlaczego tgforge { #why }

- **Całe Bot API.** Każda metoda i każdy typ są generowane z oficjalnej dokumentacji, więc niczego nie brakuje
  i nic nie zostaje w tyle.
- **Aktualizacje tego samego dnia.** Codzienne zadanie wykrywa nowe wydanie Bot API, generuje kod od nowa i otwiera
  pull request.
- **Nazwy, które już znasz.** `sendMessage` → `bot.send_message`, parametry dokładnie jak w
  [oficjalnej dokumentacji](https://core.telegram.org/bots/api). Udogodnienia działają na wierzchu i nigdy nie zmieniają
  nazw bazowego API.
- **Prosto.** Jeden obiekt `bot`, synchroniczny lub asynchroniczny z tymi samymi nazwami, filtry jako argumenty
  dekoratorów, bez magii.
- **Dla ludzi i agentów AI.** Pełne adnotacje typów sprawdzane przez pyright w trybie strict, `py.typed`, docstringi
  z oficjalnej dokumentacji z przykładem dla każdej metody,
  [przewodnik dla agentów piszących boty](https://tgforge.riadov.app/for-ai-agents/) dołączony do pakietu,
  [`llms.txt`](https://tgforge.riadov.app/llms.txt), offline'owa dokumentacja referencyjna `python -m tgforge doc <name>`,
  [`MockBot`](https://tgforge.riadov.app/testing/) do testów bez sieci oraz
  [`examples/`](https://github.com/riadovsystems/tgforge/tree/main/examples) testowane w CI.

## Licencja { #license }

[MIT](https://github.com/riadovsystems/tgforge/blob/main/LICENSE)
