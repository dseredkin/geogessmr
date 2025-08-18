from decimal import Decimal

import pytest
from model.balance import Balance
from model.transaction import Transaction
from usecase.withdraw_balance_use_case import WithdrawBalanceUseCase


class TestWithdrawBalanceUseCase:

    def test_successful_withdrawal(self, withdraw_use_case, sample_balance, balance_repository):
        user_id = 1
        withdrawal_amount = Decimal("50.00")
        initial_balance = sample_balance.amount

        withdraw_use_case.execute(withdrawal_amount, user_id)

        updated_balance = balance_repository.get_by_owner_id(user_id)
        expected_balance = initial_balance - withdrawal_amount
        assert updated_balance.amount == expected_balance

    def test_withdrawal_zero_amount_fails(self, withdraw_use_case, sample_balance):
        user_id = 1
        withdrawal_amount = Decimal("0.00")

        with pytest.raises(ValueError, match="Withdrawal amount must be greater than zero"):
            withdraw_use_case.execute(withdrawal_amount, user_id)

    def test_withdrawal_negative_amount_fails(self, withdraw_use_case, sample_balance):
        user_id = 1
        withdrawal_amount = Decimal("-10.00")

        with pytest.raises(ValueError, match="Withdrawal amount must be greater than zero"):
            withdraw_use_case.execute(withdrawal_amount, user_id)

    def test_withdrawal_user_balance_not_found(self, withdraw_use_case):
        user_id = 999
        withdrawal_amount = Decimal("50.00")

        with pytest.raises(ValueError, match="User balance not found"):
            withdraw_use_case.execute(withdrawal_amount, user_id)

    def test_withdrawal_insufficient_funds(self, withdraw_use_case, sample_balance):
        user_id = 1
        withdrawal_amount = Decimal("150.00")

        with pytest.raises(ValueError, match="Insufficient funds"):
            withdraw_use_case.execute(withdrawal_amount, user_id)

    def test_withdrawal_exact_balance_amount(self, withdraw_use_case, sample_balance, balance_repository):
        user_id = 1
        withdrawal_amount = Decimal("100.00")

        withdraw_use_case.execute(withdrawal_amount, user_id)

        updated_balance = balance_repository.get_by_owner_id(user_id)
        assert updated_balance.amount == Decimal("0.00")

    def test_withdrawal_small_amount(self, withdraw_use_case, sample_balance, balance_repository):
        user_id = 1
        withdrawal_amount = Decimal("0.01")
        initial_balance = sample_balance.amount

        withdraw_use_case.execute(withdrawal_amount, user_id)

        updated_balance = balance_repository.get_by_owner_id(user_id)
        expected_balance = initial_balance - withdrawal_amount
        assert updated_balance.amount == expected_balance

    def test_transaction_count_after_withdrawal(self, withdraw_use_case, sample_balance, transaction_repository):
        user_id = 1
        withdrawal_amount = Decimal("25.00")

        withdraw_use_case.execute(withdrawal_amount, user_id)

        transactions = transaction_repository.get_by_balance_id(sample_balance.id)
        assert len(transactions) == 1

    def test_transaction_amount_after_withdrawal(self, withdraw_use_case, sample_balance, transaction_repository):
        user_id = 1
        withdrawal_amount = Decimal("25.00")

        withdraw_use_case.execute(withdrawal_amount, user_id)

        transactions = transaction_repository.get_by_balance_id(sample_balance.id)
        assert transactions[0].amount == -withdrawal_amount

    def test_transaction_task_id_after_withdrawal(self, withdraw_use_case, sample_balance, transaction_repository):
        user_id = 1
        withdrawal_amount = Decimal("25.00")

        withdraw_use_case.execute(withdrawal_amount, user_id)

        transactions = transaction_repository.get_by_balance_id(sample_balance.id)
        assert transactions[0].task_id == 0

    def test_multiple_withdrawals_same_user(self, withdraw_use_case, sample_balance, balance_repository):
        user_id = 1
        first_withdrawal = Decimal("30.00")
        second_withdrawal = Decimal("20.00")

        withdraw_use_case.execute(first_withdrawal, user_id)
        withdraw_use_case.execute(second_withdrawal, user_id)

        updated_balance = balance_repository.get_by_owner_id(user_id)
        expected_balance = Decimal("100.00") - first_withdrawal - second_withdrawal
        assert updated_balance.amount == expected_balance
