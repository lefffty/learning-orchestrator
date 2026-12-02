import factory

from app.core.constants import TypeProcessConsts
from app.models.type_process import TypeProcess


class TypeProcessFactory(factory.alchemy.SQLAlchemyModelFactory):
    class Meta:
        model = TypeProcess


    type_process_id = factory.Sequence(lambda n: n)
    name = factory.Faker("text", max_nb_chars=TypeProcessConsts.NAME_LENGTH)
    short_name = factory.Faker("lexify", text="?????")
    version = factory.Faker("random_int", min=1, max=10)
    is_published = factory.Faker("boolean")
