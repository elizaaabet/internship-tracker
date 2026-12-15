
from fastapi import FastAPI

app = FastAPI(
    title="Internship Tracker API",
    description="API for tracking job applications and interviews",
    version="0.1.0"
)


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
