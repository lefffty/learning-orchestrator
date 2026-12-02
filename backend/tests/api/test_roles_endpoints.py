import pytest
from httpx import AsyncClient

from tests.factories.person import PersonFactory
from tests.factories.person_role import PersonRoleFactory
from tests.factories.role import RoleFactory


pytestmark = pytest.mark.asyncio


class TestRolesEndpoints:
    async def test_get_roles_as_admin(self, client: AsyncClient, admin_token: str):
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.get("/roles/", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert any(r["name"] == "admin" for r in data)

    async def test_get_roles_as_non_admin(self, client: AsyncClient, user_token: str):
        headers = {"Authorization": f"Bearer {user_token}"}
        response = await client.get("/roles/", headers=headers)
        assert response.status_code == 403

    async def test_get_roles_unauthorized(self, client: AsyncClient):
        response = await client.get("/roles/")
        assert response.status_code == 401

    async def test_get_roles_pagination(
        self, client: AsyncClient, admin_token: str, db_session
    ):
        for i in range(5):
            RoleFactory(name=f"role_{i}")
        await db_session.flush()

        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.get("/roles/?skip=0&limit=2", headers=headers)
        assert response.status_code == 200
        assert len(response.json()) == 2

    async def test_get_role_as_admin(
        self, client: AsyncClient, admin_token: str, db_session
    ):
        role = RoleFactory(name="teacher")
        await db_session.flush()

        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.get(f"/roles/{role.role_id}", headers=headers)
        assert response.status_code == 200
        assert response.json()["name"] == "teacher"

    async def test_get_role_not_found(self, client: AsyncClient, admin_token: str):
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.get("/roles/99999", headers=headers)
        assert response.status_code == 404

    async def test_create_role_as_admin(self, client: AsyncClient, admin_token: str):
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.post(
            "/roles/", json={"name": "manager"}, headers=headers
        )
        assert response.status_code == 201
        body = response.json()
        assert body["name"] == "manager"
        assert "role_id" in body

    async def test_create_role_duplicate(
        self, client: AsyncClient, admin_token: str, admin_role
    ):
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.post(
            "/roles/", json={"name": admin_role.name}, headers=headers
        )
        assert response.status_code == 409

    async def test_create_role_too_long_name(
        self, client: AsyncClient, admin_token: str
    ):
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.post(
            "/roles/", json={"name": "x" * 101}, headers=headers
        )
        assert response.status_code == 422

    async def test_create_role_empty_name(
        self, client: AsyncClient, admin_token: str
    ):
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.post(
            "/roles/", json={"name": ""}, headers=headers
        )
        assert response.status_code == 422

    async def test_create_role_as_non_admin(
        self, client: AsyncClient, user_token: str
    ):
        headers = {"Authorization": f"Bearer {user_token}"}
        response = await client.post(
            "/roles/", json={"name": "manager"}, headers=headers
        )
        assert response.status_code == 403

    async def test_update_role_as_admin(
        self, client: AsyncClient, admin_token: str, db_session
    ):
        role = RoleFactory(name="old_name")
        await db_session.flush()

        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.patch(
            f"/roles/{role.role_id}", json={"name": "new_name"}, headers=headers
        )
        assert response.status_code == 200
        assert response.json()["name"] == "new_name"

    async def test_update_role_not_found(self, client: AsyncClient, admin_token: str):
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.patch(
            "/roles/99999", json={"name": "x"}, headers=headers
        )
        assert response.status_code == 404

    async def test_update_admin_role_name_forbidden(
        self, client: AsyncClient, admin_token: str, admin_role
    ):
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.patch(
            f"/roles/{admin_role.role_id}",
            json={"name": "superadmin"},
            headers=headers,
        )
        assert response.status_code == 409

    async def test_update_role_duplicate_name(
        self, client: AsyncClient, admin_token: str, db_session
    ):
        RoleFactory(name="existing")
        role = RoleFactory(name="changing")
        await db_session.flush()

        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.patch(
            f"/roles/{role.role_id}", json={"name": "existing"}, headers=headers
        )
        assert response.status_code == 409

    async def test_update_role_as_non_admin(
        self, client: AsyncClient, user_token: str, db_session
    ):
        role = RoleFactory(name="temp")
        await db_session.flush()

        headers = {"Authorization": f"Bearer {user_token}"}
        response = await client.patch(
            f"/roles/{role.role_id}", json={"name": "new"}, headers=headers
        )
        assert response.status_code == 403

    async def test_delete_role_as_admin(
        self, client: AsyncClient, admin_token: str, db_session
    ):
        role = RoleFactory(name="temp_role")
        await db_session.flush()
        role_id = role.role_id

        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.delete(f"/roles/{role_id}", headers=headers)
        assert response.status_code == 204

        # Проверка, что роль удалена
        response_check = await client.get(f"/roles/{role_id}", headers=headers)
        assert response_check.status_code == 404

    async def test_delete_role_with_persons_conflict(
        self, client: AsyncClient, admin_token: str, db_session
    ):
        role = RoleFactory(name="teacher_temp")
        person = PersonFactory()
        await db_session.flush()
        PersonRoleFactory(person=person, role=role)
        await db_session.flush()

        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.delete(
            f"/roles/{role.role_id}", headers=headers
        )
        assert response.status_code == 409

    async def test_delete_admin_role_forbidden(
        self, client: AsyncClient, admin_token: str, admin_role
    ):
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.delete(
            f"/roles/{admin_role.role_id}", headers=headers
        )
        assert response.status_code == 409

    async def test_delete_role_not_found(self, client: AsyncClient, admin_token: str):
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.delete("/roles/99999", headers=headers)
        assert response.status_code == 404

    async def test_delete_role_as_non_admin(
        self, client: AsyncClient, user_token: str, db_session
    ):
        role = RoleFactory(name="temp2")
        await db_session.flush()

        headers = {"Authorization": f"Bearer {user_token}"}
        response = await client.delete(
            f"/roles/{role.role_id}", headers=headers
        )
        assert response.status_code == 403
