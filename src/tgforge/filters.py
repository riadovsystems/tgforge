"""The filter engine behind the keyword arguments of the ``on_<kind>`` decorators (DEC-041, DEC-042, DEC-053 … DEC-057,
DEC-077, DEC-093).

Each filter has a builder registered in :data:`_BUILDERS` under its argument name. When a decorator is called,
:func:`build_checks` checks that the kind takes every given filter (``KIND_FILTERS`` of the generated
``handlers.py``), drops the ones left at ``None`` and builds one :class:`Check` per filter, in the order of
:data:`_BUILDERS`: cheap payload filters first, then ``state=`` (one storage read per update, shared with
``context.state``), ``admin_only=`` (a request), ``func=``, then ``throttle=``. A builder may return
``None`` for a value that filters nothing (``admin_only=False``). A handler runs only if all its checks pass (AND); a
list value of one filter means any of its values (OR). An empty list is a ``ValueError``, a value of the wrong type
a ``TypeError``, an unknown value (``chat_type="privat"``) a ``ValueError``, all when the decorator is called.

A check returns a truth value, or an awaitable of one (``func=``, ``commands=`` and ``admin_only=`` on ``AsyncBot``);
the dispatcher awaits it on ``AsyncBot`` and rejects it on ``Bot``. A check with ``takes_state`` (``state=``) is called
with the update's state session instead of the payload, its record already readable (DEC-077).

``throttle=`` (DEC-093) is not a test of the payload: its check carries a :class:`Throttle`, which the dispatcher asks
once every other check of the handler passed, with the update's state key (DEC-068, DEC-082). This module is internal
(DEC-033): users reach it only through the decorators.
"""

from __future__ import annotations

import inspect
import math
import re
import threading
import time
from collections import OrderedDict
from collections.abc import Awaitable, Callable, Sequence
from typing import Any, Final, Literal, NamedTuple, Protocol, cast, get_args

from tgforge._checks import closest
from tgforge._generated.enums import MessageContent
from tgforge._generated.handlers import CHAT_TYPE_PATHS, CHAT_TYPE_VALUES, KIND_FILTERS
from tgforge._generated.types import CallbackQuery, Chat, Message
from tgforge._generated.updates import UPDATE_KIND_TYPES, UpdateKind
from tgforge._properties import leading_command

__all__: list[str] = []

_CONTENT_VALUES: Final[tuple[str, ...]] = get_args(MessageContent)


class Check(NamedTuple):
    """One built filter of a handler: ``test(payload)`` is true (or an awaitable of true) when the filter passes."""

    name: str
    """How errors name the filter: ``chat_type=``, ``func=<qualified name>``."""
    test: Callable[[Any], object]
    takes_state: bool = False
    """``test`` takes the update's state session (``key`` and ``state``, DEC-076) instead of the payload: the dispatcher
    makes the session and, on ``AsyncBot`` over a storage it cannot read lazily, awaits its read first (DEC-077)."""
    throttle: Throttle | None = None
    """The window of ``throttle=`` (DEC-093): the dispatcher asks it after the handler's other checks instead of calling
    ``test``."""


class Owner(NamedTuple):
    """What a builder may ask of the bot it builds a filter for; the bot passes its own (DEC-124)."""

    name: str
    """How errors name the bot: its class name (``Bot``, ``AsyncBot``)."""
    is_async: bool
    """The bot awaits checks (``AsyncBot``)."""
    bot_usernames: Callable[[], frozenset[str] | Awaitable[frozenset[str]]]
    """The bot's usernames, lowercased, from one cached ``get_me()`` (awaitable on ``AsyncBot``; DEC-054)."""
    is_chat_admin: Callable[[int, int], bool | Awaitable[bool]]
    """``(chat_id, user_id)``: the user is the creator or an administrator of the chat, by ``get_chat_member()``
    (awaitable on ``AsyncBot``; DEC-057)."""


Builder = Callable[[Owner, UpdateKind, Any], "Check | None"]
"""Builds the :class:`Check` of one filter from the bot, the kind and the argument (not ``None``); ``None`` when the
value filters nothing."""

_BUILDERS: Final[dict[str, Builder]] = {}
"""Filter name → builder, in check order."""


def _builder(name: str) -> Callable[[Builder], Builder]:
    def register(build: Builder) -> Builder:
        _BUILDERS[name] = build
        return build

    return register


def qualified_name(obj: object) -> str:
    """How an error message names a handler or a filter: its qualified name, or its ``repr``."""
    name = getattr(obj, "__qualname__", None)
    return name if isinstance(name, str) else repr(obj)


def is_async(obj: object) -> bool:
    """``obj`` is an ``async def`` function (also wrapped in ``functools.partial``) or has an ``async def __call__``."""
    call = type(obj).__call__ if callable(obj) and not inspect.isroutine(obj) else None
    return inspect.iscoroutinefunction(obj) or inspect.iscoroutinefunction(call)


def build_checks(owner: Owner, kind: UpdateKind, filters: dict[str, Any]) -> tuple[Check, ...]:
    """The checks of one handler of ``kind`` from the decorator's filter arguments (``None`` means not given)."""
    accepted = KIND_FILTERS[kind]
    if unknown := sorted(name for name in filters if name not in accepted):
        guess = closest(unknown[0], accepted)
        hint = f"; did you mean {guess}=?" if guess else ""
        raise TypeError(
            f"on_{kind} takes no filter {', '.join(f'{name}=' for name in unknown)}{hint} "
            f"(its filters: {', '.join(f'{name}=' for name in accepted)})"
        )
    built = (build(owner, kind, filters[name]) for name, build in _BUILDERS.items() if filters.get(name) is not None)
    return tuple(check for check in built if check is not None)


def _strings(name: str, value: object) -> tuple[str, ...]:
    """One ``str`` or a non-empty sequence of them (a list or tuple), as a tuple; anything else is an error."""
    if isinstance(value, str):
        values: tuple[object, ...] = (value,)
    elif isinstance(value, Sequence) and not isinstance(value, bytes | bytearray):
        values = tuple(cast("Sequence[object]", value))
        if not values:
            raise ValueError(f"{name}= is an empty list, which matches nothing; leave {name}= out to match all")
    else:
        raise TypeError(f"{name}= takes a string or a list of strings, not {type(value).__name__}")
    strings: list[str] = []
    for item in values:
        if not isinstance(item, str):
            raise TypeError(f"{name}= takes a string or a list of strings, not a list with {type(item).__name__}")
        strings.append(item)
    return tuple(strings)


def string_values(name: str, value: object, allowed: Sequence[str], where: str | None = None) -> frozenset[str]:
    """The values of a string filter: one ``str`` or a non-empty sequence of them, each one of ``allowed``.

    An error for an unknown value lists ``allowed``, or points to ``where`` (a long list such as ``MessageContent``).
    """
    values = _strings(name, value)
    for item in values:
        if item not in allowed:
            known = f"one of the values of {where}" if where else f"one of: {', '.join(allowed)}"
            guess = closest(item, allowed)
            hint = f"; did you mean {name}={guess!r}?" if guess else ""
            raise ValueError(f"{name}={item!r} is not {known}{hint}")
    return frozenset(values)


def _walk(payload: object, path: tuple[str, ...]) -> object:
    """The value at ``path`` (attribute names) from ``payload``; ``None`` if any step is missing or ``None``."""
    value = payload
    for attribute in path:
        value = getattr(value, attribute, None)
        if value is None:
            return None
    return value


@_builder("chat_type")
def _chat_type(owner: Owner, kind: UpdateKind, value: Any) -> Check:
    """The type of the chat the update belongs to is one of the values; no chat (an inline callback) never matches."""
    wanted = string_values("chat_type", value, CHAT_TYPE_VALUES[kind])
    paths = CHAT_TYPE_PATHS[kind]

    def test(payload: object) -> bool:
        for path in paths:
            found = _walk(payload, path)
            if found is not None:
                return found in wanted
        return False

    return Check("chat_type=", test)


@_builder("content")
def _content(owner: Owner, kind: UpdateKind, value: Any) -> Check:
    """The message has one of the contents: its field of that name is set."""
    names = tuple(sorted(string_values("content", value, _CONTENT_VALUES, "tgforge.enums.MessageContent")))

    def test(payload: object) -> bool:
        return any(getattr(payload, name, None) is not None for name in names)

    return Check("content=", test)


_COMMAND: Final = re.compile(r"[a-z0-9_]{1,32}")
"""A command as ``setMyCommands`` takes it: 1-32 lowercase English letters, digits and underscores."""


def _leading_command(payload: object) -> tuple[str, str] | None:
    """``(command, username)`` of the ``bot_command`` entity at offset 0 of the text, lowercased; ``username`` is
    ``""`` for ``/start``. ``None`` when the text does not start with a command entity (no text, a caption, or a
    command later in the text)."""
    found = leading_command(payload)
    return None if found is None else found[:2]


@_builder("commands")
def _commands(owner: Owner, kind: UpdateKind, value: Any) -> Check:
    """The message text starts with ``/cmd`` or ``/cmd@<this bot>``; a command for another bot never matches (DEC-054).

    The bot's usernames come from one cached ``get_me()``, called only for a command that names a bot.
    """
    wanted = frozenset(_strings("commands", value))
    for item in sorted(wanted):
        if item.startswith("/"):
            raise ValueError(f"commands={item!r}: give the command without the leading /, as {item[1:]!r}")
        if "@" in item:
            raise ValueError(
                f"commands={item!r}: give the command without @username; commands for this bot are recognised by "
                "its username"
            )
        if not _COMMAND.fullmatch(item):
            raise ValueError(
                f"commands={item!r} is not a bot command: 1-32 lowercase English letters, digits and underscores "
                "(as setMyCommands takes them; the message text is matched case-insensitively)"
            )

    def test(payload: object) -> bool | Awaitable[bool]:
        found = _leading_command(payload)
        if found is None or found[0] not in wanted:
            return False
        username = found[1]
        if not username:
            return True
        usernames = owner.bot_usernames()
        if isinstance(usernames, frozenset):
            return username in usernames

        async def addressed() -> bool:
            return username in await usernames

        return addressed()

    return Check("commands=", test)


@_builder("text")
def _text(owner: Owner, kind: UpdateKind, value: Any) -> Check:
    """The message text equals one of the values exactly (case and whitespace count); captions are not matched
    (DEC-055)."""
    wanted = frozenset(_strings("text", value))
    if "" in wanted:
        raise ValueError("text='' never matches: a message text is never empty; leave text= out to match all")

    def test(payload: object) -> bool:
        return getattr(payload, "text", None) in wanted

    return Check("text=", test)


def _is_pattern(value: object) -> bool:
    """``value`` is a compiled pattern (of ``str`` or of ``bytes``)."""
    return isinstance(value, re.Pattern)


def _patterns(value: object) -> tuple[re.Pattern[str], ...]:
    """One ``str`` or compiled ``re.Pattern[str]``, or a non-empty sequence of them, compiled (a ``str`` with no
    flags: inline flags such as ``(?i)`` or a compiled pattern carry them; DEC-055)."""
    items: tuple[object, ...]
    if isinstance(value, str) or _is_pattern(value):
        items = (value,)
    elif isinstance(value, Sequence) and not isinstance(value, bytes | bytearray):
        items = tuple(cast("Sequence[object]", value))
        if not items:
            raise ValueError("regexp= is an empty list, which matches nothing; leave regexp= out to match all")
    else:
        raise TypeError(
            f"regexp= takes a pattern (a str or a compiled re.Pattern) or a list of them, not {type(value).__name__}"
        )
    patterns: list[re.Pattern[str]] = []
    for item in items:
        if _is_pattern(item):
            compiled = cast("re.Pattern[Any]", item)  # of str or of bytes, told apart by its pattern
            if not isinstance(compiled.pattern, str):
                raise TypeError(f"regexp={item!r} is a bytes pattern; the message text is a str")
            patterns.append(compiled)
        elif isinstance(item, str):
            try:
                patterns.append(re.compile(item))
            except re.error as error:
                raise ValueError(f"regexp={item!r} is not a valid regular expression: {error}") from error
        else:
            raise TypeError(f"regexp= takes a pattern or a list of patterns, not a list with {type(item).__name__}")
    return tuple(patterns)


@_builder("regexp")
def _regexp(owner: Owner, kind: UpdateKind, value: Any) -> Check:
    """``re.search`` of one of the patterns finds a match in the message text; captions are not matched (DEC-055)."""
    patterns = _patterns(value)

    def test(payload: object) -> bool:
        text = getattr(payload, "text", None)
        return text is not None and any(pattern.search(text) for pattern in patterns)

    return Check("regexp=", test)


_CALLBACK_DATA_BYTES: Final = 64
"""``callback_data`` of an inline keyboard button is 1-64 bytes, so longer or empty values could never match."""


def _callback_strings(name: str, value: object) -> frozenset[str]:
    """The values of ``data=`` / ``prefix=``: strings of 1-64 UTF-8 bytes, as callback data can be (DEC-056)."""
    values = frozenset(_strings(name, value))
    for item in sorted(values):
        if not item:
            raise ValueError(
                f"{name}='' would match {'nothing' if name == 'data' else 'any callback data'}: callback data is "
                f"never empty; leave {name}= out, or use func=lambda query: query.data is not None"
            )
        if len(item.encode()) > _CALLBACK_DATA_BYTES:
            raise ValueError(
                f"{name}={item[:20]!r}... is longer than {_CALLBACK_DATA_BYTES} bytes in UTF-8, and callback data "
                "never is: give buttons short data (a key; keep the payload in state or a database) and match that"
            )
    return values


@_builder("data")
def _data(owner: Owner, kind: UpdateKind, value: Any) -> Check:
    """The callback data equals one of the values exactly; a query without data (a game) never matches (DEC-056)."""
    wanted = _callback_strings("data", value)

    def test(payload: object) -> bool:
        return getattr(payload, "data", None) in wanted

    return Check("data=", test)


@_builder("prefix")
def _prefix(owner: Owner, kind: UpdateKind, value: Any) -> Check:
    """The callback data starts with one of the values; a query without data never matches (DEC-056)."""
    prefixes = tuple(sorted(_callback_strings("prefix", value)))

    def test(payload: object) -> bool:
        data = getattr(payload, "data", None)
        return data is not None and data.startswith(prefixes)

    return Check("prefix=", test)


class _StateSession(Protocol):
    """What a ``state=`` check reads of the update's session (``tgforge.state._session``, DEC-076)."""

    @property
    def key(self) -> str | None: ...

    @property
    def state(self) -> str | None: ...


_NO_STATE: Final = ""
"""``state=""``: matches only when no state is set (DEC-069)."""
_ANY_STATE: Final = "*"
"""``state="*"``: matches any state that is set (DEC-069)."""


@_builder("state")
def _state(owner: Owner, kind: UpdateKind, value: Any) -> Check:
    """The state of the update's author in its chat is one of the values: a name, ``""`` (no state) or ``"*"`` (any set
    state); an update without a state key never matches and reads nothing (DEC-069, DEC-077)."""
    # A StrEnum member is a str: kept as its plain value, as the storage keeps it (DEC-074).
    wanted = frozenset(str.__str__(item) for item in _strings("state", value))
    no_state, any_state = _NO_STATE in wanted, _ANY_STATE in wanted

    def test(session: _StateSession) -> bool:
        if session.key is None:
            return False
        state = session.state
        if state is None:
            return no_state
        return any_state or state in wanted

    return Check("state=", test, takes_state=True)


def _admin_target(payload: Message | CallbackQuery) -> tuple[int, int] | bool:
    """``(chat_id, user_id)`` whose membership decides ``admin_only=``, or the answer when no request is needed
    (DEC-057): a private chat or no chat never matches; a message sent on behalf of a chat matches only if that chat is
    the message's own chat (an anonymous group administrator, a channel post)."""
    chat: Chat | None
    if isinstance(payload, CallbackQuery):
        chat = payload.message.chat if payload.message is not None else None
        user = payload.from_user
    else:
        chat = payload.chat
        if payload.sender_chat is not None:
            return chat.type != "private" and payload.sender_chat.id == chat.id
        user = payload.from_user
    if chat is None or chat.type == "private" or user is None:
        return False
    return chat.id, user.id


@_builder("admin_only")
def _admin_only(owner: Owner, kind: UpdateKind, value: Any) -> Check | None:
    """The author is the creator or an administrator of the chat, asked by ``getChatMember`` once per dispatch (the
    parts of an album share it, DEC-109; not cached across updates); ``admin_only=False`` filters nothing (DEC-057)."""
    if not isinstance(value, bool):
        raise TypeError(f"admin_only= takes True or False, not {type(value).__name__}")
    if not value:
        return None
    if UPDATE_KIND_TYPES[kind] not in (Message, CallbackQuery):  # pragma: no cover - KIND_FILTERS rejects it first
        raise TypeError(f"on_{kind} takes no filter admin_only=")

    def test(payload: Message | CallbackQuery) -> bool | Awaitable[bool]:
        target = _admin_target(payload)
        if isinstance(target, bool):
            return target
        return owner.is_chat_admin(*target)

    return Check("admin_only=", test)


@_builder("func")
def _func(owner: Owner, kind: UpdateKind, value: Any) -> Check:
    """Any callable of the payload (DEC-052): a plain ``def`` on ``Bot``, ``def`` or ``async def`` on ``AsyncBot``."""
    if not callable(value):
        raise TypeError(f"func= must be a callable taking the payload, not {type(value).__name__}")
    if not owner.is_async and is_async(value):
        raise TypeError(
            f"func={qualified_name(value)} is an async def, but {owner.name} takes plain def filters "
            "(its result would be a coroutine, always true); make it a plain def or use AsyncBot"
        )
    return Check(f"func={qualified_name(value)}", value)


def _throttle_clock() -> float:
    """The clock of ``throttle=``, in seconds (DEC-093); looked up at call time so that tests can replace it."""
    return time.monotonic()


Verdict = Literal["run", "notify", "skip"]
"""What :meth:`Throttle.hit` decides: run the handler, hand the update to ``on_throttled`` (the first one throttled in
the window), or skip it silently."""


class Throttle:
    """The windows of one ``throttle=`` handler, by state key: the handler runs at most once per ``seconds`` for a key
    (DEC-093).

    A window starts when the handler is let run and lasts ``seconds``; the first update of the key inside it is
    ``"notify"``, later ones ``"skip"``. Windows that ended are dropped at the next hit, so memory holds only the keys
    whose window is open. One lock guards the windows: the worker threads of ``Bot`` and tasks of ``AsyncBot`` alike (no
    ``await`` inside).
    """

    __slots__ = ("_lock", "_windows", "seconds")

    def __init__(self, seconds: float) -> None:
        self.seconds = seconds
        self._lock = threading.Lock()
        # key -> [start, notified], oldest start first (a reset window moves to the end)
        self._windows: OrderedDict[str, list[Any]] = OrderedDict()

    def __len__(self) -> int:
        return len(self._windows)

    def hit(self, key: str) -> Verdict:
        """Count one update of ``key`` that passed every other filter of the handler."""
        now = _throttle_clock()
        with self._lock:
            windows = self._windows
            while windows:
                start, _ = next(iter(windows.values()))
                if now - start < self.seconds:
                    break
                windows.popitem(last=False)
            window = windows.get(key)
            if window is None:
                windows[key] = [now, False]
                return "run"
            if window[1]:
                return "skip"
            window[1] = True
            return "notify"


@_builder("throttle")
def _throttle(owner: Owner, kind: UpdateKind, value: Any) -> Check:
    """At most one run of the handler per ``value`` seconds for each user in each chat (DEC-093); a positive number."""
    if isinstance(value, bool) or not isinstance(value, int | float):
        raise TypeError(f"throttle= takes a number of seconds, not {type(value).__name__}")
    if not math.isfinite(value) or value <= 0:
        raise ValueError(f"throttle= takes a positive number of seconds, not {value!r}; leave it out to not throttle")
    return Check("throttle=", _never_called, throttle=Throttle(float(value)))


def _never_called(payload: object) -> bool:  # pragma: no cover - the dispatcher asks the Throttle instead
    raise RuntimeError("throttle= is not a test of the payload")
