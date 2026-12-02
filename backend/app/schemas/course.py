from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field

from app.core.constants import CourseConsts


class CourseCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=CourseConsts.NAME_LENGTH)
    description: str = Field(..., min_length=1)
    price: Decimal = Field(..., gt=0, max_digits=CourseConsts.PRICE_PRECISION, decimal_places=CourseConsts.PRICE_SCALE)
    lesson_count: int = Field(..., gt=0)


class CourseUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=CourseConsts.NAME_LENGTH)
    description: Optional[str] = Field(None, min_length=1)
    price: Optional[Decimal] = Field(None, gt=0, max_digits=CourseConsts.PRICE_PRECISION, decimal_places=CourseConsts.PRICE_SCALE)
    lesson_count: Optional[int] = Field(None, gt=0)


class CourseResponse(BaseModel):
    course_id: int
    name: str
    description: str
    price: Decimal
    lesson_count: int

    class Config:
        from_attributes = True
