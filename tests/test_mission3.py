import json
from datetime import datetime
from pathlib import Path

import pytest

import booking.schedule as schedule_module
from booking.models import Service, Booking
from booking.schedule import Schedule

HAIRCUT_DICT = {"name": "Haircut", "price": 30.0, "duration": 60}
ANNA_DICT = {"client": "Anna", "service": HAIRCUT_DICT, "start": "2026-12-05T10:00:00"}


# Задача 1 · Service.to_dict
def test_service_to_dict(haircut):
    assert haircut.to_dict() == HAIRCUT_DICT


def test_service_roundtrip(haircut):
    assert Service.from_dict(haircut.to_dict()) == haircut


# Задача 2 · Booking.to_dict и Booking.from_dict
def test_booking_to_dict(haircut):
    booking = Booking("Anna", haircut, datetime(2026, 12, 5, 10, 0))
    assert booking.to_dict() == ANNA_DICT


def test_booking_from_dict(haircut):
    booking = Booking.from_dict(ANNA_DICT)
    assert booking == Booking("Anna", haircut, datetime(2026, 12, 5, 10, 0))
    assert isinstance(booking.start, datetime)


# Задача 3 · Schedule.save
def test_save_writes_json_list(tmp_path, schedule, haircut):
    schedule.add(Booking("Anna", haircut, datetime(2026, 12, 5, 10, 0)))
    file = tmp_path / "schedule.json"
    schedule.save(file)
    with open(file) as f:
        data = json.load(f)
    assert data == [ANNA_DICT]


# Задача 4 · Schedule.load (classmethod)
def test_save_and_load_roundtrip(tmp_path, schedule, haircut, massage):
    schedule.add(Booking("Anna", haircut, datetime(2026, 12, 5, 10, 0)))
    schedule.add(Booking("Ben", massage, datetime(2026, 12, 5, 11, 0)))
    file = tmp_path / "schedule.json"
    schedule.save(file)
    loaded = Schedule.load(file)
    assert isinstance(loaded, Schedule)
    assert loaded.bookings == schedule.bookings


def test_load_still_checks_overlaps(tmp_path):
    file = tmp_path / "bad.json"
    file.write_text(json.dumps([ANNA_DICT, ANNA_DICT]))
    with pytest.raises(ValueError, match="Time slot is already taken"):
        Schedule.load(file)


# Задача 5 · Path(__file__)
def test_default_file_next_to_schedule_module():
    from booking.schedule import DEFAULT_FILE

    assert DEFAULT_FILE.name == "schedule.json"
    assert DEFAULT_FILE.is_absolute()
    assert DEFAULT_FILE.parent == Path(schedule_module.__file__).resolve().parent
