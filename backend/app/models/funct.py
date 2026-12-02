from typing import List

from sqlalchemy import BigInteger, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import FunctConsts
from app.models.base import Base


class Funct(Base):
    __tablename__ = "funct"

    func_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    name: Mapped[str] = mapped_column(String(FunctConsts.NAME_LENGTH), nullable=False)

    process_states: Mapped[List["ProcessState"]] = relationship(back_populates="func")
    formulas: Mapped[List["Formula"]] = relationship(back_populates="func")
