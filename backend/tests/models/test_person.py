import pytest

from tests.factories.application import ApplicationFactory
from tests.factories.person import PersonFactory
from tests.factories.person_role import PersonRoleFactory
from tests.factories.role import RoleFactory
from tests.factories.trajectory import TrajectoryFactory


@pytest.mark.asyncio
async def test_person_applications_roles_trajectories(db_session):
    person = PersonFactory()
    await db_session.flush()

    app_student = ApplicationFactory(student=person)
    app_teacher = ApplicationFactory(teacher=person)
    app_admin = ApplicationFactory(admin=person)
    await db_session.flush()

    await db_session.refresh(person, [
        'student_applications', 'teacher_applications', 'admin_applications'
    ])
    assert len(person.student_applications) == 1
    assert person.student_applications[0].application_id == app_student.application_id
    assert len(person.teacher_applications) == 1
    assert person.teacher_applications[0].application_id == app_teacher.application_id
    assert len(person.admin_applications) == 1
    assert person.admin_applications[0].application_id == app_admin.application_id

    role = RoleFactory()
    _ = PersonRoleFactory(person=person, role=role)
    await db_session.flush()

    await db_session.refresh(person, ['person_roles'])
    await db_session.refresh(role, ['person_roles'])
    assert len(person.person_roles) == 1
    assert person.person_roles[0].role_id == role.role_id
    assert len(role.person_roles) == 1
    assert role.person_roles[0].person_id == person.person_id

    trajectory = TrajectoryFactory(person=person)
    await db_session.flush()
    await db_session.refresh(person, ['trajectories'])
    assert len(person.trajectories) == 1
    assert person.trajectories[0].trajectory_id == trajectory.trajectory_id
