import logging
from typing import Annotated, Awaitable, Callable, Optional

from authx import TokenPayload
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from passlib.context import CryptContext
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import auth
from app.core.security import get_crypt_context
from app.db.engine import AsyncSessionLocal
from app.db.session import get_session
from app.models.application import Application
from app.repositories.application import ApplicationRepository
from app.repositories.role import RoleRepository
from app.repositories.user import UserRepository

logger = logging.getLogger(__name__)


DatabaseDependency = Annotated[AsyncSessionLocal, Depends(get_session)]
LoginDependency = Annotated[OAuth2PasswordRequestForm, Depends()]
CryptContextDependency = Annotated[CryptContext, Depends(get_crypt_context)]
TokenPayloadDependency = Annotated[TokenPayload, Depends(auth.access_token_required)]



async def _is_admin(requester_id: int, db: AsyncSession):
    admin_id = await RoleRepository(db).get_admin_id()
    user_repo = UserRepository(db)
    return await user_repo.has_role(requester_id, admin_id)


def require_self_or_admin(
    param_name: str = "person_id"
) -> Callable[[TokenPayloadDependency, DatabaseDependency, Request], Awaitable[int]]:
    
    async def dependency(token: TokenPayloadDependency, db: DatabaseDependency, request: Request) -> int:
        if not token or not token.sub:
            raise 

        requester_id =  int(token.sub)
        raw_target = request.path_params.get(param_name)

        if raw_target and int(raw_target) == requester_id:
            return requester_id

        if await _is_admin(requester_id, db):
            return requester_id

        logger.warning(
            "Отказано в доступе: requester_id=%d, target_%s=%s",
            requester_id, param_name, raw_target,
            extra={"user_id": requester_id},
        )
        
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Недостаточно прав",
        )

    return dependency


def require_admin() -> Callable:

    async def dependency(token: TokenPayloadDependency, db: DatabaseDependency, request: Request) -> int:
        if not token or not token.sub:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
            )

        requester_id = int(token.sub)
        if not await _is_admin(requester_id, db):
            logger.warning(
                "Отказано в доступе (требуется админ): requester_id=%d",
                requester_id, extra={"user_id": requester_id},
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Требуются права администратора",
            )

        return requester_id
    
    return dependency


def require_auth() -> Callable:
    async def dependency(token: TokenPayloadDependency) -> int:
        if not token or not token.sub:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Требуется аутентификация",
            )
        return int(token.sub)
    return dependency


def require_application_participant():
    async def dependency(
        token: TokenPayloadDependency,
        db: DatabaseDependency,
        request: Request,
    ) -> Application:
        if not token or not token.sub:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Требуется аутентификация",
            )

        requester_id = int(token.sub)
        application_id = int(request.path_params["application_id"])

        application = await ApplicationRepository(db).get_by_id(application_id)
        if application is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Заявка не найдена",
            )

        if requester_id in (
            application.student_id,
            application.teacher_id,
            application.admin_id,
        ):
            return application

        if await _is_admin(requester_id, db):
            return application

        logger.warning(
            "Отказано в доступе к заявке id=%d: requester_id=%d",
            application_id, requester_id,
            extra={"user_id": requester_id},
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Недостаточно прав",
        )

    return dependency


RequireApplicationAccess = Annotated[
    Application, Depends(require_application_participant())
]
RequireAdmin = Annotated[int, Depends(require_admin())]
RequireSelfOrAdmin = Annotated[int, Depends(require_self_or_admin())]
RequireAuth = Annotated[int, Depends(require_auth())]
