from datetime import datetime
from decimal import Decimal

import pytest
from model.account import Account, Role
from model.balance import Balance
from model.transaction import Transaction
from settings import Settings
from usecase.initialize_demo_data_use_case import InitializeDemoDataUseCase


class TestInitializeDemoDataUseCase:

    @pytest.fixture
    def settings(self):
        settings = Settings()
        settings.default_admin_password = "admin123"
        settings.default_user_password = "user123"
        return settings

    @pytest.fixture
    def initialize_use_case(self, account_repository, balance_repository, condition_repository,
                            transaction_repository, password_hasher, settings):
        return InitializeDemoDataUseCase(
            account_repo=account_repository,
            balance_repo=balance_repository,
            condition_repo=condition_repository,
            transaction_repo=transaction_repository,
            password_hasher=password_hasher,
            settings=settings
        )

    def test_successful_initialization(self, initialize_use_case, account_repository):
        initialize_use_case.execute()

        admin_account = account_repository.get_by_email("admin@mail.com")
        user_account = account_repository.get_by_email("demo@mail.com")

        assert admin_account is not None
        assert admin_account.name == "Admin User"
        assert admin_account.role == Role.ADMIN

        assert user_account is not None
        assert user_account.name == "Demo User"
        assert user_account.role == Role.USER

    def test_balance_creation_for_accounts(self, initialize_use_case, account_repository, balance_repository):
        initialize_use_case.execute()

        admin_account = account_repository.get_by_email("admin@mail.com")
        user_account = account_repository.get_by_email("demo@mail.com")

        admin_balance = balance_repository.get_by_owner_id(admin_account.id)
        user_balance = balance_repository.get_by_owner_id(user_account.id)

        assert admin_balance is not None
        assert admin_balance.amount == Decimal("1000.00")

        assert user_balance is not None
        assert user_balance.amount == Decimal("100.00")

    def test_transaction_creation_for_balances(self, initialize_use_case, account_repository, balance_repository,
                                               transaction_repository):
        initialize_use_case.execute()

        admin_account = account_repository.get_by_email("admin@mail.com")
        user_account = account_repository.get_by_email("demo@mail.com")

        admin_balance = balance_repository.get_by_owner_id(admin_account.id)
        user_balance = balance_repository.get_by_owner_id(user_account.id)

        admin_transactions = transaction_repository.get_by_balance_id(admin_balance.id)
        user_transactions = transaction_repository.get_by_balance_id(user_balance.id)

        assert len(admin_transactions) == 1
        assert admin_transactions[0].amount == Decimal("1000.00")

        assert len(user_transactions) == 1
        assert user_transactions[0].amount == Decimal("100.00")

    def test_idempotent_execution(self, initialize_use_case, account_repository):
        initialize_use_case.execute()
        first_admin = account_repository.get_by_email("admin@mail.com")
        first_user = account_repository.get_by_email("demo@mail.com")

        initialize_use_case.execute()
        second_admin = account_repository.get_by_email("admin@mail.com")
        second_user = account_repository.get_by_email("demo@mail.com")

        assert first_admin.id == second_admin.id
        assert first_user.id == second_user.id

    def test_password_hashing_for_accounts(self, initialize_use_case, password_hasher, account_repository):
        initialize_use_case.execute()

        admin_account = account_repository.get_by_email("admin@mail.com")
        user_account = account_repository.get_by_email("demo@mail.com")

        admin_hashed_password = account_repository.get_hashed_password("admin@mail.com")
        user_hashed_password = account_repository.get_hashed_password("demo@mail.com")

        assert admin_hashed_password != "admin123"
        assert user_hashed_password != "user123"

        assert password_hasher.verify("admin123", admin_hashed_password)
        assert password_hasher.verify("user123", user_hashed_password)

    def test_account_creation_dates(self, initialize_use_case, account_repository):
        before_execution = datetime.now()
        initialize_use_case.execute()
        after_execution = datetime.now()

        admin_account = account_repository.get_by_email("admin@mail.com")
        user_account = account_repository.get_by_email("demo@mail.com")

        assert before_execution <= admin_account.creation_date <= after_execution
        assert before_execution <= user_account.creation_date <= after_execution

    def test_transaction_timestamps(self, initialize_use_case, account_repository, balance_repository,
                                    transaction_repository):
        before_execution = datetime.now()
        initialize_use_case.execute()
        after_execution = datetime.now()

        admin_account = account_repository.get_by_email("admin@mail.com")
        user_account = account_repository.get_by_email("demo@mail.com")

        admin_balance = balance_repository.get_by_owner_id(admin_account.id)
        user_balance = balance_repository.get_by_owner_id(user_account.id)

        admin_transactions = transaction_repository.get_by_balance_id(admin_balance.id)
        user_transactions = transaction_repository.get_by_balance_id(user_balance.id)

        assert before_execution <= admin_transactions[0].timestamp <= after_execution
        assert before_execution <= user_transactions[0].timestamp <= after_execution
