
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.services.statistics_service import StatisticsService


router = APIRouter(
    prefix="/statistics",
    tags=["Statistics"]
)


@router.get("/")
def get_statistics(db: Session = Depends(get_db)):
    service = StatisticsService(db)

    return service.get_statistics()
