import factory

from app.models.decision_process_state import DecisionProcessState


class DecisionProcessStateFactory(factory.alchemy.SQLAlchemyModelFactory):
    class Meta:
        model = DecisionProcessState


    process_state = factory.SubFactory("tests.factories.process_state.ProcessStateFactory")
    decision = factory.SubFactory("tests.factories.type_decision.TypeDecisionFactory")
