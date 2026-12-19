from datetime import datetime

from fastapi import FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from booking.models import Booking, Service

app = FastAPI(title="BookingHub")

# Задача 7 · CORS: какой origin у нашего фронтенда?
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

SERVICES: list[Service] = []
BOOKINGS: dict[int, Booking] = {}
CANCELLED: set[int] = set()
GUESTS: dict[int, int] = {}


def seed() -> None:
    haircut = Service("Haircut", 30.0, 60)
    massage = Service("Massage", 50.0, 90)
    SERVICES.extend([haircut, massage])
    BOOKINGS[1] = Booking("Anna", haircut, datetime(2026, 12, 14, 10, 0))
    BOOKINGS[2] = Booking("Bob", massage, datetime(2026, 12, 14, 12, 0))
    BOOKINGS[3] = Booking("Anna", massage, datetime(2026, 12, 15, 9, 0))


seed()


class GuestsUpdate(BaseModel):
    guests: int


# Задача 1 · список услуг: 200 и пустой список
@app.get("/v1/services")
def list_services() -> dict:
    return {"items": [s.to_dict() for s in SERVICES], "total": len(SERVICES)}


# Задача 2 · вложенный путь: брони одного клиента
@app.get("/v1/clients/{client}/bookings")
def client_bookings(client: str) -> dict:
    items = [b.to_dict() for b in BOOKINGS.values() if b.client == client]
    return {"items": items, "total": len(items)}


# Задача 3 · список броней с лимитом: какого типа должен быть limit?
@app.get("/v1/bookings")
def list_bookings(limit: int = 10) -> dict:
    items = [b.to_dict() for b in BOOKINGS.values()][:limit]
    return {"items": items, "total": len(items)}


# Задача 4 · эндпоинт-действие: отмена брони
@app.post("/v1/bookings/{booking_id}/cancel")
def cancel_booking(booking_id: int) -> dict:
    if booking_id not in BOOKINGS:
        raise HTTPException(status_code=404, detail="Booking not found")
    CANCELLED.add(booking_id)
    return {"id": booking_id, "cancelled": True}


# Задача 5 · PATCH: число гостей, идемпотентно
@app.patch("/v1/bookings/{booking_id}")
def update_guests(booking_id: int, body: GuestsUpdate) -> dict:
    if booking_id not in BOOKINGS:
        raise HTTPException(status_code=404, detail="Booking not found")
    GUESTS[booking_id] = body.guests
    return {"id": booking_id, "guests": GUESTS[booking_id]}


# Задача 6 · вход: cookie, которую не видит JavaScript
@app.post("/v1/login")
def login(response: Response) -> dict:
    response.set_cookie("session", "demo-token", httponly=True)
    return {"ok": True}
