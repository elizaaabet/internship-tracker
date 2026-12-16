
from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.schemas.interview import (
    InterviewCreate,
    InterviewRead,
    InterviewUpdate,
)
from app.services.interview_service import InterviewService


router = APIRouter(
    prefix="/interviews",
    tags=["Interviews"]
)


@router.post("/", response_model=InterviewRead, status_code=201)
def create_interview(
    data: InterviewCreate,
    db: Session = Depends(get_db)
):
    service = InterviewService(db)
    interview = service.create_interview(data)

    if interview is None:
        raise HTTPException(
            status_code=404,
            detail="Вакансия не найдена"
        )

    return interview


@router.get("/", response_model=list[InterviewRead])
def get_interviews(
    application_id: int | None = None,
    db: Session = Depends(get_db)
):
    service = InterviewService(db)

    return service.get_interviews(application_id)


@router.put("/{interview_id}", response_model=InterviewRead)
def update_interview(
    interview_id: int,
    data: InterviewUpdate,
    db: Session = Depends(get_db)
):
    service = InterviewService(db)
    interview = service.update_interview(interview_id, data)

    if interview is None:
        raise HTTPException(
            status_code=404,
            detail="Собеседование не найдено"
        )

    return interview


@router.delete("/{interview_id}", status_code=204)
def delete_interview(
    interview_id: int,
    db: Session = Depends(get_db)
):
    service = InterviewService(db)

    if not service.delete_interview(interview_id):
        raise HTTPException(
            status_code=404,
            detail="Собеседование не найдено"
        )

    return Response(status_code=204)
