# ============================================================
# ЗАДАНИЕ 4 — Зависимости FastAPI (dependencies.py)
# ============================================================
# get_current_user  — извлекает пользователя из заголовков
# require_admin     — проверяет роль admin
# get_storage       — возвращает глобальное хранилище задач

from fastapi import Header, HTTPException, Depends
from typing import Annotated, Optional

from app.schemas import UserOut
from app.storage import TaskStorage, storage


# ── get_current_user ────────────────────────────────────────

def get_current_user(
    x_user_id: Annotated[Optional[str], Header()] = None,
    x_user_role: Annotated[Optional[str], Header()] = None,
) -> UserOut:
    """
    Считывает заголовки X-User-Id и X-User-Role.
    Если X-User-Id отсутствует или не является числом — 401.
    """
    if x_user_id is None:
        raise HTTPException(status_code=401, detail="Missing X-User-Id header")
    try:
        user_id = int(x_user_id)
    except ValueError:
        raise HTTPException(status_code=401, detail="X-User-Id must be an integer")

    role = x_user_role or "user"
    return UserOut(id=user_id, role=role)


# ── require_admin ────────────────────────────────────────────

def require_admin(
    current_user: Annotated[UserOut, Depends(get_current_user)],
) -> UserOut:
    """
    Проверяет, что текущий пользователь имеет роль admin.
    Если нет — возвращает 403.
    """
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user


# ── get_storage ──────────────────────────────────────────────

def get_storage() -> TaskStorage:
    """Возвращает глобальный объект хранилища задач."""
    return storage
