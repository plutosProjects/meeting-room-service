
import pytest
from fastapi.testclient import TestClient

from app import BookingService, app


@pytest.fixture
def service():
    return BookingService()


@pytest.fixture
def client(monkeypatch, service):
    monkeypatch.setattr("app.service", service)
    return TestClient(app)


# 1. Успешное создание бронирования
def test_create_booking(client):
    response = client.post(
        "/bookings",
        json={
            "id": "b1",
            "room": "A",
            "start": 10,
            "end": 12
        }
    )

    assert response.status_code == 201
    assert response.json() == {"id": "b1"}


# 2. Получение состояния
def test_get_state(client):
    client.post(
        "/bookings",
        json={
            "id": "b1",
            "room": "A",
            "start": 10,
            "end": 12
        }
    )

    response = client.get("/state")

    assert response.status_code == 200
    assert response.json() == {"active_ids": ["b1"]}


# 3. Проверка повторного ID
def test_duplicate_id(client):
    booking = {
        "id": "b1",
        "room": "A",
        "start": 10,
        "end": 12
    }

    client.post("/bookings", json=booking)
    response = client.post("/bookings", json=booking)

    assert response.status_code == 409
    assert response.json() == {"detail": "duplicate_id"}
    assert client.get("/state").json() == {"active_ids": ["b1"]}


# 4. Проверка неизвестной комнаты
def test_unknown_room(client):
    response = client.post(
        "/bookings",
        json={
            "id": "b1",
            "room": "C",
            "start": 10,
            "end": 12
        }
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "unknown_room"}
    assert client.get("/state").json() == {"active_ids": []}


# 5. Проверка неправильного интервала
@pytest.mark.parametrize(
    ("start", "end"),
    [
        (-1, 5),
        (10, 10),
        (15, 10),
        (10, 25),
    ]
)
def test_invalid_interval(client, start, end):
    response = client.post(
        "/bookings",
        json={
            "id": "b1",
            "room": "A",
            "start": start,
            "end": end
        }
    )

    assert response.status_code == 422
    assert response.json() == {"detail": "invalid_interval"}
    assert client.get("/state").json() == {"active_ids": []}


# 6. Проверка пересечения бронирований
def test_overlap(client):
    client.post(
        "/bookings",
        json={
            "id": "b1",
            "room": "A",
            "start": 10,
            "end": 12
        }
    )

    response = client.post(
        "/bookings",
        json={
            "id": "b2",
            "room": "A",
            "start": 11,
            "end": 13
        }
    )

    assert response.status_code == 409
    assert response.json() == {"detail": "overlap"}
    assert client.get("/state").json() == {"active_ids": ["b1"]}


# 7. Проверка отмены бронирования
def test_cancel_booking(client):
    client.post(
        "/bookings",
        json={
            "id": "b1",
            "room": "A",
            "start": 10,
            "end": 12
        }
    )

    response = client.delete("/bookings/b1")

    assert response.status_code == 204
    assert response.content == b""
    assert client.get("/state").json() == {"active_ids": []}


# 8. Проверка отмены несуществующей брони
def test_not_active(client):
    response = client.delete("/bookings/b1")

    assert response.status_code == 404
    assert response.json() == {"detail": "not_active"}
    assert client.get("/state").json() == {"active_ids": []}


# 9. Проверка отсутствующего обязательного поля
def test_missing_field(client):
    response = client.post(
        "/bookings",
        json={
            "id": "b1",
            "room": "A",
            "start": 10
        }
    )

    assert response.status_code == 422
    assert client.get("/state").json() == {"active_ids": []}


# 10. Проверка контрольного сценария
def test_control_scenario(client):
    # Бронируем A с 10 до 12
    r1 = client.post(
        "/bookings",
        json={"id": "b1", "room": "A", "start": 10, "end": 12}
    )
    assert r1.status_code == 201

    # Пересечение должно быть отклонено
    r2 = client.post(
        "/bookings",
        json={"id": "b2", "room": "A", "start": 11, "end": 12}
    )
    assert r2.status_code == 409

    # Следующий интервал начинается ровно в 12
    r3 = client.post(
        "/bookings",
        json={"id": "b3", "room": "A", "start": 12, "end": 13}
    )
    assert r3.status_code == 201

    # Комната B доступна в то же время
    r4 = client.post(
        "/bookings",
        json={"id": "b4", "room": "B", "start": 10, "end": 12}
    )
    assert r4.status_code == 201

    # Отменяем b1
    r5 = client.delete("/bookings/b1")
    assert r5.status_code == 204

    # Повторно используем освободившийся интервал с новым ID
    r6 = client.post(
        "/bookings",
        json={"id": "b5", "room": "A", "start": 10, "end": 12}
    )
    assert r6.status_code == 201

    assert client.get("/state").json() == {
        "active_ids": ["b3", "b4", "b5"]
    }


# 11. Проверка бизнес-логики напрямую
def test_business_logic_directly(service):
    status, result = service.create_booking("b1", "A", 10, 12)

    assert status == 201
    assert result == {"id": "b1"}

    status, result = service.create_booking("b2", "A", 11, 13)

    assert status == 409
    assert result == "overlap"

    assert service.get_state() == {"active_ids": ["b1"]}
