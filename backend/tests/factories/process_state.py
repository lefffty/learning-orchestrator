import factory

from app.models.process_state import ProcessState


class ProcessStateFactory(factory.alchemy.SQLAlchemyModelFactory):
    class Meta:
        model = ProcessState


    process_state_id = factory.Sequence(lambda n: n)
    type_process = factory.SubFactory("tests.factories.type_process.TypeProcessFactory")
    state = factory.SubFactory("tests.factories.type_state.TypeStateFactory")
    func = factory.SubFactory("tests.factories.funct.FunctFactory")
    beginning_flag = factory.Faker("boolean")
    ending_flag = factory.Faker("boolean")
