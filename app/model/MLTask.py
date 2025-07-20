# Фоновая задача, связанная с инференсом ML‑модели
from dataclasses import dataclass
from datetime import datetime
from enum import Enum

from app.adapter.Prediction import Prediction


class TaskStatus(Enum):
    PENDING = 1
    RUNNING = 2
    SUCCEEDED = 3
    FAILED = 4


@dataclass(frozen=True)
class MLTask:
    id: str
    user_id: str
    image_id: str
    model_name: str
    created_at: datetime
    status: TaskStatus
    result: Prediction = None
