from abc import abstractmethod, ABC

from app.model.Transaction import Transaction
from app.model.TransactionHistory import TransactionHistory


class TransactionStorage(ABC):
    @abstractmethod
    def save(self, transaction: Transaction):
        pass

    @abstractmethod
    def get_transaction_history(self, balance_id: str) -> TransactionHistory:
        pass
