from httpx import AsyncClient

from app.models.person import Person
from tests.factories.application import ApplicationFactory
from tests.factories.decision_process_state import DecisionProcessStateFactory
from tests.factories.formula import FormulaFactory
from tests.factories.funct import FunctFactory
from tests.factories.predicat import PredicatFactory
from tests.factories.process import ProcessFactory
from tests.factories.process_state import ProcessStateFactory
from tests.factories.role_process_state import RoleProcessStateFactory
from tests.factories.type_decision import TypeDecisionFactory
from tests.factories.type_process import TypeProcessFactory
from tests.factories.type_state import TypeStateFactory


class TestProcessInstancesEndpoints:
    async def test_create_process_instance(
        self,
        client: AsyncClient,
        user_token: str,
        regular_user: Person,
        db_session,
    ):
        application = ApplicationFactory(student=regular_user)
        template = TypeProcessFactory(is_published=True)
        start_state = ProcessStateFactory(
            type_process=template, beginning_flag=True
        )
        await db_session.flush()

        response = await client.post(
            "/process-instances/",
            json={
                "application_id": application.application_id,
                "type_process_id": template.type_process_id,
            },
            headers={"Authorization": f"Bearer {user_token}"},
        )

        assert response.status_code == 201
        body = response.json()
        assert body["application_id"] == application.application_id
        assert body["type_process_id"] == template.type_process_id
        assert body["current_state"]["process_state_id"] == (
            start_state.process_state_id
        )

    async def test_create_process_instance_for_other_users_application_forbidden(
        self, client: AsyncClient, user_token: str, db_session
    ):
        application = ApplicationFactory()
        template = TypeProcessFactory(is_published=True)
        ProcessStateFactory(type_process=template, beginning_flag=True)
        await db_session.flush()

        response = await client.post(
            "/process-instances/",
            json={
                "application_id": application.application_id,
                "type_process_id": template.type_process_id,
            },
            headers={"Authorization": f"Bearer {user_token}"},
        )

        assert response.status_code == 403

    async def test_get_process_and_trajectory(
        self,
        client: AsyncClient,
        user_token: str,
        regular_user: Person,
        db_session,
    ):
        application = ApplicationFactory(student=regular_user)
        template = TypeProcessFactory(is_published=True)
        start_state = ProcessStateFactory(
            type_process=template, beginning_flag=True
        )
        process = ProcessFactory(
            type_process=template, application=application
        )
        await db_session.flush()
        headers = {"Authorization": f"Bearer {user_token}"}

        response = await client.get(
            f"/process-instances/{process.process_id}", headers=headers
        )
        assert response.status_code == 200
        assert response.json()["current_state"]["process_state_id"] == (
            start_state.process_state_id
        )

        trajectory_response = await client.get(
            f"/process-instances/{process.process_id}/trajectory",
            headers=headers,
        )
        assert trajectory_response.status_code == 200
        assert trajectory_response.json() == []

    async def test_list_process_instances_is_scoped_and_includes_current_state(
        self,
        client: AsyncClient,
        user_token: str,
        regular_user: Person,
        other_user: Person,
        db_session,
    ):
        visible_application = ApplicationFactory(student=regular_user)
        visible_template = TypeProcessFactory(is_published=True)
        visible_state = ProcessStateFactory(
            type_process=visible_template,
            beginning_flag=True,
        )
        visible_process = ProcessFactory(
            type_process=visible_template,
            application=visible_application,
        )

        hidden_application = ApplicationFactory(student=other_user)
        hidden_template = TypeProcessFactory(is_published=True)
        ProcessStateFactory(type_process=hidden_template, beginning_flag=True)
        ProcessFactory(
            type_process=hidden_template,
            application=hidden_application,
        )
        await db_session.flush()

        response = await client.get(
            "/process-instances/",
            headers={"Authorization": f"Bearer {user_token}"},
        )

        assert response.status_code == 200
        assert [item["process_id"] for item in response.json()] == [
            visible_process.process_id
        ]
        assert response.json()[0]["current_state"]["process_state_id"] == (
            visible_state.process_state_id
        )
        assert response.json()[0]["type_process_name"]

    async def test_get_process_for_other_user_forbidden(
        self, client: AsyncClient, other_user_token: str, db_session
    ):
        process = ProcessFactory()
        await db_session.flush()

        response = await client.get(
            f"/process-instances/{process.process_id}",
            headers={"Authorization": f"Bearer {other_user_token}"},
        )

        assert response.status_code == 403

    async def test_get_process_not_found(self, client: AsyncClient, user_token: str):
        response = await client.get(
            "/process-instances/99999",
            headers={"Authorization": f"Bearer {user_token}"},
        )
        assert response.status_code == 404

    async def test_process_endpoints_require_authentication(
        self, client: AsyncClient
    ):
        response = await client.get("/process-instances/99999")
        assert response.status_code == 401


class TestWorkflowActionsEndpoints:
    async def test_execute_action_moves_process_and_records_trajectory(
        self,
        client: AsyncClient,
        teacher_token: str,
        teacher_user: Person,
        teacher_role,
        db_session,
    ):
        application = ApplicationFactory(teacher=teacher_user)
        template = TypeProcessFactory(is_published=True)
        start_type_state = TypeStateFactory()
        end_type_state = TypeStateFactory()
        function = FunctFactory()
        start_state = ProcessStateFactory(
            type_process=template,
            state=start_type_state,
            func=function,
            beginning_flag=True,
            ending_flag=False,
        )
        end_state = ProcessStateFactory(
            type_process=template,
            state=end_type_state,
            beginning_flag=False,
            ending_flag=True,
        )
        decision = TypeDecisionFactory()
        RoleProcessStateFactory(process_state=start_state, role=teacher_role)
        DecisionProcessStateFactory(
            process_state=start_state, decision=decision
        )
        predicate = PredicatFactory(
            state=end_type_state,
            decision=decision,
            parameter_code="LESSON_COUNT",
            comparison_operator=">=",
            expected_value="8",
        )
        FormulaFactory(
            func=function,
            num_dis=1,
            num_con=1,
            predicate=predicate,
        )
        process = ProcessFactory(
            type_process=template, application=application
        )
        await db_session.flush()

        response = await client.post(
            f"/workflow-actions/{process.process_id}/execute",
            json={
                "decision_id": decision.decision_id,
                "parameters": {"LESSON_COUNT": 10},
            },
            headers={"Authorization": f"Bearer {teacher_token}"},
        )

        assert response.status_code == 200
        body = response.json()
        assert body["previous_process_state_id"] == (
            start_state.process_state_id
        )
        assert body["current_state"]["process_state_id"] == (
            end_state.process_state_id
        )
        assert body["trajectory"]["position_number"] == 1
        assert body["trajectory"]["decision_id"] == decision.decision_id
        assert body["trajectory"]["person_id"] == teacher_user.person_id
        assert body["trajectory"]["decision_name"] == decision.name
        assert body["trajectory"]["person_name"] == teacher_user.full_name

        trajectory_response = await client.get(
            f"/process-instances/{process.process_id}/trajectory",
            headers={"Authorization": f"Bearer {teacher_token}"},
        )
        assert trajectory_response.status_code == 200
        assert len(trajectory_response.json()) == 1

        process_response = await client.get(
            f"/process-instances/{process.process_id}",
            headers={"Authorization": f"Bearer {teacher_token}"},
        )
        assert process_response.status_code == 200
        assert process_response.json()["current_state"]["process_state_id"] == (
            end_state.process_state_id
        )

    async def test_available_actions_include_only_allowed_decisions_and_parameters(
        self,
        client: AsyncClient,
        teacher_token: str,
        teacher_user: Person,
        teacher_role,
        other_user_token: str,
        db_session,
    ):
        application = ApplicationFactory(teacher=teacher_user)
        template = TypeProcessFactory(is_published=True)
        start_type_state = TypeStateFactory()
        end_type_state = TypeStateFactory()
        function = FunctFactory()
        start_state = ProcessStateFactory(
            type_process=template,
            state=start_type_state,
            func=function,
            beginning_flag=True,
            ending_flag=False,
        )
        decision = TypeDecisionFactory(name="Продолжить")
        RoleProcessStateFactory(process_state=start_state, role=teacher_role)
        DecisionProcessStateFactory(
            process_state=start_state,
            decision=decision,
        )
        first_predicate = PredicatFactory(
            state=end_type_state,
            decision=decision,
            parameter_code="LESSON_COUNT",
            comparison_operator=">=",
            expected_value="5",
        )
        second_predicate = PredicatFactory(
            state=end_type_state,
            decision=decision,
            parameter_code="PAYMENT_CONFIRMED",
            comparison_operator="==",
            expected_value="true",
        )
        FormulaFactory(
            func=function,
            num_dis=1,
            num_con=1,
            predicate=first_predicate,
        )
        FormulaFactory(
            func=function,
            num_dis=1,
            num_con=2,
            predicate=second_predicate,
        )
        process = ProcessFactory(
            type_process=template,
            application=application,
        )
        await db_session.flush()

        response = await client.get(
            f"/process-instances/{process.process_id}/available-actions",
            headers={"Authorization": f"Bearer {teacher_token}"},
        )
        forbidden_response = await client.get(
            f"/process-instances/{process.process_id}/available-actions",
            headers={"Authorization": f"Bearer {other_user_token}"},
        )

        assert response.status_code == 200
        assert response.json() == [
            {
                "decision_id": decision.decision_id,
                "decision_name": decision.name,
                "required_parameters": ["LESSON_COUNT", "PAYMENT_CONFIRMED"],
                "parameter_options": {
                    "LESSON_COUNT": ["5"],
                    "PAYMENT_CONFIRMED": ["true"],
                },
            }
        ]
        assert forbidden_response.status_code == 403

    async def test_execute_action_rejects_failed_predicate(
        self,
        client: AsyncClient,
        teacher_token: str,
        teacher_user: Person,
        teacher_role,
        db_session,
    ):
        application = ApplicationFactory(teacher=teacher_user)
        template = TypeProcessFactory(is_published=True)
        start_type_state = TypeStateFactory()
        end_type_state = TypeStateFactory()
        function = FunctFactory()
        start_state = ProcessStateFactory(
            type_process=template,
            state=start_type_state,
            func=function,
            beginning_flag=True,
            ending_flag=False,
        )
        ProcessStateFactory(
            type_process=template,
            state=end_type_state,
            beginning_flag=False,
            ending_flag=True,
        )
        decision = TypeDecisionFactory()
        RoleProcessStateFactory(process_state=start_state, role=teacher_role)
        DecisionProcessStateFactory(
            process_state=start_state, decision=decision
        )
        predicate = PredicatFactory(
            state=end_type_state,
            decision=decision,
            parameter_code="LESSON_COUNT",
            comparison_operator=">=",
            expected_value="8",
        )
        FormulaFactory(func=function, predicate=predicate)
        process = ProcessFactory(
            type_process=template, application=application
        )
        await db_session.flush()

        response = await client.post(
            f"/workflow-actions/{process.process_id}/execute",
            json={
                "decision_id": decision.decision_id,
                "parameters": {"LESSON_COUNT": 3},
            },
            headers={"Authorization": f"Bearer {teacher_token}"},
        )

        assert response.status_code == 409
        assert response.json()["detail"]

        trajectory_response = await client.get(
            f"/process-instances/{process.process_id}/trajectory",
            headers={"Authorization": f"Bearer {teacher_token}"},
        )
        assert trajectory_response.status_code == 200
        assert trajectory_response.json() == []

    async def test_execute_action_requires_role_access(
        self,
        client: AsyncClient,
        user_token: str,
        regular_user: Person,
        db_session,
    ):
        application = ApplicationFactory(student=regular_user)
        template = TypeProcessFactory(is_published=True)
        start = ProcessStateFactory(
            type_process=template,
            beginning_flag=True,
            ending_flag=False,
        )
        decision = TypeDecisionFactory()
        DecisionProcessStateFactory(process_state=start, decision=decision)
        process = ProcessFactory(
            type_process=template, application=application
        )
        await db_session.flush()

        response = await client.post(
            f"/workflow-actions/{process.process_id}/execute",
            json={"decision_id": decision.decision_id, "parameters": {}},
            headers={"Authorization": f"Bearer {user_token}"},
        )

        assert response.status_code == 403

    async def test_execute_action_rejects_missing_parameters(
        self,
        client: AsyncClient,
        teacher_token: str,
        teacher_user: Person,
        teacher_role,
        db_session,
    ):
        application = ApplicationFactory(teacher=teacher_user)
        template = TypeProcessFactory(is_published=True)
        start_type_state = TypeStateFactory()
        end_type_state = TypeStateFactory()
        function = FunctFactory()
        start_state = ProcessStateFactory(
            type_process=template,
            state=start_type_state,
            func=function,
            beginning_flag=True,
            ending_flag=False,
        )
        ProcessStateFactory(
            type_process=template,
            state=end_type_state,
            beginning_flag=False,
            ending_flag=False,
        )
        decision = TypeDecisionFactory()
        RoleProcessStateFactory(process_state=start_state, role=teacher_role)
        DecisionProcessStateFactory(
            process_state=start_state, decision=decision
        )
        predicate = PredicatFactory(
            state=end_type_state,
            decision=decision,
            parameter_code="LESSON_COUNT",
            expected_value="8",
        )
        FormulaFactory(func=function, predicate=predicate)
        process = ProcessFactory(
            type_process=template, application=application
        )
        await db_session.flush()

        response = await client.post(
            f"/workflow-actions/{process.process_id}/execute",
            json={"decision_id": decision.decision_id, "parameters": {}},
            headers={"Authorization": f"Bearer {teacher_token}"},
        )

        assert response.status_code == 422
        assert response.json()["detail"]

    async def test_execute_action_requires_authentication(
        self, client: AsyncClient
    ):
        response = await client.post(
            "/workflow-actions/99999/execute",
            json={"decision_id": 1, "parameters": {}},
        )
        assert response.status_code == 401
