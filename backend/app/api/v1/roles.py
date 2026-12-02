import logging

from fastapi import HTTPException, status
from fastapi.routing import APIRouter

from app.api.dependencies import DatabaseDependency, RequireAdmin
from app.repositories.role import RoleRepository
from app.schemas.role import RoleCreate, RoleResponse, RoleUpdate

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/roles", tags=["roles"])

ADMIN_ROLE_NAME = "admin"


@router.get(
    "/",
    response_model=list[RoleResponse],
    status_code=status.HTTP_200_OK,
)
async def get_roles(
    db: DatabaseDependency,
    requester_id: RequireAdmin,
    skip: int = 0,
    limit: int = 100,
):
    repo = RoleRepository(db)
    roles = await repo.get_all(skip=skip, limit=limit)
    logger.info(
        "Админ id=%d запросил список ролей", requester_id,
        extra={"user_id": requester_id},
    )
    return roles


@router.get(
    "/{role_id}",
    response_model=RoleResponse,
    status_code=status.HTTP_200_OK,
)
async def get_role(role_id: int, db: DatabaseDependency, requester_id: RequireAdmin):
    repo = RoleRepository(db)
    role = await repo.get_by_id(role_id)
    if role is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Роль не найдена",
        )
    return role


@router.post(
    "/",
    response_model=RoleResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_role(
    data: RoleCreate,
    db: DatabaseDependency,
    requester_id: RequireAdmin,
):
    repo = RoleRepository(db)

    existing = await repo.get_by_name(data.name)
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Роль с таким именем уже существует",
        )

    role = await repo.create(data)
    logger.info(
        "Админ id=%d создал роль id=%d (%s)", requester_id, role.role_id, role.name,
        extra={"user_id": requester_id},
    )
    return role


@router.patch(
    "/{role_id}",
    response_model=RoleResponse,
    status_code=status.HTTP_200_OK,
)
async def update_role(
    role_id: int,
    data: RoleUpdate,
    db: DatabaseDependency,
    requester_id: RequireAdmin,
):
    repo = RoleRepository(db)

    role = await repo.get_by_id(role_id)
    if role is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Роль не найдена",
        )

    if role.name == ADMIN_ROLE_NAME and data.name and data.name != ADMIN_ROLE_NAME:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Нельзя переименовать системную роль 'admin'",
        )

    if data.name is not None and data.name != role.name:
        conflict = await repo.get_by_name(data.name)
        if conflict is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Роль с таким именем уже существует",
            )

    updated = await repo.update(role_id, data)
    logger.info(
        "Админ id=%d обновил роль id=%d", requester_id, role_id,
        extra={"user_id": requester_id},
    )
    return updated


@router.delete(
    "/{role_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_role(
    role_id: int,
    db: DatabaseDependency,
    requester_id: RequireAdmin,
):
    repo = RoleRepository(db)

    role = await repo.get_by_id(role_id)
    if role is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Роль не найдена",
        )

    if role.name == ADMIN_ROLE_NAME:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Нельзя удалить системную роль 'admin'",
        )

    if await repo.has_persons(role_id):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Нельзя удалить роль, назначенную пользователям",
        )

    await repo.delete(role_id)
    logger.info(
        "Админ id=%d удалил роль id=%d", requester_id, role_id,
        extra={"user_id": requester_id},
    )
    return None
