from tests.factories import TokenBlockListFactory


class TestTokenBlockListRepository:
    async def test_get_by_jti_returns_token_if_it_exists(self, db_session, token_blocklist_repo):
        token = TokenBlockListFactory()
        db_session.add_all([token])
        await db_session.commit()

        target = await token_blocklist_repo.get_by_jti(token.jti)

        assert target is not None
        assert target.jti == token.jti

    async def test_get_by_jti_returns_none_if_such_token_does_not_exist(self, token_blocklist_repo):
        target = await token_blocklist_repo.get_by_jti("blabla")

        assert target is None

    async def test_create_new_token_blocklist(self, token_blocklist_repo):
        token = TokenBlockListFactory.build()
        await token_blocklist_repo.create(token.jti)
        count = await token_blocklist_repo.get_count()
        assert count == 1
