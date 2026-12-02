import pytest

from tests.factories.application import ApplicationFactory
from tests.factories.course import CourseFactory


@pytest.mark.asyncio
async def test_course_applications(db_session):
    course = CourseFactory()
    await db_session.flush()

    app = ApplicationFactory(course=course)
    await db_session.flush()

    await db_session.refresh(course, ['applications'])
    assert len(course.applications) == 1
    assert course.applications[0].application_id == app.application_id
    assert app.course.course_id == course.course_id
