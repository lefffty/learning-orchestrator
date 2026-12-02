from typing import List

from sqlalchemy import BigInteger, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import TypeDecisionConsts
from app.models.base import Base


class TypeDecision(Base):
    __tablename__ = "type_decision"

    decision_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    name: Mapped[str] = mapped_column(String(TypeDecisionConsts.NAME_LENGTH), nullable=False)
    short_name: Mapped[str] = mapped_column(String(TypeDecisionConsts.SHORT_NAME_LENGTH), nullable=False)

    decision_process_states: Mapped[List["DecisionProcessState"]] = relationship(back_populates="decision", cascade="all, delete-orphan")
    trajectories: Mapped[List["Trajectory"]] = relationship(back_populates="decision")
    predicats: Mapped[List["Predicat"]] = relationship(back_populates="decision")
