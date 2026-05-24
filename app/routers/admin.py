# ============================================================
# ЗАДАНИЕ 4 — Роутер администратора (/admin)
# ============================================================
# Все маршруты защищены зависимостью require_admin (роль admin).

from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException

from app.schemas import AdminStats, UserOut
from app.storage import TaskStorage
from app.dependencies import require_admin, get_storage

router = APIRouter(prefix="/admin", tags=["admin"])


# ── GET /admin/stats — Статистика по всем задачам ───────────

@router.get("/stats", response_model=AdminStats)
def get_stats(
    _: Annotated[UserOut, Depends(require_admin)],
    db: Annotated[TaskStorage, Depends(get_storage)],
):
    """
    Возвращает общую статистику задач для администратора:
    total_tasks и разбивку по статусам.
    """
    tasks = db.all_tasks()
    by_status: dict[str, int] = {"todo": 0, "in_progress": 0, "done": 0}
    for task in tasks:
        by_status[task.status] = by_status.get(task.status, 0) + 1
    return AdminStats(total_tasks=len(tasks), by_status=by_status)


# ── DELETE /admin/tasks/{task_id} — Удаление любой задачи ───

@router.delete("/tasks/{task_id}", status_code=204)
def admin_delete_task(
    task_id: int,
    _: Annotated[UserOut, Depends(require_admin)],
    db: Annotated[TaskStorage, Depends(get_storage)],
):
    """
    Администратор может удалить любую задачу,
    даже если он не является её владельцем.
    404, если задача не существует.
    """
    task = db.get_by_id(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    db.delete(task_id)
