from datetime import datetime, timezone

import factory

from app.core.constants import ApplicationConsts
from app.models.application import Application


class ApplicationFactory(factory.alchemy.SQLAlchemyModelFactory):
    class Meta:
        model = Application


    application_id = factory.Sequence(lambda n: n)
    student = factory.SubFactory("tests.factories.person.PersonFactory")
    teacher = factory.SubFactory("tests.factories.person.PersonFactory")
    admin = factory.SubFactory("tests.factories.person.PersonFactory")
    course = factory.SubFactory("tests.factories.course.CourseFactory")
    created_at = factory.LazyFunction(lambda: datetime.now(timezone.utc))
    verified = factory.Faker("boolean")
    agreed_price = factory.Faker(
        "pydecimal",
        left_digits=ApplicationConsts.AGREED_PRICE_PRECISION - ApplicationConsts.AGREED_PRICE_SCALE,
        right_digits=ApplicationConsts.AGREED_PRICE_SCALE,
        positive=True,
    )
    agreed_lesson_count = factory.Faker("random_int", min=1, max=50)
