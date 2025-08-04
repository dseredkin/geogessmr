from abc import ABC, abstractmethod
from typing import Optional, List

from model.transaction import Transaction


class TransactionRepositoryInterface(ABC):
    @abstractmethod
    def add_transaction(self, tx: Transaction) -> int:
        pass

    @abstractmethod
    def get_by_id(self, transaction_id: int) -> Optional[Transaction]:
        pass

    @abstractmethod
    def get_by_balance_id(self, balance_id: int) -> List[Transaction]:
        pass

    @abstractmethod
    def get_by_task_id(self, task_id: int) -> Optional[Transaction]:
        pass

    @abstractmethod
    def exists(self, transaction_id: int) -> bool:
        pass
