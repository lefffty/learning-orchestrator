import factory

from app.core.constants import CourseConsts
from app.models.course import Course


class CourseFactory(factory.alchemy.SQLAlchemyModelFactory):
    class Meta:
        model = Course


    course_id = factory.Sequence(lambda n: n)
    name = factory.Faker("text", max_nb_chars=CourseConsts.NAME_LENGTH)
    description = factory.Faker("text")
    price = factory.Faker(
        "pydecimal",
        left_digits=CourseConsts.PRICE_PRECISION - CourseConsts.PRICE_SCALE,
        right_digits=CourseConsts.PRICE_SCALE,
        positive=True,
    )
    lesson_count = factory.Faker("random_int", min=1, max=50)
