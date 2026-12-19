import pytest
from fastapi.testclient import TestClient

from booking import api

client = TestClient(api.app)


@pytest.fixture(autouse=True)
def fresh_data():
    api.SERVICES.clear()
    api.BOOKINGS.clear()
    api.CANCELLED.clear()
    api.GUESTS.clear()
    api.seed()


# Задача 1 · 200 и пустой список
def test_services_list():
    resp = client.get("/v1/services")
    assert resp.status_code == 200
    assert resp.json()["total"] == 2


def test_services_empty_is_200_not_404():
    api.SERVICES.clear()
    resp = client.get("/v1/services")
    assert resp.status_code == 200
    assert resp.json() == {"items": [], "total": 0}


# Задача 2 · вложенный путь
def test_client_bookings_nested_path():
    resp = client.get("/v1/clients/Anna/bookings")
    assert resp.status_code == 200
    assert resp.json()["total"] == 2


# Задача 3 · query-параметр приходит строкой, FastAPI делает int
def test_bookings_limit():
    resp = client.get("/v1/bookings?limit=1")
    assert resp.status_code == 200
    assert resp.json()["total"] == 1


def test_bookings_limit_not_a_number():
    resp = client.get("/v1/bookings?limit=abc")
    assert resp.status_code == 422


# Задача 4 · эндпоинт-действие + true в JSON
def test_cancel_action():
    resp = client.post("/v1/bookings/2/cancel")
    assert resp.status_code == 200
    assert '"cancelled":true' in resp.text
    assert 2 in api.CANCELLED


def test_cancel_unknown_booking():
    resp = client.post("/v1/bookings/99/cancel")
    assert resp.status_code == 404


# Задача 5 · PATCH идемпотентный
def test_patch_guests_is_idempotent():
    first = client.patch("/v1/bookings/1", json={"guests": 3})
    second = client.patch("/v1/bookings/1", json={"guests": 3})
    assert first.json() == second.json() == {"id": 1, "guests": 3}


# Задача 6 · HttpOnly cookie
def test_login_cookie_is_httponly():
    resp = client.post("/v1/login")
    assert "httponly" in resp.headers["set-cookie"].lower()


# Задача 7 · CORS: origin = схема + хост + порт
def test_cors_allows_frontend():
    resp = client.get("/v1/services", headers={"Origin": "http://localhost:5173"})
    assert resp.headers.get("access-control-allow-origin") == "http://localhost:5173"


def test_cors_other_port_is_other_origin():
    resp = client.get("/v1/services", headers={"Origin": "http://localhost:3000"})
    assert "access-control-allow-origin" not in resp.headers
