from dataclasses import replace
from datetime import datetime
from decimal import Decimal

from app.data.BalanceStorage import BalanceStorage
from app.data.TransactionStorage import TransactionStorage
from app.model.Transaction import Transaction


class WithdrawBalanceUseCase:
    def __init__(self, balance_storage: BalanceStorage, transaction_storage: TransactionStorage):
        self.__balance_storage = balance_storage
        self.__transaction_storage = transaction_storage

    def execute(self, amount: Decimal, user_id: str) -> None:
        balance = self.__balance_storage.retrieve(user_id)
        new_balance = replace(balance, amount=balance.amount - amount)
        self.__balance_storage.save(new_balance=new_balance)

        transaction = Transaction(
            id="123",
            amount=-amount,
            task_id="",
            balance_id=new_balance.id,
            timestamp=datetime.now(),
        )
        self.__transaction_storage.save(transaction)
