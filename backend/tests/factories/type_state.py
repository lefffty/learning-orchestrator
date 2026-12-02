import factory

from app.core.constants import TypeStateConsts
from app.models.type_state import TypeState


class TypeStateFactory(factory.alchemy.SQLAlchemyModelFactory):
    class Meta:
        model = TypeState


    state_id = factory.Sequence(lambda n: n)
    name = factory.Faker("text", max_nb_chars=TypeStateConsts.NAME_LENGTH)
    short_name = factory.Faker("lexify", text="?????")
