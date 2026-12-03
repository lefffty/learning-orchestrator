from datetime import datetime
from typing import Optional

from sqlalchemy import select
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
    ) -> list[tuple[Trajectory, TypeState]]:
        result = await self._db.execute(
            select(Trajectory, TypeState)
            .join(
                ProcessState,
                ProcessState.process_state_id == Trajectory.process_state_id,
            )
            .join(TypeState, TypeState.state_id == ProcessState.state_id)
            .where(Trajectory.process_id == process_id)
            .order_by(Trajectory.position_number)
        )
        return list(result.all())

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
