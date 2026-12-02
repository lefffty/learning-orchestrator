from sqlalchemy import BigInteger, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class RoleProcessState(Base):
    __tablename__ = "role_process_state"

    process_state_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("process_state.process_state_id"), primary_key=True)
    role_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("role.role_id"), primary_key=True)

    # Relationships
    process_state: Mapped["ProcessState"] = relationship(back_populates="role_process_states")
    role: Mapped["Role"] = relationship(back_populates="role_process_states")
