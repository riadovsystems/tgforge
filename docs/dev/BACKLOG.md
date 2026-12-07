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
- [ ] Stage 3 — transport.
- [ ] Stage 4 — shortcuts from `overrides.yaml`.
- [ ] Stage 5 — dispatcher.
- [ ] Stage 6 — state and context.
- [ ] Stage 7 — conveniences.
- [ ] Stage 8 — agent experience.
- [ ] Stage 9 — docs site.
- [ ] Stage 10 — auto-update and first generated release.
- [ ] Stage 11 — pilot bot.

Split a stage into smaller items here before starting it.
