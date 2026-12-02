import factory

from app.models.role_process_state import RoleProcessState


class RoleProcessStateFactory(factory.alchemy.SQLAlchemyModelFactory):
    class Meta:
        model = RoleProcessState


    process_state = factory.SubFactory("tests.factories.process_state.ProcessStateFactory")
    role = factory.SubFactory("tests.factories.role.RoleFactory")
