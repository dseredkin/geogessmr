from app.data.BalanceStorage import BalanceStorage
from app.model.Balance import Balance


# Локальное хранилище для баланса, пока не реализовали настоящий Storage
class LocalBalanceStorage(BalanceStorage):
    def save(self, new_balance: Balance):
        pass

    def retrieve(self, user_id: str) -> Balance:
        pass
