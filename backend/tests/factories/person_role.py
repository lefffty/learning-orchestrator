import factory

from app.models.person_role import PersonRole


class PersonRoleFactory(factory.alchemy.SQLAlchemyModelFactory):
    class Meta:
        model = PersonRole


    person = factory.SubFactory("tests.factories.person.PersonFactory")
    role = factory.SubFactory("tests.factories.role.RoleFactory")
