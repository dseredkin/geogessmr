from datetime import datetime
from decimal import Decimal
from typing import Optional

from interface.account_repository_interface import AccountRepositoryInterface
from interface.balance_repository_interface import BalanceRepositoryInterface
from interface.condition_repository_interface import ConditionRepositoryInterface
from interface.transaction_repository_interface import TransactionRepositoryInterface
from model.account import Account, Role
from model.balance import Balance
from model.condition import Condition
from model.transaction import Transaction
from service.password_hasher import PasswordHasher
from settings import Settings


class InitializeDemoDataUseCase:
    def __init__(
            self,
            account_repo: AccountRepositoryInterface,
            balance_repo: BalanceRepositoryInterface,
            condition_repo: ConditionRepositoryInterface,
            transaction_repo: TransactionRepositoryInterface,
            password_hasher: PasswordHasher,
            settings: Settings,
    ):
        self.account_repo = account_repo
        self.balance_repo = balance_repo
        self.condition_repo = condition_repo
        self.transaction_repo = transaction_repo
        self.password_hasher = password_hasher
        self.settings = settings

    def _ensure_account(self, name: str, email: str, role: Role, raw_password: str) -> Optional[Account]:
        if self.account_repo.exists(email):
            return self.account_repo.get_by_email(email)

        acc = Account(
            name=name,
            email=email,
            role=role,
            creation_date=datetime.now(),
        )
        self.account_repo.add_account(acc, self.password_hasher.hash(raw_password))
        return self.account_repo.get_by_email(email)

    def execute(self) -> None:
        admin = self._ensure_account(
            name="Admin User",
            email="admin@mail.com",
            role=Role.ADMIN,
            raw_password=self.settings.default_admin_password,
        )
        user = self._ensure_account(
            name="Demo User",
            email="demo@mail.com",
            role=Role.USER,
            raw_password=self.settings.default_user_password,
        )
        if admin is None or user is None:
            return

        admin_balance_id = self.balance_repo.add_balance(Balance(owner_id=admin.id, amount=Decimal("1000.00")))
        user_balance_id = self.balance_repo.add_balance(Balance(owner_id=user.id, amount=Decimal("100.00")))
        if admin_balance_id is None or user_balance_id is None:
            return

        now = datetime.now()
        self.transaction_repo.add_transaction(Transaction(
            amount=Decimal("1000.00"),
            balance_id=admin_balance_id,
            task_id=None,
            timestamp=now,
        ))
        self.transaction_repo.add_transaction(Transaction(
            amount=Decimal("100.00"),
            balance_id=user_balance_id,
            task_id=None,
            timestamp=now,
        ))

        if not self.condition_repo.get_by_user_id(admin.id):
            admin_condition = Condition(user_id=admin.id, cost_per_request=Decimal("0.50"),
                                        max_request_count_per_month=1000)
            self.condition_repo.add_condition(admin_condition)

        if not self.condition_repo.get_by_user_id(user.id):
            user_condition = Condition(user_id=user.id, cost_per_request=Decimal("1.00"),
                                       max_request_count_per_month=100)
            self.condition_repo.add_condition(user_condition)
