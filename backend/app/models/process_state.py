from typing import List

from sqlalchemy import BigInteger, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class ProcessState(Base):
    __tablename__ = "process_state"

    process_state_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    type_process_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("type_process.type_process_id"), nullable=False)
    state_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("type_state.state_id"), nullable=False)
    func_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("funct.func_id"), nullable=False)
    beginning_flag: Mapped[bool] = mapped_column(Boolean, nullable=False)
    ending_flag: Mapped[bool] = mapped_column(Boolean, nullable=False)

    type_process: Mapped["TypeProcess"] = relationship(back_populates="process_states")
    state: Mapped["TypeState"] = relationship(back_populates="process_states")
    func: Mapped["Funct"] = relationship(back_populates="process_states")
    
    role_process_states: Mapped[List["RoleProcessState"]] = relationship(back_populates="process_state", cascade="all, delete-orphan")
    decision_process_states: Mapped[List["DecisionProcessState"]] = relationship(back_populates="process_state", cascade="all, delete-orphan")
    trajectories: Mapped[List["Trajectory"]] = relationship(back_populates="process_state")
