from factory import Faker
from factory.alchemy import SQLAlchemyModelFactory

from app.models.token_blocklist import TokenBlockList


class TokenBlockListFactory(SQLAlchemyModelFactory):
    class Meta:
        model = TokenBlockList

    jti = Faker("uuid4")
    created_at = Faker("date_time")
