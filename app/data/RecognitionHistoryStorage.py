from abc import ABC, abstractmethod

from app.model.RecognitionHistory import RecognitionHistory
from app.model.RecognitionHistoryItem import RecognitionHistoryItem


class RecognitionHistoryStorage(ABC):
    @abstractmethod
    def save(self, item: RecognitionHistoryItem) -> str:
        pass

    # Получить историю, возможно, с фильтрацией по user id, если надо получить для конкретных пользователей
    @abstractmethod
    def get_history(self, user_ids: list[str]) -> RecognitionHistory:
        pass
