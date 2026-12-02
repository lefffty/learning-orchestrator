from datetime import datetime, timezone

import factory

from app.models.process import Process


class ProcessFactory(factory.alchemy.SQLAlchemyModelFactory):
    class Meta:
        model = Process


    process_id = factory.Sequence(lambda n: n)
    type_process = factory.SubFactory("tests.factories.type_process.TypeProcessFactory")
    application = factory.SubFactory("tests.factories.application.ApplicationFactory")
    created_at = factory.LazyFunction(lambda: datetime.now(timezone.utc))
