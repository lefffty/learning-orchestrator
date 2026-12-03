import pytest
from httpx import AsyncClient

from tests.factories.predicat import PredicatFactory
from tests.factories.type_decision import TypeDecisionFactory
from tests.factories.type_state import TypeStateFactory


class TestPredicatesEndpoints:
    async def test_get_predicates_with_filters(
        self, client: AsyncClient, user_token: str, db_session
    ):
        state1 = TypeStateFactory()
        state2 = TypeStateFactory()
        
        p1 = PredicatFactory(state=state1)
        PredicatFactory(state=state2)
        await db_session.flush()

        headers = {"Authorization": f"Bearer {user_token}"}
        
        response_all = await client.get("/predicates/", headers=headers)
        assert response_all.status_code == 200
        assert len(response_all.json()) == 2

        response_filtered = await client.get(
            f"/predicates/?state_id={state1.state_id}", headers=headers
        )
        assert response_filtered.status_code == 200
        data = response_filtered.json()
        assert len(data) == 1
        assert data[0]["predicate_id"] == p1.predicate_id

    async def test_get_predicates_unauthorized(self, client: AsyncClient):
        response = await client.get("/predicates/")
        assert response.status_code == 401

    async def test_create_predicate_as_admin_success(
        self, client: AsyncClient, admin_token: str, db_session
    ):
        state = TypeStateFactory()
        decision = TypeDecisionFactory()
        await db_session.flush()

        headers = {"Authorization": f"Bearer {admin_token}"}
        payload = {
            "predicate_type": "EQUALS",
            "state_id": state.state_id,
            "decision_id": decision.decision_id,
            "parameter_code": "LESSON_COUNT",
            "comparison_operator": ">=",
            "expected_value": "10"
        }
        
        response = await client.post("/predicates/", json=payload, headers=headers)
        
        assert response.status_code == 201
        body = response.json()
        assert body["parameter_code"] == "LESSON_COUNT"
        assert body["state_id"] == state.state_id

    async def test_create_predicate_missing_state(
        self, client: AsyncClient, admin_token: str, db_session
    ):
        decision = TypeDecisionFactory()
        await db_session.flush()

        headers = {"Authorization": f"Bearer {admin_token}"}
        payload = {
            "predicate_type": "EQUALS",
            "state_id": 99999,  # Несуществующий ID
            "decision_id": decision.decision_id,
            "parameter_code": "LESSON_COUNT",
            "comparison_operator": ">=",
            "expected_value": "10"
        }
        
        response = await client.post("/predicates/", json=payload, headers=headers)
        assert response.status_code == 404
        assert "Типовое состояние не найдено" in response.json()["detail"]

    async def test_create_predicate_as_student_forbidden(
        self, client: AsyncClient, user_token: str, db_session
    ):
        state = TypeStateFactory()
        decision = TypeDecisionFactory()
        await db_session.flush()

        headers = {"Authorization": f"Bearer {user_token}"}
        payload = {
            "predicate_type": "EQUALS",
            "state_id": state.state_id,
            "decision_id": decision.decision_id,
            "parameter_code": "LESSON_COUNT",
            "comparison_operator": ">=",
            "expected_value": "10"
        }
        
        response = await client.post("/predicates/", json=payload, headers=headers)
        assert response.status_code == 403

    async def test_update_predicate_as_admin_success(
        self, client: AsyncClient, admin_token: str, db_session
    ):
        predicat = PredicatFactory(expected_value="5")
        await db_session.flush()

        headers = {"Authorization": f"Bearer {admin_token}"}
        payload = {"expected_value": "20"}
        
        response = await client.patch(
            f"/predicates/{predicat.predicate_id}", json=payload, headers=headers
        )
        
        assert response.status_code == 200
        assert response.json()["expected_value"] == "20"

    async def test_update_predicate_not_found(
        self, client: AsyncClient, admin_token: str
    ):
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.patch(
            "/predicates/99999", json={"expected_value": "20"}, headers=headers
        )
        assert response.status_code == 404

    async def test_delete_predicate_as_admin_success(
        self, client: AsyncClient, admin_token: str, db_session
    ):
        predicat = PredicatFactory()
        await db_session.flush()
        p_id = predicat.predicate_id

        headers = {"Authorization": f"Bearer {admin_token}"}
        response = await client.delete(f"/predicates/{p_id}", headers=headers)
        
        assert response.status_code == 204
        
        response_check = await client.get(f"/predicates/{p_id}", headers=headers)
        assert response_check.status_code == 404

    async def test_delete_predicate_as_non_admin_forbidden(
        self, client: AsyncClient, user_token: str, db_session
    ):
        predicat = PredicatFactory()
        await db_session.flush()

        headers = {"Authorization": f"Bearer {user_token}"}
        response = await client.delete(
            f"/predicates/{predicat.predicate_id}", headers=headers
        )
        assert response.status_code == 403
