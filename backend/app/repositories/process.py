from datetime import datetime
from typing import Optional

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.application import Application
from app.models.decision_process_state import DecisionProcessState
from app.models.formula import Formula
from app.models.person_role import PersonRole
from app.models.predicat import Predicat
from app.models.process import Process
from app.models.process_state import ProcessState
from app.models.role_process_state import RoleProcessState
from app.models.trajectory import Trajectory
from app.models.person import Person
from app.models.type_decision import TypeDecision
from app.models.type_process import TypeProcess
from app.models.type_state import TypeState


class ProcessRepository:
    def __init__(self, db: AsyncSession):
        self._db = db

    async def get_by_id(self, process_id: int, lock: bool = False) -> Optional[Process]:
        stmt = select(Process).where(Process.process_id == process_id)
        if lock:
            stmt = stmt.with_for_update()
        result = await self._db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_all(
        self,
        requester_id: int,
        is_admin: bool,
        skip: int = 0,
        limit: int = 100,
    ) -> list[tuple[Process, TypeProcess]]:
        stmt = (
            select(Process, TypeProcess)
            .join(TypeProcess, TypeProcess.type_process_id == Process.type_process_id)
            .join(Application, Application.application_id == Process.application_id)
        )
        if not is_admin:
            stmt = stmt.where(
                or_(
                    Application.student_id == requester_id,
                    Application.teacher_id == requester_id,
                    Application.admin_id == requester_id,
                )
            )
        stmt = (
            stmt.order_by(Process.created_at.desc(), Process.process_id.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await self._db.execute(stmt)
        return list(result.all())

    async def get_current_states(
        self, processes: list[Process]
    ) -> dict[int, ProcessState]:
        if not processes:
            return {}

        process_ids = [process.process_id for process in processes]
        ranked_trajectories = (
            select(
                Trajectory.process_id.label("process_id"),
                Trajectory.process_state_id.label("process_state_id"),
                func.row_number()
                .over(
                    partition_by=Trajectory.process_id,
                    order_by=Trajectory.position_number.desc(),
                )
                .label("position"),
            )
            .where(Trajectory.process_id.in_(process_ids))
            .subquery()
        )
        latest_result = await self._db.execute(
            select(
                ranked_trajectories.c.process_id,
                ranked_trajectories.c.process_state_id,
            ).where(ranked_trajectories.c.position == 1)
        )
        process_state_ids = {
            process_id: process_state_id
            for process_id, process_state_id in latest_result.all()
        }

        pending_processes = [
            process for process in processes if process.process_id not in process_state_ids
        ]
        if pending_processes:
            type_process_ids = {
                process.type_process_id for process in pending_processes
            }
            initial_result = await self._db.execute(
                select(ProcessState.type_process_id, ProcessState.process_state_id)
                .where(
                    ProcessState.type_process_id.in_(type_process_ids),
                    ProcessState.beginning_flag.is_(True),
                )
                .order_by(ProcessState.process_state_id)
            )
            initial_states: dict[int, list[int]] = {}
            for type_process_id, process_state_id in initial_result.all():
                initial_states.setdefault(type_process_id, []).append(process_state_id)

            for process in pending_processes:
                matching_initials = initial_states.get(process.type_process_id, [])
                if len(matching_initials) == 1:
                    process_state_ids[process.process_id] = matching_initials[0]

        if not process_state_ids:
            return {}

        states_result = await self._db.execute(
            select(ProcessState)
            .options(selectinload(ProcessState.state))
            .where(ProcessState.process_state_id.in_(set(process_state_ids.values())))
        )
        states_by_id = {
            state.process_state_id: state for state in states_result.scalars().all()
        }
        return {
            process_id: states_by_id[state_id]
            for process_id, state_id in process_state_ids.items()
            if state_id in states_by_id
        }

    async def get_application(
        self, application_id: int
    ) -> Optional[Application]:
        result = await self._db.execute(
            select(Application).where(Application.application_id == application_id)
        )
        return result.scalar_one_or_none()

    async def get_type_process(
        self, type_process_id: int
    ) -> Optional[TypeProcess]:
        result = await self._db.execute(
            select(TypeProcess).where(TypeProcess.type_process_id == type_process_id)
        )
        return result.scalar_one_or_none()

    async def get_states(self, type_process_id: int) -> list[ProcessState]:
        result = await self._db.execute(
            select(ProcessState)
            .options(selectinload(ProcessState.state))
            .where(ProcessState.type_process_id == type_process_id)
            .order_by(ProcessState.process_state_id)
        )
        return list(result.scalars().all())

    async def get_latest_trajectory(self, process_id: int) -> Optional[Trajectory]:
        result = await self._db.execute(
            select(Trajectory)
            .options(
                selectinload(Trajectory.process_state).selectinload(
                    ProcessState.state
                )
            )
            .where(Trajectory.process_id == process_id)
            .order_by(Trajectory.position_number.desc())
            .limit(1)
        )
        return result.scalar_one_or_none()

    async def get_trajectory(
        self, process_id: int
    ) -> list[tuple[Trajectory, TypeState, TypeDecision, Person]]:
        result = await self._db.execute(
            select(Trajectory, TypeState, TypeDecision, Person)
            .join(
                ProcessState,
                ProcessState.process_state_id == Trajectory.process_state_id,
            )
            .join(TypeState, TypeState.state_id == ProcessState.state_id)
            .join(TypeDecision, TypeDecision.decision_id == Trajectory.decision_id)
            .join(Person, Person.person_id == Trajectory.person_id)
            .where(Trajectory.process_id == process_id)
            .order_by(Trajectory.position_number)
        )
        return list(result.all())

    async def get_available_decisions(
        self, process_state_id: int, role_ids: set[int]
    ) -> list[TypeDecision]:
        if not role_ids:
            return []
        result = await self._db.execute(
            select(TypeDecision)
            .join(
                DecisionProcessState,
                DecisionProcessState.decision_id == TypeDecision.decision_id,
            )
            .join(
                RoleProcessState,
                RoleProcessState.process_state_id
                == DecisionProcessState.process_state_id,
            )
            .where(
                DecisionProcessState.process_state_id == process_state_id,
                RoleProcessState.role_id.in_(role_ids),
            )
            .distinct()
            .order_by(TypeDecision.decision_id)
        )
        return list(result.scalars().all())

    async def has_decision(self, process_state_id: int, decision_id: int) -> bool:
        result = await self._db.execute(
            select(DecisionProcessState.process_state_id).where(
                DecisionProcessState.process_state_id == process_state_id,
                DecisionProcessState.decision_id == decision_id,
            )
        )
        return result.scalar_one_or_none() is not None

    async def get_decision(self, decision_id: int) -> Optional[TypeDecision]:
        result = await self._db.execute(
            select(TypeDecision).where(TypeDecision.decision_id == decision_id)
        )
        return result.scalar_one_or_none()

    async def get_person_name(self, person_id: int) -> Optional[str]:
        result = await self._db.execute(
            select(Person.full_name).where(Person.person_id == person_id)
        )
        return result.scalar_one_or_none()

    async def get_allowed_role_ids(self, process_state_id: int) -> set[int]:
        result = await self._db.execute(
            select(RoleProcessState.role_id).where(
                RoleProcessState.process_state_id == process_state_id
            )
        )
        return set(result.scalars().all())

    async def get_person_role_ids(self, person_id: int) -> set[int]:
        result = await self._db.execute(
            select(PersonRole.role_id).where(PersonRole.person_id == person_id)
        )
        return set(result.scalars().all())

    async def get_formula_predicates(
        self, func_id: int, decision_id: int
    ) -> list[tuple[Formula, Predicat]]:
        result = await self._db.execute(
            select(Formula, Predicat)
            .join(Predicat, Predicat.predicate_id == Formula.predicate_id)
            .where(
                Formula.func_id == func_id,
                Predicat.decision_id == decision_id,
            )
            .order_by(Formula.num_dis, Formula.num_con)
        )
        return list(result.all())

    async def get_function_predicates(
        self, func_id: int
    ) -> list[tuple[Formula, Predicat]]:
        result = await self._db.execute(
            select(Formula, Predicat)
            .join(Predicat, Predicat.predicate_id == Formula.predicate_id)
            .where(Formula.func_id == func_id)
            .order_by(Formula.num_dis, Formula.num_con)
        )
        return list(result.all())

    async def get_states_by_type_and_state_ids(
        self, type_process_id: int, state_ids: set[int]
    ) -> list[ProcessState]:
        if not state_ids:
            return []
        result = await self._db.execute(
            select(ProcessState)
            .options(selectinload(ProcessState.state))
            .where(
                ProcessState.type_process_id == type_process_id,
                ProcessState.state_id.in_(state_ids),
            )
            .order_by(ProcessState.process_state_id)
        )
        return list(result.scalars().all())

    async def create(
        self, type_process_id: int, application_id: int, created_at: datetime
    ) -> Process:
        process = Process(
            type_process_id=type_process_id,
            application_id=application_id,
            created_at=created_at,
        )
        self._db.add(process)
        await self._db.flush()
        return process

    async def create_trajectory(
        self,
        process_id: int,
        process_state_id: int,
        decision_id: int,
        person_id: int,
        position_number: int,
        entered_at: datetime,
        decision_time: datetime,
    ) -> Trajectory:
        trajectory = Trajectory(
            process_id=process_id,
            process_state_id=process_state_id,
            decision_id=decision_id,
            person_id=person_id,
            position_number=position_number,
            entered_at=entered_at,
            decision_time=decision_time,
        )
        self._db.add(trajectory)
        await self._db.flush()
        return trajectory
