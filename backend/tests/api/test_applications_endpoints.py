import pytest
from httpx import AsyncClient

from app.models.person import Person
from tests.factories.application import ApplicationFactory
from tests.factories.course import CourseFactory


class TestApplicationsEndpoints:
    async def test_get_applications_as_student_sees_only_own(
        self, client: AsyncClient, user_token: str, regular_user: Person, db_session
    ):
        own = ApplicationFactory(student=regular_user)
        ApplicationFactory()
        await db_session.flush()

        headers = {"Authorization": f"Bearer {user_token}"}
        response = await client.get("/applications/", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["application_id"] == own.application_id


    async def test_get_applications_as_teacher_sees_assigned(
        self, client: AsyncClient, teacher_token: str, teacher_user: Person, db_session
    ):
        assigned = ApplicationFactory(teacher=teacher_user)
        ApplicationFactory()
        await db_session.flush()

        headers = {"Authorization": f"Bearer {teacher_token}"}
        response = await client.get("/applications/", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["application_id"] == assigned.application_id

    async def test_get_applications_as_admin_sees_all(
        self, client: AsyncClient, admin_token: str, db_session
    ):
        ApplicationFactory()
        ApplicationFactory()
        await db_session.flush()

        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.get("/applications/", headers=headers)
        assert response.status_code == 200
        assert len(response.json()) == 2

    async def test_get_applications_filter_by_verified(
        self, client: AsyncClient, admin_token: str, db_session
    ):
        ApplicationFactory(verified=True)
        ApplicationFactory(verified=False)
        await db_session.flush()

        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.get(
            "/applications/?verified=true", headers=headers
        )
        assert response.status_code == 200
        assert len(response.json()) == 1
        assert response.json()[0]["verified"] is True


    async def test_get_applications_unauthorized(self, client: AsyncClient):
        response = await client.get("/applications/")
        assert response.status_code == 401

    async def test_get_application_as_student(
        self, client: AsyncClient, user_token: str, regular_user: Person, db_session
    ):
        app = ApplicationFactory(student=regular_user)
        await db_session.flush()

        headers = {"Authorization": f"Bearer {user_token}"}
        response = await client.get(
            f"/applications/{app.application_id}", headers=headers
        )
        assert response.status_code == 200
        assert response.json()["application_id"] == app.application_id


    async def test_get_application_as_other_user_forbidden(
        self, client: AsyncClient, other_user_token: str, regular_user: Person, db_session
    ):
        app = ApplicationFactory(student=regular_user)
        await db_session.flush()

        headers = {"Authorization": f"Bearer {other_user_token}"}
        response = await client.get(
            f"/applications/{app.application_id}", headers=headers
        )
        assert response.status_code == 403


    async def test_get_application_as_admin(
        self, client: AsyncClient, admin_token: str, db_session
    ):
        app = ApplicationFactory()
        await db_session.flush()

        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.get(
            f"/applications/{app.application_id}", headers=headers
        )
        assert response.status_code == 200


    async def test_get_application_not_found(
        self, client: AsyncClient, admin_token: str
    ):
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.get("/applications/99999", headers=headers)
        assert response.status_code == 404

    async def test_create_application(
        self, client: AsyncClient, user_token: str, regular_user: Person, db_session
    ):
        course = CourseFactory(price="1500.00", lesson_count=8)
        await db_session.flush()

        headers = {"Authorization": f"Bearer {user_token}"}
        response = await client.post(
            "/applications/",
            json={"course_id": course.course_id},
            headers=headers,
        )
        assert response.status_code == 201
        body = response.json()
        assert body["student_id"] == regular_user.person_id
        assert body["course_id"] == course.course_id
        assert body["verified"] is False
        assert body["teacher_id"] is None
        assert body["admin_id"] is None


    async def test_create_application_course_not_found(
        self, client: AsyncClient, user_token: str
    ):
        headers = {"Authorization": f"Bearer {user_token}"}
        response = await client.post(
            "/applications/", json={"course_id": 99999}, headers=headers
        )
        assert response.status_code == 404


    async def test_create_application_unauthorized(self, client: AsyncClient):
        response = await client.post(
            "/applications/", json={"course_id": 1}
        )
        assert response.status_code == 401

    async def test_update_application_as_admin(
        self, client: AsyncClient, admin_token: str, db_session
    ):
        app = ApplicationFactory(agreed_price="100.00", verified=False)
        await db_session.flush()

        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.patch(
            f"/applications/{app.application_id}",
            json={"agreed_price": "500.00"},
            headers=headers,
        )
        assert response.status_code == 200
        assert float(response.json()["agreed_price"]) == 500.0


    async def test_update_verified_application_conflict(
        self, client: AsyncClient, admin_token: str, db_session
    ):
        app = ApplicationFactory(verified=True)
        await db_session.flush()

        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.patch(
            f"/applications/{app.application_id}",
            json={"agreed_price": "500.00"},
            headers=headers,
        )
        assert response.status_code == 409


    async def test_update_application_as_non_admin(
        self, client: AsyncClient, user_token: str, db_session
    ):
        app = ApplicationFactory()
        await db_session.flush()

        headers = {"Authorization": f"Bearer {user_token}"}
        response = await client.patch(
            f"/applications/{app.application_id}",
            json={"agreed_price": "500.00"},
            headers=headers,
        )
        assert response.status_code == 403


    async def test_update_application_not_found(
        self, client: AsyncClient, admin_token: str
    ):
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.patch(
            "/applications/99999", json={"agreed_price": "1.00"}, headers=headers
        )
        assert response.status_code == 404

    async def test_verify_application(
        self, client: AsyncClient, admin_token: str, admin_user: Person, db_session
    ):
        app = ApplicationFactory(verified=False)
        await db_session.flush()

        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.patch(
            f"/applications/{app.application_id}/verify",
            json={"agreed_price": "2000.00", "agreed_lesson_count": 10},
            headers=headers,
        )
        assert response.status_code == 200
        body = response.json()
        assert body["verified"] is True
        assert body["admin_id"] == admin_user.person_id
        assert float(body["agreed_price"]) == 2000.0
        assert body["agreed_lesson_count"] == 10


    async def test_verify_application_twice_conflict(
        self, client: AsyncClient, admin_token: str, db_session
    ):
        app = ApplicationFactory(verified=True)
        await db_session.flush()

        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.patch(
            f"/applications/{app.application_id}/verify",
            json={"agreed_price": "100.00", "agreed_lesson_count": 1},
            headers=headers,
        )
        assert response.status_code == 409


    async def test_verify_application_as_non_admin(
        self, client: AsyncClient, user_token: str, db_session
    ):
        app = ApplicationFactory()
        await db_session.flush()

        headers = {"Authorization": f"Bearer {user_token}"}
        response = await client.patch(
            f"/applications/{app.application_id}/verify",
            json={"agreed_price": "100.00", "agreed_lesson_count": 1},
            headers=headers,
        )
        assert response.status_code == 403

    async def test_assign_teacher(
        self, client: AsyncClient, admin_token: str, teacher_user: Person, db_session
    ):
        app = ApplicationFactory(teacher=None)
        await db_session.flush()

        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.patch(
            f"/applications/{app.application_id}/assign-teacher",
            json={"teacher_id": teacher_user.person_id},
            headers=headers,
        )
        assert response.status_code == 200
        assert response.json()["teacher_id"] == teacher_user.person_id


    async def test_assign_teacher_not_found_teacher(
        self, client: AsyncClient, admin_token: str, db_session
    ):
        app = ApplicationFactory()
        await db_session.flush()

        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.patch(
            f"/applications/{app.application_id}/assign-teacher",
            json={"teacher_id": 99999},
            headers=headers,
        )
        assert response.status_code == 404

    async def test_assign_teacher_rejects_user_without_teacher_role(
        self,
        client: AsyncClient,
        admin_token: str,
        regular_user: Person,
        teacher_role,
        db_session,
    ):
        app = ApplicationFactory()
        await db_session.flush()

        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.patch(
            f"/applications/{app.application_id}/assign-teacher",
            json={"teacher_id": regular_user.person_id},
            headers=headers,
        )

        assert response.status_code == 422
        assert response.json()["detail"] == "Пользователь не имеет роли преподавателя"


    async def test_assign_teacher_as_non_admin(
        self, client: AsyncClient, user_token: str, teacher_user: Person, db_session
    ):
        app = ApplicationFactory()
        await db_session.flush()

        headers = {"Authorization": f"Bearer {user_token}"}
        response = await client.patch(
            f"/applications/{app.application_id}/assign-teacher",
            json={"teacher_id": teacher_user.person_id},
            headers=headers,
        )
        assert response.status_code == 403

    async def test_delete_application_as_admin(
        self, client: AsyncClient, admin_token: str, db_session
    ):
        app = ApplicationFactory()
        await db_session.flush()
        app_id = app.application_id

        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.delete(
            f"/applications/{app_id}", headers=headers
        )
        assert response.status_code == 204

        response_check = await client.get(
            f"/applications/{app_id}", headers=headers
        )
        assert response_check.status_code == 404


    async def test_delete_application_as_non_admin(
        self, client: AsyncClient, user_token: str, db_session
    ):
        app = ApplicationFactory()
        await db_session.flush()

        headers = {"Authorization": f"Bearer {user_token}"}
        response = await client.delete(
            f"/applications/{app.application_id}", headers=headers
        )
        assert response.status_code == 403


    async def test_delete_application_not_found(
        self, client: AsyncClient, admin_token: str
    ):
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.delete("/applications/99999", headers=headers)
        assert response.status_code == 404
