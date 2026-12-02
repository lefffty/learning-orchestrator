from sqlalchemy import BigInteger, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class DecisionProcessState(Base):
    __tablename__ = "decision_process_state"

    process_state_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("process_state.process_state_id"), primary_key=True)
    decision_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("type_decision.decision_id"), primary_key=True)

    process_state: Mapped["ProcessState"] = relationship(back_populates="decision_process_states")
    decision: Mapped["TypeDecision"] = relationship(back_populates="decision_process_states")
