from abc import ABC, abstractmethod
from decimal import Decimal
from typing import Optional

from model.balance import Balance


class BalanceRepositoryInterface(ABC):
    @abstractmethod
    def add_balance(self, balance: Balance) -> int | None:
        pass

    @abstractmethod
    def get_by_id(self, balance_id: int) -> Optional[Balance]:
        pass

    @abstractmethod
    def get_by_owner_id(self, owner_id: int) -> Optional[Balance]:
        pass

    @abstractmethod
    def update_amount(self, balance_id: int, new_amount: Decimal) -> None:
        pass

    @abstractmethod
    def exists(self, balance_id: int) -> bool:
        pass
