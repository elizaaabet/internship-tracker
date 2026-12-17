"""Настройки приложения из окружения и необязательного backend/.env."""

from pathlib import Path
from typing import Literal

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import make_url


BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="TRACKER_",
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
        validate_default=True,
    )

    project_name: str = "Internship Tracker API"
    version: str = "1.2.0"
    database_url: str = f"sqlite:///{BACKEND_DIR / 'internship_tracker.db'}"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"

    @field_validator("database_url")
    @classmethod
    def validate_database_url(cls, value: str) -> str:
        """Поддерживается файловая SQLite, как и в миграциях проекта."""
        url = make_url(value)
        if url.get_backend_name() != "sqlite" or not url.database or url.database == ":memory:":
            raise ValueError("Укажите URL файловой SQLite")
        if url.query:
            raise ValueError("Параметры URL SQLite не поддерживаются в этой конфигурации")
        path = Path(url.database).expanduser()
        if not path.is_absolute():
            path = BACKEND_DIR / path
        return url.set(database=str(path.resolve())).render_as_string(hide_password=False)


settings = Settings()
