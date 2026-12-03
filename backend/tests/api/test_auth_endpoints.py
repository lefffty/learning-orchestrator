from fastapi import status

from tests.conftest import TEST_EMAIL
from tests.factories.person_role import PersonRoleFactory
from tests.factories.person import UserRegisterFactory
from tests.factories.role import RoleFactory


class TestAuthenticationEndpoints:
    async def test_login_success(self, client, test_user, user_credentials):
        response = await client.post(
            "/auth/login",
            data=user_credentials,
        )
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["access_token"] is not None
        assert response.json()["token_type"] == "bearer"

    async def test_login_invalid_email(self, client, test_user, user_credentials):
        user_credentials.update({"username": "test_email"})
        response = await client.post(
            "/auth/login",
            data=user_credentials,
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST, response.json()
        assert response.json()["detail"] == "Вы не прошли аутентификацию: неверный логин или пароль"

    async def test_login_invalid_password(self, client, test_user, user_credentials):
        user_credentials.update({"password": "test_email"})
        response = await client.post(
            "/auth/login",
            data=user_credentials,
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST, response.json()
        assert response.json()["detail"] == "Вы не прошли аутентификацию: неверный логин или пароль"

    async def test_login_missing_fields(self, client, test_user, user_credentials):
        response = await client.post(
            "/auth/login",
            data=user_credentials.pop("password"),
        )
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT

    async def test_logout_empty_token(self, client, test_user, user_credentials):
        response = await client.post(
            "/auth/logout",
        )

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    async def test_logout_success(self, client, test_user, user_credentials):
        response = await client.post(
            "/auth/login",
            data=user_credentials,
        )
        token = response.json()["access_token"]

        response = await client.post(
            "/auth/logout",
            headers={"Authorization": f"Bearer {token}"},
        )

        assert response.status_code == status.HTTP_204_NO_CONTENT

    async def test_register_success(self, client):
        user_register = UserRegisterFactory.build()

        response = await client.post(
            "/auth/signup",
            json=user_register.model_dump(),
        )

        assert response.status_code == status.HTTP_201_CREATED

    async def test_register_invalid_email(self, client, test_user):
        user_register = UserRegisterFactory.build(
            email=TEST_EMAIL,
        )

        response = await client.post(
            "/auth/signup",
            json=user_register.model_dump(),
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    async def test_register_missing_fields(self, client, test_user):
        user_register = UserRegisterFactory.build(
            email=TEST_EMAIL,
        )

        response = await client.post(
            "/auth/signup",
            json=user_register.model_dump().pop("email"),
        )

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT

    async def test_me_success(self, client, test_user, user_credentials):
        role = RoleFactory(name="student")
        PersonRoleFactory(person=test_user, role=role)

        response = await client.post(
            "/auth/login",
            data=user_credentials,
        )
        token = response.json()["access_token"]

        response = await client.get(
            "/auth/me",
            headers={"Authorization": f"Bearer {token}"},
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["roles"] == [
            {"role_id": role.role_id, "name": role.name}
        ]

    async def test_me_without_roles_returns_empty_role_list(
        self, client, test_user, user_credentials
    ):
        response = await client.post(
            "/auth/login",
            data=user_credentials,
        )
        token = response.json()["access_token"]

        response = await client.get(
            "/auth/me",
            headers={"Authorization": f"Bearer {token}"},
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["roles"] == []
