from sqlalchemy import BigInteger, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Formula(Base):
    __tablename__ = "formula"

    func_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("funct.func_id"), primary_key=True)
    num_dis: Mapped[int] = mapped_column(Integer, primary_key=True)
    num_con: Mapped[int] = mapped_column(Integer, primary_key=True)
    predicate_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("predicat.predicate_id"), primary_key=True)

    func: Mapped["Funct"] = relationship(back_populates="formulas")
    predicate: Mapped["Predicat"] = relationship(back_populates="formulas")
