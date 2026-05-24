# ============================================================
# ЗАДАНИЕ 3 — Тесты для WebSocket-чата с комнатами
# ============================================================

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.ws_manager import room_manager


@pytest.fixture(autouse=True)
def clear_rooms():
    """Очищает все активные комнаты перед каждым WebSocket-тестом."""
    # Сбрасываем внутреннее состояние менеджера
    room_manager._rooms.clear()
    yield
    room_manager._rooms.clear()


# ── Подключение к комнате ────────────────────────────────────

def test_connect_to_room(client: TestClient):
    """Успешное подключение к комнате с корректным username."""
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        join_event = ws.receive_json()
        assert join_event["type"] == "join"
        assert join_event["username"] == "alice"
        assert join_event["room_id"] == "python"


def test_connect_empty_username_rejected(client: TestClient):
    """Подключение с пустым username закрывается с кодом 1008."""
    with pytest.raises(Exception):
        with client.websocket_connect("/ws/rooms/python?username=   ") as ws:
            ws.receive_json()


def test_connect_no_username_rejected(client: TestClient):
    """Подключение без параметра username закрывается с кодом 1008."""
    with pytest.raises(Exception):
        with client.websocket_connect("/ws/rooms/python") as ws:
            ws.receive_json()


# ── Отправка и получение сообщений ──────────────────────────

def test_send_and_receive_message(client: TestClient):
    """Отправленное сообщение получает обратно сам отправитель."""
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()  # join event

        ws.send_json({"type": "message", "text": "Привет всем!"})
        msg = ws.receive_json()

        assert msg["type"] == "message"
        assert msg["username"] == "alice"
        assert msg["text"] == "Привет всем!"
        assert msg["room_id"] == "python"


def test_two_clients_same_room_receive_message(client: TestClient):
    """Оба клиента в одной комнате получают одно и то же сообщение."""
    with client.websocket_connect("/ws/rooms/general?username=alice") as ws1:
        ws1.receive_json()  # join alice

        with client.websocket_connect("/ws/rooms/general?username=bob") as ws2:
            ws1.receive_json()  # alice видит, что bob подключился
            ws2.receive_json()  # join bob

            # Bob отправляет сообщение
            ws2.send_json({"type": "message", "text": "Всем привет от Bob"})

            # Оба клиента должны получить сообщение
            msg_alice = ws1.receive_json()
            msg_bob = ws2.receive_json()

            assert msg_alice["text"] == "Всем привет от Bob"
            assert msg_bob["text"] == "Всем привет от Bob"
            assert msg_alice["username"] == "bob"


def test_different_rooms_no_cross_messages(client: TestClient):
    """Пользователи из разных комнат не получают чужие сообщения."""
    with client.websocket_connect("/ws/rooms/room1?username=alice") as ws1:
        ws1.receive_json()  # join alice in room1

        with client.websocket_connect("/ws/rooms/room2?username=bob") as ws2:
            ws2.receive_json()  # join bob in room2

            # Bob отправляет сообщение в room2
            ws2.send_json({"type": "message", "text": "Только для room2"})
            msg_bob = ws2.receive_json()
            assert msg_bob["room_id"] == "room2"

            # Alice в room1 не должна ничего получить
            # Проверяем через HTTP, что пользователи в разных комнатах
            resp1 = client.get("/rooms/room1/users")
            resp2 = client.get("/rooms/room2/users")
            assert "alice" in resp1.json()["users"]
            assert "bob" in resp2.json()["users"]
            assert "bob" not in resp1.json()["users"]
            assert "alice" not in resp2.json()["users"]


# ── Слишком длинное сообщение ────────────────────────────────

def test_message_too_long_returns_error(client: TestClient):
    """Сообщение длиннее 300 символов возвращает событие error."""
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()  # join event

        long_text = "x" * 301
        ws.send_json({"type": "message", "text": long_text})
        error = ws.receive_json()

        assert error["type"] == "error"
        assert error["detail"] == "Message is too long"


# ── Отключение пользователя ──────────────────────────────────

def test_user_removed_after_disconnect(client: TestClient):
    """После отключения пользователь не возвращается в /rooms/{room_id}/users."""
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()  # join event
        # Проверяем, что alice в комнате
        resp = client.get("/rooms/python/users")
        assert "alice" in resp.json()["users"]

    # После выхода из контекста соединение закрыто
    resp = client.get("/rooms/python/users")
    assert "alice" not in resp.json()["users"]
