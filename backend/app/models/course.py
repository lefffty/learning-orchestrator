from decimal import Decimal
from typing import List

from sqlalchemy import BigInteger, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import CourseConsts
from app.models.base import Base


class Course(Base):
    __tablename__ = "course"

    course_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    name: Mapped[str] = mapped_column(String(CourseConsts.NAME_LENGTH), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    price: Mapped[Decimal] = mapped_column(
        Numeric(CourseConsts.PRICE_PRECISION, CourseConsts.PRICE_SCALE), 
        nullable=False
    )
    lesson_count: Mapped[int] = mapped_column(Integer, nullable=False)

    applications: Mapped[List["Application"]] = relationship(back_populates="course")
