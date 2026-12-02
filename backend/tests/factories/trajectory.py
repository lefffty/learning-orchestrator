from datetime import datetime, timezone

import factory

from app.models.trajectory import Trajectory


class TrajectoryFactory(factory.alchemy.SQLAlchemyModelFactory):
    class Meta:
        model = Trajectory


    trajectory_id = factory.Sequence(lambda n: n)
    process = factory.SubFactory("tests.factories.process.ProcessFactory")
    process_state = factory.SubFactory("tests.factories.process_state.ProcessStateFactory")
    decision = factory.SubFactory("tests.factories.type_decision.TypeDecisionFactory")
    person = factory.SubFactory("tests.factories.person.PersonFactory")
    position_number = factory.Sequence(lambda n: n)
    entered_at = factory.LazyFunction(lambda: datetime.now(timezone.utc))
    decision_time = factory.LazyFunction(lambda: datetime.now(timezone.utc))
