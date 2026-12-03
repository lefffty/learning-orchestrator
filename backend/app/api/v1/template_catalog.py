import logging

from fastapi import APIRouter, HTTPException, status

from app.api.dependencies import DatabaseDependency, RequireAdmin
from app.repositories.type_decision import TypeDecisionRepository
from app.repositories.type_state import TypeStateRepository
from app.schemas.template_definition import (
    TypeDecisionCreate,
    TypeDecisionResponse,
    TypeStateCreate,
    TypeStateResponse,
)

logger = logging.getLogger(__name__)

states_router = APIRouter(prefix="/type-states", tags=["template-catalog"])
decisions_router = APIRouter(prefix="/type-decisions", tags=["template-catalog"])


@states_router.get("/", response_model=list[TypeStateResponse])
async def get_type_states(
    db: DatabaseDependency,
    requester_id: RequireAdmin,
    skip: int = 0,
    limit: int = 100,
):
    return await TypeStateRepository(db).get_all(skip=skip, limit=limit)


@states_router.post(
    "/",
    response_model=TypeStateResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_type_state(
    data: TypeStateCreate,
    db: DatabaseDependency,
    requester_id: RequireAdmin,
):
    repo = TypeStateRepository(db)
    if await repo.get_by_name(data.name) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Типовое состояние с таким названием уже существует",
        )
    state = await repo.create(data)
    logger.info(
        "Админ id=%d создал типовое состояние id=%d",
        requester_id, state.state_id, extra={"user_id": requester_id},
    )
    return state


@decisions_router.get("/", response_model=list[TypeDecisionResponse])
async def get_type_decisions(
    db: DatabaseDependency,
    requester_id: RequireAdmin,
    skip: int = 0,
    limit: int = 100,
):
    return await TypeDecisionRepository(db).get_all(skip=skip, limit=limit)


@decisions_router.post(
    "/",
    response_model=TypeDecisionResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_type_decision(
    data: TypeDecisionCreate,
    db: DatabaseDependency,
    requester_id: RequireAdmin,
):
    repo = TypeDecisionRepository(db)
    if await repo.get_by_name(data.name) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Типовое решение с таким названием уже существует",
        )
    decision = await repo.create(data)
    logger.info(
        "Админ id=%d создал типовое решение id=%d",
        requester_id, decision.decision_id, extra={"user_id": requester_id},
    )
    return decision
