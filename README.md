# Контрольная работа №5
## Технологии разработки серверных приложений

## Структура проекта

```
fastapi-kr5/
├── app/
│   ├── __init__.py
│   ├── main.py              # Главный файл приложения (все задания)
│   ├── dependencies.py      # Зависимости FastAPI (Задание 4)
│   ├── schemas.py           # Pydantic-модели (Задания 1, 3, 4)
│   ├── storage.py           # In-memory хранилище задач (Задания 1, 4)
│   ├── ws_manager.py        # RoomManager для WebSocket (Задание 3)
│   └── routers/
│       ├── __init__.py
│       ├── tasks.py         # Роутер /tasks (Задания 1, 4)
│       ├── users.py         # Роутер /users (Задание 4)
│       └── admin.py         # Роутер /admin (Задание 4)
├── tests/
│   ├── __init__.py
│   ├── conftest.py                          # Общие фикстуры
│   ├── test_tasks.py                        # Тесты Задания 1
│   ├── test_websocket.py                    # Тесты Задания 3
│   └── test_dependencies_and_routing.py     # Тесты Задания 4
├── Dockerfile               # Задание 2
├── docker-compose.yml       # Задание 2
├── .dockerignore            # Задание 2
├── requirements.txt
├── pytest.ini
└── README.md
```

---

## Задания

| № | Название | Файлы |
|---|----------|-------|
| 1 | Интеграционные тесты для API задач | `routers/tasks.py`, `schemas.py`, `storage.py`, `tests/test_tasks.py` |
| 2 | Docker-контейнеризация | `Dockerfile`, `docker-compose.yml`, `.dockerignore` |
| 3 | WebSocket-комнаты для обмена сообщениями | `ws_manager.py`, `main.py` (ws-маршруты), `tests/test_websocket.py` |
| 4 | Внедрение зависимостей и расширенная маршрутизация | `dependencies.py`, `routers/users.py`, `routers/admin.py`, `tests/test_dependencies_and_routing.py` |

---

## Запуск локально

### 1. Создать виртуальное окружение и установить зависимости

```bash
python -m venv .venv

# Linux / macOS
source .venv/bin/activate

# Windows
.venv\Scripts\activate

pip install -r requirements.txt
```

### 2. Запустить приложение

```bash
uvicorn app.main:app --reload
```

Приложение будет доступно по адресу: **http://localhost:8000**

Интерактивная документация Swagger UI: **http://localhost:8000/docs**

---

## Запуск тестов

```bash
pytest
```

Для подробного вывода:

```bash
pytest -v
```

Запуск тестов конкретного задания:

```bash
# Задание 1 — тесты REST API задач
pytest tests/test_tasks.py -v

# Задание 3 — тесты WebSocket
pytest tests/test_websocket.py -v

# Задание 4 — тесты зависимостей и маршрутизации
pytest tests/test_dependencies_and_routing.py -v
```

---

## Запуск в Docker

### Сборка и запуск

```bash
docker compose up --build
```

Приложение будет доступно по адресу: **http://localhost:8000**

### Запуск в фоновом режиме

```bash
docker compose up --build -d
```

### Остановка

```bash
docker compose down
```

### Проверка работоспособности после запуска

```bash
# Проверить /health
curl http://localhost:8000/health

# Ожидаемый ответ:
# {"status": "ok", "env": "docker"}

# Проверить пустой список задач
curl http://localhost:8000/tasks/ -H "X-User-Id: 10"

# Ожидаемый ответ:
# []
```

---

## API — Краткое описание эндпоинтов

### Авторизация (имитация)

Все защищённые маршруты требуют заголовка:
```
X-User-Id: <числовой ID пользователя>
```

Для маршрутов администратора дополнительно:
```
X-User-Role: admin
```

---

### Задание 1 + 4 — Задачи (`/tasks`)

| Метод | Маршрут | Описание | Статус |
|-------|---------|----------|--------|
| `POST` | `/tasks/` | Создать задачу | 201 |
| `GET` | `/tasks/` | Список своих задач (фильтры: `status`, `min_priority`) | 200 |
| `GET` | `/tasks/{id}` | Получить задачу по ID | 200 / 404 |
| `PATCH` | `/tasks/{id}/status` | Обновить статус задачи | 200 / 404 |
| `DELETE` | `/tasks/{id}` | Удалить задачу | 204 / 404 |

**Пример создания задачи:**
```bash
curl -X POST http://localhost:8000/tasks/ \
  -H "Content-Type: application/json" \
  -H "X-User-Id: 10" \
  -d '{"title": "Подготовить тесты", "status": "todo", "priority": 4}'
```

**Фильтрация задач:**
```bash
curl "http://localhost:8000/tasks/?status=todo&min_priority=3" \
  -H "X-User-Id: 10"
```

---

### Задание 4 — Пользователи (`/users`)

| Метод | Маршрут | Описание |
|-------|---------|----------|
| `GET` | `/users/me` | Получить данные текущего пользователя |
| `GET` | `/users/{id}` | Получить пользователя по ID |

---

### Задание 4 — Администратор (`/admin`)

| Метод | Маршрут | Описание |
|-------|---------|----------|
| `GET` | `/admin/stats` | Статистика по всем задачам |
| `DELETE` | `/admin/tasks/{id}` | Удалить любую задачу |

**Пример запроса статистики:**
```bash
curl http://localhost:8000/admin/stats \
  -H "X-User-Id: 99" \
  -H "X-User-Role: admin"
```

**Ожидаемый ответ:**
```json
{
  "total_tasks": 5,
  "by_status": {
    "todo": 2,
    "in_progress": 1,
    "done": 2
  }
}
```

---

### Задание 2 — Проверка состояния (`/health`)

| Метод | Маршрут | Описание |
|-------|---------|----------|
| `GET` | `/health` | Проверка работоспособности |

**Ответ при локальном запуске:**
```json
{"status": "ok", "env": "local"}
```

**Ответ в Docker:**
```json
{"status": "ok", "env": "docker"}
```

---

### Задание 3 — WebSocket-чат (`/ws/rooms/{room_id}`)

**Подключение:**
```
ws://localhost:8000/ws/rooms/{room_id}?username=alice
```

**Отправка сообщения:**
```json
{"type": "message", "text": "Всем привет!"}
```

**Получаемые события:**

| Тип | Описание |
|-----|----------|
| `join` | Пользователь подключился к комнате |
| `message` | Новое сообщение в комнате |
| `leave` | Пользователь отключился |
| `error` | Ошибка (например, сообщение > 300 символов) |

**HTTP-маршрут для просмотра участников:**
```bash
curl http://localhost:8000/rooms/python/users
```

**Ответ:**
```json
{"room_id": "python", "users": ["alice", "bob"]}
```

---

## Коды HTTP-статусов

| Код | Значение |
|-----|----------|
| 200 | Успешный ответ |
| 201 | Ресурс создан |
| 204 | Успешно, без тела ответа |
| 400 | Некорректный запрос |
| 401 | Не авторизован (нет/некорректный X-User-Id) |
| 403 | Доступ запрещён (недостаточно прав) |
| 404 | Ресурс не найден |
| 422 | Ошибка валидации данных |

---

## Технологии

- **FastAPI** — веб-фреймворк
- **Pydantic v2** — валидация данных
- **uvicorn** — ASGI-сервер
- **pytest** + **TestClient** — тестирование
- **Docker** + **docker compose** — контейнеризация
