from typing import List, Optional

from sqlalchemy import exists, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.application import Application
from app.models.course import Course
from app.schemas.course import CourseCreate, CourseUpdate


class CourseRepository:
    def __init__(self, db: AsyncSession):
        self._db = db

    async def get_all(self, skip: int = 0, limit: int = 100) -> List[Course]:
        stmt = select(Course).order_by(Course.course_id).offset(skip).limit(limit)
        result = await self._db.execute(stmt)
        return list(result.scalars().all())

    async def get_by_id(self, course_id: int) -> Optional[Course]:
        stmt = select(Course).where(Course.course_id == course_id)
        result = await self._db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_name(self, name: str) -> Optional[Course]:
        stmt = select(Course).where(Course.name == name)
        result = await self._db.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, data: CourseCreate) -> Course:
        course = Course(**data.model_dump())
        self._db.add(course)
        await self._db.flush()
        return course

    async def update(self, course_id: int, data: CourseUpdate) -> Optional[Course]:
        update_data = data.model_dump(exclude_unset=True)
        if not update_data:
            return await self.get_by_id(course_id)

        stmt = (
            update(Course)
            .where(Course.course_id == course_id)
            .values(**update_data)
            .returning(Course)
        )
        result = await self._db.execute(stmt)
        await self._db.flush()
        return result.scalar_one_or_none()

    async def delete(self, course_id: int) -> bool:
        course = await self.get_by_id(course_id)
        if course is None:
            return False
        await self._db.delete(course)
        return True

    async def has_applications(self, course_id: int) -> bool:
        stmt = select(exists().where(Application.course_id == course_id))
        result = await self._db.execute(stmt)
        return result.scalar_one()
        