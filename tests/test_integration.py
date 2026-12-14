"""Интеграционный тест book_room на реальной базе."""

from datetime import datetime

import pytest

from app.models import Room
from app.repositories import BookingRepository, RoomRepository
from app.service import book_room


@pytest.mark.integration
def test_book_room_persists_booking(db_session):
    room = Room(name="Эверест", capacity=6)
    db_session.add(room)
    db_session.flush()
    room_id = room.id

    start = datetime(2026, 1, 1, 10)
    end = datetime(2026, 1, 1, 11)
    rooms = RoomRepository(db_session)
    bookings = BookingRepository(db_session)

    book_room(room_id, "Анна", start, end, rooms, bookings)

    db_session.expunge_all()
    saved, = bookings.list_for_room(room_id)
    assert saved.room_id == room_id
    assert saved.start_time == start
    assert saved.end_time == end
