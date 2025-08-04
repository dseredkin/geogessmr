from abc import ABC, abstractmethod
from typing import Optional, List

from model.recognition_history_item import RecognitionHistoryItem


class RecognitionHistoryItemRepositoryInterface(ABC):
    @abstractmethod
    def add_item(self, item: RecognitionHistoryItem) -> int:
        pass

    @abstractmethod
    def get_by_id(self, item_id: int) -> Optional[RecognitionHistoryItem]:
        pass

    @abstractmethod
    def get_by_user_id(self, user_id: int) -> List[RecognitionHistoryItem]:
        pass

    @abstractmethod
    def get_by_transaction_id(self, transaction_id: int) -> Optional[RecognitionHistoryItem]:
        pass

    @abstractmethod
    def exists(self, item_id: int) -> bool:
        pass
