from abc import ABC, abstractmethod
from typing import Optional

from model.account import Account


class AccountRepositoryInterface(ABC):
    @abstractmethod
    def add_account(self, account: Account, hashed_password: str) -> int:
        pass

    @abstractmethod
    def get_by_email(self, email: str) -> Optional[Account]:
        pass

    @abstractmethod
    def get_by_id(self, account_id: int) -> Optional[Account]:
        pass

    @abstractmethod
    def get_hashed_password(self, email: str) -> Optional[str]:
        pass

    @abstractmethod
    def exists(self, email: str) -> bool:
        pass
