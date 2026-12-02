import pytest

from app.models.funct import Funct
from app.models.predicat import Predicat
from app.models.type_decision import TypeDecision
from app.models.type_state import TypeState
from tests.factories.formula import FormulaFactory
from tests.factories.predicat import PredicatFactory


@pytest.mark.asyncio
async def test_predicat_relationships(db_session):
    pred = PredicatFactory()
    await db_session.flush()

    assert isinstance(pred.state, TypeState)
    assert isinstance(pred.decision, TypeDecision)

    formula = FormulaFactory(predicate=pred)
    await db_session.flush()
    await db_session.refresh(pred, ['formulas'])
    assert len(pred.formulas) == 1
    assert pred.formulas[0].func_id == formula.func_id


@pytest.mark.asyncio
async def test_formula_relationships(db_session):
    formula = FormulaFactory()
    await db_session.flush()

    assert isinstance(formula.func, Funct)
    assert isinstance(formula.predicate, Predicat)
