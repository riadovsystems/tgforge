"""Class names for the entries of the error catalogue (DEC-185): ``spec/bot_api_errors.json`` → ``CamelCase``.

Every catalogue entry not covered by a named error of ``spec/overrides.yaml`` gets a name here, whether it has a hint
yet or not, so a name never depends on which entries have hints: a hint added later never renames another class. The
rules, applied to all entries at once, in this order:

1. *Words.* An MTProto code (``REPLY_MARKUP_INVALID``) is split at ``_``; a text is taken as sent (the part its pattern
   matches, in the case of the first text: ``InputFile``, ``URL``), ``'s`` and apostrophes dropped (``can't`` →
   ``cant``), split at anything that is not a letter or a digit. A word in one case is capitalized (``url`` / ``URL`` →
   ``Url``), a mixed-case word keeps its inner capitals (``botCommandScope`` → ``BotCommandScope``); a name that
   would start with a digit starts with :data:`DIGIT_PREFIX`.
2. *Stopwords* (:data:`STOPWORDS`, the articles) are dropped from a text's words, never from an MTProto code.
3. *Length cap.* A name over :data:`MAX_NAME_LENGTH` characters is cut at the end of its first clause (before ``;``,
   ``:``, ``,`` or ``.`` followed by a space) when that leaves two words or more, and then after the last whole
   word that fits; an MTProto code is never cut.
4. *Collisions between entries* (any codes): the colliding names take their next words, one at a time, until they
   differ or have none left; then the entries of a code other than the group's lowest get the name of their code's
   class appended (``…Forbidden``); then a group of one code takes its words with the stopwords; entries still alike
   then fail generation until each one without a class gets a hint with a hand name that says which it is (DEC-191:
   ``CantParseReplyKeyboardButton`` / ``CantParsePreparedKeyboardButton``), never a number.
5. *Names already taken* (the named errors of ``overrides.yaml``, the names ``errors.py`` defines itself, every public
   name of the other generated modules: the Bot API types, the enums, …) get :data:`TAKEN_SUFFIX` appended; the hand
   names win. A name still taken after that fails generation.
6. *Names that exist never change* (ROADMAP API rule 1). An entry whose class exists (its hint in ``overrides.yaml``
   carries the name) keeps that name whatever the other entries are: in rules 4 and 5 only the newcomers take more
   words, a class suffix, the stopwords or a hand name, and a kept name that becomes taken (a new
   Bot API type of that name) fails generation instead of changing.

The order of the catalogue and of ``overrides.yaml`` never matters: every rule depends on the set of entries only.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Collection, Iterable, Mapping, Sequence
from dataclasses import dataclass

from codegen.errors_catalogue import Entry

__all__ = [
    "DIGIT_PREFIX",
    "MAX_NAME_LENGTH",
    "STOPWORDS",
    "TAKEN_SUFFIX",
    "NamingError",
    "Word",
    "entry_names",
    "name_words",
]

STOPWORDS = frozenset({"a", "an", "the"})
"""Words dropped from a text's name (they never tell two errors apart: rule 4 brings them back if they do)."""
MAX_NAME_LENGTH = 50
"""The longest name before rule 3 cuts it (most names are 20-40 characters)."""
DIGIT_PREFIX = "Error"
"""Put before a name that would start with a digit (rule 1)."""
TAKEN_SUFFIX = "Error"
"""Appended to a name that is already taken by a named error, by ``errors.py`` itself or by a generated module."""

_CLAUSE_BREAK = re.compile(r"[;:,.](?=\s|$)")
_SPLIT = re.compile(r"[^A-Za-z0-9]+")


class NamingError(ValueError):
    """Two entries end up with one name, or a name is still taken after rule 5, or a kept name is taken (rule 6)."""


@dataclass(frozen=True, slots=True)
class Word:
    """One word of a name: its ``CamelCase`` form, whether it is a stopword, and its clause (0 for the first)."""

    text: str
    stop: bool
    clause: int


def _camel(word: str) -> str:
    if word.isupper() or word.islower() or word.isdigit():
        return word.capitalize()
    return word[0].upper() + word[1:]


def _as_sent(entry: Entry) -> str:
    """The part of the first text the pattern matches, in the text's own case (the pattern is lower-case)."""
    for text in entry.texts:
        start = text.lower().find(entry.pattern)
        if start >= 0 and len(text) == len(text.lower()):
            return text[start : start + len(entry.pattern)]
    return entry.pattern


def name_words(entry: Entry) -> tuple[Word, ...]:
    """The words of ``entry``'s name, in order (rules 1 and 2 mark the stopwords; they are not dropped here)."""
    if entry.mtproto:
        return tuple(Word(_camel(part), False, 0) for part in entry.pattern.split("_") if part)
    text = _as_sent(entry)
    words: list[Word] = []
    for clause, piece in enumerate(_CLAUSE_BREAK.split(text)):
        piece = re.sub(r"'s\b", "", piece).replace("'", "")
        for word in _SPLIT.split(piece):
            if word:
                words.append(Word(_camel(word), word.lower() in STOPWORDS, clause))
    return tuple(words)


def _content(words: Sequence[Word]) -> tuple[Word, ...]:
    kept = tuple(word for word in words if not word.stop)
    return kept or tuple(words)


def _cut(words: Sequence[Word], mtproto: bool) -> int:
    """How many of the content words ``words`` the capped name keeps (rule 3)."""
    if mtproto or len("".join(word.text for word in words)) <= MAX_NAME_LENGTH:
        return len(words)
    first_clause = sum(1 for word in words if word.clause == words[0].clause)
    if 2 <= first_clause < len(words):
        words = words[:first_clause]
    count, length = 0, 0
    for word in words:
        if count and length + len(word.text) > MAX_NAME_LENGTH:
            break
        count, length = count + 1, length + len(word.text)
    return count


class _State:
    """An entry's name while the rules run: how many content words it keeps, or all words, and its suffix; or the
    name it already has (``fixed``), which no rule changes."""

    __slots__ = ("content", "entry", "fixed", "full", "kept", "suffix", "words")

    def __init__(self, entry: Entry, fixed: str = "") -> None:
        self.entry = entry
        self.words = name_words(entry)
        self.content = _content(self.words)
        self.kept = _cut(self.content, entry.mtproto)
        self.full = False
        self.suffix = ""
        self.fixed = fixed

    def name(self) -> str:
        if self.fixed:
            return self.fixed
        name = "".join(word.text for word in (self.words if self.full else self.content[: self.kept]))
        return (DIGIT_PREFIX if name[:1].isdigit() else "") + name + self.suffix


def _groups(states: dict[Entry, _State]) -> list[list[_State]]:
    by_name: dict[str, list[_State]] = {}
    for state in states.values():
        by_name.setdefault(state.name(), []).append(state)
    return [group for group in by_name.values() if len(group) > 1]


def _resolve(states: dict[Entry, _State], step: Callable[[list[_State]], bool]) -> None:
    """Apply ``step`` to every group of colliding entries, again while any step changes a name."""
    while any([step(group) for group in _groups(states)]):  # a list: every group takes its step each round
        pass


def _more_words(group: list[_State]) -> bool:
    longer = [s for s in group if not s.fixed and not s.full and s.kept < len(s.content)]
    for state in longer:
        state.kept += 1
    return bool(longer)


def _code_class(parent: Callable[[int], str]) -> Callable[[list[_State]], bool]:
    def step(group: list[_State]) -> bool:
        fixed = [state.entry.error_code for state in group if state.fixed]
        keeps = fixed[0] if fixed else min(state.entry.error_code for state in group)
        changed = [state for state in group if not state.fixed and state.entry.error_code != keeps]
        for state in changed:
            state.suffix += parent(state.entry.error_code)
        return bool(changed)

    return step


def _stopwords(group: list[_State]) -> bool:
    changed = [s for s in group if not s.fixed and not s.full and len(s.content) < len(s.words)]
    for state in changed:
        state.full = True
    return bool(changed)


def _unresolved(states: dict[Entry, _State]) -> None:
    """Rule 4's last step: entries the other steps left alike need a hand name in their hints (DEC-191)."""
    for group in _groups(states):
        patterns = ", ".join(repr(state.entry.pattern) for state in group)
        open_ = ", ".join(repr(state.entry.pattern) for state in group if not state.fixed)
        raise NamingError(
            f"the catalogue entries {patterns} are all named {group[0].name()} by the rules: give {open_} a hint "
            "with a hand name that says which one it is (name:, never a number; DEC-191)"
        )


def entry_names(
    entries: Iterable[Entry],
    taken: Collection[str],
    parent: Callable[[int], str],
    fixed: Mapping[Entry, str] | None = None,
) -> dict[Entry, str]:
    """The class name of every entry of ``entries`` and ``fixed`` by rules 1-6; ``parent(code)`` is the class of a code.

    ``fixed`` maps the entries whose class already exists to its name (rule 6): they keep it, and an entry colliding
    with one of them takes the longer form or the suffix instead, else fails, needing a hand name (DEC-191). A fixed
    name that is taken fails.
    """
    fixed = fixed or {}
    entries = sorted(set(entries) | set(fixed), key=lambda e: (e.error_code, e.pattern))
    taken = set(taken)
    for entry, name in fixed.items():
        if name in taken:
            raise NamingError(f"the class {name} of the catalogue entry {entry.pattern!r} is now taken")
    states = {entry: _State(entry, fixed.get(entry, "")) for entry in entries}
    _resolve(states, _more_words)
    _resolve(states, _code_class(parent))
    _resolve(states, _stopwords)
    _unresolved(states)
    for state in states.values():
        if not state.fixed and state.name() in taken:
            state.suffix += TAKEN_SUFFIX
    names = {entry: state.name() for entry, state in states.items()}
    for group in _groups(states):
        patterns = ", ".join(repr(state.entry.pattern) for state in group)
        raise NamingError(f"the catalogue entries {patterns} are all named {group[0].name()}")
    for entry, name in names.items():
        if name in taken:
            raise NamingError(f"the catalogue entry {entry.pattern!r} is named {name}, which is taken")
    return names
