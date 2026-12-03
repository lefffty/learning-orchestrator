from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field

from app.core.constants import ApplicationConsts


class ApplicationCreate(BaseModel):
    course_id: int


class ApplicationUpdate(BaseModel):
    course_id: Optional[int] = None
    agreed_price: Optional[Decimal] = Field(
        None,
        ge=0,
        max_digits=ApplicationConsts.AGREED_PRICE_PRECISION,
        decimal_places=ApplicationConsts.AGREED_PRICE_SCALE,
    )
    agreed_lesson_count: Optional[int] = Field(None, ge=0)


class ApplicationVerify(BaseModel):
    agreed_price: Decimal = Field(
        ...,
        ge=0,
        max_digits=ApplicationConsts.AGREED_PRICE_PRECISION,
        decimal_places=ApplicationConsts.AGREED_PRICE_SCALE,
    )
    agreed_lesson_count: int = Field(..., gt=0)


class ApplicationAssignTeacher(BaseModel):
    teacher_id: int


class ApplicationResponse(BaseModel):
    application_id: int
    student_id: int
    teacher_id: Optional[int] = None
    admin_id: Optional[int] = None
    course_id: int
    created_at: datetime
    verified: bool
    agreed_price: Decimal
    agreed_lesson_count: int

    class Config:
        from_attributes = True
