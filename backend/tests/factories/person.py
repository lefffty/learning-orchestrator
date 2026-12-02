import factory
from polyfactory.factories.pydantic_factory import ModelFactory

from app.core.constants import PersonConsts
from app.models.person import Person
from app.schemas.auth import UserRegister


class PersonFactory(factory.alchemy.SQLAlchemyModelFactory):
    class Meta:
        model = Person

    person_id = factory.Sequence(lambda n: n)
    full_name = factory.Faker("name")
    email = factory.LazyAttribute(lambda o: f"user{o.person_id}@example.com")
    phone = factory.Faker("numerify", text="+" + "#" * (PersonConsts.PHONE_LENGTH - 1))
    password_hash = factory.Faker("sha256")
    specialization = factory.Faker("text", max_nb_chars=PersonConsts.SPECIALIZATION_LENGTH)


class UserRegisterFactory(ModelFactory[UserRegister]):
    __model__ = UserRegister
