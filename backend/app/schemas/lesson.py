from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from app.core.constants import LessonConsts


class LessonCreate(BaseModel):
    application_id: int
    scheduled_at: datetime
    lesson_type: str = Field(..., max_length=LessonConsts.LESSON_TYPE_LENGTH)
    lesson_number: int = Field(..., gt=0)
    topic: Optional[str] = Field(None, max_length=LessonConsts.TOPIC_LENGTH)


class LessonComplete(BaseModel):
    result: str
    level_assessment: Optional[str] = Field(None, max_length=LessonConsts.LEVEL_ASSESSMENT_LENGTH)
    recommendations: Optional[str] = None


class LessonResponse(BaseModel):
    lesson_id: int
    application_id: int
    scheduled_at: datetime
    completed_at: Optional[datetime] = None
    lesson_type: str
    status: str
    result: Optional[str] = None
    level_assessment: Optional[str] = None
    recommendations: Optional[str] = None
    lesson_number: int
    topic: Optional[str] = None

    class Config:
        from_attributes = True
