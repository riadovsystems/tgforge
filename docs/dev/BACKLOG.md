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
- [ ] Stage 2 — generator.
  - [x] Spec: discriminators and enum values. Parser extension adding new fields with defaults (DEC-006):
    for every union member, the tag field and its value (`type`/`status`/`source` described as `always “x”` or
    `must be x`); for string fields and parameters, the closed list of values stated in the description
    (`can be either “private”, “group”, …`, `one of …`). Phrasings are a closed list as in DEC-010; an unknown form
    on a union member raises. DEC entry; regenerate `spec/bot_api.json`; cross-check stays green. Verified by tests
    on the fixture (`ChatMember` → `status`, `BotCommandScope` → `type`, `Chat.type` values) and inline snippets.
  - [ ] Generator skeleton: `msgspec` becomes a runtime dependency (DEC-003); `codegen/generator.py` with CLI
    `python -m codegen.generator --spec spec/bot_api.json --out src/tgforge/_generated`, writing files as bytes (LF,
    DEC-011) in a ruff-format-clean style; naming helpers (lowerCamel → snake_case, Python keyword clashes
    `from` → `from_user` with the wire name kept), type-ref → annotation mapping (`Integer` → `int`, `True` →
    `Literal[True]`, `one_of` → `X | Y`, `InputFile` → the upload class), docs anchor URLs. DEC entry for the
    generated layout and rename rules. Verified by table-driven unit tests for naming and annotation mapping.
  - [ ] `enums.py`: a `Literal[...]` alias per enum field/parameter from the spec values, deterministic alias names
    (DEC entry for naming and for sharing one alias between fields with the same values). Verified by tests that
    every enum-valued field in the spec has an alias and aliases import cleanly.
  - [ ] `types.py`: every type as `msgspec.Struct(frozen=True, kw_only=True)`, optional fields `X | None = None`,
    wire renames, enum fields typed with `enums.py` aliases, docstrings (description, fields, docs link). Unions
    with a discriminator become tagged unions (`tag_field`/`tag`); unions without one (`MaybeInaccessibleMessage`,
    `InputMessageContent`, prose alternatives of `RichText`) get an explicit, listed strategy (DEC entry; e.g. a
    decode hook on `date == 0` for `InaccessibleMessage`), and any other untagged union fails generation. Minimal
    hand-written `InputFile` placeholder for annotations (full upload support in stage 3). Verified by decoding
    recorded JSON samples (`tests/fixtures/updates/`: message with `from`, callback query, chat member update,
    inaccessible message) and encode → decode round-trips.
  - [ ] `methods.py` (async): a generated mixin with one `async def` per method — snake_case name, required
    parameters first, the rest keyword-only, enum parameters as aliases, `X | None = None`, return annotation from
    the spec, docstring with description, parameters and docs link. Each method builds the wire-named params (drops
    `None`) and awaits an abstract `_call(method, params, return_type)` that stage 3 implements. Verified with a
    recording subclass: `send_message`, `get_me`, `send_media_group`, `edit_message_text` (`Message | Literal[True]`).
  - [ ] Sync methods: a second mixin generated from the same code path with plain `def` and a sync `_call`, for
    `SyncBot` (DEC-003). Verified by tests that both mixins expose the same names and signatures (except `async`)
    and by a recording subclass.
  - [ ] `updates.py`: update kinds from the `Update` fields — a `Literal` of kind names, kind → payload type
    mapping, and a function returning `(kind, payload)` for an `Update` (input for the stage 5 dispatcher).
    Verified by tests over every `Update` field and the recorded update samples.
  - [ ] `errors.py` and `spec/overrides.yaml`: overrides schema in `codegen/overrides.py` (`msgspec`,
    `forbid_unknown_fields`) with an `errors` section (class name, `error_code`, description pattern, hint text);
    generated hierarchy `TelegramError` → `BadRequest` / `Forbidden` / `NotFound` / `Conflict` / `TooManyRequests`
    / `ServerError` and named errors (`ChatNotFound`, `MessageNotModified`, `BotBlocked`, …) whose message says what
    to do; a generated `error_for(code, description)` lookup. DEC entry. Verified by tests on the lookup table and on
    overrides validation errors.
  - [ ] Completeness and reproducibility: generate everything into the committed `_generated/` package
    (`__init__.py` re-exports, `BOT_API_VERSION` of the spec); tests that every spec type and method exists in the
    generated code, that regenerating into a temp dir yields identical bytes, and that `ruff check` / `ruff format
    --check` pass on it; a CI step that fails on a stale `_generated/`. Verified by the tests and a clean
    `git status` after regeneration.
- [ ] Stage 3 — transport.
  - [ ] Split stage 3 into items: read ROADMAP, DECISIONS and the code of the previous stages; replace this
    line with items (one focused change with tests each, ending in "Verified by …"), like stage 1 and 2.
- [ ] Stage 4 — shortcuts from `overrides.yaml`.
  - [ ] Split stage 4 into items: read ROADMAP, DECISIONS and the code of the previous stages; replace this
    line with items (one focused change with tests each, ending in "Verified by …"), like stage 1 and 2.
- [ ] Stage 5 — dispatcher.
  - [ ] Split stage 5 into items: read ROADMAP, DECISIONS and the code of the previous stages; replace this
    line with items (one focused change with tests each, ending in "Verified by …"), like stage 1 and 2.
- [ ] Stage 6 — state and context.
  - [ ] Split stage 6 into items: read ROADMAP, DECISIONS and the code of the previous stages; replace this
    line with items (one focused change with tests each, ending in "Verified by …"), like stage 1 and 2.
- [ ] Stage 7 — conveniences.
  - [ ] Split stage 7 into items: read ROADMAP, DECISIONS and the code of the previous stages; replace this
    line with items (one focused change with tests each, ending in "Verified by …"), like stage 1 and 2.
- [ ] Stage 8 — agent experience.
  - [ ] Split stage 8 into items: read ROADMAP, DECISIONS and the code of the previous stages; replace this
    line with items (one focused change with tests each, ending in "Verified by …"), like stage 1 and 2.
- [ ] Stage 9 — docs site.
  - [ ] Split stage 9 into items: read ROADMAP, DECISIONS and the code of the previous stages; replace this
    line with items (one focused change with tests each, ending in "Verified by …"), like stage 1 and 2.
- [ ] Stage 10 — auto-update and first generated release.
  - [ ] Split stage 10 into items: read ROADMAP, DECISIONS and the code of the previous stages; replace this
    line with items (one focused change with tests each, ending in "Verified by …"), like stage 1 and 2.
- [ ] Stage 11 — pilot bot.
  - [ ] Split stage 11 into items: read ROADMAP, DECISIONS and the code of the previous stages; replace this
    line with items (one focused change with tests each, ending in "Verified by …"), like stage 1 and 2.

Split a stage into smaller items here before starting it. Each unsplit stage starts with a "Split stage N into items"
item: it is an ordinary item (planning only, no code), so a loop takes it like any other and continues with the new
items. A split that needs a choice only the maintainer can make (scope, a public API trade-off, anything to publish)
stops the loop with the open question instead.
