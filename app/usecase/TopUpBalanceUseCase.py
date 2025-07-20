from decimal import Decimal

from app.data.BalanceStorage import BalanceStorage


class TopUpBalanceUseCase:

    def __init__(self, balance_storage: BalanceStorage):
        self.balance_storage = balance_storage

    def execute(self, amount: Decimal, user_id: str):
        balance = self.balance_storage.retrieve(user_id)
        balance.amount += amount
        self.balance_storage.save(new_balance=balance)
