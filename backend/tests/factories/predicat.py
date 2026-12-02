import factory

from app.models.predicat import Predicat


class PredicatFactory(factory.alchemy.SQLAlchemyModelFactory):
    class Meta:
        model = Predicat


    predicate_id = factory.Sequence(lambda n: n)
    predicate_type = factory.Iterator(["state", "decision"])
    state = factory.SubFactory("tests.factories.type_state.TypeStateFactory")
    decision = factory.SubFactory("tests.factories.type_decision.TypeDecisionFactory")
    parameter_code = factory.Faker("bothify", text="PARAM-####")
    comparison_operator = factory.Iterator(["==", "!=", ">", "<", ">=", "<="])
    expected_value = factory.Faker("word")
