import logging

from authx import AuthX
from passlib.context import CryptContext

from app.core.exceptions import AuthorizationException
from app.models.person import Person as User
from app.repositories.user import UserRepository
from app.schemas.auth import UserRegister

logger = logging.getLogger(__name__)


class AuthService:
    def __init__(self, user_repo: UserRepository, bcrypt_context: CryptContext, auth: AuthX):
        self._user_repo = user_repo
        self._bcrypt_context = bcrypt_context
        self._auth = auth

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        return self._bcrypt_context.verify(plain_password, hashed_password)

    def hash_password(self, password: str) -> str:
        return self._bcrypt_context.hash(password)

    def create_token(self, user_id: str, **kwargs) -> str:
        return self._auth.create_access_token(user_id, data={**kwargs})

    async def authenticate(self, email: str, password: str) -> User:
        user = await self._user_repo.get_by_email(email)
        if not user:
            logger.exception("Аутентификация не пройдена: неправильный логин")
            raise AuthorizationException("Вы не прошли аутентификацию: неверный логин или пароль")
        if not self.verify_password(password, user.password_hash):
            logger.exception("Аутентификация не пройдена: некорректный пароль")
            raise AuthorizationException("Вы не прошли аутентификацию: неверный логин или пароль")
        return user

    async def register(self, user_register: UserRegister) -> User:
        if await self._user_repo.get_by_email(user_register.email):
            logger.exception("Пользователь с логином %s уже зарегистрирован с системе", user_register.email)
            raise AuthorizationException("Пользователь с таким логином уже есть в системе")

        hashed_password = self.hash_password(user_register.password)
        user = User(
            email=user_register.email,
            phone=user_register.phone,
            specialization=user_register.specialization,
            full_name=user_register.full_name,
            password_hash=hashed_password,
        )
        user = await self._user_repo.create(user)
        logger.info("Создан пользователь")
        return user
