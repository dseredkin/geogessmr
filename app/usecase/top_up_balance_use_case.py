from decimal import Decimal

from interface.balance_repository_interface import BalanceRepositoryInterface


class TopUpBalanceUseCase:

    def __init__(self, balance_repository: BalanceRepositoryInterface):
        self._balance_repository = balance_repository

    def execute(self, amount: Decimal, user_id: int) -> None:
        if amount <= 0:
            raise ValueError("Сумма пополнения должна быть больше нуля")

        balance = self._balance_repository.get_by_owner_id(user_id)
        if not balance:
            raise ValueError("Баланс пользователя не найден")

        new_amount = balance.amount + amount
        self._balance_repository.update_amount(balance.id, new_amount)
