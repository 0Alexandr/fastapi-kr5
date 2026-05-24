# ============================================================
# ЗАДАНИЕ 3 — Менеджер WebSocket-комнат
# ============================================================
# RoomManager управляет подключениями, рассылкой сообщений
# и списками пользователей в комнатах.

from collections import defaultdict
from fastapi import WebSocket


class RoomManager:
    """
    Хранит активные WebSocket-подключения, сгруппированные по room_id.
    Структура: {room_id: {username: WebSocket}}
    """

    def __init__(self) -> None:
        # Словарь: room_id → {username → WebSocket}
        self._rooms: dict[str, dict[str, WebSocket]] = defaultdict(dict)

    async def connect(self, room_id: str, username: str, websocket: WebSocket) -> None:
        """Принимает соединение и регистрирует пользователя в комнате."""
        await websocket.accept()
        self._rooms[room_id][username] = websocket

    def disconnect(self, room_id: str, username: str) -> None:
        """Удаляет пользователя из комнаты при отключении."""
        room = self._rooms.get(room_id, {})
        room.pop(username, None)
        # Удаляем комнату, если она стала пустой
        if not room and room_id in self._rooms:
            del self._rooms[room_id]

    async def broadcast(self, room_id: str, payload: dict) -> None:
        """Рассылает JSON-сообщение всем участникам комнаты."""
        room = self._rooms.get(room_id, {})
        for ws in list(room.values()):
            await ws.send_json(payload)

    def get_users(self, room_id: str) -> list[str]:
        """Возвращает список имён пользователей в комнате."""
        return list(self._rooms.get(room_id, {}).keys())


# Глобальный экземпляр менеджера комнат
room_manager = RoomManager()
