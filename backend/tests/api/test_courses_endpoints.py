from decimal import Decimal

import pytest
from httpx import AsyncClient

from tests.factories.application import ApplicationFactory
from tests.factories.course import CourseFactory


VALID_PAYLOAD = {
    "name": "Python Basics",
    "description": "Intro course",
    "price": "1000.00",
    "lesson_count": 10,
}


class TestCoursesEndpoints:
    async def test_get_courses_as_admin(self, client: AsyncClient, admin_token: str, db_session):
        CourseFactory(name="c1")
        CourseFactory(name="c2")
        await db_session.flush()

        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.get("/courses/", headers=headers)
        assert response.status_code == 200
        assert len(response.json()) == 2


    async def test_get_courses_as_regular_user(
        self, client: AsyncClient, user_token: str, db_session
    ):
        CourseFactory(name="c1")
        await db_session.flush()

        headers = {"Authorization": f"Bearer {user_token}"}
        response = await client.get("/courses/", headers=headers)
        assert response.status_code == 200
        assert len(response.json()) == 1


    async def test_get_courses_unauthorized(self, client: AsyncClient):
        response = await client.get("/courses/")
        assert response.status_code == 401


    async def test_get_courses_pagination(
        self, client: AsyncClient, admin_token: str, db_session
    ):
        for i in range(5):
            CourseFactory(name=f"course_{i}")
        await db_session.flush()

        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.get("/courses/?skip=0&limit=2", headers=headers)
        assert response.status_code == 200
        assert len(response.json()) == 2


    async def test_get_course_as_regular_user(
        self, client: AsyncClient, user_token: str, db_session
    ):
        course = CourseFactory(name="target")
        await db_session.flush()

        headers = {"Authorization": f"Bearer {user_token}"}
        response = await client.get(f"/courses/{course.course_id}", headers=headers)
        assert response.status_code == 200
        assert response.json()["name"] == "target"


    async def test_get_course_not_found(self, client: AsyncClient, admin_token: str):
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.get("/courses/99999", headers=headers)
        assert response.status_code == 404


    async def test_create_course_as_admin(self, client: AsyncClient, admin_token: str):
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.post("/courses/", json=VALID_PAYLOAD, headers=headers)
        assert response.status_code == 201
        body = response.json()
        assert body["name"] == "Python Basics"
        assert Decimal(body["price"]) == Decimal("1000.00")
        assert body["lesson_count"] == 10
        assert "course_id" in body


    async def test_create_course_duplicate_name(
        self, client: AsyncClient, admin_token: str, db_session
    ):
        CourseFactory(name="Python Basics")
        await db_session.flush()

        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.post("/courses/", json=VALID_PAYLOAD, headers=headers)
        assert response.status_code == 409


    async def test_create_course_invalid_price(
        self, client: AsyncClient, admin_token: str
    ):
        headers = {"Authorization": f"Bearer {admin_token}"}
        payload = {**VALID_PAYLOAD, "price": "0"}
        response = await client.post("/courses/", json=payload, headers=headers)
        assert response.status_code == 422


    async def test_create_course_invalid_lesson_count(
        self, client: AsyncClient, admin_token: str
    ):
        headers = {"Authorization": f"Bearer {admin_token}"}
        payload = {**VALID_PAYLOAD, "lesson_count": 0}
        response = await client.post("/courses/", json=payload, headers=headers)
        assert response.status_code == 422


    async def test_create_course_empty_name(
        self, client: AsyncClient, admin_token: str
    ):
        headers = {"Authorization": f"Bearer {admin_token}"}
        payload = {**VALID_PAYLOAD, "name": ""}
        response = await client.post("/courses/", json=payload, headers=headers)
        assert response.status_code == 422


    async def test_create_course_as_non_admin(
        self, client: AsyncClient, user_token: str
    ):
        headers = {"Authorization": f"Bearer {user_token}"}
        response = await client.post("/courses/", json=VALID_PAYLOAD, headers=headers)
        assert response.status_code == 403


    async def test_update_course_as_admin(
        self, client: AsyncClient, admin_token: str, db_session
    ):
        course = CourseFactory(name="Old Name")
        await db_session.flush()

        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.patch(
            f"/courses/{course.course_id}",
            json={"name": "New Name", "price": "2000.00"},
            headers=headers,
        )
        assert response.status_code == 200
        body = response.json()
        assert body["name"] == "New Name"
        assert Decimal(body["price"]) == Decimal("2000.00")


    async def test_update_course_not_found(self, client: AsyncClient, admin_token: str):
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.patch(
            "/courses/99999", json={"name": "x"}, headers=headers
        )
        assert response.status_code == 404


    async def test_update_course_duplicate_name(
        self, client: AsyncClient, admin_token: str, db_session
    ):
        CourseFactory(name="existing")
        course = CourseFactory(name="changing")
        await db_session.flush()

        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.patch(
            f"/courses/{course.course_id}",
            json={"name": "existing"},
            headers=headers,
        )
        assert response.status_code == 409


    async def test_update_course_same_name_ok(
        self, client: AsyncClient, admin_token: str, db_session
    ):
        course = CourseFactory(name="same")
        await db_session.flush()

        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.patch(
            f"/courses/{course.course_id}",
            json={"name": "same", "price": "500.00"},
            headers=headers,
        )
        assert response.status_code == 200
        assert Decimal(response.json()["price"]) == Decimal("500.00")


    async def test_update_course_as_non_admin(
        self, client: AsyncClient, user_token: str, db_session
    ):
        course = CourseFactory(name="temp")
        await db_session.flush()

        headers = {"Authorization": f"Bearer {user_token}"}
        response = await client.patch(
            f"/courses/{course.course_id}",
            json={"name": "new"},
            headers=headers,
        )
        assert response.status_code == 403


    async def test_delete_course_as_admin(
        self, client: AsyncClient, admin_token: str, db_session
    ):
        course = CourseFactory(name="to_delete")
        await db_session.flush()
        course_id = course.course_id

        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.delete(f"/courses/{course_id}", headers=headers)
        assert response.status_code == 204

        response_check = await client.get(f"/courses/{course_id}", headers=headers)
        assert response_check.status_code == 404


    async def test_delete_course_with_applications_conflict(
        self, client: AsyncClient, admin_token: str, db_session
    ):
        course = CourseFactory(name="used")
        await db_session.flush()
        ApplicationFactory(course=course)
        await db_session.flush()

        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.delete(
            f"/courses/{course.course_id}", headers=headers
        )
        assert response.status_code == 409


    async def test_delete_course_not_found(self, client: AsyncClient, admin_token: str):
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.delete("/courses/99999", headers=headers)
        assert response.status_code == 404


    async def test_delete_course_as_non_admin(
        self, client: AsyncClient, user_token: str, db_session
    ):
        course = CourseFactory(name="temp2")
        await db_session.flush()

        headers = {"Authorization": f"Bearer {user_token}"}
        response = await client.delete(
            f"/courses/{course.course_id}", headers=headers
        )
        assert response.status_code == 403
