## Where to look things up

- `python -m tgforge doc <name>`: the signature, every parameter, a hand-written example and the docs link of a
  method (`send_message`, also `sendMessage`), shortcut (`reply_to`), bot member (`run_polling`), decorator
  (`on_message`), type (`Message`), enum (`ChatType`), error (`ChatNotFound`) or helper (`html.bold`), offline, for
  the installed version.
- [`llms.txt`](https://tgforge.riadov.app/llms.txt): a table of contents of small per-topic files (a section of this
  guide, a page of the site, a part of the reference), each at most 48 KB;
  [`llms-full.txt`](https://tgforge.riadov.app/llms-full.txt) is all of them in one file.
- [`examples/`](https://github.com/riadovsystems/tgforge/tree/main/examples): complete bots (commands and keyboards,
  dialogs with state, `AsyncBot`, routers, albums and downloads, webhooks, broadcasts, inline mode), each tested with
  `MockBot`. They build `bot` at module level to stay short (their tests patch `tgforge.Bot`); in a project, put the
  handlers in `register(bot)` as above.
