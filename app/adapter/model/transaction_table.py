from datetime import datetime
from decimal import Decimal

from adapter.model.base import Base
from sqlalchemy import Integer, Numeric, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column


class TransactionTable(Base):
    __tablename__ = "transaction"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(10, 2, asdecimal=True), nullable=False)
    balance_id: Mapped[int] = mapped_column(ForeignKey("balance.id"), nullable=False)
    task_id: Mapped[int | None] = mapped_column(ForeignKey("ml_task.id"), nullable=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, nullable=False)
