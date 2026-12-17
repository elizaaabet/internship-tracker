
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.models.enums import ApplicationPriority, ApplicationStatus


class ApplicationUpdate(BaseModel):
    company_id: int
    title: str = Field(min_length=1, max_length=150)

    description: str | None = None
    location: str | None = None
    job_url: str | None = None
    employment_type: str | None = None

    salary_min: int | None = Field(default=None, ge=0)
    salary_max: int | None = Field(default=None, ge=0)

    currency: str = Field(default="RUB", min_length=3, max_length=3)

    applied_at: datetime | None = None
    deadline: datetime | None = None
    priority: ApplicationPriority = ApplicationPriority.MEDIUM
    is_favorite: bool = False

    @model_validator(mode="after")
    def validate_salary(self):
        if (
            self.salary_min is not None
            and self.salary_max is not None
            and self.salary_min > self.salary_max
        ):
            raise ValueError(
                "Минимальная зарплата не может быть больше максимальной"
            )
        return self


class ApplicationCreate(ApplicationUpdate):
    status: ApplicationStatus = ApplicationStatus.SAVED


class ApplicationRead(ApplicationCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime


class ApplicationStatusUpdate(BaseModel):
    status: ApplicationStatus
    comment: str | None = Field(default=None, max_length=1000)


class StatusHistoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    application_id: int
    old_status: ApplicationStatus | None
    new_status: ApplicationStatus
    changed_at: datetime
    comment: str | None


class ApplicationPreferencesUpdate(BaseModel):
    priority: ApplicationPriority | None = None
    is_favorite: bool | None = None

    @model_validator(mode="after")
    def validate_preferences(self):
        if not self.model_fields_set:
            raise ValueError("Укажите приоритет или избранное")
        if any(getattr(self, key) is None for key in self.model_fields_set):
            raise ValueError("Значения не могут быть null")
        return self
