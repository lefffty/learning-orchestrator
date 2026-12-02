import pytest

from tests.factories.decision_process_state import DecisionProcessStateFactory
from tests.factories.predicat import PredicatFactory
from tests.factories.process import ProcessFactory
from tests.factories.process_state import ProcessStateFactory
from tests.factories.trajectory import TrajectoryFactory
from tests.factories.type_decision import TypeDecisionFactory
from tests.factories.type_process import TypeProcessFactory
from tests.factories.type_state import TypeStateFactory


@pytest.mark.asyncio
async def test_type_process_relationships(db_session):
    tp = TypeProcessFactory()
    await db_session.flush()

    ps = ProcessStateFactory(type_process=tp)
    proc = ProcessFactory(type_process=tp)
    await db_session.flush()

    await db_session.refresh(tp, ['process_states', 'processes'])
    assert len(tp.process_states) == 1
    assert tp.process_states[0].process_state_id == ps.process_state_id
    assert len(tp.processes) == 1
    assert tp.processes[0].process_id == proc.process_id


@pytest.mark.asyncio
async def test_type_state_relationships(db_session):
    ts = TypeStateFactory()
    await db_session.flush()

    ps = ProcessStateFactory(state=ts)
    pred = PredicatFactory(state=ts)
    await db_session.flush()

    await db_session.refresh(ts, ['process_states', 'predicats'])
    assert len(ts.process_states) == 1
    assert ts.process_states[0].process_state_id == ps.process_state_id
    assert len(ts.predicats) == 1
    assert ts.predicats[0].predicate_id == pred.predicate_id


@pytest.mark.asyncio
async def test_type_decision_relationships(db_session):
    td = TypeDecisionFactory()
    await db_session.flush()

    dps = DecisionProcessStateFactory(decision=td)
    traj = TrajectoryFactory(decision=td)
    pred = PredicatFactory(decision=td)
    await db_session.flush()

    await db_session.refresh(td, ['decision_process_states', 'trajectories', 'predicats'])
    assert len(td.decision_process_states) == 1
    assert td.decision_process_states[0].process_state_id == dps.process_state_id
    assert len(td.trajectories) == 1
    assert td.trajectories[0].trajectory_id == traj.trajectory_id
    assert len(td.predicats) == 1
    assert td.predicats[0].predicate_id == pred.predicate_id
