from typing import List

from sqlalchemy import BigInteger, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import PredicatConsts
from app.models.base import Base


class Predicat(Base):
    __tablename__ = "predicat"

    predicate_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    predicate_type: Mapped[str] = mapped_column(String(PredicatConsts.PREDICATE_TYPE_LENGTH), nullable=False)
    state_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("type_state.state_id"), nullable=False)
    decision_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("type_decision.decision_id"), nullable=False)
    parameter_code: Mapped[str] = mapped_column(String(PredicatConsts.PARAMETER_CODE_LENGTH), nullable=False)
    comparison_operator: Mapped[str] = mapped_column(String(PredicatConsts.COMPARISON_OPERATOR_LENGTH), nullable=False)
    expected_value: Mapped[str] = mapped_column(Text, nullable=False)

    state: Mapped["TypeState"] = relationship(back_populates="predicats")
    decision: Mapped["TypeDecision"] = relationship(back_populates="predicats")
    formulas: Mapped[List["Formula"]] = relationship(back_populates="predicate")
