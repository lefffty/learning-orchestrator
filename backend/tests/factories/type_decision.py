import factory

from app.core.constants import TypeDecisionConsts
from app.models.type_decision import TypeDecision


class TypeDecisionFactory(factory.alchemy.SQLAlchemyModelFactory):
    class Meta:
        model = TypeDecision


    decision_id = factory.Sequence(lambda n: n)
    name = factory.Faker("text", max_nb_chars=TypeDecisionConsts.NAME_LENGTH)
    short_name = factory.Faker("lexify", text="?????")
