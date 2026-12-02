from datetime import datetime, timezone

import factory

from app.core.constants import PaymentConsts
from app.models.payment import Payment


class PaymentFactory(factory.alchemy.SQLAlchemyModelFactory):
    class Meta:
        model = Payment


    payment_id = factory.Sequence(lambda n: n)
    application = factory.SubFactory("tests.factories.application.ApplicationFactory")
    amount = factory.Faker(
        "pydecimal",
        left_digits=PaymentConsts.AMOUNT_PRECISION - PaymentConsts.AMOUNT_SCALE,
        right_digits=PaymentConsts.AMOUNT_SCALE,
        positive=True,
    )
    payment_date = factory.LazyFunction(lambda: datetime.now(timezone.utc))
    status = factory.Iterator(["pending", "success", "failed"])
