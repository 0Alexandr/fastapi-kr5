# ============================================================
# ЗАДАНИЕ 4 — Роутер пользователей (/users)
# ============================================================

from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException

from app.schemas import UserOut
from app.dependencies import get_current_user

router = APIRouter(prefix="/users", tags=["users"])


# ── GET /users/me — Текущий пользователь ────────────────────

@router.get("/me", response_model=UserOut)
def get_me(current_user: Annotated[UserOut, Depends(get_current_user)]):
    """Возвращает данные текущего пользователя из заголовков."""
    return current_user


# ── GET /users/{user_id} — Пользователь по ID ───────────────

@router.get("/{user_id}", response_model=UserOut)
def get_user(
    user_id: int,
    current_user: Annotated[UserOut, Depends(get_current_user)],
):
    """
    Имитация получения пользователя по ID.
    В реальном приложении здесь был бы запрос к БД.
    Для демонстрации возвращает данные текущего пользователя,
    если user_id совпадает, иначе 404.
    """
    if user_id != current_user.id:
        raise HTTPException(status_code=404, detail="User not found")
    return current_user
