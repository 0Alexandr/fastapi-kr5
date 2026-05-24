# ============================================================
# ЗАДАНИЕ 4 — Тесты для зависимостей и маршрутизации
# ============================================================

import pytest
from fastapi.testclient import TestClient

# Заголовки для разных ролей
USER_HEADERS = {"X-User-Id": "10", "X-User-Role": "user"}
ADMIN_HEADERS = {"X-User-Id": "99", "X-User-Role": "admin"}
USER_20_HEADERS = {"X-User-Id": "20", "X-User-Role": "user"}


# ── /users/me — текущий пользователь ────────────────────────

def test_users_me_returns_current_user(client: TestClient):
    """/users/me возвращает данные текущего пользователя из заголовков."""
    resp = client.get("/users/me", headers=USER_HEADERS)
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == 10
    assert data["role"] == "user"


def test_users_me_no_header_returns_401(client: TestClient):
    """Запрос без X-User-Id возвращает 401."""
    resp = client.get("/users/me")
    assert resp.status_code == 401


# ── /admin/stats — статистика (только для admin) ─────────────

def test_admin_stats_forbidden_for_user(client: TestClient):
    """Обычный пользователь получает 403 при обращении к /admin/stats."""
    resp = client.get("/admin/stats", headers=USER_HEADERS)
    assert resp.status_code == 403


def test_admin_stats_success_for_admin(client: TestClient):
    """Администратор успешно получает статистику по всем задачам."""
    # Создаём задачи от обычного пользователя
    client.post("/tasks/", json={"title": "Задача 1", "status": "todo", "priority": 1}, headers=USER_HEADERS)
    client.post("/tasks/", json={"title": "Задача 2", "status": "done", "priority": 2}, headers=USER_HEADERS)
    client.post("/tasks/", json={"title": "Задача 3", "status": "in_progress", "priority": 3}, headers=USER_20_HEADERS)

    resp = client.get("/admin/stats", headers=ADMIN_HEADERS)
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_tasks"] == 3
    assert data["by_status"]["todo"] == 1
    assert data["by_status"]["done"] == 1
    assert data["by_status"]["in_progress"] == 1


def test_admin_stats_empty(client: TestClient):
    """Статистика при пустом хранилище возвращает нули."""
    resp = client.get("/admin/stats", headers=ADMIN_HEADERS)
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_tasks"] == 0


# ── /tasks/{id} — обычный пользователь не может удалить чужую

def test_user_cannot_delete_others_task(client: TestClient):
    """Обычный пользователь не может удалить задачу другого пользователя через /tasks."""
    create_resp = client.post("/tasks/", json={"title": "Задача юзера 10", "status": "todo", "priority": 1}, headers=USER_HEADERS)
    task_id = create_resp.json()["id"]

    # Пользователь 20 пытается удалить задачу пользователя 10
    resp = client.delete(f"/tasks/{task_id}", headers=USER_20_HEADERS)
    assert resp.status_code == 404


# ── /admin/tasks/{id} — администратор может удалить чужую задачу

def test_admin_can_delete_any_task(client: TestClient):
    """Администратор может удалить задачу любого пользователя."""
    create_resp = client.post("/tasks/", json={"title": "Задача обычного юзера", "status": "todo", "priority": 1}, headers=USER_HEADERS)
    task_id = create_resp.json()["id"]

    # Администратор удаляет чужую задачу
    resp = client.delete(f"/admin/tasks/{task_id}", headers=ADMIN_HEADERS)
    assert resp.status_code == 204

    # Задача больше не существует
    get_resp = client.get(f"/tasks/{task_id}", headers=USER_HEADERS)
    assert get_resp.status_code == 404


def test_admin_delete_nonexistent_task(client: TestClient):
    """Администратор получает 404 при удалении несуществующей задачи."""
    resp = client.delete("/admin/tasks/999", headers=ADMIN_HEADERS)
    assert resp.status_code == 404


def test_non_admin_cannot_access_admin_delete(client: TestClient):
    """Обычный пользователь получает 403 при обращении к /admin/tasks."""
    resp = client.delete("/admin/tasks/1", headers=USER_HEADERS)
    assert resp.status_code == 403


# ── /health — проверка состояния (Задание 2) ─────────────────

def test_health_check(client: TestClient):
    """Маршрут /health возвращает {"status": "ok", "env": ...}."""
    resp = client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert "env" in data
