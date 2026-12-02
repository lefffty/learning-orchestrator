from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import LessonConsts
from app.models.base import Base


class Lesson(Base):
    __tablename__ = "lesson"

    lesson_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    application_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("application.application_id"), nullable=False)
    scheduled_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    completed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    lesson_type: Mapped[str] = mapped_column(String(LessonConsts.LESSON_TYPE_LENGTH), nullable=False)
    status: Mapped[str] = mapped_column(String(LessonConsts.STATUS_LENGTH), nullable=False)
    result: Mapped[str] = mapped_column(Text, nullable=True)
    level_assessment: Mapped[str] = mapped_column(String(LessonConsts.LEVEL_ASSESSMENT_LENGTH), nullable=True)
    recommendations: Mapped[str] = mapped_column(Text, nullable=True)
    lesson_number: Mapped[int] = mapped_column(Integer, nullable=False)
    topic: Mapped[str] = mapped_column(String(LessonConsts.TOPIC_LENGTH), nullable=True)

    application: Mapped["Application"] = relationship(back_populates="lessons")
