import pytest

from tests.factories.formula import FormulaFactory
from tests.factories.funct import FunctFactory
from tests.factories.process_state import ProcessStateFactory


@pytest.mark.asyncio
async def test_funct_relationships(db_session):
    funct = FunctFactory()
    await db_session.flush()

    ps = ProcessStateFactory(func=funct)
    formula = FormulaFactory(func=funct)
    await db_session.flush()

    await db_session.refresh(funct, ['process_states', 'formulas'])
    assert len(funct.process_states) == 1
    assert funct.process_states[0].process_state_id == ps.process_state_id
    assert len(funct.formulas) == 1
    assert funct.formulas[0].predicate_id == formula.predicate_id
