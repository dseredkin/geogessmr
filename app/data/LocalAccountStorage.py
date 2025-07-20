from app.data.AccountStorage import AccountStorage
from app.model.Account import Account


# Локальное хранилище для аккаунта, пока не реализовали настоящий Storage
class LocalAccountStorage(AccountStorage):
    # Создаем аккаунт и возвращаем его id
    def create(self, account: Account) -> str:
        pass

    def save(self, account: Account) -> None:
        pass

    def retrieve(self, account_id: str) -> Account:
        pass

    def find_by_email(self, email: str) -> Account | None:
        pass
