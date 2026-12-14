"""Доменные тесты book_room."""

from datetime import datetime

import pytest

from app.models import Booking
from app.service import book_room


def at(time: str) -> datetime:
    return datetime.fromisoformat(f"2026-01-01T{time}")


@pytest.mark.unit
def test_book_room_success(room, fake_rooms, fake_bookings):
    booking = book_room(
        room.id, "Анна", at("10:00"), at("11:00"), fake_rooms, fake_bookings
    )

    assert fake_bookings.added == [booking]


@pytest.mark.unit
def test_book_room_missing_room(room, fake_rooms, fake_bookings):
    with pytest.raises(LookupError):
        book_room(
            room.id + 1, "Анна", at("10:00"), at("11:00"), fake_rooms, fake_bookings
        )

    assert fake_bookings.added == []


@pytest.mark.unit
@pytest.mark.parametrize("end", ["10:00", "09:00"])
def test_book_room_invalid_interval(room, fake_rooms, fake_bookings, end):
    with pytest.raises(ValueError):
        book_room(room.id, "Анна", at("10:00"), at(end), fake_rooms, fake_bookings)

    assert fake_bookings.added == []


@pytest.mark.unit
@pytest.mark.parametrize(
    ("start", "end", "overlaps"),
    [
        ("09:00", "10:00", False),
        ("11:00", "12:00", False),
        ("10:30", "11:30", True),
        ("09:30", "10:30", True),
        ("10:00", "11:00", True),
        ("09:00", "12:00", True),
        ("10:15", "10:45", True),
    ],
)
def test_book_room_overlap(room, fake_rooms, fake_bookings, start, end, overlaps):
    existing = Booking(
        room_id=room.id,
        organizer="Борис",
        start_time=at("10:00"),
        end_time=at("11:00"),
    )
    fake_bookings.add(existing)

    if overlaps:
        with pytest.raises(ValueError):
            book_room(room.id, "Анна", at(start), at(end), fake_rooms, fake_bookings)
        assert fake_bookings.added == [existing]
    else:
        booking = book_room(room.id, "Анна", at(start), at(end), fake_rooms, fake_bookings)
        assert fake_bookings.added == [existing, booking]
