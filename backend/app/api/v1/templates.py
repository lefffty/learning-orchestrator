import logging

from fastapi import HTTPException, status
from fastapi.routing import APIRouter

from app.api.dependencies import DatabaseDependency, RequireAdmin, RequireAuth
from app.repositories.type_process import TypeProcessRepository
from app.schemas.type_process import (TypeProcessCreate, TypeProcessResponse,
                                      TypeProcessUpdate)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/templates", tags=["workflow-templates"])


@router.get(
    "/",
    response_model=list[TypeProcessResponse],
    status_code=status.HTTP_200_OK,
)
async def get_templates(
    db: DatabaseDependency,
    requester_id: RequireAuth,
    skip: int = 0,
    limit: int = 100,
):
    from app.api.dependencies import _is_admin
    is_admin = await _is_admin(requester_id, db)

    repo = TypeProcessRepository(db)
    templates = await repo.get_all(skip=skip, limit=limit, is_admin=is_admin)
    return templates


@router.get(
    "/{template_id}",
    response_model=TypeProcessResponse,
    status_code=status.HTTP_200_OK,
)
async def get_template(
    template_id: int,
    db: DatabaseDependency,
    requester_id: RequireAuth,
):
    from app.api.dependencies import _is_admin
    is_admin = await _is_admin(requester_id, db)

    repo = TypeProcessRepository(db)
    template = await repo.get_by_id(template_id)

    if template is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Шаблон процесса не найден",
        )

    if not is_admin and not template.is_published:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Шаблон процесса не найден",
        )

    return template


@router.post(
    "/",
    response_model=TypeProcessResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_template(
    data: TypeProcessCreate,
    db: DatabaseDependency,
    requester_id: RequireAdmin,
):
    repo = TypeProcessRepository(db)
    template = await repo.create(data)

    logger.info(
        "Пользователь id=%d создал шаблон процесса id=%d",
        requester_id, template.type_process_id,
        extra={"user_id": requester_id},
    )
    return template


@router.patch(
    "/{template_id}",
    response_model=TypeProcessResponse,
    status_code=status.HTTP_200_OK,
)
async def update_template(
    template_id: int,
    data: TypeProcessUpdate,
    db: DatabaseDependency,
    requester_id: RequireAdmin,
):
    repo = TypeProcessRepository(db)

    existing = await repo.get_by_id(template_id)
    if existing is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Шаблон процесса не найден",
        )

    updated = await repo.update(template_id, data)
    logger.info(
        "Пользователь id=%d обновил шаблон процесса id=%d",
        requester_id, template_id,
        extra={"user_id": requester_id},
    )
    return updated


@router.delete(
    "/{template_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_template(
    template_id: int,
    db: DatabaseDependency,
    requester_id: RequireAdmin,
):
    repo = TypeProcessRepository(db)

    existing = await repo.get_by_id(template_id)
    if existing is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Шаблон процесса не найден",
        )

    await repo.delete(template_id)
    logger.info(
        "Пользователь id=%d удалил шаблон процесса id=%d",
        requester_id, template_id,
        extra={"user_id": requester_id},
    )
    return None
