import logging

from fastapi import HTTPException, status
from fastapi.routing import APIRouter

from app.api.dependencies import DatabaseDependency, RequireAdmin, RequireAuth
from app.repositories.role import RoleRepository
from app.repositories.template_definition import TemplateDefinitionRepository
from app.repositories.type_process import TypeProcessRepository
from app.repositories.type_decision import TypeDecisionRepository
from app.repositories.type_state import TypeStateRepository
from app.schemas.template_definition import (
    TemplateDefinitionResponse,
    TemplateDefinitionUpdate,
)
from app.schemas.type_process import (TypeProcessCreate, TypeProcessResponse,
                                      TypeProcessUpdate)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/templates", tags=["workflow-templates"])


def _validate_publishable_definition(definition: TemplateDefinitionResponse):
    states = definition.process_states
    initial_states = [state for state in states if state.beginning_flag]
    ending_states = [state for state in states if state.ending_flag]
    if len(initial_states) != 1:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Для публикации шаблона требуется ровно одно начальное состояние",
        )
    if not ending_states:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Для публикации шаблона требуется хотя бы одно конечное состояние",
        )

    for state in states:
        if state.ending_flag:
            continue
        if not state.role_ids:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Для состояния id={state.state_id} не назначены роли",
            )
        if not state.decision_ids:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Для состояния id={state.state_id} не назначены решения",
            )
        configured_decisions = {
            transition.decision_id for transition in state.transitions
        }
        if not set(state.decision_ids).issubset(configured_decisions):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Для всех решений состояния id={state.state_id} нужны условия перехода",
            )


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


@router.get(
    "/{template_id}/definition",
    response_model=TemplateDefinitionResponse,
    status_code=status.HTTP_200_OK,
)
async def get_template_definition(
    template_id: int,
    db: DatabaseDependency,
    requester_id: RequireAdmin,
):
    template = await TypeProcessRepository(db).get_by_id(template_id)
    if template is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Шаблон процесса не найден",
        )
    return await TemplateDefinitionRepository(db).get(template_id)


@router.put(
    "/{template_id}/definition",
    response_model=TemplateDefinitionResponse,
    status_code=status.HTTP_200_OK,
)
async def replace_template_definition(
    template_id: int,
    data: TemplateDefinitionUpdate,
    db: DatabaseDependency,
    requester_id: RequireAdmin,
):
    template_repo = TypeProcessRepository(db)
    template = await template_repo.get_by_id(template_id)
    if template is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Шаблон процесса не найден",
        )
    if await template_repo.has_instances(template_id):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Нельзя изменить структуру шаблона, по которому уже запущены процессы",
        )

    state_ids = {state.state_id for state in data.process_states}
    existing_state_ids = await TypeStateRepository(db).get_existing_ids(list(state_ids))
    if existing_state_ids != state_ids:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Одно или несколько типовых состояний не найдены",
        )

    decision_ids = {
        decision_id
        for state in data.process_states
        for decision_id in state.decision_ids
    }
    role_ids = {
        role_id for state in data.process_states for role_id in state.role_ids
    }
    for state in data.process_states:
        for transition in state.transitions:
            if transition.target_state_id not in state_ids:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                    detail="Целевое состояние перехода должно входить в шаблон",
                )
            if transition.decision_id not in state.decision_ids:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                    detail="Решение перехода должно быть разрешено в исходном состоянии",
                )

    existing_decision_ids = await TypeDecisionRepository(db).get_existing_ids(
        list(decision_ids)
    )
    if existing_decision_ids != decision_ids:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Одно или несколько типовых решений не найдены",
        )

    existing_role_ids = await RoleRepository(db).get_existing_ids(list(role_ids))
    if existing_role_ids != role_ids:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Одна или несколько ролей не найдены",
        )

    return await TemplateDefinitionRepository(db).replace(
        template_id,
        template.short_name,
        data,
    )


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
    if data.is_published:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Сначала создайте и настройте состояния шаблона, затем опубликуйте его",
        )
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

    if data.is_published is True and not existing.is_published:
        definition = await TemplateDefinitionRepository(db).get(template_id)
        _validate_publishable_definition(definition)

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

    if await repo.has_instances(template_id):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Нельзя удалить шаблон, по которому уже запущены процессы",
        )

    await repo.delete(template_id)
    logger.info(
        "Пользователь id=%d удалил шаблон процесса id=%d",
        requester_id, template_id,
        extra={"user_id": requester_id},
    )
    return None
