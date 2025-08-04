from adapter.model.base import Base
from sqlalchemy import Integer, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column


class RecognitionHistoryItemTable(Base):
    __tablename__ = "recognition_history_item"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("account.id"), nullable=False)
    transaction_id: Mapped[int] = mapped_column(ForeignKey("transaction.id"), nullable=False)
    execution_time_ms: Mapped[int] = mapped_column(Integer, nullable=False)
    task_json: Mapped[str] = mapped_column(Text, nullable=False)
