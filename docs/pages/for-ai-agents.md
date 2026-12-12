# For AI agents

An agent writing a bot (or a person new to tgforge) has everything offline, for the installed version:

- `python -m tgforge agents -o AGENTS.md` writes the guide for agents writing bots into a bot project
  ([the guide](https://tgforge.riadov.app/guide/), `src/tgforge/AGENTS.md` in the package): the mental
  model, a complete bot, the accepted patterns and what not to do. `python -m tgforge agents` prints it.
- `python -m tgforge doc <name>` prints the signature, every parameter, an example and the Bot API docs link of a
  method (`send_message`, also `sendMessage`), shortcut, bot member, decorator, type, enum, error or helper; a typo
  gets the closest names.
- [`llms.txt`](https://tgforge.riadov.app/llms.txt) is the index of the docs (llmstxt.org);
  [`llms-full.txt`](https://tgforge.riadov.app/llms-full.txt) is the guide, the
  README, these topic pages and the reference of every method, shortcut, type, error and convenience in one file.
- [`examples/`](https://github.com/riadovsystems/tgforge/tree/main/examples) holds complete bots (commands and
  keyboards, dialogs with state, `AsyncBot`, routers, albums and downloads, webhooks, broadcasts, inline mode), each
  driven by a test with `MockBot` and type-checked by pyright strict in CI.
- An error answer says what to do (`ChatNotFound`: "The chat_id is wrong, or the bot is not in that chat; …"), and a
  misspelt member names the right one (`bot.sendMessage` → "did you mean bot.send_message?").
