import factory

from app.core.constants import FunctConsts
from app.models.funct import Funct


class FunctFactory(factory.alchemy.SQLAlchemyModelFactory):
    class Meta:
        model = Funct


    func_id = factory.Sequence(lambda n: n)
    name = factory.Faker("text", max_nb_chars=FunctConsts.NAME_LENGTH)
