import factory

from app.core.constants import RoleConsts
from app.models.role import Role


class RoleFactory(factory.alchemy.SQLAlchemyModelFactory):
    class Meta:
        model = Role


    role_id = factory.Sequence(lambda n: n)
    name = factory.Faker("text", max_nb_chars=RoleConsts.NAME_LENGTH)
