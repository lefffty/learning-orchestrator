from typing import List

from sqlalchemy import BigInteger, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import RoleConsts
from app.models.base import Base


class Role(Base):
    __tablename__ = "role"

    role_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    name: Mapped[str] = mapped_column(String(RoleConsts.NAME_LENGTH), nullable=False)

    person_roles: Mapped[List["PersonRole"]] = relationship(back_populates="role", cascade="all, delete-orphan")
    role_process_states: Mapped[List["RoleProcessState"]] = relationship(back_populates="role", cascade="all, delete-orphan")
