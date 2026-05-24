# ============================================================
# ЗАДАНИЕ 1 — Интеграционные тесты для REST API задач
# ============================================================

import pytest
from fastapi.testclient import TestClient

# Заголовки для имитации авторизации
USER_10 = {"X-User-Id": "10"}
USER_20 = {"X-User-Id": "20"}


# ── Создание задачи ──────────────────────────────────────────

def test_create_task_success(client: TestClient):
    """Успешное создание задачи возвращает 201 и данные задачи."""
    resp = client.post("/tasks/", json={
        "title": "Подготовить тесты",
        "description": "Написать интеграционные тесты",
        "status": "todo",
        "priority": 4,
    }, headers=USER_10)
    assert resp.status_code == 201
    data = resp.json()
    assert data["title"] == "Подготовить тесты"
    assert data["owner_id"] == 10
    assert data["id"] == 1


def test_create_task_title_too_short(client: TestClient):
    """422 — title короче 3 символов."""
    resp = client.post("/tasks/", json={
        "title": "ab",
        "status": "todo",
        "priority": 1,
    }, headers=USER_10)
    assert resp.status_code == 422


def test_create_task_no_auth(client: TestClient):
    """401 — заголовок X-User-Id отсутствует."""
    resp = client.post("/tasks/", json={
        "title": "Задача без авторизации",
        "status": "todo",
        "priority": 1,
    })
    assert resp.status_code == 401


def test_create_task_invalid_priority(client: TestClient):
    """422 — приоритет вне диапазона 1–5."""
    resp = client.post("/tasks/", json={
        "title": "Задача с плохим приоритетом",
        "status": "todo",
        "priority": 10,
    }, headers=USER_10)
    assert resp.status_code == 422


# ── Список задач ─────────────────────────────────────────────

def test_list_tasks_only_own(client: TestClient):
    """Пользователь видит только свои задачи."""
    # Создаём задачи от двух разных пользователей
    client.post("/tasks/", json={"title": "Задача юзера 10", "status": "todo", "priority": 1}, headers=USER_10)
    client.post("/tasks/", json={"title": "Задача юзера 20", "status": "todo", "priority": 1}, headers=USER_20)

    resp = client.get("/tasks/", headers=USER_10)
    assert resp.status_code == 200
    tasks = resp.json()
    assert len(tasks) == 1
    assert tasks[0]["owner_id"] == 10


def test_list_tasks_filter_by_status(client: TestClient):
    """Фильтрация задач по статусу."""
    client.post("/tasks/", json={"title": "Todo задача", "status": "todo", "priority": 1}, headers=USER_10)
    client.post("/tasks/", json={"title": "Done задача", "status": "done", "priority": 1}, headers=USER_10)

    resp = client.get("/tasks/?status=todo", headers=USER_10)
    tasks = resp.json()
    assert all(t["status"] == "todo" for t in tasks)
    assert len(tasks) == 1


def test_list_tasks_filter_by_min_priority(client: TestClient):
    """Фильтрация задач по минимальному приоритету."""
    client.post("/tasks/", json={"title": "Низкий приоритет", "status": "todo", "priority": 1}, headers=USER_10)
    client.post("/tasks/", json={"title": "Высокий приоритет", "status": "todo", "priority": 4}, headers=USER_10)

    resp = client.get("/tasks/?min_priority=3", headers=USER_10)
    tasks = resp.json()
    assert all(t["priority"] >= 3 for t in tasks)
    assert len(tasks) == 1


# ── Получение одной задачи ───────────────────────────────────

def test_get_task_success(client: TestClient):
    """Успешное получение задачи по ID."""
    create_resp = client.post("/tasks/", json={"title": "Моя задача", "status": "todo", "priority": 2}, headers=USER_10)
    task_id = create_resp.json()["id"]

    resp = client.get(f"/tasks/{task_id}", headers=USER_10)
    assert resp.status_code == 200
    assert resp.json()["id"] == task_id


def test_get_task_not_found(client: TestClient):
    """404 — задача не существует."""
    resp = client.get("/tasks/999", headers=USER_10)
    assert resp.status_code == 404


def test_get_task_other_user(client: TestClient):
    """404 при обращении к чужой задаче."""
    create_resp = client.post("/tasks/", json={"title": "Задача юзера 10", "status": "todo", "priority": 1}, headers=USER_10)
    task_id = create_resp.json()["id"]

    resp = client.get(f"/tasks/{task_id}", headers=USER_20)
    assert resp.status_code == 404


# ── Изменение статуса ────────────────────────────────────────

def test_update_task_status(client: TestClient):
    """Успешное изменение статуса задачи."""
    create_resp = client.post("/tasks/", json={"title": "Задача для обновления", "status": "todo", "priority": 1}, headers=USER_10)
    task_id = create_resp.json()["id"]

    resp = client.patch(f"/tasks/{task_id}/status", json={"status": "done"}, headers=USER_10)
    assert resp.status_code == 200
    assert resp.json()["status"] == "done"


def test_update_status_not_found(client: TestClient):
    """404 при попытке изменить статус несуществующей задачи."""
    resp = client.patch("/tasks/999/status", json={"status": "done"}, headers=USER_10)
    assert resp.status_code == 404


# ── Удаление задачи ──────────────────────────────────────────

def test_delete_task_success(client: TestClient):
    """Успешное удаление задачи — статус 204."""
    create_resp = client.post("/tasks/", json={"title": "Задача для удаления", "status": "todo", "priority": 1}, headers=USER_10)
    task_id = create_resp.json()["id"]

    resp = client.delete(f"/tasks/{task_id}", headers=USER_10)
    assert resp.status_code == 204

    # Убеждаемся, что задача больше не доступна
    get_resp = client.get(f"/tasks/{task_id}", headers=USER_10)
    assert get_resp.status_code == 404


def test_delete_task_other_user(client: TestClient):
    """404 — попытка удалить чужую задачу."""
    create_resp = client.post("/tasks/", json={"title": "Задача юзера 10", "status": "todo", "priority": 1}, headers=USER_10)
    task_id = create_resp.json()["id"]

    resp = client.delete(f"/tasks/{task_id}", headers=USER_20)
    assert resp.status_code == 404
