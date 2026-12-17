<!-- source: index.md sha256:6c46be7cb02198c24400bd9b2a37164900ad7d72cf95abcf4df68758c1aba6e9 -->

# tgforge { #tgforge }

**Telegram Bot API dla Pythona — całe API, w pełni typowane, aktualizowane w dniu, w którym Telegram wydaje nową wersję.**

**Dokumentacja:** [tgforge.riadov.app](https://tgforge.riadov.app): przewodnik, osobna strona dla każdego tematu,
dokumentacja referencyjna wszystkich nazw i przykłady; przewodnik i strony tematów są dostępne także po ukraińsku,
rosyjsku i polsku (menu języków w nagłówku strony).

> ⚠️ Wczesna faza rozwoju (alfa): ręcznie pisana warstwa (nazwy i zachowanie dispatchera, udogodnień i pomocników) może
> się jeszcze zmieniać między wydaniami. Wersja nie oznacza dojrzałości: `X.Y` to wersja Telegram Bot API (`10.5.0` to
> Bot API 10.5, a nie dziesiąte wydanie), a `Z` liczy wydania tgforge dla niej. Co już działa:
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
  z oficjalnej dokumentacji z napisanym ręcznie i przetestowanym przykładem dla każdej metody,
  [przewodnik dla agentów piszących boty](https://tgforge.riadov.app/for-ai-agents/) dołączony do pakietu,
  [`llms.txt`](https://tgforge.riadov.app/llms.txt), offline'owa dokumentacja referencyjna `python -m tgforge doc <name>`,
  [`MockBot`](https://tgforge.riadov.app/testing/) do testów bez sieci oraz
  [`examples/`](https://github.com/riadovsystems/tgforge/tree/main/examples) testowane w CI.

## Instalacja { #install }

```bash
pip install tgforge
```

Python 3.11 lub nowszy. Jedyne zależności to `httpx` i `msgspec`; `pip install "tgforge[redis]"` dodaje `redis` dla
przechowywania stanu użytkowników w Redis.

## Kompletny bot { #a-complete-bot }

`bot.py`:

```python
import os

from tgforge import Bot
from tgforge.types import Message

TOKEN = os.environ["BOT_TOKEN"]  # the token @BotFather gave you
bot = Bot(TOKEN)


@bot.on_message(commands="start")
def start(message: Message) -> None:
    bot.reply_to(message, "Hi! I am a tgforge bot.")


bot.run_polling()
```

Uruchom go z tokenem swojego bota w `BOT_TOKEN` (`$env:BOT_TOKEN = "123456:ABC…"` w PowerShell), a potem wyślij
botowi `/start` w Telegramie; Ctrl+C go zatrzymuje:

```bash
BOT_TOKEN="123456:ABC…" python bot.py
```

## Co jest w środku { #whats-in-it }

- [Wywoływanie API](https://tgforge.riadov.app/calling-the-api/): każda metoda Bot API w `Bot` i `AsyncBot`, typowane wyniki
  i błędy, wysyłanie plików.
- [Obsługa aktualizacji](https://tgforge.riadov.app/handling-updates/): handlery z filtrami, routery, middleware, błędy, kontekst,
  stan per użytkownik, long polling i webhooki.
- [Udogodnienia](https://tgforge.riadov.app/conveniences/): wartości domyślne dla całego bota, ponawianie, funkcje pomocnicze do
  HTML i klawiatur, długie teksty, albumy, pobieranie plików, deep linki, rozsyłki, ograniczanie częstotliwości — każde
  można wyłączyć.
- [Testowanie](https://tgforge.riadov.app/testing/): `MockBot` i `AsyncMockBot`, bot testowany bez sieci.
- [Dla agentów AI](https://tgforge.riadov.app/for-ai-agents/), [struktura pakietu](https://tgforge.riadov.app/package-layout/)
  i [wersjonowanie](https://tgforge.riadov.app/versioning/).

## Linki { #links }

- [Strona dokumentacji](https://tgforge.riadov.app/): wszystkie strony powyżej, także po ukraińsku, rosyjsku i polsku.
- [Przewodnik dla agentów piszących boty](https://tgforge.riadov.app/guide/), wypisywany także przez `python -m tgforge agents`.
- [Dokumentacja referencyjna](https://tgforge.riadov.app/reference/bot-api-methods/) każdej metody, typu, błędu i funkcji
  pomocniczej, także offline: `python -m tgforge doc <name>`.
- [`llms.txt`](https://tgforge.riadov.app/llms.txt) — dokumentacja dla modeli językowych: spis treści małych plików, po jednym na temat.
- [Przykłady](https://tgforge.riadov.app/examples/): kompletne boty, każdy testowany w CI.
- [Lista zmian](https://github.com/riadovsystems/tgforge/blob/main/CHANGELOG.md).

## Licencja { #license }

[MIT](https://github.com/riadovsystems/tgforge/blob/main/LICENSE)
