from decimal import Decimal

import pytest
from adapter.model.balance_table import BalanceTable
from model.balance import Balance
from model.credentials import Credentials
from usecase.register_account_use_case import RegisterAccountUseCase
from usecase.top_up_balance_use_case import TopUpBalanceUseCase


class TestTopUpBalanceUseCase:

    def test_successful_topup_updates_balance_amount(self, topup_use_case, balance_repository):
        initial_amount = Decimal("1000.50")
        topup_amount = Decimal("500.25")

        balance = Balance(owner_id=1, amount=initial_amount)
        balance_id = balance_repository.add_balance(balance)

        topup_use_case.execute(topup_amount, 1)

        updated_balance = balance_repository.get_by_id(balance_id)
        assert updated_balance.amount == initial_amount + topup_amount

    def test_successful_topup_persists_to_database(self, topup_use_case, balance_repository, session):
        initial_amount = Decimal("1000.50")
        topup_amount = Decimal("500.25")

        balance = Balance(owner_id=1, amount=initial_amount)
        balance_id = balance_repository.add_balance(balance)

        topup_use_case.execute(topup_amount, 1)

        db_record = session.get(BalanceTable, balance_id)
        assert db_record.amount == initial_amount + topup_amount

    def test_negative_amount_rejected(self, topup_use_case, balance_repository):
        balance = Balance(owner_id=2, amount=Decimal("100.00"))
        balance_repository.add_balance(balance)

        with pytest.raises(ValueError, match="Top-up amount must be greater than zero"):
            topup_use_case.execute(Decimal("-50.00"), 2)

    def test_zero_amount_rejected(self, topup_use_case, balance_repository):
        balance = Balance(owner_id=3, amount=Decimal("200.00"))
        balance_repository.add_balance(balance)

        with pytest.raises(ValueError, match="Top-up amount must be greater than zero"):
            topup_use_case.execute(Decimal("0.00"), 3)

    def test_nonexistent_user_balance_gets_created(self, topup_use_case, balance_repository):
        user_id = 999
        topup_amount = Decimal("100.00")

        topup_use_case.execute(topup_amount, user_id)

        balance = balance_repository.get_by_owner_id(user_id)
        assert balance is not None

    def test_nonexistent_user_balance_has_correct_amount(self, topup_use_case, balance_repository):
        user_id = 999
        topup_amount = Decimal("100.00")

        topup_use_case.execute(topup_amount, user_id)

        balance = balance_repository.get_by_owner_id(user_id)
        assert balance.amount == topup_amount

    def test_multiple_topups_accumulate(self, topup_use_case, balance_repository, session):
        initial_amount = Decimal("0.00")
        balance = Balance(owner_id=4, amount=initial_amount)
        balance_id = balance_repository.add_balance(balance)

        topup_amounts = [Decimal("100.00"), Decimal("250.50"), Decimal("75.25")]

        for amount in topup_amounts:
            topup_use_case.execute(amount, 4)

        final_balance = balance_repository.get_by_id(balance_id)
        expected_total = sum(topup_amounts)
        assert final_balance.amount == expected_total

    def test_large_amount_topup(self, topup_use_case, balance_repository):
        initial_amount = Decimal("1000000.00")
        topup_amount = Decimal("999999.99")

        balance = Balance(owner_id=5, amount=initial_amount)
        balance_id = balance_repository.add_balance(balance)

        topup_use_case.execute(topup_amount, 5)

        updated_balance = balance_repository.get_by_id(balance_id)
        assert updated_balance.amount == initial_amount + topup_amount

    def test_small_decimal_amounts(self, topup_use_case, balance_repository):
        initial_amount = Decimal("0.01")
        topup_amount = Decimal("0.99")

        balance = Balance(owner_id=6, amount=initial_amount)
        balance_id = balance_repository.add_balance(balance)

        topup_use_case.execute(topup_amount, 6)

        updated_balance = balance_repository.get_by_id(balance_id)
        assert updated_balance.amount == Decimal("1.00")
