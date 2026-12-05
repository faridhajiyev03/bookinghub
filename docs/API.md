# BookingHub API (v1)

Базовый адрес: `http://localhost:8000/v1`

Все ответы — JSON.

## Услуги

### Список услуг
`GET /v1/services`
- Ответ: `200 OK` + `{"items": [...], "total": 2}`
- Если услуг нет: `200 OK` + `{"items": [], "total": 0}`

## Брони

### Создать бронь
`POST /v1/bookings`
- Тело: `{"client": "Anna", "service": "Haircut", "start": "2026-12-05T10:00:00"}`
- Успех: `201 Created` + заголовок `Location: /v1/bookings/42`
- Время занято: `409 Conflict`

### Список броней с фильтром
`GET /v1/bookings?client=Anna&limit=10`
- В сыром запросе `limit=10` — это строка (`str`); FastAPI сам превращает его в число (`int`).

### Брони одного клиента
`GET /v1/clients/Anna/bookings`

### Перенести бронь
`PATCH /v1/bookings/42`
- Тело: `{"start": "2026-12-06T12:00:00"}`
- Идемпотентный? Да — тело задаёт новое время целиком, повтор запроса даёт тот же результат.

### Отменить бронь
`POST /v1/bookings/42/cancel`
- Почему не `DELETE /v1/bookings/42`: бронь не исчезает — остаётся со статусом «отменена», а отмена ещё запускает возврат денег и письмо клиенту.

## Безопасность

### Cookie сессии
`Set-Cookie: session=...; HttpOnly; Secure; SameSite=Lax`
- `HttpOnly` — чтобы JavaScript на странице не мог прочитать cookie.

### CORS
Фронтенд: `http://localhost:5173`, API: `http://localhost:8000`.
- Это один origin? Нет — у них разные порты (5173 и 8000), а origin = схема + хост + порт. Поэтому браузеру нужен CORS.

## Проверка через curl
`curl -v "http://localhost:8000/v1/services"`
- Строки с `>` — то, что curl отправил серверу (запрос).
- Строки с `<` — то, что сервер ответил (ответ).
