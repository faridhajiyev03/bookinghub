from datetime import datetime

from booking.models import Booking
from booking.schedule import Schedule


def make(client, service, hour):
    return Booking(client, service, datetime(2026, 12, 7, hour, 0))


# Задача 1 · snapshot (deepcopy)
def test_snapshot_is_equal_but_new(schedule, haircut):
    schedule.add(make("Anna", haircut, 10))
    copy_ = schedule.snapshot()
    assert copy_ == schedule
    assert copy_ is not schedule


def test_snapshot_list_is_independent(schedule, haircut, massage):
    schedule.add(make("Anna", haircut, 10))
    copy_ = schedule.snapshot()
    copy_.add(make("Bob", massage, 14))
    assert len(schedule.bookings) == 1
    assert len(copy_.bookings) == 2


# Задача 2 · combined_with (extend)
def test_combined_with_is_flat(schedule, haircut, massage):
    schedule.add(make("Anna", haircut, 10))
    other = Schedule()
    other.add(make("Bob", massage, 10))
    other.add(make("Cem", haircut, 13))
    result = schedule.combined_with(other)
    assert len(result) == 3
    assert all(isinstance(b, Booking) for b in result)


def test_combined_with_keeps_originals(schedule, haircut, massage):
    schedule.add(make("Anna", haircut, 10))
    other = Schedule()
    other.add(make("Bob", massage, 10))
    schedule.combined_with(other)
    assert len(schedule.bookings) == 1
    assert len(other.bookings) == 1


# Задача 3 · sort_in_place (list.sort)
def test_sort_in_place_returns_none(schedule, haircut):
    schedule.add(make("Bob", haircut, 14))
    schedule.add(make("Anna", haircut, 10))
    assert schedule.sort_in_place() is None


def test_sort_in_place_sorts_same_list(schedule, haircut):
    schedule.add(make("Bob", haircut, 14))
    schedule.add(make("Anna", haircut, 10))
    before = schedule.bookings
    schedule.sort_in_place()
    assert schedule.bookings is before
    assert [b.client for b in schedule.bookings] == ["Anna", "Bob"]


# Задача 4 · has_client (методы строки + is None)
def test_has_client_ignores_spaces_and_case(schedule, haircut):
    schedule.add(make("Anna", haircut, 10))
    assert schedule.has_client("  anna ") is True


def test_has_client_missing(schedule, haircut):
    schedule.add(make("Anna", haircut, 10))
    assert schedule.has_client("Bob") is False


# Задача 5 · summary_json (true / false / null)
def test_summary_json_empty(schedule):
    assert schedule.summary_json() == '{"total": 0, "is_empty": true, "first_client": null}'


def test_summary_json_with_bookings(schedule, haircut):
    schedule.add(make("Bob", haircut, 14))
    schedule.add(make("Anna", haircut, 10))
    assert schedule.summary_json() == '{"total": 2, "is_empty": false, "first_client": "Anna"}'


# Задача 6 · price_with_growth (**)
def test_price_with_growth_two_years(haircut):
    assert haircut.price_with_growth(2) == 36.3


def test_price_with_growth_zero_years(haircut):
    assert haircut.price_with_growth(0) == 30.0
