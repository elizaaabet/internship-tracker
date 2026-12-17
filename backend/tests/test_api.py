
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.main as main_module

from app.database.connection import get_db


@pytest.fixture
def client(monkeypatch):

    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    TestingSession = sessionmaker(bind=test_engine)

    def override_get_db():
        db = TestingSession()

        try:
            yield db
        finally:
            db.close()

    monkeypatch.setattr(main_module, "engine", test_engine)

    app = main_module.app
    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
        test_engine.dispose()


def test_health(client):

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_companies(client):

    data = {"name": "Test Company"}

    response = client.post("/companies/", json=data)

    assert response.status_code == 201

    response = client.post("/companies/", json=data)

    assert response.status_code == 409

    response = client.get("/companies/")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_application_lifecycle(client):

    company = client.post(
        "/companies/",
        json={"name": "Test Company"}
    ).json()

    response = client.post(
        "/applications/",
        json={
            "company_id": company["id"],
            "title": "Test Intern"
        }
    )

    assert response.status_code == 201

    application_id = response.json()["id"]

    response = client.patch(
        f"/applications/{application_id}/status",
        json={"status": "applied"}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "applied"

    response = client.get(
        f"/applications/{application_id}/history"
    )

    assert response.status_code == 200
    assert len(response.json()) == 1

    response = client.put(
        f"/applications/{application_id}",
        json={
            "company_id": company["id"],
            "title": "Updated Intern"
        }
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Updated Intern"
    assert response.json()["status"] == "applied"

    response = client.delete(
        f"/applications/{application_id}"
    )

    assert response.status_code == 204

    response = client.get(
        f"/applications/{application_id}"
    )

    assert response.status_code == 404


def test_interviews_and_statistics(client):

    company = client.post(
        "/companies/",
        json={"name": "Test Company"}
    ).json()

    application = client.post(
        "/applications/",
        json={
            "company_id": company["id"],
            "title": "Test Intern"
        }
    ).json()

    response = client.post(
        "/interviews/",
        json={
            "application_id": application["id"],
            "scheduled_at": "2027-01-20T14:00:00",
            "stage": "hr"
        }
    )

    assert response.status_code == 201

    response = client.get("/statistics/")

    assert response.status_code == 200

    data = response.json()

    assert data["total_companies"] == 1
    assert data["total_applications"] == 1
    assert data["total_interviews"] == 1


def test_company_edit_and_safe_delete(client):
    first = client.post("/companies/", json={"name": "First"}).json()
    other = client.post("/companies/", json={"name": "Other"}).json()
    path = f"/companies/{first['id']}"
    updated = client.put(path, json={"name": "Renamed", "industry": "IT"})
    assert updated.status_code == 200 and updated.json()["industry"] == "IT"
    assert client.put(path, json={"name": other["name"]}).status_code == 409
    vacancy = client.post("/applications/", json={"company_id": first["id"], "title": "Intern"}).json()
    assert client.delete(path).status_code == 409
    assert client.get(f"/applications/{vacancy['id']}").status_code == 200
    assert client.delete(f"/applications/{vacancy['id']}").status_code == 204
    assert client.delete(path).status_code == 204
    assert client.delete(path).status_code == 404


def test_preferences_defaults_persistence_validation(client):
    company = client.post("/companies/", json={"name": "Preferences"}).json()
    vacancy = client.post("/applications/", json={"company_id": company["id"], "title": "Intern"}).json()
    path = f"/applications/{vacancy['id']}"
    assert vacancy["priority"] == "medium" and vacancy["is_favorite"] is False
    response = client.patch(path + "/preferences", json={"priority": "high", "is_favorite": True})
    assert response.status_code == 200
    assert response.json()["priority"] == "high" and response.json()["is_favorite"] is True
    assert client.patch(path + "/preferences", json={"priority": "urgent"}).status_code == 422
    assert client.patch(path + "/preferences", json={"is_favorite": None}).status_code == 422
    assert client.patch(path + "/preferences", json={}).status_code == 422
    assert client.patch("/applications/999/preferences", json={"is_favorite": True}).status_code == 404
    response = client.put(path, json={"company_id": company["id"], "title": "Renamed"})
    assert response.json()["priority"] == "high" and response.json()["is_favorite"] is True
    assert client.patch(path + "/preferences", json={"is_favorite": False}).status_code == 200
    result = client.get(path).json()
    assert result["priority"] == "high" and result["is_favorite"] is False


def test_analytics_empty(client):
    response = client.get("/analytics/")
    assert response.status_code == 200
    data = response.json()
    assert data["funnel"] == {"applied": 0, "hr_screening": 0, "interview": 0, "offer": 0}
    assert data["interview_conversion"] is None and data["offer_conversion"] is None
    assert len(data["weekly_applications"]) == 12


def test_analytics_uses_history_and_unique_vacancies(client):
    from datetime import datetime, timezone
    company = client.post("/companies/", json={"name": "Analytics"}).json()
    def create(title, **kwargs):
        return client.post("/applications/", json={
            "company_id": company["id"], "title": title, **kwargs
        }).json()["id"]
    offer = create("Offer", applied_at=datetime.now(timezone.utc).isoformat())
    rejected = create("Previously interviewed")
    withdrawn = create("Never submitted")
    unknown = create("Direct application", status="applied")
    cancelled = create("Cancelled interview")
    for item_id, status in [(offer, "applied"), (offer, "offer"), (offer, "rejected"),
                            (rejected, "applied"), (rejected, "interview"), (rejected, "rejected"),
                            (withdrawn, "withdrawn")]:
        assert client.patch(f"/applications/{item_id}/status", json={"status": status}).status_code == 200
    assert client.post("/interviews/", json={
        "application_id": cancelled, "scheduled_at": "2027-01-20T14:00:00",
        "stage": "hr", "outcome": "cancelled"
    }).status_code == 201
    data = client.get("/analytics/").json()
    assert data["funnel"] == {"applied": 3, "hr_screening": 2, "interview": 2, "offer": 1}
    assert data["interview_conversion"] == 66.7 and data["offer_conversion"] == 33.3
    assert data["unknown_application_dates"] == 1
    assert sum(week["count"] for week in data["weekly_applications"]) == 2


def test_csv_export(client):
    import csv
    from io import StringIO
    company = client.post("/companies/", json={"name": "Ромашка; ООО"}).json()
    response = client.post("/applications/", json={
        "company_id": company["id"], "title": "=1+1", "priority": "high",
        "is_favorite": True, "description": 'Тест; "кавычки"\nВторая строка'
    })
    assert response.status_code == 201
    response = client.get("/exports/applications.csv")
    assert response.status_code == 200
    assert response.content.startswith(b"\xef\xbb\xbf")
    assert "attachment" in response.headers["content-disposition"]
    rows = list(csv.DictReader(StringIO(response.content.decode("utf-8-sig")), delimiter=";"))
    assert len(rows) == 1
    assert rows[0]["Компания"] == "Ромашка; ООО"
    assert rows[0]["Вакансия"] == "'=1+1"
    assert rows[0]["Приоритет"] == "high" and rows[0]["Избранное"] == "Да"
    assert rows[0]["Описание"] == 'Тест; "кавычки"\nВторая строка'
