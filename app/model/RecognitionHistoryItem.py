from dataclasses import dataclass

from app.model.MLTask import MLTask, TaskStatus


@dataclass(frozen=True)
class RecognitionHistoryItem:
    id: str
    user_id: str
    task: MLTask
    transaction_id: str
    # Будем использовать timeit или какой-то другой механизм, чтобы замерять скорость работы
    execution_time_ms: int

    @property
    def is_successful(self) -> bool:
        return self.task.status is TaskStatus.SUCCEEDED
