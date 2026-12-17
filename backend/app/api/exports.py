from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.services.export_service import ExportService

router = APIRouter(prefix="/exports", tags=["Exports"])


@router.get("/applications.csv")
def export_applications(db: Session = Depends(get_db)):
    return Response(
        content=ExportService(db).applications_csv(),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="internship-applications.csv"',
                 "Cache-Control": "no-store"}
    )
