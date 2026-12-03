import logging

from fastapi import HTTPException, status
from fastapi.routing import APIRouter

from app.api.dependencies import DatabaseDependency, RequireAdmin, RequireAuth
from app.repositories.predicat import PredicatRepository
from app.repositories.type_decision import TypeDecisionRepository
from app.repositories.type_state import TypeStateRepository
from app.schemas.predicat import (PredicatCreate, PredicatResponse,
                                  PredicatUpdate)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/predicates", tags=["workflow-predicates"])


@router.get(
    "/",
    response_model=list[PredicatResponse],
    status_code=status.HTTP_200_OK,
)
async def get_predicates(
    db: DatabaseDependency,
    requester_id: RequireAuth,
    skip: int = 0,
    limit: int = 100,
    state_id: int | None = None,
    decision_id: int | None = None,
):
    repo = PredicatRepository(db)
    predicates = await repo.get_all(
        skip=skip, limit=limit, state_id=state_id, decision_id=decision_id
    )
    return predicates


@router.get(
    "/{predicate_id}",
    response_model=PredicatResponse,
    status_code=status.HTTP_200_OK,
)
async def get_predicate(
    predicate_id: int,
    db: DatabaseDependency,
    requester_id: RequireAuth,
):
    repo = PredicatRepository(db)
    predicat = await repo.get_by_id(predicate_id)
    
    if predicat is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Предикат не найден",
        )
    return predicat


@router.post(
    "/",
    response_model=PredicatResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_predicate(
    data: PredicatCreate,
    db: DatabaseDependency,
    requester_id: RequireAdmin,
):
    state = await TypeStateRepository(db).get_by_id(data.state_id)
    if state is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Типовое состояние не найдено",
        )

    decision = await TypeDecisionRepository(db).get_by_id(data.decision_id)
    if decision is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Типовое решение не найдено",
        )

    repo = PredicatRepository(db)
    predicat = await repo.create(data)

    logger.info(
        "Пользователь id=%d создал предикат id=%d для состояния id=%d",
        requester_id, predicat.predicate_id, data.state_id,
        extra={"user_id": requester_id},
    )
    return predicat


@router.patch(
    "/{predicate_id}",
    response_model=PredicatResponse,
    status_code=status.HTTP_200_OK,
)
async def update_predicate(
    predicate_id: int,
    data: PredicatUpdate,
    db: DatabaseDependency,
    requester_id: RequireAdmin,
):
    repo = PredicatRepository(db)

    existing = await repo.get_by_id(predicate_id)
    if existing is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Предикат не найден",
        )

    if data.state_id is not None:
        state = await TypeStateRepository(db).get_by_id(data.state_id)
        if state is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Типовое состояние не найдено",
            )

    if data.decision_id is not None:
        decision = await TypeDecisionRepository(db).get_by_id(data.decision_id)
        if decision is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Типовое решение не найдено",
            )

    updated = await repo.update(predicate_id, data)
    logger.info(
        "Пользователь id=%d обновил предикат id=%d",
        requester_id, predicate_id,
        extra={"user_id": requester_id},
    )
    return updated


@router.delete(
    "/{predicate_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_predicate(
    predicate_id: int,
    db: DatabaseDependency,
    requester_id: RequireAdmin,
):
    repo = PredicatRepository(db)

    existing = await repo.get_by_id(predicate_id)
    if existing is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Предикат не найден",
        )

    await repo.delete(predicate_id)
    logger.info(
        "Пользователь id=%d удалил предикат id=%d",
        requester_id, predicate_id,
        extra={"user_id": requester_id},
    )
    return None
