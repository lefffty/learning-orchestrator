from sqlalchemy import BigInteger, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class PersonRole(Base):
    __tablename__ = "person_role"

    person_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("person.person_id"), primary_key=True)
    role_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("role.role_id"), primary_key=True)

    person: Mapped["Person"] = relationship(back_populates="person_roles")
    role: Mapped["Role"] = relationship(back_populates="person_roles")
