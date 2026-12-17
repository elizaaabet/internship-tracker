
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import inspect

from app.database.base import Base
from app.database.connection import engine
from app import models

from app.api.companies import router as companies_router
from app.api.applications import router as applications_router
from app.api.interviews import router as interviews_router
from app.api.statistics import router as statistics_router
from app.api.analytics import router as analytics_router
from app.api.exports import router as exports_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    columns = {column["name"] for column in inspect(engine).get_columns("applications")}
    if not {"priority", "is_favorite"} <= columns:
        raise RuntimeError("Обновите схему базы: python -m alembic upgrade head")
    yield


app = FastAPI(
    title="Internship Tracker API",
    description="API for tracking job applications and interviews",
    version="1.2.0",
    lifespan=lifespan
)

app.include_router(companies_router)
app.include_router(applications_router)
app.include_router(interviews_router)
app.include_router(statistics_router)
app.include_router(analytics_router)
app.include_router(exports_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to Internship Tracker!",
        "status": "Application is running"
    }


@app.get("/health")
def health_check():
    return {"status": "ok"}
