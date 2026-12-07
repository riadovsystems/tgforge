# Third-party Bot API spec (test fixture)

`api.json` is an unmodified copy of a public machine-readable Bot API spec, used only by
`tests/test_cross_check.py` to cross-check our own `spec/bot_api.json` (DEC-001, DEC-012). Nothing in the library or
in codegen reads it.

- Source: https://github.com/PaulSonOfLars/telegram-bot-api-spec, file `api.json`
- Commit: `dec1bc21faace4d2b34469f0a1d72fe730c8bb8a` ("Bot API 10.5: Regenerate bot API docs. (#138)")
- Bot API version: 10.5, released November 22, 2026 (same as `tests/fixtures/bot_api.html`)
- SHA-256: `bfa2345bbdcd2147b30efb3fbc478e1fc688ee613393dd25d43269967ce9d7f3`
- License: MIT, Copyright (c) 2020 Paul Larsen — full text in `LICENSE` next to this file.

To refresh it for a new Bot API version, download `api.json` from the commit that regenerated that version, update
this file and DEC-012 if the source changes, and keep the intentional differences in the test up to date.
