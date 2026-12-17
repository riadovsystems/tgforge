"""``codegen.errors_catalogue`` (DEC-157): the error texts of the Bot API server read from the recorded excerpts of
``tests/fixtures/error_sources/`` (each form a source sends an error in → its entry; each rule that leaves a text out
→ the text left out), the reachability from the requests of Client.cpp on small sources written here, and the
committed ``spec/bot_api_errors.json``. Nothing touches the network."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from codegen import errors_catalogue as ec
from codegen.errors_catalogue import AREAS, USER_ONLY_FILES, Catalogue, Entry, build_catalogue, catalogue_json
from codegen.overrides import load

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = Path(__file__).parent / "fixtures" / "error_sources"
PIN = json.loads((ROOT / "spec" / "error_sources.json").read_text(encoding="utf-8"))
COMMITTED = json.loads((ROOT / "spec" / "bot_api_errors.json").read_text(encoding="utf-8"))
CLIENT = "telegram-bot-api/Client.cpp"
TD = "td/td/telegram/"


def fixture_files() -> dict[str, str]:
    paths = sorted([*FIXTURES.rglob("*.cpp"), *FIXTURES.rglob("*.h")])
    return {p.relative_to(FIXTURES).as_posix(): p.read_text(encoding="utf-8") for p in paths}


@pytest.fixture(scope="module")
def catalogue() -> Catalogue:
    # the excerpts hold no complete call chain from a request, so reachability is tested on its own below
    return build_catalogue(fixture_files(), reachability=False)


def entry(catalogue: Catalogue, code: int, pattern: str) -> Entry:
    found = [e for e in catalogue.entries if e.error_code == code and e.pattern == pattern]
    assert found, f"no entry {code} {pattern!r}"
    return found[0]


# (source file:line at the pin, the code a bot gets, the pattern, the text as sent)
FORMS = [
    # td: Status::Error(400, "…") and promise.set_error(400, "…"); prefix added, first letter lower-cased
    (
        f"{TD}DialogManager.cpp:1387",
        400,
        "have no write access to the chat",
        "Bad Request: have no write access to the chat",
    ),
    (f"{TD}MessagesManager.cpp:23597", 400, "there is no text in the message to edit", None),
    # PSLICE() << "literal" << value: the literal core, the value as "…"
    (
        f"{TD}files/FileManager.cpp:4034",
        400,
        "wrong remote file identifier specified",
        "Bad Request: wrong remote file identifier specified: …",
    ),
    (f"{TD}InlineKeyboardButton.cpp:254", 400, "inline keyboard button", "Bad Request: inline keyboard button …"),
    # SynchronousRequests' make_error(400, …): parse_mode texts
    (f"{TD}SynchronousRequests.cpp:200", 400, "can't parse entities", "Bad Request: can't parse entities: …"),
    # Requests.cpp's macros: send_error_raw(id, 400, …)
    (
        f"{TD}Requests.cpp:1994",
        400,
        "strings must be encoded in utf-8",
        "Bad Request: strings must be encoded in UTF-8",
    ),
    # Client.cpp: fail_query(400, "Bad Request: …") as written
    (f"{CLIENT}:9493", 400, "message thread not found", "Bad Request: message thread not found"),
    # Client.cpp: fail_query_with_error(query, 400, "…")
    (f"{CLIENT}:7409", 400, "messages can't be forwarded", "Bad Request: messages can't be forwarded"),
    # … with a default message replacing td's text
    (f"{CLIENT}:9733", 400, "message to be replied not found", "Bad Request: message to be replied not found"),
    # PSLICE() << message_type << " not found", message_type a parameter: once per literal of the callers
    (f"{CLIENT}:9630", 400, "message to delete not found", "Bad Request: message to delete not found"),
    # … also when other built parts follow: the parameter substituted, the rest kept as "…"
    (f"{CLIENT}:10617", 400, "can't parse botcommand", "Bad Request: can't parse BotCommand: …"),
    (f"{CLIENT}:10611", 400, "expected an array of botcommand", "Bad Request: expected an Array of BotCommand"),
    # … also when a caller passes its own parameter on (get_input_media(query, field_name), called with "media")
    (f"{CLIENT}:14070", 400, 'parameter "media" is required', 'Bad Request: parameter "media" is required'),
    # … and when a call leaves the parameter to its default, declared in Client.h (td::Slice("message_ids"))
    (f"{CLIENT}:14111", 400, "can't parse message_ids json object", "Bad Request: can't parse message_ids JSON object"),
    (f"{CLIENT}:14154", 400, "invalid user_id specified", "Bad Request: invalid user_id specified"),
    # fail_query_conflict(message) with message set from literals
    (
        f"{CLIENT}:18309",
        409,
        "terminated by other getupdates request; make sure that only one bot instance is running",
        "Conflict: terminated by other getUpdates request; make sure that only one bot instance is running",
    ),
    (f"{CLIENT}:18309", 409, "terminated by setwebhook request", "Conflict: terminated by setWebhook request"),
    # Client.cpp's renames of MTProto codes, with their codes
    (f"{CLIENT}:127", 403, "bot was blocked by the user", "Forbidden: bot was blocked by the user"),
    (f"{CLIENT}:124", 403, "user is deactivated", "Forbidden: user is deactivated"),
    (
        f"{CLIENT}:110",
        400,
        "message is not modified: specified new message content and reply markup are exactly the "
        "same as a current content and reply markup of the message",
        None,
    ),
    (f"{CLIENT}:154", 400, "tag_invalid", "Bad Request: TAG_INVALID"),
    (f"{CLIENT}:154", 400, "custom_title_invalid", "Bad Request: CUSTOM_TITLE_INVALID"),
    # td's renames on sending (MessageQueryManager), the 403 ones included
    (f"{TD}MessageQueryManager.cpp:4595", 403, "bot can't initiate conversation with a user", None),
    (f"{TD}MessageQueryManager.cpp:4590", 403, "the bot can't send messages to the bot", None),
    (f"{TD}MessageQueryManager.cpp:4583", 400, "message is too long", None),
    # an UPPER_CASE MTProto code compared against: passed through raw, as written
    (f"{TD}MessageQueryManager.cpp:4595", 400, "peer_id_invalid", "Bad Request: PEER_ID_INVALID"),
]


@pytest.mark.parametrize(("source", "code", "pattern", "text"), FORMS)
def test_each_form_gives_its_entry(
    catalogue: Catalogue, source: str, code: int, pattern: str, text: str | None
) -> None:
    found = entry(catalogue, code, pattern)
    assert source in found.sources
    if text is not None:
        assert text in found.texts
    assert found.pattern == found.pattern.lower()
    assert all(pattern in t.lower() for t in found.texts)


def test_mtproto_codes_are_marked(catalogue: Catalogue) -> None:
    assert entry(catalogue, 400, "peer_id_invalid").mtproto
    assert entry(catalogue, 400, "tag_invalid").mtproto
    assert not entry(catalogue, 400, "message is too long").mtproto


# DEC-127's source texts, each with the code a bot gets
DEC_127 = [
    (400, "message thread not found"),
    (400, "not enough rights to send text messages to the chat"),
    (400, "have no write access to the chat"),
    (400, "user is an administrator of the chat"),
    (400, "inline keyboard button url must be encoded in utf-8"),
    (400, "messages can't be forwarded"),
    (400, "message has protected content and can't be forwarded"),
    (400, "there is no text in the message to edit"),
    (400, "message caption is too long"),
    (400, "message is too long"),
    (400, "file is too big"),
    (400, "failed to get http url content"),
    (403, "the bot can't send messages to the bot"),
    (403, "bot can't initiate conversation with a user"),
    (400, "peer_id_invalid"),
]


@pytest.mark.parametrize(("code", "pattern"), DEC_127)
def test_dec_127_source_texts_are_found(catalogue: Catalogue, code: int, pattern: str) -> None:
    entry(catalogue, code, pattern)


# (file:line, why the text is left out)
LEFT_OUT = [
    (f"{TD}AuthManager.cpp:464", "user-only file"),
    (f"{TD}DialogManager.cpp:1384", "secret chats"),  # "Not supported in secret chats"
    (f"{TD}DialogParticipantManager.cpp:2756", "function rejects bots"),  # the guard itself
    (f"{TD}DialogParticipantManager.cpp:2765", "function rejects bots"),  # after the guard
    (f"{TD}StarGiftManager.cpp:2762", "user-only branch"),  # if (!td_->auth_manager_->is_bot()) { … }
    (f"{TD}Requests.cpp:1998", "user-only branch"),  # CHECK_IS_BOT()
    (f"{TD}Requests.cpp:2002", "function rejects bots"),  # CHECK_IS_USER()
    (f"{TD}SynchronousRequests.cpp:179", "td code 0"),  # an inner message, wrapped by "Can't parse entities: "
    (f"{TD}SynchronousRequests.cpp:196", "td code 500"),
    (f"{TD}MessageQueryManager.cpp:4587", "renamed by Client.cpp"),  # INPUT_USER_DEACTIVATED
    (f"{CLIENT}:110", "renamed by Client.cpp"),  # MESSAGE_NOT_MODIFIED never reaches a bot raw
    (f"{CLIENT}:14070", "core too short"),  # 'Parameter "' << field_name << '" is required' of a non-literal call
    (f"{CLIENT}:189", "core too short"),  # "Bad Request: " << error_message
]


@pytest.mark.parametrize(("source", "reason"), LEFT_OUT)
def test_each_rule_leaves_its_text_out(catalogue: Catalogue, source: str, reason: str) -> None:
    reasons = {r for site, r in catalogue.left_out_sites if f"{site.file}:{site.line}" == source}
    assert reason in reasons


def test_left_out_texts_have_no_entry(catalogue: Catalogue) -> None:
    patterns = {e.pattern for e in catalogue.entries}
    for text in (
        "bots can't add new chat members",
        "chat info not found",
        "gift not found",  # the user-only branch; Client.cpp's own "gift not found" is a rename of its own
        "call to checkauthenticationbottoken unexpected",
        "only bots can use the method",
        "the method is not available to bots",
        "unknown parse mode",
    ):
        sources = [e.sources for e in catalogue.entries if e.pattern == text]
        assert all(s[0].startswith(CLIENT) for s in sources), (text, sources)
    assert "message_not_modified" not in patterns


def test_a_field_name_without_its_header_default_is_left_out() -> None:
    """Without Client.h, the default of get_message_ids' field_name is unknown: "Can't parse " << field_name << " JSON
    object" keeps its placeholder, a two-word core (DEC-157)."""
    files = {path: text for path, text in fixture_files().items() if not path.endswith(".h")}
    result = build_catalogue(files, reachability=False)
    assert "can't parse message_ids json object" not in {e.pattern for e in result.entries}
    reasons = {r for s, r in result.left_out_sites if f"{s.file}:{s.line}" == f"{CLIENT}:14111"}
    assert reasons == {"core too short"}


FIELDS = {
    "telegram-bot-api/Client.h": """
class Client {
  static td::Result<int64> get_id(const Query *query, td::Slice field_name = td::Slice("user_id"));
  static td::Status get_list(const Query *query, size_t max_count, td::Slice field_name = "list_ids");
  static td::Status get_list(const Query *query);
  td::Status get_flag(const Query *query, bool force = false, td::Slice field_name = "flag") const;
};
""",
    "telegram-bot-api/Client.cpp": """
td::Result<int64> Client::get_id(const Query *query, td::Slice field_name) {
  return td::Status::Error(400, PSLICE() << "Invalid " << field_name << " specified");
}

td::Status Client::get_list(const Query *query, size_t max_count, td::Slice field_name) {
  return td::Status::Error(400, PSLICE() << "Can't parse " << field_name << " JSON object");
}

td::Status Client::get_flag(const Query *query, bool force, td::Slice field_name) {
  return td::Status::Error(400, PSLICE() << "Wrong value of " << field_name << " given");
}

td::Status Client::get_required(const Query *query, td::Slice field_name) {
  return td::Status::Error(400, PSLICE() << "Parameter \\"" << field_name << "\\" is required");
}

td::Status Client::get_media(const Query *query, td::Slice field_name) {
  return get_required(query, field_name);
}

td::Status Client::get_album(const Query *query, td::Slice name) {
  return get_media(query, name);
}

td::Status Client::process_foo_query(PromisedQueryPtr &query) {
  TRY_RESULT(user_id, get_id(query.get()));
  TRY_RESULT(chat_id, get_id(query.get(), "chat_id"));
  TRY_STATUS(get_list(query.get(), 100));
  TRY_STATUS(get_list(query.get()));
  TRY_STATUS(get_flag(query.get()));
  TRY_STATUS(get_media(query.get(), "media"));
  TRY_STATUS(get_album(query.get(), "album"));
  return td::Status::OK();
}
""",
}


def test_a_field_name_from_a_default_or_a_callers_parameter() -> None:
    """DEC-157: a built text's parameter is read from the literals of the calls, the string default of a declaration
    in the header of the same name when a call leaves it out (the call's argument count fitting that declaration), and
    one level up when a caller passes its own parameter on; a header is no source of its own."""
    result = build_catalogue(FIELDS, reachability=False)
    assert sorted(e.pattern for e in result.entries) == [
        "can't parse list_ids json object",  # get_list(query, 100), not the one-argument overload
        "invalid chat_id specified",
        "invalid user_id specified",  # the default
        'parameter "media" is required',  # get_media(query, "media") → get_required(query, field_name)
        "wrong value of flag given",  # a default after a non-string one
    ]
    # "album" is two levels up (get_album → get_media → get_required): the placeholder form stays, too short
    too_short = [s.parts for s, r in result.left_out_sites if r == "core too short"]
    assert ('Parameter "', "…", '" is required') in too_short
    assert all(not s.file.endswith(".h") for s, _ in result.left_out_sites)


CONDITIONALS = """void X::f(bool need_copy, Promise<Unit> &&promise) {
  if (a) {
    return Status::Error(400,
                         need_copy ? Slice("The message can't be copied") : Slice("The message can't be forwarded"));
  }
  if (b) {
    return promise.set_error(400, is_blocked ? "Can't block that sender" : ("Can't unblock " "that sender"));
  }
  if (c) {
    return promise.set_error(400, flag ? td::CSlice("First conditional text here") : td::Slice("Second conditional"
                                                                                                " text here"));
  }
  if (d) {
    return Status::Error(400, flag ? Slice("Literal on one side only") : message);
  }
  if (e) {
    return Status::Error(400, flag ? PSLICE() << "Built text " << x : Slice("Other side of a built text"));
  }
  return Status::Error(400, td::Traits<A>::value ? Slice("Same type ternary text") : Slice("Other type text"));
}
"""


def test_a_conditional_between_two_literal_texts_gives_both() -> None:
    """DEC-157: ``cond ? "…" : "…"`` and ``cond ? Slice("…") : Slice("…")`` (td::, CSlice, parentheses, adjacent
    literals alike) give one entry per branch from the same line; a conditional with any other branch gives none."""
    result = build_catalogue({f"{TD}X.cpp": CONDITIONALS}, reachability=False)
    sources = {e.pattern: e.sources for e in result.entries}
    assert sorted(sources) == [
        "can't block that sender",
        "can't unblock that sender",
        "first conditional text here",
        "other type text",
        "same type ternary text",
        "second conditional text here",
        "the message can't be copied",
        "the message can't be forwarded",
    ]
    assert sources["the message can't be copied"] == sources["the message can't be forwarded"] == (f"{TD}X.cpp:3",)
    conditional = ec._conditional  # pyright: ignore[reportPrivateUsage]
    assert conditional('need_copy ? Slice("A b c") : Slice("D e f")') == ["A b c", "D e f"]
    assert conditional('(flag) ? ("A b c") : td::Slice("D e f")') == ["A b c", "D e f"]
    assert conditional('flag ? Slice("A b c") : other ? "D e f" : "G h i"') is None  # nested: not two literals
    assert conditional('Slice("No conditional at all")') is None
    assert conditional('PSLICE() << "Built " << (flag ? "a" : "b")') is None  # inside parentheses: no top level ?


def site(code: str, text: str) -> str:
    return f'  return promise.set_error({code}, "{text}");\n'


def test_codes_and_generic_texts() -> None:
    body = "".join(
        site(code, text)
        for code, text in [
            ("400", "Chat list not found"),
            ("403", "Not enough rights to change the user's emoji status"),
            ("403", "USER_PRIVACY_RESTRICTED"),
            ("404", "Requested chat not found"),
            ("200", "Immediate success"),
            ("406", "Request canceled"),
            ("429", "Too Many Requests: retry after 5"),
            ("500", "Receive invalid response"),
            ("400", "Not Found"),
            ("400", "Unsupported"),
        ]
    )
    result = build_catalogue(
        {f"{TD}X.cpp": "void X::f(Promise<Unit> &&promise) {\n" + body + "}\n"}, reachability=False
    )
    assert [(e.error_code, e.texts) for e in result.entries] == [
        (400, ("Bad Request: chat list not found",)),
        (400, ("Bad Request: requested chat not found",)),  # td's 404 is sent as 400
        (400, ("Bad Request: USER_PRIVACY_RESTRICTED",)),  # an UPPER_CASE 403 is sent as 400
        (403, ("Forbidden: not enough rights to change the user's emoji status",)),
    ]
    assert sorted(reason for _, reason in result.left_out_sites) == [
        "td code 200",
        "td code 406",
        "td code 429",
        "td code 500",
        "too generic",
        "too generic",
    ]


def test_is_bot_variable_counts_only_when_set_from_the_account() -> None:
    template = """void F::{name}(Promise<Unit> &&promise) {{
  {setup}
  if (!is_bot) {{
    return promise.set_error(400, "{text}");
  }}
}}
"""
    own = template.format(name="a", setup="bool is_bot = td_->auth_manager_->is_bot();", text="Own account branch")
    other = template.format(name="b", setup="bool is_bot = user->is_bot;", text="Another user branch")
    result = build_catalogue({f"{TD}F.cpp": own + other}, reachability=False)
    assert [e.pattern for e in result.entries] == ["another user branch"]
    assert [reason for _, reason in result.left_out_sites] == ["user-only branch"]


REACHABILITY = {
    CLIENT: """
void Client::process_send_foo_query(PromisedQueryPtr &query) {
  send_request(make_object<td_api::sendFoo>(), td::make_unique<TdOnOkQueryCallback>(std::move(query)));
  send_request(make_object<td_api::setTdlibParameters>(), td::make_unique<TdOnOkCallback>());
}
""",
    f"{TD}Requests.cpp": """
void Requests::on_request(uint64 id, const td_api::sendFoo &request) {
  td_->foo_manager_->send_foo(std::move(promise));
}

void Requests::on_request(uint64 id, td_api::sendBar &request) {
  td_->foo_manager_->send_bar(std::move(promise));
}

void Requests::on_request(uint64 id, const td_api::setTdlibParameters &request) {
  send_error_raw(id, 400, "Unexpected setTdlibParameters");
}
""",
    f"{TD}FooManager.cpp": """
class SendFooQuery final : public Td::ResultHandler {
 public:
  void on_error(Status status) final {
    promise_.set_error(400, "Foo query failed");
  }
};

class SendBarQuery final : public Td::ResultHandler {
 public:
  void on_error(Status status) final {
    promise_.set_error(400, "Bar query failed");
  }
};

void FooManager::send_foo(Promise<Unit> &&promise) {
  if (foo_count_ == 0) {
    return promise.set_error(400, "Foo must be non-empty");
  }
  check_foo_limit(promise);
  td_->create_handler<SendFooQuery>(std::move(promise))->send();
}

void FooManager::check_foo_limit(Promise<Unit> &promise) {
  return promise.set_error(400, "Too many foo items specified");
}

void FooManager::send_bar(Promise<Unit> &&promise) {
  td_->create_handler<SendBarQuery>(std::move(promise))->send();
  return promise.set_error(400, "Bar is available only to users");
}
""",
}


def test_only_texts_reached_from_a_request_of_client_cpp() -> None:
    result = build_catalogue(REACHABILITY)
    assert [e.pattern for e in result.entries] == [
        "foo must be non-empty",  # Requests::on_request(sendFoo) → FooManager::send_foo
        "foo query failed",  # a method of the query class named there
        "too many foo items specified",  # called by name
    ]
    unreached = sorted(s.parts[0] for s, reason in result.left_out_sites if reason == "not reached from a request")
    # sendBar is not a request of Client.cpp; setTdlibParameters is the server's own start-up
    assert unreached == ["Bar is available only to users", "Bar query failed", "Unexpected setTdlibParameters"]
    assert len(build_catalogue(REACHABILITY, reachability=False).entries) == 6


def test_the_extraction_is_stable(catalogue: Catalogue) -> None:
    files = fixture_files()
    first = catalogue_json(build_catalogue(files, reachability=False), {"commit": "x"})
    second = catalogue_json(build_catalogue(dict(reversed(files.items())), reachability=False), {"commit": "x"})
    assert first == second
    data = json.loads(first)
    keys = [(e["error_code"], e["pattern"]) for e in data["errors"]]
    assert keys == sorted(keys)
    assert len(keys) == len(set(keys))


def test_the_cli_writes_the_same_bytes_twice(tmp_path: Path) -> None:
    pin = {**PIN, "files": {path: "" for path in fixture_files()}}
    pin_file = tmp_path / "pin.json"
    pin_file.write_text(json.dumps(pin), encoding="utf-8")
    outputs = []
    for name in ("one.json", "two.json"):
        output = tmp_path / name
        assert ec.main(["--sources", str(FIXTURES), "--pin-file", str(pin_file), "--output", str(output)]) == 0
        outputs.append(output.read_bytes())
    assert outputs[0] == outputs[1]
    assert json.loads(outputs[0])["sources"]["commit"] == PIN["commit"]


def test_the_cli_names_a_missing_source(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    pin_file = tmp_path / "pin.json"
    pin_file.write_text(json.dumps({**PIN, "files": {"td/td/telegram/Missing.cpp": ""}}), encoding="utf-8")
    assert ec.main(["--sources", str(FIXTURES), "--pin-file", str(pin_file), "--output", str(tmp_path / "x")]) == 1
    assert "Missing.cpp is missing: run python -m codegen.fetch_errors first" in capsys.readouterr().err


def test_user_only_files_are_pinned_files() -> None:
    pinned = {path.removeprefix(TD) for path in PIN["files"] if path.startswith(TD)}
    assert sorted(USER_ONLY_FILES - pinned) == []


# -- the committed catalogue -----------------------------------------------------------------------------------------


def committed_entries() -> list[Entry]:
    return [
        Entry(e["error_code"], e["pattern"], tuple(e["texts"]), tuple(e["sources"]), e["area"], e.get("mtproto", False))
        for e in COMMITTED["errors"]
    ]


def test_the_committed_catalogue_is_well_formed() -> None:
    assert COMMITTED["sources"] == {k: PIN[k] for k in ("repository", "commit", "submodules")}
    entries = COMMITTED["errors"]
    keys = [(e["error_code"], e["pattern"]) for e in entries]
    assert keys == sorted(keys)
    assert len(keys) == len(set(keys))
    for e in entries:
        assert e["area"] in AREAS
        assert e["error_code"] in {400, 403, 404, 409}
        assert e["pattern"] == e["pattern"].lower() and e["pattern"] == e["pattern"].strip()
        assert e["texts"] == sorted(e["texts"]) and e["texts"]
        assert all(e["pattern"] in text.lower() for text in e["texts"])
        for source in e["sources"]:
            path, _, line = source.rpartition(":")
            assert path in PIN["files"] and int(line) > 0
    assert 800 <= len(entries) <= 1200  # DEC-156's estimate; a new pin may move it


def test_every_area_has_entries() -> None:
    counts = ec.area_counts(committed_entries())
    assert all(counts[area] > 0 for area in AREAS), counts


def test_named_errors_match_their_entries() -> None:
    overrides = load(ROOT / "spec" / "overrides.yaml")
    rows = [
        (error.name, error.error_code, pattern)
        for error in overrides.errors
        if not error.entry  # the named errors by hand (DEC-185)
        for pattern in (error.description, *error.also_descriptions)
    ]
    matched = ec.match_named(committed_entries(), rows)
    # raw MTProto codes no source compares against: they stay as they are (DEC-127, DEC-157)
    assert sorted(name for name, found in matched.items() if not found) == ["ButtonDataInvalid", "ChatAdminRequired"]
    assert [e.pattern for e in matched["MessageToEditNotFound"]] == ["message to edit not found"]
    assert [e.pattern for e in matched["TerminatedByOtherGetUpdates"]] == [
        "terminated by other getupdates request; make sure that only one bot instance is running"
    ]
