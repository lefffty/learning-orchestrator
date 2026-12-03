from datetime import datetime, timezone
from decimal import Decimal
from typing import List, Optional

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.models.application import Application
from app.models.payment import Payment


class PaymentRepository:
    def __init__(self, db: AsyncSession):
        self._db = db

    async def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        requester_id: Optional[int] = None,
        is_admin: bool = False,
    ) -> List[Payment]:
        stmt = select(Payment).options(joinedload(Payment.application))

        if not is_admin and requester_id is not None:
            stmt = stmt.join(Application).where(
                Application.student_id == requester_id
            )

        stmt = stmt.order_by(Payment.payment_date.desc()).offset(skip).limit(limit)
        result = await self._db.execute(stmt)
        return list(result.scalars().all())

    async def get_by_id(self, payment_id: int) -> Optional[Payment]:
        stmt = (
            select(Payment)
            .options(joinedload(Payment.application))
            .where(Payment.payment_id == payment_id)
        )
        result = await self._db.execute(stmt)
        return result.scalar_one_or_none()

    async def create(
        self, application_id: int, amount: Decimal
    ) -> Payment:
        payment = Payment(
            application_id=application_id,
            amount=amount,
            payment_date=datetime.now(timezone.utc),
            status="pending",
        )
        self._db.add(payment)
        await self._db.flush()
        return payment

    async def confirm(self, payment_id: int) -> Optional[Payment]:
        stmt = (
            update(Payment)
            .where(Payment.payment_id == payment_id)
            .values(status="confirmed")
            .returning(Payment)
        )
        result = await self._db.execute(stmt)
        await self._db.flush()
        return result.scalar_one_or_none()
