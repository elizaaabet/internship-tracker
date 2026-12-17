"""HTTP-методы, ошибочные запросы и граничные значения."""

import pytest
from sqlalchemy import text


def test_home(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to Internship Tracker!",
        "status": "Application is running",
    }


@pytest.mark.parametrize("endpoint", ["/companies/", "/applications/", "/interviews/"])
def test_empty_lists(client, endpoint):
    response = client.get(endpoint)
    assert response.status_code == 200
    assert response.json() == []


def test_read_company_and_application(client, company, application):
    response = client.get(f"/companies/{company['id']}")
    assert response.status_code == 200
    assert response.json()["name"] == company["name"]

    response = client.get("/applications/")
    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [application["id"]]

    response = client.get(f"/applications/{application['id']}")
    assert response.status_code == 200
    assert response.json()["title"] == "Test Intern"
    assert response.json()["company_id"] == company["id"]


def test_duplicate_company_returns_message_and_allows_next_create(client, company):
    response = client.post("/companies/", json={"name": company["name"]})
    assert response.status_code == 409
    assert response.json() == {"detail": "Компания уже есть в списке"}

    response = client.post("/companies/", json={"name": "Another Company"})
    assert response.status_code == 201
    assert len(client.get("/companies/").json()) == 2


@pytest.mark.parametrize("payload", [{}, {"name": ""}, {"name": "X" * 151}])
def test_invalid_company_name(client, payload):
    response = client.post("/companies/", json=payload)
    assert response.status_code == 422
    assert client.get("/companies/").json() == []


def test_company_name_at_maximum_length(client):
    name = "X" * 150
    response = client.post("/companies/", json={"name": name})
    assert response.status_code == 201
    assert response.json()["name"] == name


@pytest.mark.parametrize(
    ("method", "path", "payload"),
    [
        ("GET", "/companies/999", None),
        ("PUT", "/companies/999", {"name": "New"}),
        ("DELETE", "/companies/999", None),
        ("GET", "/applications/999", None),
        ("PUT", "/applications/999", {"company_id": 1, "title": "New"}),
        ("DELETE", "/applications/999", None),
        ("PATCH", "/applications/999/status", {"status": "applied"}),
        ("GET", "/applications/999/history", None),
        ("PATCH", "/applications/999/preferences", {"priority": "high"}),
        ("PUT", "/interviews/999", {"scheduled_at": "2027-01-20T14:00:00"}),
        ("DELETE", "/interviews/999", None),
        ("POST", "/applications/", {"company_id": 999, "title": "Intern"}),
        ("POST", "/interviews/", {"application_id": 999, "scheduled_at": "2027-01-20T14:00:00"}),
    ],
)
def test_missing_resources(client, method, path, payload):
    response = client.request(method, path, json=payload)
    assert response.status_code == 404
    assert isinstance(response.json()["detail"], str)


@pytest.mark.parametrize(
    "invalid_fields",
    [
        {"title": ""},
        {"title": "X" * 151},
        {"salary_min": -1},
        {"salary_max": -1},
        {"salary_min": 200, "salary_max": 100},
        {"currency": "RUBB"},
        {"status": "unknown"},
        {"deadline": "not-a-date"},
    ],
)
def test_invalid_application_fields(client, company, invalid_fields):
    payload = {"company_id": company["id"], "title": "Intern", **invalid_fields}
    response = client.post("/applications/", json=payload)
    assert response.status_code == 422
    assert client.get("/applications/").json() == []


def test_zero_salary_and_equal_bounds_are_valid(client, company):
    response = client.post(
        "/applications/",
        json={"company_id": company["id"], "title": "Intern", "salary_min": 0, "salary_max": 0},
    )
    assert response.status_code == 201
    assert response.json()["salary_min"] == response.json()["salary_max"] == 0


def test_update_application_missing_company_preserves_record(client, application):
    path = f"/applications/{application['id']}"
    response = client.put(path, json={"company_id": 999, "title": "New"})
    assert response.status_code == 404
    assert client.get(path).json()["title"] == application["title"]


def test_invalid_status_does_not_change_application(client, application):
    path = f"/applications/{application['id']}"
    assert client.patch(path + "/status", json={"status": "unknown"}).status_code == 422
    assert client.get(path).json()["status"] == "saved"
    assert client.get(path + "/history").json() == []


def test_status_history_and_repeated_status(client, application):
    path = f"/applications/{application['id']}"
    payload = {"status": "applied", "comment": "Resume sent"}
    assert client.patch(path + "/status", json=payload).status_code == 200
    assert client.patch(path + "/status", json=payload).status_code == 200
    response = client.get(path + "/history")
    assert response.status_code == 200
    history = response.json()
    assert len(history) == 1
    assert history[0]["application_id"] == application["id"]
    assert history[0]["old_status"] == "saved"
    assert history[0]["new_status"] == "applied"
    assert history[0]["comment"] == "Resume sent"


def test_interview_lifecycle_and_filter(client, company, application):
    other = client.post(
        "/applications/", json={"company_id": company["id"], "title": "Other"}
    )
    assert other.status_code == 201

    response = client.post(
        "/interviews/",
        json={"application_id": application["id"], "scheduled_at": "2027-01-20T14:00:00", "stage": "hr"},
    )
    assert response.status_code == 201
    interview = response.json()
    assert interview["outcome"] == "planned"

    response = client.get("/interviews/", params={"application_id": application["id"]})
    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [interview["id"]]
    response = client.get("/interviews/", params={"application_id": other.json()["id"]})
    assert response.status_code == 200 and response.json() == []

    path = f"/interviews/{interview['id']}"
    response = client.put(
        path, json={"scheduled_at": "2027-01-21T15:00:00", "stage": "technical", "outcome": "passed"}
    )
    assert response.status_code == 200
    assert response.json()["stage"] == "technical"
    assert response.json()["scheduled_at"] == "2027-01-21T15:00:00"
    assert response.json()["outcome"] == "passed"
    assert client.get("/interviews/").json()[0]["outcome"] == "passed"

    response = client.delete(path)
    assert response.status_code == 204
    assert not response.content
    assert client.get("/interviews/").json() == []


@pytest.mark.parametrize(
    "invalid_fields",
    [{"scheduled_at": "tomorrow"}, {"stage": "unknown"}, {"outcome": "unknown"}],
)
def test_invalid_interview_fields(client, application, invalid_fields):
    response = client.post(
        "/interviews/",
        json={
            "application_id": application["id"],
            "scheduled_at": "2027-01-20T14:00:00",
            **invalid_fields,
        },
    )
    assert response.status_code == 422
    assert client.get("/interviews/").json() == []


def test_delete_application_removes_related_records(client, application, test_engine):
    application_id = application["id"]
    path = f"/applications/{application_id}"
    assert client.patch(path + "/status", json={"status": "applied"}).status_code == 200
    assert client.post(
        "/interviews/",
        json={"application_id": application_id, "scheduled_at": "2027-01-20T14:00:00"},
    ).status_code == 201
    assert client.delete(path).status_code == 204

    assert client.get("/interviews/").json() == []
    assert client.get(path + "/history").status_code == 404
    with test_engine.connect() as connection:
        assert connection.execute(text("SELECT COUNT(*) FROM status_history")).scalar_one() == 0
        assert connection.execute(text("PRAGMA foreign_key_check")).all() == []


def test_statistics_counts_offers_and_updates_after_delete(client, application):
    path = f"/applications/{application['id']}"
    assert client.patch(path + "/status", json={"status": "offer"}).status_code == 200
    response = client.get("/statistics/")
    assert response.status_code == 200
    data = response.json()
    assert data["total_offers"] == 1
    assert data["by_status"]["offer"] == 1
    assert sum(data["by_status"].values()) == data["total_applications"] == 1

    assert client.delete(path).status_code == 204
    data = client.get("/statistics/").json()
    assert data["total_offers"] == data["total_applications"] == 0
