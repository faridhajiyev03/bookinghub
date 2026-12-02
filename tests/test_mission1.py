import pytest
from datetime import datetime
from booking.models import Service, Booking


# Задача 1 · cls: фабрика from_dict
def test_from_dict_builds_service():
    service = Service.from_dict({"name": "Haircut", "price": 30.0, "duration": 60})
    assert isinstance(service, Service)
    assert service.name == "Haircut"
    assert service.price == 30.0
    assert service.duration == 60


def test_from_dict_still_validates():
    with pytest.raises(ValueError, match="Price cannot be negative"):
        Service.from_dict({"name": "Haircut", "price": -5.0, "duration": 60})


def test_from_dict_uses_cls():
    class PremiumService(Service):
        pass

    service = PremiumService.from_dict({"name": "Spa", "price": 90.0, "duration": 120})
    assert type(service) is PremiumService


# Задача 2 · // и %: длительность словами
@pytest.mark.parametrize(
    "duration, expected",
    [(60, "1h 0m"), (90, "1h 30m"), (45, "0h 45m"), (125, "2h 5m")],
)
def test_format_duration(duration, expected):
    assert Service("Test", 10.0, duration).format_duration() == expected


# Задача 3 · @property + falsy
def test_is_empty_on_new_schedule(schedule):
    assert schedule.is_empty is True


def test_is_not_empty_after_add(schedule, haircut):
    schedule.add(Booking("Anna", haircut, datetime(2026, 12, 3, 10, 0)))
    assert schedule.is_empty is False


# Задача 4 · None и is
def test_find_returns_booking(schedule, haircut):
    booking = Booking("Anna", haircut, datetime(2026, 12, 3, 10, 0))
    schedule.add(booking)
    assert schedule.find("Anna") is booking


def test_find_returns_none_when_missing(schedule):
    assert schedule.find("Nobody") is None


# Задача 5 · sorted(), а не sort()
def test_sorted_bookings_by_start(schedule, haircut):
    late = Booking("Ben", haircut, datetime(2026, 12, 3, 15, 0))
    early = Booking("Anna", haircut, datetime(2026, 12, 3, 9, 0))
    schedule.add(late)
    schedule.add(early)

    result = schedule.sorted_bookings()

    assert result == [early, late]
    assert schedule.bookings == [late, early]  # оригинальный список не тронут
