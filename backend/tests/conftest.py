import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.main as main_module
from app.database.connection import get_db
from app.database.base import Base


@pytest.fixture
def test_engine():
    """Каждый тест получает новую SQLite-базу в памяти."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(connection, _):
        # Так же, как при обычном запуске приложения.
        connection.execute("PRAGMA foreign_keys=ON")

    try:
        Base.metadata.create_all(bind=engine)
        yield engine
    finally:
        engine.dispose()


@pytest.fixture
def client(test_engine, monkeypatch):
    """TestClient использует тестовую БД и не запускает Uvicorn."""
    testing_session = sessionmaker(bind=test_engine, autoflush=False)

    def override_get_db():
        with testing_session() as db:
            yield db

    # Переопределение действует только до завершения текущего теста.
    monkeypatch.setattr(main_module, "engine", test_engine)
    monkeypatch.setitem(main_module.app.dependency_overrides, get_db, override_get_db)

    with TestClient(main_module.app) as test_client:
        yield test_client


@pytest.fixture
def company(client):
    response = client.post("/companies/", json={"name": "Test Company"})
    assert response.status_code == 201
    return response.json()


@pytest.fixture
def application(client, company):
    response = client.post(
        "/applications/",
        json={"company_id": company["id"], "title": "Test Intern"},
    )
    assert response.status_code == 201
    return response.json()
