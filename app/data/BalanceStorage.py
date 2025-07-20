from abc import ABC, abstractmethod

from app.model.Balance import Balance


class BalanceStorage(ABC):
    @abstractmethod
    def save(self, new_balance: Balance) -> None:
        pass

    @abstractmethod
    def retrieve(self, user_id: str) -> Balance:
        pass
