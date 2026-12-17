"""Extract the error catalogue from the fetched Bot API server sources (DEC-156, DEC-157).

Usage::

    python -m codegen.errors_catalogue [--sources DIR] [--output FILE]

Reads the pinned sources that :mod:`codegen.fetch_errors` put in ``build/error_sources/`` (``telegram-bot-api/
Client.cpp``, its ``Client.h`` for the string defaults of the declarations, and tdlib/td's ``td/telegram/*.cpp`` and
``td/telegram/files/*.cpp``) and writes the committed
``spec/bot_api_errors.json``: every error text a bot can get from the Bot API server, as Client.cpp sends it, with its
HTTP code, the lower-case pattern a description is matched by (DEC-020), the places it comes from (file:line) and an
area of the Bot API. Like :mod:`codegen.parser` it runs by hand (and in the daily job), never in ``python -m
codegen``: the sources are not committed. The output is sorted and stable, so running it twice gives equal bytes.

What is read (DEC-157):

* the literal texts of ``Status::Error(code, …)``, ``promise.set_error(code, …)``, ``make_error(code, …)``,
  ``send_error_raw(id, code, …)`` and, in Client.cpp, ``fail_query(code, …)``, ``fail_query_with_error(query, code,
  …)`` (its default message when given) and ``fail_query_conflict(…)``; a conditional between two literal texts
  (``need_copy ? Slice("…") : Slice("…")``) gives both; a text built with ``PSLICE() << …`` is
  matched by its stable literal core, and once per string literal the callers pass when the built part is a parameter
  of the function (``PSLICE() << message_type << " not found"`` → "message to edit not found", …), also as the
  parameter's default in the header or passed on from a caller's own parameter, one level up;
* the renames of ``fail_query_with_error`` (``error_message == "CODE"`` → ``error_message = "text"``) and of td
  (MessageQueryManager's send errors), which turn an MTProto code into a text;
* the UPPER_CASE MTProto codes the sources compare against, which the server passes through raw.

Texts a bot cannot get are left out by the rules of :data:`USER_ONLY_FILES`, :func:`_excluded_by_scope`,
:func:`reachable_functions` and :func:`_http_code`; each rule is stated in DEC-157 and tested on the fixtures of
``tests/fixtures/error_sources/``.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path

__all__ = [
    "AREAS",
    "DEFAULT_OUTPUT",
    "DEFAULT_SOURCES",
    "USER_ONLY_FILES",
    "Catalogue",
    "Entry",
    "Site",
    "area_counts",
    "build_catalogue",
    "catalogue_json",
    "extract",
    "match_named",
    "reachable_functions",
    "read_catalogue",
    "read_sources",
    "scan_file",
    "scan_sources",
]

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SOURCES = ROOT / "build" / "error_sources"
DEFAULT_OUTPUT = ROOT / "spec" / "bot_api_errors.json"
PIN_PATH = ROOT / "spec" / "error_sources.json"

CLIENT = "telegram-bot-api/Client.cpp"
TD_PREFIX = "td/td/telegram/"

AREAS = (
    "messages",
    "media and files",
    "chats and members",
    "forum topics",
    "payments and stars",
    "stickers",
    "inline, callbacks and web apps",
    "business, gifts and stories",
    "request parsing",
    "bot settings, webhooks and misc",
)
"""The areas of the hint batches (DEC-156), in the order of the backlog."""

USER_ONLY_FILES = frozenset(
    {
        # authorization, the account, its sessions, privacy and premium
        "AccountManager.cpp",
        "AgeVerificationParameters.cpp",
        "AuthManager.cpp",
        "DeviceTokenManager.cpp",
        "EmailVerification.cpp",
        "GlobalPrivacySettings.cpp",
        "NewPasswordState.cpp",
        "OnlineManager.cpp",
        "Passkey.cpp",
        "PasswordManager.cpp",
        "PhoneNumberManager.cpp",
        "Premium.cpp",
        "PremiumGiftOption.cpp",
        "PrivacyManager.cpp",
        "SendCodeHelper.cpp",
        "SentEmailCode.cpp",
        "TempPasswordState.cpp",
        "TermsOfService.cpp",
        "TermsOfServiceManager.cpp",
        "UserPrivacySetting.cpp",
        "UserPrivacySettingRule.cpp",
        # secret chats, calls and group calls
        "CallActor.cpp",
        "CallDiscardReason.cpp",
        "CallManager.cpp",
        "GroupCallJoinParameters.cpp",
        "GroupCallManager.cpp",
        "GroupCallMessage.cpp",
        "GroupCallMessageLimit.cpp",
        "GroupCallParticipant.cpp",
        "GroupCallParticipantOrder.cpp",
        "GroupCallVideoPayload.cpp",
        "InputGroupCall.cpp",
        "InputGroupCallId.cpp",
        "SecretChatActor.cpp",
        "SecretChatDb.cpp",
        "SecretChatsManager.cpp",
        "SecretInputMedia.cpp",
        # notifications
        "DialogNotificationSettings.cpp",
        "NotificationGroupInfo.cpp",
        "NotificationGroupType.cpp",
        "NotificationManager.cpp",
        "NotificationSettingsManager.cpp",
        "NotificationSettingsScope.cpp",
        "NotificationSound.cpp",
        "NotificationType.cpp",
        "ReactionNotificationSettings.cpp",
        "ReactionNotificationsFrom.cpp",
        "ScopeNotificationSettings.cpp",
        # the TDLib client itself, its options, local databases, storage and network settings
        "AlarmManager.cpp",
        "Application.cpp",
        "AutoDownloadSettings.cpp",
        "AutosaveManager.cpp",
        "Client.cpp",  # td's td/telegram/Client.cpp (the TDLib client), not the Bot API server's
        "ClientActor.cpp",
        "ClientDotNet.cpp",
        "ClientJson.cpp",
        "ConfigManager.cpp",
        "ConnectionState.cpp",
        "ConnectionStateManager.cpp",
        "DialogDb.cpp",
        "DownloadManager.cpp",
        "DownloadManagerCallback.cpp",
        "LanguagePackManager.cpp",
        "Log.cpp",
        "Logging.cpp",
        "MessageDb.cpp",
        "MessageThreadDb.cpp",
        "OptionManager.cpp",
        "StateManager.cpp",
        "StorageManager.cpp",
        "Td.cpp",  # the TDLib instance: its parameters and initialization, which the server sets itself
        "StoryDb.cpp",
        "TdDb.cpp",
        "cli.cpp",
        "files/FileDb.cpp",
        "files/FileGcParameters.cpp",
        "files/FileGcWorker.cpp",
        "files/FileStats.cpp",
        "files/FileStatsWorker.cpp",
        "td_c_client.cpp",
        "td_emscripten.cpp",
        "td_json_client.cpp",
        "td_log.cpp",
        # features of user accounts only: Telegram Passport storage, chat folders and lists, quick replies, internal
        # links, attachment menu, saved messages, wallpapers and themes, sponsored messages, translation, statistics,
        # recommendations, TON wallets, imports, reports, speech recognition
        "AttachMenuManager.cpp",
        "BackgroundInfo.cpp",
        "BackgroundManager.cpp",
        "BackgroundType.cpp",
        "BotRecommendationManager.cpp",
        "ChannelRecommendationManager.cpp",
        "CommonDialogManager.cpp",
        "CountryInfoManager.cpp",
        "DialogActionBar.cpp",
        "DialogFilter.cpp",
        "DialogFilterInviteLink.cpp",
        "DialogFilterManager.cpp",
        "DialogListId.cpp",
        "DialogSource.cpp",
        "HashtagHints.cpp",
        "LinkManager.cpp",
        "MessageImportManager.cpp",
        "MessageViewer.cpp",
        "PeopleNearbyManager.cpp",
        "PromoDataManager.cpp",
        "QuickReplyManager.cpp",
        "RecentDialogList.cpp",
        "ReferralProgramManager.cpp",
        "ReportReason.cpp",
        "SavedMessagesManager.cpp",
        "SavedMessagesTopicId.cpp",
        "SearchPostsFlood.cpp",
        "SecureManager.cpp",
        "SecureStorage.cpp",
        "SecureValue.cpp",
        "SponsoredMessageManager.cpp",
        "StatisticsManager.cpp",
        "StoryStealthMode.cpp",
        "StoryViewer.cpp",
        "SuggestedAction.cpp",
        "SuggestedActionManager.cpp",
        "Support.cpp",
        "ThemeManager.cpp",
        "TimeZoneManager.cpp",
        "TonWalletCard.cpp",
        "TonWalletCardSticker.cpp",
        "TonWalletManager.cpp",
        "TonWalletOwnershipProof.cpp",
        "TopDialogCategory.cpp",
        "TopDialogManager.cpp",
        "TranscriptionManager.cpp",
        "TranslationManager.cpp",
        "WebBrowserManager.cpp",
        "WebBrowserSettings.cpp",
        "WebPagesManager.cpp",
        "AiComposeStyle.cpp",
        "AiComposeTone.cpp",
        "AiComposeToneExample.cpp",
    }
)
"""td sources a bot never reaches, relative to ``td/telegram`` (DEC-156, DEC-157): every text in them is left out.
A name not among the pinned files is harmless (a file td removed); the test lists the pinned files each name
matches."""

# -- C++ scanning ------------------------------------------------------------------------------------------------------

_STRING = re.compile(r'"(?:[^"\\\n]|\\.)*"')
_CHAR = re.compile(r"'(?:[^'\\\n]|\\.)*'")
_FIXTURE_HEADER = "// tgforge test fixture:"
_FIXTURE_RANGE = re.compile(r"^// \[lines (\d+)-(\d+)\]$")
_CALL = re.compile(
    r"(?<!\w)(?:td::)?(Status::Error|set_error|make_error|send_error_raw|fail_query|fail_query_with_error"
    r"|fail_query_conflict)"
    r"\s*\("
)
_ERROR_FUNCTIONS = frozenset({"fail_query", "fail_query_with_error", "fail_query_conflict", "set_error", "make_error"})
_CONTROL = frozenset({"if", "for", "while", "switch", "catch", "do", "else", "try", "return"})
_AUTH_IS_BOT = r"(?:td_?->auth_manager_->is_bot\(\))"
_MTPROTO_CODE = re.compile(r"[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+")
_COMPARED_CODE = re.compile(r'(?:==|!=)\s*"([A-Z][A-Z0-9_]*)"|"([A-Z][A-Z0-9_]*)"\s*(?:==|!=)')


def _blank(match: re.Match[str]) -> str:
    return re.sub(r"[^\n]", " ", match.group())


def _mask(text: str, *, keep_preprocessor: bool = False) -> str:
    """The source with comments, string and char literals and (unless kept) preprocessor lines blanked (same length
    and lines), so braces and parentheses can be counted."""
    out: list[str] = []
    i = 0
    n = len(text)
    while i < n:
        c = text[i]
        if c == "/" and text.startswith("//", i):
            j = text.find("\n", i)
            j = n if j < 0 else j
            out.append(" " * (j - i))
            i = j
        elif c == "/" and text.startswith("/*", i):
            j = text.find("*/", i + 2)
            j = n if j < 0 else j + 2
            out.append(re.sub(r"[^\n]", " ", text[i:j]))
            i = j
        elif c == '"':
            m = _STRING.match(text, i)
            j = m.end() if m else i + 1
            out.append('"' + " " * (j - i - 2) + '"' if j - i >= 2 else " ")
            i = j
        elif c == "'":
            m = _CHAR.match(text, i)
            j = m.end() if m else i + 1
            out.append(" " * (j - i))
            i = j
        elif (
            not keep_preprocessor
            and c == "#"
            and text[text.rfind("\n", 0, i) + 1 : i].strip() == ""  # the first non-blank of its line
        ):
            j = i
            while True:
                k = text.find("\n", j)
                if k < 0:
                    k = n
                    break
                if text[k - 1] != "\\":
                    break
                j = k + 1
            out.append(re.sub(r"[^\n]", " ", text[i:k]))
            i = k
        else:
            out.append(c)
            i += 1
    return "".join(out)


@dataclass(frozen=True, slots=True)
class _Block:
    """A ``{ … }`` of the source: its span in the masked text, its kind and, for a function, its name."""

    start: int  # the position of "{"
    end: int  # the position of the matching "}" (or the end of the text)
    kind: str  # "function", "lambda", "class", "namespace", "if", "control", "other"
    name: str  # a function's or class's name; an if's condition
    header: str


def _matching_open(masked: str, close: int) -> int:
    depth = 0
    for i in range(close, -1, -1):
        if masked[i] == ")":
            depth += 1
        elif masked[i] == "(":
            depth -= 1
            if depth == 0:
                return i
    return -1


_SUFFIX = re.compile(r"^(?:\s*(?:const|override|final|noexcept|mutable|&&|&|->\s*[\w:<>,\s*&]+))*\s*$")
_CLASS = re.compile(r"^(?:template\s*<.*>\s*)?(?:class|struct|union)\s+(\w+)")


def _classify(masked: str, header_start: int, brace: int) -> tuple[str, str]:
    header = " ".join(masked[header_start:brace].split())
    header = re.sub(r"^(?:(?:case\s+(?:[^:]|::)+|default)\s*:(?!:)\s*)+", "", header)  # labels of a switch
    if not header:
        return "other", ""
    if header.startswith("namespace") or header == "extern":
        return "namespace", header
    if match := _CLASS.match(header):
        return "class", match.group(1)
    first = re.match(r"\w+", header)
    if first and first.group() in {"if", "else"}:
        return "if", header
    if first and first.group() in _CONTROL:
        return "control", header
    if header.endswith("]") or header.startswith("["):
        return "lambda", ""
    close = header.rfind(")")
    if close < 0 or not _SUFFIX.match(header[close + 1 :]):
        return "other", header
    open_ = _matching_open(header, close)
    if open_ < 0:
        return "other", header
    before = header[:open_].rstrip()
    if before.endswith("]") or before.endswith("mutable"):
        return "lambda", ""
    name = re.search(r"(~?[A-Za-z_][\w]*(?:::~?[A-Za-z_]\w*)*)$", before)
    if name is None or name.group(1) in _CONTROL:
        return "other", header
    if re.search(r"(?:=|return|\()\s*$", before[: name.start()]):
        return "other", header  # `x = Foo(…) {` / `return Foo(…) {`: an initializer, not a definition
    return "function", name.group(1)


def _blocks(masked: str) -> list[_Block]:
    """Every ``{ … }`` of the masked source, classified by the text since the previous ``;``, ``{`` or ``}``; a block
    left open by an excerpt ends at the end of the text."""
    blocks: list[_Block] = []
    stack: list[tuple[int, int]] = []  # (position of "{", start of its header)
    header_start = 0
    for i, c in enumerate(masked):
        if c == "{":
            stack.append((i, header_start))
            header_start = i + 1
        elif c in "};":
            if c == "}" and stack:
                start, header = stack.pop()
                blocks.append(_block(masked, header, start, i))
            header_start = i + 1
    blocks += [_block(masked, header, start, len(masked)) for start, header in stack]
    blocks.sort(key=lambda b: (b.start, -b.end))
    return blocks


def _block(masked: str, header_start: int, start: int, end: int) -> _Block:
    kind, name = _classify(masked, header_start, start)
    return _Block(start, end, kind, name, " ".join(masked[header_start:start].split()))


def _split_args(masked: str, open_: int) -> list[tuple[int, int]]:
    """The spans of the top-level arguments of the call whose "(" is at ``open_`` in the masked text."""
    depth = 0
    spans: list[tuple[int, int]] = []
    start = open_ + 1
    for i in range(open_, len(masked)):
        c = masked[i]
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
            if depth == 0:
                spans.append((start, i))
                return spans
        elif c == "," and depth == 1:
            spans.append((start, i))
            start = i + 1
    return spans


def _unescape(literal: str) -> str:
    body = literal[1:-1]
    return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t"}.get(m.group(1), m.group(1)), body)


PLACEHOLDER = "…"


_LITERALS = r'(?:"(?:[^"\\\n]|\\.)*"\s*)+'
_LITERAL_BRANCH = re.compile(rf"^(?:(?:td::)?(?:Slice|CSlice|string)\s*\(\s*({_LITERALS})\)|({_LITERALS}))$")


def _literal_branch(text: str) -> str | None:
    """A branch of a conditional that is a literal text: ``"…"`` or ``Slice("…")`` (``td::``, ``CSlice``,
    ``string`` alike), in parentheses or not; ``None`` for anything else."""
    branch = text.strip()
    while branch.startswith("(") and _matching_close(_mask(branch), 0) == len(branch) - 1:
        branch = branch[1:-1].strip()
    literal = _LITERAL_BRANCH.fullmatch(branch)
    if literal is None:
        return None
    return "".join(_unescape(m.group()) for m in _STRING.finditer(literal.group(1) or literal.group(2)))


def _matching_close(masked: str, open_: int) -> int:
    depth = 0
    for i in range(open_, len(masked)):
        if masked[i] in "([{":
            depth += 1
        elif masked[i] in ")]}":
            depth -= 1
            if depth == 0:
                return i
    return -1


def _conditional(text: str) -> list[str] | None:
    """The two texts of a conditional between two literal texts (``need_copy ? Slice("The message can't be copied")
    : Slice("The message can't be forwarded")``, DEC-157); ``None`` for any other argument."""
    expr = text.strip()
    masked = _mask(expr)
    depth = 0
    question = colon = -1
    for i, c in enumerate(masked):
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        elif depth == 0 and c == "?" and question < 0:
            question = i
        elif depth == 0 and c == ":" and question >= 0 and colon < 0:
            if masked.startswith("::", i) or masked[i - 1] == ":":
                continue
            colon = i
    if question < 0 or colon < 0:
        return None
    first, second = _literal_branch(expr[question + 1 : colon]), _literal_branch(expr[colon + 1 :])
    return None if first is None or second is None else [first, second]


def _message(text: str) -> tuple[tuple[str, ...], tuple[str, ...]] | None:
    """The parts of a message argument: literal strings and :data:`PLACEHOLDER` for an expression, and the
    expressions; ``None`` when the argument is no literal text at all (a variable, a status)."""
    expr = text.strip()
    if _STRING.fullmatch(expr) or re.fullmatch(r'(?:"(?:[^"\\\n]|\\.)*"\s*)+', expr):
        return ("".join(_unescape(m.group()) for m in _STRING.finditer(expr)),), ()
    stream = re.match(r"^(?:td::)?(?:PSLICE|PSTRING)\(\)\s*<<", expr)
    if stream is None:
        return None
    parts: list[str] = []
    expressions: list[str] = []
    masked = _mask(expr)
    pieces: list[str] = []
    depth = 0
    start = stream.end()
    for i in range(stream.end(), len(expr)):
        c = masked[i]
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        elif depth == 0 and masked.startswith("<<", i):
            pieces.append(expr[start:i])
            start = i + 2
    pieces.append(expr[start:])
    for piece in pieces:
        piece = piece.strip()
        if not piece:
            continue
        if re.fullmatch(r'(?:"(?:[^"\\\n]|\\.)*"\s*)+', piece):
            value = "".join(_unescape(m.group()) for m in _STRING.finditer(piece))
            if parts and parts[-1] != PLACEHOLDER:
                parts[-1] += value
            else:
                parts.append(value)
        elif re.fullmatch(r"'(?:[^'\\]|\\.)'", piece):
            value = _unescape(piece)
            if parts and parts[-1] != PLACEHOLDER:
                parts[-1] += value
            else:
                parts.append(value)
        else:
            expressions.append(piece)
            if not parts or parts[-1] != PLACEHOLDER:
                parts.append(PLACEHOLDER)
    return (tuple(parts), tuple(expressions)) if any(part != PLACEHOLDER for part in parts) else None


@dataclass(frozen=True, slots=True)
class Site:
    """One place a source sends an error: the file, the line, the td-side code (``None`` when Client.cpp sends the
    final code itself), the text parts, the enclosing function and why it is left out (``""`` when it is kept)."""

    file: str
    line: int
    code: int | None
    parts: tuple[str, ...]
    function: str
    excluded: str = ""
    final_code: int | None = None  # a code Client.cpp sends as is (fail_query), with the text as written
    raw: bool = False  # an UPPER_CASE MTProto code compared against, passed through raw
    scope: int = -1  # where the enclosing function's body starts in the file (-1 outside any function)


@dataclass(frozen=True, slots=True)
class _Declaration:
    """A declaration (or definition) of a function with string defaults: its parameter count, how many come before
    the first default, and the string literal of each defaulted parameter (``td::Slice field_name =
    td::Slice("message_ids")`` → ``{2: "message_ids"}``)."""

    count: int
    required: int
    values: Mapping[int, str]


@dataclass(slots=True)
class _Source:
    path: str
    text: str
    masked: str
    calls: str  # masked like `masked`, but with the preprocessor lines kept: macros send errors too
    blocks: list[_Block]
    line_starts: list[int]
    line_map: list[int] = field(default_factory=list)  # source line (1-based) → line at the pinned commit
    defaults: dict[str, list[_Declaration]] = field(default_factory=dict)  # by function name, the header's too

    def line(self, pos: int) -> int:
        lo, hi = 0, len(self.line_starts) - 1
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if self.line_starts[mid] <= pos:
                lo = mid
            else:
                hi = mid - 1
        return self.line_map[lo] if self.line_map else lo + 1

    def enclosing(self, pos: int) -> list[_Block]:
        return [b for b in self.blocks if b.start < pos < b.end]


def _load(path: str, text: str) -> _Source:
    text = text.replace("\r\n", "\n")
    masked = _mask(text)
    starts = [0] + [m.end() for m in re.finditer("\n", text)]
    source = _Source(path, text, masked, _mask(text, keep_preprocessor=True), _blocks(masked), starts)
    lines = text.split("\n")
    if any(line.startswith(_FIXTURE_HEADER) for line in lines[:10]):  # a test excerpt: its lines at the pin
        mapping: list[int] = []
        current = 0
        for line in lines:
            if match := _FIXTURE_RANGE.match(line):
                mapping.append(0)
                current = int(match.group(1))
            elif current:
                mapping.append(current)
                current += 1
            else:
                mapping.append(0)
        source.line_map = mapping
    return source


def _function_block(blocks: Sequence[_Block]) -> _Block | None:
    return next((b for b in reversed(blocks) if b.kind == "function"), None)


def _function_name(blocks: Sequence[_Block]) -> str:
    """The innermost function (lambdas belong to the function they are written in), with its class if any."""
    name = ""
    for i in range(len(blocks) - 1, -1, -1):
        if blocks[i].kind == "function":
            name = blocks[i].name
            if "::" not in name:
                outer = next((b.name for b in reversed(blocks[:i]) if b.kind == "class"), "")
                name = f"{outer}::{name}" if outer else name
            break
    return name


def _bot_check(function_text: str) -> str:
    """The regex of an expression that is true when the current account is a bot, in one function: the explicit
    ``td_->auth_manager_->is_bot()`` call, and a local ``is_bot`` only when the function sets it from that call
    (elsewhere ``is_bot`` may be about another user)."""
    if re.search(rf"\bis_bot\s*=\s*{_AUTH_IS_BOT}", function_text):
        return rf"(?:{_AUTH_IS_BOT}|\bis_bot\b(?!\s*\())"
    return _AUTH_IS_BOT


def _excluded_by_macro(source: _Source, pos: int) -> str:
    """:func:`_excluded_by_scope` for a macro (Requests.cpp's ``CHECK_IS_USER()``): its own lines before the call."""
    start = source.text.rfind("#define", 0, pos)
    body = source.text[start:pos]
    if re.search(rf"\bif\s*\(\s*!\s*{_AUTH_IS_BOT}\s*\)", body):
        return "user-only branch"
    if re.search(rf"\bif\s*\(\s*{_AUTH_IS_BOT}", body):
        return "function rejects bots"  # also CHECK_IS_USER_OR_BUSINESS: Client.cpp sends those with a connection
    return ""


def _excluded_by_scope(source: _Source, pos: int) -> str:
    """Why a bot cannot reach this place, or ``""``: inside an ``if (!…is_bot())`` block, or after a statement of the
    function's own body that stops bots (``if (td_->auth_manager_->is_bot()) return …``, ``CHECK_IS_USER()``,
    ``CHECK(!td_->auth_manager_->is_bot())``)."""
    blocks = source.enclosing(pos)
    functions = [b for b in blocks if b.kind == "function"]
    function = functions[-1] if functions else None
    check = _bot_check(source.masked[function.start : function.end]) if function else _AUTH_IS_BOT
    not_bot = re.compile(rf"^(?:else\s+)?if\s*\(\s*!\s*{check}\s*\)$")
    for block in blocks:
        if block.kind == "if" and not_bot.match(block.name):
            return "user-only branch"
    if function is None:
        return ""
    guard = re.compile(
        rf"\bif\s*\(\s*{check}\s*\)\s*\{{?\s*return\b|\bCHECK_IS_USER\s*\(\s*\)|\bCHECK\s*\(\s*!\s*{check}\s*\)"
    )
    for match in guard.finditer(source.masked, function.start + 1, min(pos + 1, function.end)):
        if match.start() > pos:
            break
        owner = [b for b in source.enclosing(match.start()) if b.kind != "if" or b.start < match.start()]
        innermost = owner[-1] if owner else None
        if innermost is function:
            return "function rejects bots"
    return ""


def scan_file(path: str, text: str) -> list[Site]:
    """Every error site of one source file (kept and left out alike)."""
    return _scan(_load(path, text))


def _parameters(header: str) -> list[str]:
    """The parameter names of a function header (``void f(int a, td::Slice b)`` → ``["a", "b"]``)."""
    close = header.rfind(")")
    open_ = _matching_open(header, close) if close >= 0 else -1
    if open_ < 0:
        return []
    spans = _split_args(header, open_)
    names = []
    for start, end in spans:
        match = re.search(r"(\w+)\s*(?:=.*)?$", header[start:end].strip())
        names.append(match.group(1) if match else "")
    return names


PASS_THROUGH_LEVELS = 1
"""How many levels up :func:`_expand` follows a parameter a caller passes on from its own parameters
(``get_required_string_arg(query, field_name)`` in ``get_input_media(query, field_name)``, called with "media")."""


def _call_values(source: _Source, name: str, index: int, levels: int) -> tuple[list[str], bool]:
    """The string literals the calls of function ``name`` in a source pass as its parameter ``index``: written in the
    call, left to a string default of its declaration (:func:`_declarations`, the header's included), or passed on
    from the calling function's own parameter, whose callers are read the same way up to ``levels`` levels; and
    whether a call passes anything else."""
    values: list[str] = []
    generic = False
    declarations = source.defaults.get(name, [])
    for call in re.finditer(rf"(?<![\w:~])(?:\w+::)?{re.escape(name)}\s*(?:<[^;{{}}()]*>)?\s*\(", source.masked):
        spans = _split_args(source.masked, call.end() - 1)
        if spans and re.match(r"\)\s*(?:const\s*)?\{", source.masked[spans[-1][1] :]):
            continue  # a definition, not a call
        if len(spans) == 1 and not source.masked[spans[0][0] : spans[0][1]].strip():
            spans = []  # no argument at all
        if len(spans) <= index:
            defaults = {
                d.values[index] for d in declarations if d.required <= len(spans) < d.count and index in d.values
            }
            if len(defaults) == 1:
                values.append(defaults.pop())
            continue  # another overload, or a default no declaration read gives
        argument = source.text[spans[index][0] : spans[index][1]].strip()
        if _STRING.fullmatch(argument):
            values.append(_unescape(argument))
            continue
        caller = _function_block(source.enclosing(call.start()))
        parameters = _parameters(caller.header) if caller is not None else []
        if levels > 0 and caller is not None and re.fullmatch(r"\w+", argument) and argument in parameters:
            outer, outer_generic = _call_values(
                source, caller.name.rsplit("::", 1)[-1], parameters.index(argument), levels - 1
            )
            values += outer
            generic = generic or outer_generic or not outer
        else:
            generic = True
    return values, generic


def _expand(
    source: _Source, function: _Block | None, parts: tuple[str, ...], expressions: tuple[str, ...]
) -> list[tuple[str, ...]]:
    """A text built from a parameter of its function (``PSLICE() << message_type << " not found"``) once per string
    literal the calls of that function in the same file pass for it ("message to edit", "message to delete", …),
    also as a default of its declaration or passed on from a caller's own parameter (:func:`_call_values`); the first
    such parameter is substituted, the other built parts stay placeholders (``"Can't parse " << class_name << ": " <<
    error`` → "Can't parse BotCommand: …"); the text with the placeholder stays when a call passes something else, or
    none is found."""
    if function is None or parts.count(PLACEHOLDER) != len(expressions):
        return [parts]  # each placeholder one expression: otherwise the substitution has no place
    if function.name.rsplit("::", 1)[-1] in _ERROR_FUNCTIONS:
        return [parts]  # fail_query_with_error's own parameters: its callers are sites of their own
    parameters = _parameters(function.header)
    which = next((i for i, e in enumerate(expressions) if re.fullmatch(r"\w+", e) and e in parameters), None)
    if which is None:
        return [parts]
    name = function.name.rsplit("::", 1)[-1]
    values, generic = _call_values(source, name, parameters.index(expressions[which]), PASS_THROUGH_LEVELS)
    if not values:
        return [parts]
    slot = [i for i, part in enumerate(parts) if part == PLACEHOLDER][which]
    variants = [_join_literals((*parts[:slot], value, *parts[slot + 1 :])) for value in dict.fromkeys(values)]
    return variants + ([parts] if generic else [])


_PARAMETER = re.compile(
    r"^(?:const\s+)?[\w:]+(?:\s*<[^=]*>)?(?:\s*(?:const\b|[&*]+))*\s*[&*]*\s*\b\w+(?:\s*=\s*(?!=)(.+))?$", re.S
)
_STRING_DEFAULT = re.compile(r'^(?:(?:td::)?(?:Slice|CSlice|string)\s*\(\s*)?("(?:[^"\\\n]|\\.)*")\s*\)?$')


def _declarations(source: _Source) -> dict[str, list[_Declaration]]:
    """The functions declared or defined in a source with a string literal as a parameter's default (``Client.h``'s
    ``get_message_ids(const Query *query, size_t max_count, td::Slice field_name = td::Slice("message_ids"))``):
    a call that leaves the parameter out passes that literal (DEC-157)."""
    found: dict[str, list[_Declaration]] = {}
    for match in re.finditer(r"(?<![\w:])(?:\w+::)*(~?[A-Za-z_]\w*)\s*\(", source.masked):
        spans = _split_args(source.masked, match.end() - 1)
        values: dict[int, str] = {}
        required = None
        for index, (start, end) in enumerate(spans):
            parameter = _PARAMETER.fullmatch(" ".join(source.text[start:end].split()))
            if parameter is None:
                break
            if parameter.group(1) is None:
                continue
            required = index if required is None else required
            if literal := _STRING_DEFAULT.fullmatch(parameter.group(1).strip()):
                values[index] = _unescape(literal.group(1))
        else:
            if values and required is not None:
                found.setdefault(match.group(1), []).append(_Declaration(len(spans), required, values))
    return found


def _join_literals(parts: tuple[str, ...]) -> tuple[str, ...]:
    """Adjacent literal parts joined into one."""
    joined: list[str] = []
    for part in parts:
        if joined and part != PLACEHOLDER and joined[-1] != PLACEHOLDER:
            joined[-1] += part
        else:
            joined.append(part)
    return tuple(joined)


def _scope(blocks: Sequence[_Block]) -> int:
    function = _function_block(blocks)
    return -1 if function is None else function.start


def _add_sites(
    sites: list[Site],
    source: _Source,
    pos: int,
    blocks: Sequence[_Block],
    code: int | None,
    final_code: int | None,
    parts: tuple[str, ...],
    expressions: tuple[str, ...],
) -> None:
    in_macro = source.masked[pos] != source.calls[pos]
    excluded = _excluded_by_macro(source, pos) if in_macro else _excluded_by_scope(source, pos)
    for variant in _expand(source, _function_block(blocks), parts, expressions):
        sites.append(
            Site(
                source.path,
                source.line(pos),
                code,
                variant,
                _function_name(blocks),
                excluded,
                final_code,
                scope=_scope(blocks),
            )
        )


def _scan(source: _Source) -> list[Site]:
    path = source.path
    sites: list[Site] = []
    for call in _CALL.finditer(source.calls):
        kind = call.group(1)
        open_ = call.end() - 1
        spans = _split_args(source.calls, open_)
        args = [source.text[a:b] for a, b in spans]
        code: int | None = None
        final_code: int | None = None
        message: str | None = None
        if kind == "Status::Error":
            if len(args) == 2:
                code_text, message = args
            elif len(args) == 1:
                code_text, message = "0", args[0]
            else:
                continue
        elif kind in {"set_error", "make_error", "send_error_raw"}:
            args = args[1:] if kind == "send_error_raw" else args
            if len(args) != 2:
                continue
            code_text, message = args
        elif kind == "fail_query":
            if len(args) < 2:
                continue
            code_text, message = args[0], args[1]
        elif kind == "fail_query_with_error":
            if len(args) >= 3 and re.fullmatch(r"\s*-?\d+\s*", args[1]):
                # with a fourth argument, the default message replaces td's text of a 400
                code_text, message = args[1], args[3] if len(args) >= 4 else args[2]
            elif len(args) >= 3:
                code_text, message = "400", args[-1]  # the default message replaces td's text of a 400
            else:
                continue
        else:  # fail_query_conflict
            code_text, message = "409", args[0] if args else ""
        if not re.fullmatch(r"\s*-?\d+\s*", code_text):
            continue
        number = int(code_text)
        if kind in {"fail_query", "fail_query_conflict"}:
            final_code = number
        else:
            code = number
        pos = call.start()
        blocks = source.enclosing(pos)
        variable = message.strip()
        if re.fullmatch(r"\w+", variable):
            # a variable set from a literal in the same function: `message = "Conflict: …"; …(message)`
            function = _function_block(blocks)
            body = source.text[function.start : pos] if function else ""
            literals = [
                (_unescape(m.group(1)),) for m in re.finditer(rf'\b{variable}\s*=\s*("(?:[^"\\\n]|\\.)*")\s*;', body)
            ]
            parsed_all = [(parts, ()) for parts in literals]
        elif (branches := _conditional(message)) is not None:
            # `need_copy ? Slice("… copied") : Slice("… forwarded")`: one site per branch
            parsed_all = [((text,), ()) for text in dict.fromkeys(branches)]
        else:
            parsed = _message(message)
            parsed_all = [] if parsed is None else [parsed]
        for parts, expressions in parsed_all:
            _add_sites(sites, source, pos, blocks, code, final_code, parts, expressions)
    for match in _COMPARED_CODE.finditer(source.text):
        value = match.group(1) or match.group(2)
        if not _MTPROTO_CODE.fullmatch(value):
            continue
        pos = match.start()
        if source.masked[pos] == " " and source.text[pos] != " ":
            continue  # inside a comment
        blocks = source.enclosing(pos)
        sites.append(
            Site(
                path,
                source.line(pos),
                400,
                (value,),
                _function_name(blocks),
                _excluded_by_scope(source, pos),
                None,
                raw=True,
                scope=_scope(blocks),
            )
        )
    return sites


# -- renames: an MTProto code turned into a text ---------------------------------------------------------------------

_RENAME_CODE = re.compile(r'error_message\s*==\s*"([A-Z][A-Z0-9_]*)"')
_RENAME_TEXT = re.compile(r'error_message\s*=\s*("(?:[^"\\\n]|\\.)*"(?:\s*"(?:[^"\\\n]|\\.)*")*)\s*;')
_RENAME_CODE_SET = re.compile(r"error_code\s*=\s*(\d+)\s*;")
_RENAME_BUILT = re.compile(r'PSTRING\(\)\s*<<\s*"([A-Z_]*)"\s*<<\s*error_message\.substr\((\d+)\)')


@dataclass(frozen=True, slots=True)
class _Rename:
    file: str
    line: int
    codes: tuple[str, ...]  # the MTProto codes compared against
    texts: tuple[str, ...]  # what they become
    error_code: int | None  # the code set with them, if any
    function: str
    scope: int


def _renames(source: _Source) -> list[_Rename]:
    """The ``if (error_message == "CODE") { [error_code = N;] error_message = "text"; }`` branches of a file."""
    path = source.path
    found: list[_Rename] = []
    for block in source.blocks:
        if block.kind != "if":
            continue
        header_start = source.text.rfind("if", 0, block.start)
        codes = tuple(_RENAME_CODE.findall(source.text[header_start : block.start]))
        if not codes:
            continue
        body = source.text[block.start + 1 : block.end]
        texts = [
            "".join(_unescape(m.group()) for m in _STRING.finditer(match.group(1)))
            for match in _RENAME_TEXT.finditer(body)
        ]
        for prefix, cut in _RENAME_BUILT.findall(body):
            texts += [prefix + code[int(cut) :] for code in codes]
        if not texts:
            continue
        error_code = _RENAME_CODE_SET.search(body)
        found.append(
            _Rename(
                path,
                source.line(header_start),
                codes,
                tuple(dict.fromkeys(texts)),
                int(error_code.group(1)) if error_code else None,
                _function_name(source.enclosing(block.start)),
                _scope(source.enclosing(block.start)),
            )
        )
    return found


# -- what Client.cpp sends -----------------------------------------------------------------------------------------

PREFIXES = {400: "Bad Request", 401: "Unauthorized", 403: "Forbidden", 404: "Not Found", 409: "Conflict"}
KEPT_TD_CODES = frozenset({400, 403, 404})
"""td codes whose texts a bot gets (404 sent as 400); the others are left out by :func:`_http_code`."""
KEPT_CLIENT_CODES = frozenset({400, 403, 404, 409})
"""Codes Client.cpp sends with its own text (``fail_query``) that the catalogue keeps."""
USER_ONLY_WORDS = r"\bsecret chats?\b"
"""A text about secret chats is left out wherever it is: a bot has none, and the Bot API cannot name one."""
MIN_CORE_WORDS = 3
"""A text built with ``PSLICE()`` is matched by its literal core only when the core has at least this many words."""
MIN_PATTERN_WORDS = 2
MIN_PATTERN_LENGTH = 10
"""A literal text is matched by itself only when it has at least two words and ten characters (an MTProto code
always): ``"Not Found"``, ``"Canceled"``, ``"Unknown"`` would match unrelated texts."""


def _http_code(site: Site) -> tuple[int, str]:
    """The HTTP code a bot gets for a site, or the reason it is left out (``(0, reason)``)."""
    if site.final_code is not None:
        if site.final_code in KEPT_CLIENT_CODES:
            return site.final_code, ""
        return 0, f"Client.cpp code {site.final_code}"
    code = site.code if site.code is not None else 0
    if code not in KEPT_TD_CODES:
        return 0, f"td code {code}"
    if code == 404:
        return 400, ""
    if code == 403 and len(site.parts) == 1 and re.fullmatch(r"[A-Z0-9_]+", site.parts[0]):
        return 400, ""  # Client.cpp sends an UPPER_CASE text of a 403 as 400
    return code, ""


def _sent_text(code: int, text: str, *, as_written: bool) -> str:
    """The description as Client.cpp sends it: its prefix, and the first letter lower-cased unless the second is
    ``_`` or upper case (an MTProto code, an acronym); a text that has the prefix already is sent as written."""
    prefix = PREFIXES[code]
    if as_written or text.startswith(prefix):
        return text
    if len(text) >= 2 and (text[1] == "_" or "A" <= text[1] <= "Z"):
        return f"{prefix}: {text}"
    return f"{prefix}: {text[:1].lower()}{text[1:]}"


def _strip_prefix(text: str) -> str:
    for prefix in PREFIXES.values():
        if text.startswith(prefix + ": "):
            return text[len(prefix) + 2 :]
    return text


def _clean_core(text: str) -> str:
    return text.strip().strip(":;,.(\"'").strip()


def _pattern(parts: tuple[str, ...]) -> tuple[str, str]:
    """The lower-case pattern of a text, or ``("", reason)``: a literal text is its own pattern; a built one is
    matched by its first literal part, else its longest one, when it has :data:`MIN_CORE_WORDS` words."""
    literal = [p for p in parts if p != PLACEHOLDER]
    if len(parts) == 1:
        text = _strip_prefix(parts[0]).strip()
        if not _MTPROTO_CODE.fullmatch(text) and (
            len(text.split()) < MIN_PATTERN_WORDS or len(text) < MIN_PATTERN_LENGTH
        ):
            return "", "too generic"
        return text.lower(), ""
    first = _clean_core(_strip_prefix(parts[0])) if parts[0] != PLACEHOLDER else ""
    if len(first.split()) >= MIN_CORE_WORDS:
        return first.lower(), ""
    longest = max((_clean_core(_strip_prefix(p)) for p in literal), key=len)
    if len(longest.split()) >= MIN_CORE_WORDS:
        return longest.lower(), ""
    return "", "core too short"


# -- areas ---------------------------------------------------------------------------------------------------------

FILE_AREAS: Mapping[str, str] = {
    "ForumTopic": "forum topics",
    "MessageTopic": "forum topics",
    "Sticker": "stickers",
    "Emoji": "stickers",
    "Payments": "payments and stars",
    "InputInvoice": "payments and stars",
    "StarManager": "payments and stars",
    "StarSubscription": "payments and stars",
    "StarAmount": "payments and stars",
    "CurrencyAmount": "payments and stars",
    "LabeledPricePart": "payments and stars",
    "OrderInfo": "payments and stars",
    "SuggestedPostPrice": "payments and stars",
    "PaidReactionType": "payments and stars",
    "Inline": "inline, callbacks and web apps",
    "CallbackQueries": "inline, callbacks and web apps",
    "KeyboardButton": "inline, callbacks and web apps",
    "ReplyMarkup": "inline, callbacks and web apps",
    "RichButtonStyle": "inline, callbacks and web apps",
    "WebApp": "inline, callbacks and web apps",
    "Widget": "inline, callbacks and web apps",
    "RequestedDialogType": "inline, callbacks and web apps",
    "Business": "business, gifts and stories",
    "InputBusinessChatLink": "business, gifts and stories",
    "StarGift": "business, gifts and stories",
    "Story": "business, gifts and stories",
    "MediaArea": "business, gifts and stories",
    "ActiveStoryState": "business, gifts and stories",
    "BotVerif": "business, gifts and stories",
    "VerificationStatus": "business, gifts and stories",
    "DisallowedGiftsSettings": "business, gifts and stories",
    "AuctionBidLevel": "business, gifts and stories",
    "UserStarGift": "business, gifts and stories",
    "TonAmount": "business, gifts and stories",
    "TonNft": "business, gifts and stories",
    "files/": "media and files",
    "FileReferenceManager": "media and files",
    "Photo": "media and files",
    "Document": "media and files",
    "Animations": "media and files",
    "Audios": "media and files",
    "Videos": "media and files",
    "VideoNotes": "media and files",
    "VoiceNotes": "media and files",
    "Location": "media and files",
    "Venue": "media and files",
    "Contact": "media and files",
    "MessageCover": "media and files",
    "MessageExtendedMedia": "media and files",
    "Dimensions": "media and files",
    "DialogParticipant": "chats and members",
    "DialogAdministrator": "chats and members",
    "ChannelParticipantFilter": "chats and members",
    "DialogInviteLink": "chats and members",
    "BoostManager": "chats and members",
    "ChatManager": "chats and members",
    "DialogManager": "chats and members",
    "DialogPhoto": "chats and members",
    "DialogLocation": "chats and members",
    "DialogEventLog": "chats and members",
    "UserManager": "chats and members",
    "UserId": "chats and members",
    "Usernames": "chats and members",
    "ChatReactions": "chats and members",
    "Birthdate": "chats and members",
    "PeerColor": "chats and members",
    "EmojiStatus": "chats and members",
    "ProfileTab": "chats and members",
    "MessageEntity": "messages",
    "InputMessageText": "messages",
    "Message": "messages",
    "DraftMessage": "messages",
    "Poll": "messages",
    "ToDo": "messages",
    "Reaction": "messages",
    "RichMessage": "messages",
    "RichText": "messages",
    "SuggestedPost": "messages",
    "FactCheck": "messages",
    "Game": "bot settings, webhooks and misc",
    "Bot": "bot settings, webhooks and misc",
}
"""The area of a td file by the start of its name (the longest matching key wins); a file without one, and the
mixed files (:data:`MIXED_FILES`), take the area of their text's words (:data:`WORD_AREAS`)."""

MIXED_FILES = frozenset(
    {
        "telegram-bot-api/Client.cpp",
        "td/td/telegram/MessagesManager.cpp",
        "td/td/telegram/MessageQueryManager.cpp",
        "td/td/telegram/MessageContent.cpp",
        "td/td/telegram/ChatManager.cpp",
        "td/td/telegram/DialogManager.cpp",
        "td/td/telegram/UserManager.cpp",
        "td/td/telegram/Requests.cpp",
        "td/td/telegram/Td.cpp",
        "td/td/telegram/UpdatesManager.cpp",
        "td/td/telegram/InlineMessageManager.cpp",
    }
)
"""Files serving many areas: each text goes by its own words."""

WORD_AREAS: tuple[tuple[str, str], ...] = (
    (r"webhook|getupdates|\bcommand|\bgame|passport|managed bot", "bot settings, webhooks and misc"),
    (r"\btopic", "forum topics"),
    (
        r"invoice|payment|\bstars?\b|shipping|checkout|pre-checkout|refund|subscription|currency|\bprice|paid",
        "payments and stars",
    ),
    (r"sticker|custom emoji|\bmask", "stickers"),
    (r"inline|callback|web ?app|keyboard|button|prepared|widget|\bquery\b", "inline, callbacks and web apps"),
    (r"business|gift|\bstor(?:y|ies)\b|verif", "business, gifts and stories"),
    (
        r"\bfile|photo|video|audio|voice|document|animation|thumbnail|\bmedia|upload|\burl\b|location|venue|contact"
        r"|\bcover|album|\bdice\b",
        "media and files",
    ),
    (
        r"\bchat\b|chats|member|administrator|\badmin|rights|\bban|invite|join|boost|\buser|supergroup|channel|group"
        r"|\btitle|description|permission|slow mode|\bpin|\bsender",
        "chats and members",
    ),
    (
        r"message|\btext|entit|reply|\bpoll|reaction|draft|checklist|to-?do|forward|caption|parse|quote|\bcopy",
        "messages",
    ),
)
"""Words of a text (and of its function's name) → area, the first match wins; no match → the last area."""

_PARSER_HEADER = re.compile(r"^(?:template\s*<[^{}]*?>\s*)?(?:static\s+)?(?:td::)?(?:Result\s*<|Status\s)")


def _parsers(source: _Source) -> frozenset[str]:
    """The request parsers of Client.cpp: its functions returning ``td::Result<…>`` or ``td::Status``, which turn
    the parameters of a method into td objects."""
    return frozenset(
        _function_name(source.enclosing(block.start + 1))
        for block in source.blocks
        if block.kind == "function" and _PARSER_HEADER.match(block.header)
    )


def _area(file: str, function: str, text: str, parsers: frozenset[str] = frozenset()) -> str:
    """The area of an error text: Client.cpp's request parsers (:func:`_parsers`) are ``request parsing``; a td file
    by :data:`FILE_AREAS`; the rest by :data:`WORD_AREAS`."""
    if file == CLIENT and function in parsers:
        return "request parsing"
    if file not in MIXED_FILES and file.startswith(TD_PREFIX):
        name = file[len(TD_PREFIX) :]
        keys = [key for key in FILE_AREAS if name.startswith(key)]
        if keys:
            return FILE_AREAS[max(keys, key=len)]
    name = function.rsplit("::", 1)[-1]
    words = f"{text} {'' if name in _ERROR_FUNCTIONS else name}".replace("_", " ").lower()
    for regex, area in WORD_AREAS:
        if re.search(regex, words):
            return area
    return AREAS[-1]


# -- the catalogue -----------------------------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class Entry:
    """One error of the catalogue: the HTTP code, the lower-case pattern a description is matched by, the texts as
    sent (``…`` for a part built at run time), where they come from and the area."""

    error_code: int
    pattern: str
    texts: tuple[str, ...]
    sources: tuple[str, ...]
    area: str
    mtproto: bool = False

    def to_json(self) -> dict[str, object]:
        data: dict[str, object] = {
            "area": self.area,
            "error_code": self.error_code,
            "pattern": self.pattern,
        }
        if self.mtproto:
            data["mtproto"] = True
        data["sources"] = list(self.sources)
        data["texts"] = list(self.texts)
        return data


@dataclass(slots=True)
class Catalogue:
    """The kept entries and the count of left-out sites by reason (for the run's report and the tests)."""

    entries: list[Entry]
    left_out: dict[str, int]
    left_out_sites: list[tuple[Site, str]]


HEADER_SUFFIX = ".h"


def scan_sources(files: Mapping[str, str]) -> tuple[list[Site], list[_Rename], dict[str, _Source]]:
    """Every site and rename of the given sources (path in the checkout → text), and the parsed sources. A header
    (``Client.h``) is no source of its own: it only gives the string defaults of its declarations to the ``.cpp`` of
    its name (:func:`_declarations`)."""
    headers = {path: _load(path, files[path]) for path in sorted(files) if path.endswith(HEADER_SUFFIX)}
    sources = {path: _load(path, files[path]) for path in sorted(files) if not path.endswith(HEADER_SUFFIX)}
    for path, source in sources.items():
        header = headers.get(path.removesuffix(".cpp") + HEADER_SUFFIX)
        for own in (header, source):
            for name, declarations in ({} if own is None else _declarations(own)).items():
                source.defaults.setdefault(name, []).extend(declarations)
    sites: list[Site] = []
    renames: list[_Rename] = []
    for source in sources.values():
        sites += _scan(source)
        renames += _renames(source)
    return sites, renames, sources


# -- reachability: the functions a request of Client.cpp can run -------------------------------------------------

MAX_NAME_DEFINITIONS = 10
"""A call by a bare name is followed to every function of that name only when at most this many are defined; the
names defined everywhere (``send``, ``on_result``, ``on_error``, ``do_run``, ``parse``, ``store`` …) are methods of
the local query and request classes, which are reached where the class is named (``create_handler<SendMessageQuery>``)
instead."""

_IDENTIFIER = re.compile(r"\b([A-Za-z_]\w*)\b(?=(\s*(?:<[^;{}()]*?>)?\s*\()?)")
_QUALIFIED = re.compile(r"\b([A-Za-z_]\w*)::(~?[A-Za-z_]\w*)")
_REQUEST_TYPE = re.compile(r"td_api::(\w+)\s*&")
_CLIENT_REQUEST = re.compile(r"make_object<td_api::([a-z]\w*)>")
REQUEST_HANDLERS = frozenset({"Requests::on_request", "SynchronousRequests::do_request"})
"""td's handlers of the ``td_api`` requests, one overload per request type."""
SETUP_REQUESTS = frozenset({"setTdlibParameters", "checkAuthenticationBotToken", "getOption"})
"""``td_api`` requests Client.cpp makes for its own start-up, never for a bot's method: not roots."""
CLIENT_SETUP_FUNCTIONS = frozenset({"Client::log_out", "Client::on_update_authorization_state"})
"""Functions of Client.cpp that run the server's own authorization: their texts are no answer to a method (a bot
gets ``Unauthorized: invalid api-id/api-hash`` or a 429 instead)."""


def reachable_functions(sources: Mapping[str, _Source]) -> set[tuple[str, int]]:
    """The functions (file, body start) a bot's request can run: every function of Client.cpp, and from the
    ``Requests::on_request`` of each ``td_api`` request Client.cpp makes, every function called by name (a name
    defined more than :data:`MAX_NAME_DEFINITIONS` times excepted), named with its class (``Class::name``, also
    ``&Class::name`` passed to ``send_closure``), and the methods written in the body of a class of the sources (the
    query and request classes) where the class is named."""
    functions: list[tuple[str, _Block, str]] = []
    local_classes: set[str] = set()
    for path, source in sources.items():
        for block in source.blocks:
            if block.kind == "function":
                functions.append((path, block, _function_name(source.enclosing(block.start + 1))))
            elif block.kind == "class":
                local_classes.add(block.name)
    by_name: dict[str, list[int]] = {}
    by_qualified: dict[str, list[int]] = {}
    by_class: dict[str, list[int]] = {}
    for index, (path, block, qualified) in enumerate(functions):
        if qualified in REQUEST_HANDLERS:
            continue  # one overload per request: entered only as a root, never by its shared name
        by_name.setdefault(qualified.rsplit("::", 1)[-1], []).append(index)
        by_qualified.setdefault(qualified, []).append(index)
        owner = next((b for b in reversed(sources[path].enclosing(block.start)) if b.kind != "namespace"), None)
        if owner is not None and owner.kind == "class":
            by_class.setdefault(owner.name, []).append(index)  # a method written in its class's body
    client = sources.get(CLIENT)
    requests = set(_CLIENT_REQUEST.findall(client.text)) if client else set()
    roots: list[int] = []
    for index, (path, block, qualified) in enumerate(functions):
        if path == CLIENT:
            if qualified not in CLIENT_SETUP_FUNCTIONS:
                roots.append(index)
        elif qualified in REQUEST_HANDLERS:
            match = _REQUEST_TYPE.search(block.header)
            if match and match.group(1) in requests and match.group(1) not in SETUP_REQUESTS:
                roots.append(index)
    seen = set(roots)
    stack = list(roots)
    while stack:
        path, block, _ = functions[stack.pop()]
        body = sources[path].masked[block.start : block.end]
        found: list[int] = []
        for owner, name in _QUALIFIED.findall(body):
            found += by_qualified.get(f"{owner}::{name}", [])
        for match in _IDENTIFIER.finditer(body):
            name = match.group(1)
            if match.group(2) and len(by_name.get(name, ())) <= MAX_NAME_DEFINITIONS:
                found += by_name.get(name, [])
            if name in local_classes:
                found += by_class.get(name, [])
        for index in found:
            if index not in seen and not (
                functions[index][0] == CLIENT and functions[index][2] in CLIENT_SETUP_FUNCTIONS
            ):
                seen.add(index)
                stack.append(index)
    return {(functions[index][0], functions[index][1].start) for index in seen}


def _user_only_file(path: str) -> bool:
    return path.startswith(TD_PREFIX) and path[len(TD_PREFIX) :] in USER_ONLY_FILES


def _source_key(source: str) -> tuple[str, int]:
    path, _, line = source.rpartition(":")
    return path, int(line)


def build_catalogue(files: Mapping[str, str], *, reachability: bool = True) -> Catalogue:
    """The catalogue of the given sources (path in the checkout → text). ``reachability=False`` keeps the texts of
    functions no request reaches (for excerpts that hold no complete call chain, as the tests' fixtures)."""
    sites, renames, sources = scan_sources(files)
    reached = reachable_functions(sources) if reachability else None
    parsers = _parsers(sources[CLIENT]) if CLIENT in sources else frozenset()
    # the codes Client.cpp's fail_query_with_error renames never reach a bot as they are
    client_renames = {
        code
        for rename in renames
        if rename.file == CLIENT and rename.function.endswith("fail_query_with_error")
        for code in rename.codes
    }
    # the renamed texts are sites of their own, sent through fail_query_with_error like any td text
    for rename in renames:
        for text in rename.texts:
            code = rename.error_code or 400
            sites.append(Site(rename.file, rename.line, code, (text,), rename.function, scope=rename.scope))
    grouped: dict[tuple[int, str], dict[str, set[str]]] = {}
    areas: dict[tuple[int, str], list[str]] = {}
    left_out: dict[str, int] = {}
    left_out_sites: list[tuple[Site, str]] = []

    def leave_out(site: Site, reason: str) -> None:
        left_out[reason] = left_out.get(reason, 0) + 1
        left_out_sites.append((site, reason))

    for site in sites:
        if _user_only_file(site.file):
            leave_out(site, "user-only file")
            continue
        if site.excluded:
            leave_out(site, site.excluded)
            continue
        if site.file == CLIENT and site.function in CLIENT_SETUP_FUNCTIONS:
            leave_out(site, "server start-up")
            continue
        if reached is not None and site.scope >= 0 and (site.file, site.scope) not in reached:
            leave_out(site, "not reached from a request")
            continue
        if site.raw and site.parts[0] in client_renames:
            leave_out(site, "renamed by Client.cpp")
            continue
        if any(re.search(USER_ONLY_WORDS, part, re.IGNORECASE) for part in site.parts):
            leave_out(site, "secret chats")
            continue
        code, reason = _http_code(site)
        if reason:
            leave_out(site, reason)
            continue
        as_written = site.final_code is not None
        parts = site.parts
        if not as_written and code == 400 and len(parts) == 1 and parts[0] in client_renames:
            leave_out(site, "renamed by Client.cpp")
            continue
        first = _sent_text(code, parts[0], as_written=as_written) if parts[0] != PLACEHOLDER else PREFIXES[code] + ": "
        text = first + "".join(parts[1:]) if parts[0] != PLACEHOLDER else first + "".join(parts)
        pattern_parts = (first, *parts[1:]) if parts[0] != PLACEHOLDER else parts
        pattern, reason = _pattern(pattern_parts)
        if reason:
            leave_out(site, reason)
            continue
        key = (code, pattern)
        bucket = grouped.setdefault(key, {"texts": set(), "sources": set()})
        bucket["texts"].add(text)
        bucket["sources"].add(f"{site.file}:{site.line}")
        areas.setdefault(key, []).append(_area(site.file, site.function, "".join(parts), parsers))
    entries = []
    for key in sorted(grouped):
        votes = areas[key]
        area = min(set(votes), key=lambda a: (-votes.count(a), AREAS.index(a)))
        bucket = grouped[key]
        entries.append(
            Entry(
                key[0],
                key[1],
                tuple(sorted(bucket["texts"])),
                tuple(sorted(bucket["sources"], key=_source_key)),
                area,
                bool(_MTPROTO_CODE.fullmatch(key[1].upper())),
            )
        )
    return Catalogue(entries, dict(sorted(left_out.items())), left_out_sites)


def catalogue_json(catalogue: Catalogue, pin: Mapping[str, object] | None = None) -> str:
    """The committed JSON: the pinned commits, then the entries sorted by code and pattern; two-space, LF."""
    data: dict[str, object] = {}
    if pin is not None:
        data["sources"] = pin
    data["errors"] = [entry.to_json() for entry in catalogue.entries]
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def extract(files: Mapping[str, str], pin: Mapping[str, object]) -> tuple[Catalogue, str]:
    """The catalogue of the pinned sources ``files`` and its committed JSON, headed by the pin's commits (``pin`` is
    ``spec/error_sources.json`` as loaded JSON): what this command and the daily job (``codegen.update``) write."""
    catalogue = build_catalogue(files)
    header = {"repository": pin["repository"], "commit": pin["commit"], "submodules": pin["submodules"]}
    return catalogue, catalogue_json(catalogue, header)


def read_catalogue(data: bytes | str) -> list[Entry]:
    """The entries of a catalogue written by :func:`catalogue_json` (``spec/bot_api_errors.json``), in file order."""
    loaded = json.loads(data)
    return [
        Entry(
            int(item["error_code"]),
            str(item["pattern"]),
            tuple(item["texts"]),
            tuple(item["sources"]),
            str(item["area"]),
            bool(item.get("mtproto", False)),
        )
        for item in loaded["errors"]
    ]


def match_named(entries: Iterable[Entry], named: Iterable[tuple[str, int, str]]) -> dict[str, list[Entry]]:
    """The catalogue entries of each named error (name, code, pattern): the entries whose texts the lookup of
    DEC-020 gives that name, the longest matching pattern of the code winning."""
    rows = sorted(named, key=lambda row: (row[1], -len(row[2]), row[2]))
    found: dict[str, list[Entry]] = {name: [] for name, _, _ in rows}
    for entry in entries:
        for text in entry.texts:
            lower = text.lower()
            row = next((r for r in rows if r[1] == entry.error_code and r[2] in lower), None)
            if row is not None and entry not in found[row[0]]:
                found[row[0]].append(entry)
    return found


def read_sources(root: Path, pin: Mapping[str, object]) -> dict[str, str]:
    """The pinned files under ``root`` (path in the checkout → text); a missing file fails naming it."""
    files = pin.get("files")
    if not isinstance(files, dict):
        raise ValueError("the pin has no files")
    texts: dict[str, str] = {}
    for path in sorted(files):
        file = root / str(path)
        if not file.is_file():
            raise FileNotFoundError(f"{file} is missing: run python -m codegen.fetch_errors first")
        texts[str(path)] = file.read_text(encoding="utf-8")
    return texts


def area_counts(entries: Sequence[Entry]) -> dict[str, int]:
    return {area: sum(1 for e in entries if e.area == area) for area in AREAS}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--sources", type=Path, default=DEFAULT_SOURCES, help="the fetched sources")
    parser.add_argument("--pin-file", type=Path, default=PIN_PATH, help=argparse.SUPPRESS)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="the catalogue to write")
    args = parser.parse_args(argv)
    pin = json.loads(args.pin_file.read_text(encoding="utf-8"))
    try:
        files = read_sources(args.sources, pin)
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    catalogue, text = extract(files, pin)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(text.encode("utf-8"))
    print(f"{len(catalogue.entries)} errors in {args.output}")
    for area, count in area_counts(catalogue.entries).items():
        print(f"  {area}: {count}")
    print("left out: " + ", ".join(f"{reason} {count}" for reason, count in catalogue.left_out.items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
