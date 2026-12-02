from datetime import datetime
from decimal import Decimal
from typing import List

from sqlalchemy import (BigInteger, Boolean, DateTime, ForeignKey, Integer,
                        Numeric)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import ApplicationConsts
from app.models.base import Base


class Application(Base):
    __tablename__ = "application"

    application_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    student_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("person.person_id"), nullable=False)
    teacher_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("person.person_id"), nullable=False)
    admin_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("person.person_id"), nullable=False)
    course_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("course.course_id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    verified: Mapped[bool] = mapped_column(Boolean, nullable=False)
    agreed_price: Mapped[Decimal] = mapped_column(
        Numeric(ApplicationConsts.AGREED_PRICE_PRECISION, ApplicationConsts.AGREED_PRICE_SCALE),
        nullable=False
    )
    agreed_lesson_count: Mapped[int] = mapped_column(Integer, nullable=False)

    student: Mapped["Person"] = relationship(foreign_keys=[student_id], back_populates="student_applications")
    teacher: Mapped["Person"] = relationship(foreign_keys=[teacher_id], back_populates="teacher_applications")
    admin: Mapped["Person"] = relationship(foreign_keys=[admin_id], back_populates="admin_applications")
    course: Mapped["Course"] = relationship(back_populates="applications")
    
    lessons: Mapped[List["Lesson"]] = relationship(back_populates="application")
    payments: Mapped[List["Payment"]] = relationship(back_populates="application")
    processes: Mapped[List["Process"]] = relationship(back_populates="application")
