import pytest
from httpx import AsyncClient

from tests.factories.process import ProcessFactory
from tests.factories.role import RoleFactory
from tests.factories.type_decision import TypeDecisionFactory
from tests.factories.type_process import TypeProcessFactory
from tests.factories.type_state import TypeStateFactory


pytestmark = pytest.mark.asyncio


class TestTemplateEditorEndpoints:
    async def test_admin_can_create_template_catalog_entries(
        self, client: AsyncClient, admin_token: str
    ):
        headers = {"Authorization": f"Bearer {admin_token}"}
        state_response = await client.post(
            "/type-states/",
            json={"name": "Ожидает оплаты", "short_name": "PAYMENT"},
            headers=headers,
        )
        decision_response = await client.post(
            "/type-decisions/",
            json={"name": "Подтвердить оплату", "short_name": "CONFIRM"},
            headers=headers,
        )

        assert state_response.status_code == 201, state_response.json()
        assert state_response.json()["short_name"] == "PAYMENT"
        assert decision_response.status_code == 201, decision_response.json()
        assert decision_response.json()["short_name"] == "CONFIRM"

        states_response = await client.get("/type-states/", headers=headers)
        decisions_response = await client.get("/type-decisions/", headers=headers)
        assert state_response.json() in states_response.json()
        assert decision_response.json() in decisions_response.json()

    async def test_non_admin_cannot_create_catalog_entries(
        self, client: AsyncClient, user_token: str
    ):
        headers = {"Authorization": f"Bearer {user_token}"}
        response = await client.post(
            "/type-states/",
            json={"name": "Forbidden", "short_name": "NO"},
            headers=headers,
        )

        assert response.status_code == 403

    async def test_definition_round_trip_and_template_publish(
        self,
        client: AsyncClient,
        admin_token: str,
        db_session,
    ):
        template = TypeProcessFactory(
            name="Обучение", short_name="LEARN", is_published=False
        )
        start = TypeStateFactory(name="Новая", short_name="NEW")
        finish = TypeStateFactory(name="Завершена", short_name="DONE")
        decision = TypeDecisionFactory(name="Продолжить", short_name="CONTINUE")
        role = RoleFactory(name="teacher")
        await db_session.flush()

        headers = {"Authorization": f"Bearer {admin_token}"}
        definition = {
            "process_states": [
                {
                    "state_id": start.state_id,
                    "beginning_flag": True,
                    "ending_flag": False,
                    "role_ids": [role.role_id],
                    "decision_ids": [decision.decision_id],
                    "transitions": [
                        {
                            "decision_id": decision.decision_id,
                            "target_state_id": finish.state_id,
                            "disjunctions": [
                                [
                                    {
                                        "parameter_code": "PAYMENT_AMOUNT",
                                        "comparison_operator": ">=",
                                        "expected_value": "100",
                                    },
                                    {
                                        "parameter_code": "PAYMENT_CONFIRMED",
                                        "comparison_operator": "==",
                                        "expected_value": "true",
                                    },
                                ],
                                [
                                    {
                                        "parameter_code": "ADMIN_OVERRIDE",
                                        "comparison_operator": "==",
                                        "expected_value": "true",
                                    }
                                ],
                            ],
                        }
                    ],
                },
                {
                    "state_id": finish.state_id,
                    "beginning_flag": False,
                    "ending_flag": True,
                    "role_ids": [],
                    "decision_ids": [],
                    "transitions": [],
                },
            ]
        }

        save_response = await client.put(
            f"/templates/{template.type_process_id}/definition",
            json=definition,
            headers=headers,
        )
        assert save_response.status_code == 200, save_response.json()
        saved = save_response.json()["process_states"]
        start_state = next(state for state in saved if state["state_id"] == start.state_id)
        assert start_state["role_ids"] == [role.role_id]
        assert start_state["decision_ids"] == [decision.decision_id]
        assert len(start_state["transitions"]) == 1
        assert len(start_state["transitions"][0]["disjunctions"]) == 2
        assert len(start_state["transitions"][0]["disjunctions"][0]) == 2

        replace_response = await client.put(
            f"/templates/{template.type_process_id}/definition",
            json=definition,
            headers=headers,
        )
        assert replace_response.status_code == 200, replace_response.json()
        assert len(replace_response.json()["process_states"]) == 2

        get_response = await client.get(
            f"/templates/{template.type_process_id}/definition",
            headers=headers,
        )
        assert get_response.status_code == 200
        assert get_response.json() == replace_response.json()

        publish_response = await client.patch(
            f"/templates/{template.type_process_id}",
            json={"is_published": True},
            headers=headers,
        )
        assert publish_response.status_code == 200, publish_response.json()
        assert publish_response.json()["is_published"] is True

    async def test_definition_rejects_transition_to_state_outside_template(
        self, client: AsyncClient, admin_token: str, db_session
    ):
        template = TypeProcessFactory(is_published=False)
        source = TypeStateFactory()
        target = TypeStateFactory()
        decision = TypeDecisionFactory()
        role = RoleFactory()
        await db_session.flush()

        response = await client.put(
            f"/templates/{template.type_process_id}/definition",
            json={
                "process_states": [
                    {
                        "state_id": source.state_id,
                        "role_ids": [role.role_id],
                        "decision_ids": [decision.decision_id],
                        "transitions": [
                            {
                                "decision_id": decision.decision_id,
                                "target_state_id": target.state_id,
                                "disjunctions": [[{
                                    "parameter_code": "READY",
                                    "comparison_operator": "==",
                                    "expected_value": "true",
                                }]],
                            }
                        ],
                    }
                ]
            },
            headers={"Authorization": f"Bearer {admin_token}"},
        )

        assert response.status_code == 422

    async def test_definition_cannot_be_changed_after_process_starts(
        self, client: AsyncClient, admin_token: str, db_session
    ):
        template = TypeProcessFactory(is_published=False)
        ProcessFactory(type_process=template)
        await db_session.flush()

        response = await client.put(
            f"/templates/{template.type_process_id}/definition",
            json={"process_states": []},
            headers={"Authorization": f"Bearer {admin_token}"},
        )

        assert response.status_code == 409

    async def test_template_cannot_be_published_without_valid_states(
        self, client: AsyncClient, admin_token: str, db_session
    ):
        template = TypeProcessFactory(is_published=False)
        await db_session.flush()

        response = await client.patch(
            f"/templates/{template.type_process_id}",
            json={"is_published": True},
            headers={"Authorization": f"Bearer {admin_token}"},
        )

        assert response.status_code == 409
