"""The rate limiter's bookkeeping as tables (DEC-085, DEC-101, DEC-162): bookings at given times and the waits they
get back. No clock, no sleep: :meth:`RateLimiter.book` takes the time."""

from __future__ import annotations

import pytest

from tgforge._core.limiter import RateLimiter, limiter_chat

GROUP = 60.0 / 18.0
"""The interval of a group or channel: 20 messages in any minute, 3 at once."""


@pytest.mark.parametrize(
    ("bookings", "waits"),
    [
        # one private chat: 1 per second, no burst
        ([(5, 0.0), (5, 0.0), (5, 0.5), (5, 10.0)], [0.0, 1.0, 1.5, 0.0]),
        ([(5, 0.0), (5, 1.0), (5, 2.0)], [0.0, 0.0, 0.0]),
        ([(5, 0.0), (6, 0.0), (7, 0.0)], [0.0, 0.0, 0.0]),  # other chats are not held back
        # a group: 1 per second as a chat, and 3 at once then one every 60/18 s
        ([(-100, 0.0), (-100, 0.0), (-100, 0.0), (-100, 0.0)], [0.0, 1.0, 2.0, GROUP]),
        (
            [(-100, 0.0), (-100, 1.0), (-100, 2.0), (-100, 3.0), (-100, 4.0)],
            [0.0, 0.0, 0.0, GROUP - 3.0, 2 * GROUP - 4.0],
        ),
        ([("@channel", 0.0), ("@channel", 0.0)], [0.0, 1.0]),  # a username is a channel
        # an id given as a str is the same chat as the int
        ([(5, 0.0), ("5", 0.0), ("-100", 0.0), (-100, 0.0)], [0.0, 1.0, 0.0, 1.0]),
        # the whole bot: 30 in any second
        ([(None, 0.0)] * 30 + [(None, 0.0), (None, 0.5), (None, 1.5)], [0.0] * 30 + [1.0, 0.5, 0.0]),
        ([(chat, 0.0) for chat in range(30)] + [(30, 0.0), (31, 0.25)], [0.0] * 30 + [1.0, 0.75]),
        # a booking with no chat to pace (not an id) counts against the bot only
        ([(True, 0.0), (True, 0.0), (1.5, 0.0)], [0.0, 0.0, 0.0]),
    ],
)
def test_book(bookings: list[tuple[object, float]], waits: list[float]) -> None:
    limiter = RateLimiter()
    assert [limiter.book(chat, now) for chat, now in bookings] == pytest.approx(waits)


def test_a_backlog_in_one_group_does_not_delay_another_chat() -> None:
    limiter = RateLimiter()
    backlog = [limiter.book(-100, 0.0) for _ in range(10)]
    assert backlog[-1] == pytest.approx(7 * GROUP)  # the 4th after one interval, each next one interval later
    assert limiter.book(5, 0.0) == 0.0
    assert limiter.book(-200, 0.0) == 0.0


def test_reserve_books_at_the_time_of_the_clock() -> None:
    limiter = RateLimiter()
    assert limiter.reserve(5, lambda: 100.0) == 0.0
    assert limiter.book(5, 100.0) == 1.0
    own = RateLimiter(lambda: 50.0)
    assert own.reserve(5, lambda: 100.0) == 0.0  # the limiter's own clock first
    assert own.book(5, 50.0) == 1.0


@pytest.mark.parametrize(
    ("chat_id", "key"),
    [
        (5, 5),
        (-100123, -100123),
        ("5", 5),
        ("-100123", -100123),
        ("@channel", "@channel"),
        ("12a", "12a"),
        ("--5", "--5"),
        ("\u0663", "\u0663"),  # a non-ASCII digit is not an id
        (True, None),
        (1.5, None),
        (None, None),
    ],
)
def test_limiter_chat(chat_id: object, key: int | str | None) -> None:
    assert limiter_chat(chat_id) == key
