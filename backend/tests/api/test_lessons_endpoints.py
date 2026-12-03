from httpx import AsyncClient

from app.models.person import Person
from tests.factories.application import ApplicationFactory
from tests.factories.lesson import LessonFactory


class TestLessonsEndpoints:
    async def test_get_lessons_as_student_sees_only_own(
        self, client: AsyncClient, user_token: str, regular_user: Person, db_session
    ):
        app_own = ApplicationFactory(student=regular_user, verified=True)
        own_lesson = LessonFactory(application=app_own)
        
        app_other = ApplicationFactory(verified=True)
        LessonFactory(application=app_other)
        
        await db_session.flush()

        headers = {"Authorization": f"Bearer {user_token}"}
        response = await client.get("/lessons/", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["lesson_id"] == own_lesson.lesson_id

    async def test_get_lessons_as_teacher_sees_assigned(
        self, client: AsyncClient, teacher_token: str, teacher_user: Person, db_session
    ):
        app_own = ApplicationFactory(teacher=teacher_user, verified=True)
        own_lesson = LessonFactory(application=app_own)
        
        app_other = ApplicationFactory(verified=True)
        LessonFactory(application=app_other)
        
        await db_session.flush()

        headers = {"Authorization": f"Bearer {teacher_token}"}
        response = await client.get("/lessons/", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["lesson_id"] == own_lesson.lesson_id

    async def test_get_lessons_as_admin_sees_all(
        self, client: AsyncClient, admin_token: str, db_session
    ):
        LessonFactory()
        LessonFactory()
        await db_session.flush()

        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.get("/lessons/", headers=headers)
        
        assert response.status_code == 200
        assert len(response.json()) == 2

    async def test_get_lessons_unauthorized(self, client: AsyncClient):
        response = await client.get("/lessons/")
        assert response.status_code == 401

    async def test_create_lesson_as_assigned_teacher_success(
        self, client: AsyncClient, teacher_token: str, teacher_user: Person, db_session
    ):
        app = ApplicationFactory(teacher=teacher_user, verified=True)
        await db_session.flush()

        headers = {"Authorization": f"Bearer {teacher_token}"}
        payload = {
            "application_id": app.application_id,
            "scheduled_at": "2024-12-01T10:00:00Z",
            "lesson_type": "individual",
            "lesson_number": 1,
            "topic": "Introduction"
        }
        
        response = await client.post("/lessons/", json=payload, headers=headers)
        
        assert response.status_code == 201
        body = response.json()
        assert body["application_id"] == app.application_id
        assert body["status"] == "scheduled"
        assert body["topic"] == "Introduction"

    async def test_create_lesson_as_admin_success(
        self, client: AsyncClient, admin_token: str, db_session
    ):
        app = ApplicationFactory(verified=True)
        await db_session.flush()

        headers = {"Authorization": f"Bearer {admin_token}"}
        payload = {
            "application_id": app.application_id,
            "scheduled_at": "2024-12-01T10:00:00Z",
            "lesson_type": "group",
            "lesson_number": 1,
        }
        
        response = await client.post("/lessons/", json=payload, headers=headers)
        assert response.status_code == 201

    async def test_create_lesson_application_not_found(
        self, client: AsyncClient, admin_token: str
    ):
        headers = {"Authorization": f"Bearer {admin_token}"}
        payload = {
            "application_id": 99999,
            "scheduled_at": "2024-12-01T10:00:00Z",
            "lesson_type": "individual",
            "lesson_number": 1,
        }
        
        response = await client.post("/lessons/", json=payload, headers=headers)
        assert response.status_code == 404
        assert response.json()["detail"] == "Заявка не найдена"

    async def test_create_lesson_unverified_application(
        self, client: AsyncClient, admin_token: str, db_session
    ):
        app = ApplicationFactory(verified=False)
        await db_session.flush()

        headers = {"Authorization": f"Bearer {admin_token}"}
        payload = {
            "application_id": app.application_id,
            "scheduled_at": "2024-12-01T10:00:00Z",
            "lesson_type": "individual",
            "lesson_number": 1,
        }
        
        response = await client.post("/lessons/", json=payload, headers=headers)
        assert response.status_code == 400
        assert "неподтвержденную заявку" in response.json()["detail"]

    async def test_create_lesson_as_wrong_teacher(
        self, client: AsyncClient, teacher_token: str, db_session
    ):
        app = ApplicationFactory(verified=True)
        await db_session.flush()

        headers = {"Authorization": f"Bearer {teacher_token}"}
        payload = {
            "application_id": app.application_id,
            "scheduled_at": "2024-12-01T10:00:00Z",
            "lesson_type": "individual",
            "lesson_number": 1,
        }
        
        response = await client.post("/lessons/", json=payload, headers=headers)
        assert response.status_code == 403
        assert "не являетесь преподавателем" in response.json()["detail"]

    async def test_create_lesson_as_student_forbidden(
        self, client: AsyncClient, user_token: str, regular_user: Person, db_session
    ):
        app = ApplicationFactory(student=regular_user, verified=True)
        await db_session.flush()

        headers = {"Authorization": f"Bearer {user_token}"}
        payload = {
            "application_id": app.application_id,
            "scheduled_at": "2024-12-01T10:00:00Z",
            "lesson_type": "individual",
            "lesson_number": 1,
        }
        
        response = await client.post("/lessons/", json=payload, headers=headers)
        assert response.status_code == 403

    async def test_complete_lesson_as_assigned_teacher_success(
        self, client: AsyncClient, teacher_token: str, teacher_user: Person, db_session
    ):
        app = ApplicationFactory(teacher=teacher_user, verified=True)
        lesson = LessonFactory(application=app, status="scheduled")
        await db_session.flush()

        headers = {"Authorization": f"Bearer {teacher_token}"}
        payload = {
            "result": "Excellent progress",
            "level_assessment": "B1",
            "recommendations": "Practice more speaking"
        }
        
        response = await client.patch(
            f"/lessons/{lesson.lesson_id}/complete", json=payload, headers=headers
        )
        
        assert response.status_code == 200
        body = response.json()
        assert body["status"] == "completed"
        assert body["result"] == "Excellent progress"
        assert body["completed_at"] is not None

    async def test_complete_lesson_as_admin_success(
        self, client: AsyncClient, admin_token: str, db_session
    ):
        lesson = LessonFactory(status="scheduled")
        await db_session.flush()

        headers = {"Authorization": f"Bearer {admin_token}"}
        payload = {"result": "Admin override completion"}
        
        response = await client.patch(
            f"/lessons/{lesson.lesson_id}/complete", json=payload, headers=headers
        )
        assert response.status_code == 200

    async def test_complete_lesson_already_completed_conflict(
        self, client: AsyncClient, admin_token: str, db_session
    ):
        lesson = LessonFactory(status="completed")
        await db_session.flush()

        headers = {"Authorization": f"Bearer {admin_token}"}
        payload = {"result": "Trying to complete again"}
        
        response = await client.patch(
            f"/lessons/{lesson.lesson_id}/complete", json=payload, headers=headers
        )
        assert response.status_code == 409
        assert "уже завершено" in response.json()["detail"]

    async def test_complete_lesson_as_wrong_teacher(
        self, client: AsyncClient, teacher_token: str, db_session
    ):
        lesson = LessonFactory(status="scheduled")
        await db_session.flush()

        headers = {"Authorization": f"Bearer {teacher_token}"}
        payload = {"result": "Trying to complete someone else's lesson"}
        
        response = await client.patch(
            f"/lessons/{lesson.lesson_id}/complete", json=payload, headers=headers
        )
        assert response.status_code == 403
        assert "Только назначенный преподаватель" in response.json()["detail"]

    async def test_complete_lesson_not_found(
        self, client: AsyncClient, admin_token: str
    ):
        headers = {"Authorization": f"Bearer {admin_token}"}
        payload = {"result": "No such lesson"}
        
        response = await client.patch(
            "/lessons/99999/complete", json=payload, headers=headers
        )
        assert response.status_code == 404
        assert "Занятие не найдено" in response.json()["detail"]
