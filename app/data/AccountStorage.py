from abc import ABC, abstractmethod

from app.model.Account import Account


class AccountStorage(ABC):
    @abstractmethod
    def create(self, account: Account) -> str:
        pass

    @abstractmethod
    def save(self, new_balance: Account) -> None:
        pass

    @abstractmethod
    def retrieve(self, user_id: str) -> Account:
        pass

    @abstractmethod
    def find_by_email(self, email: str) -> Account | None:
        pass
