from datetime import datetime

from adapter.model.base import Base
from sqlalchemy import String, DateTime, Integer, Text, ForeignKey
from sqlalchemy.orm import mapped_column, Mapped


class MLTaskTable(Base):
    __tablename__ = "ml_task"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("account.id"), nullable=False)
    image_id: Mapped[str] = mapped_column(String(255), nullable=False)
    model_name: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    status: Mapped[int] = mapped_column(Integer, nullable=False)
    result: Mapped[str | None] = mapped_column(Text)
