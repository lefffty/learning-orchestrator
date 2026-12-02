from datetime import datetime
from typing import List

from sqlalchemy import BigInteger, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Process(Base):
    __tablename__ = "process"

    process_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    type_process_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("type_process.type_process_id"), nullable=False)
    application_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("application.application_id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    type_process: Mapped["TypeProcess"] = relationship(back_populates="processes")
    application: Mapped["Application"] = relationship(back_populates="processes")
    trajectories: Mapped[List["Trajectory"]] = relationship(back_populates="process")
