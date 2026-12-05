import pytest
from datetime import datetime
from booking.models import Booking
from booking.schedule import Schedule


def make(schedule, client, service, hour):
    booking = Booking(client, service, datetime(2026, 12, 5, hour, 0))
    schedule.add(booking)
    return booking


# Задача 1 · set: клиенты без повторов, по алфавиту
def test_clients_unique_and_sorted(schedule, haircut):
    make(schedule, "Ben", haircut, 9)
    make(schedule, "Anna", haircut, 10)
    make(schedule, "Ben", haircut, 11)
    assert schedule.clients() == ["Anna", "Ben"]


def test_clients_empty(schedule):
    assert schedule.clients() == []


# Задача 2 · dict.get: сколько броней у каждого клиента
def test_bookings_per_client(schedule, haircut):
    make(schedule, "Ben", haircut, 9)
    make(schedule, "Anna", haircut, 10)
    make(schedule, "Ben", haircut, 11)
    assert schedule.bookings_per_client() == {"Ben": 2, "Anna": 1}


def test_bookings_per_client_empty(schedule):
    assert schedule.bookings_per_client() == {}


# Задача 3 · атрибут класса: лимит броней
def test_max_bookings_is_class_attribute():
    assert Schedule.MAX_BOOKINGS == 5


def test_add_raises_when_full(schedule, haircut):
    for hour in range(9, 14):  # 5 броней: 9, 10, 11, 12, 13
        make(schedule, "Anna", haircut, hour)
    with pytest.raises(ValueError, match="Schedule is full"):
        make(schedule, "Ben", haircut, 15)
    assert len(schedule.bookings) == 5


def test_subclass_can_change_limit(haircut):
    class SmallSchedule(Schedule):
        MAX_BOOKINGS = 2

    small = SmallSchedule()
    make(small, "Anna", haircut, 9)
    make(small, "Ben", haircut, 10)
    with pytest.raises(ValueError, match="Schedule is full"):
        make(small, "Cara", haircut, 11)
