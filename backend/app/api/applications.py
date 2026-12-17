
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.schemas.application import (
    ApplicationCreate,
    ApplicationRead,
    ApplicationUpdate,
    ApplicationStatusUpdate,
    ApplicationPreferencesUpdate,
    StatusHistoryRead,
)
from fastapi import Response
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


@router.patch("/{application_id}/status", response_model=ApplicationRead)
def update_application_status(
    application_id: int,
    data: ApplicationStatusUpdate,
    db: Session = Depends(get_db)
):
    service = ApplicationService(db)

    application = service.update_status(
        application_id=application_id,
        new_status=data.status,
        comment=data.comment
    )

    if application is None:
        raise HTTPException(
            status_code=404,
            detail="Заявка не найдена"
        )

    return application


@router.get(
    "/{application_id}/history",
    response_model=list[StatusHistoryRead]
)
def get_application_history(
    application_id: int,
    db: Session = Depends(get_db)
):
    service = ApplicationService(db)

    history = service.get_status_history(application_id)

    if history is None:
        raise HTTPException(
            status_code=404,
            detail="Заявка не найдена"
        )

    return history



@router.put("/{application_id}", response_model=ApplicationRead)
def update_application(
    application_id: int,
    data: ApplicationUpdate,
    db: Session = Depends(get_db)
):
    service = ApplicationService(db)

    try:
        application = service.update_application(
            application_id, data
        )
    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    if application is None:
        raise HTTPException(
            status_code=404,
            detail="Вакансия не найдена"
        )

    return application


@router.delete("/{application_id}", status_code=204)
def delete_application(
    application_id: int,
    db: Session = Depends(get_db)
):
    service = ApplicationService(db)

    if not service.delete_application(application_id):
        raise HTTPException(
            status_code=404,
            detail="Вакансия не найдена"
        )

    return Response(status_code=204)


@router.patch("/{application_id}/preferences", response_model=ApplicationRead)
def update_application_preferences(
    application_id: int,
    data: ApplicationPreferencesUpdate,
    db: Session = Depends(get_db)
):
    application = ApplicationService(db).update_preferences(application_id, data)
    if application is None:
        raise HTTPException(status_code=404, detail="Вакансия не найдена")
    return application
