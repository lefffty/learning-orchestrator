from httpx import AsyncClient

from app.models.person import Person
from tests.factories.application import ApplicationFactory
from tests.factories.payment import PaymentFactory


class TestPaymentsEndpoints:
    async def test_get_payments_as_student_sees_only_own(
        self, client: AsyncClient, user_token: str, regular_user: Person, db_session
    ):
        app_own = ApplicationFactory(student=regular_user, verified=True)
        own_payment = PaymentFactory(application=app_own)
        
        app_other = ApplicationFactory(verified=True)
        PaymentFactory(application=app_other)
        
        await db_session.flush()

        headers = {"Authorization": f"Bearer {user_token}"}
        response = await client.get("/payments/", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["payment_id"] == own_payment.payment_id

    async def test_get_payments_as_admin_sees_all(
        self, client: AsyncClient, admin_token: str, db_session
    ):
        PaymentFactory()
        PaymentFactory()
        await db_session.flush()

        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.get("/payments/", headers=headers)
        
        assert response.status_code == 200
        assert len(response.json()) == 2

    async def test_get_payments_unauthorized(self, client: AsyncClient):
        response = await client.get("/payments/")
        assert response.status_code == 401

    async def test_create_payment_as_student_success(
        self, client: AsyncClient, user_token: str, regular_user: Person, db_session
    ):
        app = ApplicationFactory(student=regular_user, verified=True)
        await db_session.flush()

        headers = {"Authorization": f"Bearer {user_token}"}
        payload = {
            "application_id": app.application_id,
            "amount": "1500.00"
        }
        
        response = await client.post("/payments/", json=payload, headers=headers)
        
        assert response.status_code == 201
        body = response.json()
        assert body["application_id"] == app.application_id
        assert float(body["amount"]) == 1500.0
        assert body["status"] == "pending"

    async def test_create_payment_for_other_student_forbidden(
        self, client: AsyncClient, user_token: str, db_session
    ):
        app_other = ApplicationFactory(verified=True)
        await db_session.flush()

        headers = {"Authorization": f"Bearer {user_token}"}
        payload = {
            "application_id": app_other.application_id,
            "amount": "1500.00"
        }
        
        response = await client.post("/payments/", json=payload, headers=headers)
        
        assert response.status_code == 403
        assert "только свою заявку" in response.json()["detail"]

    async def test_create_payment_unverified_application(
        self, client: AsyncClient, user_token: str, regular_user: Person, db_session
    ):
        app = ApplicationFactory(student=regular_user, verified=False)
        await db_session.flush()

        headers = {"Authorization": f"Bearer {user_token}"}
        payload = {
            "application_id": app.application_id,
            "amount": "1500.00"
        }
        
        response = await client.post("/payments/", json=payload, headers=headers)
        
        assert response.status_code == 400
        assert "неподтвержденную заявку" in response.json()["detail"]

    async def test_create_payment_application_not_found(
        self, client: AsyncClient, user_token: str
    ):
        headers = {"Authorization": f"Bearer {user_token}"}
        payload = {
            "application_id": 99999,
            "amount": "1500.00"
        }
        
        response = await client.post("/payments/", json=payload, headers=headers)
        assert response.status_code == 404

    async def test_confirm_payment_as_admin_success(
        self, client: AsyncClient, admin_token: str, db_session
    ):
        payment = PaymentFactory(status="pending")
        await db_session.flush()

        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.patch(
            f"/payments/{payment.payment_id}/confirm", headers=headers
        )
        
        assert response.status_code == 200
        assert response.json()["status"] == "confirmed"

    async def test_confirm_payment_already_confirmed(
        self, client: AsyncClient, admin_token: str, db_session
    ):
        payment = PaymentFactory(status="confirmed")
        await db_session.flush()

        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.patch(
            f"/payments/{payment.payment_id}/confirm", headers=headers
        )
        
        assert response.status_code == 409
        assert "уже подтвержден" in response.json()["detail"]

    async def test_confirm_payment_as_student_forbidden(
        self, client: AsyncClient, user_token: str, db_session
    ):
        payment = PaymentFactory(status="pending")
        await db_session.flush()

        headers = {"Authorization": f"Bearer {user_token}"}
        response = await client.patch(
            f"/payments/{payment.payment_id}/confirm", headers=headers
        )
        
        assert response.status_code == 403

    async def test_confirm_payment_not_found(
        self, client: AsyncClient, admin_token: str
    ):
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.patch(
            "/payments/99999/confirm", headers=headers
        )
        
        assert response.status_code == 404
        assert "Платеж не найден" in response.json()["detail"]
