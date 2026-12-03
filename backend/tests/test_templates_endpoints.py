import pytest
from httpx import AsyncClient

from tests.factories.type_process import TypeProcessFactory


class TestTemplatesEndpoints:
    async def test_get_templates_as_student_sees_only_published(
        self, client: AsyncClient, user_token: str, db_session
    ):
        published = TypeProcessFactory(is_published=True)
        TypeProcessFactory(is_published=False)  # Черновик
        await db_session.flush()

        headers = {"Authorization": f"Bearer {user_token}"}
        response = await client.get("/templates/", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["type_process_id"] == published.type_process_id

    async def test_get_templates_as_admin_sees_all(
        self, client: AsyncClient, admin_token: str, db_session
    ):
        TypeProcessFactory(is_published=True)
        TypeProcessFactory(is_published=False)
        await db_session.flush()

        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.get("/templates/", headers=headers)
        
        assert response.status_code == 200
        assert len(response.json()) == 2

    async def test_get_templates_unauthorized(self, client: AsyncClient):
        response = await client.get("/templates/")
        assert response.status_code == 401

    async def test_get_draft_template_as_student_forbidden(
        self, client: AsyncClient, user_token: str, db_session
    ):
        draft = TypeProcessFactory(is_published=False)
        await db_session.flush()

        headers = {"Authorization": f"Bearer {user_token}"}
        response = await client.get(f"/templates/{draft.type_process_id}", headers=headers)
        
        assert response.status_code == 404

    async def test_get_draft_template_as_admin_success(
        self, client: AsyncClient, admin_token: str, db_session
    ):
        draft = TypeProcessFactory(is_published=False)
        await db_session.flush()

        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.get(f"/templates/{draft.type_process_id}", headers=headers)
        
        assert response.status_code == 200
        assert response.json()["type_process_id"] == draft.type_process_id

    async def test_create_template_as_admin_success(
        self, client: AsyncClient, admin_token: str
    ):
        headers = {"Authorization": f"Bearer {admin_token}"}
        payload = {
            "name": "Процесс обучения",
            "short_name": "EDU_PROC",
            "version": 1,
            "is_published": True
        }
        
        response = await client.post("/templates/", json=payload, headers=headers)
        
        assert response.status_code == 201
        body = response.json()
        assert body["name"] == "Процесс обучения"
        assert body["short_name"] == "EDU_PROC"
        assert body["is_published"] is True

    async def test_create_template_as_student_forbidden(
        self, client: AsyncClient, user_token: str
    ):
        headers = {"Authorization": f"Bearer {user_token}"}
        payload = {
            "name": "Хакерский процесс",
            "short_name": "HACK",
            "version": 1,
        }
        
        response = await client.post("/templates/", json=payload, headers=headers)
        assert response.status_code == 403

    async def test_create_template_validation_error(
        self, client: AsyncClient, admin_token: str
    ):
        headers = {"Authorization": f"Bearer {admin_token}"}
        payload = {
            "name": "A" * 200,
            "short_name": "TEST",
            "version": 1,
        }
        
        response = await client.post("/templates/", json=payload, headers=headers)
        assert response.status_code == 422  # Unprocessable Entity (Pydantic)

    async def test_update_template_as_admin_success(
        self, client: AsyncClient, admin_token: str, db_session
    ):
        template = TypeProcessFactory(is_published=False)
        await db_session.flush()

        headers = {"Authorization": f"Bearer {admin_token}"}
        payload = {"is_published": True, "version": 2}
        
        response = await client.patch(
            f"/templates/{template.type_process_id}", json=payload, headers=headers
        )
        
        assert response.status_code == 200
        body = response.json()
        assert body["is_published"] is True
        assert body["version"] == 2

    async def test_update_template_not_found(
        self, client: AsyncClient, admin_token: str
    ):
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.patch(
            "/templates/99999", json={"is_published": True}, headers=headers
        )
        assert response.status_code == 404

    async def test_delete_template_as_admin_success(
        self, client: AsyncClient, admin_token: str, db_session
    ):
        template = TypeProcessFactory()
        await db_session.flush()
        t_id = template.type_process_id

        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.delete(f"/templates/{t_id}", headers=headers)
        
        assert response.status_code == 204
        
        response_check = await client.get(f"/templates/{t_id}", headers=headers)
        assert response_check.status_code == 404

    async def test_delete_template_as_non_admin_forbidden(
        self, client: AsyncClient, user_token: str, db_session
    ):
        template = TypeProcessFactory()
        await db_session.flush()

        headers = {"Authorization": f"Bearer {user_token}"}
        response = await client.delete(
            f"/templates/{template.type_process_id}", headers=headers
        )
        assert response.status_code == 403
