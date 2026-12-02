import pytest

from app.models.person import Person
from app.models.process import Process
from app.models.process_state import ProcessState
from app.models.type_decision import TypeDecision
from tests.factories.trajectory import TrajectoryFactory


@pytest.mark.asyncio
async def test_trajectory_relationships(db_session):
    traj = TrajectoryFactory()
    await db_session.flush()

    assert isinstance(traj.process, Process)
    assert isinstance(traj.process_state, ProcessState)
    assert isinstance(traj.decision, TypeDecision)
    assert isinstance(traj.person, Person)
