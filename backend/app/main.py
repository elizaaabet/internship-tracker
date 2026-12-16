
from fastapi import FastAPI
from app.api.companies import router as companies_router
from app.api.applications import router as applications_router
from app.api.interviews import router as interviews_router
from app.api.statistics import router as statistics_router

app = FastAPI(
    title="Internship Tracker API",
    description="API for tracking job applications and interviews",
    version="0.1.0"
)

app.include_router(companies_router)
app.include_router(interviews_router)
app.include_router(statistics_router)
app.include_router(applications_router)
@app.get("/")
def home():
    return {
        "message": "Welcome to Internship Tracker!",
        "status": "Application is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "ok"
    }
