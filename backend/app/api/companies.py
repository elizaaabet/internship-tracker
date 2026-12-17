
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.schemas.company import CompanyCreate, CompanyRead
from app.services.company_service import CompanyService


router = APIRouter(
    prefix="/companies",
    tags=["Companies"]
)


@router.post("/", response_model=CompanyRead, status_code=status.HTTP_201_CREATED)
def create_company(
    data: CompanyCreate,
    db: Session = Depends(get_db)
):
    service = CompanyService(db)

    try:
        return service.create_company(data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Компания уже есть в списке"
        )


@router.get("/", response_model=list[CompanyRead])
def get_companies(db: Session = Depends(get_db)):
    service = CompanyService(db)
    return service.get_companies()


@router.get("/{company_id}", response_model=CompanyRead)
def get_company(
    company_id: int,
    db: Session = Depends(get_db)
):
    service = CompanyService(db)
    company = service.get_company(company_id)

    if company is None:
        raise HTTPException(
            status_code=404,
            detail="Компания не найдена"
        )

    return company


@router.put("/{company_id}", response_model=CompanyRead)
def update_company(company_id: int, data: CompanyCreate, db: Session = Depends(get_db)):
    try:
        company = CompanyService(db).update_company(company_id, data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Компания уже есть в списке")
    if company is None:
        raise HTTPException(status_code=404, detail="Компания не найдена")
    return company


@router.delete("/{company_id}", status_code=204)
def delete_company(company_id: int, db: Session = Depends(get_db)):
    try:
        deleted = CompanyService(db).delete_company(company_id)
    except (ValueError, IntegrityError):
        db.rollback()
        raise HTTPException(status_code=409, detail="Сначала перенесите или удалите связанные вакансии")
    if not deleted:
        raise HTTPException(status_code=404, detail="Компания не найдена")
    return Response(status_code=204)
