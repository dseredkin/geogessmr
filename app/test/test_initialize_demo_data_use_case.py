from datetime import datetime, timedelta
from decimal import Decimal

from model.account import Role
from settings import Settings
from usecase.initialize_demo_data_use_case import InitializeDemoDataUseCase


class TestInitializeDemoDataUseCase:

    def test_admin_account_creation(self, initialize_use_case, account_repository):
        initialize_use_case.execute()

        admin_account = account_repository.get_by_email("admin@mail.com")
        assert admin_account is not None

    def test_admin_account_name(self, initialize_use_case, account_repository):
        initialize_use_case.execute()

        admin_account = account_repository.get_by_email("admin@mail.com")
        assert admin_account.name == "Admin User"

    def test_admin_account_role(self, initialize_use_case, account_repository):
        initialize_use_case.execute()

        admin_account = account_repository.get_by_email("admin@mail.com")
        assert admin_account.role == Role.ADMIN

    def test_user_account_creation(self, initialize_use_case, account_repository):
        initialize_use_case.execute()

        user_account = account_repository.get_by_email("demo@mail.com")
        assert user_account is not None

    def test_user_account_name(self, initialize_use_case, account_repository):
        initialize_use_case.execute()

        user_account = account_repository.get_by_email("demo@mail.com")
        assert user_account.name == "Demo User"

    def test_user_account_role(self, initialize_use_case, account_repository):
        initialize_use_case.execute()

        user_account = account_repository.get_by_email("demo@mail.com")
        assert user_account.role == Role.USER

    def test_admin_balance_creation(self, initialize_use_case, account_repository, balance_repository):
        initialize_use_case.execute()

        admin_account = account_repository.get_by_email("admin@mail.com")
        admin_balance = balance_repository.get_by_owner_id(admin_account.id)
        assert admin_balance is not None

    def test_admin_balance_amount(self, initialize_use_case, account_repository, balance_repository):
        initialize_use_case.execute()

        admin_account = account_repository.get_by_email("admin@mail.com")
        admin_balance = balance_repository.get_by_owner_id(admin_account.id)
        assert admin_balance.amount == Decimal("1000.00")

    def test_user_balance_creation(self, initialize_use_case, account_repository, balance_repository):
        initialize_use_case.execute()

        user_account = account_repository.get_by_email("demo@mail.com")
        user_balance = balance_repository.get_by_owner_id(user_account.id)
        assert user_balance is not None

    def test_user_balance_amount(self, initialize_use_case, account_repository, balance_repository):
        initialize_use_case.execute()

        user_account = account_repository.get_by_email("demo@mail.com")
        user_balance = balance_repository.get_by_owner_id(user_account.id)
        assert user_balance.amount == Decimal("100.00")

    def test_admin_transaction_count(self, initialize_use_case, account_repository, balance_repository,
                                     transaction_repository):
        initialize_use_case.execute()

        admin_account = account_repository.get_by_email("admin@mail.com")
        admin_balance = balance_repository.get_by_owner_id(admin_account.id)
        admin_transactions = transaction_repository.get_by_balance_id(admin_balance.id)
        assert len(admin_transactions) == 1

    def test_admin_transaction_amount(self, initialize_use_case, account_repository, balance_repository,
                                      transaction_repository):
        initialize_use_case.execute()

        admin_account = account_repository.get_by_email("admin@mail.com")
        admin_balance = balance_repository.get_by_owner_id(admin_account.id)
        admin_transactions = transaction_repository.get_by_balance_id(admin_balance.id)
        assert admin_transactions[0].amount == Decimal("1000.00")

    def test_user_transaction_count(self, initialize_use_case, account_repository, balance_repository,
                                    transaction_repository):
        initialize_use_case.execute()

        user_account = account_repository.get_by_email("demo@mail.com")
        user_balance = balance_repository.get_by_owner_id(user_account.id)
        user_transactions = transaction_repository.get_by_balance_id(user_balance.id)
        assert len(user_transactions) == 1

    def test_user_transaction_amount(self, initialize_use_case, account_repository, balance_repository,
                                     transaction_repository):
        initialize_use_case.execute()

        user_account = account_repository.get_by_email("demo@mail.com")
        user_balance = balance_repository.get_by_owner_id(user_account.id)
        user_transactions = transaction_repository.get_by_balance_id(user_balance.id)
        assert user_transactions[0].amount == Decimal("100.00")

    def test_idempotent_execution_admin_id(self, initialize_use_case, account_repository):
        initialize_use_case.execute()
        first_admin = account_repository.get_by_email("admin@mail.com")

        initialize_use_case.execute()
        second_admin = account_repository.get_by_email("admin@mail.com")

        assert first_admin.id == second_admin.id

    def test_idempotent_execution_user_id(self, initialize_use_case, account_repository):
        initialize_use_case.execute()
        first_user = account_repository.get_by_email("demo@mail.com")

        initialize_use_case.execute()
        second_user = account_repository.get_by_email("demo@mail.com")

        assert first_user.id == second_user.id

    def test_admin_password_hashing(self, initialize_use_case, session):
        from adapter.model.account_table import AccountTable
        initialize_use_case.execute()

        admin_account_table = session.query(AccountTable).filter_by(email="admin@mail.com").first()
        assert admin_account_table.hashed_password != "admin123"

    def test_user_password_hashing(self, initialize_use_case, session):
        from adapter.model.account_table import AccountTable
        initialize_use_case.execute()

        user_account_table = session.query(AccountTable).filter_by(email="demo@mail.com").first()
        assert user_account_table.hashed_password != "user123"

    def test_admin_password_verification(self, initialize_use_case, session, password_hasher):
        from adapter.model.account_table import AccountTable
        initialize_use_case.execute()

        admin_account_table = session.query(AccountTable).filter_by(email="admin@mail.com").first()
        assert password_hasher.verify("admin123", admin_account_table.hashed_password)

    def test_user_password_verification(self, initialize_use_case, session, password_hasher):
        from adapter.model.account_table import AccountTable
        initialize_use_case.execute()

        user_account_table = session.query(AccountTable).filter_by(email="demo@mail.com").first()
        assert password_hasher.verify("user123", user_account_table.hashed_password)

    def test_admin_creation_timestamp(self, initialize_use_case, account_repository):
        before_execution = datetime.now()
        initialize_use_case.execute()
        after_execution = datetime.now() + timedelta(seconds=1)

        admin_account = account_repository.get_by_email("admin@mail.com")
        assert before_execution <= admin_account.creation_date <= after_execution

    def test_user_creation_timestamp(self, initialize_use_case, account_repository):
        before_execution = datetime.now()
        initialize_use_case.execute()
        after_execution = datetime.now() + timedelta(seconds=1)

        user_account = account_repository.get_by_email("demo@mail.com")
        assert before_execution <= user_account.creation_date <= after_execution

    def test_admin_transaction_timestamp(self, initialize_use_case, account_repository, balance_repository,
                                         transaction_repository):
        before_execution = datetime.now()
        initialize_use_case.execute()
        after_execution = datetime.now() + timedelta(seconds=1)

        admin_account = account_repository.get_by_email("admin@mail.com")
        admin_balance = balance_repository.get_by_owner_id(admin_account.id)
        admin_transactions = transaction_repository.get_by_balance_id(admin_balance.id)
        assert before_execution <= admin_transactions[0].timestamp <= after_execution

    def test_user_transaction_timestamp(self, initialize_use_case, account_repository, balance_repository,
                                        transaction_repository):
        before_execution = datetime.now()
        initialize_use_case.execute()
        after_execution = datetime.now() + timedelta(seconds=1)

        user_account = account_repository.get_by_email("demo@mail.com")
        user_balance = balance_repository.get_by_owner_id(user_account.id)
        user_transactions = transaction_repository.get_by_balance_id(user_balance.id)
        assert before_execution <= user_transactions[0].timestamp <= after_execution
