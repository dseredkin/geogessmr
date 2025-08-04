from dataclasses import dataclass

from model.ml_task import MLTask, TaskStatus


@dataclass(frozen=True)
class RecognitionHistoryItem:
    user_id: int
    task: MLTask
    transaction_id: str
    # Будем использовать timeit или какой-то другой механизм, чтобы замерять скорость работы
    execution_time_ms: int
    id: int | None = None

    @property
    def is_successful(self) -> bool:
        return self.task.status is TaskStatus.SUCCEEDED
