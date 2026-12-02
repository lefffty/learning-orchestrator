from tests.factories import PersonFactory as UserFactory


async def test_get_by_email_returns_none_if_such_user_does_not_exist(user_repo):
    email = "some_invalid_email"
    result = await user_repo.get_by_email(email)

    assert result is None


async def test_get_by_email_returns_user_if_user_exists(db_session, user_repo):
    user = UserFactory()
    db_session.add_all([user])
    await db_session.commit()

    result = await user_repo.get_by_email(user.email)

    assert result is not None
    assert result.email == user.email


async def test_create_user(user_repo):
    user = UserFactory()
    await user_repo.create(user)

    result = await user_repo.get_by_email(user.email)
    assert result is not None
    assert result.email == user.email


async def test_get_count(user_repo):
    user = UserFactory()
    await user_repo.create(user)

    result = await user_repo.get_count()
    assert result == 1
