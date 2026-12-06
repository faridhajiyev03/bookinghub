from dataclasses import dataclass, field
from booking.models import Booking
from datetime import datetime
import json
from pathlib import Path
import copy


DEFAULT_FILE = Path(__file__).resolve().parent / "schedule.json"


def overlaps(start1: datetime, end1: datetime, start2: datetime, end2: datetime) -> bool:
    return start1 < end2 and start2 < end1


@dataclass
class Schedule:
    MAX_BOOKINGS = 5
    bookings: list[Booking] = field(default_factory=list)

    def add(self, booking: Booking) -> None:
        if len(self.bookings) >= self.MAX_BOOKINGS:
            raise ValueError("Schedule is full")
        for existing in self.bookings:
            if overlaps(booking.start, booking.end_time(), existing.start, existing.end_time()):
                raise ValueError("Time slot is already taken")
        self.bookings.append(booking)

    def total_price(self) -> float:
        return sum(booking.service.price for booking in self.bookings)

    @property
    def is_empty(self) -> bool:
        return not self.bookings

    def find(self, client: str) -> Booking | None:
        for booking in self.bookings:
            if booking.client == client:
                return booking
        return None

    def sorted_bookings(self) -> list[Booking]:
        return sorted(self.bookings, key=lambda booking: booking.start)

    def clients(self) -> list[str]:
        names = set()
        for booking in self.bookings:
            names.add(booking.client)
        return sorted(names)

    def bookings_per_client(self) -> dict[str, int]:
        counts = {}
        for booking in self.bookings:
            counts[booking.client] = counts.get(booking.client, 0) + 1
        return counts

    def save(self, path: Path) -> None:
        rows = []
        for booking in self.bookings:
            rows.append(booking.to_dict())
        with open(path, "w") as f:
            json.dump(rows, f)

    @classmethod
    def load(cls, path: Path) -> "Schedule":
        with open(path) as f:
            rows = json.load(f)
        schedule = cls()
        for row in rows:
            schedule.add(Booking.from_dict(row))
        return schedule

    def snapshot(self) -> "Schedule":
        return copy.deepcopy(self)

    def combined_with(self, other: "Schedule") -> list[Booking]:
        result = list(self.bookings)
        result.extend(other.bookings)
        return result

    def sort_in_place(self) -> None:
        self.bookings.sort(key=lambda booking: booking.start)

    def has_client(self, client: str) -> bool:
         name = client.strip().title()
         return self.find(name) is not None

    def summary_json(self) -> str:
        first = self.sorted_bookings()[0].client if self.bookings else None
        return json.dumps({"total": len(self.bookings),
                           "is_empty": self.is_empty,
                           "first_client": first})
