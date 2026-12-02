from typing import List

from sqlalchemy import BigInteger, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import PersonConsts
from app.models.base import Base


class Person(Base):
    __tablename__ = "person"

    person_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    full_name: Mapped[str] = mapped_column(String(PersonConsts.FULL_NAME_LENGTH), nullable=False)
    email: Mapped[str] = mapped_column(String(PersonConsts.EMAIL_LENGTH), nullable=False)
    phone: Mapped[str] = mapped_column(String(PersonConsts.PHONE_LENGTH), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(PersonConsts.PASSWORD_HASH_LENGTH), nullable=False)
    specialization: Mapped[str] = mapped_column(String(PersonConsts.SPECIALIZATION_LENGTH), nullable=False)

    person_roles: Mapped[List["PersonRole"]] = relationship(back_populates="person", cascade="all, delete-orphan")
    
    student_applications: Mapped[List["Application"]] = relationship(
        foreign_keys="[Application.student_id]", back_populates="student"
    )
    teacher_applications: Mapped[List["Application"]] = relationship(
        foreign_keys="[Application.teacher_id]", back_populates="teacher"
    )
    admin_applications: Mapped[List["Application"]] = relationship(
        foreign_keys="[Application.admin_id]", back_populates="admin"
    )
    
    trajectories: Mapped[List["Trajectory"]] = relationship(back_populates="person")
