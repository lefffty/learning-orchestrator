import pytest

from app.models.application import Application
from tests.factories.lesson import LessonFactory
from tests.factories.payment import PaymentFactory


@pytest.mark.asyncio
async def test_lesson_application_relationship(db_session):
    lesson = LessonFactory()
    await db_session.flush()
    assert isinstance(lesson.application, Application)
    await db_session.refresh(lesson.application, ['lessons'])
    assert lesson in lesson.application.lessons


@pytest.mark.asyncio
async def test_payment_application_relationship(db_session):
    payment = PaymentFactory()
    await db_session.flush()
    assert isinstance(payment.application, Application)
    await db_session.refresh(payment.application, ['payments'])
    assert payment in payment.application.payments
