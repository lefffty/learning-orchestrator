from datetime import datetime
from decimal import Decimal

from sqlalchemy import BigInteger, DateTime, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import PaymentConsts
from app.models.base import Base


class Payment(Base):
    __tablename__ = "payment"

    payment_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    application_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("application.application_id"), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(PaymentConsts.AMOUNT_PRECISION, PaymentConsts.AMOUNT_SCALE), nullable=False)
    payment_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    status: Mapped[str] = mapped_column(String(PaymentConsts.STATUS_LENGTH), nullable=False)

    application: Mapped["Application"] = relationship(back_populates="payments")
