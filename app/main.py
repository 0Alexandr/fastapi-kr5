# ============================================================
# ГЛАВНЫЙ ФАЙЛ ПРИЛОЖЕНИЯ — собирает все задания вместе
# ============================================================
# Задание 1 — REST API задач (через роутер tasks)
# Задание 2 — Docker (Dockerfile, docker-compose.yml, /health)
# Задание 3 — WebSocket-комнаты (/ws/rooms/{room_id})
# Задание 4 — Роутеры tasks, users, admin + зависимости
# ============================================================

import os
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Query
from fastapi.responses import JSONResponse

from app.routers import tasks, users, admin
from app.ws_manager import room_manager

app = FastAPI(
    title="KR5 — Технологии разработки серверных приложений",
    description="Контрольная работа №5: FastAPI, WebSocket, Docker, DI",
    version="1.0.0",
)

# ── Подключаем роутеры (Задания 1, 4) ───────────────────────
app.include_router(tasks.router)
app.include_router(users.router)
app.include_router(admin.router)


# ── GET /health — Проверка состояния (Задание 2) ────────────

@app.get("/health", tags=["health"])
def health_check():
    """
    Маршрут проверки работоспособности контейнера.
    Возвращает статус и текущее окружение (APP_ENV).
    """
    env = os.getenv("APP_ENV", "local")
    return {"status": "ok", "env": env}


# ── WebSocket /ws/rooms/{room_id} — Чат (Задание 3) ─────────

@app.websocket("/ws/rooms/{room_id}")
async def websocket_room(
    websocket: WebSocket,
    room_id: str,
    username: str = Query(default=None),
):
    """
    WebSocket-эндпоинт для чата по комнатам.

    Параметры:
        room_id  — название комнаты (path param)
        username — имя пользователя (query param)

    Протокол:
        • Входящее сообщение: {"type": "message", "text": "..."}
        • Исходящее сообщение: {"type": "message", "room_id": ..., "username": ..., "text": ...}
        • Слишком длинный текст (> 300 символов): {"type": "error", "detail": "Message is too long"}
        • Событие подключения: {"type": "join", "room_id": ..., "username": ...}
        • Событие отключения: {"type": "leave", "room_id": ..., "username": ...}
    """
    # Валидация username — закрываем соединение с кодом 1008
    if not username or not username.strip():
        await websocket.close(code=1008)
        return

    username = username.strip()

    # Подключаем пользователя к комнате
    await room_manager.connect(room_id, username, websocket)

    # Уведомляем всех в комнате о новом участнике
    await room_manager.broadcast(room_id, {
        "type": "join",
        "room_id": room_id,
        "username": username,
    })

    try:
        while True:
            data = await websocket.receive_json()

            # Проверяем длину сообщения
            text = data.get("text", "")
            if len(text) > 300:
                await websocket.send_json({
                    "type": "error",
                    "detail": "Message is too long",
                })
                continue

            # Рассылаем сообщение всей комнате
            await room_manager.broadcast(room_id, {
                "type": "message",
                "room_id": room_id,
                "username": username,
                "text": text,
            })

    except WebSocketDisconnect:
        # Удаляем пользователя из комнаты и уведомляем остальных
        room_manager.disconnect(room_id, username)
        await room_manager.broadcast(room_id, {
            "type": "leave",
            "room_id": room_id,
            "username": username,
        })


# ── GET /rooms/{room_id}/users — Список участников (Задание 3)

@app.get("/rooms/{room_id}/users", tags=["websocket"])
def get_room_users(room_id: str):
    """Возвращает список активных пользователей в указанной комнате."""
    return {
        "room_id": room_id,
        "users": room_manager.get_users(room_id),
    }
