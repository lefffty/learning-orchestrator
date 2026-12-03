from datetime import datetime, timezone
from typing import List, Optional

from sqlalchemy import or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.models.application import Application
from app.models.lesson import Lesson
from app.schemas.lesson import LessonComplete, LessonCreate


class LessonRepository:
    def __init__(self, db: AsyncSession):
        self._db = db

    async def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        requester_id: Optional[int] = None,
        is_admin: bool = False,
    ) -> List[Lesson]:
        stmt = select(Lesson).options(joinedload(Lesson.application))

        if not is_admin and requester_id is not None:
            stmt = stmt.join(Application).where(
                or_(
                    Application.student_id == requester_id,
                    Application.teacher_id == requester_id,
                )
            )

        stmt = stmt.order_by(Lesson.scheduled_at.desc()).offset(skip).limit(limit)
        result = await self._db.execute(stmt)
        return list(result.scalars().all())

    async def get_by_id(self, lesson_id: int) -> Optional[Lesson]:
        stmt = (
            select(Lesson)
            .options(joinedload(Lesson.application))
            .where(Lesson.lesson_id == lesson_id)
        )
        result = await self._db.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, data: LessonCreate) -> Lesson:
        lesson = Lesson(
            application_id=data.application_id,
            scheduled_at=data.scheduled_at,
            lesson_type=data.lesson_type,
            status="scheduled",
            lesson_number=data.lesson_number,
            topic=data.topic,
        )
        self._db.add(lesson)
        await self._db.flush()
        return lesson

    async def complete(
        self, lesson_id: int, data: LessonComplete
    ) -> Optional[Lesson]:
        stmt = (
            update(Lesson)
            .where(Lesson.lesson_id == lesson_id)
            .values(
                status="completed",
                completed_at=datetime.now(timezone.utc),
                result=data.result,
                level_assessment=data.level_assessment,
                recommendations=data.recommendations,
            )
            .returning(Lesson)
        )
        result = await self._db.execute(stmt)
        await self._db.flush()
        return result.scalar_one_or_none()
