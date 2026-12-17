# Backlog

Next work, top first. One item = one focused change with tests. Stages: [ROADMAP.md](ROADMAP.md).

- [x] Stage 0 — scaffold: package, CI, release workflow, placeholder `0.0.1`.
- [x] Stage 1 — docs parser → `spec/bot_api.json`.
  - [x] Recorded docs fixture: `codegen/fetch_docs.py` (CLI, the only code that touches the network) saves
    `core.telegram.org/bots/api` to `tests/fixtures/bot_api.html`; commit the recorded page. Verified by a test that
    loads the fixture offline and finds the "Recent changes" and "Available methods" sections.
  - [x] Spec schema: `codegen/spec.py` with `msgspec` structs (spec version + release date, types with fields, methods
    with parameters and return type, union members) and a DEC entry describing the `bot_api.json` format. Verified by
    encode → decode round-trip tests.
  - [x] Type-expression parser: docs strings like `Integer or String`, `Array of Array of PhotoSize`,
    `InputFile or String` → structured type refs. Verified by table-driven unit tests (no HTML involved).
  - [x] Parse header and types from the fixture: Bot API version, release date, every type with description and fields
    (name, type, optional flag, description), abstract types listed as unions of their subtypes. Verified by tests on
    the fixture (e.g. `Update`, `Message`, `ChatMember` union) and on small inline HTML snippets for edge cases.
  - [x] Parse methods from the fixture: parameters (name, type, required, description), return type extracted from the
    description, methods without parameters. Verified by tests on the fixture (e.g. `getMe`, `sendMessage`,
    `sendMediaGroup`) and inline snippets.
  - [x] Writer and CLI: `python -m codegen.parser --html <file> --out spec/bot_api.json`, deterministic output (stable
    order and formatting, trailing newline); commit `spec/bot_api.json` generated from the fixture. Verified by a test
    that parses the fixture twice to identical bytes equal to the committed spec.
  - [x] Cross-check: recorded fixture of a public machine-readable Bot API spec for the same version
    (`tests/fixtures/`, test-only, per DEC-001); compare method and type sets, fields/parameters, required flags and
    types. Verified by the cross-check test passing, with any intentional differences listed explicitly in the test.
- [x] Stage 2 — generator.
  - [x] Spec: discriminators and enum values. Parser extension adding new fields with defaults (DEC-006):
    for every union member, the tag field and its value (`type`/`status`/`source` described as `always “x”` or
    `must be x`); for string fields and parameters, the closed list of values stated in the description
    (`can be either “private”, “group”, …`, `one of …`). Phrasings are a closed list as in DEC-010; an unknown form
    on a union member raises. DEC entry; regenerate `spec/bot_api.json`; cross-check stays green. Verified by tests
    on the fixture (`ChatMember` → `status`, `BotCommandScope` → `type`, `Chat.type` values) and inline snippets.
  - [x] Generator skeleton: `msgspec` becomes a runtime dependency (DEC-003); `codegen/generator.py` with CLI
    `python -m codegen.generator --spec spec/bot_api.json --out src/tgforge/_generated`, writing files as bytes (LF,
    DEC-011) in a ruff-format-clean style; naming helpers (lowerCamel → snake_case, Python keyword clashes
    `from` → `from_user` with the wire name kept), type-ref → annotation mapping (`Integer` → `int`, `True` →
    `Literal[True]`, `one_of` → `X | Y`, `InputFile` → the upload class), docs anchor URLs. DEC entry for the
    generated layout and rename rules. Verified by table-driven unit tests for naming and annotation mapping.
  - [x] `enums.py`: a `Literal[...]` alias per enum field/parameter from the spec values, deterministic alias names
    (DEC entry for naming and for sharing one alias between fields with the same values). Verified by tests that
    every enum-valued field in the spec has an alias and aliases import cleanly.
  - [x] `types.py`: every type as `msgspec.Struct(frozen=True, kw_only=True)`, optional fields `X | None = None`,
    wire renames, enum fields typed with `enums.py` aliases, docstrings (description, fields, docs link). Unions
    with a discriminator become tagged unions (`tag_field`/`tag`); unions without one (`MaybeInaccessibleMessage`,
    `InputMessageContent`, prose alternatives of `RichText`) get an explicit, listed strategy (DEC entry; e.g. a
    decode hook on `date == 0` for `InaccessibleMessage`), and any other untagged union fails generation. Minimal
    hand-written `InputFile` placeholder for annotations (full upload support in stage 3). Verified by decoding
    recorded JSON samples (`tests/fixtures/updates/`: message with `from`, callback query, chat member update,
    inaccessible message) and encode → decode round-trips.
  - [x] `methods.py` (async): a generated mixin with one `async def` per method — snake_case name, required
    parameters first, the rest keyword-only, enum parameters as aliases, `X | None = None`, return annotation from
    the spec, docstring with description, parameters and docs link. Each method builds the wire-named params (drops
    `None`) and awaits an abstract `_call(method, params, return_type)` that stage 3 implements. Verified with a
    recording subclass: `send_message`, `get_me`, `send_media_group`, `edit_message_text` (`Message | Literal[True]`).
  - [x] Sync methods: a second mixin generated from the same code path with plain `def` and a sync `_call`, for
    `SyncBot` (DEC-003). Verified by tests that both mixins expose the same names and signatures (except `async`)
    and by a recording subclass.
  - [x] `updates.py`: update kinds from the `Update` fields — a `Literal` of kind names, kind → payload type
    mapping, and a function returning `(kind, payload)` for an `Update` (input for the stage 5 dispatcher).
    Verified by tests over every `Update` field and the recorded update samples.
  - [x] `errors.py` and `spec/overrides.yaml`: overrides schema in `codegen/overrides.py` (`msgspec`,
    `forbid_unknown_fields`) with an `errors` section (class name, `error_code`, description pattern, hint text);
    generated hierarchy `TelegramError` → `BadRequest` / `Forbidden` / `NotFound` / `Conflict` / `TooManyRequests`
    / `ServerError` and named errors (`ChatNotFound`, `MessageNotModified`, `BotBlocked`, …) whose message says what
    to do; a generated `error_for(code, description)` lookup. DEC entry. Verified by tests on the lookup table and on
    overrides validation errors.
  - [x] Completeness and reproducibility: generate everything into the committed `_generated/` package
    (`__init__.py` re-exports, `BOT_API_VERSION` of the spec); tests that every spec type and method exists in the
    generated code, that regenerating into a temp dir yields identical bytes, and that `ruff check` / `ruff format
    --check` pass on it; a CI step that fails on a stale `_generated/`. Verified by the tests and a clean
    `git status` after regeneration.
- [x] Stage 3 — transport.
  - [x] `Bot` core (async): `httpx` becomes a runtime dependency (DEC-003); `src/tgforge/bot.py` with
    `Bot(token, *, base_url=…)` subclassing `Methods` and implementing `_call(method, params, return_type)`
    (DEC-017): params encoded as a JSON body with `msgspec` (structs with `omit_defaults`, tag class variables,
    lists and tuples), POST to `<base_url>/bot<token>/<method>` (`base_url` for a local Bot API server), the
    `{ok, result, …}` envelope decoded and `result` decoded into `return_type` with `dec_hook=types.dec_hook`
    (DEC-016) by a decoder cached per return type. HTTP client injectable (an `httpx.AsyncClient` or transport) for
    tests and proxies; the read timeout grows by `getUpdates`' `timeout` so long polling is not cut off; lifecycle
    as an async context manager plus a close method that does not shadow the Bot API `close` / `log_out` (a test
    checks no hand-written `Bot` attribute shadows a `Methods` name); the token never appears in `repr`. Offline fake
    HTTP layer for all transport tests: `httpx.MockTransport` with recorded JSON answers in
    `tests/fixtures/responses/`. DEC entry (constructor, client injection, close name, decoder cache). Verified by
    tests: `get_me`, `send_message` with `reply_markup` (URL, body bytes), `edit_message_text` decoding both
    `Message` and `True`, a `MaybeInaccessibleMessage` result through `dec_hook`, `base_url`, timeout for
    `get_updates`.
  - [x] Error answers and transport failures: `ok: false` → `raise error_for(error_code, description, parameters)`
    (DEC-020) with `parameters` decoded as `ResponseParameters`, so `TooManyRequests.retry_after` and
    `ChatMigrated.migrate_to_chat_id` are set; answers that are not a Bot API envelope (HTML from a proxy, empty
    body, 502 without JSON) and network failures / timeouts raise a hand-written class outside the generated
    `TelegramError` hierarchy (e.g. `TransportError(Exception)` chaining the `httpx` error), because DEC-020 ties
    `TelegramError` to Bot API error answers by HTTP code; putting them under `TelegramError` would need a DEC that
    replaces DEC-020. DEC entry for the transport exception classes. The token is redacted from every exception
    message and chained error. No automatic
    retry: retry on `retry_after` and the rate-limit queue are stage 7 conveniences (ROADMAP). Verified by tests with
    recorded error answers: 400 chat not found → `ChatNotFound`, 403 blocked → `BotBlocked`, 429 with `retry_after`,
    400 with `migrate_to_chat_id`, 401, 5xx, non-JSON body, `httpx` timeout; no exception text contains the token.
  - [x] `SyncBot`: subclasses `SyncMethods` (DEC-018) over `httpx.Client` with the same constructor, lifecycle (sync
    context manager) and errors; request building and answer parsing are shared with `Bot` (only the I/O call
    differs, no duplicated encoding or decoding code). Verified by running the `Bot` core and error tests against
    both classes (parametrized) with the same fake HTTP layer.
  - [x] `InputFile` and multipart for top-level file parameters: `tgforge.input_file.InputFile` (same import path,
    DEC-016) built from a path, bytes or a binary file-like object, with optional `filename` (default: the path name
    or a generic name) and content type; streams are read when the request is sent. `_call` of both bots switches to
    `multipart/form-data` when a parameter value is an `InputFile` (20 parameters at 10.5: `send_photo.photo`,
    `send_document.thumbnail`, `set_webhook.certificate`, …): files as parts, scalars as strings, structs and lists
    as JSON strings; JSON body otherwise. DEC entry (constructor shape, filename/content-type rules, when streams are
    read and closed). Verified by unit tests of `InputFile` and by parsing the multipart body seen by the fake HTTP
    layer for `send_photo` (path, bytes, stream) and `send_document` with a `thumbnail`, for `Bot` and `SyncBot`.
  - [x] Generator: `InputFile | str` for fields that take `attach://`. The String fields whose description offers
    `attach://<file_attach_name>` (25 at 10.5: `InputMedia*.media` / `thumbnail` / `cover`, `InputPaidMedia*`,
    `InputSticker.sticker`, `InputProfilePhoto*`, `InputStoryContent*`) are annotated `InputFile | str` in
    `types.py`, so a local file can be put straight into a media group. The phrasing is a closed list checked as in
    DEC-013 (an unknown wording near `attach://` fails generation), and such a field on a received type (DEC-016)
    fails generation. DEC entry (generator rule vs spec flag vs `overrides.yaml`); regenerate `_generated/`.
    Verified by generator unit tests, the list of affected fields at 10.5 and the completeness/reproducibility test.
  - [x] `attach://` uploads: an `InputFile` nested anywhere in the params (inside `InputMedia*` of
    `send_media_group` / `edit_message_media`, `InputPaidMedia`, `InputSticker` of `create_new_sticker_set` /
    `add_sticker_to_set`, `InputProfilePhoto`, `InputStoryContent`) is encoded as `"attach://<name>"` with the file
    sent as its own part (e.g. an `enc_hook` collecting files while the params are JSON-encoded); names are unique per
    request and do not clash with parameter names; the same `InputFile` object used twice is sent once. Verified by
    multipart tests: `send_media_group` with two local photos and one `file_id`, `edit_message_media` with a local
    video and thumbnail, `create_new_sticker_set` with local stickers, for `Bot` and `SyncBot`.
  - [x] Escape hatch `call()`: `await bot.call("anyNewMethod", **params)` / `sync_bot.call(...)` (ROADMAP "API rules"
    10) — the method name as in the docs, params by wire name, `None` dropped like `_drop_none`, the same encoding,
    uploads (top-level and `attach://`) and errors as generated methods; the result is returned as plain decoded JSON
    (no target type). `call` must not clash with a Bot API method name (test). Verified by tests: a method not in the
    spec, a known method compared with its generated twin (same request bytes), an upload, an error answer.
  - [x] `getUpdates` survives an undecodable update: an unknown union tag fails decoding of one update (DEC-016), and
    a batch must not fail as a whole, or long polling could never advance its offset past it. The transport decodes
    `list[Update]` results per update; one that fails becomes `Update(update_id=…)` without a kind (handled like an
    unknown kind, DEC-019), is logged with the decoding error (no token), and its raw payload is not lost: the raw
    dict and the decode error are passed to a private no-op hook on the bot (e.g. `_on_undecodable_update(raw, exc)`)
    that the stage 5 dispatcher overrides to report it. If `update_id` itself cannot be read, the entry is skipped
    and logged; the offset still advances past it when the other `update_id`s of the batch allow. New DEC entry that
    replaces the strictness part of DEC-016 (an unknown tag no longer fails a whole `getUpdates` batch). Verified by
    a recorded `getUpdates` answer of three updates where the middle one has an unknown `ChatMember.status`: three
    updates returned, the middle one kind-less, the others intact, a log record emitted, the hook called once with
    the raw dict and the error; an entry without a readable `update_id` is skipped and logged; same for `SyncBot`.
  - [x] Sync-first naming (maintainer decision, 2026-12-07): `Bot` is the sync client, `AsyncBot` the async one;
    every Bot API method has the same name and signature on both (only `await` differs), and so do the hand-written
    members (`call()`, the context manager, the client-closing method: one shared name, e.g. `close_client()` on
    both, awaited on `AsyncBot`). Rename the generated mixins to match in the generator (no hand edits), move the
    code and tests, and add a DEC that replaces the naming parts of DEC-003, DEC-022 and DEC-024 (old entries only
    gain a pointer line). Verified by the existing two-flavour tests running against `Bot` (sync) and `AsyncBot`,
    and a test that both classes expose identical public names and signatures apart from `async`.
  - [x] Token never leaks (maintainer request): `httpx` logs every request URL (with `/bot<token>/`) at INFO level,
    and `httpx` exceptions keep `request.url`; file downloads use `https://api.telegram.org/file/bot<token>/<path>`.
    Redact the token in the `httpx` log records the bots cause (a logging filter or the client's own event hooks,
    without touching the user's global logging config), scrub `request.url` from chained exceptions or drop the
    request object, and record a DEC rule for later stages: the library never returns or logs a URL containing the
    token (stage 7 `bot.download()` streams bytes and exposes no file URL). Verified by tests that capture
    `logging` at DEBUG for `httpx`/`httpcore` during calls, errors and timeouts and find no token anywhere, for both
    bots.
  - [x] Package surface, rule (b) chosen by the maintainer (2026-12-07): top-level `tgforge` exports only `Bot`,
    `AsyncBot`, `InputFile` and the version names; public submodules `tgforge.types`, `tgforge.errors` (generated
    errors plus the transport errors), `tgforge.enums`, `tgforge.updates` re-export from `_generated` / hand-written
    modules so IDEs show where a name lives. `BOT_API_VERSION` stays `None` until the first generated release
    (DEC-002); module docstring and the README early-development note updated to what works now. DEC entry for the
    rule (replaces the deferral in DEC-021). Verified by tests that every submodule's `__all__` is importable and each
    name is the same object as in its defining module, that the top level exports exactly the agreed names, and an
    offline end-to-end test: `with Bot(...)` and `async with AsyncBot(...)` sending a message with an inline
    keyboard and a photo upload over the fake HTTP layer.
- [x] Stage 4 — shortcuts on the bot, from `overrides.yaml` (DEC-034: `bot.reply_to(message, "text")`, not
  `msg.reply("text")`; the same names on `Bot` and `AsyncBot`).
  - [x] Overrides `shortcuts` section and the naming rule (no generated output yet). Schema in `codegen/overrides.py`: a
    list of `{name, method, target, fill, doc}` — `method` the docs name (`sendMessage`), `target` a spec type or a list
    of them (`[Message, InaccessibleMessage]`), `fill` maps a wire parameter of the method to a source from a closed
    grammar: a dotted field path of the target (`chat.id`, `direct_messages_topic.topic_id`; `None` when an optional
    field on the way is `None`), a path guarded by a boolean field (`{path: message_thread_id, if: is_topic_message}`),
    or a struct built from paths (`{struct: ReplyParameters, fields: {message_id: message_id}}`); `doc` one line. No
    option to make an optional parameter positional: shortcuts follow ROADMAP "API rules" 2 like every method (DEC-034).
    Structural checks in `overrides.py`; checks against the spec in the generator (e.g. `shortcut_plans(spec,
    overrides)`): the method, types and fields exist, every path resolves with a type assignable to the parameter
    (`Chat.id` → `chat_id: int | str`), a path missing on one member of a union target is allowed only for an optional
    parameter (then `None` for that member), the guard is a `Boolean` field, a parameter is filled once. Name rule
    (ROADMAP "API rules" 1 and 11): snake_case, unique, not the `python_name` of any spec method, not a hand-written
    member of `Bot` / `AsyncBot` (`call`, `close_client`, dunders; a test keeps that reserved list in sync with the
    classes), not in `METHOD_LOCALS`. DEC entry (schema, grammar, name rule, what happens when a new Bot API method
    takes a shortcut's name: generation fails, the shortcut is renamed with a deprecation per DEC-002). Verified by
    decode / validation tests naming the failing path, and `shortcut_plans` tests on the committed spec with inline
    YAML: a name clash (`send_message`), an unknown field (`chat.idd`), a type mismatch, a path missing on every union
    member, a doubly filled parameter.
  - [x] Generator: render shortcuts into the bots' method mixins. Each shortcut becomes a method of `Methods` and
    `AsyncMethods` (or of a `shortcuts.py` mixin pair the bots also subclass; the DEC entry picks one, with the
    reason, and the ROADMAP layout follows), from the same code path for both flavours (DEC-018). Signature: `self`,
    the object positional-only (named after the target type in snake_case, `message`, `callback_query`; a clash
    with a parameter of the method fails generation), the method's required parameters (positional or keyword), `*`,
    the rest keyword-only — every parameter not in `fill`, with the method's own annotation and default
    (DEC-017), so a new Bot API parameter reaches the shortcut by regenerating; the return annotation is the
    method's. Body: calls the generated method by keyword (`return self.send_message(text=text,
    chat_id=message.chat.id, …)`, awaited in `AsyncMethods`), so request building, `_drop_none`, uploads and errors
    stay in one place; field reads, `None`-safe paths, guards and `isinstance` branches for union targets are
    generated code. Docstring: the `doc` line, which parameters come from the object and from which fields, the
    method's parameter list and docs link. Order: after the API methods, in file order. With the committed
    `shortcuts` still empty, `_generated/` does not change. Verified by generator unit tests with inline overrides
    (rendered source of a sample shortcut in both flavours, ruff-clean, `inspect` signature = the method's minus the
    filled parameters plus the object; a recording subclass sees the same `_call` as the direct call) and the
    completeness / reproducibility test.
  - [x] `reply_to` and `answer_to` (`sendMessage` into a message's chat): `fill` `chat_id` ← `chat.id`,
    `message_thread_id` ← `message_thread_id` only `if: is_topic_message` (a reply thread of a non-forum group must
    not be sent as a topic), `direct_messages_topic_id` ← `direct_messages_topic.topic_id`,
    `business_connection_id` ← `business_connection_id` (a reply to a business message goes out through the same
    connection); `reply_to` also sets `reply_parameters` ← `ReplyParameters(message_id=message_id)` (quotes the
    message, pyTelegramBotAPI's `reply_to`), `answer_to` sends without it (aiogram's `answer`). Names final in a DEC
    entry; each mapping checked against the 10.5 docs text of the parameter. Regenerate `_generated/`. Verified by
    request-body tests over the fake HTTP layer for `Bot` and `AsyncBot`: a private chat, a forum topic message, a
    non-forum reply with `message_thread_id` but no `is_topic_message`, a business message, a channel direct-messages
    topic (recorded samples in `tests/fixtures/updates/`, adding the missing ones), a hand-built `Message`, and
    `parse_mode` / `reply_markup` passed through.
  - [x] Edits and delete of a message: `edit_text` (`editMessageText`; `text` is keyword-only, since at 10.5 it is
    optional: "required if rich_message isn't specified"), `edit_caption`, `edit_media`, `edit_reply_markup` and
    `delete` (`deleteMessage`), with target `[Message, InaccessibleMessage]` so `callback_query.message`
    (`MaybeInaccessibleMessage`) passes without narrowing: `chat_id` ← `chat.id`, `message_id` ← `message_id`,
    `business_connection_id` ← `business_connection_id` where the method takes it (`Message` only). Return types stay
    the methods' (`Message | Literal[True]`). The DEC entry records the cases left to the generated methods: inline
    messages (`inline_message_id` of a callback query without `message`) and deleting business messages
    (`deleteBusinessMessages`). Safe edits (`message is not modified`, `fallback=`) stay in stage 7. Regenerate.
    Verified by request-body tests for both bots: `edit_text` on a `Message` and on the `InaccessibleMessage` of a
    recorded callback query, both results (`Message` and `True`) decoded, `edit_reply_markup` with an inline keyboard,
    `edit_media` with a local file (multipart, DEC-027), `delete`, a business message carrying `business_connection_id`.
  - [x] Answering queries: `answer_callback` (`answerCallbackQuery`, `callback_query_id` ← `id`, `text` keyword-only as
    it is optional), `answer_inline` (`answerInlineQuery`, `inline_query_id` ← `id`), `answer_shipping` and
    `answer_pre_checkout` (`answerShippingQuery` / `answerPreCheckoutQuery`, `*_query_id` ← `id`). Names final in a DEC
    entry (none is a spec method; `answer_web_app_query` and the other `answer*Query` methods without an object to read
    keep only their generated form). Regenerate. Verified by request-body tests for both bots on recorded and hand-built
    queries: `answer_callback(cb)`, `answer_callback(cb, text="Done", show_alert=True)`, `answer_inline` with two
    results, `answer_pre_checkout(q, True)` / with `error_message`.
  - [x] More message actions: `forward` and `copy` (`forwardMessage` / `copyMessage` to a `chat_id` argument,
    `from_chat_id` ← `chat.id`, `message_id` ← `message_id`), `pin` / `unpin` (`pinChatMessage` /
    `unpinChatMessage`, with `business_connection_id`), `react` (`setMessageReaction`). Names final in a DEC entry.
    Regenerate. Verified by request-body tests for both bots, including a business message for `pin`.
  - [x] Stage closure: README example with shortcuts and the "Not there yet" note updated; `tgforge.bot` module
    docstring mentions them; an end-to-end test with public imports only: decode recorded updates, then
    `bot.reply_to(update.message, …)`, `bot.answer_callback(cb, …)`, `bot.edit_text(cb.message, …)` with
    `Bot` and `AsyncBot` over `httpx.MockTransport`; a test that every shortcut of `overrides.yaml` exists on both
    bots with equal signatures apart from `async` and that no shortcut name is a spec method. Verified by the tests
    and `git status` clean after regenerating.
- [x] Stage 5 — dispatcher (DEC-041 … DEC-048, DEC-050, DEC-052 … DEC-065).
  - [x] Split stage 5 into items: maintainer decisions recorded in DEC-041 … DEC-048 and ROADMAP.
  - [x] `answer_widget` shortcut (`answerWidgetQuery`, approved 2026-12-07; DEC-039 naming): `overrides.yaml` entry
    with target `WidgetQuery`, `widget_query_id` ← `id`, `data` keyword-only as generated; fill checked against the
    10.5 docs text; a new DEC entry (fill table, why the target is `WidgetQuery`); append its number to DEC-039's
    existing `answer_widget` pointer line. Regenerate `_generated/`. Verified by
    request-body tests for `Bot` and `AsyncBot` on a recorded or hand-built `WidgetQuery` (with and without `data`),
    the shortcut-signature test of stage 4 covering it, and the reproducibility test.
  - [x] Dispatch core (DEC-052): generated `on_<kind>` decorators (one per `Update` field, typed with the payload, only `func=`
    for now) for `Bot` and `AsyncBot` from one code path in the generator (the DEC entry picks the file, e.g.
    `_generated/handlers.py`, and updates the ROADMAP layout); a hand-written handler registry and a private
    `_dispatch(update)` (awaited on `AsyncBot`) that runs the first matching handler in registration order with the
    payload (DEC-041). Registration checks: `def` on `Bot` / `async def` on `AsyncBot` (`TypeError` naming the handler),
    a handler taking exactly one positional argument, `func` callable. Kind-less and unmatched updates are skipped with
    a `DEBUG` log. DEC-031's identical-API test learns the plain registration members. The DEC entry settles whether
    `func=` on `AsyncBot` may be `async def` (and whether a coroutine function on `Bot` is rejected at registration).
    Verified by tests for both bots: one handler per kind over the recorded update samples, first-match order with two
    handlers, `func=` true and false, an `async def` `func=` on each bot accepted or rejected as the DEC says, a
    kind-less `Update`, the wrong handler kind and arity rejected at decoration time, generated decorators for
    every `UPDATE_KIND_TYPES` entry, and the reproducibility test.
  - [x] Filter engine and payload filters (DEC-053): AND across arguments, a list value = OR (DEC-041); `chat_type=`
    (the `ChatType` values, read from where each payload carries its chat: `message.chat`,
    `callback_query.message.chat`,
    `inline_query.chat_type`, …) and `content=` (a generated `Literal` of `Message` content fields, `"text"`,
    `"photo"`, …). The generator adds each filter only to the decorators whose payload supports it (DEC-042); the
    per-kind table is generated and listed in the DEC entry. Verified by unit tests of the matcher (AND, OR, empty
    list rejected), dispatch tests over recorded samples (private vs group, photo vs text, a callback query from an
    inaccessible message), `on_poll` having no `chat_type` parameter, for both bots.
  - [x] `commands=` (DEC-054): a message whose text (or caption, decided in the DEC entry) starts with a bot command entity
    `/cmd` or `/cmd@<bot username>`; commands for another bot do not match; the bot's username comes from one cached
    `get_me()` (fetched lazily or at run start; the DEC entry says which and what the case rules are). Verified by tests
    over the fake HTTP layer: `/start`, `/start payload`, `/start@ThisBot`, `/start@OtherBot`, a command not at
    offset 0, a list of commands, a value with a leading `/` rejected at registration, `get_me` called once, for both
    bots.
  - [x] `text=` and `regexp=` (DEC-050, DEC-055): `text=` exact match of the message text (a list value is OR),
    `regexp=` `re.search` on the text with a `str` or a compiled `re.Pattern` (a list is OR); a message without text
    never matches. Whether captions are matched, regexp flags for a `str` pattern and the decorators that accept them are
    left to this item's own DEC entry. Verified by tests for both bots over recorded message samples: `text=` exact
    (case and whitespace differences do not match) and as a list, `regexp=` with a `str` and with a compiled pattern,
    a sticker matching neither, and a captioned photo matching or not as the item's DEC decides, combination with
    `commands=` / `chat_type=` by AND, and the filters absent from decorators whose payload has no text.
  - [x] `data=` and `prefix=` for callback queries (DEC-056): exact match and string prefix of `callback_query.data` (a list
    value is OR; `None` data never matches). Only on decorators whose payload has callback data. Verified by dispatch
    tests over recorded callback queries for both bots, and a `TypeError` for `on_message(data=…)`.
  - [x] `admin_only=` (DEC-057): the author is `administrator` or `creator` in the chat, via `getChatMember`; behaviour in
    private chats and for anonymous admins / channel posts, and whether results are cached (and for how long), are
    fixed in the DEC entry. Verified by tests over the fake HTTP layer with recorded `ChatMember` answers (creator,
    administrator, member, left), a private chat, a `getChatMember` error, for both bots.
  - [x] `Router` + `include` (`tgforge.router`, exported per DEC-033's rule): the same generated `on_<kind>`
    decorators, flavour-neutral; `bot.include(router)` (and `router.include(router)`) places the router's handlers at
    the point of the call in matching order; handler kinds are checked at `include` (DEC-041); including a router twice
    or a cycle raises. The DEC entry settles whether handlers added to a router after `include` count. Verified by
    tests: order across bot and router handlers, nested routers, a sync router included into `AsyncBot` (and the
    reverse) rejected at `include`, the same router included into two bots.
  - [x] Middleware (DEC-043, DEC-059): `@bot.middleware` with `(update, call_next)`, first registered outermost,
    kind checked like handlers. Verified by tests for both bots: order of two middlewares around a handler,
    a middleware that skips, one that sees a kind-less and an unmatched update, timing around `call_next`,
    a wrong-kind middleware rejected.
  - [x] Errors (DEC-044, DEC-060): `@bot.on_error` with `(error, update)` for exceptions from handlers, filters and
    middleware; default: log with traceback (token redacted) and continue; an error-handler exception is logged and
    contained; `UndecodableUpdate` (public, in `tgforge.errors`) replaces `_on_undecodable_update`: `_parse` collects
    the raw payload and error, the dispatcher reports them after the batch. Verified by tests for both bots: a raising
    handler with and without `on_error`, a raising error handler, `KeyboardInterrupt` not caught, the recorded
    `getUpdates` batch of DEC-029 reaching `on_error` with `UndecodableUpdate` (raw dict, chained `msgspec` error,
    kind-less `Update` or `None`), no token in any captured log.
  - [x] Retry of requests that were never sent (DEC-045, DEC-061): `ConnectError`, `ConnectTimeout`, `PoolTimeout`
    retried with bounded backoff for every call; read/write timeouts, mid-request failures, `BadResponse` and Telegram
    error answers never; options on the bot constructor (attempts, backoff, off), the same on both bots; the built
    request is reused (streams read once). Docstrings list exactly what is retried. Verified by tests with
    `httpx.MockTransport` raising each `httpx` error class: connect errors retried then succeed, retries exhausted →
    `NetworkError` / `TimedOut`, a read timeout and a `RemoteProtocolError` not retried (one request seen), a stream
    upload sent identically on the retry, retries off, backoff sleeps patched (no real waiting), for both bots.
  - [x] Long polling (DEC-046, DEC-062): `run_polling(...)` / `stop_polling()` dispatching sequentially for now; offset handling,
    long-poll `timeout`, `allowed_updates` computed from registered kinds (routers included) or given explicitly;
    `NetworkError` / `TimedOut` / `BadResponse` / `ServerError` / `TooManyRequests` retried with capped backoff
    (exact `retry_after`, reset after success); `Unauthorized` and `Conflict` raised from `run_polling`. Verified by
    tests over a scripted fake HTTP layer (sequences of `getUpdates` answers, patched sleeps): offsets advance, the
    computed `allowed_updates` in the request body, each retried failure then recovery, 401 and 409 stopping with the
    error, `stop_polling()` from a handler, for both bots.
  - [x] Concurrency and graceful shutdown (DEC-047, DEC-063): `workers=2` default on `run_polling`, thread pool on `Bot`,
    semaphore-bounded tasks on `AsyncBot`, fetching waits when all workers are busy; shutdown on `stop_polling()` /
    `KeyboardInterrupt` waits for in-flight handlers and confirms the offset with a final `getUpdates(timeout=0)`.
    Verified by tests with blocking handlers (events / barriers, no real sleeps): two handlers run at once with
    `workers=2`, never more than `workers`, strictly sequential with `workers=1`, shutdown waits for an in-flight
    handler, the confirming `getUpdates` sent with the right offset, for both bots.
  - [x] Webhook building blocks (DEC-048, DEC-064): `process_update(data)` (bytes / `dict` / `Update`, awaited on `AsyncBot`)
    through middleware, handlers and `on_error`; an undecodable body → `UndecodableUpdate`; a constant-time
    secret-token check helper (names fixed in the DEC entry). Verified by tests for both bots: the recorded update
    samples as bytes, dict and `Update` reaching the same handler, a malformed body reaching `on_error`, the secret
    check with a right, wrong and missing header, and a test calling both the way a framework view would (no
    framework dependency).
  - [x] Built-in `run_webhook` (DEC-048, DEC-065), standard library only: `Bot` on `http.server.ThreadingHTTPServer`, `AsyncBot`
    on `asyncio` streams with a minimal HTTP/1.1 POST handler; `setWebhook` with `secret_token` (generated if not
    given) and computed `allowed_updates`; secret checked per request (403 on mismatch), wrong path 404, non-POST 405,
    a body size limit; optional `ssl.SSLContext`; `workers` and graceful shutdown as DEC-047. Verified by tests that
    feed raw HTTP requests to the handler in memory and one loopback smoke test per bot on `127.0.0.1` with an
    ephemeral port (no external network; the Bot API side stays the fake HTTP layer): the `setWebhook` request body,
    an update dispatched, wrong secret / path / method / oversized body rejected, clean shutdown; a test that
    `pyproject.toml` runtime dependencies are unchanged.
  - [x] Stage closure: README sections for handlers, filters, routers, middleware, errors, polling and webhook (sync
    and async) and the "Not there yet" note updated; `tgforge.bot` docstring; public names exported per DEC-033; an
    end-to-end test with public imports only: `Bot` and `AsyncBot` with a router, middleware, filters and `on_error`
    running `run_polling` over scripted `getUpdates` answers until `stop_polling()`, replies checked in the request
    bodies. Verified by the tests and `git status` clean after regenerating.
- [x] Stage 6 — state and context (DEC-067 … DEC-072).
  - [x] Split stage 6 into items: maintainer decisions recorded in DEC-067 … DEC-072 and ROADMAP.
  - [x] `ctx` by signature and the `Context` object (DEC-067, DEC-073): `tgforge.context.Context` (public module,
    `__all__ = ["Context"]`, DEC-033), one per update, built only when something declared it; read-only `bot`,
    `update` and the author of the update (`user`, `chat` by DEC-068; `None` where the payload has none) from a
    generated per-kind table of author and chat paths. A handler takes `(payload)` or `(payload, ctx)`, a middleware
    `(update, call_next)` or `(update, call_next, ctx)`, the error handler `(error, update)` or
    `(error, update, ctx)` (`ctx` is `None` when there is no update); the extra parameter is positional without a
    default, passed by position, never by name. The generated handler `TypeVar`s of `Handlers` / `AsyncHandlers` /
    `RouterHandlers` admit both shapes (generator change, regenerate). New DEC entry for the details. Verified by
    tests for both bots and a router: one- and two-argument handlers over recorded samples, `ctx.update` / `ctx.bot` /
    `ctx.user` / `ctx.chat` per kind (an inline query, a channel post, a callback from an inline message), the same
    object in middleware, handler and error handler, `None` for an `UndecodableUpdate` without update, no `Context`
    built when nobody declared it, too many positional parameters and a defaulted extra one rejected at decoration
    time, and the reproducibility test.
  - [x] Storage protocol and the memory storage (DEC-068, DEC-069, DEC-071): `tgforge.state` with a sync `Storage`
    and an `AsyncStorage` protocol over opaque records (`get(key) -> bytes | None`, `set(key, value)`, `delete(key)`;
    awaited on `AsyncStorage`), so a custom storage is three methods; a sync storage may declare itself non-blocking
    (a class attribute), which lets `AsyncBot` call it directly instead of through `asyncio.to_thread`. Expiry is a
    storage constructor option (`ttl=None`), never a `set()` argument. tgforge owns the record format: a versioned
    `msgspec` struct (`state: str | None`, `data: dict[str, Any]`, a reserved slot for the persisted dialog step of a
    later `ctx.ask`) encoded as JSON; storages receive the `(chat_id, user_id)` key as a bare string with no prefix.
    `MemoryStorage(*, ttl=None, clock=time.monotonic)`: a sync, non-blocking `Storage` (a `threading.Lock`, expiry
    checked on read). A reusable conformance suite (`tests/storage_contract.py`, sync and async runners, the clock
    injected) that the later storages run too. New DEC entry. Verified by the conformance suite on `MemoryStorage`: a
    missing key, set / get / delete, keys isolated, data round-tripped as JSON, data that JSON cannot carry rejected
    with `TypeError` at write, a record with unknown fields (a newer tgforge) read without losing them, an unknown
    future record version rejected with a hint, `ttl=None` never expiring, a `ttl` expiring the key with a patched
    clock (no real waiting), an invalid `ttl` (zero, negative, `bool`) rejected at construction.
  - [x] `bot.state(...)` (DEC-068, DEC-070): `Bot(..., storage=…)` / `AsyncBot(..., storage=…)` keyword option,
    `MemoryStorage()` by default. `Bot` accepts only a sync `Storage` (an `AsyncStorage` is a `TypeError` at
    construction); `AsyncBot` accepts an `AsyncStorage`, called directly, or a sync `Storage`, run through
    `asyncio.to_thread` unless it declares itself non-blocking (`MemoryStorage`), then called directly; `bot.state(obj, /)` with a payload that has an author, or `bot.state(*, user_id=…, chat_id=…)`
    (`user_id` alone = the private chat), returning a handle with `get()`, `set(state, /)`, `clear()`, `get_data()`,
    `set_data(data, /)`, `update_data(**values)` — plain on `Bot`, coroutines on `AsyncBot` (DEC-031); `state=""`
    written is a clear (DEC-069); `state` joins `BOT_MEMBERS` and DEC-031's identical-API test. The key of a payload
    comes from `tgforge.dispatcher._state_key_parts` (DEC-073: no key for a message sent on behalf of a chat). New DEC
    entry. Verified by tests for both bots: the same key from a message, a callback query on that message and explicit ids;
    a group message and a private message of one user keeping separate states; a payload without a user and
    contradicting arguments rejected; values visible through a second handle; `clear()` removing state and data; a
    `StrEnum` state stored as its value; an `AsyncStorage` on `Bot` rejected; on `AsyncBot` a blocking sync storage
    called in a worker thread, `MemoryStorage` and an `AsyncStorage` called in the event loop's thread.
  - [x] `ctx.state`, `ctx.data` and `bot.data` (DEC-070): the session — the record loaded lazily at most once per
    update, `ctx.state = "step"` and `ctx.data[...] = …` written back once after the handler returns, nothing written
    when it raises or when nothing changed; the key comes from `tgforge.dispatcher._state_key_parts` (DEC-073);
    `ctx.state` on an update without a key (no user, or sent on behalf of a chat) is a `RuntimeError` naming the
    kind; `bot.data` a plain in-process `dict` on both bots (`data` joins `BOT_MEMBERS`). New DEC entry. Verified by
    tests for both bots: a two-step dialog over recorded messages, no storage access for a handler that never touches
    state, one read and at most one write per update (a counting storage), nothing written after a raising handler,
    a middleware setting `ctx.data` seen by the handler, `bot.data` shared between handlers and middleware and never
    in the storage.
  - [x] `state=` filter (DEC-069, DEC-053 engine, DEC-077): generated into the decorators whose payload has a user (the
    per-kind table, `KIND_FILTERS`); a `str` or a list (OR), `""` = no state, `"*"` = any set state; checked after the
    cheap payload filters and before `admin_only=` / `func=`; the record read for the filter is the session's (one read
    per update). New DEC entry. Verified by dispatch tests for both bots and a router: a dialog of three handlers
    chosen by state, a handler without `state=` matching in any state, `state=""` and `state="*"`, an update without a
    user not matching any `state=`, `on_poll` having no `state` parameter, an empty list and a non-string value
    rejected at decoration time, and the reproducibility test.
  - [x] Concurrency safety under `workers=` (DEC-072, DEC-047, DEC-063): a per-key lock (`threading.Lock` /
    `asyncio.Lock`, created on demand and dropped when free) held from an update's first state read to its write-back,
    taken only by updates that use state; different keys stay concurrent. `bot.state(...)` never takes the lock (a
    handler calling it for its own key would deadlock): its writes go straight to the storage and the last write
    wins, as across processes; the docs say both. New DEC entry. Verified by tests with barriers (no real sleeps), for
    both bots: two updates of one author never inside the handler at once with `workers=2`, two authors concurrently,
    50 increments of a counter in `ctx.data` from one author with `workers=4` ending at 50, the lock table empty after
    the run, a handler calling `bot.state(...)` for its own key not deadlocking, and a `bot.state(...).set(...)` from
    another thread while a handler holds the session: overwritten by the session save when the handler changed
    `ctx.state` / `ctx.data`, kept when it changed nothing.
  - [x] SQLite storage (DEC-071, standard library `sqlite3`): `SqliteStorage(path, *, ttl=None, clock=time.time)` in
    `tgforge.state`, a sync blocking `Storage` (on `AsyncBot` run through `asyncio.to_thread`); one table
    `(key TEXT PRIMARY KEY, value BLOB, expires REAL)` created on first use, expired rows ignored on read and removed on
    write; safe across threads (one connection behind a lock); `close()` and context manager. New DEC entry. Verified
    by the conformance suite (TTL cases with a patched `clock=`) on a `tmp_path` database, the same on `AsyncBot`, a restart test (a second `SqliteStorage` on the same file sees the first one's
    state), a dialog over both bots, concurrent writers from threads, and a test that `pyproject.toml` runtime
    dependencies are unchanged.
  - [x] Redis storage (DEC-071, DEC-003, DEC-080): the `tgforge[redis]` optional extra (`redis`, redis-py) in
    `pyproject.toml`; in `tgforge.state.redis`, `RedisStorage(client, *, prefix="tgforge:", ttl=None)` taking a sync
    `redis.Redis` (a blocking `Storage`: on `Bot`, and on `AsyncBot` through `asyncio.to_thread`) and
    `AsyncRedisStorage(client, *, prefix="tgforge:", ttl=None)` taking a `redis.asyncio.Redis` (an `AsyncStorage`,
    `AsyncBot` only); the wrong client type is a `TypeError` at construction. The prefix is added by these storages
    only; expiry is Redis's own (`SET … EX`); importing the module without the extra raises `ImportError` with the
    `pip install "tgforge[redis]"` hint. New DEC entry. Verified offline: the conformance suite over a small
    hand-written in-memory fake client (sync and async) implementing only the commands used, with its own injectable
    clock for expiry (no Redis server, no network, no `fakeredis`); the `EX` argument sent for a `ttl` and absent
    without one; stored keys carrying the prefix (default and custom); a wrong client type rejected; the import hint
    with the library hidden; runtime dependencies unchanged. Done with `SET … PX` (milliseconds, rounded up) instead
    of `EX`, so a fractional `ttl` stays exact (DEC-080).
  - [x] Stage closure: README sections for `ctx`, `bot.state(...)`, `ctx.state` / `ctx.data`, `state=`, `bot.data`
    and the storages (sync and async), executed by `tests/test_readme.py` (DEC-066); the "Not there yet" note and the
    `tgforge` docstring updated; public names exported per DEC-033; an end-to-end test with public imports only: a
    two-step dialog on `Bot` and `AsyncBot` through `run_polling` over scripted `getUpdates` answers with
    `SqliteStorage`, the bot stopped mid-dialog and a new bot on the same file finishing it. Verified by the tests and
    `git status` clean after regenerating.
- [x] Stage 7 — conveniences (DEC-081 … DEC-096; ROADMAP "Conveniences": Core and Everyday, "Later" stays out).
  - [x] Split stage 7 into items: maintainer decisions recorded in DEC-081 … DEC-096 and ROADMAP.
  - [x] State fixes (DEC-082, DEC-097, DEC-098): the storage key becomes `"<bot_id>:<chat_id>:<user_id>"`, `bot_id` the
    part of the token before the first `:` (public, never the secret part; a token whose part before `:` is not an
    integer is a `ValueError` at construction, DEC-098), for every storage and for `bot.state(...)`, the session and the
    per-key lock alike (`state_key` in `tgforge.state._record` gains the bot id; the redis `prefix=` stays in front).
    The lazy `AsyncBot` lock of DEC-083 is withdrawn (DEC-097: a property cannot await, and every alternative weakens
    DEC-072 or needs a dependency); `AsyncBot` keeps DEC-078's handover-time lock, and the README lock paragraph and the
    `Context` docstring say that declaring `ctx` on `AsyncBot` serializes the updates of one author, that long work
    goes to `bot.run_in_background()` (holds no lock) and that a handler needing only the user reads
    `message.from_user` without declaring `ctx`. Verified by tests: two bots with different tokens on one
    `MemoryStorage`, one `SqliteStorage` file, one fake Redis and one fake async Redis never seeing each other's state,
    the stored keys carrying the bot id (redis keys `tgforge:<bot_id>:…`), `bot.state(...)` and the session sharing one
    key, a token without an integer id rejected (the token not in the message), the existing state, session and lock
    tests green for both bots.
  - [x] Bot defaults (DEC-084, DEC-099): `Bot(..., parse_mode=None, link_preview=None, link_preview_options=None,
    protect_content=None, disable_notification=None)` and the same on `AsyncBot`, keyword-only (DEC-051).
    `link_preview=False` means `LinkPreviewOptions(is_disabled=True)` (`True` the same as not given); `link_preview=`
    together with `link_preview_options=` is a `ValueError`. A default is used where the call leaves the parameter out
    (`None`, DEC-017): every method that takes it at the top level, and the nested structs that carry the field
    (`InputMedia*`, `InputPaidMedia*`, `InputTextMessageContent`, `InlineQueryResult*`), applied while the params are
    encoded (DEC-022, DEC-027), never by rebuilding the caller's frozen structs. Which methods and struct fields take
    each default is a generated table (generator change, e.g. `DEFAULTABLE` in `_generated/methods.py`; a renamed field
    fails generation). `parse_mode` is not applied where `entities` / `caption_entities` is given; `parse_mode=""` is
    the per-call opt-out (checked against Telegram's documented behaviour in the DEC entry). Shortcuts and `call()` get
    the defaults through `_call`. Verified by request-body tests for both bots: each default with and without a value,
    an explicit value winning, `parse_mode=""`, `entities` suppressing the default, `link_preview=False`, both link
    options rejected, `send_media_group` with two `InputMediaPhoto` captions, `answer_inline` with an
    `InputTextMessageContent`, `edit_text`, `call("sendMessage", …)`; the reproducibility test.
  - [x] Retry on `retry_after` (DEC-085, DEC-100): a `TooManyRequests` answer to any call (generated methods, shortcuts,
    `call()`; not `getUpdates`, which polling retries, DEC-062) is sent again as the same built request (DEC-061) after
    exactly `retry_after` seconds, at most `flood_retries=3` times (`0` = off); a `retry_after` above
    `max_retry_after=60` seconds is raised at once. Options on both bots, validated like DEC-061's. Each wait is a
    `WARNING` on `tgforge.bot` (token redacted); pauses through the patched `_sleep` / `_async_sleep`. No 5xx backoff:
    a `ServerError` may follow an executed call and is raised after one answer (DEC-085). Docstrings list exactly what
    is retried. Verified by tests for both bots over scripted answers: 429 then 200 (one wait of `retry_after`), 429 four
    times (raised after three retries), a `retry_after` above the cap raised at once, retries off, an upload re-sent
    with identical bytes, connect and flood retries combined, a 500 raised after one request.
  - [x] Rate-limit queue, opt-in (DEC-085, DEC-101): `rate_limit=False` on both bots; with `True`, a per-bot, in-process limiter
    is taken before each request that sends a message into a chat (a generated list of the methods whose name starts
    with `send`, `copy` or `forward` and that take `chat_id`, e.g. `RATE_LIMITED_METHODS`): 1 message/s per chat,
    20/min per group or channel (negative `chat_id`), 30/s across the bot, with a short burst allowed (the DEC entry
    fixes the algorithm and burst). `threading` on `Bot`, `asyncio` on `AsyncBot`; waiting holds no lock others need.
    Not coordinated across processes (docs). The same limiter class is what `broadcast()` uses for its own pacing.
    Verified by tests with an injected clock and patched sleeps, for both bots: two messages to one chat spaced, two
    chats independent, the group and global limits, `get_me` never waiting, off by default (no wait), concurrent senders
    from threads / tasks never exceeding the limits.
  - [x] Safe edits (DEC-086, DEC-102): with `safe_edits=True` (default, both bots) the edit shortcuts (`edit_text`,
    `edit_caption`, `edit_media`, `edit_reply_markup`, DEC-038) treat `MessageNotModified` as success, returning the
    given `Message` (`True` for an `InaccessibleMessage`); `edit_text(..., fallback="send")`, off unless passed, sends
    the text as a new message into the same chat (topic and business connection as `answer_to`, DEC-037) when the edit
    fails with `MessageToEditNotFound` or `MessageCantBeEdited`, and returns it. The generated `edit_message_*`
    methods never change. Mechanism: an `overrides.yaml` schema addition rendered by the generator (e.g.
    `ignore: [MessageNotModified]`, a `fallback` mapping to `sendMessage` parameters), checked against the spec and the
    named errors; regenerate. Verified by request-body tests for both bots: not-modified swallowed, raised with
    `safe_edits=False`, any other error raised, `fallback="send"` on a deleted message sending once with `parse_mode` /
    `reply_markup` carried over, no fallback without the argument, `fallback` absent from the other edit shortcuts, the
    shortcut-signature test of stage 4, the reproducibility test.
  - [x] Auto-answered callback queries (DEC-087, DEC-103): `auto_answer_callbacks=True` on both bots. When a handler matched a
    `callback_query` update and its chain ended (returned or raised), the bot sends an empty `answerCallbackQuery`
    unless the query was answered during the update (`answer_callback`, the generated method or
    `call("answerCallbackQuery", …)`: tracked in `_call` by query id, thread- and task-safe, cleared per update). No
    matching handler → nothing is sent. A failure of the auto-answer is a `WARNING`, never sent to `on_error` or
    raised. Works for polling, `process_update` and `run_webhook`. Verified by dispatch tests for both bots over
    recorded callback queries: a handler that does not answer (one empty answer), one that answers with `text=` (no
    second), a raising handler (answered), no matching handler (nothing), the switch off, the auto-answer failing
    (logged, dispatch continues), two concurrent queries with `workers=2`.
  - [x] HTML helpers `tgforge.utils.html` (DEC-095, DEC-104): `escape(text)`; `bold`, `italic`, `underline`, `strikethrough`,
    `spoiler`, `code`, `pre(text, *, language=None)`, `link(text, url)`, `mention(text, user_id)`,
    `blockquote(text, *, expandable=False)`, `custom_emoji(text, emoji_id)` and `join`; each escapes plain `str`
    arguments and returns the `str` subclass `Html`, which the helpers do not escape again (`bold(italic("<x>"))`
    escapes once). Tags are the ones the Bot API docs list for `parse_mode="HTML"`; attribute values escaped with quotes.
    Public submodule with its own `__all__` (DEC-033). Verified by table-driven tests against the docs' tag list,
    escaping of `<`, `>`, `&`, `"`, nesting, and the package-surface test.
  - [x] Long text splitter (DEC-088, DEC-105, internal module `tgforge._split`): split a text into parts of at most N characters as Telegram counts
    them (after entity parsing; the counting unit recorded in the DEC entry), cutting at a paragraph, else a sentence,
    else a word, else a character; a word or character cut ends the part with `...` and starts the next with `...`
    (counted in the limit); for `parse_mode="HTML"` tags open at a cut are closed at the end of the part and reopened at
    the start of the next, and no tag or character reference (`&amp;`) is cut; for `entities=` offsets are recomputed
    per part. Pure functions, no I/O. Verified by table-driven tests: limits 4096 and 1024 with emoji and surrogate
    pairs, each cut level and the `...` markers, nested tags across a cut, `pre` / `code` blocks, a word longer than a
    part, entities spanning a cut.
  - [x] `split=True` per call (DEC-088, DEC-106): a keyword `split: bool = False` on `send_message` and on the `send<Media>`
    methods with a top-level `caption` (a generated rule, listed in the DEC; a Bot API parameter named `split` fails
    generation), on both bots and on the shortcuts built on them (`reply_to`, `answer_to`); no bot-level flag. With
    `split=True` the call returns `list[Message]` (typed with `@overload` on `Literal[True]` / `Literal[False]`, generated
    for methods and shortcuts): a text over 4096 is sent in parts; a caption over 1024 sends the media with the first
    part as caption and the rest as text messages after it, in the same chat / topic. Reply parameters on the first
    message, `reply_markup` on the last; defaults, flood retry and the limiter apply to each request. Markdown /
    MarkdownV2 with `split=True` is a `ValueError` (only plain text, HTML and `entities=` are split). The parse mode is
    the effective one, resolved before encoding: the call's `parse_mode` (`""` = plain), else the bot default of
    DEC-084, so a `"MarkdownV2"` default raises like an explicit one and each part is sent with the resolved mode. Without `split=`
    nothing changes. Regenerate. Verified by request-body tests for both bots: a 9000-character HTML text into three
    balanced parts, a long caption on `send_photo` (photo + texts), a short text with `split=True` (one request, a
    one-element list), `reply_to(..., split=True)`, a failing second part raising after the first was sent
    (documented), a bot with default `parse_mode="HTML"` and no per-call `parse_mode` splitting as HTML, a bot with a
    `"MarkdownV2"` default rejecting `split=True`, the overloads typing `Message` vs `list[Message]` (checked with `typing.get_overloads`; a pyright test runs once pyright is in the dev group with the stage 8 strict CI, ROADMAP "For AI agents"), the reproducibility
    test.
  - [x] Keyboard helpers (DEC-095, DEC-107): in `tgforge.utils.keyboards`, `inline_keyboard(buttons, *, columns=1)` →
    `InlineKeyboardMarkup`, `reply_keyboard(buttons, *, columns=1, resize_keyboard=…, one_time_keyboard=…, …)` →
    `ReplyKeyboardMarkup` (Bot API option names), `button(text, *, data=None, url=None, …)` → `InlineKeyboardButton`
    (exactly one action; `data` over 64 bytes in UTF-8 is a `ValueError` naming the size and the button), rows from a
    flat list by `columns=`, a nested list kept as given rows. Plain generated types out. Verified by unit tests (columns
    1/2/3 with a short last row, explicit rows, no or two actions rejected, 64 and 65 bytes of Cyrillic data) and a
    request-body test sending a built keyboard.
  - [x] Pagination (DEC-095, DEC-108): `pagination(page, pages, *, prefix)` in `tgforge.utils.keyboards` → a row of buttons
    (first / previous / `page/pages` / next / last, those leading nowhere left out) whose data is `f"{prefix}{n}"`, read
    back with the existing `prefix=` filter, and `page_of(items, number, *, per_page)` slicing a sequence. Verified by
    unit tests: first, middle, last page, one page only (no row), an out-of-range page rejected, the data of each
    button, a dispatch test with `prefix=` reaching the handler.
  - [x] Album collection on `on_message` (DEC-089, DEC-109): `collect_albums=True` on both bots. Messages of the non-edited
    `Message` kinds with a `media_group_id` are collected per `(chat_id, media_group_id)` before dispatch: flushed 1.0 s
    after the last part arrived, at once at 10 parts, and at graceful shutdown (DEC-063); sorted by `message_id`; then
    dispatched once through middleware and handlers as the first part's update: the handler's payload is the first
    part and `context.album` holds all parts in order (`[message]` for a message outside an album, `None` for other
    kinds; `Context` gains `album`). A handler matches an album only when every part passes all its filters (otherwise
    the next handler is tried). The timer (a timer thread on `Bot`, a task on `AsyncBot`) only triggers the flush; the
    album's dispatch, the handler call included, is handed to the worker pool like any update (bounded by `workers`,
    DEC-063); errors
    go to `on_error`; the offset handling of DEC-063 keeps a clean stop from losing a pending album; several processes
    split an album (docs). `collect_albums=False` dispatches parts one by one as today. Verified by tests for both bots
    with an injected clock: an album in one batch, split across two batches, ten parts flushed at once, two albums of
    one chat interleaved, `content="photo"` not matching a photo + video album and the next handler taking it, a
    single photo, shutdown flushing a pending album, a raising handler reaching `on_error`, `process_update` collecting
    the same way, the switch off.
  - [x] Deep links (DEC-090, DEC-110): `message.start_payload`, a read-only property generated on `Message` from a new
    `overrides.yaml` section (generator change; regenerate): the payload of a `/start <payload>` text, read from the
    leading `bot_command` entity like DEC-054 (`/start@name payload` included), `None` otherwise;
    `bot.deep_link(payload=None, *, group=False)` (awaited on `AsyncBot`) → `https://t.me/<username>?start=<payload>`
    (`?startgroup=` with `group=True`), the username from the cached `get_me()` of DEC-054; the payload checked against
    the docs' `A-Z`, `a-z`, `0-9`, `_`, `-`, 1-64 characters (`ValueError`). `deep_link` joins `BOT_MEMBERS` and the
    identical-API test. Verified by tests: `/start abc`, `/start`, `/start@ThisBot abc`, a non-command text, a
    hand-built `Message`, the link on both bots with `get_me` called once, an invalid payload; the reproducibility test.
  - [x] `bot.download()` (DEC-091): `bot.download(file, /, *, save_to=None)` (awaited on `AsyncBot`), `file` a `file_id`
    `str`, a `File`, or any received type with `file_id`: `getFile` when needed, then a GET of
    `<base_url>/file/bot<token>/<file_path>` built inside the transport only; returns `bytes`, or with `save_to` (a path
    or a binary file object) streams the body to it in chunks and returns `None` (`@overload`s). No URL with the token
    is returned, stored, logged or put in an exception (DEC-032); errors map to `TransportError` / `TelegramError`;
    connect retries apply. A local Bot API server's absolute `file_path` is a clear `ValueError` for now. Joins
    `BOT_MEMBERS`. Verified by tests for both bots over `httpx.MockTransport`: by `file_id`, by `PhotoSize`, by `File`
    (no second `getFile`), to a path and to a `BytesIO` in chunks, a 404, a timeout, and the token-safety capture of
    DEC-032 over every log record and exception.
  - [x] `bot.run_in_background()` (DEC-094, DEC-112): `bot.run_in_background(function, /, *args, **kwargs)` on both bots, a
    plain method: `Bot` runs a plain `def` in the bot's own background thread pool and returns a
    `concurrent.futures.Future`; `AsyncBot` runs an `async def` as an `asyncio.Task` and returns it; the wrong kind is a
    `TypeError` at the call (DEC-041). It holds no state lock and has no `ctx`; an exception goes to `on_error` with
    `update=None` (and is also the future's / task's exception). Graceful shutdown of `run_polling` / `run_webhook`
    and `close_client()` wait for pending work. Joins `BOT_MEMBERS` and DEC-031's lists. Verified by tests for both
    bots: a result through the future / task, an error reaching `on_error`, a handler returning while its background
    work runs on (no state lock held: a second update of the same key proceeds), shutdown waiting for it, the wrong kind
    rejected.
  - [x] `bot.broadcast()` (DEC-092, DEC-113): `bot.broadcast(chat_ids, send=None, /, *, copy=None)` (awaited on `AsyncBot`),
    exactly one of `send` (a function of `chat_id` doing any send: plain `def` on `Bot`, `async def` on `AsyncBot`) and
    `copy` (a `Message`, sent with `copy_message` to each chat: media and buttons kept). Paced by itself with the
    limiter of DEC-085 whether or not `rate_limit=` is on; a 429 waits the full `retry_after` (no `max_retry_after`
    cap) and retries that chat up to `flood_retries` times, then records it in `failed` and goes on; the ordinary
    `_call` flood retry is skipped for the broadcast's requests (one retry layer per call);
    `BotBlocked`, `UserDeactivated`, `BotKicked`, `ChatNotFound` and `CantInitiateConversation` go to `blocked`; any
    other `TelegramError` / `TransportError` to `failed` and the loop goes on; a non-API exception stops it. Returns
    `BroadcastReport` (public, `tgforge.utils.broadcast`, DEC-033) with lists `sent`, `blocked`, `failed` (chat id and
    error). Joins `BOT_MEMBERS`. Verified by tests for both bots over scripted answers with patched sleeps: all sent,
    `copy=` request bodies, a blocked and a deactivated user, a 429 waited and retried, a `retry_after` of 120 waited in
    full (above `max_retry_after`), a chat still answering 429 after `flood_retries` going to `failed` while the next
    chat is sent, exactly one wait per 429 (no stacked `_call` retry), a network error in `failed`,
    both or neither of `send` / `copy` rejected, pacing respected with `rate_limit=False`.
  - [x] `throttle=` and `@bot.on_throttled` (DEC-093, DEC-114): a `throttle=` filter argument (seconds, a positive number) on
    every decorator whose payload has an author (generated, `KIND_FILTERS`, like `state=`; regenerate), on bots and
    routers. Per handler and per author in the chat (DEC-068 key, in-process, injectable clock): when every other filter
    passed and the handler ran less than N seconds ago for that key, the update is skipped (no other handler is tried).
    `@bot.on_throttled` (bare decorator, one per bot like `on_error`, not on `Router`; joins `BOT_MEMBERS`) gets
    `(payload)` or `(payload, ctx)` for the first throttled update of each window; later ones in that window are skipped
    silently. With `throttle=` used and no `on_throttled`, `run_polling` / `run_webhook` log one `WARNING` at start that
    throttled updates are dropped silently. Verified by dispatch tests for both bots and a router with an injected
    clock: a second update inside the window skipped and not passed to the next handler, `on_throttled` called once per
    window, after the window handled again, two users independent, the start warning once (and not with an
    `on_throttled`), an invalid value rejected at decoration time, the reproducibility test.
  - [x] Stage closure: README sections for every convenience (defaults, retries and the rate limit, safe edits,
    auto-answer, `split=True`, html, keyboards and pagination, albums, deep links, download, background work, broadcast,
    throttling), sync and async, executed by `tests/test_readme.py` (DEC-066), with full parameter names (`message`,
    `callback_query`, `context`; DEC-081), and the existing README examples renamed to them; the "Not there yet" note and
    the `tgforge` / `tgforge.bot` docstrings updated; public names exported per DEC-033 (`tgforge.utils` and its modules
    imported as attributes, top level unchanged); a test that each automatic convenience (`safe_edits`,
    `auto_answer_callbacks`, `collect_albums`, flood retry, defaults) has its off switch and that switched off the
    requests equal stage 6's (ROADMAP requirement 7); an end-to-end test with public imports only: `Bot` and `AsyncBot`
    with defaults, a keyboard with pagination, an auto-answered callback, a safe edit, an album, a split reply, through
    `run_polling` over scripted `getUpdates` answers. Verified by the tests and `git status` clean after regenerating.
- [x] Stage 8 — agent experience (DEC-115 … DEC-121; ROADMAP "For AI agents"; no docs site, no release).
  - [x] Split stage 8 into items: maintainer decisions recorded in DEC-115 … DEC-121 and ROADMAP.
  - [x] Full parameter names in the docstrings (DEC-081 leftover): the examples and prose of every hand-written module
    (`tgforge.context`, `tgforge.dispatcher`, `tgforge.bot`, `tgforge.router`, `tgforge.state`, `tgforge.utils`, …) and
    the generator's hand-written docstring templates spell handler parameters `message`, `callback_query`,
    `inline_query`, `update`, `error`, `context` (`ctx.state` → `context.state`); regenerate. Code, class names and DEC
    entries unchanged. Verified by a test, next to `tests/test_docstring_calls.py`, that no docstring of a hand-written
    module or of the generated bot members (`Methods`, `handlers.py`) uses `ctx`, `msg`, `cb` or `query` as a bare name
    or handler parameter in a code example (DEC-121: AST `Name` / `arg` nodes only, so `inline_query.query` and `query=`
    stay allowed), the README check of `tests/test_readme.py` moved to the same rule, and the reproducibility test.
  - [x] One regeneration command and generated lists in the docs (DEC-120): `codegen/__main__.py`, run as `uv run
    --group dev python -m codegen`, regenerates every derived artifact from the committed spec, overrides and code,
    without network, in a fixed order: `src/tgforge/_generated/` (the generator, its examples included), then the
    generated blocks of the hand-written docs (in a fresh subprocess, so it reads the regenerated package), and each
    later derived file joins it as its item lands (`llms.txt` / `llms-full.txt`, the guide's blocks). Generated blocks
    are marked in Markdown (`<!-- generated: bot-options -->` … `<!-- /generated -->`; the DEC fixes the syntax) and
    filled from code or spec: the options of `Bot(...)` / `AsyncBot(...)` with defaults and one-line descriptions (from
    the signature and the docstring), the filter arguments per decorator (`KIND_FILTERS`), the named errors with their
    hints, the convenience switches, the shortcuts (name, method called, object taken); the README's lists become such
    blocks, the prose around them stays hand-written. An unknown block name or an unclosed marker fails the command. The
    CI `lint` job's regeneration step becomes `python -m codegen` followed by `git diff --exit-code` and no untracked
    files over the whole repository; the reproducibility test of DEC-021 is generalised to all derived files. A test
    that every public `Bot` / `AsyncBot` option and every filter argument is mentioned in the README or the guide (prose
    or generated block), so a new option cannot be forgotten. The command is documented in the root `AGENTS.md` (Rules:
    "regenerate with `python -m codegen`") and in `docs/dev/ROADMAP.md`. Verified by tests: the command run twice giving
    identical bytes, a stale README block rewritten, an unknown block name failing, the mention test failing for an
    option removed from a fixture README, `tests/test_readme.py` still green, and the CI step.
  - [x] pyright strict over the generated package (DEC-116): `pyright[nodejs]` in the `dev` group (pinned to an exact
    version, DEC-116), a `[tool.pyright]` section in `pyproject.toml` (`strict` over `src/` and, once it exists,
    `examples/`; `pythonVersion = "3.11"`), and every file of `src/tgforge/_generated/` clean under it by generator
    changes only (no `# type: ignore` in generated code unless the DEC entry names the pyright rule and why);
    regenerate. `tests/test_split_flag.py`'s pyright test (DEC-106) runs unconditionally (`uv run pyright`, not `PATH`).
    Verified by a test running pyright on `src/tgforge/_generated/` with zero errors, the DEC-106 test, and the
    reproducibility test.
  - [x] pyright strict over the hand-written code and the public typing contract (DEC-116, DEC-124): every hand-written module of
    `src/tgforge/` clean under the strict config (narrow `Any` where the public surface shows it; the remaining `Any`
    only at the JSON boundary, listed in the DEC entry); `tests/typecheck/` holds snippet files checked by pyright with
    `assert_type`: handler decorators return the function unchanged, `(message)` and `(message, context)` both accepted
    on `Bot` (an `async def` handler on `Bot` stays a runtime `TypeError` at decoration, not a type error: maintainer
    decision in DEC-124), `Context[Bot]` attributes, `bot.state(...)`, `split=True`
    overloads, `bot.download` overloads, `tgforge.utils` return types, `bot.call` returning `Any`. A `typecheck` job in
    `ci.yml` runs pyright on one Python version (`tests/` other than `tests/typecheck/` is not under strict). Verified by a
    test running pyright over `src/` and `tests/typecheck/` with zero errors, and the job in `ci.yml`.
  - [x] `tgforge.testing.MockBot`, calls and answers (DEC-115, DEC-125): `MockBot` / `AsyncMockBot` subclass `Bot` / `AsyncBot`
    (same methods, decorators and options; a fixed fake token, `bot_id` from it) over an in-process fake transport; no
    request ever leaves the process. Every request made through `_call` (generated methods, shortcuts, `call()`,
    conveniences) is recorded in order in `bot.calls` as `Call(method, params)`: `method` the snake_case name
    (`"send_message"`), `params` the params as sent (defaults of DEC-084 applied, `InputFile` kept as the object).
    Answers: `bot.set_answer(method, result)` (a value, or a function of the params) and `bot.set_error(method, error)`
    (an exception class or instance, e.g. `ChatNotFound`), every later call by default, the next call only with
    `once=True` (DEC-115); without one, `True` for methods returning `True`, a synthesized `Message` (chat and text /
    caption from the params, increasing `message_id`) for methods returning `Message`, a `MessageId` for `copy_message`,
    and for any other return type a `LookupError` naming `set_answer`. `get_me()` answers a fixed bot user (username
    `MockBot`), so `commands=` with `@name` and `deep_link` work. Public module `tgforge.testing` with its own `__all__`
    (DEC-033), not imported by `import tgforge` (like `tgforge.state.redis`). Verified by tests for both bots: a call
    recorded with its snake_case name and params, a shortcut recorded as its method, a default `parse_mode` in the
    recorded params, each synthesized answer type, `set_answer` with `once=True` before a standing answer / always / as
    a function, `set_error` raising the named error with its hint, the `LookupError` for an unset answer, `split=True`
    recorded as several calls, and the no-network fixture.
  - [x] `MockBot`: feeding updates (DEC-115, DEC-126): `bot.feed_message(text, *, user_id=…, chat_id=…, chat_type="private", …)`,
    `bot.feed_callback_query(data, *, message=None, user_id=…, …)` building plausible updates (increasing `update_id`, a
    `bot_command` entity for a leading `/command`, as Telegram sends it) and `bot.feed_update(data)` for any update (the
    types of `process_update`, DEC-064); each dispatches through middleware, filters, handlers and conveniences
    (auto-answer, throttling, albums with an injectable clock) in the caller's thread / task and returns when the
    handlers finished (awaited on `AsyncMockBot`). A handler exception with no `on_error` registered is raised out of
    `feed_*` (a test fails loudly); with one it goes to `on_error` as usual. `bot.state(...)` works over the default
    `MemoryStorage`. README section "Testing" (sync and async), executed by `tests/test_readme.py`. Verified by tests
    for both bots: a `/start` handler replying (one recorded `send_message`), a callback query auto-answered, a two-step
    dialog with `context.state`, `commands="start@MockBot"`, a raising handler raising out of `feed_message`, the same
    with `on_error`, a middleware seeing the update, an `UndecodableUpdate` through `feed_update(b"{")`.
  - [x] Exceptions that say what to do: more named errors in `overrides.yaml` with a hint each, for the answers bots
    meet most (the list fixed in a DEC entry, e.g. `PEER_ID_INVALID`, message thread not found, not enough rights to
    send text messages, `BUTTON_URL_INVALID`, file is too big, message can't be forwarded, bots can't send messages to
    bots), each description checked against a recorded answer or the docs; regenerate. The hand-written errors raised at
    registration and call time (`TypeError` / `ValueError` of `filters`, `dispatcher`, `bot`, `utils`, `state`) name the
    argument and the fix (`"on Bot a handler is a plain def; use AsyncBot for async def"`). A misspelt bot attribute
    (`bot.sendMessage`, `bot.reply`) raises `AttributeError` naming the closest member (`"did you mean
    bot.send_message?"`), defined only outside `TYPE_CHECKING` so type checkers still report the typo. Verified by
    tests: each new error class picked from its description, `str(error)` ending in the hint; a table test of common
    mistakes (async handler on `Bot` and the reverse, an unknown `content=`, a 65-byte `data=`, `split=True` with
    MarkdownV2, `bot.sendMessage`, `bot.reply`) asserting the message names the fix; `dir(bot)` unchanged; the
    reproducibility test. (DEC-127)
  - [x] Generated usage examples for every method and shortcut (DEC-119): the generator writes an `Example::` block into
    the docstring of every method and shortcut of `Methods` / `AsyncMethods` (awaited on the async one): one call with
    the required parameters filled by a value table of DEC-119 (names first, then types; structs built from their
    required fields), full parameter names (DEC-081), a ruff-format-clean line. A type no rule covers, or a
    self-referencing struct, fails generation naming the method and parameter, so a new Bot API method gets an example
    or a new rule on the day it appears. Regenerate. Verified by table tests of the value rules, a test executing every
    generated example (sync and async) against `MockBot` / `AsyncMockBot` with each method's answer set by a test helper
    building the smallest valid value of its return type, checking that a generated example made exactly its own call
    and nothing else, `tests/test_docstring_calls.py` over the examples, the uncovered parameter failing generation, and
    the reproducibility test. (DEC-128)
  - [x] Hand-written examples for the common methods and shortcuts (DEC-119): an `examples` section in `overrides.yaml`
    (method or shortcut name → a short code block, several lines allowed, e.g. a keyboard built with
    `tgforge.utils.keyboards` before `send_message`) replacing the generated example; the generator checks each name
    against the spec and the shortcuts, rejects an unknown name and an example that does not call its own method (other
    calls are allowed: send first, then edit), and renders the async variant with `await`. Examples for: `send_message`,
    `send_photo`, `send_document`, `send_media_group`, `edit_message_text`, `delete_message`, `answer_callback_query`,
    `get_chat_member`, `set_my_commands`, `ban_chat_member`, `reply_to`, `answer_to`, `edit_text`, `delete`,
    `answer_callback`, `answer_inline`, `copy`, `forward` (the list in DEC-119 may grow later without a new DEC).
    Regenerate. Verified by the example-execution test of the previous item covering them (each makes its own call,
    among any others) (files for `InputFile("photo.jpg")` created in a temporary directory), schema tests of the new
    section (unknown name, an example not calling its method), and the reproducibility test. (DEC-129)
  - [x] Offline reference `python -m tgforge doc <name>`: `src/tgforge/__main__.py` (stdlib `argparse`), reading the
    installed code only (signatures by `inspect`, docstrings), so it always matches the installed version. `<name>` is a
    method or shortcut (`send_message`, also `sendMessage`), a bot member (`run_polling`, `broadcast`), a type
    (`Message`), an enum alias (`ChatType`), an error (`ChatNotFound`), a decorator (`on_message`, listing its filter
    arguments) or a `tgforge.utils` function (`html.bold`); prints the signature, the full docstring (every parameter
    description and the example) and the docs link, plain text, no colours. An unknown name prints up to five close
    matches and exits 2; `python -m tgforge doc` without a name prints the usage and `BOT_API_VERSION`. No console
    script. DEC entry. Verified by tests calling `main(argv)` with captured output (each kind of name, `sendMessage`
    resolved to `send_message`, a typo's suggestions and exit code 2) and one `subprocess` run of `python -m tgforge doc
    send_message`. (DEC-130)
  - [x] `examples/` and their CI: a harness and the first examples. Each example is one runnable script as a user would
    write it (`bot = Bot(os.environ["BOT_TOKEN"])` at the top, `if __name__ == "__main__": bot.run_polling()` at the
    end, full parameter names, typed handlers). `tests/test_examples.py` imports each example with `tgforge.Bot` /
    `tgforge.AsyncBot` replaced by `MockBot` / `AsyncMockBot` (DEC-115) and drives it with `feed_*`, checking the
    recorded calls; pyright strict covers `examples/` (the `typecheck` job). First examples: `echo.py`,
    `commands_and_keyboard.py` (commands, an inline keyboard, callback queries, a safe edit), `dialog_with_state.py`
    (`context.state` / `context.data`, `SqliteStorage`). Verified by the tests, pyright clean over `examples/`, and a
    test that every file in `examples/` has a test. (DEC-131)
  - [x] More examples: `async_bot.py` (the dialog on `AsyncBot`), `routers/` (a bot split into modules with
    `bot.include`), `media_and_albums.py` (albums, `bot.download`, uploads), `webhook.py` (`run_webhook` and a
    framework-agnostic `process_update` view), `admin_broadcast.py` (`admin_only=`, `bot.broadcast`, `throttle=`,
    `run_in_background`), `inline_mode.py` (`answer_inline`). Verified by `tests/test_examples.py` driving each one and
    pyright clean. (DEC-132)
  - [x] Guide for agents writing bots with tgforge (DEC-117, DEC-133): `src/tgforge/AGENTS.md`, shipped in the wheel, printed by
    `python -m tgforge agents` (into a bot project: `python -m tgforge agents > AGENTS.md`). Content: the mental model
    (one `bot`, `Bot` vs `AsyncBot`, names = Bot API in snake_case, shortcuts on the bot), accepted patterns (handlers
    with filters, `context.state`, keyboards, errors by class, `MockBot` tests), what not to do (no `message.reply()`,
    no aiogram / pyTelegramBotAPI idioms, no `F` filters, no `ctx` / `msg` names, no token in logs, no blocking work in
    an `AsyncBot` handler, `run_in_background` for long work), where to look things up (`python -m tgforge doc`,
    `llms-full.txt`). Every list in it (bot options, filter arguments, named errors, convenience switches, the
    shortcuts) is a generated block of DEC-120 filled by `python -m codegen`; only the explanations are hand-written.
    The repository `AGENTS.md` keeps its role (agents working on tgforge) and points to the guide. Verified by a test
    executing every `python` block of the guide against `MockBot` (like DEC-066), the DEC-081 name check over it, the
    option / filter mention test of DEC-120 now covering the guide, the `agents` command printing the packaged file, the
    built wheel containing it, and `python -m codegen` giving no diff.
  - [x] `llms.txt` and `llms-full.txt` (DEC-118, DEC-134): `codegen/llms.py`, a step of `python -m codegen`
    (DEC-120), writes both to the repository root from the spec, `overrides.yaml`, the README and the guide. `llms.txt`
    in the llmstxt.org format: title, one-paragraph summary, links to the guide, the README sections, `llms-full.txt`
    and `examples/`. `llms-full.txt`: the guide, every README section, then the reference: every method and shortcut as
    a signature with its one-line description, every type with its fields, every named error with its hint, the
    conveniences with their options. Both start with the header line of DEC-118 ("full" = all documentation in one
    file, not the raw spec; full per-parameter descriptions from `python -m tgforge doc <name>`). Deterministic bytes;
    the CI freshness check of DEC-120 covers them. Every list in them comes from the spec or the code. Links point to
    the GitHub repository until the docs site (stage 9). Not in the wheel. Verified by a reproducibility test, a test
    that every spec method, shortcut, type, named error and README section appears in `llms-full.txt`, the header line
    in both files, the size of `llms-full.txt` noted in DEC-118, and `python -m codegen` giving no diff.
  - [x] Stage closure: README ("Built for humans and AI agents" made true: links to the guide, `llms.txt`, the `doc`
    CLI, "Testing" with `MockBot`, `examples/`), the "Not there yet" note and the `tgforge` docstring updated; ROADMAP
    layout lines checked against the code; the repository `AGENTS.md` (its "comes in stage 8" line replaced by a pointer
    to the guide; its `MockBot` rule now real); `tests/test_package.py` covering `tgforge.testing`; an end-to-end test
    with public imports only: a bot written in the guide's style tested with `MockBot` and `AsyncMockBot` (`/start`, a
    keyboard, a callback, a dialog step, a named error from `set_error` reaching `on_error`), the same file pyright
    clean. Verified by the tests, pyright clean, and `git status` clean after `python -m codegen`. (DEC-135)
- [x] Stage 9 — docs site (DEC-136 … DEC-139, DEC-142; ROADMAP stage 9; nothing is published by an agent: deploys are the
  maintainer's, by hand).
  - [x] Download flood retry and `MockBot.set_file` (maintainer decisions of 2026-12-08, DEC-136): `bot.download` on
    `Bot` and `AsyncBot` honours the global flood handling of API calls: a 429 answer to the file GET is waited out
    (`retry_after` from the JSON body, else the `Retry-After` header; capped by `max_retry_after`, at most
    `flood_retries` times, `0` = off) and the download restarted from scratch (`getFile` is already retried; a
    `.part` file is removed as before). `MockBot.set_file(file_id, data)` / `AsyncMockBot.set_file` (a plain method,
    like `set_answer`): `get_file` answers a `File` (`file_size = len(data)`, a fake `file_path`) and
    `bot.download(...)` returns or saves the bytes, with or without `save_to=`; unknown file ids keep the
    `LookupError`. `tests/test_examples.py` uses it instead of patching `tgforge.testing._respond`; the README and
    guide "Testing" sections show it in running code, `tests/typecheck/testing.py` pins its types. Verified by offline
    `httpx.MockTransport` tests on both bots (retry then success, giving up after `flood_retries`, a `retry_after`
    over `max_retry_after` raised at once, the header, no leftover `.part` file), `MockBot` / `AsyncMockBot` tests of
    `set_file`, the README and guide blocks running, pyright strict clean, and `python -m codegen` giving no diff.
  - [x] Split stage 9 into items: maintainer decisions recorded in DEC-137 and DEC-138 and ROADMAP; site sources in
    DEC-139.
  - [x] Site skeleton and its build (DEC-137, DEC-139): a `docs` dependency group in `pyproject.toml` with Zensical
    pinned to an exact version (`uv.lock` the same), not in `dev`, so the test jobs do not install it; a hand-written
    `mkdocs.yml` at the root (`site_name`, `site_url: https://tgforge.riadov.app/`, `repo_url`, `docs_dir: docs/site`,
    `site_dir: build/site`, the theme with a light / dark toggle, built-in search, no external fonts, analytics or
    other third-party requests, English) and its `nav`; `codegen/site.py`, the fourth entry of `STEPS` (`python -m
    codegen.site`), writing `docs/site/index.md` from the README's title, tagline and "Why" (the warning note
    included). Every file under `docs/site/` is written by the step (DEC-139): the step removes a file it did not
    write, so a renamed page leaves nothing behind. Check what the pinned Zensical's strict mode really fails on
    (a broken link, an unknown anchor, a page outside `nav`) and where it writes its output, and record the command and
    the findings in DEC-139; whatever strict mode does not catch, the offline link checker of `tests/test_site.py`
    (next item) is the guard. A `docs` job in `ci.yml` runs that build on one Python version; it only builds, it
    publishes nothing. Verified by `tests/test_site.py`: the
    index page equals its rendering from a fixture README, the step deterministic, a stray file under `docs/site/`
    removed, every `nav` entry of `mkdocs.yml` an existing page and every page in `nav`, the reproducibility test of
    `tests/test_regenerate.py` covering `docs/site/`, and the `docs` job in `ci.yml`.
  - [x] Pages from the README and the guide (DEC-139): the README split at its `##` headings into one page each
    (`calling-the-api.md`, `handling-updates.md`, `conveniences.md`, `testing.md`, `for-ai-agents.md`, …; "Why" stays on
    the index, "License" goes to the index footer), the guide (`src/tgforge/AGENTS.md`) one page `guide.md`, the
    `<!-- generated -->` marker lines dropped and the blocks kept; README-internal links (`#testing`) rewritten to the
    page and anchor that now hold the heading (`testing.md`, `conveniences.md#long-texts`), GitHub links to files that
    become pages (the guide, `llms.txt`) rewritten to the pages. The README and the guide stay the only sources. A
    link checker in `tests/test_site.py` (offline, our own: every relative link of `docs/site/` names an existing
    page, and every `#anchor` a heading or explicit anchor of it, by the rule fixed in DEC-139). Verified by tests:
    every heading and every `python` block of the README and the guide appears once on the site, a README anchor link
    rewritten to its page, an unknown anchor failing the link checker, and the reproducibility test.
  - [x] Reference pages from the docstrings (DEC-139): one page per section of the `# Reference` of `llms-full.txt`
    (DEC-134: Bot API methods, shortcuts, other bot members and decorators, types, enums and other aliases, errors,
    conveniences, other classes and functions), from the same `tgforge.__main__` entries, so the site, `llms-full.txt`
    and `python -m tgforge doc` show the same names, kinds and signatures. Each name is a `### name` heading with the
    explicit anchor `name` (unique over the site), `doc`'s kind line and signature (a `python` block), the whole
    docstring as Markdown (reST literals as code spans, the `Parameters:` list as a list, `Example::` as a `python`
    block, `:meth:` / `:class:` / a backquoted public name as a link to its entry, DEC references dropped), `What to
    do:` for an error, and the Bot API docs link where `doc` prints one. The reST-to-Markdown conversion is shared
    with `codegen/llms.py` (one function, not two). Verified by tests: every spec method and type, shortcut, named
    error and `doc` name has exactly one entry; table tests of the conversion; every `Example::` of a docstring equal
    to the `python` block of its entry; the link checker over the reference (a `:meth:` link resolving); and the
    reproducibility test.
  - [x] Examples pages (DEC-139): `examples/index.md` listing every example with the first line of its docstring (as
    `llms.txt` does, DEC-134), and one page per example (a directory example one page with each of its files, `main.py`
    first, DEC-132) with its docstring as prose and its source byte for byte in a `python` block, and a link to the
    file on GitHub. Verified by tests: every file of `examples/` on a page with its exact source, a new example file in
    a fixture getting a page and the `nav` check failing until it is listed, and the reproducibility test.
  - [x] `llms.txt` and `llms-full.txt` on the site (DEC-118, DEC-139): the step copies both to the site root
    (`docs/site/llms.txt`, `docs/site/llms-full.txt`, served as text at `https://tgforge.riadov.app/llms.txt`), byte
    for byte equal to the root files, which stay where they are. Verified by tests: the copies equal the root files,
    the strict build keeps them at the site root (checked by the `docs` job: `build/site/llms.txt` exists), and the
    reproducibility test.
  - [x] Links move to the site (DEC-130, DEC-134, DEC-137, DEC-139, DEC-140): one `SITE_URL` constant
    (`https://tgforge.riadov.app`, equal to `site_url` of `mkdocs.yml`, checked by a test) used by `codegen/llms.py`
    and `tgforge.__main__`. `python -m tgforge doc` prints the reference anchor on the site for a name that has no Bot
    API link (hand-written bot members, errors, utils, other classes) instead of the repository; `llms.txt` links the
    site pages (the guide, the README pages, the examples, `llms-full.txt` at the site root); the guide's and README's
    "where to look things up" links point to the site. Links to source files (`examples/` on GitHub, `docs/dev/`) stay
    on GitHub. Verified by tests: every `doc` name's link is a Bot API link or `SITE_URL` plus an anchor that exists on
    the generated reference pages, every link of `llms.txt` that starts with `SITE_URL` resolving to a generated page
    or anchor, `tests/test_cli_doc.py` and `tests/test_llms.py` updated, and `python -m codegen` giving no diff.
  - [x] Manual deploy script for the maintainer's VPS (DEC-138): `scripts/deploy_site.py`, stdlib only, run by hand on
    the VPS from the repository checkout (`python3 scripts/deploy_site.py [--ref REF] [--root DIR] [--rollback]`):
    refuses a dirty checkout (`git status --porcelain` not empty); `git fetch --tags origin`, then `git checkout
    --detach` of `--ref` or by default the newest `v*` tag (version order; none → an error asking for `--ref`); a ref
    without `mkdocs.yml` (such as `v0.0.1`, older than the site) is refused with a message naming `--ref main` for the
    first deploy. The build is the strict command of DEC-139 under `uv run --group docs` into `build/site/`, copied into
    `<root>/releases/<commit>.tmp-<pid>/` and renamed to `<root>/releases/<commit>/` only on success; an existing
    complete `releases/<commit>/` is reused without building; a failure removes only its own `.tmp-<pid>` directory,
    never a kept release. The served path `<root>/current` is switched by one small function (`switch_pointer(root,
    release)`: a new symlink renamed over `current` with `os.replace`, atomic). Retention (DEC-138): after a switch only
    the release `current` points to and the one before it are kept; the release `current` points to is never deleted.
    `--rollback` swaps `current` and the previous release (a second `--rollback` swaps back); with no previous release
    it is an error. Idempotent: a ref whose commit is already `current` is reported and left alone. No network beyond
    `git fetch` and `uv`, no secrets, nothing in GitHub. `docs/dev/DEPLOY.md`: the one-time VPS setup (the checkout,
    `uv`, the root directory, the static server and the Cloudflare tunnel pointing at `<root>/current`), the first
    deploy with `--ref main` (or a commit) until a release tag contains the site, rollback. Agents never run the script
    on the VPS. Verified by `tests/test_deploy_site.py`, offline, on every OS: a temporary bare repo as `origin` with
    `v*` tags (one without `mkdocs.yml`), the build replaced by a test hook writing a file and `switch_pointer`
    replaced by a fake pointer (a file holding the release name) in all tests but one: the newest tag chosen, `--ref`
    deploying another, a ref without `mkdocs.yml` refused with `current` unchanged, a dirty checkout refused, a failing
    build leaving `current`, the kept releases and no `.tmp-` directory behind, an existing release reused without a
    build, a second run a no-op, retention after three deploys (two releases left, `current`'s among them), `--rollback`
    twice (back and forth), `--rollback` with no previous release an error, no tag and no `--ref` an error; the real
    `switch_pointer` tested with symlinks, skipped only when an `os.symlink` probe in a temporary directory fails.
  - [x] Stage closure: README ("Not there yet" without the docs site; a "Documentation" link to `SITE_URL` near the
    top), the root `AGENTS.md` (Rules: `docs/site/` is derived, never edited by hand; `mkdocs.yml` is; the deploy
    script is the maintainer's), ROADMAP layout lines (`mkdocs.yml`, `docs/site/`, `codegen/site.py`,
    `scripts/deploy_site.py`, `docs/dev/DEPLOY.md`) checked against the code, the sdist `include` unchanged (the site
    is not in the sdist) and a test that the wheel holds no site file; an end-to-end test on a copy of the repository:
    a stale reference page and a deleted examples page restored by `python -m codegen`, the link checker green over
    the whole site. The maintainer's steps to publish (the VPS setup of `docs/dev/DEPLOY.md`, then the first deploy
    with `--ref main` or a commit, since the only tag `v0.0.1` has no site) listed in the final report, not done.
    Verified by the tests, the `docs` job, and `git status` clean after `python -m codegen`. (DEC-141)
  - [x] Split the site translations and the flag into items (maintainer decisions of 2026-12-09): recorded in DEC-142,
    an exception to DEC-004 for translated site text.
  - [x] Multilingual build skeleton, language switcher and one build command (DEC-142): first settle, offline and with
    evidence, whether the pinned Zensical 0.1.6 builds several languages natively or needs one build per language
    combined into one output. Preliminary evidence (DEC-142): its `config.py` knows `theme.language` and an
    `alternate` icon, `INHERIT`, `exclude_docs` and `not_in_nav`, and `zensical_ui` ships `partials/languages/uk.html`,
    `ru.html` and `partials/alternate.html` (the Material `extra.alternate` selector), but no i18n plugin was found.
    Confirm by building, and record in DEC-142: the build layout (English at `build/site/`, Ukrainian at
    `build/site/uk/`, Russian at `build/site/ru/`; the build order if the English build empties `site_dir`); the
    per-language configuration (hand-written `mkdocs.uk.yml` / `mkdocs.ru.yml` or whatever the engine needs, sharing
    the theme through `INHERIT` if it works; `theme.language`, `site_url` with the language path, translated `nav`
    labels); how the English build ignores `docs/site/uk/` and `docs/site/ru/` (`exclude_docs` or another way); what
    the strict build does with a link from a translated page to an English-only page (`../reference/…` outside
    `docs_dir`, or an absolute `SITE_URL` link) and which form the site uses; what the switcher does on a page that
    exists in one language only (same page or the target language's home); what search covers per language; that the
    theme UI (nav, search, buttons, `<html lang>`) follows the language. The switcher (`extra.alternate`: English `/`,
    Українська `/uk/`, Русский `/ru/`) on every page of every language. One build command for everything (for
    instance `uv run --group docs python scripts/build_site.py`, stdlib, every language strictly, stopping at the first
    failure), used by the `docs` job, by `BUILD_COMMAND` of `scripts/deploy_site.py` (whose build check then requires
    `index.html` of every language, its `LANGUAGES` kept equal to the codegen constant by a test), the `mkdocs.yml`
    header comment and the root `AGENTS.md`; DEPLOY.md's container command keeps working unchanged (one command, the
    image already has `uv`), its text updated. Until the translations exist, `codegen/site.py` writes a stub
    `docs/site/<lang>/index.md` per language (one sentence in the language and a link to the English home). Verified
    by `tests/test_site.py` (the stubs written and deterministic, a stray file under `docs/site/uk/` removed, every
    `nav` entry of every language config an existing page and every page of a language in its `nav`, the `alternate`
    list identical in every config, the link checker over all languages, the reproducibility test),
    `tests/test_deploy_site.py` (`BUILD_COMMAND` equal to the `docs` job's command; a build without
    `build/site/uk/index.html` refused, `current` and the kept releases unchanged), and the `docs` job (the one command,
    `index.html` of every language present, `<html lang="uk">` / `"ru"` in the translated builds, the engine tests
    under `TGFORGE_REQUIRE_ZENSICAL=1` including a broken link in a translated page failing the build).
  - [x] Translation sources, fingerprints and placement (DEC-142): one file per hand-written page and language,
    `docs/i18n/<lang>/<page>` for `index.md` (README title, tagline, "Why", "License"), `calling-the-api.md`,
    `handling-updates.md`, `conveniences.md`, `testing.md`, `for-ai-agents.md`, `package-layout.md`, `versioning.md`
    (README pages) and `guide.md` (`src/tgforge/AGENTS.md`); the reference, examples pages and `llms*.txt` stay
    English only. Each file starts with a fingerprint line of its English source (for instance `<!-- source: guide.md
    sha256:<hex> -->`): the sha256 of the English page text as `codegen/site.py` takes it from the README or the guide,
    before link rewriting, with the bodies of `<!-- generated -->` blocks left out, so a regenerated list (and the
    daily auto-update, stage 10) never makes a translation stale; the exact normalisation recorded in DEC-142. A
    translation keeps the English block markers with an empty body and `codegen/site.py` fills them with the English
    block. `python -m codegen` places each translation at `docs/site/<lang>/<page>` with the marker lines dropped and
    the same link rewriting as English (README anchors to the page that holds the heading, links to English-only pages
    in the form item 1 chose); a page with no translation yet is the English page with a one-line note in the language
    (removed by the closure). Rules checked by `tests/test_i18n.py`, offline, no LLM or network in code or CI: a stale
    fingerprint fails, naming the page and the new fingerprint; every heading of a translation carries an explicit
    anchor (`{ #anchor }`), and the anchors equal the English page's in order (Python-Markdown's default slug drops
    Cyrillic, DEC-139, and equal anchors keep links and the switcher stable); every fenced code block equals the
    English page's in order. Verified by tests: a fixture translation placed with its links rewritten and its block
    filled, a changed English sentence failing the staleness check, a changed generated block not failing it, a
    missing or different anchor and a changed code block failing, the fallback page for a missing translation, the
    link checker over all languages, and the reproducibility test. Also done here (DEC-142): the language switcher
    links the same page in each language (`docs/overrides/partials/alternate.html`), the home on an English-only page.
  - [x] Ukrainian translation of the README pages (DEC-142): `docs/i18n/uk/` for `index.md`, `calling-the-api.md`,
    `handling-updates.md`, `conveniences.md`, `testing.md`, `for-ai-agents.md`, `package-layout.md`, `versioning.md`,
    from the English text as it is, faithful and plain; code blocks, API names, parameters and file names unchanged;
    one term per concept across pages (the chosen terms listed in DEC-142); the `nav` labels of `mkdocs.uk.yml` (or its
    equivalent) translated. Verified by `tests/test_i18n.py` (fingerprints current, anchors and code blocks equal),
    the link checker, no fallback note left on these pages, and the strict build in the `docs` job.
  - [x] Ukrainian translation of the guide (DEC-142): `docs/i18n/uk/guide.md` from `src/tgforge/AGENTS.md`, same rules
    and terms as the README pages. Verified as the item above.
  - [x] Russian translation of the README pages (DEC-142): `docs/i18n/ru/` for the same eight pages, same rules, the
    Russian terms listed in DEC-142, the `nav` labels of the Russian config translated. Verified as the Ukrainian
    README item.
  - [x] Russian translation of the guide (DEC-142): `docs/i18n/ru/guide.md`. Verified as the Ukrainian README item.
  - [x] Ukrainian flag next to the logo (DEC-142): a small flag (blue `#0057B7` over yellow `#FFD700`) beside the site
    logo in the header on every page of every language, subtly waving (a CSS animation of an inline SVG, emoji-sized),
    from a hand-written theme override (`theme.custom_dir`, for instance `docs/overrides/`, outside the derived
    `docs/site/`), shared by every language config: no external request (inline SVG and CSS, no font or image URL),
    `role="img"` with an accessible label in the page's language ("Flag of Ukraine", «Прапор України», «Флаг Украины»),
    static under `prefers-reduced-motion: reduce`, legible in the light and dark palettes; check the engine's own logo
    partial before overriding it and record the override point in DEC-142. Verified by `tests/test_site.py` (the
    override has no `http(s)://`, `url(` or `@import` to anything but `data:`; it has the label, the
    `prefers-reduced-motion` rule and both colours; every language config uses it) and the `docs` job (the flag and its
    label in `index.html` of every language; the strict build green); screenshots in light and dark in the report.
  - [x] Stage closure for the translations (DEC-142): the fallback note removed from `codegen/site.py` and a missing
    translation of a hand-written page made a test failure; the root `AGENTS.md` Rules: changing an English
    hand-written page (README, guide) means updating both translations and their fingerprints in the same commit (the
    test fails otherwise; never machine-translated by code or CI), a new hand-written page gets both translations,
    `docs/i18n/` is the one place in the repository not in English (DEC-004 exception); README (a line that the site is
    also in Ukrainian and Russian), ROADMAP stage 9 and layout lines (`docs/i18n/`, the language configs, the build
    script, the theme override) checked against the code; DEC-142 `active` with its findings. An end-to-end test on a
    copy of the repository: a changed README sentence failing the staleness test until both translations are updated,
    a deleted `docs/site/uk/` page restored by `python -m codegen`, the link checker green over all languages. Verified
    by the tests, the `docs` job, and `git status` clean after `python -m codegen`.
  - [x] Translation terms (maintainer, 2026-12-09; DEC-142 "Terms"): Ukrainian router → «роутер» (headings too, the
    `{ #routers }` anchor kept), download from Telegram → «отримання файлу» (only where «завантаж…» meant that; the
    button's «індикатор завантаження» stays), the limiter → «обмежувач частоти надсилання»; helper → «допоміжна
    функція» / «вспомогательная функция» where it is a function (every one on the pages is), «допоміжний клас» for a
    class; shortcut, defaults, worker and the Latin terms unchanged; the glossary lines updated with the date. English
    unchanged, so the fingerprints stay valid. Verified by `tests/test_i18n.py` and `tests/test_site.py` with the real
    engine, the site build, and a grep of `docs/i18n/` finding no «маршрутизатор», «обмежувач швидкості», download
    «завантаж…», «помічник» or «помощник».
- [x] Stage 10 — auto-update and first generated release.
  - [x] Split stage 10 into items: maintainer decisions of 2026-12-09 recorded in DEC-143.
  - [x] Spec diff as changelog text (DEC-143, DEC-144): `codegen/changelog.py`, `python -m codegen.changelog diff --old <spec>
    --new <spec> [-o FILE]` (bytes in, UTF-8 Markdown with LF out, like DEC-011), on a pure function over two
    `codegen.spec.Spec` values. One line per change, docs names in code spans, docs order, in fixed sections: the
    version line (`Bot API 10.5 → 10.6 (2027-01-15)`, or "docs revised, Bot API 10.5" when the version and date are
    the same); added / removed methods (with the Python name, `sendX` → `bot.send_x`); changed methods (parameter
    added or removed, required flag, parameter type, return type); added / removed types; changed types (field added
    or removed, optional ↔ required, field type, union members, discriminator, `Field.values` added or removed); one
    last line naming the methods and types whose descriptions changed, without the text. No change → an empty
    output and exit 0. Verified by table tests on small inline specs (one per kind of change), the committed spec
    against itself empty, a copy of the committed spec with one added method and one added `Message` field giving an
    exact expected text, a version-only change, and the same bytes on a second run.
  - [x] `CHANGELOG.md` and release notes from it (DEC-143, DEC-145): a root `CHANGELOG.md` (an `## Unreleased` section, then
    `## 0.0.1 — 2026-12-07`, the placeholder), the one source of the auto PR's changes, the GitHub Release notes and
    the file. In `codegen/changelog.py`: `add_unreleased(changelog, block)` (a block appended under `## Unreleased`,
    used by the update item), `python -m codegen.changelog notes VERSION` (prints the section body; a missing or
    empty section, or a version whose `X.Y` is not the version of `spec/bot_api.json` (DEC-002; `0.0.x` exempt), is
    an error) and `python -m codegen.changelog release VERSION [--date D]` (checks DEC-002 numbering: `X.Y` equal to
    the spec version, `Z` = 0 for a new `X.Y`, else the previous `Z` + 1 from the file; `## Unreleased` not empty;
    renames it to `## VERSION — DATE`, opens a new empty `## Unreleased`, sets `project.version` in `pyproject.toml`
    by an exact one-line replacement, and prints the `uv lock` to run next). `CHANGELOG.md` in the sdist `include`
    and a `Changelog` entry in `project.urls`. Verified by tests: `add_unreleased` on an empty and a filled
    `Unreleased`; `notes` on fixture files (section body exact, missing section, wrong `X.Y`); `release` on a copy of
    `pyproject.toml` and a fixture changelog (`10.5.0` first, then `10.5.1`, `10.6.0` after a spec bump, `10.5.2`
    with an empty `Unreleased` refused, a skipped `Z` refused); the sdist list test of `tests/test_site.py` updated.
  - [x] Local update step (DEC-143, DEC-146): `codegen/update.py`, `python -m codegen.update [--html FILE] [--body FILE]`, the
    whole local part of the daily job: fetch the docs page with `codegen.fetch_docs` to a temporary file (or take
    `--html`), parse it with `codegen.parser`; a `DocsParseError` → outcome `parser-failed`, the error written to the
    body file, nothing in the repository changed; a spec equal to `spec/bot_api.json` byte for byte → `unchanged`,
    nothing changed (a page that changed without changing the spec is not committed); otherwise `changed`: the page
    written to `tests/fixtures/bot_api.html`, the spec to `spec/bot_api.json`, `python -m codegen` run, the diff of
    the previous item (committed spec → new spec) added to `CHANGELOG.md` with `add_unreleased` under a
    `### Bot API changes` heading, and the body file written (a title line `Bot API X.Y: <n> changes`, the same
    block byte for byte, a placeholder for the checks). The outcome and the version go to `$GITHUB_OUTPUT` when it is
    set, else to stdout; a network failure of the fetch exits non-zero (the scheduled run fails and GitHub notifies),
    distinct from `parser-failed`. The DEC-012 reference fixture is never touched. The codegen run is injected, so
    the tests stay fast. Verified by offline tests on a temporary copy of the files it touches: the recorded fixture →
    `unchanged` with no file changed; the fixture with one added method section → `changed`, fixture and spec
    written, the codegen hook called once, `CHANGELOG.md` and the body holding the identical block; a page without
    `dev_page_content` → `parser-failed` with the parser's message and no file changed; `$GITHUB_OUTPUT` lines; no
    network (`tests/test_no_network.py` guard).
  - [x] GitHub side of the update (DEC-143, DEC-147): `scripts/update_pr.py` (stdlib, pyright strict), every `git` / `gh` call
    through one injected runner. `changed`: commit as `github-actions[bot]` on the fixed branch `auto/bot-api-update`
    rebuilt from `main`, force-pushed only when the remote branch is absent or all its commits since `main` are the
    bot's; otherwise (someone is working on the PR) it only comments on the PR that a newer docs change exists and
    pushes nothing; then opens the PR (label `bot-api-update`, draft when any check failed) or edits the title and
    body of the open one. `parser-failed`: one open issue with label `bot-api-parser` (created, or commented with the
    new error and the run link). `unchanged` with that issue open: a comment and the issue closed. Labels created
    idempotently (`gh label create --force`). Branch name and labels are module constants. Verified by tests with a
    fake runner recording the calls (new PR, existing PR edited, draft on a failed check, issue created / commented /
    closed, nothing done on `unchanged` without an issue) and with a temporary bare repo as `origin` (a bot-only
    branch force-pushed; a branch with a commit by another author left alone and only commented on).
  - [x] The daily workflow and pinned actions (DEC-143, DEC-148): `.github/workflows/update.yml`, `on: schedule` (daily, an
    off-the-hour minute) and `workflow_dispatch` only; `if: github.repository == 'riadovsystems/tgforge'`;
    top-level `permissions: {}`, the one job `contents: write`, `pull-requests: write`, `issues: write`,
    `actions: write`; a `concurrency` group, not cancelling; `GH_TOKEN: ${{ github.token }}`, no other secret. Steps: checkout,
    setup-uv, `python -m codegen.update`; when `changed`: `ruff format --check`, pytest, pyright and the site build
    (`uv run --group docs python scripts/build_site.py`), each `continue-on-error` with its outcome passed on as an
    environment variable; then `scripts/update_pr.py`, which after pushing the branch dispatches `ci.yml` on it
    (`gh workflow run ci.yml --ref auto/bot-api-update`, the default token, so the PR shows the real CI). No `${{ … }}` expression from an event or step output inside
    a `run:` script (passed through `env:`). Every `uses:` of `ci.yml`, `release.yml` and `update.yml` pinned to a
    full commit SHA with a `# vX.Y.Z` comment. `ci.yml` gains `workflow_dispatch`, because a PR opened with the
    default token triggers no `pull_request` run. Verified by `tests/test_workflows.py` (pyyaml, offline): the
    triggers (`ci.yml` has `workflow_dispatch`), the `if`, the permissions of every workflow and job (`actions:
    write` only in `update.yml`),
    no `pull_request_target` / `workflow_run`, no secret but `github.token`, every `uses:` a 40-hex SHA with a
    version comment, no `${{` inside `run:` of `update.yml`, the module and script names in `run:` existing, the site
    build equal to `BUILD_COMMAND` of `scripts/deploy_site.py`, the branch and labels equal to `scripts/update_pr.py`;
    and by the fake-runner tests of `scripts/update_pr.py` extended: after a push, one `gh workflow run ci.yml --ref
    auto/bot-api-update` call; none when nothing was pushed.
  - [x] Release workflow: GitHub Release and checks (DEC-002, DEC-143, DEC-149): the `build` job of `release.yml` also runs
    `python -m codegen.changelog notes "$GITHUB_REF_NAME"` (the tag through `env`, not `${{ }}`) into `notes.md`
    (so a tag without a `CHANGELOG.md` section or with the wrong `X.Y` fails before publishing) and `twine check
    --strict dist/*` (twine pinned, run with `uvx`), and uploads `notes.md` with `dist/`; `publish` unchanged (Trusted
    Publishing, environment `pypi`, `id-token: write` only there); a third job `github-release` after `publish`, the
    only one with `contents: write`, runs `gh release create "$GITHUB_REF_NAME" --verify-tag --notes-file notes.md
    dist/*`. Verified by `tests/test_workflows.py`: the job order `build` → `publish` → `github-release`, each job's
    permissions, the `notes` command matching the CLI of `codegen.changelog`, the tag never inside `${{ }}` in `run:`,
    and the pinned `uses:`.
  - [x] Maintainer runbook `docs/dev/UPDATING.md` (DEC-143): what the daily job does and its outcomes; the one-time
    GitHub setting ("Allow GitHub Actions to create and approve pull requests"; default workflow permissions stay
    read); keeping the schedule alive: GitHub disables scheduled workflows in a public repository after 60 days
    without activity (how it shows: the job's last run in the Actions tab and GitHub's notice e-mail; re-enable with
    "Enable workflow" there or `gh workflow enable update.yml`; the job does not keep itself alive, which would need
    commits or another token); the ready-to-paste prompt for Claude Desktop (the Code tab, the same Claude Code agent),
    used when the auto PR appears: check out `auto/bot-api-update`, read the PR body and the CI run the job started
    (rerun with `gh workflow run ci.yml --ref auto/bot-api-update` after local commits are pushed), review the
    generated diff;
    per new method or type decide on hand-written examples (`spec/overrides.yaml`), shortcuts and conveniences, error
    hints, guide / README text; keep translations in sync (the root `AGENTS.md` rule, `python -m codegen.site --source
    … -o …`); refresh the DEC-012 reference if it exists for the new version, else report it; the full checks (ruff,
    pytest, pyright, `python -m codegen` without diff, the site build); then the gates. A table of who does what:
    Claude alone: review, local edits and commits on the branch, the checks, drafting `CHANGELOG.md` lines;
    maintainer's OK: every push, marking ready and merging (squash), the release commit (`python -m codegen.changelog
    release X.Y.Z` + `uv lock`), the tag `vX.Y.Z` and its push (publishes to PyPI and creates the GitHub Release),
    the site deploy after the release run is green (`ssh vps`, DEPLOY.md's container command with no `ARGS`, the
    newest tag, DEC-138). A parser-issue section (fix the parser against the recorded page, the issue closes itself on
    the next good run). The root `AGENTS.md` points to it in one line. Verified by `tests/test_updating_doc.py`: every
    module, subcommand, script and workflow named in the runbook exists, the branch and labels equal the script
    constants, the deploy command equal to DEPLOY.md's, the prompt block present and naming every gate, the 60-day
    section present with `gh workflow enable update.yml`.
  - [x] First generated release `X.Y.0` prepared, not published (DEC-002, DEC-143): `X.Y` is the spec version at the
    time (10.5 today). `python -m codegen.changelog release X.Y.0` + `uv lock` on a hand-written `Unreleased` (the
    first generated release: the whole Bot API X.Y, dispatcher, state, conveniences, testing, the docs site);
    classifier `Development Status :: 3 - Alpha`; `project.urls` `Documentation` = `SITE_URL`; the README as PyPI
    shows it: no relative link, and its in-page anchors (`#testing`, `#for-ai-agents`, which PyPI does not resolve)
    pointing to the site pages, with both translations updated (root `AGENTS.md` rule). A dry run: `uv build`, then
    `twine check --strict` on the sdist and wheel (run by hand, output in the report). A "First release" checklist
    in `docs/dev/UPDATING.md`: the PyPI Trusted Publisher (owner, repo, `release.yml`, environment `pypi`) and the
    GitHub environment still match; push `main`; tag `vX.Y.0` and push it; the release run green; the PyPI page and
    the GitHub Release notes checked; `pip install tgforge==X.Y.0` in a fresh venv printing `BOT_API_VERSION`; then
    the site deploy with no `ARGS`. The tag and the upload are the maintainer's; agents never tag or publish.
    Verified by tests: the built wheel's `METADATA` (version, `Description-Content-Type: text/markdown`, the
    description equal to the README, the project URLs, `Requires-Python`, `Requires-Dist`) from an offline `uv build`;
    `project.version` equal in `pyproject.toml`, `uv.lock` and the newest `CHANGELOG.md` section, its `X.Y` equal to
    `BOT_API_VERSION`; `notes X.Y.0` non-empty; every README link absolute; `tests/test_i18n.py` green.
  - [x] Stage closure: README ("Not there yet" without the auto-update) with both translations and fingerprints
    updated; ROADMAP "Updates and releases" (DEC-143: the draft PR on failing checks, `CHANGELOG.md` as the one
    source, the runbook) and layout lines (`codegen/changelog.py`, `codegen/update.py`, `scripts/update_pr.py`,
    `update.yml`, `CHANGELOG.md`, `docs/dev/UPDATING.md`) checked against the code; `docs/dev/DEPLOY.md` "Deploys"
    for the time after the first release; the root `AGENTS.md` Rules (a user-visible hand-written change adds a line
    under `## Unreleased`); DEC-143 `active` with its findings. An end-to-end test on a copy of the repository: the
    recorded page with an added method and an added `Message` field through `python -m codegen.update --html …`
    (the real `python -m codegen`) → spec, `_generated/`, docs blocks and `docs/site/` updated, the `CHANGELOG.md`
    block equal to the body's, `python -m codegen` afterwards without diff; then `scripts/update_pr.py` with the fake
    runner on those outputs. The maintainer's steps (the GitHub setting, the first release checklist) listed in the
    final report, not done. Verified by the tests, CI, and `git status` clean after `python -m codegen`.
    → Done 2026-12-10 (`tests/test_update_end_to_end.py`, DEC-143 findings). The first release `10.5.0` is prepared
    on `main`, not tagged or published: that is the maintainer's (the GitHub setting is already enabled) ("First release" in
    `docs/dev/UPDATING.md`).
- [x] The logo in the colours of the Ukrainian flag instead of the flag beside it (DEC-151, the maintainer's request
  2026-12-10). → Done 2026-12-10.
- [x] The site in Polish at `/pl/` (DEC-153, the maintainer's request 2026-12-11): `mkdocs.pl.yml`, `pl` in
  `LANGUAGES` and the switcher, every hand-written page translated into `docs/i18n/pl/`. → Done 2026-12-11.
- [ ] Stage 11 — pilot bot.
  - [x] Split stage 11 into items: the pilot bot `bots/east_nato_alert_bot` of the stack (the maintainer's choice:
    the least critical of his bots, with real users; migrate it, run it in production, watch it, then migrate the
    others gradually). Survey of 2026-12-10: pyTelegramBotAPI 4.37.1, sync `TeleBot(token, parse_mode="HTML")` with
    its default 2 worker threads and `infinity_polling(timeout=30, long_polling_timeout=25)`, daemon threads of its
    own (collectors, schedule, publishing, `/health` server); 26 Bot API methods over 11 modules; `ApiTelegramException`
    caught at about 30 sites, matched by `error_code` and description text; its own 429 retry in `bot/publish.py`;
    `setMySettings` called through the private `apihelper._make_request`; `/health` fed by wrapping `bot.get_updates`;
    tests (`tests/check_*.py`, run by `dev/tools/run_tests.py`) on `TeleBot` subclasses recording calls, with
    `apihelper._make_request` patched to fail.
  - [x] Stage 11 re-planned (the maintainer's decisions of 2026-12-10/11): before the pilot, tgforge gets a complete
    error catalogue (every error text of the Bot API server, a named class and a hand-written hint each), a
    hand-written example for every method, and a health status with an optional HTTP endpoint; they ship as `10.5.1`,
    and the bot migrates on that release with no workarounds (named errors instead of text matching, the library's
    `/health` instead of the bot's own, 429 left to tgforge's retries; `Unauthorized` / `Conflict` stopping polling and
    Docker's `restart: always` restarting the process is accepted). Order: health first (small, self-contained, the
    pilot needs it), then the catalogue, then the examples, the release, the pilot, the rollout. The two earlier gap
    items (topic errors, a polling hook) are covered by the catalogue and by health. Not an item: the maintainer
    himself adds the bot as an administrator to the 6 NATO chats (ПЛАН_0002 of the bot).
  - [x] Stage 11 re-planned, second round (the maintainer's decisions of 2026-12-11, after the external audit): the
    argument order becomes "the target first, then the content", by names, not by Telegram's required flags, with no
    transition (DEC-161, replacing DEC-051; three items in the audit block); the README becomes a front page with its
    reference on site pages and `llms.txt` a table of contents of per-topic files (DEC-163; replaces the audit items
    "README quick start" and "a middle llms file"); a privacy policy page (DEC-164); and the sync / async runtime
    written once, async, with the sync one generated (DEC-162; a block after the audit fixes, before the error
    catalogue, done before release 10.5.1). DEC-160 is the unmerged item "`AsyncBot` reads uploads off the event loop".
  - [x] Health status (tgforge): a new DEC entry (the next free number) fixing the names by ROADMAP "API rules" and the
    shape, for instance `bot.health(window=…)` on `Bot` and `AsyncBot` (a plain method on both, never awaited)
    returning a frozen struct (`running`: polling is in its loop; `last_poll_at`: wall time of the last successful
    `getUpdates`, `None` before the first; `age`: seconds since it, from a monotonic clock; `healthy`: running and
    `age` within the window). Updated after every answered `getUpdates` of `run_polling`, empty batches included;
    never on a failed or retried one; `running` false after `stop_polling()` or a stop on `Unauthorized` / `Conflict`.
    The default window and its relation to the long-poll `timeout` (a window shorter than `timeout` plus the backoff
    cap would flap) chosen in the DEC; thread-safe on `Bot`. A line under `## Unreleased`. Verified by tests on both
    bots over `httpx.MockTransport` and a fake clock: before polling (not running, `None`), after an empty and a full
    batch (age reset), after failed calls (age growing, unhealthy past the window), after `stop_polling()` and after a
    409 (not running); pyright strict green.
  - [x] Health HTTP endpoint (tgforge): `run_polling(health_port=…)` (host and window parameters as the health DEC
    decides, its security notes added there), off by default (`None`). Serves exactly `GET /health`: 200 with the body
    `ok` and the age, 503 with `stale` and the age (`never` before the first poll); any other path 404, any other
    method 405, no token, no update data, no other routes, no request logging to stdout; a body of a few bytes and a
    short socket timeout. `Bot`: a stdlib `ThreadingHTTPServer` in a daemon thread; `AsyncBot`: `asyncio.start_server`
    in the loop; started before the first `getUpdates` (a port in use raises before polling starts, naming the port),
    shut down when `run_polling` returns or raises. The default host is loopback; binding all interfaces (needed in a
    container) is an explicit argument, and the DEC says why and what it exposes. A line under `## Unreleased`.
    Verified by tests on both bots on `127.0.0.1` port `0` (the `no_network` guard allowing loopback only, or the
    handler driven without a socket, as the DEC decides): 200 / 503 / 404 / 405 bodies and codes, the age moving
    with a fake clock, the server gone after `stop_polling()` and after a 409, no token in any response.
  - [x] Health docs (tgforge): the guide `src/tgforge/AGENTS.md` (health status, the endpoint, a Docker `healthcheck`
    with `python -c "import urllib.request; …"` since slim images have no `curl`, the security note: never publish the
    port, bind all interfaces only inside a container network), the README "Handling updates" section (a short
    paragraph and the same healthcheck), both translations in `docs/i18n/uk/` and `docs/i18n/ru/` with their
    fingerprints (DEC-142), regenerated (`python -m codegen`). Verified by `tests/test_guide.py`,
    `tests/test_readme.py`, `tests/test_i18n.py`, `tests/test_pyright.py` on the snippets, `python -m codegen` without
    diff and the strict site build.
  - [x] Site favicon (tgforge): the browser tab icon is the two-coloured book of the logo (DEC-151) instead of the
    theme's `favicon.png`: an SVG favicon written by the site step (or a hand-written file under `docs/overrides/`,
    whichever keeps `docs/site/` derived), the same book path, top half `#0057B7`, bottom half `#FFD700`, no external
    request, in every language build. A line in DEC-151 ("→" pointer if a new DEC is needed). Verified by
    `tests/test_site.py` (the icon link on every built page of every language, the file's colours, no URL) and the
    strict site build; checked in a browser tab.
  - [x] Remember the chosen site language (tgforge): the maintainer (2026-12-11) — opening `tgforge.riadov.app`
    always shows English even after choosing another language. A new DEC entry (an exception to "no script of our
    own" of the overrides, DEC-139/DEC-142 stay: no third party, no cookie, no analytics — the maintainer rejected
    GA4): a small inline script in the theme override that stores the language picked in the switcher in
    `localStorage` (like the theme's palette), and on an English page, when a stored language is not English and that
    page exists in it (the sitemap or the switcher's own per-page links, DEC-142), replaces the location with it;
    English-only pages (`extra.english_only`) never redirect; picking English clears the choice; nothing happens
    without a stored choice (no redirect by the browser's language). Verified by `tests/test_site.py` (the script in
    every built page, no URL, no `document.cookie`) and a browser check on `build/site/` served locally: pick
    Українська, open `/` → `/uk/`; open `/reference/types/` → stays; pick English → `/` stays English.
  - [x] Site owner and privacy note (tgforge): the maintainer (2026-12-11): the legal details of the publisher, from
    riadov.systems: "Riadov Systems Vladyslav Riadov, ul. Jana Ostroroga 1a/28, 64-100 Leszno, Polska, NIP 6972395549,
    REGON 526790012, support@riadov.systems". A footer line on every page of every language ("© Riadov Systems
    Vladyslav Riadov · support@riadov.systems", the theme's `copyright`, translated per language config) and a short
    hand-written page "About this site" (Impressum: the details above; privacy: no cookies, no analytics, no third
    party requests, `localStorage` only for the theme and the language choice, server logs as kept by the host) in
    English with translations in every site language (DEC-142, DEC-153: fingerprints, `nav` in every config). A DEC
    entry. Verified by `tests/test_site.py`, `tests/test_i18n.py`, `python -m codegen` without diff and the strict
    site build of every language.
  - [x] Error catalogue: sources and pin (tgforge): a new DEC entry (DEC-156) for the catalogue (the sources:
    tdlib/telegram-bot-api `telegram-bot-api/Client.cpp` at a pinned commit, and tdlib/td `td/telegram/*.cpp` at the
    commit that pinned commit's `td` submodule points to, so one pin covers both; the MTProto codes passed through raw, taken from the
    UPPER_CASE error strings the td sources compare against, plus the raw codes already named in `spec/overrides.yaml`).
    A codegen step `codegen/fetch_errors.py` like `fetch_docs.py` (stdlib `urllib`, raw files from GitHub by commit,
    no API token) and a committed pin file (`spec/error_sources.json`: repository, commit, file list with SHA-256);
    the fetched sources are not committed, only what the extractor writes. Tests offline on recorded fixtures (a few
    trimmed source files under `tests/fixtures/error_sources/`). This item also measures the catalogue (texts per file
    and per area, after the inclusion rules of the next item) and re-splits the hint batches below in the same commit
    if one would exceed about 60 hints. Verified by tests of the fetch (a fake opener, the pin's SHA-256 checked, a
    mismatch failing) and the `no_network` guard refusing it in tests.
  - [x] Error catalogue: extraction (tgforge): `codegen/errors_catalogue.py` reads the fetched sources and writes the
    committed `spec/bot_api_errors.json` (sorted, stable): for each error its HTTP code as Client.cpp sends it (td's
    400 default, the codes Client.cpp maps to 403 / 404 / 409 / 429, the `Bad Request: ` / `Forbidden: ` prefixes and
    the lower-cased first letter, DEC-127), its matching pattern (lower-case; for a text built with `PSLICE() << …`
    the stable literal core, too short or too generic cores left out with the reason in the DEC), the sources
    (file:line) and an area (from the source file and function: messages, media/files, chats/members, forum topics,
    payments/stars, stickers, inline/callbacks/web apps, business/gifts/stories, bot settings/webhooks/misc). Texts
    a bot cannot get (user-only paths) excluded only by a rule the DEC states and tests show. The existing 46 named
    errors keep their names and hints: each is matched to its catalogue entry; one without an entry (a raw MTProto
    code) stays as it is. Verified by table tests on the recorded fixtures (each recorded `Status::Error` /
    `fail_query` form → its entry; the DEC-127 source texts all found with their codes) and the extractor run twice
    giving byte-equal JSON. With the real counts, re-check the hint batches below (DEC-156): merge one under about 30
    with its neighbour, split one over about 60, without a new DEC. Done (DEC-157): 1036 entries at 10.5; batch 4
    (forum topics, 23) merged into 3b, 6a/6b (stickers, 41) and 8a/8b (business, 55) merged, 9 (68) split into
    9a/9b, request parsing (246) split into 10a–10e.
  - [x] Audit fixes planned (the maintainer's external audit of 2026-12-11, "this must be fixed too"; planning only):
    every finding checked against the code. Confirmed, an item each below: the write token of `update.yml` visible to
    every step and kept in `.git/config`; `uv run` without `--locked`; the webhook's 200 slots taken by slow connections
    when bound to all interfaces (partly: loopback by default, DEC-065, and a 10 s request deadline); the `AsyncBot`
    upload read in the event loop (`input_file.py:123` from `_Attachments.parts`, `bot.py:488`, built in
    `AsyncBot._call`); the raw `msgspec.ValidationError` of a successful call (`bot.py:1063`); the callback query
    answered twice when a middleware or filter answers it before a handler matches (`dispatcher.py:1925`); a character
    cut of `split=True` inside an emoji sequence (`_split.py`); a re-sent webhook update dispatched again (an album part
    after its album was flushed, `dispatcher.py:572`, and any other update: no `update_id` is remembered); Ctrl+C on
    Windows not seen during polling's backoff (`dispatcher.py:281`, a bare `Event.wait` up to 30 s or `retry_after`;
    the shutdown hang not found in the code); the "already running" check apart from setting the flag
    (`dispatcher.py:1004` against `1477` / `2078`); the "did you mean" hint printed twice (reproduced on 3.15:
    tgforge's own and Python's); the README findings; examples not in the guide's `register(bot)` shape; `llms-full.txt`
    at about 100k tokens (403 KB) against 6.5 KB of `llms.txt`. Not items: the state TTL counted from the last write
    is the documented rule (DEC-071), not a defect; the CHANGELOG language list is in the released `## 10.5.0` section,
    true on its day and never edited (DEC-145), so Polish gets an `## Unreleased` line instead (the README docs item);
    the audit's "seven" low defects are six. Maintainer questions, no item until decided: the positional order of
    required parameters (`send_message(text, chat_id=…)`, DEC-051); splitting `dispatcher.py` / `bot.py` and
    generating one of the sync / async copies from the other; shrinking the README into site-only pages. The fixes ship
    in `10.5.1`, before the error catalogue.
  - [x] Audit: the token of `update.yml` (tgforge): `GH_TOKEN` moved from the job's `env` to the last step only (the PR,
    the issue and the CI dispatch); `actions/checkout` with `persist-credentials: false`, so no step before the last
    finds a token in `.git/config`; the last step gets push access itself (`gh auth setup-git` with the step's
    `GH_TOKEN`, or an equivalent the DEC names). Since the earlier steps run freshly generated code, the last step must
    not run anything they could have changed: `scripts/update_pr.py` copied to `$RUNNER_TEMP` in a step before the
    update and run from there, and `git` called with hooks off (`-c core.hooksPath=/dev/null`, in the script's
    runner). An amendment to DEC-147 / DEC-148 (what each step can reach, the residual risk). Verified by a workflow
    test (`tests/test_workflows.py` or the existing one: `GH_TOKEN` only in the last step's `env`, every checkout with
    `persist-credentials: false`, the script run from the copy), `tests/test_update_pr.py` (the runner's `git` calls
    carry the hooks option; a push in a temporary repository with a pre-push hook that would fail still succeeds), and
    actionlint / the YAML test if there is one.
  - [x] Audit: `uv run --locked` (tgforge): every `uv run` / `uv build` of `ci.yml`, `update.yml` and `release.yml`
    that uses the project resolves from `uv.lock` without changing it (`--locked`, or `UV_LOCKED: "1"` in the
    workflow's `env`, one form everywhere, the DEC says which); `--no-project` calls unchanged; a stale `uv.lock` fails
    CI with uv's message. `docs/dev/UPDATING.md` / `AGENTS.md` mention `uv lock` after a dependency change if they do
    not yet. Verified by a workflow test (no project `uv run` without the lock option) and `uv lock --check` green on
    the current lock.
  - [x] Audit: webhook against slow connections (tgforge): today 200 connections (`_MAX_CONNECTIONS`) each held up to
    the 10 s request deadline plus 1 s linger, so one client refreshing 200 slow connections keeps Telegram out when
    the server is bound to all interfaces without a proxy. Both servers: a cap per client address under the total (at
    least Telegram's `max_connections` limit of 100, so Telegram is never limited by it), a shorter deadline for the
    request line and headers than for the whole request, and one `WARNING` (rate-limited) when the total is full; the
    numbers and why in a DEC amending DEC-065. The README "Webhook" section and the guide say an exposed port belongs
    behind a reverse proxy, with translations and fingerprints (DEC-142, DEC-153). A line under `## Unreleased`.
    Verified by loopback tests on `Bot` and `AsyncBot`: the per-address cap refusing the next connection of one
    address while a connection from a second loopback address (`127.0.0.2` where available, or the check driven
    without a socket) is served; a client sending headers byte by byte dropped at the head deadline; the warning once.
    Done (DEC-159): 150 per address, 5 s for the head, one warning a minute.
  - [x] Audit: `AsyncBot` reads uploads off the event loop (tgforge): the contents of an `InputFile` from a path or a
    file-like object are read in a worker thread (`asyncio.to_thread`) when `AsyncBot` builds a request; `bytes` are
    used as they are; each object still read once and every retry sends the same body (DEC-025); `Bot` unchanged.
    Whole-file reading into memory stays (streaming uploads are not in scope; the DEC says so). A line under
    `## Unreleased`. Verified by tests on `AsyncBot` over `httpx.MockTransport`: a file-like object whose `read()`
    waits on a `threading.Event` while another task of the same loop runs and sets it (the call completes, the loop
    was not blocked), `read()` called from a thread other than the loop's, called once across a retried request, and
    the existing upload tests unchanged; pyright strict green. Done (DEC-160): one `to_thread` call per request for
    all its files, none when every file is `bytes`.
  - [x] Audit: a result that cannot be decoded (tgforge): a new DEC entry. When the Bot API answers `ok` but the
    result does not decode into the method's return type (a type variant newer than this release, as `getUpdates`
    already handles per update, DEC-016 / DEC-044), the bot raises a tgforge error instead of a raw
    `msgspec.ValidationError`: for example `UndecodableResult` in `tgforge.errors`, neither a `TelegramError` nor a
    `TransportError`, with `method`, the result as plain JSON (`raw`, as `bot.call` would return it) and the `msgspec`
    error chained; its hint says the call succeeded on Telegram's side, must not be repeated, and that upgrading
    tgforge or `bot.call(...)` gets the result. So a caller tells the cases apart by class: `TelegramError` — Telegram
    refused, nothing done; `NetworkError` / `TimedOut` — unknown, may have been done; `BadResponse` — no Bot API
    answer; `UndecodableResult` — done, only the answer is unreadable. Everything a successful answer does still
    happens first (the callback query marked answered for `auto_answer_callbacks`, the rate limiter's booking); a
    `split=True` call raises it with the earlier parts sent (DEC-088). Both bots; the guide's errors section and the
    README "Errors" with translations and fingerprints. A line under `## Unreleased`. Verified by tests on both bots
    over `httpx.MockTransport`: a `sendMessage` answer with an unknown `forward_origin` type → `UndecodableResult`
    with the raw result, not retried (one request), `isinstance` false for `TelegramError` / `TransportError`; an
    `answerCallbackQuery` answered that way still counts as answered; `tests/test_i18n.py` green.
    Done (DEC-165): defined in `tgforge.transport`, re-exported from `tgforge.errors`; the outer list of a `getUpdates`
    result too.
  - [x] Audit: callback query answered once (tgforge): with `auto_answer_callbacks=True` a `callback_query` update is
    tracked from the start of its dispatch, before the middleware and filters, and auto-answered only when a handler
    matched and nothing answered it during the update; today tracking starts at the handler match
    (`_expect_answer_of`), so an answer from a middleware or a filter is not seen and the bot answers again (a second
    request and a `WARNING`). DEC-087 / DEC-103 amended. Both bots. A line under `## Unreleased`. Verified by tests on
    both bots on `MockBot` / `AsyncMockBot`: a middleware answering before `call_next()` → one `answerCallbackQuery`;
    a handler answering → one; nobody answering → the auto-answer; an update no handler matches → none.
    Done (DEC-166): `_track_answer` at the start of `_dispatch`, `slot.answer_matched` set by `_handle`; a `func=`
    filter answering tested too.
  - [x] Audit: long texts never cut inside an emoji (tgforge): when `split_text` / `split_html` / `split_entities` cut
    between two characters (no break in the window), the cut moves back to a boundary that is not inside a grapheme
    cluster: never before a combining mark, a variation selector (U+FE0E / U+FE0F), a skin-tone modifier
    (U+1F3FB–U+1F3FF), a ZWJ (U+200D) or the character after one, a tag character (U+E0020–U+E007F) or between the two
    regional indicators of a flag; standard library only (`unicodedata`), the rule listed in DEC-088 / DEC-105. A
    cluster longer than the part is still cut (it cannot fit). A line under `## Unreleased`. Verified by table tests
    in `tests/test_split.py` with the cut forced at each position of a ZWJ family, a flag (two regional indicators),
    a thumbs-up with a skin tone, a heart with U+FE0F, a subdivision flag (tag characters) and `e` + U+0301, on all
    three functions, every part within the limit.
    Done (DEC-167): `_inside_cluster` in `_split.py`; a cut between two flags stays allowed.
  - [x] Audit: a re-sent webhook update is not dispatched again (tgforge): `process_update` and `run_webhook` remember
    the `update_id`s of the last updates taken (a bounded window, its size in the DEC) and skip one seen again with a
    `DEBUG` record; this covers an album part re-sent after its album was flushed (`_Albums.add` keeps a duplicate
    only while the album is held) and any other update Telegram sends again when a 200 was lost. Polling is
    unaffected (the offset already prevents it). A DEC amending DEC-048 / DEC-089. Both bots. A line under
    `## Unreleased`. Verified by tests on both bots: the same update body twice through `process_update` → one handler
    run; an album part re-sent after the album's second → no second album; the window bounded (the oldest id
    forgotten).
    Done (DEC-168): `_SeenUpdates` of 10 000 ids; the mock bots' made-up update ids skip ids already fed.
  - [x] Audit: Ctrl+C on Windows during polling's waits (tgforge): `Bot.run_polling`'s backoff and stall pauses
    (`_polling_wait`, a bare `Event.wait(delay)` up to 30 s or a `retry_after`) wait in steps of `_TICK` like the
    other main-thread waits, so Ctrl+C is seen on Windows within a tick and `stop_polling()` still ends the wait at
    once; every other wait of the main thread in `run_polling` / `run_webhook` checked for the same (the list in the
    DEC); the reported shutdown hang reproduced on Windows or recorded as not found, with what was tried. Verified by
    a unit test (the pause split into ticks with a fake event, ended early by a stop) and a manual Ctrl+C run on
    Windows (a polling bot against an unreachable `base_url`), the result written in the DEC.
    Done (DEC-169): reproduced on Python 3.11 (a 30 s pause held Ctrl+C 27 s; 0.34 s after), not on 3.14 / 3.15; a
    `getUpdates` in progress is not interrupted on Windows on any Python (recorded, not changed).
  - [x] Audit: `run_polling` / `run_webhook` running check is atomic (tgforge): the check "already running" and
    setting the flag happen under one lock on `Bot` (and with no `await` between them on `AsyncBot`), before the
    health server or the webhook port is bound, and the flag is cleared on every exit path. Verified by tests: two
    threads starting `run_polling` on one `Bot` at once (a barrier) → exactly one runs, the other gets the
    `RuntimeError`; the same for two tasks on `AsyncBot` and for polling against the webhook.
  - [x] Audit: the "did you mean" hint once (tgforge): a misspelt bot attribute shows one suggestion, not tgforge's
    plus Python's own (`… did you mean bot.send_message?. Did you mean '.send_message' …`, reproduced on 3.15): the
    DEC-127 hint kept in the message (it also reaches logs, where Python's is absent) and Python's suppressed, or the
    reverse where the message would otherwise be empty of it, as the DEC-127 amendment decides. Verified by a test on
    every Python of the CI matrix: `traceback.format_exception` of `bot.send_mesage` names `send_message` exactly once
    and `str(error)` names it.
    Done (DEC-171): Python 3.12+ (not 3.11) added its own hint; tgforge's stays in the message and Python's is
    suppressed by setting `name` / `obj` of the error to `None`.
  - [x] Argument order, 1 — the rule in the generator (tgforge, DEC-161): `codegen/generator.py` computes every method's
    positional part by DEC-161 (the address part by parameter names, the content part from the method name, the rest
    keyword-only; Telegram's `required` flag never read for it) and the exceptions come from a new `positional:` section
    of `spec/overrides.yaml` (schema and checks in `codegen/overrides.py`: the method and every name exist, no name
    twice, an override equal to the rule's result fails). Not rendered yet: a printer (`python -m codegen.positional`,
    or a flag of the generator, the item decides) lists all 194 methods with their positional names and defaults, and
    the shortcuts' signatures under the rule. Every method reviewed in that list and an override added wherever the rule
    reads badly (contents of several values such as `sendLocation`, `sendVenue`, `sendContact`, `sendPoll`,
    `sendInvoice`, the drafts, the sticker-set methods); the reviewed table pinned by a snapshot in
    `tests/test_positional.py`. DEC-161 amended with the counts (methods by the rule, by override, with no positional
    part) and any refinement of the name lists found in the review. `_generated/` unchanged. Verified by
    `tests/test_positional.py` (the snapshot; rule table tests on small spec snippets: an optional `chat_id` still
    first, `inline_message_id` keyword-only, `message_thread_id` positional only in a forum-topic method,
    `business_connection_id` only without `chat_id` / `user_id`, the trailing-words match longest first),
    `tests/test_overrides.py` (unknown name, a repeat, a redundant override → errors naming them), `python -m codegen`
    without diff.
    Done (DEC-172, DEC-173): 124 methods by the rule (19 with no positional part), 70 by override; `python -m
    codegen.positional -o tests/fixtures/positional.txt` prints the table; a shortcut keeps the method's positional
    names its object does not fill (`forward(message, chat_id)`).
  - [x] Argument order, 2 — rendered, every call site (tgforge, DEC-161): the generator renders the positional part in
    `Methods` / `AsyncMethods` and their `split=` overloads (an optional positional parameter typed `X | None`, with the
    default `None` only when every positional parameter after it has one; a required keyword-only parameter without a
    default), and the shortcuts' signatures (the object, then the content part it does not fill, the rest keyword-only).
    `codegen.update` (DEC-146) fails its check when the positional list of an existing method changes between the
    committed and the new spec, naming the method (`docs/dev/UPDATING.md`: pin the old list by an override in the update
    PR). No shim, no `DeprecationWarning`: every call relying on the old order fixed, found by pyright strict and the
    tests and by a grep for the methods whose list changed: `src/` (the bots' own calls, `testing.py`, `utils/`),
    `tests/`, `examples/`, the hand examples of `spec/overrides.yaml` `examples:`, the code blocks of the README, the
    guide and `docs/pages/`, and the same code blocks in every translation (`docs/i18n/uk|ru|pl/`) with their
    fingerprints (the prose is the next item's). ROADMAP "API rules" 2 and 11 rewritten to DEC-161. One line under `##
    Unreleased` marking the break (positional calls written for 10.5.0 now bind to other parameters). Verified by the
    full suite on both bots, `tests/test_docstring_calls.py` and `tests/test_method_examples.py` (every example bound to
    the new signatures), a case in `tests/typecheck/` run by `tests/test_pyright.py` (`bot.send_message(123, "hi")`,
    `await bot.send_message(123, "hi")` on `AsyncBot`, `bot.edit_message_text("x", 1, 2)`, `bot.edit_message_text("x", inline_message_id="i")`,
    `bot.edit_message_text(inline_message_id="i", text="x")`, `bot.ban_chat_member(1, 2)`, `bot.forward_message(1, 2,
    3)` accepted; `bot.send_message("hi", chat_id=1)` rejected), `tests/test_update.py` (a new `user_id` inserted into a
    method → the check naming it), `tests/test_i18n.py`, `python -m codegen` without diff and the strict site build.
    Done (DEC-174): the keyword-only rest required first; generated examples pass the positional part bare; a
    `positional` output and "positional order" check of the update job.
  - [x] Argument order, 3 — the words (tgforge, DEC-161): every sentence that states the old rule rewritten: the guide
    (`src/tgforge/AGENTS.md`: calling the API, shortcuts, "What not to do"), the README / site page "Calling the API"
    and the shortcuts section, the repository `AGENTS.md`, docstrings and hand-written summaries (`codegen/llms.py`,
    `tgforge.__main__`) found by a grep for "keyword-only", "required parameters", "required first" and "DEC-051"; the
    translations uk / ru / pl translated by hand with their fingerprints (DEC-142, DEC-153). Verified by the grep's
    result in the report (nothing left outside `docs/dev/DECISIONS.md` and the changelog), `tests/test_guide.py`,
    `tests/test_readme.py`, `tests/test_i18n.py`, `python -m codegen` without diff and the strict site build.
    Done: the guide's mental model and "What not to do", the README shortcuts sentence, uk / ru / pl by hand with
    fingerprints; the grep for the old rule finds nothing else outside `docs/dev/DECISIONS.md` and the changelog.
  - [x] Audit: README stale lines and the version (tgforge): "Versioning" (README:934, "Once the generated API lands")
    rewritten for the present; the status note explains the version beside "alpha": `X.Y` is the Bot API version
    (10.5.0 is Bot API 10.5, not a mature 10th release), `Z` tgforge's releases for it, and alpha means the
    hand-written layer may still change; the README checked for other stale tense (a grep for "once", "will", "later",
    "not yet" in the README and the guide, each kept or fixed); an `## Unreleased` line for the Polish site (DEC-153)
    and the other user-visible site changes since `10.5.0` (the released section stays as it is). Translations and
    fingerprints. Verified by `tests/test_readme.py`, `tests/test_i18n.py`, `tests/test_changelog.py`,
    `python -m codegen` without diff and the strict site build.
  - [x] Audit: examples in the guide's shape (tgforge): every script of `examples/` builds its handlers in
    `def register(bot: Bot) -> None` (`AsyncBot` likewise) and creates the bot and runs it under
    `if __name__ == "__main__":`, as the guide's complete bot; `examples/routers/` keeps its routers. The site's
    examples page regenerated. Verified by `tests/test_examples.py` (adapted to call `register` on `MockBot` /
    `AsyncMockBot`, plus a check that each example defines `register` and creates no bot at import), pyright strict
    and `python -m codegen` without diff.
  - [x] Docs size, 1 — the README a front page (tgforge, DEC-163; replaces the audit item "README quick start"): the
    README keeps the title and a short intro, the status note, **Install** (`pip install tgforge`, Python 3.11+, the
    `redis` extra), **A complete bot** (one runnable file of about 10 lines: `import os`, `TOKEN =
    os.environ["BOT_TOKEN"]`, `bot = Bot(TOKEN)`, one handler, `bot.run_polling()`, and how to run it), a short "What's
    in it" list and links (site pages, guide, `llms.txt`, examples, changelog) as absolute site URLs. Its other `##`
    sections (Calling the API, Handling updates, Conveniences, Testing, For AI agents, Package layout, Versioning) move
    unchanged in substance to `docs/pages/<page>.md` under today's page names (site URLs unchanged), each example saying
    once where `TOKEN` and `CHAT_ID` come from; their generated blocks move with them (the targets in
    `codegen/docs.py`); `codegen/site.py` and `codegen/llms.py` read the pages instead of the README's sections; the
    translations keep their text and take the new fingerprint source (`--source <page>.md`); `index.md` and its
    translations rewritten for the front page. DEC-163 amended with anything the move settles (anchors that change, the
    mention test's sources). Verified by `tests/test_readme.py` (the README's bot runs against the mock with `BOT_TOKEN`
    set; the code of every page runs as the README's did), the mention test, `tests/test_site.py` (every page URL of
    10.5.0 still built, in every language), `tests/test_i18n.py`, `tests/test_llms.py`, `python -m codegen` without diff
    and the strict site build; the README under 200 lines.
    Done (DEC-175, DEC-176): the README 98 lines; the seven topic pages in `docs/pages/` byte for byte as the site built
    them, then a line each on `TOKEN` / `CHAT_ID`; every hand-written page links its own anchors only; the Windows
    Ctrl+C delay of the long poll documented in the pages, the guide and `Bot.run_polling` (maintainer, 2026-12-11).
  - [x] Docs size, 2 — `llms.txt` a table of contents of per-topic files (tgforge, DEC-163; replaces the audit item "a
    middle llms file"): the parser records each method's and type's `###` section of the Bot API docs (a new spec field
    with a default, DEC-006; the committed fixture re-parsed, no other change to the spec); `codegen/llms.py` writes
    `llms/<topic>.md` (one per `##` of the guide, one per site page, the reference by subject: methods by docs section,
    shortcuts, types by the group of the first method that returns or takes them and the rest in "types: other", errors,
    conveniences and `tgforge.utils`), each at most 48 KB, a group over the cap split in order; `llms.txt` a table of
    contents of those files (site URLs, one line each saying what is in it) under its header and summary;
    `llms-full.txt` their concatenation in the table's order, its header pointing to the per-topic files first; the site
    publishes `llms/` (`codegen/site.py`); the "For AI agents" page, the guide's "Where to look things up" and the
    README's links updated, with translations and fingerprints; DEC-118 / DEC-134 cross-referenced. Verified by
    `tests/test_llms.py` (every public name in exactly one file; every file under the cap; a fake group over the cap
    split in two; `llms.txt` only link lists and links every file; `llms-full.txt` equal to the concatenation), a parser
    test (the sections of `sendMessage`, `editMessageText`, `sendSticker`, `answerInlineQuery`, `sendInvoice`),
    `tests/test_i18n.py`, `python -m codegen` without diff and the strict site build (`/llms/` files served).
    Done (DEC-177): `Method.section` / `TypeDef.section`; 49 files under `llms/`, the largest 49,084 bytes ("Available
    methods", its types and "Types: other" split in two); errors one file (17 KB); `mkdocs.yml` excludes `/llms/` and
    `scripts/build_site.py` copies it into the build; `llms.txt` ~29 KB with every reference name in its table.
  - [x] Privacy policy page (tgforge, DEC-164): `docs/pages/privacy.md` ("Privacy policy"), the GDPR notice of DEC-164:
    the controller (the details of the about page), the data (access logs: IP address, user agent, time, URL, status and
    size, referrer; no cookies, no analytics, no third-party requests; `localStorage` only for the colour scheme and the
    language, kept in the browser), purpose and legal basis (security and operation, Art. 6(1)(f) GDPR), retention 30
    days (nginx `logrotate`: the setting found in the stack repository's nginx / logrotate configuration and named in
    the report; if it is not there or says otherwise, stop and ask), recipients and processors (Cloudflare; the VPS
    hosting provider named from a committed source, for instance the stack repository's docs or `docs/dev/DEPLOY.md`,
    never guessed: with no source, stop and ask the maintainer), transfers outside the EEA and their safeguard as
    Cloudflare's published terms state them, the rights of Art. 15–21 and the complaint to the Prezes UODO, the contact,
    the version date. `about.md` keeps the publisher and a short privacy summary linking to the page; the footer line of
    `mkdocs.yml` and of each language config gets the "Privacy" link (translated labels of DEC-164); `nav` after "About
    this site" in every language; `docs/i18n/uk|ru|pl/privacy.md` and the changed `about.md` translations by hand with
    fingerprints (DEC-142, DEC-153); a line under `## Unreleased`. The maintainer reviews the text before any deploy.
    Verified by `tests/test_site.py` (the footer line of every config pinned with both links and found once in every
    built page; the page in every language's `nav`), `tests/test_i18n.py`, `python -m codegen` without diff and the
    strict site build. Done: retention from the stack's `docker/logrotate/nginx.conf` (`daily`, `rotate 30`,
    `maxage 30`; the vhost has no `access_log` of its own, so its requests go to `access.log` in `main` format, which
    also logs `X-Forwarded-For`); the VPS provider from the stack's `dev/backup-puller/README.md` ("основна VPS
    (Contabo)"); the transfer safeguards from Cloudflare's DPA 6.4 (Data Privacy Framework, else the EU SCCs).
  - [x] Sync/async, 1 — sans-IO of the dispatcher (tgforge, DEC-162): the logic of `dispatcher.py` that does no I/O
    moves into modules of `src/tgforge/_core/` (the handler registry and the registration checks, filter evaluation
    where it is synchronous, context building, album grouping, the update-id window, the polling offset, backoff and
    batch handling, the skipped-update logging), and `SyncDispatcher` / `AsyncDispatcher` keep only what waits or runs
    handlers. Behaviour unchanged. Verified by the full suite with nothing changed in what it asserts (imports of moved
    private names updated), pyright strict, and the line counts of `dispatcher.py` before and after in the report.
    Done: `dispatcher.py` 2716 → 1771 lines; `_core/`: `log`, `context`, `registry`, `checks`, `albums`, `updates`,
    `receiving` and `dispatcher` (`DispatcherCore`, the former `_Dispatcher`); the logger keeps the name
    `tgforge.dispatcher`; `UndecodableUpdate`, the context slot, the polling waits, the workers and both flavours'
    run / dispatch / timer code stay in `dispatcher.py` for Sync/async, 5 … 7.
  - [x] Sync/async, 2 — sans-IO of the bot core and the servers (tgforge, DEC-162): from `bot.py` into `_core/`:
    building a request and its attachments, the layout and defaults, the timeouts, decoding the envelope and the result,
    the retry decision as a pure function (the answer and the attempt in; result, retry after N s, or raise out), the
    rate limiter's bookkeeping (when the next request may go, given the time) apart from its wait, the download and
    deep-link checks, the broadcast report; from `_webhook_server.py` / `_health_server.py`: head parsing, the answers,
    `Slots`, `client_key`. Behaviour unchanged. Verified by the full suite as above, new table tests of the retry
    decision and the limiter's bookkeeping with given times (no clock, no sleep), pyright strict, the line counts of
    `bot.py` before and after.
    Done: `bot.py` 2080 → 1021 lines, `_webhook_server.py` 575 → 354, `_health_server.py` 299 → 233; `_core/`:
    `bot` (`BotCore`, the former `_BotCore`), `requests`, `defaults`, `splitting`, `answers`, `retry` (`decide`:
    `Result` / `RetryAfter` / raised; `connect_delay`, `flood_delay`, `broadcast_delay` over a `RetryPolicy`),
    `limiter` (`RateLimiter.book(chat_id, now)`; `reserve` reads the clock the bot passes, under the lock, so
    `tgforge.bot._monotonic` stays the patch point), `broadcast`, `downloads`, `deep_links`, `webhook` (head parsing,
    the answer, `Endpoint`, `Slots`, `client_key`, `webhook_options`) and `health` (the answer, the options); the
    loggers keep the names `tgforge.bot` / `tgforge.webhook`; the waits (`_sleep`, `_async_sleep`), `_PartFile`, both
    flavours' `_call` / `_send` / download / broadcast loops and the servers' sockets and deadlines stay for
    Sync/async, 4 and 7. New `tests/test_core_retry.py`, `tests/test_core_limiter.py`.
  - [x] Sync/async, 3 — the rewriter and its first module (tgforge, DEC-162): `codegen/unasync.py` (stdlib `tokenize`;
    drops `async` / `await`, renames by one table, fails on any `asyncio` name left, writes the generated-file header,
    then `ruff format`), ruff pinned to one version in `pyproject.toml` and `uv.lock`; one entry in `STEPS` of
    `codegen/__main__.py` before the docs steps; the primitive pair `src/tgforge/_io/aio.py` / `src/tgforge/_io/sync.py`
    with what the first module needs; as the proof, the state layer's dual code (`StateHandle` / `AsyncStateHandle`,
    `SyncSession` / `AsyncSession`, `SyncKeyLocks` / `AsyncKeyLocks`) hand-written once under `src/tgforge/_async/` and
    generated into `src/tgforge/_sync/`; the repository `AGENTS.md` "Rules" says `_sync/` is derived; DEC-162 amended
    with what the first module taught (the table, the primitives). Verified by `tests/test_unasync.py` (table tests:
    `async def` / `with` / `for`, `await` in expressions and comprehensions, the renames, comments and strings
    untouched, an `asyncio` name left → a failure naming file and line, the same bytes twice), a test that `_io/aio.py`
    and `_io/sync.py` export the same names with matching signatures, the state tests on both bots unchanged, pyright
    strict on `_sync/`, `python -m codegen` without diff (a hand edit to a `_sync/` file undone by it).
    Done (DEC-178): `codegen/unasync.py` (the step after `codegen.generator`; imports re-sorted, then `ruff format`;
    ruff `==0.17.6`); `_io/aio.py` / `_io/sync.py` with `Lock`, `Mutex`, `wait_in_property`; `_async/state.py` holds
    `AsyncKeyLocks`, `AsyncStateHandle`, `AsyncSession` once, `_sync/state.py` generated; `state/_lock.py` gone,
    `state/_session.py` the sans-IO base; hand-written state code (`_handle`, `_lock`, `_session`) 541 → 447 lines with
    `_async/state.py`. New `tests/test_unasync.py`; the codegen end-to-end tests copy `pyproject.toml` and edit a
    `_sync/` file.
  - [x] State limits, 1 — expiry on by default and a record size limit, in the storages (tgforge, the maintainer's
    decisions of 2026-12-11, moved here from the stack's plan 0017 "NEW-17"; on the state code as Sync/async, 3 left
    it: a change to a handle or a session is made in its `_async/` source and regenerated). A new DEC entry (the next
    free number) amending DEC-071 and DEC-080 (an "Amended by" pointer line under each, the old text untouched): every
    built-in storage (`MemoryStorage`, `SqliteStorage`, `RedisStorage`, `AsyncRedisStorage`) expires a key 30 days
    after its last write by default, one constant `DEFAULT_STATE_TTL` in `state/_storage.py`; `ttl=None` given
    explicitly turns expiry off. Consistent across storages on purpose: one meaning of "the default" whatever the
    storage (a bot moved from memory to sqlite to redis keeps its behaviour), and memory and sqlite grow without bound
    too from abandoned dialogs of a long-running bot; state is dialog state, not a user database, so the docs say to
    pass `ttl=None` for state that must live forever (DEC-071's "a dialog would silently disappear" is answered by 30
    days being far beyond any dialog). The constructors' `ttl=` default becomes a private "unset" sentinel (so the
    storage knows the value was not given, for Bot's value in item 2); the `ttl` property and `repr` show the value in
    force. A per-record size limit: `max_record_size=` (bytes, a positive int; `None` off) on every built-in storage,
    default `DEFAULT_MAX_RECORD_SIZE` = 1 MiB (1 048 576), also an unset sentinel, a read-only property. Enforced in
    one place, the record encoder: `dump_record(record, *, max_size)` in `state/_record.py` measures the encoded bytes
    and raises `StateTooLarge` (a new `ValueError` subclass exported by `tgforge.state`, its message giving the key,
    the size, the limit and the way to raise it) before anything is written; handles and sessions pass the limit of
    their bot's storage (`getattr(storage, "max_record_size", DEFAULT_MAX_RECORD_SIZE)`, so a storage of your own gets
    the default; item 2 adds the bot's value). The storages' `set()` stays bytes-only (DEC-082: tgforge owns the
    record), a custom storage stays three methods. Docstrings of the four storages updated (the redis module's usage
    example too); a line under `## Unreleased` (the new defaults as a behaviour change, `StateTooLarge`). Verified by
    the storage conformance suite (`tests/storage_contract.py`: the default ttl is 30 days and expires a key at 30
    days on the patched clock, explicit `ttl=None` never expires, explicit `ttl=` kept; the property and `repr`),
    `tests/test_state_redis.py` on the fake clients (a default write is `SET … PX 2592000000`, `ttl=None` a plain
    `SET`), `tests/test_state_record.py` (a record of exactly the limit is written, one byte more raises
    `StateTooLarge` and nothing reaches the storage, `None` writes any size), and a session and a `bot.state(...)`
    write of an oversized record on both bots raising it (the session's error reaching `on_error`, the stored record
    unchanged).
  - [x] State limits, 2 — the limits on `Bot` / `AsyncBot`, and the Redis docs (tgforge, the DEC entry of State limits,
    1, amended with what this item settles): `Bot(..., state_ttl=, max_state_size=)` and the same on `AsyncBot`,
    keyword-only after `storage=` (names: `state_` / `max_` as the bot's other options, e.g. `max_retry_after`; the
    storage keeps the short `ttl=` / `max_record_size=`), defaults `DEFAULT_STATE_TTL` and `DEFAULT_MAX_RECORD_SIZE`,
    `None` off. Priority "explicit in the storage > on the bot > the default", stated in the docstrings of both bots
    and of every built-in storage: the bot hands its values to the storage at construction through one private hook
    of the built-in storages that fills only the options left unset (the default `MemoryStorage()` the bot makes
    takes them too); a storage shared by two bots with different values for an unset option is a `ValueError` at the
    second bot's construction, naming both values; a storage of your own has no hook: `max_state_size` still applies
    to it (the encoder), its expiry is its own (said in the docstring, no error). The guide's generated parameter
    table picks the two up from the docstrings. Docs: the README "### Storages" (expiry on, 30 days, by default and
    `ttl=None` to turn it off; the size limit and `StateTooLarge`; the two bot options and the priority; Redis: the key
    is `tgforge:<bot id>:<chat id>:<user id>`, the bot id from the token, which never changes, unlike the username;
    `prefix=` replaces only `tgforge:`, the bot id stays; a memory cap for Redis is the server's `maxmemory`, not a
    per-prefix setting, which Redis does not have, and `maxmemory-policy noeviction` is the recommended policy, so a
    full server refuses writes instead of dropping dialogs; when the project's Redis user is restricted by an ACL key
    pattern, the pattern must cover the prefix, e.g. `~tgforge:*`, or `prefix=` set to fit it) and the guide's state
    paragraph, each with its translations `docs/i18n/uk|ru|pl/` (`handling-updates.md`, `guide.md`) by hand and their
    fingerprints (DEC-142, DEC-153); a line under `## Unreleased`. Verified by `tests/test_bot_state.py` table tests on
    both bots (storage explicit wins over the bot, the bot over the default, the default when neither; `None` on the
    bot turns off; the bot's default `MemoryStorage` takes the bot's values; two bots on one storage: same values
    fine, different ones the `ValueError`; a custom storage with `max_state_size` gets `StateTooLarge`), the redis
    fake client's key and `PX` from a bot's write (`tgforge:<bot id>:…`, the bot's `state_ttl`), DEC-031's
    identical-API test, `tests/test_i18n.py`, `python -m codegen` without diff and the strict site build.
  - [x] Sync/async, 4 — the request core (tgforge, DEC-162): the calling side of `_BotCore` (the request with retries
    and flood waits, the rate limiter's wait, uploads, downloads, broadcasts, `close_client`) hand-written once under
    `_async/` and generated for `Bot`; the `_io` pair grows by what it needs; `Bot` and `AsyncBot` assembled from the
    two and the generated mixins, their public names unchanged (DEC-031's identical-API test). Verified by the
    transport, retry, flood, rate-limit, upload, download, broadcast and token-redaction tests on both bots unchanged,
    pyright strict, `python -m codegen` without diff.
    Done (DEC-180): `_async/bot.py` (`AsyncBotBase`, 354 lines) generated into `_sync/bot.py` (`BotBase`); `bot.py`
    1053 → 474 lines (constructors, class docstrings, `state`); hand-written bot runtime 1053 → 889 lines with
    `_async/bot.py` and `_io/files.py` (`PartFile`); `_io` pair + `sleep`, `run_blocking`, `function_result`; the
    limiter's clock `tgforge._core.limiter.monotonic`; the rewriter unwraps `Awaitable[X]` and drops unused imports.
    Tests: only the patch points (`_io.sync.sleep` / `_io.aio.sleep`, `limiter.monotonic`, `_io.files`) and the MRO
    check (`BotBase` / `AsyncBotBase` before `BotCore`) changed; new rewriter rule tests.
  - [x] Sync/async, 5 — the dispatch chain (tgforge, DEC-162): running an update (middleware, filters that may wait,
    handlers, `on_error`, the auto-answer, the context slot and the state locks, albums and their flush, throttling, the
    re-sent update window) hand-written once under `_async/`, the sync one generated. Verified by the dispatch,
    middleware, filter, state, albums, auto-answer, throttle and error-dispatch tests on both bots unchanged, pyright
    strict, `python -m codegen` without diff.
    Done (DEC-181): `_async/dispatch.py` (`AsyncDispatchChain`, 305 lines) generated into `_sync/dispatch.py`
    (`DispatchChain`): `_bot_me` / `_bot_usernames` / `_is_chat_admin`, `process_update`, `_receive`, `_dispatch_parts`,
    `_dispatch`, `_auto_answer`, `_report`, `_run_chain`, `_handle`, the filters' `_passes`; `ContextSlot` to
    `_core/context.py`, `_once` to `_core/registry.py` (`call_next_once`), `sync_passes` gone; `_io` pair +
    `wait_before_property`, `filter_result`. `dispatcher.py` 1766 → 1253 lines (hand-written dispatch runtime 1766 →
    1558 with `_async/dispatch.py`). The album timer, its hand-over and the shutdown flush stay per flavour in
    `dispatcher.py` for Sync/async, 6 (they need its worker primitives). No test changed.
  - [x] Sync/async, 6 — polling, workers and shutdown (tgforge, DEC-162): `run_polling`, its workers (`_WorkerPool` /
    `_AsyncWorkers` behind one `_io` primitive for a bounded set of workers), the album timer with its hand-over and the
    shutdown flush (left by Sync/async, 5, DEC-181), health updates, `stop_polling`, the waits
    in ticks for Ctrl+C on Windows, `run_in_background` and the shutdown order, hand-written once, the sync one
    generated. Verified by the polling, health, background and shutdown tests on both bots unchanged (the tick unit test
    included), pyright strict, `python -m codegen` without diff, and a manual Ctrl+C run of a polling `Bot` on Windows
    noted in the report.
    Done (DEC-182): `_async/receiving.py` (`AsyncReceiver`, 357 lines) generated into `_sync/receiving.py`
    (`Receiver`): `run_polling`, `_poll`, the shutdown (`_flush_albums`, `_cancel_albums`, `_drain`, `_finish`),
    `stop_polling`, the album timer and its hand-over, the background waits; `_io` pair + `Signal`, `pause`,
    `unless_stopped`, `interrupted`, `in_own_task`, `start_health_server`, `Workers`, `Wake`, `Task`, `detach`,
    `Background`; `run_in_background`'s public method and the webhook stay per flavour. `dispatcher.py` 1253 → 436
    lines. Tests: only the patch points moved (`_io.*.pause`, `_io.*.Workers`, `_io.sync._TICK`,
    `_io.sync.HealthServer`; the fixture also wraps `AsyncBot`'s `wait_idle`). Manual Ctrl+C on Windows, 3.11.18:
    0.55 s into a 30 s pause.
  - [x] Sync/async, 7 — the webhook and health servers (tgforge, DEC-162): the serving code of both servers hand-written
    once over `_io` streams (`_io/aio.py` over `asyncio.start_server`, `_io/sync.py` a threaded socket server giving the
    same reader / writer interface), with the DEC-159 limits, both deadlines, TLS and the linger unchanged; the sync one
    generated. Verified by `tests/test_run_webhook.py` and `tests/test_health_server.py` on both bots unchanged
    (loopback, per-address cap, head deadline, the warning, TLS), pyright strict, `python -m codegen` without diff.
    Done (DEC-183): `_async/webhook_server.py` (`listen_webhook`, `serve_connection`) and `_async/health_server.py`
    (`AsyncHealthServer`) generated into `_sync/`; `run_webhook` / `stop_webhook` moved into `AsyncReceiver`; `_io`
    pair + `listen`, `Server`, `Connection` (`start_health_server` gone); `Bot`'s deadlines are socket timeouts in the
    connection's thread (no timer threads). Removed: `_webhook_server.py` (354 lines), `_health_server.py` (233),
    `dispatcher.py` 436 → 231. Tests: only private patch points moved (constants in `_core`, the servers' makers,
    `Bot`'s in-memory exchange over a socket pair).
  - [x] Sync/async, 8 — the split's end (tgforge, DEC-162): what is left of `bot.py` and `dispatcher.py` split into
    cohesive modules (no hand-written runtime module over about 800 lines; `testing.py`'s mock cores on the same pattern
    if they still differ), a test listing the only hand-written parallel code allowed (`_io/aio.py` / `_io/sync.py`);
    the "Package layout" page and the repository `AGENTS.md` updated where they name modules, with translations and
    fingerprints; DEC-162 amended with the final module map. Verified by the full suite, pyright strict, `python -m
    codegen` without diff, `tests/test_i18n.py`, and a table in the report of the modules with their line counts before
    and after and the lines of runtime code written twice (none outside `_io/`).
    Done (DEC-184): `testing.py` 862 → 172 (`_core/mock.py` `MockCore`, `_async/mock.py` `AsyncMockBase` /
    `AsyncFakeTransport` generated into `_sync/`); `state/redis.py` 228 → 116 (`state/_redis.py` `RedisCore`,
    `_async/redis.py` the commands); `bot.state` into `AsyncBotBase`; `tests/test_parallel_code.py` (41 twin groups,
    593 lines, outside `_io` before stage 11; none now). `bot.py` 2085 → 442, `dispatcher.py` 2716 → 231 since 7f4cb2c;
    the largest hand-written module `_io/sync.py` (746). The "Package layout" page names public modules only: unchanged.
  - [x] Error catalogue: named classes (tgforge): the generator reads `spec/bot_api_errors.json` and makes a class for
    every entry that has a hint (naming rules in the DEC: CamelCase from the MTProto code or from the text's words,
    stopwords and placeholders dropped, a length cap; collisions within a code, across codes, with the module's own
    names and with Bot API types resolved by fixed rules, e.g. an `Error` suffix, never by file order; the 46 hand
    names win). Hints live in `spec/overrides.yaml` `errors:` (the schema extended so an entry names its catalogue
    entry instead of repeating the pattern; DEC-020 checks kept). An entry without a hint gets no class yet and is
    counted in the codegen output; the lookup rows stay longest-pattern-first. The README errors table generated from
    the classes. A line under `## Unreleased`. Verified by `tests/test_errors.py` / `tests/test_error_hints.py` /
    `tests/test_overrides.py` table tests (names, collisions, the 46 unchanged, `error_for` on every source text),
    `python -m codegen` without diff. Done (DEC-185): 1036 entries, 92 matched by the 38 hand-named errors (no class
    of their own), 944 named and waiting for a hint.
  - [x] Privacy page: the maintainer's answers (tgforge, DEC-164): the maintainer (2026-12-12): the VPS (Contabo) data
    centre is in Germany; a data processing agreement (Art. 28 GDPR) with Contabo is concluded; Cloudflare sets no
    cookies on the site (Bot Fight Mode, AI Labyrinth and Precursor off, no custom security rules, only the always-on
    managed ruleset; no `Set-Cookie` in the response headers of `/`, `/uk/`, `/llms.txt`). `docs/pages/privacy.md`
    states these (the server's location, the processor under a DPA, no cookies from the site or from Cloudflare),
    nothing else invented (no city, no DPA date); `docs/i18n/uk|ru|pl/privacy.md` by hand with fingerprints. Verified
    by `tests/test_site.py` (the new statements pinned), `tests/test_i18n.py`, `python -m codegen` without diff, the
    strict site build and the full suite. Done: three sentences of the page changed; no DEC (none recorded these as
    open) and no `CHANGELOG.md` line (the privacy page is already an unreleased line).
  - [x] Error catalogue in the daily job (tgforge): `codegen.update` (DEC-146) also checks the pinned sources: the
    newest commit of tdlib/telegram-bot-api's default branch; a new commit moves the pin, re-extracts, and a changed
    catalogue is part of the same PR (a `### Bot API changes` line per added or removed error text, DEC-144 style);
    a fetch failure of the sources fails the run like the docs fetch. `update.yml`, `scripts/update_pr.py` unchanged
    unless needed. `docs/dev/UPDATING.md` (the prompt's step 3: every new error text needs a hand-written hint,
    every new method a hand-written example; the codegen check fails until they exist). A new catalogue entry that
    collides with an existing class name leaves every existing name unchanged (the newcomer takes the longer name,
    DEC-185 rule 6); a kept name that would change or disappear (a removed entry, a new Bot API type of that name)
    fails `python -m codegen`: the PR is still opened as a draft with that failing check (DEC-146). Verified by
    `tests/test_update.py` / `tests/test_update_end_to_end.py` on recorded sources (unchanged pin → no change; a new
    error text → the catalogue, the body line and a failing codegen check; a new entry colliding with a hinted class
    → the existing names unchanged; a removed hinted entry → a draft PR with the failing codegen check), `tests/test_updating_doc.py`.
    Done (DEC-186): `codegen.update` asks for the newest commit (`fetch_errors.latest_commit`), and on a newer one
    moves the pin and re-extracts (`errors_catalogue.extract`) before writing anything; `Error sources:` / `Added
    errors:` / `Removed errors:` after the spec diff in the one block. A new error text fails `python -m codegen`
    through `spec/error_hints_pending.txt` (the 944 entries waiting for a hint; it only shrinks: each hint batch
    removes its lines, "Error catalogue complete" deletes it). `update.yml` and `scripts/update_pr.py` unchanged;
    tests on the recorded sources served by `tests/fake_github.py`.
  - [x] Error hints, batch 1a — messages (163 entries in all, about 54 a batch): sending and formatting (text,
    entities and parse modes, reply parameters, send options, link previews, protected content): a hand-written hint for every catalogue entry of the area (what
    it means and how to fix it, from the source context; no generic text), so each gets its class; a line under
    `## Unreleased`. Verified by `tests/test_error_hints.py` (every new class raised by `error_for` on its source text,
    its hint in `str(error)`, hints unique across all errors and none a stock phrase) and `python -m codegen` without
    diff. Batch sizes from the real counts of `spec/bot_api_errors.json` (DEC-157, the entries of an area split by
    subject): none over about 60 hints. The entries of a batch are the catalogue entries of its area (the `area` field)
    on its subjects.
  - [x] Error hints, batch 1b — messages: editing, deleting, forwarding and copying, as batch 1a. Verified the same way.
  - [x] Errors table: hand-named errors only (tgforge) — the `## Errors` table of the guide (`src/tgforge/AGENTS.md`)
    and of `docs/pages/handling-updates.md` (the `errors` block of `codegen/docs.py`) is about 35.8 KB with 126 rows
    after batch 1b, and DEC-177's cap of 48 KB a `##` section would fail `python -m codegen` during batch 1c: the
    tables list only the 38 hand-named errors (no `entry`), and one line after them points to the generated errors
    reference (`reference/errors.md`, `llms/reference-errors*.md`, which already splits like any group) for the classes
    from the catalogue. A new DEC, with a pointer line in DEC-177 / DEC-185 as relevant. Verified by a test that the
    section stays under the cap with every pending entry hinted (simulated hints), `python -m codegen` regenerating
    `llms/` and the site without a second diff, and the translations unaffected (a generated block).
  - [x] Error hints, batch 1c — messages: polls, checklists, reactions, drafts, rich messages, suggested posts, as
    batch 1a. Verified the same way. Done: 57 hints, the last pending entries of area "messages"; none nested (the
    only wrapper, `CantParseEntities`, wraps none of them).
  - [x] Error hints, batch 2a — media and files (150 in all, about 50 a batch): uploads (`InputFile`, files by URL,
    sizes and formats), as batch 1a. Verified the same way. Done: 51 hints (135 entries of the area were pending):
    empty media files, local files of the upload (file:// paths of a local Bot API server), upload parts and
    failures, file generation (tdlib only), files by URL (`InvalidFileHttpUrlSpecified` a wrapper, DEC-187, nothing
    nested yet), photo sizes and extensions, audio title and performer, video note length, captions, voice and video
    note privacy. The 84 left are split between 2b (41) and 2c (43) below.
  - [x] Error hints, batch 2b — media and files: `file_id` and `getFile` (file identifiers, file references,
    downloads, merging, remote file identifiers), and chat and profile photos (`set_chat_photo`, profile photo
    identifiers, `main_frame_timestamp`, the photo limit of `get_user_profile_photos`), as batch 1a. Verified the same
    way. Done: 41 hints, with `FailedToFindAnimation` (saved GIFs, user accounts only);
    `WrongRemoteFileIdentifierSpecified` the third wrapper, its two "…: can't unserialize it" entries nested under it
    with their own pattern as their one row (DEC-187); `NewProfilePhotoMustBeNonEmpty` takes its text from
    `PhotoMustBeNonEmpty`. "limit must be non-negative" is not `get_user_profile_photos`' (that one is "parameter
    limit must be positive", area "chats and members"): Star transactions, gifts and one more list of UserManager;
    `LimitMustBeNonNegative` takes the unhinted "parameter limit must be non-negative" until batch 3a hints that, so
    batch 3a must land before the next release (DEC-185). The 43 left of the area are batch 2c's.
  - [x] Error hints, batch 2c — media and files: albums, paid media, thumbnails and covers (and the audio cover's
    title and performer), locations and live locations (their edits too), venues, contacts, and the rest of the area:
    poll media, dice, editing media, self-destructing media, video start timestamps, as batch 1a. Verified the same
    way. Done: 43 hints, the last pending entries of area "media and files"; none nested (no wrapper wraps a td text
    of them). tdlib drops a thumbnail it can't use and makes audio covers for user accounts only, so the thumbnail
    and cover texts are hinted as seen only from a modified Bot API server. `TitleMustBeEncodedInUtf8` (the audio
    cover's title) takes the unhinted "invoice title …" and "shipping option title must be encoded in UTF-8" until
    batch 5 hints them, so batch 5 must land before the next release (DEC-185).
  - [x] Error hints, batch 3a — chats and members (180) with forum topics (23; about 51 a batch): chat identifiers
    and lookup (migrated, deleted, inaccessible chats), users, as batch 1a. Verified the same way. It also hints
    "parameter limit must be non-negative" (DialogParticipantManager, StickersManager), and must land before the next
    release: until then the unreleased `LimitMustBeNonNegative` (batch 2b) takes that text, and a class of its own
    after a release would narrow `except LimitMustBeNonNegative` (DEC-185). Done: 53 hints (141 entries of area
    "chats and members" and 19 of "forum topics" were pending): chat ids (`chat_id`, `sender_chat_id`, basic group,
    supergroup and user ids), unknown and inaccessible chats and users, the from and to chats of forwards and copies,
    deactivated, deleted and upgraded groups, the MTProto `CHANNEL_…` / `USER_…` codes of the area, members and the
    member and administrator lists, message identifiers, the limits and offsets of lists
    (`ParameterLimitMustBeNonNegative` takes its text from `LimitMustBeNonNegative`); none nested. `WrongMessageIdentifier` takes the unhinted "wrong
    message identifier specified" (area "business, gifts and stories") until batch 8 hints it. The 107 left: 3b (44),
    3c (40), 3d (23) below.
  - [x] Error hints, batch 3b — chats: chat settings (title, description, photo, permissions, slow mode, profile tabs,
    welcome messages, hidden members, aggressive anti-spam, auto-delete time) and pins, and the forum topics (area
    `forum topics`, 19 left, the topic errors the pilot matches by text today among them; batch 4 merged here,
    DEC-157), as batch 1a. Verified the same way. Done: 44 hints, 25 of area "chats and members" (chat title,
    description and permissions, `CHAT_NOT_MODIFIED`, the settings no Bot API method changes: available reactions,
    auto-delete time, hidden members, aggressive anti-spam, welcome messages, profile tabs; pins) and the 19 of area
    "forum topics", which is done (forum topics, message threads, the topics of channel direct messages chats, Saved
    Messages topics); none nested. No photo or slow mode entry was pending. `NameMustBeNonEmpty` (topic names) takes
    the unhinted "sticker set name …" (batch 6) and "game short name must be non-empty" (batch 9b),
    `TitleMustBeNonEmpty` (chat titles) the unhinted "sticker set title …" (batch 6) and "shippingOption title must be
    non-empty" (batch 10d), so those batches must land before the next release (DEC-185). The 63 left of area "chats
    and members": 3c (40), 3d (23) below.
  - [x] Error hints, batch 3c — members: rights, promotions, administrators, owners, custom titles and tags, chats as
    members; and the rest of area "chats and members": what a chat type can't take (polls, checklists, chat actions,
    self-destructing messages), chat history deletion, local messages (tdlib only), `CHAT_FORWARDS_RESTRICTED`,
    `CHAT_GUEST_SEND_FORBIDDEN`, "group send failed", "there are no messages to send", "invalid message content
    type", "at least one chat type must be allowed" (about 40), as batch 1a. Verified the same way. Done: 40 hints of
    area "chats and members": promotions (self, chats, basic groups, the chat owner), custom titles (`CUSTOM_TITLE_…`),
    member statuses and tags in private chats and basic groups, posting rights in channels,
    `CHAT_FORWARDS_RESTRICTED`, `CHAT_GUEST_SEND_FORBIDDEN`, polls, checklists and chat actions by chat type, albums
    ("group send failed", "there are no messages to send", "invalid message content type"), "at least one chat type
    must be allowed", chat history deletion and local messages (both seen only from a modified Bot API server); none
    nested. The 23 left of area "chats and members" are 3d's below.
  - [x] Error hints, batch 3d — members: restrictions and bans, leaving and joining, invite links, join requests,
    `USER_PRIVACY_RESTRICTED`, boosts, as batch 1a. Verified the same way. Done: the 23 left of area "chats and
    members", which is done: bans and restrictions (private chats, basic groups, the bot itself, sender chats,
    channel direct messages chats), leaving private and channel direct messages chats, adding and joining (seen only
    from a modified Bot API server, but `USER_PRIVACY_RESTRICTED`), invite links, subscription pricing and join
    requests; none nested. The one boost entry, `BOOSTS_REQUIRED`, is of area "business, gifts and stories" (stories),
    left to batch 8.
  - [x] Error hints, batch 5 — payments and Stars (41; invoices, shipping, pre-checkout, refunds, subscriptions), as
    batch 1a. Verified the same way. It hints "invoice title must be encoded in UTF-8" and "shipping option title
    must be encoded in UTF-8", and must land before the next release: until then the unreleased
    `TitleMustBeEncodedInUtf8` (batch 2c) takes those texts, and a class of their own after a release would narrow
    `except TitleMustBeEncodedInUtf8` (DEC-185). Done: the 39 pending of area "payments and stars", which is done (the
    other 2, "not enough rights to send invoice messages / paid media to the chat", are covered by the hand-named
    `NotEnoughRightsToSend`): invoices (`send_invoice`, `create_invoice_link`, `InputInvoiceMessageContent`), prices,
    tips, shipping options, addresses (user-only: seen only from a modified Bot API server), paid media, the TON price
    of suggested posts and the Stars balance checks (seen only from a modified Bot API server); none nested. The
    invoice and shipping option titles now raise their own classes, and "paid media must be non-empty" its own
    `PaidMediaMustBeNonEmpty` instead of the unreleased `MediaMustBeNonEmpty` (batch 1c), before any release. No
    entry of the area was about pre-checkout queries, refunds or subscriptions. Checked against telegram-bot-api
    5df614c and tdlib f10611e.
  - [x] Error hints, batch 6 — stickers (41; 6a and 6b merged, DEC-157): sticker sets (create, add, delete, reorder,
    set thumbnails and titles), sticker files and formats, emoji and custom emoji, as batch 1a. Verified the same way.
    It hints "sticker set name must be non-empty" and "sticker set title must be non-empty", and must land before the
    next release: until then the unreleased `NameMustBeNonEmpty` and `TitleMustBeNonEmpty` (batch 3b) take those
    texts, and a class of their own after a release would narrow `except NameMustBeNonEmpty` / `except
    TitleMustBeNonEmpty` (DEC-185). Done: 38 hints of
    the 39 pending of area "stickers" (the other 2 are covered by the hand-named `NotEnoughRights` and
    `NotEnoughRightsToSend`): set names and titles, `PACK_SHORT_NAME_*`, `STICKERSET_INVALID`, group sticker sets,
    thumbnails, `InputSticker` checks, sticker emoji, formats and uploads, sticker file identifiers and positions,
    custom emoji lookups, emoji stickers in messages; seen only from a modified Bot API server: an empty
    `InputSticker`, old sticker or sticker message, a channel's group sticker set, and chat photos made from a sticker
    (`StickerPhotoSize`), trending sticker sets and animated emoji clicks (user-only); none nested.
    "can't upload sticker file: wrong file type" now raises its own class instead of the unreleased `WrongFileType`
    (batch 2a). Left: "sticker not found", which a bot gets only wrapped ("Can't parse sticker: …", "Can't parse
    InputSticker: …", Client.cpp's `get_new_sticker`; its bare text comes from chat photos made from a sticker, never
    sent by the Bot API server): batch 10b hints it with those wrappers. Checked against telegram-bot-api 5df614c and
    tdlib f10611e.
  - [x] Error hints, batch 7a — inline mode and prepared messages (area `inline, callbacks and web apps`, 69 in all),
    as batch 1a. Verified the same way. Done: 33 hints of the 66 pending of the area (the other 3 are covered by
    hand-named errors): inline query results (their count, file_id and URL checks, MIME types, contacts, rich
    messages), the `InlineQueryResultsButton` of `answer_inline_query` (`start_parameter`, the Web App URL), inline
    message identifiers and the edits of inline messages, `"strings must be encoded in UTF-8"`, and widgets
    (`send_widget`, `send_shared_widget`, `edit_shared_widget_data`, `edit_message_widget_data`, the widget input
    message contents, taken here as the texts of inline results and messages they are); seen only from a modified Bot
    API server: null results, contents and locations, unallowed content kinds, animation MIME types, widget sizes, and
    the kind of a button of `answer_inline_query` or of an inline keyboard; none nested. "inline keyboard button type
    must be non-empty" (a keyboard text) is taken with "button type must be non-empty", which it contains, so neither
    class narrows the other later. The 33 left of the area are 7b's below. Checked against telegram-bot-api 5df614c
    and tdlib f10611e.
  - [x] Error hints, batch 7b — callback queries, reply and inline keyboards and their buttons, web apps, as batch
    1a. Verified the same way. Done: 32 hints of the 33 left of area "inline, callbacks and web apps":
    `BOT_APP_INVALID` (a Mini App short name, looked up by user accounts only), ephemeral replies to callback queries
    with `business_connection_id`, the inline keyboard button texts (their url, `login_url` and `web_app` URL checks,
    links to a user in them, their UTF-8 and non-empty checks, switch-inline buttons in a channel), the reply keyboard
    buttons (their text, the `web_app` URL, what can be requested in private chats only), "inline keyboard expected",
    and "button row must be non-empty" (`InputRichBlockButtons`); seen only from a modified Bot API server:
    `CallbackWithPassword` buttons, the target chat of switch-inline buttons, the bot user id of login URL buttons and
    forcing quiz and regular polls at once; none nested. The buttons of a rich message (`RichMessageButton`) go
    through tdlib's inline keyboard button checks too. "inline keyboard button …" takes no real text: tdlib's form
    starts with "URL" and the hand-named `ButtonUrlInvalid` keeps it. The unreleased `TextMustBeEncodedInUtf8` and
    `TextMustBeNonEmpty` (batch 1a) no longer take the button texts that contain them. Left: "invalid user_id
    specified", which a bot gets only wrapped ("Can't parse BotCommandScope: …", a `chat_member` scope's user_id; the
    td text of an `inlineKeyboardButtonTypeUser` is never sent by the Bot API server): batch 10b hints it with that
    wrapper. Checked against telegram-bot-api 5df614c and tdlib f10611e.
  - [x] Error hints, batch 8 — business accounts and business messages, gifts, stories, verification (55; 8a and 8b
    merged, DEC-157), as batch 1a. Verified the same way. It hints "wrong message identifier specified", and must
    land before the next release: until then the unreleased `WrongMessageIdentifier` (batch 3a) takes that text, and
    a class of its own after a release would narrow `except WrongMessageIdentifier` (DEC-185). Done: the 52 pending
    of area "business, gifts and stories", which is done (the other 3 are covered by the hand-named
    `NotEnoughRights`, `NotEnoughRightsToSend` and `MessageCantBeForwarded`): business connections and the chats of
    business messages, forwards, copies and widgets refused as business (`business_connection_id`, which those
    methods don't document), `set_business_account_username`, `transfer_business_account_stars`, gift identifiers
    and the upgrade and transfer prices, `FORM_SUBMIT_DUPLICATE`, `get_unique_gift`, the story content, active period
    and identifiers of `post_story`, `repost_story`, `edit_story` and `delete_story`, `STORIES_TOO_MUCH`,
    `STORY_NOT_MODIFIED`, the XTR price of suggested posts; seen only from a modified Bot API server: story music,
    albums, empty content, web files, story messages, yet-unsent story and message ids, more than 100 business
    messages to delete, an empty connection identifier; no Bot API method known to cause them: the user-only paths
    (story viewers, reposts and deletions as a user, the Stars balance checks of users and paid messages),
    `BOOSTS_REQUIRED`; none nested. "wrong message identifier specified" now raises its own class instead of the
    unreleased `WrongMessageIdentifier`, before any release. No entry of the area was about verification.
    telegram-bot-api reads repost_story's story id from `story_id`, not the documented `from_story_id`: the hint of
    "invalid story to repost specified" says so. Checked against telegram-bot-api 5df614c and tdlib f10611e.
  - [x] Error hints, batch 9a — the rest (area `bot settings, webhooks and misc`, 68 in all): bot settings, commands,
    menu button, webhooks, `getUpdates`, as batch 1a. Verified the same way. Done: 30 of the area's 66 pending (the
    other 2 are covered by the hand-named `TerminatedByOtherGetUpdates` and `NotEnoughRightsToSend`):
    `set_my_settings` (the share denominator), the language code of the `…MyCommands`, `…MyName`, `…MyDescription`
    and `…MyShortDescription` methods, the command scopes and the `BotCommand` texts of `set_my_commands`, the
    `MenuButtonWebApp` of `set_chat_menu_button`, `remove_user_verification` / `remove_chat_verification` with an id
    the bot has never met, `set_webhook` (url, secret_token, certificate size), "terminated by setWebhook request"
    (409) and "method not found" (404); seen only from a modified Bot API server: an empty bot setting or callback
    query mode, another bot's user id; never from the Bot API: the media preview texts (user-only, CHECK_IS_USER),
    "the bot can't be edited" (user accounts only) and `RIGHTS_NOT_MODIFIED` (tdlib answers it with success); none
    nested. The menu button texts now raise their own classes instead of the unreleased `TextMustBeEncodedInUtf8` /
    `TextMustBeNonEmpty` (batch 1a), before any release. Checked against telegram-bot-api 5df614c and tdlib f10611e.
  - [x] Error hints, batch 9b — the rest: games, passport, managed bots, rich web page blocks, raw MTProto codes and
    texts not covered above, as batch 1a. Verified the same way. Done: the 36 left of area `bot settings, webhooks and
    misc`, which is done: `send_game` (an emptied short name, a name of no game of the bot, channel direct messages
    chats), `set_game_score` and `get_game_high_scores` (a message that is no game of the bot, a message not found),
    the rich message blocks (heading size, list item types, ordered and unordered items mixed, an empty list, table
    cell colspan / rowspan, map properties, the `pre` language), the Unix time of a `date_time` entity or
    `RichTextDateTime`, the format of a `<tg-time>` tag (nested under `CantParseEntities`, DEC-187), the member tag
    codes of `set_chat_member_tag` (`TAG_*`), `FROZEN_METHOD_INVALID`, "wrong type of the web page content"
    (`WEBPAGE_MEDIA_EMPTY`), "can't delete history of" (`ban_chat_member` on the bot itself in a basic group it has
    just left); seen only from a modified Bot API server: empty blocks, list items and table cells, "bot not found"
    (the managed bot methods check the user first); never from the Bot API: the communities, the speaking action,
    "result is false" and the two "toggle dialog … failed" (user-only, tdlib refuses them to bots, and never answers
    a request with them); not expected: `MSG_WAIT_*` (tdlib resends), `PERSISTENT_TIMESTAMP_INVALID` (tdlib's own
    request). No entry of the area was about passport or managed bots beyond "bot not found". "game short name must
    be non-empty" now raises its own class instead of the unreleased `NameMustBeNonEmpty` (batch 3b), before any
    release. The earlier hints of the same user-only paths (`ToggleDialogPinFailed`, `CantAccessTopic`,
    `CantDeleteChat`, `CantDeleteChatHistoryWithoutRemovingChat`, `ChatHistoryCantBeDeleted`) no longer send the
    reader to a modified server's operator: tdlib refuses those requests to any bot (CHECK_IS_USER). Checked against
    telegram-bot-api 5df614c and tdlib f10611e.
  - [x] Error hints, batch 10a — request parsing of Client.cpp (area `request parsing`, 246 in all, about 49 a batch,
    DEC-157): the "Can't parse … JSON object" / "Failed to parse …" texts (a JSON object or array of a parameter that is
    not valid), as batch 1a. Verified the same way. Done: 41 hints, every "Can't parse <parameter> JSON object" / "JSON
    array" text (the parameter and its methods named, from the caller of each Client.cpp line), the two "Can't parse
    JSON encoded … query results" texts and "Failed to parse InputPollMedia: …". The cause they share: the Bot API
    server could not `json_decode` the parameter, and tgforge encodes its types as valid JSON while it sends a str as it
    is (a str's content also in a JSON body, `HttpReader::parse_json_parameters`), so only a str that is no JSON text
    gets them (a bare str for a list such as `emoji_list`, a hand-built str, `bot.call()`); "Can't parse sticker JSON
    object" also comes from an `InputFile` passed as `sticker` itself (a file part, the parameter empty). Two new
    wrappers found from the catalogue (DEC-187): `CantParseJsonEncodedInlineQueryResults`,
    `FailedToParseInputPollMedia`, nothing nested ("… web view query results <reason>" has no ": ", a plain class).
    "Failed to parse poll option media: …" left to batch 10b: it reaches a bot only inside "Can't parse InputPollOption:
    …". No class narrowed. Checked against telegram-bot-api 5df614c and tdlib f10611e (tdutils' `JsonBuilder.h` and
    tdnet's `HttpReader.cpp` fetched at the pinned commit, not in `spec/error_sources.json`).
  - [x] Error hints, batch 10b — request parsing of Client.cpp: an item of an array or an object that is not valid
    ("Can't parse BotCommand: …", "Can't parse KeyboardButton: …", "Can't parse sticker: …", the 32 "Can't parse <X>"
    wrappers of the area, one per class, without the four "Can't parse … as (a) Number", which go to batch 10f), as
    batch 1a. Verified the same way. Split by batch 10a: the area left 201 entries, and the 61 "Can't parse …" /
    "Expected an Array of …" ones with this item's nested entries are over 60; the "Expected an Array of …" texts are
    batch 10f. It nests "failed to parse poll option media" (left by batch 10a) under "Can't parse InputPollOption: …",
    the only text that carries it. Most of these wrapper patterns are substrings of batch 10a's "… JSON object" classes
    ("can't parse sticker" of `CantParseStickerJsonObject` and `CantParseStickersJsonObject`, "can't parse botcommand"
    and "can't parse botcommandscope" of `CantParseBotCommandScopeJsonObject`, and the ChatAdministratorRights, emoji
    list, inline query results button, InputChecklist, keyboard button, mask position and menu button ones): wrapper
    rows come first (DEC-187), so the generator fails until such a wrapper row no longer takes the longer text (a
    generator change and its DEC, e.g. a wrapper row matching "<pattern>: " only). It also hints "sticker not found"
    (area "stickers", left by batch 6): the text of an `InputSticker` whose sticker names no file (an `attach://` name
    with no file attached, or empty), reached by a bot only inside "Can't parse sticker: …" (add_sticker_to_set,
    replace_sticker_in_set) and "Can't parse InputSticker: …" (create_new_sticker_set); nested under one of them
    (DEC-187), or a decision how a class nested under two wrappers is caught. It also hints "invalid user_id specified"
    (area "inline, callbacks and web apps", left by batch 7b), reached by a bot only inside "Can't parse
    BotCommandScope: …" (a `BotCommandScopeChatMember` whose user_id is 0 or negative, in set_my_commands,
    delete_my_commands, get_my_commands): nested under it (DEC-187). It must land before the next release: until then
    the unreleased `UsernameIsInvalid` (batch 8) takes "Can't parse InlineKeyboardButton: LoginUrl bot username is
    invalid" (the entry "loginUrl bot username is invalid", reached by a bot only inside that wrapper), and the
    wrapper's class after a release would narrow `except UsernameIsInvalid` (DEC-185, DEC-187); the same holds for the
    unreleased `ListMustBeNonEmpty` (batch 9b), which takes "Can't parse emoji list: emoji list must be non-empty" and
    the same text under "Can't parse sticker: …" and "Can't parse InputSticker: …". Done: 36 hints, the 32 wrappers
    (each naming its parameter, its methods and the reasons Client.cpp gives after the colon) and 4 entries nested
    under them: "failed to parse poll option media" (`FailedToParsePollOptionMedia`, under `CantParseInputPollOption`),
    "invalid user_id specified" (under `CantParseBotCommandScope`), "loginUrl bot username is invalid" (under
    `CantParseInlineKeyboardButton`) and "sticker not found" (under `CantParseSticker`; inside "Can't parse
    InputSticker: …" it raises `CantParseInputSticker`, whose hint names it: one parent, DEC-189). The generator
    conflict is resolved by DEC-189: a wrapper from the catalogue matches `"<pattern>: "`, and the rows by hand come
    before the wrappers from the catalogue, so "Can't parse InputMedia: Can't parse entities: …" and "Can't parse
    InlineQueryResult: Message text is empty" keep `CantParseEntities` and `MessageTextIsEmpty`, as at 10.5.0 (with a
    check and negative tests). The batch 9b "invalid reaction type specified" (`InvalidReactionTypeSpecified`, sent
    bare by tdlib and wrapped by Client.cpp) is now nested under `CantParseReactionType`, its hint widened to the
    wrapped path (a `ReactionTypePaid`); the unreleased `UsernameIsInvalid`, `ListMustBeNonEmpty` and
    `TitleMustBeNonEmpty` no longer take the wrapped login URL, emoji list and shipping option texts, before any
    release. Left of area "request parsing": 167, all pending: 10c (about 40), 10d (about 58, with the 16 "parameter
    … is required"), 10e (about 40), 10f (29). Checked against telegram-bot-api 5df614c and tdlib f10611e
    (`MessageReaction.cpp`, `ReactionType.cpp` fetched at the pinned commit).
  - [x] repost_story sends story_id too (maintainer's decision, 2026-12-16). telegram-bot-api reads `repostStory`'s
    story id from a parameter named `story_id` (Client.cpp, `process_repost_story_query`), the docs and tgforge send
    `from_story_id`, so a documented call always fails with "Invalid story to repost specified". Keep the signature
    and send both names with the same value, by a general `spec/overrides.yaml` mechanism the generator applies (no
    hand edit of `_generated/`), checked so a Bot API update cannot silently drop it; record how it is removed once
    the server reads the documented name; rewrite the batch 8 hint of that error. Verified by offline tests: the
    request of `Bot` and `AsyncBot` carries both fields, MockBot records both, the generator's checks fail on a bad
    entry. Done: section `wire_aliases` (DEC-190), `repostStory: {from_story_id: [story_id]}`; a JSON body only
    (repostStory sends no file), the generator test shows the entry is a plain `params` entry, so a multipart body
    carries it alike; removal noted in `docs/dev/UPDATING.md` step 3.
  - [x] Error classes: outermost wrapper wins; hand names for colliding catalogue names (maintainer's decision,
    2026-12-16) (tgforge): when one "Can't parse X: …" catalogue wrapper sits inside another, the outermost wrapper
    (the first in the text) wins, not the longer pattern; the rows by hand keep DEC-189's priority (a text a class of
    10.5.0 caught keeps it) and a class nested under a wrapper still wins over its own parent; and an entry the naming
    rules leave alike to another gets a hand name in its hint, never a numbered suffix, with a generator failure for a
    new collision without one (DEC-185 rule 4 amended). Verified by the parametrized wrapped-in-wrapped test
    rewritten, negative tests (an inner wrapper never takes the outer text; the generator fails with the longer pattern
    winning; a collision without a hand name fails), `python -m codegen` twice without diff, the full tests. Done
    (DEC-191): `errors.py`'s `_OUTERMOST` and `error_class` (the earliest match among the catalogue wrappers' rows,
    `NAMED_ERRORS` unchanged), the generator's lookup and `_check_wrapped` the same; `CantParseKeyboardButton` /
    `CantParseKeyboardButton2` renamed `CantParsePreparedKeyboardButton` / `CantParseReplyKeyboardButton` (both
    unreleased); 19 hints rewritten. Then (the maintainer, after review round 1; DEC-192): the five classes no Bot
    API path raises under outermost-wins (`CantParseInputChecklistTask`, `CantParseShippingOptionPrices`,
    `CantParseInputRichBlockListItem`, `CantParsePageBlockTableCell`, `CantParseRichMessageButton`; their objects are
    parsed only inside another wrapper's) are dropped, their entries hinted with `inside: <outer class>` (no class,
    the hint in the outer class's docstring); and the rows by hand keep 10.5.0's order among themselves
    (`CantParseEntities` and its nested rows no longer before a longer pattern by hand), closing DEC-189's synthetic
    gap ("Can't parse entities: … group chat was upgraded …" raised `CantParseEntities`, `ChatMigrated` at 10.5.0),
    with a test of every catalogue text, bare, wrapped once and twice, against the 10.5.0 table (a fixture).
    Batches 10c-10f: a text reached only inside nested wrappers raises the outermost one, so an entry is nested under
    the wrapper whose text comes first; a wrapper's text sent only inside another's is hinted with `inside:`.
  - [x] The dev group runs the whole test suite (maintainer's decision, 2026-12-16). `uv run --group dev pytest -q`
    skipped tests by what was installed (the 7 engine tests of `tests/test_site.py` without the docs group, the
    Python-Markdown test of `tests/test_rest.py`, the redis-py test of `tests/test_state_redis.py`, and the always
    empty parametrized receiver check of `tests/test_docstring_calls.py`), so the pass count differed between
    environments. Keep the tests; the `dev` group carries what they need. Verified by `pytest -rs` in the dev group
    reporting no skip on the default Python and on 3.11. Done (DEC-193): `dev` includes the `docs` group
    (`{include-group = "docs"}`, Zensical pinned once) and `tgforge[redis]` (redis-py of the `redis` extra; the test
    builds clients without connecting, no server); the receiver check is one test over every call (none is written
    today); `test_zensical_is_pinned_in_its_own_group` checks the include, `test_the_dev_group_carries_redis_py` the
    extra. The redis-py test, never run before, was stale (it expected no default expiry, the default is 30 days):
    fixed. The `importorskip` guards stay for a narrower environment; the docs job still runs the site tests with the
    engine required.
  - [x] Error hints, batch 10c — request parsing of Client.cpp: mistyped parameters ("… must be of type …", "… must be
    an Object"), as batch 1a. Verified the same way. An entry a bot gets only inside a batch 10b wrapper (the item
    parsers of Client.cpp: "BotCommandScope must be an Object", "LabeledPrice must be an Object", …) is nested under
    that wrapper (DEC-187): a plain class would never see its text, the wrappers' rows coming first. Done: 41 hints,
    the "… must be an Object / of type … / a string / a Number / an Array", "Object expected as …", "expected an
    Object", "must not contain null" and "chat identifier must be a valid Integer" (a business chat_id that is no
    integer) entries of the area. 19 plain classes (the parameters parsed bare: reply_markup, reply_parameters,
    link_preview_options, …; "Object expected as suggested post price" is never sent, the server checks `price` is
    an object first), 22 nested: under the wrapper of the function that raises the text, else the first in
    Client.cpp (DEC-194): "expected an Object" under `CantParseBotCommand` (its first source; inside the other
    parsers' texts it raises their classes), "InputSticker must be an Object" and "keyword must be a string" under
    `CantParseSticker` (as `StickerNotFound`), "KeyboardButton must be a String or an Object" under
    `CantParseReplyKeyboardButton`, the five rich message ones (block, list item, caption, table cell, button) under
    `CantParseInputRichBlock`; "Inline query result must be an object", "InlineButton must be an Object" and "keyword
    must be a string" also come bare (single-result methods, quote_rich_texts, set_sticker_keywords). Generator
    change (DEC-194): a class nested under a wrapper from the catalogue has the row `"<wrapper>: …<entry>"`, so a
    table cell, list item or block button that is no object raises its class also behind the inner, classless
    "Can't parse PageBlockTableCell: …" text; the five nested classes of batch 10b get the same row. 18 wrapper hints
    of batch 10b rewritten to name their new subclasses. Narrowed: only the 10b wrappers (unreleased) by their new
    subclasses, and `FailedToParsePollOptionMedia` (unreleased) on synthetic bare "Failed to parse poll option media:
    <a batch 10c text>" texts, never sent (the real one comes inside "Can't parse InputPollOption: …" and keeps it).
    Left of area "request parsing": 126, all pending: 10d (about 57 with the 16 "parameter … is required"), 10e
    (about 40), 10f (29). Checked against telegram-bot-api 5df614c (Client.cpp) and tdlib f10611e (tdutils'
    `JsonBuilder.cpp`: `extract_optional_field` refuses a non-object `price` first).
  - [x] Error hints, batch 10d — request parsing of Client.cpp: missing, empty and invalid values ("… is empty", "… is
    not specified", "… must be non-empty", "invalid … specified", "unsupported …"), as batch 1a. Verified the same
    way. It hints "shippingOption title must be non-empty", and must land before the next release: until then the
    unreleased `TitleMustBeNonEmpty` (batch 3b) takes that text, and a class of its own after a release would narrow
    `except TitleMustBeNonEmpty` (DEC-185); its text reaches a bot only inside "Can't parse ShippingOption: …" (batch
    10b), so it is nested under `CantParseShippingOption`. It hints "emoji list must be non-empty", reached only
    wrapped ("Can't parse emoji list: …", "Can't parse sticker: …", "Can't parse InputSticker: …"), which raise their
    wrappers since batch 10b: nested under one of them (DEC-189: one parent). Its other entries a bot gets only inside
    a batch 10b wrapper ("LabeledPrice label must be non-empty", "ShippingOption identifier must be non-empty",
    "Empty chat_id specified", …) are nested the same way (DEC-187). Done: 57 hints, the "… is empty", "… is not
    specified", "… isn't / aren't specified", "… must be non-empty", "empty … specified", "invalid … specified",
    "unsupported …", "… has unsupported type", "unexpected media type" and the 16 "parameter … is required" entries of
    the area. 41 plain classes (parameters read bare: the "parameter … is required" of get_required_string_arg,
    business chat_id, inline_message_id, message_ids and added_user_ids, receiver_user_id and the menu button's
    chat_id, latitude / longitude, profile photo, story content, the single inline result, rich_message, sticker
    file_ids, poll type, sticker type, callback query mode, join request result, suggested post price currency,
    correct option ids; and, DEC-195, "Unsupported parse_mode", `InvalidStickerFormatSpecified` (sticker_format of
    upload_sticker_file, format of set_sticker_set_thumbnail) and `InvalidDateTimeFormatSpecified` (a RichTextDateTime
    of quote_rich_texts), sent bare where no wrapper names them; wrapped, they raise the wrapper, e.g. CantParseSticker,
    CantParseInputSticker, CantParseMessageEntity), 16 nested under the wrapper of the function that raises them, else
    the first in Client.cpp (DEC-194): `EmojiListMustBeNonEmpty` (CantParseEmojiList), `EmptyChatIdSpecified` and
    `UnsupportedTypeSpecified` (CantParseBotCommandScope; a MessageEntity's unknown type raises
    CantParseMessageEntity), `LabeledPriceLabelMustBeNonEmpty`, the two ShippingOption ones,
    `MenuButtonHasUnsupportedType`, the two story area ones, five under CantParseInputRichBlock (alignments, rich text
    type and value, media type; the rich text ones also bare from quote_rich_texts) and two under
    CantParseInlineQueryResult (unknown result type, an article without content; also bare from the single-result
    methods). 8 wrapper hints of batch 10b (and the `inside:` hint of PageBlockTableCell) rewritten to name their new
    subclasses; those of CantParseSticker and CantParseMessageEntity name the format and date_time_format reasons.
    Narrowed, all unreleased: `TitleMustBeNonEmpty` (3b) loses "shippingOption title must be non-empty" and
    `ListMustBeNonEmpty` (9b) "emoji list must be non-empty" (now done, as the items above required), and the 10b
    wrappers lose the 16 reasons to their new subclasses; the old/new error_class diff over every catalogue text,
    bare and inside each wrapper, shows nothing else. td's own "Rich message must be non-empty" (RichMessage.cpp) is
    never reached: Client.cpp always sends a source. Left of area "request parsing": 69, all pending: 10e (40) and 10f
    (29). The catalogue gap "Parameter \"checklist\" / \"media\" is required" is noted in the item "Error catalogue
    complete".
    Checked against telegram-bot-api 5df614c (Client.cpp) and tdlib f10611e (RichMessage.cpp).
  - [x] Error hints, batch 10e — request parsing of Client.cpp: the rest (files that must be uploaded as `InputFile`,
    encodings, field combinations, limits), as batch 1a. Verified the same way. 40 entries: the "there is no … in the
    request" (10), "… must be uploaded as …", "too many …", "wrong …", the chat-type and administrator texts, "text is
    too long", the UTF-8 payloads, "terminated by other setWebhook" (409). Several reach a bot only inside a batch 10b
    wrapper and are nested under it (DEC-187, DEC-194): "expected a Unicode emoji" and "too many emoji specified"
    (get_sticker_emojis: CantParseEmojiList, as batch 10d's `EmojiListMustBeNonEmpty`), "wrong point specified in
    MaskPosition" (CantParseMaskPosition), "wrong source specified", "wrong Telegram Passport element type specified"
    and "hash isn't a valid base64-encoded string" (CantParsePassportElementError); check each one's call path. Done:
    the 40 entries, 31 plain classes (the "there is no … in the request" of the send methods, set_chat_photo and the
    legacy sticker form, the "… must be uploaded as …" of profile photos, chat photos, stories and the legacy
    tgs_sticker / webm_sticker, the three "too many …" list limits, the chat-type and custom-title texts of Client.cpp's
    member methods, "Wrong parameter action in request", the TON price step, the ephemeral parameters' ids, the
    send_invoice payload's UTF-8, "Text is too long" and `TerminatedByOtherSetWebhook`, a `Conflict`) and 9 nested
    (DEC-194): `TooManyEmojiSpecified` and `ExpectedUnicodeEmoji` (CantParseEmojiList),
    `WrongPointSpecifiedInMaskPosition` (CantParseMaskPosition, the Query overload of get_mask_position; inside an
    InputSticker the sticker wrappers win), the three passport ones (CantParsePassportElementError),
    `InlineQueryResultsButtonMustHaveExactlyOneOptional` (CantParseInlineQueryResultsButton),
    `BotUsernameMustBeEmptyForLoginUrlButtonsInRich` (CantParseInputRichBlock: get_inline_keyboard_button_type without
    bot ids parses only RichMessageButtons, every one of which "Can't parse InputRichBlock" reports, even the button of
    a RichTextButton sent alone from quote_rich_texts, as batch 10d's `UnsupportedRichTextType`) and
    `InputInvoiceMessageContentPayloadMustBeEncodedIn` (CantParseInlineQueryResult, also alone from the single-result
    methods, as batch 10d's `InputMessageContentIsNotSpecified`). Plain by DEC-195 (restated in review round 1: nest
    under W when every object the raising function parses is one W's text reports, at any depth, even if a method also
    sends such an object alone; plain when the function also serves an object W never reports, or reads a method's own
    parameter): "Text buttons are not allowed in the inline keyboard" (get_inline_keyboard_button_type serves an
    InlineKeyboardButton and a RichMessageButton: under CantParseInlineKeyboardButton the class would catch
    RichMessageButton errors that wrapper never reports, under CantParseInputRichBlock reply_markup's
    InlineKeyboardButton errors; wrapped, it raises CantParseInlineKeyboardButton or CantParseInputRichBlock) and "Text
    is too long" (get_formatted_text, as "Unsupported parse_mode"). 6 wrapper hints (CantParseEmojiList,
    CantParseMaskPosition, CantParsePassportElementError, CantParseInlineQueryResultsButton, CantParseInputRichBlock,
    CantParseInlineQueryResult) and the `inside:` hint of RichMessageButton rewritten to name their new subclasses.
    Narrowed, all unreleased: those 6 wrappers lose the 9 reasons to their subclasses; and, synthetic only,
    `FailedToParsePollOptionMedia` (batch 10b, nested) loses "failed to parse poll option media: <a text of this batch>"
    to the new plain classes, a text Client.cpp never sends (that wrapper's text comes only inside "Can't parse
    InputPollOption: …", which still raises its own class); the old/new error_class diff over every catalogue text, bare
    and inside each wrapper, shows nothing else, and no released class moves. Left of area "request parsing": 29, all
    pending: 10f. Checked against telegram-bot-api 5df614c (Client.cpp) and tdlib f10611e (tdutils' `JsonBuilder.cpp`).
  - [x] Error hints, batch 10f — request parsing of Client.cpp, split from batch 10b by batch 10a: the "Expected an
    Array of …" texts (25: an array parameter or field that is no JSON array, e.g. a single value where a list is
    expected) and the four "Can't parse … as (a) Number" texts (`max_tip_amount`, message and user identifiers,
    suggested tip amounts), as batch 1a. Verified the same way. "Can't parse suggested tip amount as Number" reaches a
    bot only inside "Can't parse suggested tip amount: …" (batch 10b): nested under `CantParseSuggestedTipAmount`.
    Done: the 29 entries, 26 plain classes and 3 nested (DEC-195, its batch 10f paragraph). "Expected an Array of
    <X>" is sent by `get_array` / `get_array_generic` for the list itself, outside the per-item "Can't parse <X>: …",
    so it belongs to the function reading the list: a method's own parameter (commands, correct_option_ids,
    custom_emoji_ids, results, media of send_media_group and send_paid_media, options, stickers, areas, prices,
    message_ids, errors, reaction, shipping_options, country_codes, added_user_ids, suggested_tip_amounts), the rows
    of reply_markup, the blocks and media of an InputRichMessage: plain. Nested: `ExpectedArrayOfInputRichBlockListItem`
    and `ExpectedArrayOfPageBlockTableCell` (CantParseInputRichBlock: read only by `get_input_page_block`) and
    `CantParseSuggestedTipAmountAsNumber` (CantParseSuggestedTipAmount). Unreachable at 5df614c (the field is extracted
    as an Array first, "Field "tasks" / "buttons" must be of type Array"): `ExpectedArrayOfInputChecklistTask`,
    `ExpectedArrayOfRichMessageButton`, plain, hinted as never returned. "Expected an Array of String" has a second
    text, "expected an Array of string" (`get_sticker_emojis`), sent only inside "Can't parse emoji list: …", where
    CantParseEmojiList keeps it. The hints of CantParseInputRichBlock and CantParseSuggestedTipAmount name their new
    subclasses. Narrowed, all unreleased: CantParseInputRichBlock loses the two list-item and table-row texts, and
    CantParseSuggestedTipAmount its "as Number" text, to their subclasses; synthetic only, the `inside:` wrappers'
    texts (InputChecklistTask, InputRichBlockListItem, PageBlockTableCell, RichMessageButton, shipping option prices,
    never sent bare) wrapping a text of this batch now raise its class instead of `BadRequest`, and
    `FailedToParsePollOptionMedia` loses "failed to parse poll option media: <a text of this batch>" to the new plain
    classes (that text comes only inside "Can't parse InputPollOption: …"); the old/new error_class diff over every
    catalogue text, bare and inside each wrapper, shows nothing else, and no released class moves. Left of area
    "request parsing": 0; `spec/error_hints_pending.txt` holds no entry at all (0 of the 1036 catalogue entries pending),
    so `test_a_hint_never_renames_another_entry` and the CLI pending-list test now simulate entries without a hint.
    Checked against telegram-bot-api 5df614c (Client.cpp) and tdlib f10611e (tdutils' `JsonBuilder.cpp`, `misc.h`;
    tdnet's `HttpReader.cpp`).
  - [x] Error catalogue complete (tgforge): the generator fails when any catalogue entry lacks a hint, naming each
    one (DEC-186: `spec/error_hints_pending.txt` is empty by then; the file and `--pending` go); the guide's errors section (every Telegram error has a named class; catch the class, never the text) and its
    translations; DEC-020 / DEC-127 cross-referenced to the new DEC; a line under `## Unreleased`. Verified by a
    generator test (one entry without a hint → the failure naming it), `python -m codegen` without diff, the full
    tests, `tests/test_i18n.py`. Note (batch 10f): the pending list is empty since batch 10f; the tests that needed a pending
    entry (`test_a_hint_never_renames_another_entry`, `test_cli_reads_the_pending_list_next_to_the_spec`, and the
    simulation loop of `test_the_docs_errors_section_stays_under_the_cap_with_every_entry_hinted`) are to be reduced
    with the file. Note (batch 10a review): the catalogue's extractor misses texts whose field name is a default argument,
    e.g. "Can't parse message_ids JSON object" of `get_message_ids` (default `td::Slice("message_ids")`, Client.h:837;
    forward_messages, copy_messages, delete_messages, delete_business_messages): plain `BadRequest` today, no entry.
    Note (batch 10d review): it also misses texts whose field name is passed through, "Parameter \"checklist\" is
    required" (get_input_checklist, Client.cpp:13381; send_checklist, edit_message_checklist) and "Parameter \"media\"
    is required" (get_input_media, get_input_message_contents, get_paid_media, Client.cpp:13472, 13602, 13684;
    send_media_group, send_paid_media, edit_message_media, edit_ephemeral_message_media): plain `BadRequest` today, no
    entry.
    Note (batch 10b review): which wrapper wins for a wrapper's text inside another's, and the name
    `CantParseKeyboardButton2`, awaited the maintainer; decided 2026-12-16 and done in the item "Error classes:
    outermost wrapper wins; hand names for colliding catalogue names" (DEC-191: the outermost wrapper wins; hand names
    `CantParsePreparedKeyboardButton` / `CantParseReplyKeyboardButton`).
    Done (DEC-196): `spec/error_hints_pending.txt`, `read_pending` and `--pending` are gone; `error_plan` / `render`
    take `complete=True` (the CLI's), which fails naming every entry without a hint; the three tests reduced (the CLI
    test adds a simulated entry and expects the failure, the docs cap test checks the section as generated, the
    renames test takes three hints away without the pending wording), and `tests/fake_github.py` hints every entry of
    its recorded catalogue instead of writing a pending list. The guide's and `handling-updates.md`'s errors paragraph
    (and their translations) say every error text found in the server's sources has a named class. The extractor's
    misses (the notes above) went into the next item: rebuilding the catalogue needs the pinned sources fetched
    (network) and `Client.h` added to the pin.
  - [x] Error catalogue: texts behind default and passed-through field names (tgforge): the extractor
    (`codegen/errors_catalogue.py`, DEC-157) expands a text built from a function's parameter only with the string
    literals the function's callers pass directly (`_expand`). It misses (checked against telegram-bot-api 5df614c):
    (a) a caller passing its own parameter on, one level up (`get_required_string_arg(query, field_name)` inside
    `get_input_checklist`, `get_input_media`, `get_input_message_contents`, `get_input_paid_media`,
    `get_paid_media`): 'Parameter "checklist" is required' (send_checklist, edit_message_checklist), 'Parameter
    "media" is required' (send_media_group, send_paid_media, edit_message_media, edit_ephemeral_message_media),
    'Parameter "paid_media" is required' and 'Parameter "extended_media" is required' (send_invoice through bot.call();
    Client.cpp calls it only when the argument is non-empty, so the hint says the Bot API never returns them);
    (b) a parameter's default in `Client.h` (`get_message_ids`' `td::Slice("message_ids")`, `get_user_id`'s
    `td::Slice("user_id")`): "Can't parse message_ids JSON object" (forward_messages, copy_messages,
    delete_messages, delete_business_messages), and Client.cpp:14154 as one more source of "Invalid user_id
    specified", now sent bare by every method that reads user_id: `InvalidUserIdSpecified` (unreleased, nested
    under `CantParseBotCommandScope`) becomes a plain class by DEC-195's rule (a method's own parameter), its hint
    widened. `get_sticker_input_file`, `get_message_id` and `get_inline_message_id` have defaults too, but no text of
    theirs holds the field name. `Client.h` is not among the pinned files: `codegen.fetch_errors` fetches it and
    `spec/error_sources.json` lists it (a pin change, `make_pin`), and the extractor reads the defaults of its
    declarations; then the catalogue is rebuilt from the fetched sources (`python -m codegen.fetch_errors`, network)
    and the new entries hinted (verified against the pinned sources, nesting per DEC-195), so `python -m codegen`
    passes again. Check td's files for the same two patterns (a text from a parameter passed on; a default in a td
    header is not fetched either) and add what they hide. A line under `## Unreleased`. Verified by extractor tests on
    the fixtures of `tests/fixtures/error_sources/` (a pass-through and a default each), `tests/test_error_hints.py`
    for the new classes, `python -m codegen` without diff. Must land before the next release: today the bare "Invalid
    user_id specified" of every user_id method raises `InvalidUserIdSpecified`, nested under
    `CantParseBotCommandScope` (`except CantParseBotCommandScope` catches `ban_chat_member(user_id=0)`); releasing it
    nested and making it plain later would change a hierarchy users rely on (DEC-185).
    Done (DEC-197): `Client.h` pinned (same commits, its SHA-256 added; `BOT_API_FILES`); the extractor takes a
    parameter's string default from the declarations of the `.cpp` and of its header, when the call's argument count
    fits the declaration, and follows a caller's own parameter one level up (three levels give the same catalogue).
    1041 entries: the five texts above, a plain `BadRequest` class each (batch "10g" of `tests/test_error_hints.py`),
    and Client.cpp:14154 as a source of "Invalid user_id specified" (area now request parsing): `InvalidUserIdSpecified`
    plain, its hint widened; `CantParseBotCommandScope`'s hint names the reason itself. td: the pass-through adds only
    texts of the user-only OptionManager.cpp, and no td text's parameter is left to a default, so no td header is
    pinned. The old/new `error_for` diff over every catalogue text, bare and inside every wrapper: the five new texts
    leave `BadRequest`, "Can't parse BotCommandScope: Invalid user_id specified" moves to `CantParseBotCommandScope`;
    the rest are synthetic texts inside the never-outermost wrappers (DEC-192) and inside "failed to parse poll option
    media", sent only inside "Can't parse InputPollOption: …".
  - [x] Hand examples, batch 1 — setup and bot profile: `getUpdates`, `setWebhook`, `deleteWebhook`,
    `getWebhookInfo`, `getMe`, `logOut`, `close`, `setMySettings`, the `…MyCommands`, `…MyName`, `…MyDescription`,
    `…MyShortDescription`, `…MyProfilePhoto`, `…ChatMenuButton`, `…MyDefaultAdministratorRights` methods, the
    managed-bot methods (about 26). A hand-written example each in `spec/overrides.yaml` `examples:` (DEC-119: a
    realistic call with the values a bot would pass, other calls allowed), a line under `## Unreleased`. Verified by
    `tests/test_method_examples.py` and `tests/test_docstring_calls.py` running each, sync and async, against
    `MockBot` / `AsyncMockBot`, `tests/test_pyright.py`, `python -m codegen` without diff.
    Done: the 26 methods (`set_my_commands` had one already). The managed-bot examples pass the managed bot's user id
    as a literal with a comment naming where it comes from (`ManagedBotUpdated.bot.id`), the payloads of DEC-129 kept
    as they are; `set_my_profile_photo` uploads (`InputFile("avatar.jpg")`): a profile photo can't be a file_id, which
    the generated example passed. A result's attribute is read from a variable, never from the call
    (`bot.get_my_name(...).name` awaits the attribute in the async variant).
  - [x] Hand examples, batch 2 — sending: forward / copy (single and many), the `send…` media and content methods
    (`sendLivePhoto` … `sendDice`, `sendPaidMedia`, `sendWidget`, `sendSharedWidget`, `sendRichMessage`,
    `sendMessageDraft`, `sendRichMessageDraft`, `sendChatAction`), `setMessageReaction`, `getFile` (about 25), as
    batch 1. Verified the same way.
    Done: 25 methods; `send_document` and `send_media_group` kept their examples (DEC-129's list), `send_photo` is
    before the range. Ids an example can't get from the mock (a business connection, a shared widget) are literals
    with a comment naming where they come from (`BusinessConnection.id`, `Message.widget.id`), as batch 1 did: the
    mock's answers carry only required fields, so a value read from a sent message would skip the call. The
    `get_file` example downloads only when `file_path` is set (`bot.download(file)` then makes no second call).
  - [x] Hand examples, batch 3 — editing and deleting: the `editMessage…` and `editEphemeralMessage…` methods,
    `editSharedWidgetData`, live location, `stopPoll`, suggested posts, `deleteMessages`, `deleteEphemeralMessage`,
    the reaction deletions (about 19), as batch 1. Verified the same way.
    Done: 19 methods; `edit_message_text` kept its example with a comment on the address it uses and what it returns,
    `delete_message` kept its own. Each edit that takes `inline_message_id` says which address it uses: chat_id and
    message_id of a message the bot sent (the edited `Message` returned), `edit_message_media` also the inline one
    (`True` returned, no new upload). An ephemeral message's id and an inline message's id are literals with a comment
    naming where they come from (`Message.ephemeral_message_id`, `CallbackQuery.inline_message_id`): the mock's
    answers carry only required fields; the suggested-post answers use the `message` payload of a handler in the
    channel's direct messages chat.
  - [x] Hand examples, batch 4 — members and invite links: unban, restrict, promote, custom title, member tag, sender
    chats, `setChatPermissions`, the invite-link and subscription-link methods, join requests and their web app (about
    18), as batch 1. Verified the same way.
    Done: 18 methods; `ban_chat_member` kept its example with a comment on `until_date` and the right it needs. The
    examples name the administrator rights their calls need (`can_restrict_members` for bans and restrictions,
    `can_promote_members` and the granted rights for promotions, `can_manage_tags`, `can_invite_users` for links and
    join requests). An invite link the bot created and a join request's ids are literals with a comment naming where
    they come from (`ChatInviteLink.invite_link`, `ChatJoinRequest.chat.id` / `.from_user.id` / `.user_chat_id` /
    `.query_id`): the mock has no answer for a ChatInviteLink but the example's own call's, and `chat_join_request` is
    no payload in scope (DEC-129). `edit_chat_invite_link` passes the name and the member limit again with the new
    expiry: the Bot API server sends every setting with the edit (a left-out one is sent empty / 0, Client.cpp
    `process_edit_chat_invite_link_query`), and the example's comment says so.
  - [x] Hand examples, batch 5 — chat settings and info: chat photo / title / description / sticker set, pins,
    `leaveChat`, `getChat`, administrators, member count, theme backdrops, personal chat messages, user profile photos
    and audios, emoji status, chat boosts (about 20), as batch 1. Verified the same way.
    Done: 19 methods; `get_chat_member` kept its example. The examples name the administrator rights their calls
    need: `can_change_info` for the photo, title, description and sticker set (the docs' "change the chat title,
    photo and other settings"; the server checks the same right for the description and the sticker set),
    `can_pin_messages` in a group or `can_edit_messages` in a channel for the pins, `can_manage_chat` for a user's
    boosts ("get boost list"). Values an example can't get from the mock (a pinned message's id, a share theme's
    backdrop id, a custom emoji id, a user id) are literals with a comment naming where they come from
    (`Message.message_id`, `ChatShareThemeEmoji.background_backdrop_id`, `Sticker.custom_emoji_id`, `User.id`): the
    mock answers only the example's own call. Optional fields (`description`, the audios' titles) are checked
    before use, and the lists `photos` / `boosts` for emptiness; the largest photo size is picked by width, not by its place in the list.
  - [x] Hand examples, batch 6 — forum topics and queries: the 13 forum-topic methods, `answerWidgetQuery`,
    `answerGuestQuery`, `answerInlineQuery`, `answerWebAppQuery`, `savePreparedInlineMessage`,
    `savePreparedKeyboardButton` (about 19), as batch 1. Verified the same way.
    Done: 19 methods, none had a hand example (`answer_inline` keeps the shortcut's; `answer_inline_query` answers
    `inline_query.id`, the payload of DEC-129, and shows the button above the results). The forum-topic examples act
    on a forum supergroup and name the rights the docs give: `can_manage_topics` (unless the bot created the topic, for
    the edit, close and reopen), `can_delete_messages` for the deletion, `can_pin_messages` for the unpins. Ids an
    example can't get from the mock are literals with a comment naming where they come from
    (`ForumTopic.message_thread_id`, `WidgetQuery.id` / `SharedWidgetQuery.id`, `Message.guest_query_id`, the
    `query_id` of the Mini App's init data, `User.id` of the Mini App's user): no payload in scope carries them, and
    `Message.guest_query_id` is optional, so the mock's message has none. `answer_widget_query` says to answer within
    15 seconds; the widget and guest query ids are digit strings, as the Bot API server writes them
    (`td::to_string` of an int64, Client.cpp); the prepared message's and button's ids are kept for the Mini App.
  - [x] Hand examples, batch 7 — stickers (`sendSticker` … `deleteStickerSet`, 16), as batch 1. Verified the same way.
    Done: the 16 methods, none had a hand example. The sets are a bot's own, named `tea_by_teaclub_bot` (English
    letters, digits and underscores, ending in `_by_<bot_username>`); the owner's `User.id`, a sticker's
    `Sticker.file_id` and `Sticker.custom_emoji_id` are literals with a comment naming where they come from: the mock
    answers only the example's own call, so `upload_sticker_file`'s `File` and `get_sticker_set`'s `StickerSet` are
    not there for the others. The ids are written as the server writes them: a sticker's file_id `CAAC…`, the file_id
    of a .PNG that `upload_sticker_file` returned `BQAC…` (td uploads a static or video sticker file as a document,
    `StickersManager::prepare_input_file`), custom emoji ids as digit strings (Client.cpp parses each string as an
    int64). New stickers are uploaded with the call (`InputSticker(sticker=InputFile(...))`, sent as `attach://`) or
    reused by the file_id of `upload_sticker_file` (whose example adds the file to a set); every set is "static", so
    the thumbnail's format matches the set's. `set_sticker_set_thumbnail` and `set_sticker_mask_position` pass the
    value (left out, the docs say, it is dropped / removed); `send_sticker` passes `emoji` only with an upload.
  - [x] Hand examples, batch 8 — payments, Stars, games, passport (12), as batch 1. Verified the same way.
    Done: the 12 methods, none had a hand example (`answer_shipping` / `answer_pre_checkout` stay for batch 9). The
    Telegram Stars invoices (`send_invoice`, `create_invoice_link` with `subscription_period=2592000`) pass "XTR" and
    one price and leave `provider_token` out (sent empty, as the docs ask for Stars); amounts in Stars (td takes
    an "XTR" amount as the star count, `Payments.cpp`), the shipping prices in cents of the invoice's currency. Ids no payload in
    scope carries are literals with a comment naming where they come from: `ShippingQuery.id` / `PreCheckoutQuery.id`
    as digit strings (`td::to_string` of an int64, Client.cpp), `SuccessfulPayment.telegram_payment_charge_id` (an
    opaque string), the game's `Message.message_id` and `CallbackQuery.inline_message_id`. `answer_shipping_query`
    answers ok=True and names `ThereMustBeAtLeastOneShippingOption` for ok=False (td refuses an empty options list,
    `Payments.cpp`); `answer_pre_checkout_query` shows both answers (the error message required with ok=False) and
    the 10 seconds; `get_star_transactions` pages by `offset` until an empty page; `set_passport_data_errors` passes
    base64 SHA-256-sized hashes (Client.cpp checks `is_base64`), named by the Passport docs' credentials fields;
    `set_game_score` addresses the game by chat and message (the `Message` returned) and by `inline_message_id`
    (`True`), `force` only named in a comment.
  - [x] Hand examples, batch 9 — business, gifts, stories, verification (about 31), and the 9 shortcuts without one,
    as batch 1. Verified the same way.
    Done: the 30 methods without a hand example and the 9 shortcuts (`edit_caption`, `edit_media`,
    `edit_reply_markup`, `answer_shipping`, `answer_pre_checkout`, `answer_widget`, `pin`, `unpin`, `react`); every
    method and shortcut now has one. Each business example names the business bot right of the docs
    (`can_read_messages`, `can_delete_sent_messages` / `can_delete_all_messages`, `can_edit_name` …,
    `can_manage_stories`, and `can_transfer_stars` too for a paid upgrade or transfer). Ids no payload in scope
    carries are literals with a comment naming their source: `BusinessConnection.id` (as batch 2), `Gift.id` as a
    digit string (Client.cpp parses it as an int64), `OwnedGiftRegular.owned_gift_id` / `OwnedGiftUnique.owned_gift_id`
    as digit strings (a business account is a user: td writes the gift's server message id,
    `StarGiftId::get_star_gift_id`), `UniqueGift.name` as in a t.me/nft link, `Story.chat.id` / `Story.id`. The
    shortcut examples use their own object (`shipping_query`, `pre_checkout_query`, `widget_query`) or a message the
    bot sent; `answer_shipping` answers ok=True only (as `answer_shipping_query`). `edit_story` passes the caption and
    the areas again: the server sends both with every edit, removing a left-out one (Client.cpp
    `process_edit_story_query`, `EditBusinessStoryQuery` with `MEDIA_AREAS_MASK | CAPTION_MASK`);
    `set_business_account_name` passes `last_name` (left out, it is sent empty); `edit_reply_markup` without a markup
    removes the keyboard (Client.cpp sends none). Story and profile photos are uploaded (`InputFile`), never a file_id.
  - [x] Hand example for every method (tgforge): the generator fails when a method or shortcut has no hand example,
    naming it; the generated default of DEC-119 kept only as a draft printer for a new method
    (`python -m codegen.examples --draft NAME`, or removed, the DEC amendment decides); DEC-119 amended; the README /
    guide wording ("generated, hand-written for common ones") and ROADMAP "For AI agents" line updated, with
    translations. `docs/dev/UPDATING.md` already says a new method needs one (the daily-job item above); its step 3 drops
    the parenthesis "(and, once 'Hand example for every method' is done, the example)", the example now enforced too. Verified by a
    generator test (a method without an example → the failure naming it), `python -m codegen` without diff, the full
    tests, `tests/test_i18n.py`.
  - [x] Error hints checked against the sources (tgforge; maintainer 2026-12-16): the hints were written without the
    server sources, so a fresh Opus executor clones telegram-bot-api (`Client.cpp`) and tdlib at the commits pinned for
    the current Bot API version into a scratch folder (never into the repository) and checks every `errors:` hint of
    `spec/overrides.yaml` against them: the cause, the methods named, the limits, and whether the Bot API server checks
    first (then "only from a modified Bot API server"). Wrong hints are fixed, with one CHANGELOG `## Unreleased` line
    if any changed; the commits used are named in the commit message. Verified by `python -m codegen` without diff and
    the full tests (offline, as always).
    Note (batch 10e review): td's `json_string_decode` (tdutils `JsonBuilder.cpp`:195-214) turns a \uD800-\uDFFF escape
    that is not part of a pair into invalid UTF-8, and tgforge sends a str given for an object or list parameter as it
    is, so JSON text written outside tgforge (json.dumps) reaches a field inside an object parameter with invalid UTF-8;
    the "… must be encoded in UTF-8" hints of such fields blame only a proxy or a modified server and need that path too
    (batch 10e's `InputInvoiceMessageContentPayloadMustBeEncodedIn` shows the wording): MessageEntityPreCodeLanguage,
    MessageEntityTextUrlUrl, Text (an InputMedia or InputPollOption caption or text), LinkPreviewUrl, RichText,
    RichTextUrl, RichTextEmailAddress, RichTextPhoneNumber, CustomEmojiAlternativeText, MathematicalExpression,
    AnchorName, ReferenceName, AudioPerformer and AudioTitle (InputMediaAudio), VenueTitle, VenueAddress,
    VenueIdentifier, VenueType, PhoneNumber, FirstName, LastName, VCard (the input message contents), InvoiceTitle,
    InvoiceDescription, InvoicePhotoUrl, InvoiceProviderToken, InvoiceProviderData, InvoiceCurrency
    (InputInvoiceMessageContent), PricePartLabel, ShippingOptionIdentifier, ShippingOptionTitle, Emojis, Keywords,
    Strings, WidgetHtmlCode, WidgetPublicData, WidgetChatData (the widget message contents),
    InlineKeyboardButtonCopiedText, InlineKeyboardButtonForwardText, InlineKeyboardButtonLoginUrl,
    InlineKeyboardButtonSwitchInlineQueryMustBeEncoded, InlineKeyboardButtonText, InlineKeyboardButtonWebAppUrl,
    KeyboardButtonText, CommandDescription, Command, MenuButtonText, MenuButtonUrl and Language (each
    `…MustBeEncodedInUtf8`); those of a method's own parameters only (DiceEmoji, GameShortName,
    InvoiceBotStartParameter, PayloadMustBeEncodedInUtf8) keep their wording.
    Done in two halves, each in its own commit, against telegram-bot-api 5df614c91dab8662cfbb24a501ec89949fdcfebb and
    tdlib f10611ee1f03f91ddae8185483a1ccfd3d664668 (read-only audits, every finding verified in the sources by the
    executor before it was applied, the rejected ones listed in the report): part A the hints 0-493 of `errors:`,
    part B the hints 494-986. Verified by `python -m codegen` without diff and the full tests on 3.12 and 3.11.
  - [x] Release 10.5.1 prepared (tgforge): the `## Unreleased` lines checked against the items above (one per
    user-visible change, DEC-145), then `uv run --group dev python -m codegen.changelog release 10.5.1` and `uv lock`
    in one commit "Release 10.5.1 prepared" (if the daily job has meanwhile brought a new Bot API version, the
    version is `X.Y.0` of that spec instead, DEC-002). "First release" of `docs/dev/UPDATING.md` generalised to any
    release where it names `10.5.0`. **Gate: the loop stops here.** Pushing `main`, the tag `v10.5.1` and its push
    (PyPI, the GitHub Release) and the site deploy are the maintainer's, each only after his explicit OK. Verified by
    `tests/test_release.py`, `tests/test_changelog.py`, `__version__` equal to `10.5.1`, and the report listing the
    maintainer's checklist; the next item starts only when `pip install tgforge==10.5.1` works.
    Done 2026-12-17: the spec is still Bot API 10.5 (no update PR open, `## Unreleased` held no `### Bot API changes`),
    so 10.5.1. The `## Unreleased` lines made one list (breaking and changed defaults first); the 24 batch lines of
    named errors merged into one on the catalogue (944 new classes, 982 in all) and one on the "Can't parse <X>: …"
    nesting, the stale claim that `InvalidUserIdSpecified` is raised for a `BotCommandScopeChatMember` dropped (that
    text raises `CantParseBotCommandScope`); the hand-example lines merged into one on the examples and one on their
    fixes against the docs. "First release" of `docs/dev/UPDATING.md` is now "Releasing", for any `X.Y.Z`. Prepared
    (not pushed): `release 10.5.1` and `uv lock`. **The gate is the maintainer's**: the push of `main`, the
    tag `v10.5.1` and its push (PyPI, the GitHub Release by `release.yml`) and the site deploy, each only after his
    explicit OK ("Releasing" in `docs/dev/UPDATING.md`).
  - [x] Error catalogue: ternary texts (maintainer review 2026-12-17). `codegen/errors_catalogue.py` read only a plain
    literal and a `PSLICE() << …` text, so it skipped `Status::Error(400, need_copy ? Slice("The message can't be
    copied") : Slice("The message can't be forwarded"))` (MessagesManager::forward_message, td's sendMessage with
    inputMessageForwarded: the Bot API's forward_message and copy_message). A conditional between two literal texts
    (plain, `Slice` / `CSlice` / `string`, `td::`, parentheses) now gives one site per branch, with a unit test. Over
    every pinned source (368 files fetched at 5df614c / f10611e, every sha256 checked) six such calls exist: this one;
    MessagesManager's "Can't block self" / "Can't unblock self" (set_message_sender_block_list, not reached from a
    request); cli.cpp's "File is empty" / "File is too big", LinkManager's "Wrong tg URL" / "Wrong ton URL" and
    Td.cpp's "Unauthorized" / "Request aborted" (user-only files; Td.cpp's code is a conditional too, so it is
    skipped before that): the catalogue gains exactly the two texts (1043 entries). "the message can't be forwarded" is
    covered by the hand-named `MessageCantBeForwarded` ("can't be forwarded", 10.5.0), so it gets no class (DEC-185);
    "the message can't be copied" gets `MessageCantBeCopied` (batch "1d" of `tests/test_error_hints.py`), its hint
    checked against the pinned sources. No class narrows: over every catalogue text, bare and wrapped once in every
    wrapper, only "the message can't be copied" moves (from `BadRequest`); no 10.5.0 pattern overlaps it. The line
    goes into `## 10.5.1` of CHANGELOG (not yet tagged), its count now 945 (983 in all). Verified by `python -m
    codegen` twice without diff (also on 3.11), the full tests on the default Python and 3.11, pyright strict and the
    strict site build. Review round 1: the 10.5.0 hint of `MessageCantBeForwarded` rewritten against the sources (a
    bot may copy protected content; self-destructing media and content the bot may not send to chat_id; its pattern
    also takes Client.cpp's "Messages can't be forwarded" of forward_messages and copy_messages; the chat-wide
    protected case is get_forwarded_messages' "Message has protected content and can't be forwarded"), and
    `MessageCantBeCopied`'s fix says "where one exists"; the CHANGELOG line names the corrected hint.
  - [x] update.yml: authenticate fetch_errors to the GitHub API (DEC-199). The daily job failed from 2026-12-16 on
    the REST API's 403 "rate limit exceeded" (60 unauthenticated calls an hour per shared runner IP; the one call was
    `latest_commit`, no raw download). `fetch_url` sends `GITHUB_TOKEN` / `GH_TOKEN` as a Bearer header, unredirected,
    to `api.github.com` only; a new step before any generated code, `/usr/bin/python3 -I codegen/fetch_errors.py
    --newest`, has the default token and fetches the newest sources into `$RUNNER_TEMP`, read by `codegen.update
    --error-sources` without network or token (DEC-148's reach kept); no permission added. Verified by offline tests
    (header for the API, none for raw URLs or without a token, never printed; `--newest`; `--error-sources`; the
    workflow's two token steps), ruff, the full tests, pyright strict and `python -m codegen` without diff.
  - [x] Translated generated tables, the mechanism (tgforge; maintainer 2026-12-17): on the translated site the
    `<!-- generated -->` blocks (bot-options, switches, filters, filter-kinds, errors, shortcuts, in the README, the
    guide and the topic pages) are placed in English (DEC-142), so a Ukrainian page shows English column headers and
    descriptions. A new DEC (amending DEC-142/153): a translated page renders each generated block in its language.
    The headers (Option / Default / What it does, and the like of every block) come from a small per-language table in
    `codegen/docs.py` or `codegen/site.py`, required for every language. Each description cell is looked up in
    `docs/i18n/<lang>/generated.yaml` (hand-written, one file per language, keyed by the block name and the row's
    identifier, e.g. `bot-options: token:`), each entry recording a fingerprint (sha256, short) of the English text it
    translates. A missing entry or a stale fingerprint renders the English cell (never a failure, so the daily
    auto-update of DEC-143 stays translation-free and a new Bot API row simply shows in English until translated);
    `tests/test_i18n.py` reports every missing or stale entry by language, block and row, as a warning-list test
    that fails only for a stale fingerprint (a translated text that no longer matches its English source), not for a
    missing one. Identifiers, defaults and code spans stay as they are. `uv run --group dev python -m codegen.site
    --generated-stub <lang>` (or the like) prints the entries to fill with the current English and fingerprints, so a
    translator never computes a hash by hand. `llms*`, `src/tgforge/AGENTS.md` (the guide as shipped) and `docs/site/`
    in English stay English. This item ships the mechanism, the headers of every language and the empty
    `generated.yaml` files; the descriptions are the next three items. Verified by unit tests of the lookup (present,
    missing, stale; a row added in English), `python -m codegen` without diff twice, the full tests, the strict site
    build of every language, and the built `/uk/` pages showing the translated headers.
  - [x] Translated generated tables, Ukrainian (tgforge): every description cell of every generated block translated by
    hand into `docs/i18n/uk/generated.yaml` (about 100 rows: bot options, switches, filters, filter kinds, the named
    errors' hints, the shortcuts), natural Ukrainian, technical terms as in the existing `docs/i18n/uk/` pages, code
    spans and identifiers untouched, never machine-translated by code or CI. Verified by `tests/test_i18n.py` listing
    no missing or stale Ukrainian entry, `python -m codegen` without diff, the strict site build.
  - [x] Translated generated tables, Russian (tgforge): the same for `docs/i18n/ru/generated.yaml`, terms as in the
    existing `docs/i18n/ru/` pages. Verified the same way. → Done 2026-12-17.
  - [x] Translated generated tables, Polish (tgforge): the same for `docs/i18n/pl/generated.yaml`, terms as in the
    existing `docs/i18n/pl/` pages. Verified the same way.
  - [x] Site metadata for search engines and AI agents (tgforge; maintainer 2026-12-17, from a SagBot scan): every
    page of every language gets, through `docs/overrides/` and `codegen/site.py` (derived, nothing in `docs/site/` by
    hand), (a) one JSON-LD block in `<head>`: an `Organization` `@id` `https://tgforge.riadov.app/#org`, name
    `Riadov Systems`, url `https://riadov.systems/`, a logo (the site's own image, absolute URL), `sameAs` its official
    profiles (at least `https://github.com/riadovsystems`; the list is one constant); a `WebSite` (name `tgforge`, url,
    `inLanguage`, `publisher` → the org by `@id`); on the front page also a `SoftwareSourceCode` (name `tgforge`,
    `codeRepository`, `programmingLanguage` Python, `license`, `sameAs` the PyPI page, `author`/`publisher` → the org,
    `dateModified` the release date of the built version, from `CHANGELOG.md`); (b) `<meta name="author"
    content="Riadov Systems">` and a visible `<time datetime>` of that date in the footer; (c) OpenGraph
    (`og:title`, `og:description` from the page's description, `og:site_name` `tgforge`, `og:url`, `og:type`,
    `og:locale`, `og:image` one static image committed under the hand-written assets, absolute URL) and the
    matching `twitter:card`; (d) `<link rel="alternate" hreflang>` for en/uk/ru/pl of the same page with absolute
    URLs, the page itself and `x-default` → English; (e) the front page's `<title>` `tgforge — …` instead of
    `Home - tgforge`, so the entity name matches `og:site_name` and the JSON-LD. (f) A `robots.txt` written by
    `codegen/site.py` (`User-agent: *`, `Content-Signal: search=yes, ai-input=yes, ai-train=yes`, `Allow: /`,
    `Sitemap: https://tgforge.riadov.app/sitemap.xml`), replacing the empty one Cloudflare serves today. Every
    absolute URL is built from `site_url` of `mkdocs.yml`, never written twice. No change to the CSP: the JSON-LD is
    a data block, not a script the browser runs. A new DEC records the choices (publisher `Riadov Systems`, AI
    training allowed). Verified by tests of the generated `<head>` of a built page per language (valid JSON parsed,
    every URL absolute, hreflang complete and self-referencing), of `robots.txt`, `python -m codegen` without diff,
    the strict site build of every language, the full tests. Done (DEC-200): `sameAs` also `https://riadov.app/` (the
    maintainer's); the date is `extra.released` of `mkdocs.yml`, set by `python -m codegen.changelog release`; the
    footer's `<time>` is `partials/copyright.html`; the images `og.png` and `logo.png` (the favicon's book) in
    `docs/overrides/assets/images/`; checked on every built page of the one build command (JSON-LD, hreflang,
    OpenGraph, title, `<time>`), `robots.txt`, the 404 page without hreflang.
  - [x] Markdown for agents (tgforge + stack nginx; maintainer 2026-12-17): `scripts/build_site.py` writes next to
    every built `<dir>/index.html` of every language its page's Markdown as `<dir>/index.md` (the page's source from
    `docs/site/`, the root `index.md` for `/`), the contract the stack's sites already follow (`riadov-agents.conf`
    of the stack: `Accept: text/markdown` on a directory URL is rewritten to `<dir>/index.md`, `Vary: Accept`). The
    vhost `docker/nginx/conf.d/tgforge.riadov.app.conf` of the stack gets the same two rewrites as
    `varta.riadov.app.conf` (`if ($rs_want_md) { rewrite ^(.*/)$ $1index.md last; }` in `location /`), `add_header
    Vary $rs_md_vary always;` and `text/markdown` in `gzip_types`; that change is a commit in the stack repo (its own
    rules, with `api/tests/test_nginx_riadov_vhosts.py`), applied on the VPS by the maintainer. `docs/dev/DEPLOY.md`
    gets a short section "Markdown for agents": the build writes `index.md` beside each page, the vhost of the stack
    relies on it, so a change of the site layout keeps both (link to the vhost's path). Verified by a test that the
    build writes an `index.md` for every `index.html` (every language), the strict site build, the full tests; after
    the deploy, `curl -H 'Accept: text/markdown' https://tgforge.riadov.app/` returns `text/markdown` with `Vary:
    Accept` and a plain request still HTML. Done (DEC-201): `write_markdown` of `scripts/build_site.py` (62 pages, a
    source page without its `index.html` fails the build); the vhost and its test committed in the stack repo; the
    `curl` check is the maintainer's, after the vhost reload and the site deploy. After it: the site deploy (`--ref main`, the maintainer's or with his OK,
    `docs/dev/DEPLOY.md`); **the loop stops here**, before the pilot below.
  - [ ] Pilot map and choices, planning only, no code (a new DEC entry): a table of every call site of the bot
    (module, function, pyTelegramBotAPI call or type → tgforge name: `register_message_handler(commands=…,
    chat_types=…, content_types=…, func=…)` → `bot.on_message(…)(handler)` in the same order,
    `register_callback_query_handler(func=…)` → `on_callback_query(prefix=… | func=…)`, `send_message(chat_id, text)`
    → `send_message(text, chat_id=…)`, `edit_message_text` + "message is not modified" → `edit_text` with
    `safe_edits`, every `ApiTelegramException` site → the named class from the catalogue (no description matching
    left), `.row()` keyboards → `tgforge.types` / `tgforge.utils.keyboards`, `apihelper._make_request("setMySettings")`
    → `bot.set_my_settings`, `bot.token` → `config.BOT_TOKEN`, the `get_updates` wrapper and `bot/health.py` → the
    library endpoint). The settled choices recorded: sync `Bot`, `workers=2`; `tgforge==10.5.1` from PyPI pinned in
    `requirements.txt` and `constraints.txt`; 429 left to `flood_retries` / `max_retry_after` (the bot's own retry
    removed); `Unauthorized` / `Conflict` end the process and `restart: always` restarts it; the endpoint on the port
    and path the stack's central monitor polls today (`8080`, `/health`, all interfaces inside `stack_net`, never
    published, `bot/monitor_targets.toml` of `riadov_systems_bot` unchanged) with the bot's 120 s window; the bot's
    extra `/health` lines (news monitoring flag, collector ages) dropped, since the monitor reads only the status and
    a failing collector already logs a WARNING; the work on the bot's branch `tgforge-pilot` under the bot's
    `CLAUDE.md` (Ukrainian commits, its `BACKLOG.md` / `PROGRESS.md`, Ruff, `run_tests.py`, no push without the
    maintainer's OK); what `tgforge` logs. Verified by the table matching a grep of the bot for `telebot` and `bot\.`
    call sites one to one.
  - [ ] Bot step 1 — branch and dependency (bot repo): branch `tgforge-pilot` from the bot's `main`; `tgforge==10.5.1`
    in `requirements.txt` beside pyTelegramBotAPI for the length of the migration, its transitive pins (`httpx`,
    `msgspec`, …) in `constraints.txt`, installed in the bot's `.venv`. Verified by
    `python -c "import tgforge; print(tgforge.__version__)"` in the `.venv` printing `10.5.1` and `run_tests.py --all`
    green.
  - [ ] Bot step 2 — the visit card (bot repo): `bot/handlers.py` (commands, any text, the catch-all callback, the
    owner handlers' order kept: first match wins in both libraries), `bot/screens.py` (keyboards with
    `icon_custom_emoji_id`, `WebAppInfo`), `send_pdf` (`send_document` by URL and by cached `file_id`, the `file_id`
    read from the returned `Message`), `_edit` via `bot.edit_text`, `answer_callback`; errors caught by class.
    `tests/check_card.py` on `MockBot`: `feed_message` / `feed_callback_query`, a group chat staying silent,
    `set_error` for a stale `file_id` and a stale query. Verified by `tests/check_card.py` and
    `tests/check_locale_completeness.py` green, and no `telebot` import left in these modules and their tests.
  - [ ] Bot step 3 — profile at startup (bot repo): `bot/profile.py` (`get_my_*` / `set_my_*` per language,
    `set_my_commands` / `delete_my_commands` with `BotCommandScopeAllPrivateChats` / `BotCommandScopeChat`,
    `get_chat_menu_button` / `set_chat_menu_button` with `MenuButtonWebApp` / `MenuButtonCommands`), the same
    "write only what differs" logic. Verified by `tests/check_profile.py` on `MockBot` (`set_answer` for the `get_*`
    calls; the writes counted from `bot.calls`), green.
  - [ ] Bot step 4 — threads, chats, walls, counts (bot repo): `bot/owner_threads.py` (`set_my_settings` instead of
    `apihelper._make_request`, `get_me` and `allows_users_to_create_topics`, `create_forum_topic`,
    `get_forum_topic_icon_stickers`, "thread gone" by the catalogue's topic classes and `MessageThreadNotFound`, the
    `_THREAD_GONE` text list removed), `bot/store.py` `resolve_chat_ids` (`get_chat`), `bot/stats.py`
    (`get_chat_member_count`), `bot/walls.py` (`get_chat_member`, `set_chat_permissions` with `ChatPermissions`,
    the bot id from the token in `config`). Verified by `tests/check_owner_threads.py`, `check_store.py`,
    `check_stats.py`, `check_walls.py` on `MockBot` green (refusals by `set_error`, the old `getMe` fake by
    `set_answer`) and a grep finding no description text matched in these modules.
  - [ ] Bot step 5 — owner cards and screens (bot repo): `bot/owner_cards.py`, `bot/owner_screens.py` (`/mode`,
    `/post`, `/stats` for `OWNER_ID` in private only), `bot/post_format.py`, `bot/pipeline.py` (`LinkPreviewOptions`);
    `.row()` keyboards rebuilt as rows; edits through `edit_text` / `edit_reply_markup`. Verified by
    `tests/check_pipeline.py`, `check_post_command.py`, `check_post_format.py` on `MockBot` green, a stranger's `/mode`
    answered with the visit card.
  - [ ] Bot step 6 — publishing (bot repo): `bot/publish.py` (`ForceReply` in the card's thread, the owner's reply,
    posts to the channels with `message_thread_id`, `_describe` over `TelegramError`); the bot's own 429 retry
    removed, `Bot(…, flood_retries=…, max_retry_after=60)` as the pilot DEC says. Verified by `tests/check_publish.py`
    and `check_privacy_broadcast.py` green on `MockBot` (the owner's replies fed with `feed_update`; a refused post by
    `set_error`; the flood options asserted on the bot, since `MockBot` never retries a `set_error`) and a grep
    finding no `retry_after` handling left in the bot.
  - [ ] Bot step 7 — entry point and cut-over (bot repo): `bot/main.py` builds `Bot(config.BOT_TOKEN,
    parse_mode="HTML", …)` and calls `run_polling(timeout=25, health_port=8080, …)` with the host and window of the
    pilot DEC; SIGTERM calls `bot.stop_polling()` (graceful: the handlers in flight finish, the offset is confirmed)
    and then the bot's own threads stop; `@bot.on_error` logs a handler's failure without user text; `bot/health.py`,
    its `mark_*` calls and the `get_updates` wrapper removed (`tests/check_health.py` rewritten against the library
    endpoint or removed, as the pilot DEC says); pyTelegramBotAPI and its transitive pins (`requests`, `aiohttp`, …)
    removed, `constraints.txt` regenerated whole in the image named in its header; `docker/docker-compose.yml`
    comments and the bot's README, DECISIONS and `docker/SETUP.md` say tgforge. Verified by `tests/check_main.py`,
    `check_notify_handler.py` and `run_tests.py --all` green, a grep finding no `telebot` / `apihelper` /
    `mark_poll_success` in the bot, Ruff clean, and the image built locally (`docker compose build`, not started).
  - [ ] Production rollout of the bot. **Gate: the loop stops here**; agents run nothing on the VPS and push nothing
    without the maintainer's explicit OK for this step. After it: bot steps 1–7 merged into the bot's `main` and
    pushed; before the deploy, the running commit and image recorded (`git rev-parse HEAD`, the image retagged
    `…:pre-tgforge`) in the bot's `DEPLOY_HISTORY.md`, with the rollback written down: `git checkout <recorded commit>`
    and the same `up -d --build` (or the `pre-tgforge` image), triggered by an error the old version did not have, a
    `/health` 503 or a restart loop. The deploy by the bot's own command (`git pull && docker compose -f
    docker/docker-compose.yml up -d --build`, `ssh vps` through PowerShell); checks right after: `/health` 200 from
    inside `stack_net`, the central monitor green, "Starting bot" and no ERROR in the logs, the maintainer's `/start`,
    a language switch, PDF and an owner screen in Telegram. Verified by the deploy record (commit, image, time, the
    checks, the rollback) in the bot's `DEPLOY_HISTORY.md` and the maintainer's OK quoted in the report.
  - [ ] Observation, 7 days after the rollout: daily, from the bot's `logs/bot.log` and the `notify` thread (read
    only): WARNING / ERROR counts against the week before the rollout, the `tgforge` polling retries (network, 5xx,
    `TooManyRequests`) and flood waits on publishing, errors that reached the bot as a bare `BadRequest` /
    `Forbidden` (a catalogue gap), handler failures through `on_error`, the container's restart count (`docker
    inspect`), the central monitor's `/health` alerts, memory of the container against the old one, and anything a
    user or the maintainer reports. Each day one line in this item; a finding that is a tgforge defect becomes an item
    above the closure. Verified by the seven daily lines and the maintainer's go or no-go for the other bots.
  - [ ] Stage closure: the lessons into DECISIONS (the pilot DEC's findings: what mapped one to one, what the
    catalogue, the examples and health changed for the migration, what the tests gained or lost with `MockBot`, the
    effort per step); every API friction met either fixed above or an item; the guide's "What not to do" and a "Coming
    from pyTelegramBotAPI" note checked against what the pilot hit, with both translations and fingerprints; ROADMAP
    stage 11 and README "Not there yet" updated; a short report (the bot, the release it runs, the observation
    summary, the open frictions, the next bot proposed). Verified by the tests, `tests/test_i18n.py`,
    `python -m codegen` without diff and the site build.

Split a stage into smaller items here before starting it. Each unsplit stage starts with a "Split stage N into items"
item: it is an ordinary item (planning only, no code), so a loop takes it like any other and continues with the new
items. A split that needs a choice only the maintainer can make (scope, a public API trade-off, anything to publish)
stops the loop with the open question instead.
