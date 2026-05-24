# ============================================================
# ЗАДАНИЕ 1, 4 — Схемы данных (Pydantic-модели)
# ============================================================

from pydantic import BaseModel, Field
from typing import Optional, Literal


# ── Задачи ──────────────────────────────────────────────────

class TaskCreate(BaseModel):
    """Тело запроса при создании задачи."""
    title: str = Field(..., min_length=3, max_length=80)
    description: Optional[str] = None
    status: Literal["todo", "in_progress", "done"] = "todo"
    priority: int = Field(..., ge=1, le=5)


class TaskStatusUpdate(BaseModel):
    """Тело запроса при обновлении статуса задачи."""
    status: Literal["todo", "in_progress", "done"]


class TaskOut(BaseModel):
    """Ответ с данными задачи."""
    id: int
    title: str
    description: Optional[str]
    status: str
    priority: int
    owner_id: int


# ── Пользователи ────────────────────────────────────────────

class UserOut(BaseModel):
    """Объект текущего пользователя, возвращаемый зависимостью get_current_user."""
    id: int
    role: str


# ── WebSocket — Задание 3 ────────────────────────────────────

class WSMessage(BaseModel):
    """Входящее WebSocket-сообщение от клиента."""
    type: Literal["message"]
    text: str


# ── Админ-статистика — Задание 4 ────────────────────────────

class AdminStats(BaseModel):
    """Статистика по всем задачам для администратора."""
    total_tasks: int
    by_status: dict[str, int]
