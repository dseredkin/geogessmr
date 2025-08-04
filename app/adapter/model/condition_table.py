from decimal import Decimal

from adapter.model.base import Base
from sqlalchemy import Integer, Numeric, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column


class ConditionTable(Base):
    __tablename__ = "condition"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("account.id"), nullable=False, unique=True)
    cost_per_request: Mapped[Decimal] = mapped_column(Numeric(10, 2, asdecimal=True), nullable=False)
    max_request_count_per_month: Mapped[int] = mapped_column(Integer, nullable=False)
