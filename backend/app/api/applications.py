
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.schemas.application import ApplicationCreate, ApplicationRead
from app.services.application_service import ApplicationService


router = APIRouter(
    prefix="/applications",
    tags=["Applications"]
)


@router.post(
    "/",
    response_model=ApplicationRead,
    status_code=status.HTTP_201_CREATED
)
def create_application(
    data: ApplicationCreate,
    db: Session = Depends(get_db)
):
    service = ApplicationService(db)
    application = service.create_application(data)

    if application is None:
        raise HTTPException(
            status_code=404,
            detail="Компания не найдена. Сначала добавьте её в список."
        )

    return application


@router.get("/", response_model=list[ApplicationRead])
def get_applications(db: Session = Depends(get_db)):
    service = ApplicationService(db)
    return service.get_applications()


@router.get("/{application_id}", response_model=ApplicationRead)
def get_application(
    application_id: int,
    db: Session = Depends(get_db)
):
    service = ApplicationService(db)
    application = service.get_application(application_id)

    if application is None:
        raise HTTPException(
            status_code=404,
            detail="Вакансия не найдена"
        )

    return application
