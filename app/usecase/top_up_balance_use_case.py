from datetime import datetime
from decimal import Decimal

from interface.balance_repository_interface import BalanceRepositoryInterface
from interface.transaction_repository_interface import TransactionRepositoryInterface
from model.balance import Balance
from model.transaction import Transaction, TransactionType


class TopUpBalanceUseCase:

    def __init__(self, balance_repository: BalanceRepositoryInterface,
                 transaction_repository: TransactionRepositoryInterface):
        self._balance_repository = balance_repository
        self._transaction_repository = transaction_repository

    def execute(self, amount: Decimal, user_id: int) -> None:
        if amount <= 0:
            raise ValueError("Top-up amount must be greater than zero")

        balance = self._balance_repository.get_by_owner_id(user_id)
        if not balance:
            new_balance = Balance(owner_id=user_id, amount=amount)
            balance_id = self._balance_repository.add_balance(new_balance)
            balance = Balance(owner_id=user_id, amount=amount, id=balance_id)
        else:
            new_amount = balance.amount + amount
            self._balance_repository.update_amount(balance.id, new_amount)

        transaction = Transaction(
            amount=amount,
            balance_id=balance.id,
            task_id=None,
            timestamp=datetime.now(),
            transaction_type=TransactionType.CREDIT,
        )
        self._transaction_repository.add_transaction(transaction)
