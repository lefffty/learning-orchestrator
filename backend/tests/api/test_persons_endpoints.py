from httpx import AsyncClient
from sqlalchemy import select

from app.models.person import Person


class TestPersonsEndpoints:
    async def test_get_persons_as_admin(
        self, client: AsyncClient, admin_token: str, admin_user: Person, regular_user: Person
    ):
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.get("/persons/", headers=headers)
        assert response.status_code == 200, response.json()
        data = response.json()
        assert isinstance(data, list)
        ids = [p["person_id"] for p in data]
        assert admin_user.person_id in ids
        assert regular_user.person_id in ids

    async def test_get_persons_as_non_admin(self, client: AsyncClient, user_token: str):
        headers = {"Authorization": f"Bearer {user_token}"}
        response = await client.get("/persons/", headers=headers)
        assert response.status_code == 403

    async def test_get_person_as_self(
        self, client: AsyncClient, user_token: str, regular_user: Person
    ):
        headers = {"Authorization": f"Bearer {user_token}"}
        response = await client.get(f"/persons/{regular_user.person_id}", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert data["person_id"] == regular_user.person_id

    async def test_get_person_as_admin(
        self, client: AsyncClient, admin_token: str, regular_user: Person
    ):
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.get(f"/persons/{regular_user.person_id}", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert data["person_id"] == regular_user.person_id

    async def test_get_person_as_other(
        self, client: AsyncClient, other_user_token: str, regular_user: Person
    ):
        headers = {"Authorization": f"Bearer {other_user_token}"}
        response = await client.get(f"/persons/{regular_user.person_id}", headers=headers)
        assert response.status_code == 403

    async def test_get_person_not_found_as_admin(self, client: AsyncClient, admin_token: str):
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.get("/persons/99999", headers=headers)
        assert response.status_code == 404, response.json()

    async def test_update_person_as_self(
        self, client: AsyncClient, user_token: str, regular_user: Person, db_session
    ):
        headers = {"Authorization": f"Bearer {user_token}"}
        update_data = {"full_name": "New Name"}
        response = await client.patch(
            f"/persons/{regular_user.person_id}", json=update_data, headers=headers
        )
        assert response.status_code == 200
        data = response.json()
        assert data["full_name"] == "New Name"
        await db_session.refresh(regular_user)
        assert regular_user.full_name == "New Name"

    async def test_update_person_as_admin(
        self, client: AsyncClient, admin_token: str, regular_user: Person, db_session
    ):
        headers = {"Authorization": f"Bearer {admin_token}"}
        update_data = {"full_name": "Admin Updated"}
        response = await client.patch(
            f"/persons/{regular_user.person_id}", json=update_data, headers=headers
        )
        assert response.status_code == 200, response.json()
        data = response.json()
        assert data["full_name"] == "Admin Updated"
        await db_session.refresh(regular_user)
        assert regular_user.full_name == "Admin Updated"

    async def test_update_person_as_other(
        self, client: AsyncClient, other_user_token: str, regular_user: Person
    ):
        headers = {"Authorization": f"Bearer {other_user_token}"}
        update_data = {"full_name": "Hacked"}
        response = await client.patch(
            f"/persons/{regular_user.person_id}", json=update_data, headers=headers
        )
        assert response.status_code == 403

    async def test_update_person_not_found_as_admin(
        self, client: AsyncClient, admin_token: str
    ):
        headers = {"Authorization": f"Bearer {admin_token}"}
        update_data = {"full_name": "No One"}
        response = await client.patch(
            "/persons/99999", json=update_data, headers=headers
        )
        assert response.status_code == 404

    async def test_delete_person_as_admin(
        self, client: AsyncClient, admin_token: str, regular_user: Person, db_session
    ):
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.delete(
            f"/persons/{regular_user.person_id}", headers=headers
        )
        assert response.status_code == 204, response.json()
        result = await db_session.execute(
            select(Person).where(Person.person_id == regular_user.person_id)
        )
        assert result.scalar_one_or_none() is None

    async def test_delete_person_as_non_admin(
        self, client: AsyncClient, user_token: str, regular_user: Person
    ):
        headers = {"Authorization": f"Bearer {user_token}"}
        response = await client.delete(
            f"/persons/{regular_user.person_id}", headers=headers
        )
        assert response.status_code == 403

    async def test_delete_person_not_found_as_admin(
        self, client: AsyncClient, admin_token: str
    ):
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.delete("/persons/99999", headers=headers)
        assert response.status_code == 404, response.json()
