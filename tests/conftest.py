# ============================================================
# ОБЩИЕ ФИКСТУРЫ ДЛЯ ТЕСТОВ
# ============================================================
# Используются во всех тестовых файлах через pytest fixtures.

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage


@pytest.fixture
def client():
    """Создаёт TestClient для тестирования HTTP-эндпоинтов."""
    return TestClient(app)


@pytest.fixture(autouse=True)
def clear_storage():
    """
    Очищает хранилище задач перед каждым тестом.
    autouse=True — применяется автоматически ко всем тестам.
    """
    storage.clear()
    yield
    storage.clear()
