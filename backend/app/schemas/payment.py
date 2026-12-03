from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field

from app.core.constants import PaymentConsts


class PaymentCreate(BaseModel):
    application_id: int
    amount: Decimal = Field(
        ...,
        gt=0,
        max_digits=PaymentConsts.AMOUNT_PRECISION,
        decimal_places=PaymentConsts.AMOUNT_SCALE,
    )

class PaymentResponse(BaseModel):
    payment_id: int
    application_id: int
    amount: Decimal
    payment_date: datetime
    status: str

    class Config:
        from_attributes = True
