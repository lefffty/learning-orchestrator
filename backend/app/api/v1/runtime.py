import logging
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from typing import Any

from fastapi import APIRouter, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import _is_admin, DatabaseDependency, RequireAuth
from app.models.formula import Formula
from app.models.predicat import Predicat
from app.models.process import Process
from app.models.process_state import ProcessState
from app.repositories.process import ProcessRepository
from app.schemas.runtime import (
    AvailableWorkflowAction,
    ProcessCreate,
    ProcessInstanceListItem,
    ProcessResponse,
    ProcessStateResponse,
    TrajectoryResponse,
    WorkflowActionCreate,
    WorkflowActionResponse,
)

logger = logging.getLogger(__name__)

instances_router = APIRouter(prefix="/process-instances", tags=["process-instances"])
actions_router = APIRouter(prefix="/workflow-actions", tags=["workflow-actions"])


@instances_router.get(
    "/",
    response_model=list[ProcessInstanceListItem],
    status_code=status.HTTP_200_OK,
)
async def get_process_instances(
    db: DatabaseDependency,
    requester_id: RequireAuth,
    skip: int = 0,
    limit: int = 100,
):
    repo = ProcessRepository(db)
    is_admin = await _is_admin(requester_id, db)
    rows = await repo.get_all(
        requester_id=requester_id,
        is_admin=is_admin,
        skip=skip,
        limit=limit,
    )
    processes = [process for process, _ in rows]
    current_states = await repo.get_current_states(processes)
    if len(current_states) != len(processes):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Для каждого процесса должен быть настроен ровно один начальный статус",
        )

    logger.info(
        "Пользователь id=%d запросил реестр процессов",
        requester_id,
        extra={"user_id": requester_id},
    )
    return [
        ProcessInstanceListItem(
            process_id=process.process_id,
            type_process_id=process.type_process_id,
            type_process_name=type_process.name,
            application_id=process.application_id,
            created_at=process.created_at,
            current_state=_state_response(current_states[process.process_id]),
        )
        for process, type_process in rows
    ]


def _state_response(process_state: ProcessState) -> ProcessStateResponse:
    return ProcessStateResponse(
        process_state_id=process_state.process_state_id,
        state_id=process_state.state_id,
        name=process_state.state.name,
        short_name=process_state.state.short_name,
        beginning_flag=process_state.beginning_flag,
        ending_flag=process_state.ending_flag,
    )


async def _get_current_state(
    repo: ProcessRepository, process: Process
) -> ProcessState:
    latest = await repo.get_latest_trajectory(process.process_id)
    if latest is not None:
        return latest.process_state

    initial_states = [
        state
        for state in await repo.get_states(process.type_process_id)
        if state.beginning_flag
    ]
    if len(initial_states) != 1:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Для шаблона должен быть настроен ровно один начальный статус",
        )
    return initial_states[0]


async def _ensure_process_access(
    repo: ProcessRepository,
    process: Process,
    requester_id: int,
    db: AsyncSession,
):
    application = await repo.get_application(process.application_id)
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

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Недостаточно прав для доступа к экземпляру процесса",
    )


def _process_response(
    process: Process,
    current_state: ProcessState,
    type_process_name: str | None = None,
) -> ProcessResponse:
    return ProcessResponse(
        process_id=process.process_id,
        type_process_id=process.type_process_id,
        type_process_name=type_process_name,
        application_id=process.application_id,
        created_at=process.created_at,
        current_state=_state_response(current_state),
    )


def _compare(actual: Any, expected: str, operator: str) -> bool:
    if operator not in {"=", "==", "!=", ">", "<", ">=", "<="}:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=f"Неподдерживаемый оператор сравнения: {operator}",
        )

    try:
        actual_number = Decimal(str(actual))
        expected_number = Decimal(expected)
        numeric = not isinstance(actual, bool)
    except (InvalidOperation, ValueError):
        actual_number = expected_number = Decimal(0)
        numeric = False

    if numeric:
        left, right = actual_number, expected_number
    else:
        left, right = str(actual), expected

    if operator in {"=", "=="}:
        return left == right
    if operator == "!=":
        return left != right

    if not numeric:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Операторы порядка применимы только к числовым параметрам",
        )
    if operator == ">":
        return left > right
    if operator == "<":
        return left < right
    if operator == ">=":
        return left >= right
    return left <= right


def _evaluate_target(
    formulas: list[tuple[Formula, Predicat]],
    state_id: int,
    parameters: dict[str, str | int | float | bool | None],
) -> bool:
    target_formulas = [
        (formula, predicate)
        for formula, predicate in formulas
        if predicate.state_id == state_id
    ]
    if not target_formulas:
        return False

    disjunctions: dict[int, list[bool]] = {}
    for formula, predicate in target_formulas:
        if predicate.parameter_code not in parameters:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail=f"Не передан параметр {predicate.parameter_code}",
            )
        result = _compare(
            parameters[predicate.parameter_code],
            predicate.expected_value,
            predicate.comparison_operator,
        )
        disjunctions.setdefault(formula.num_dis, []).append(result)

    return any(all(conjunction) for conjunction in disjunctions.values())


@instances_router.post(
    "/",
    response_model=ProcessResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_process_instance(
    data: ProcessCreate, db: DatabaseDependency, requester_id: RequireAuth
):
    repo = ProcessRepository(db)
    application = await repo.get_application(data.application_id)
    if application is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Заявка не найдена",
        )
    if requester_id not in (
        application.student_id,
        application.teacher_id,
        application.admin_id,
    ) and not await _is_admin(requester_id, db):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Недостаточно прав для запуска процесса по этой заявке",
        )

    type_process = await repo.get_type_process(data.type_process_id)
    if type_process is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Шаблон процесса не найден",
        )
    is_admin = await _is_admin(requester_id, db)
    if not type_process.is_published and not is_admin:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Шаблон процесса не найден",
        )

    process_states = await repo.get_states(type_process.type_process_id)
    initial_states = [state for state in process_states if state.beginning_flag]
    if len(initial_states) != 1:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Для шаблона должен быть настроен ровно один начальный статус",
        )

    process = await repo.create(
        type_process_id=type_process.type_process_id,
        application_id=data.application_id,
        created_at=datetime.now(timezone.utc),
    )
    logger.info(
        "Пользователь id=%d запустил процесс id=%d для заявки id=%d",
        requester_id,
        process.process_id,
        data.application_id,
        extra={"user_id": requester_id},
    )
    return _process_response(process, initial_states[0], type_process.name)


@instances_router.get(
    "/{process_id}",
    response_model=ProcessResponse,
    status_code=status.HTTP_200_OK,
)
async def get_process_instance(
    process_id: int, db: DatabaseDependency, requester_id: RequireAuth
):
    repo = ProcessRepository(db)
    process = await repo.get_by_id(process_id)
    if process is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Экземпляр процесса не найден",
        )
    await _ensure_process_access(repo, process, requester_id, db)
    current_state = await _get_current_state(repo, process)
    type_process = await repo.get_type_process(process.type_process_id)
    return _process_response(
        process,
        current_state,
        type_process.name if type_process is not None else None,
    )


@instances_router.get(
    "/{process_id}/trajectory",
    response_model=list[TrajectoryResponse],
    status_code=status.HTTP_200_OK,
)
async def get_process_trajectory(
    process_id: int, db: DatabaseDependency, requester_id: RequireAuth
):
    repo = ProcessRepository(db)
    process = await repo.get_by_id(process_id)
    if process is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Экземпляр процесса не найден",
        )
    await _ensure_process_access(repo, process, requester_id, db)
    return [
        TrajectoryResponse(
            trajectory_id=trajectory.trajectory_id,
            process_id=trajectory.process_id,
            process_state_id=trajectory.process_state_id,
            state_id=state.state_id,
            state_name=state.name,
            decision_id=trajectory.decision_id,
            person_id=trajectory.person_id,
            position_number=trajectory.position_number,
            entered_at=trajectory.entered_at,
            decision_time=trajectory.decision_time,
            decision_name=decision.name,
            person_name=person.full_name,
        )
        for trajectory, state, decision, person in await repo.get_trajectory(process_id)
    ]


@instances_router.get(
    "/{process_id}/available-actions",
    response_model=list[AvailableWorkflowAction],
    status_code=status.HTTP_200_OK,
)
async def get_available_workflow_actions(
    process_id: int,
    db: DatabaseDependency,
    requester_id: RequireAuth,
):
    repo = ProcessRepository(db)
    process = await repo.get_by_id(process_id)
    if process is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Экземпляр процесса не найден",
        )
    await _ensure_process_access(repo, process, requester_id, db)

    current_state = await _get_current_state(repo, process)
    if current_state.ending_flag:
        return []

    requester_roles = await repo.get_person_role_ids(requester_id)
    decisions = await repo.get_available_decisions(
        current_state.process_state_id,
        requester_roles,
    )
    if not decisions:
        return []

    formulas = await repo.get_function_predicates(current_state.func_id)
    actions = []
    for decision in decisions:
        decision_formulas = [
            predicate
            for _, predicate in formulas
            if predicate.decision_id == decision.decision_id
        ]
        if not decision_formulas:
            continue
        parameter_options: dict[str, set[str]] = {}
        for predicate in decision_formulas:
            parameter_options.setdefault(predicate.parameter_code, set()).add(
                predicate.expected_value
            )
        actions.append(
            AvailableWorkflowAction(
                decision_id=decision.decision_id,
                decision_name=decision.name,
                required_parameters=sorted(
                    parameter_options
                ),
                parameter_options={
                    parameter: sorted(values)
                    for parameter, values in sorted(parameter_options.items())
                },
            )
        )
    return actions


@actions_router.post(
    "/{process_id}/execute",
    response_model=WorkflowActionResponse,
    status_code=status.HTTP_200_OK,
)
async def execute_workflow_action(
    process_id: int,
    data: WorkflowActionCreate,
    db: DatabaseDependency,
    requester_id: RequireAuth,
):
    repo = ProcessRepository(db)
    process = await repo.get_by_id(process_id, lock=True)
    if process is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Экземпляр процесса не найден",
        )
    await _ensure_process_access(repo, process, requester_id, db)

    current_state = await _get_current_state(repo, process)
    if current_state.ending_flag:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Процесс уже находится в конечном состоянии",
        )

    requester_roles = await repo.get_person_role_ids(requester_id)
    allowed_roles = await repo.get_allowed_role_ids(
        current_state.process_state_id
    )
    if not requester_roles.intersection(allowed_roles):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="У пользователя нет права выполнять действие в этом состоянии",
        )

    decision = await repo.get_decision(data.decision_id)
    if decision is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Решение не найдено",
        )
    if not await repo.has_decision(
        current_state.process_state_id, data.decision_id
    ):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Решение недоступно в текущем состоянии",
        )

    formulas = await repo.get_formula_predicates(
        current_state.func_id, data.decision_id
    )
    target_state_ids = {predicate.state_id for _, predicate in formulas}
    targets = await repo.get_states_by_type_and_state_ids(
        process.type_process_id, target_state_ids
    )
    matching_targets = [
        target
        for target in targets
        if _evaluate_target(formulas, target.state_id, data.parameters)
    ]
    if not matching_targets:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Условия перехода не выполнены",
        )
    if len(matching_targets) > 1:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Для решения найдено несколько подходящих состояний",
        )

    target_state = matching_targets[0]
    previous_process_state_id = current_state.process_state_id
    now = datetime.now(timezone.utc)
    latest = await repo.get_latest_trajectory(process_id)
    trajectory = await repo.create_trajectory(
        process_id=process_id,
        process_state_id=target_state.process_state_id,
        decision_id=data.decision_id,
        person_id=requester_id,
        position_number=(
            latest.position_number + 1 if latest is not None else 1
        ),
        entered_at=now,
        decision_time=now,
    )
    person_name = await repo.get_person_name(requester_id)
    logger.info(
        "Пользователь id=%d выполнил решение id=%d в процессе id=%d",
        requester_id,
        data.decision_id,
        process_id,
        extra={"user_id": requester_id},
    )
    return WorkflowActionResponse(
        process_id=process_id,
        previous_process_state_id=previous_process_state_id,
        current_state=_state_response(target_state),
        trajectory=TrajectoryResponse(
            trajectory_id=trajectory.trajectory_id,
            process_id=trajectory.process_id,
            process_state_id=trajectory.process_state_id,
            state_id=target_state.state_id,
            state_name=target_state.state.name,
            decision_id=trajectory.decision_id,
            person_id=trajectory.person_id,
            position_number=trajectory.position_number,
            entered_at=trajectory.entered_at,
            decision_time=trajectory.decision_time,
            decision_name=decision.name,
            person_name=person_name,
        ),
    )
