"""Проверки настроек, согласованности Alembic и логирования."""


import pytest
from alembic import command
from alembic.config import Config
from pydantic import ValidationError
from sqlalchemy import create_engine, inspect

from app.core.config import BACKEND_DIR, Settings, settings


def test_default_database_location(monkeypatch, tmp_path):
    monkeypatch.delenv("TRACKER_DATABASE_URL", raising=False)
    monkeypatch.chdir(tmp_path)
    configured = Settings(_env_file=None)
    assert configured.database_url == f"sqlite:///{BACKEND_DIR / 'internship_tracker.db'}"


def test_settings_from_env_file_and_environment(monkeypatch, tmp_path):
    env_file = tmp_path / ".env"
    target = tmp_path / "custom.db"
    env_file.write_text(
        f"TRACKER_DATABASE_URL=sqlite:///{target}\nTRACKER_LOG_LEVEL=WARNING\n",
        encoding="utf-8",
    )
    monkeypatch.delenv("TRACKER_DATABASE_URL", raising=False)
    monkeypatch.setenv("TRACKER_LOG_LEVEL", "ERROR")
    configured = Settings(_env_file=env_file)
    assert configured.database_url == f"sqlite:///{target}"
    assert configured.log_level == "ERROR"


def test_relative_database_location(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    configured = Settings(_env_file=None, database_url="sqlite:///./custom.db")
    assert configured.database_url == f"sqlite:///{BACKEND_DIR / 'custom.db'}"


@pytest.mark.parametrize("url", ["postgresql://localhost/db", "sqlite:///:memory:", "sqlite:///file.db?mode=ro"])
def test_unsupported_database_configuration(url):
    with pytest.raises(ValidationError):
        Settings(_env_file=None, database_url=url)


def test_alembic_uses_same_database_configuration(monkeypatch, tmp_path):
    target = tmp_path / "configured.db"
    url = f"sqlite:///{target}"
    monkeypatch.setattr(settings, "database_url", url)
    config = Config(str(BACKEND_DIR / "alembic.ini"))
    command.upgrade(config, "head")

    engine = create_engine(url)
    try:
        assert {"companies", "applications", "alembic_version"} <= set(inspect(engine).get_table_names())
    finally:
        engine.dispose()


def test_request_logs_status_without_query_values(client, caplog):
    with caplog.at_level("INFO", logger="uvicorn.error.internship_tracker"):
        response = client.get("/health", params={"private": "do-not-log-this"})
    assert response.status_code == 200
    messages = [r.getMessage() for r in caplog.records if r.name == "uvicorn.error.internship_tracker"]
    assert any("method=GET route=/health status=200 duration_ms=" in message for message in messages)
    assert all("do-not-log-this" not in message for message in messages)


def test_request_logs_error_status(client, caplog):
    with caplog.at_level("INFO", logger="uvicorn.error.internship_tracker"):
        response = client.get("/companies/999")
    assert response.status_code == 404
    assert "route=/companies/{company_id} status=404" in caplog.text
