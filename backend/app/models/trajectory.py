from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Trajectory(Base):
    __tablename__ = "trajectory"

    trajectory_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    process_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("process.process_id"), nullable=False)
    process_state_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("process_state.process_state_id"), nullable=False)
    decision_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("type_decision.decision_id"), nullable=False)
    person_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("person.person_id"), nullable=False)
    position_number: Mapped[int] = mapped_column(Integer, nullable=False)
    entered_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    decision_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    process: Mapped["Process"] = relationship(back_populates="trajectories")
    process_state: Mapped["ProcessState"] = relationship(back_populates="trajectories")
    decision: Mapped["TypeDecision"] = relationship(back_populates="trajectories")
    person: Mapped["Person"] = relationship(back_populates="trajectories")
