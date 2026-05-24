# ============================================================
# ЗАДАНИЕ 1, 4 — Роутер для задач (/tasks)
# ============================================================

from typing import Annotated, Optional
from fastapi import APIRouter, Depends, HTTPException

from app.schemas import TaskCreate, TaskOut, TaskStatusUpdate, UserOut
from app.storage import TaskStorage
from app.dependencies import get_current_user, get_storage

router = APIRouter(prefix="/tasks", tags=["tasks"])


# ── POST /tasks — Создание задачи ───────────────────────────

@router.post("/", response_model=TaskOut, status_code=201)
def create_task(
    body: TaskCreate,
    current_user: Annotated[UserOut, Depends(get_current_user)],
    db: Annotated[TaskStorage, Depends(get_storage)],
):
    """Создаёт новую задачу для текущего пользователя. Статус 201."""
    return db.create(body, owner_id=current_user.id)


# ── GET /tasks — Список задач текущего пользователя ─────────

@router.get("/", response_model=list[TaskOut])
def list_tasks(
    current_user: Annotated[UserOut, Depends(get_current_user)],
    db: Annotated[TaskStorage, Depends(get_storage)],
    status: Optional[str] = None,
    min_priority: Optional[int] = None,
):
    """
    Возвращает задачи текущего пользователя.
    Поддерживает фильтры: status, min_priority.
    """
    return db.get_all(owner_id=current_user.id, status=status, min_priority=min_priority)


# ── GET /tasks/{task_id} — Одна задача ──────────────────────

@router.get("/{task_id}", response_model=TaskOut)
def get_task(
    task_id: int,
    current_user: Annotated[UserOut, Depends(get_current_user)],
    db: Annotated[TaskStorage, Depends(get_storage)],
):
    """
    Возвращает задачу по ID.
    404, если задача не найдена или принадлежит другому пользователю.
    """
    task = db.get_by_id(task_id)
    if task is None or task.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


# ── PATCH /tasks/{task_id}/status — Изменение статуса ───────

@router.patch("/{task_id}/status", response_model=TaskOut)
def update_task_status(
    task_id: int,
    body: TaskStatusUpdate,
    current_user: Annotated[UserOut, Depends(get_current_user)],
    db: Annotated[TaskStorage, Depends(get_storage)],
):
    """
    Обновляет статус задачи.
    404, если задача не найдена или принадлежит другому пользователю.
    """
    task = db.get_by_id(task_id)
    if task is None or task.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Task not found")
    return db.update_status(task_id, body.status)


# ── DELETE /tasks/{task_id} — Удаление задачи ───────────────

@router.delete("/{task_id}", status_code=204)
def delete_task(
    task_id: int,
    current_user: Annotated[UserOut, Depends(get_current_user)],
    db: Annotated[TaskStorage, Depends(get_storage)],
):
    """
    Удаляет задачу текущего пользователя.
    404, если задача не найдена или принадлежит другому пользователю.
    Статус 204.
    """
    task = db.get_by_id(task_id)
    if task is None or task.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Task not found")
    db.delete(task_id)
