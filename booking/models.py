from dataclasses import dataclass
from datetime import datetime, timedelta


@dataclass(frozen=True)
class Service:
    name: str
    price: float
    duration: int

    def __post_init__(self):
        if not self.name.strip():
            raise ValueError("Name cannot be empty")
        if self.price < 0:
            raise ValueError("Price cannot be negative")
        if self.duration <= 0:
            raise ValueError("Duration must be positive")

    @classmethod
    def from_dict(cls, data: dict) -> "Service":
        return cls(data["name"], data["price"], data["duration"])

    def to_dict(self) -> dict:
        return {"name": self.name, "price": self.price, "duration": self.duration}

    def format_duration(self) -> str:
        hours = self.duration // 60
        minutes = self.duration % 60
        return f"{hours}h {minutes}m"

    def price_with_growth(self, years: int) -> float:
        return round(self.price * 1.1 ** years, 2)


@dataclass(frozen=True)
class Booking:
    client: str
    service: Service
    start: datetime

    def end_time(self) -> datetime:
        return self.start + timedelta(minutes=self.service.duration)

    def to_dict(self) -> dict:
        return {
            "client": self.client,
            "service": self.service.to_dict(),
            "start": self.start.isoformat(),
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Booking":
        return cls(
            data["client"],
            Service.from_dict(data["service"]),
            datetime.fromisoformat(data["start"]),
        )
