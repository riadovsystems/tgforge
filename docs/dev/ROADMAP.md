# Roadmap

What tgforge is building and in which order. Decisions with reasons: [DECISIONS.md](DECISIONS.md).
Current work queue: [BACKLOG.md](BACKLOG.md).

## Requirements

1. The **whole** Telegram Bot API (not MTProto): every method, every type, no exceptions.
2. Same-day support for new Bot API versions.
3. Pleasant for humans: logical names, type hints, docstrings, one consistent style.
4. As convenient as possible for AI agents writing bots with it.
5. Simple like pyTelegramBotAPI: one `bot`, filters as decorator arguments, no extra imports.
6. `ctx` is an optional handler argument.
7. Conveniences that remove boilerplate (auto-answered callbacks, safe edits, …) — each can be switched off.

## Layout

```text
spec/
  bot_api.json        pinned Bot API spec (version + release date inside), produced by codegen/parser
  overrides.yaml      human edits: shortcuts, enums, constraints, examples, error names
  error_sources.json  the pinned Bot API server sources of the error catalogue (DEC-156)
  bot_api_errors.json the error catalogue extracted from them (DEC-157), named errors from it (DEC-185)
  error_hints_pending.txt  the catalogue entries still waiting for their hint; it only shrinks (DEC-186)
codegen/              fetch_docs.py records the docs page; fetch_errors.py downloads the pinned server
                      sources of the error catalogue into build/error_sources/ (DEC-156); parser.py (with
                      html_tree.py) → bot_api.json, its schema in spec.py; generator.py (with overrides.py,
                      type_expr.py) → src/tgforge/_generated/;
                      docs.py → generated blocks of the README and the guide; llms.py → llms.txt /
                      llms-full.txt (DEC-118, DEC-120); site.py → docs/site/ (DEC-139); rest.py docstrings →
                      Markdown for both; changelog.py: the spec diff, CHANGELOG.md sections, notes and the release
                      commit (DEC-144, DEC-145); update.py: the local part of the daily update (DEC-146)
src/tgforge/
  _generated/         types.py, methods.py (API methods + shortcuts), enums.py, errors.py, updates.py,
                      handlers.py (on_<kind> decorators for Bot / AsyncBot / Router and per-kind filter
                      tables, DEC-052, DEC-053, DEC-058)
  types.py enums.py updates.py errors.py
                      public re-exports of the generated modules (errors.py adds the transport and dispatch
                      errors, DEC-033)
  bot.py              Bot / AsyncBot: transport, retries, rate limits, uploads, call(), the conveniences on the
                      bot (deep_link, download, broadcast; DEC-090 … DEC-092)
  transport.py        TransportError, NetworkError, TimedOut, BadResponse (DEC-023)
  input_file.py       InputFile — uploads (DEC-025)
  dispatcher.py       handler registry, middleware, on_error and dispatch behind the on_<kind> decorators,
                      run_polling / stop_polling, workers, process_update, run_webhook / stop_webhook,
                      albums, throttle= / on_throttled, run_in_background (DEC-052, DEC-059, DEC-060,
                      DEC-062 … DEC-065, DEC-089, DEC-093, DEC-094)
  _core/              the runtime logic both bots share that does no I/O (DEC-162): the dispatcher's registry and
                      checks, context building, albums, the update-id window, polling offset and backoff; BotCore,
                      request building, defaults, answer decoding, the retry decisions, the rate limiter's
                      bookkeeping, broadcast, download and deep-link checks; the servers' head parsing and answers
  router.py           Router — optional reusable handler set: bot.include(router) (DEC-058)
  webhook.py          webhook building blocks: SECRET_TOKEN_HEADER, check_secret_token (DEC-048, DEC-064);
                      the stdlib server of run_webhook is internal: _async/webhook_server.py (DEC-065, DEC-183)
  context.py          Context — optional second positional argument, `context` (DEC-067, DEC-081)
  state/              bot.state(who); storages: memory / sqlite / redis (DEC-068 … DEC-072)
  filters.py          filter engine behind the decorator arguments (DEC-053)
  utils/              html, keyboards and pagination, broadcast report (DEC-095); initData later
  _checks.py _properties.py _split.py
                      internal: argument checks (DEC-124), generated properties' logic (DEC-110),
                      split=True (DEC-105)
  testing.py          MockBot / AsyncMockBot (DEC-115)
  AGENTS.md           guide for agents writing bots, printed by python -m tgforge agents (DEC-117)
  __main__.py         CLI: python -m tgforge doc <name> | agents
  py.typed            PEP 561 marker: the package ships its types
codegen/__main__.py   python -m codegen: regenerates every derived file (DEC-120)
llms.txt  llms-full.txt   generated table of contents and all documentation in one file (DEC-118, DEC-163)
llms/                 the per-topic files llms.txt lists, each at most 48 KB (DEC-163, DEC-177)
CHANGELOG.md          every release; `## Unreleased` gets the daily job's spec diff and hand-written lines (DEC-145)
mkdocs.yml            the docs site's configuration and nav, built with Zensical (DEC-137, DEC-139); mkdocs.uk.yml,
                      mkdocs.ru.yml: the Ukrainian and Russian sites, inheriting it (DEC-142)
docs/site/            the site's pages, every file written by python -m codegen (DEC-139); uk/, ru/ translated (DEC-142)
docs/i18n/            the translations of the hand-written pages, docs/i18n/<lang>/<page>, by hand (DEC-142)
docs/overrides/       the theme override of every language: the language switcher, the logo in the flag's colours (DEC-151)
tests/                pytest, no network; tests/typecheck/: pyright snippets of the public types (DEC-124)
examples/             runnable bots, each driven by tests/test_examples.py with MockBot (DEC-131)
scripts/              deploy_site.py: the maintainer's manual deploy of the site on his VPS (DEC-138); build_site.py:
                      the one strict build of every language (DEC-142); update_pr.py: the GitHub side of the
                      daily update (DEC-147); stdlib only
docs/dev/             ROADMAP, DECISIONS, BACKLOG, DEPLOY (the site's VPS setup, first deploy and rollback),
                      UPDATING (the maintainer's runbook of the update PR and the releases, DEC-143)
.github/workflows/    ci.yml (lint + codegen freshness, typecheck, tests, docs build), release.yml (PyPI, the
                      GitHub Release; DEC-149), update.yml (the daily update; DEC-148)
```

## API rules

1. **Names = Bot API in snake_case.** `sendMessage` → `bot.send_message`; parameters exactly as in the docs. Renamed
   only on clashes with Python (`from` → `from_user`). Conveniences live in a separate layer; base names never change.
2. **The target first, then the content, the rest keyword-only** (`*`; DEC-161, DEC-172, DEC-173). Positional are
   the address part (`chat_id`, `from_chat_id`, `user_id`, `message_id`, `*_query_id`, …) and then the content part
   named by the method (`bot.send_message(chat_id, text)`, `bot.send_photo(chat_id, photo)`,
   `bot.ban_chat_member(chat_id, user_id)`), decided by parameter names, never by Telegram's `required` flags;
   `inline_message_id` is keyword-only and, where it is the alternative, `chat_id` / `message_id` follow the content
   (`bot.edit_message_text("new", chat_id, message_id)`); exceptions are listed under `positional:` of
   `overrides.yaml`. `Literal[...]` for enums, `Annotated[..., MaxLen(n)]` for constraints, `X | None = None` for
   optional parameters (an optional positional one before a required one is `X | None` without a default).
3. **Docstrings** from the official docs + `overrides.yaml`: description, parameters, link to the docs section, example.
4. **Types:** `msgspec.Struct(frozen=True, kw_only=True)`; discriminated unions (`status`, `type`) are generated.
5. **Sync first:** `Bot` is the sync client, `AsyncBot` the async one with the same names (DEC-031).
6. **One `bot`.** `@bot.on_message(...)`, `@bot.on_callback_query(...)` — one decorator per update type, named after
   the `Update` field and generated from it (DEC-041). `Bot` takes plain `def` handlers, `AsyncBot` `async def` ones.
   `Router` is optional, for modules reused across bots; same decorators.
7. **Filters are decorator arguments:** `commands=`, `text=`, `regexp=`, `data=`, `prefix=`, `chat_type=`, `content=`, `admin_only=`,
   `func=lambda ...` (DEC-042, DEC-050, DEC-055 … DEC-057), `state=` (DEC-069), `throttle=` (DEC-093). Arguments
   combine with AND, a list value means OR; the first matching handler wins. No filter objects (`F`, `Command`).
8. **Handler signature is `(update_obj)` or `(update_obj, ctx)`**: `ctx` is passed only if declared. No dependency
   injection by parameter names. Middleware and `on_error` take the same optional extra `ctx` (DEC-067).
9. **State:** `bot.state(msg | cb | user_id=…, chat_id=…)` works anywhere (admin tools, schedulers);
   `ctx.state` / `ctx.data` are shortcuts for the author of the current update; `bot.data` is bot-wide shared data.
   No implicit "current update" via contextvars. State belongs to a user in a chat, per bot (DEC-068, DEC-082);
   `ctx.state` / `ctx.data` are a session saved after the handler returns (DEC-070).
10. **Escape hatch:** `bot.call("anyNewMethod", **params)` (awaited on `AsyncBot`) — raw call by the docs name.
11. **Shortcuts are bot methods that take the object:** `bot.reply_to(message, "text")`,
    `bot.answer_callback(callback_query, "Done")`, `bot.forward(message, chat_id)` — never `msg.reply()`; decoded types
    stay plain data. The object (positional-only) replaces the part of the address it fills; the method's other
    positional parameters follow it, the rest keyword-only (DEC-161, DEC-172). A shortcut name never equals a Bot API
    method name (DEC-034).

## Conveniences

Decisions: DEC-084 … DEC-096. Examples and docs name parameters in full (`message`, `callback_query`, `context`;
DEC-081).

- **Core:** auto-answer callback queries after a matched handler (`auto_answer_callbacks=True`); safe edits (the
  `bot.edit_*` shortcuts ignore `message is not modified`, `safe_edits=True`; `fallback="send"` on `edit_text` when
  passed); splitting text > 4096 / caption > 1024 per call with `split=True` (returns `list[Message]`) without breaking
  HTML; retry on `retry_after` (on) and an opt-in rate-limit queue (`rate_limit=True`: 1/s per chat, 20/min per group,
  30/s global); `@bot.on_error`; defaults (`parse_mode`, `link_preview`, `protect_content`, `disable_notification`)
  set once in `Bot(...)`.
- **Everyday:** keyboard helpers (`columns=`) and pagination; albums collected on `on_message` (`collect_albums=True`,
  `context.album`); `message.start_payload` / `bot.deep_link()`; `bot.broadcast()` with a report (a send function or
  `copy=message`); `bot.download()` (bytes or `save_to=`, never a URL with the token, DEC-032); `html.bold()` with
  escaping; `throttle=` with `@bot.on_throttled`; `bot.run_in_background()`.
- **Dropped (DEC-096):** `@bot.on_blocked`, typed callback data classes (callback data stays a string; `button()`
  checks the 64-byte limit), a separate `@bot.on_album`, a `@throttle(n)` decorator.
- **Later:** `await ctx.ask("…")` (dialog as code; the step is persisted in the state storage so it survives restarts —
  design the state layer for it from the start); Mini App `initData` and Login Widget validation; i18n; a user
  database module `tgforge.users` (users who interacted, CSV export, filters by start payload, random sample, stats;
  opt-in, after the pilot bot, DEC-096). (`bot.run_webhook(url=…)` moved to stage 5, DEC-048.)

## For AI agents

- `py.typed`, complete typing; pyright strict in CI over `src/` and `examples/` (DEC-116).
- `llms.txt` and `llms-full.txt` generated from the spec, the README and the guide (repository + docs site, DEC-118).
- A guide for agents writing bots, shipped in the package: how to write a bot with tgforge, accepted patterns, what
  not to do (`python -m tgforge agents`, DEC-117).
- `python -m tgforge doc send_message` — offline reference matching the installed version.
- A usage example in the docstring of every method and shortcut, generated, hand-written for common ones (DEC-119).
- Exceptions that say what to do (`ChatNotFound`: "the bot is not in the chat or the id is wrong; …").
- `tgforge.testing.MockBot` — records calls, feeds updates; tests without network (DEC-115).
- `examples/` run in CI against `MockBot`.
- One command, `python -m codegen`, regenerates every derived file; CI fails on any diff; lists in the docs are
  generated (DEC-120).

## Updates and releases

A scheduled GitHub Action (`update.yml`) runs `python -m codegen.update` daily: when `bot_api.json` changes it records
the page and the spec, and when tdlib/telegram-bot-api has a newer commit than the pin it moves the pin and
re-extracts the error catalogue (DEC-186); then it regenerates every derived file, adds the spec diff ("added method X, field Y on Message",
DEC-144) under `## Unreleased` of `CHANGELOG.md`, runs the checks and opens or updates one PR on the branch
`auto/bot-api-update` (`scripts/update_pr.py`) with the same block in its body; a PR whose checks fail is opened as a
draft. A parser failure opens one issue instead, closed by the next good run. `CHANGELOG.md` is the one source of the
PR body, the file and the GitHub Release notes. The maintainer reviews (with Claude, by the runbook
`docs/dev/UPDATING.md`) and merges; `python -m codegen.changelog release X.Y.Z` makes the release commit, and a `v*`
tag publishes to PyPI via Trusted Publishing and creates the GitHub Release (DEC-002 for version numbers, DEC-143).
The docs site is then deployed by hand by the maintainer (DEC-138).

## Stages

0. **Scaffold** — package, CI, release workflow, placeholder `0.0.1` on PyPI. *(done)*
1. **Docs parser** `core.telegram.org/bots/api` → `spec/bot_api.json`; deterministic output; cross-checked in tests
   against a public machine-readable spec.
2. **Generator** — types, enums, unions, methods (async + sync), errors, update types, docstrings; idempotent;
   completeness test.
3. **Transport** — httpx, typed exceptions, `retry_after`, `migrate_to_chat_id`, `InputFile` (path/bytes/stream),
   multipart, `attach://` for media groups, `call()`, `base_url` for a local Bot API server.
4. **`overrides.yaml` → shortcuts on the bot** (`bot.reply_to(message, …)`, `bot.edit_text(message, …)`,
   `bot.delete(message)`, `bot.answer_callback(callback_query, …)`, …), generated for `Bot` and `AsyncBot` (DEC-034).
5. **Dispatcher** — `on_<kind>` for every update type (DEC-041), keyword filters (DEC-042), `Router` + `include`,
   middleware (DEC-043), `on_error` + `UndecodableUpdate` (DEC-044), retry of requests that were never sent (DEC-045),
   `run_polling` / `stop_polling` (DEC-046), `workers=2` and graceful shutdown (DEC-047), `process_update` +
   `secret_token` and a stdlib `run_webhook` (DEC-048); the `answer_widget` shortcut.
6. **State and context** — `bot.state(...)`, `ctx` by signature, `bot.data`, memory/sqlite/redis storages
   (DEC-067 … DEC-072).
7. **Conveniences** — state fixes (bot id in the key; the lazy `AsyncBot` lock withdrawn; DEC-082, DEC-097), then
   the core and everyday lists above (DEC-084 … DEC-096).
8. **Agent experience** — `MockBot`, pyright strict, docstring examples, CLI `doc`, `examples/` in CI, the guide for
   agents, `llms.txt`, one regeneration command (DEC-115 … DEC-121).
9. **Docs site** — every page generated by `python -m codegen` (the README, the guide, the reference from the
   docstrings, `examples/`, `llms.txt`), built with Zensical, deployed by hand by the maintainer to
   https://tgforge.riadov.app with `scripts/deploy_site.py` (DEC-137 … DEC-139); the README pages and the guide also
   in Ukrainian and Russian, translated by hand in `docs/i18n/` and kept current by fingerprint tests, one build
   command for every language, a Ukrainian flag by the logo (DEC-142; the logo itself in the flag's colours since
   DEC-151).
10. **Auto-update** — the daily job (`update.yml`: `codegen.update` → `scripts/update_pr.py`) opens one PR per docs
    change, a draft when a check fails, an issue when the parser fails; `CHANGELOG.md` the one source of notes; the
    release workflow adds `twine check` and a GitHub Release; the runbook `docs/dev/UPDATING.md`; the first generated
    release `10.5.0` prepared, its tag and upload the maintainer's (DEC-143 … DEC-150).
11. **Pilot** — a real bot migrated (`east_nato_alert_bot`, on `10.5.1`: a complete error catalogue with a
    hand-written hint per error, a hand-written example per method, a health status and endpoint); lessons →
    DECISIONS and API fixes.
