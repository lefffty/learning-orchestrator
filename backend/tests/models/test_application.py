import pytest

from app.models.course import Course
from app.models.person import Person
from tests.factories.application import ApplicationFactory
from tests.factories.lesson import LessonFactory
from tests.factories.payment import PaymentFactory
from tests.factories.process import ProcessFactory


@pytest.mark.asyncio
async def test_application_relationships(db_session):
    app = ApplicationFactory()
    await db_session.flush()

    assert isinstance(app.student, Person)
    assert isinstance(app.teacher, Person)
    assert isinstance(app.admin, Person)
    assert isinstance(app.course, Course)

    lesson = LessonFactory(application=app)
    payment = PaymentFactory(application=app)
    process = ProcessFactory(application=app)
    await db_session.flush()

    await db_session.refresh(app, ["lessons", "payments", "processes"])
    assert len(app.lessons) == 1
    assert app.lessons[0].lesson_id == lesson.lesson_id
    assert len(app.payments) == 1
    assert app.payments[0].payment_id == payment.payment_id
    assert len(app.processes) == 1
    assert app.processes[0].process_id == process.process_id

    await db_session.refresh(lesson, ["application"])
    assert lesson.application.application_id == app.application_id
