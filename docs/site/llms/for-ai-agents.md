# For AI agents

An agent writing a bot (or a person new to tgforge) has everything offline, for the installed version:

- `python -m tgforge agents -o AGENTS.md` writes the guide for agents writing bots into a bot project
  ([the guide](https://tgforge.riadov.app/guide/), `src/tgforge/AGENTS.md` in the package): the mental
  model, a complete bot, the accepted patterns and what not to do. `python -m tgforge agents` prints it.
- `python -m tgforge doc <name>` prints the signature, every parameter, a hand-written example and the Bot API docs
  link of a method (`send_message`, also `sendMessage`), shortcut, bot member, decorator, type, enum, error or helper;
  a typo gets the closest names.
- [`llms.txt`](https://tgforge.riadov.app/llms.txt) (llmstxt.org) is a table of contents of small Markdown files, one
  per topic, each at most 48 KB: a section of the guide, a page of this site, or a part of the reference (the methods
  of a section of the Bot API docs, the types they take or return, the errors, …), so a model reads only what it
  needs; [`llms-full.txt`](https://tgforge.riadov.app/llms-full.txt) is all of them in one file.
- [`examples/`](https://github.com/riadovsystems/tgforge/tree/main/examples) holds complete bots (commands and
  keyboards, dialogs with state, `AsyncBot`, routers, albums and downloads, webhooks, broadcasts, inline mode), each
  driven by a test with `MockBot` and type-checked by pyright strict in CI.
- An error answer says what to do (`ChatNotFound`: "The chat_id is wrong, or the bot is not in that chat; …"), and a
  misspelt member names the right one (`bot.sendMessage` → "did you mean bot.send_message?").
