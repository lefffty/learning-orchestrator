from typing import List

from sqlalchemy import BigInteger, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import TypeStateConsts
from app.models.base import Base


class TypeState(Base):
    __tablename__ = "type_state"

    state_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    name: Mapped[str] = mapped_column(String(TypeStateConsts.NAME_LENGTH), nullable=False)
    short_name: Mapped[str] = mapped_column(String(TypeStateConsts.SHORT_NAME_LENGTH), nullable=False)

    process_states: Mapped[List["ProcessState"]] = relationship(back_populates="state")
    predicats: Mapped[List["Predicat"]] = relationship(back_populates="state")
