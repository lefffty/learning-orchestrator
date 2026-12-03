from datetime import datetime, timezone
from decimal import Decimal
from typing import List, Optional

from sqlalchemy import or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.application import Application
from app.schemas.application import ApplicationUpdate


class ApplicationRepository:
    def __init__(self, db: AsyncSession):
        self._db = db

    async def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        requester_id: Optional[int] = None,
        is_admin: bool = False,
        verified: Optional[bool] = None,
    ) -> List[Application]:
        stmt = select(Application)

        if not is_admin and requester_id is not None:
            stmt = stmt.where(
                or_(
                    Application.student_id == requester_id,
                    Application.teacher_id == requester_id,
                    Application.admin_id == requester_id,
                )
            )

        if verified is not None:
            stmt = stmt.where(Application.verified == verified)

        stmt = stmt.order_by(Application.application_id).offset(skip).limit(limit)
        result = await self._db.execute(stmt)
        return list(result.scalars().all())

    async def get_by_id(self, application_id: int) -> Optional[Application]:
        stmt = select(Application).where(
            Application.application_id == application_id
        )
        result = await self._db.execute(stmt)
        return result.scalar_one_or_none()

    async def create(
        self,
        student_id: int,
        course_id: int,
        agreed_price: Decimal,
        agreed_lesson_count: int,
        admin_id: Optional[int] = None,
    ) -> Application:
        application = Application(
            student_id=student_id,
            teacher_id=None,
            admin_id=admin_id,
            course_id=course_id,
            created_at=datetime.now(timezone.utc),
            verified=False,
            agreed_price=agreed_price,
            agreed_lesson_count=agreed_lesson_count,
        )
        self._db.add(application)
        await self._db.flush()
        return application

    async def update(
        self, application_id: int, data: ApplicationUpdate
    ) -> Optional[Application]:
        update_data = data.model_dump(exclude_unset=True)
        if not update_data:
            return await self.get_by_id(application_id)

        stmt = (
            update(Application)
            .where(Application.application_id == application_id)
            .values(**update_data)
            .returning(Application)
        )
        result = await self._db.execute(stmt)
        await self._db.flush()
        return result.scalar_one_or_none()

    async def verify(
        self,
        application_id: int,
        admin_id: int,
        agreed_price: Decimal,
        agreed_lesson_count: int,
    ) -> Optional[Application]:
        stmt = (
            update(Application)
            .where(Application.application_id == application_id)
            .values(
                admin_id=admin_id,
                agreed_price=agreed_price,
                agreed_lesson_count=agreed_lesson_count,
                verified=True,
            )
            .returning(Application)
        )
        result = await self._db.execute(stmt)
        await self._db.flush()
        return result.scalar_one_or_none()

    async def assign_teacher(
        self, application_id: int, teacher_id: int
    ) -> Optional[Application]:
        stmt = (
            update(Application)
            .where(Application.application_id == application_id)
            .values(teacher_id=teacher_id)
            .returning(Application)
        )
        result = await self._db.execute(stmt)
        await self._db.flush()
        return result.scalar_one_or_none()

    async def delete(self, application_id: int) -> bool:
        application = await self.get_by_id(application_id)
        if application is None:
            return False
        await self._db.delete(application)
        return True
