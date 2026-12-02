from datetime import datetime, timezone

import factory

from app.core.constants import LessonConsts
from app.models.lesson import Lesson


class LessonFactory(factory.alchemy.SQLAlchemyModelFactory):
    class Meta:
        model = Lesson


    lesson_id = factory.Sequence(lambda n: n)
    application = factory.SubFactory("tests.factories.application.ApplicationFactory")
    scheduled_at = factory.LazyFunction(lambda: datetime.now(timezone.utc))
    completed_at = None
    lesson_type = factory.Iterator(["individual", "group"])
    status = factory.Iterator(["scheduled", "completed", "canceled"])
    result = factory.Faker("text")
    level_assessment = factory.Faker("text", max_nb_chars=LessonConsts.LEVEL_ASSESSMENT_LENGTH)
    recommendations = factory.Faker("text")
    lesson_number = factory.Sequence(lambda n: n)
    topic = factory.Faker("text", max_nb_chars=LessonConsts.TOPIC_LENGTH)
