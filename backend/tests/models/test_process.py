import pytest

from app.models.application import Application
from app.models.funct import Funct
from app.models.type_process import TypeProcess
from app.models.type_state import TypeState
from tests.factories.decision_process_state import DecisionProcessStateFactory
from tests.factories.process import ProcessFactory
from tests.factories.process_state import ProcessStateFactory
from tests.factories.role import RoleFactory
from tests.factories.role_process_state import RoleProcessStateFactory
from tests.factories.trajectory import TrajectoryFactory
from tests.factories.type_decision import TypeDecisionFactory


@pytest.mark.asyncio
async def test_process_relationships(db_session):
    process = ProcessFactory()
    await db_session.flush()

    assert isinstance(process.type_process, TypeProcess)
    assert isinstance(process.application, Application)

    traj = TrajectoryFactory(process=process)
    await db_session.flush()
    await db_session.refresh(process, ['trajectories'])
    assert len(process.trajectories) == 1
    assert process.trajectories[0].trajectory_id == traj.trajectory_id


@pytest.mark.asyncio
async def test_process_state_relationships(db_session):
    ps = ProcessStateFactory()
    await db_session.flush()

    assert isinstance(ps.type_process, TypeProcess)
    assert isinstance(ps.state, TypeState)
    assert isinstance(ps.func, Funct)

    role = RoleFactory()
    rps = RoleProcessStateFactory(
        process_state=ps, role=role
    )
    await db_session.flush()
    await db_session.refresh(ps, ['role_process_states'])
    assert len(ps.role_process_states) == 1
    assert ps.role_process_states[0].role_id == role.role_id

    decision = TypeDecisionFactory()
    dps = DecisionProcessStateFactory(
        process_state=ps, decision=decision
    )
    await db_session.flush()
    await db_session.refresh(ps, ['decision_process_states'])
    assert len(ps.decision_process_states) == 1
    assert ps.decision_process_states[0].decision_id == decision.decision_id

    traj = TrajectoryFactory(process_state=ps)
    await db_session.flush()
    await db_session.refresh(ps, ['trajectories'])
    assert len(ps.trajectories) == 1
    assert ps.trajectories[0].trajectory_id == traj.trajectory_id
