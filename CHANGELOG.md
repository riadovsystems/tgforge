# Changelog

Every release of tgforge, newest first. The version is `X.Y.Z`: `X.Y` is the Telegram Bot API version the code is
generated from, `Z` counts the tgforge releases for that Bot API version. The Bot API changes are written by the daily
update job; fixes, conveniences and deprecations by hand.

## Unreleased

- The translated site (Ukrainian, Russian, Polish) shows the generated tables (the `Bot(...)` options, the
  switches, the filters, the named errors, the shortcuts) with headers in its language; their descriptions follow,
  English until translated.

## 10.5.1 — 2026-12-17

- **Breaking:** the argument order of every Bot API method and shortcut is now the target, then the content (in the
  edits that also take `inline_message_id`, the content first, then `chat_id`, `message_id`), the rest keyword-only
  (`bot.send_message(chat_id, "Hi")`, `bot.edit_message_text("new", chat_id, message_id)`,
  `bot.answer_callback(callback_query, "Done")`), by parameter names instead of Telegram's required flags; positional
  calls written for 10.5.0 (`bot.send_message("Hi", chat_id=42)`) now bind to other parameters or fail. Calls by keyword
  and `bot.call(...)` are unaffected. The daily update check names a method whose positional order would change.
- **Changed default:** every built-in state storage (`MemoryStorage`, `SqliteStorage`, `RedisStorage`,
  `AsyncRedisStorage`) now expires a key 30 days after its last write (`tgforge.state.DEFAULT_STATE_TTL`); pass
  `ttl=None` to keep state forever, as before. Keys written by an earlier tgforge without an expiry (SQLite rows with
  `expires` NULL, Redis keys without a TTL) keep none until their next write; to clear such keys, delete them, or
  give them an expiry: SQLite `UPDATE tgforge_state SET expires = CAST(strftime('%s', 'now') AS REAL) + 2592000 WHERE
  expires IS NULL` (Unix seconds), Redis `EXPIRE <key> 2592000` for each key under your prefix (`tgforge:` by
  default) whose `TTL` is -1.
- **Changed default:** state records have a size limit: `max_record_size=` on every built-in storage (bytes, 1 MiB by
  default, `tgforge.state.DEFAULT_MAX_RECORD_SIZE`; `None` for no limit). A larger record raises the new
  `tgforge.state.StateTooLarge` (a `ValueError`) before anything is written, from `bot.state(...)` or, for `ctx.state` /
  `ctx.data`, in `on_error`; a storage of your own gets the 1 MiB limit unless it has a `max_record_size` attribute.
- `Bot(..., state_ttl=, max_state_size=)` and the same on `AsyncBot`: the state's expiry (30 days by default) and
  record size limit (1 MiB) for the whole bot, `None` to turn each off. A value given to a built-in storage (`ttl=`,
  `max_record_size=`) wins over the bot's; bots sharing a storage must give the same values for the options it was
  not given, else a `ValueError` when the second bot is created. The docs say how Redis keys are built
  (`tgforge:<bot id>:<chat id>:<user id>`), to cap Redis memory with the server's `maxmemory` and
  `maxmemory-policy noeviction`, and to cover the prefix in a Redis ACL key pattern (`~tgforge:*`).
- `bot.health(window=…)` on `Bot` and `AsyncBot`: the health of long polling (`tgforge.health.HealthStatus`:
  `running`, `last_poll_at`, `age`, `healthy`), for a health check or a watchdog.
- `run_polling(health_port=…)`: an optional HTTP health endpoint, `GET /health` answering 200 `ok <age>` or 503
  `stale <age>`; off by default, on `127.0.0.1` unless `health_host` is given (`health_window` sets the window).
- `run_webhook`'s server keeps at most 150 connections per client address (of 200 in all), drops a client that has
  not sent its request line and headers within 5 s, and logs a `WARNING` (at most one a minute) when all its
  connections are taken; an exposed port still belongs behind a reverse proxy.
- `AsyncBot` reads an `InputFile` from a path or a stream in a worker thread (`asyncio.to_thread`), so a large file or a
  slow `read()` no longer blocks the event loop; each file is still read once per request, `bytes` as they are.
- An `ok` answer whose result this release cannot decode (a Bot API addition newer than it) raises
  `tgforge.errors.UndecodableResult` instead of a raw `msgspec.ValidationError`: the call was done and is not repeated,
  `error.raw` holds the result as plain JSON; neither a `TelegramError` nor a `TransportError`.
- With `auto_answer_callbacks=True` a callback query answered by a middleware or a `func=` filter is no longer answered
  a second time after the handler (an extra request and a `WARNING`): it is tracked from the start of its dispatch.
- `split=True` no longer cuts a long word inside an emoji sequence (a ZWJ family, a flag, a skin tone, an emoji with
  U+FE0F, a subdivision flag) or between a letter and its combining accent: the cut moves back to the cluster's start.
- `process_update` and `run_webhook` skip an update Telegram sends again (its 200 lost) with a `DEBUG` record: they
  remember the `update_id` of the last 10 000 updates, so the handler does not run twice and an album part sent again
  does not start a second album. `MockBot` / `AsyncMockBot.feed_update` does the same: an update whose `update_id` was
  fed before is skipped, and the updates `feed_message` / `feed_callback_query` make have ids from 1 000 000 000 up.
- On Windows with Python 3.13 or older, Ctrl+C during `Bot.run_polling`'s pause after a failure (up to 30 s, or a
  `retry_after`) now stops polling within half a second instead of at the end of the pause.
- Two `run_polling` (or `run_polling` and `run_webhook`) started at the same time on one bot, from two threads or two
  tasks, no longer both run: the second gets the `RuntimeError`, also while the first is still starting its health
  server.
- A `run_polling` or `run_webhook` started on another thread just as the previous run on the bot ended can be
  stopped again: the ending run no longer clears the new run's stop, which made `stop_polling()` / `stop_webhook()`
  do nothing (`AsyncBot`, and `run_webhook` on both bots).
- `Bot.run_webhook` raises the error of a port that cannot be bound at once, as `AsyncBot.run_webhook` does, instead
  of first waiting for the handlers in flight, the albums held and the background work of earlier calls.
- A misspelt bot attribute (`bot.send_mesage`) shows one "did you mean" suggestion in a printed traceback on Python
  3.12+, not tgforge's and Python's both.
- `repost_story` now works with the Bot API server: it sends the story id as `story_id` too, the name the server
  reads (the docs name it `from_story_id`, which the server ignored, so every call failed with
  `InvalidStoryToRepostSpecified`).
- 945 more named errors (983 in all): every error text found in the Bot API server's sources (telegram-bot-api and
  tdlib at the commits pinned for Bot API 10.5) has its own class, named from the text or its MTProto code, whose
  message ends with a hand-written hint; any other text raises the class for its code. They cover sending and
  formatting, editing, forwarding and copying, polls, checklists, reactions, rich messages, media and files, chats,
  members and forum topics, payments and Stars, stickers, inline mode, keyboards and Mini Apps, business accounts,
  gifts and stories, games and Passport, the bot's settings and webhooks, and the request parameters the server could
  not read (missing, empty, of another type or not valid JSON), e.g. `MessageToForwardNotFound`, `TopicClosed`,
  `InvalidFileId`, `UserPrivacyRestricted`, `StickerSetNameIsAlreadyOccupied`, `BusinessConnectionNotFound`,
  `ObjectExpectedAsReplyMarkup`; each is a `BadRequest` but `GroupChatWasDeleted` and
  `NotEnoughRightsToChangeUserEmojiStatus` (`Forbidden`), `TerminatedByOtherSetWebhook` and
  `TerminatedBySetWebhookRequest` (`Conflict`) and `MethodNotFound` (`NotFound`). The 38 named errors of 10.5.0 keep
  their names and catch every text they caught, also inside "Can't parse entities: …". The table of named errors in
  the docs has one row per class, with all the descriptions it matches.
- `copy_message` of a message tdlib can't copy (a service message, an invoice, paid media, content the bot may not send
  to the chat, …) raises the new `MessageCantBeCopied`, with its hint, instead of a bare `BadRequest`; the same failure
  of `forward_message` ("The message can't be forwarded") raises `MessageCantBeForwarded`, as in 10.5.0, whose hint
  is corrected: a bot may copy protected content, and self-destructing media and content the bot may not send to the
  chat can't be forwarded either.
- An error the Bot API server reports inside a "Can't parse <X>: …" error raises a class nested under that one's, e.g.
  `TooManyEmojiSpecified` (a `CantParseEmojiList`), `StickerNotFound` (a `CantParseSticker`), also behind an inner
  "Can't parse <Y>: …" text (a bad table cell of a rich message block raises `RichBlockTableCellMustBeObject`, a
  `CantParseInputRichBlock`); a "Can't parse <X>: …" inside another one raises the outer class, the parameter the bot
  passed (`CantParseInlineQueryResult`, `CantParseShippingOption`). `CantParseEntities` and `MessageTextIsEmpty`
  take their texts inside any of them, and the errors of the HTML and Markdown parsers (`UnclosedStartTag`,
  `IsReservedAndMustBeEscapedWithPreceding`, …) are subclasses of `CantParseEntities`, so `except CantParseEntities`
  still catches them.
- The error hints were checked against the Bot API server's sources at the pinned commits: the causes, the methods
  named and the limits follow the code; a text the server checks first says it comes only from a modified Bot API
  server, one tdlib checks only for user accounts says no Bot API method is known to cause it, and the "must be
  encoded in UTF-8" hints of fields inside object parameters name JSON text written outside tgforge (a str made with
  json.dumps) as the other cause.
- The guide's errors section (`python -m tgforge agents`) says what now holds: every error text found in the Bot API
  server's sources has a named class whose message ends with what to do (any other text raises the class for its
  code); catch the class, never match the text.
- Every Bot API method and shortcut has a hand-written usage example in its docstring (`python -m tgforge doc <name>`,
  the docs site), run in the tests (the README and the guide say so); a method added by a later Bot API version gets
  one before it ships, not a generated placeholder. The examples name the administrator or business bot rights their
  calls need, and `edit_message_text` now says which address it uses and what it returns, `ban_chat_member` what its
  `until_date` does and which right the bot needs.
- The examples now follow the docs where the generated ones did not: they upload a new file where a file_id can't be
  reused (`set_my_profile_photo`, the business profile photo and stories), pass content to the rich messages (not an
  empty `InputRichMessage()`), forward and copy from one chat to another, act on a supergroup or a forum supergroup
  (not a private chat) to restrict, promote and tag members, change the chat photo, title, description and sticker
  set, leave a chat and manage forum topics, and do what the call is for: a reaction removed with a `user_id`, widget
  data edited, an ephemeral edit with a new caption or keyboard, a new name for `edit_forum_topic`, a thumbnail for
  `set_sticker_set_thumbnail` and a mask position for `set_sticker_mask_position`. They pass the values the docs
  allow: a subscription link for 30 days (not 1 second), a `request_users` button for `save_prepared_keyboard_button`
  (not a text button), sticker sets named `…_by_<bot_username>` (not `example`), base64 hashes for
  `set_passport_data_errors`, 3 months for 1000 Stars for `gift_premium_subscription` (not 1 and 1) and an
  `active_period` of 86400 seconds for `post_story` and `repost_story` (not 1).
- The README is a short front page (install, a complete bot in a dozen lines, what is in the library, the links);
  its reference sections are pages of the site at the same URLs, each saying where `TOKEN` and `CHAT_ID` come from. The
  docs now say that on Windows Ctrl+C during a long-poll request stops the bot when that request returns (up to the
  polling `timeout`, 10 s by default).
- `llms.txt` is a table of contents of small per-topic Markdown files at `/llms/<topic>.md` (a section of the guide, a
  page of the site, or a part of the reference by subject), each at most 48 KB, so a model reads only what it needs;
  `llms-full.txt` is all of them in one file.
- The site is also in Polish, at `/pl/` (the language menu in the header remembers your choice), with a new About page
  (the publisher and the privacy note) and a favicon and logo in the colours of the Ukrainian flag.
- The site has a privacy policy page (`/privacy/`, in every language, linked from the footer): what the server logs,
  why, for how long (30 days), who processes it and your rights under the GDPR.

## 10.5.0 — 2026-12-10

The first generated release: the whole Telegram Bot API 10.5 (2026-11-22), generated from the official docs. Alpha
(`Development Status :: 3 - Alpha`): names and behaviour may still change between releases.

- Every Bot API method and type, fully typed (pyright strict, `py.typed`), on a sync `Bot` and an async `AsyncBot`
  with the same names; parameters exactly as in the docs, in snake_case. Docstrings from the docs with an example for
  every method. `tgforge.BOT_API_VERSION` is `"10.5"`.
- File uploads (`InputFile`) and typed errors (`tgforge.errors`, e.g. `BotBlocked`) with hints.
- Shortcuts that take a received object, such as `bot.reply_to(message, ...)`.
- The dispatcher: handlers with filters as decorator arguments, routers, middleware, error handlers, long polling
  (`run_polling`) and webhooks (`run_webhook`).
- The update's context and per-user state (conversations) in memory, SQLite or Redis (`tgforge[redis]`).
- Conveniences: bot-wide defaults, flood retry, safe edits, auto-answered callbacks, long texts split, HTML and
  keyboard helpers (`tgforge.utils`), albums, deep links, downloads, background work, broadcasts, throttling.
- Testing: `MockBot` / `AsyncMockBot` (`tgforge.testing`) record calls and never reach the network.
- For AI agents: a guide shipped in the package (`python -m tgforge agents`), the offline reference
  (`python -m tgforge doc <name>`), `llms.txt` / `llms-full.txt` and tested examples.
- The docs site, https://tgforge.riadov.app, in English, Ukrainian and Russian.

## 0.0.1 — 2026-12-07

The placeholder release reserving the name on PyPI.
