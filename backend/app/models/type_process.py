from typing import List

from sqlalchemy import BigInteger, Boolean, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import TypeProcessConsts
from app.models.base import Base


class TypeProcess(Base):
    __tablename__ = "type_process"

    type_process_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    name: Mapped[str] = mapped_column(String(TypeProcessConsts.NAME_LENGTH), nullable=False)
    short_name: Mapped[str] = mapped_column(String(TypeProcessConsts.SHORT_NAME_LENGTH), nullable=False)
    version: Mapped[int] = mapped_column(Integer, nullable=False)
    is_published: Mapped[bool] = mapped_column(Boolean, nullable=False)

    process_states: Mapped[List["ProcessState"]] = relationship(back_populates="type_process")
    processes: Mapped[List["Process"]] = relationship(back_populates="type_process")
