from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from sqlalchemy import select
from sqlalchemy.engine import make_url

from app.core.config import settings

from app.database.connection import SessionLocal
from app.main import app as api, lifespan as api_lifespan
from app.models.application import Application
from app.models.company import Company
from app.models.enums import (
    ApplicationPriority,
    ApplicationStatus,
    InterviewOutcome,
    InterviewStage,
)
from app.models.interview import Interview
from app.models.status_history import StatusHistory


def seed_demo():
    with SessionLocal() as db:
        if db.scalar(select(Company.id).limit(1)) is not None:
            return

        now = datetime.now(timezone.utc)
        companies = [
            Company(name="Демо: Север", industry="Технологии"),
            Company(name="Демо: Вектор", industry="Аналитика"),
            Company(name="Демо: Горизонт", industry="Образование"),
        ]
        db.add_all(companies)
        db.flush()

        vacancies = [
            Application(
                company_id=companies[0].id,
                title="Python Intern",
                status=ApplicationStatus.SAVED,
                priority=ApplicationPriority.HIGH,
                is_favorite=True,
                deadline=now + timedelta(hours=12),
                salary_min=60000,
                salary_max=90000,
            ),
            Application(
                company_id=companies[0].id,
                title="Backend Developer",
                status=ApplicationStatus.APPLIED,
                applied_at=now - timedelta(days=4),
            ),
            Application(
                company_id=companies[1].id,
                title="Продуктовый аналитик",
                status=ApplicationStatus.INTERVIEW,
                applied_at=now - timedelta(days=10),
                priority=ApplicationPriority.HIGH,
                salary_min=80000,
                salary_max=110000,
            ),
            Application(
                company_id=companies[1].id,
                title="BI-аналитик",
                status=ApplicationStatus.OFFER,
                applied_at=now - timedelta(days=18),
            ),
            Application(
                company_id=companies[2].id,
                title="Data Science Intern",
                status=ApplicationStatus.REJECTED,
                applied_at=now - timedelta(days=25),
            ),
        ]
        db.add_all(vacancies)
        db.flush()

        db.add_all([
            Interview(
                application_id=vacancies[2].id,
                scheduled_at=now + timedelta(days=2),
                stage=InterviewStage.TECHNICAL,
                outcome=InterviewOutcome.PLANNED,
                notes="Тестовое собеседование",
            ),
            StatusHistory(
                application_id=vacancies[4].id,
                old_status=ApplicationStatus.APPLIED,
                new_status=ApplicationStatus.REJECTED,
                comment="Пример отказа",
            ),
        ])
        db.commit()


@asynccontextmanager
async def lifespan(app: FastAPI):
    database_path = Path(make_url(settings.database_url).database)
    if database_path.name != "internship_demo.db":
        raise RuntimeError("Укажите отдельную демонстрационную базу internship_demo.db")

    async with api_lifespan(api):
        seed_demo()
        yield


app = FastAPI(
    title="Internship Tracker Demo",
    lifespan=lifespan,
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)

frontend_dir = Path(__file__).resolve().parents[2] / "frontend" / "dist"
app.mount("/api", api)
app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="frontend")
