import random
from datetime import datetime
from decimal import Decimal

from interface.account_repository_interface import AccountRepositoryInterface
from interface.balance_repository_interface import BalanceRepositoryInterface
from interface.condition_repository_interface import ConditionRepositoryInterface
from interface.transaction_repository_interface import TransactionRepositoryInterface
from model.account import Account, Role
from model.balance import Balance
from model.condition import Condition
from model.credentials import Credentials
from model.jwt_token import JWTToken
from model.transaction import Transaction
from service.jwt_service import JWTService
from service.password_hasher import PasswordHasher
from usecase.email_validator import EmailValidator
from usecase.password_validator import PasswordValidator


class RegisterAccountUseCase:
    def __init__(
            self,
            account_repository: AccountRepositoryInterface,
            balance_repository: BalanceRepositoryInterface,
            condition_repository: ConditionRepositoryInterface,
            transaction_repository: TransactionRepositoryInterface,
            password_hasher: PasswordHasher,
            jwt_service: JWTService
    ):
        self._accounts = account_repository
        self._balances = balance_repository
        self._conditions = condition_repository
        self._transactions = transaction_repository
        self._hasher = password_hasher
        self._jwt_service = jwt_service
        self._email_validator = EmailValidator()
        self._password_validator = PasswordValidator()

    def execute(self, credentials: Credentials) -> JWTToken:
        self._email_validator.validate(credentials.email)
        self._password_validator.validate(credentials.password)
        if self._accounts.get_by_email(credentials.email):
            raise ValueError("User already exists")
        account = Account(
            name=credentials.email.split('@')[0],
            email=credentials.email,
            role=Role.USER,
            creation_date=datetime.now(),
        )
        hashed_password = self._hasher.hash(credentials.password)
        self._accounts.add_account(account, hashed_password)

        created_account = self._accounts.get_by_email(credentials.email)

        self._create_initial_balance_and_conditions(created_account.id, credentials.email)

        token_data = {
            "sub": str(created_account.id),
            "email": created_account.email,
            "role": created_account.role.name
        }

        token, expires_at = self._jwt_service.create_access_token(token_data)

        return JWTToken(token=token, expires_at=expires_at, user_id=created_account.id)

    def _create_initial_balance_and_conditions(self, user_id: int, email: str) -> None:
        initial_balance = self._calculate_initial_balance()
        conditions = self._generate_user_conditions()

        balance = Balance(owner_id=user_id, amount=initial_balance)
        balance_id = self._balances.add_balance(balance)

        initial_transaction = Transaction(
            amount=initial_balance,
            balance_id=balance_id,
            task_id=None,
            timestamp=datetime.now()
        )
        self._transactions.add_transaction(initial_transaction)

        user_condition = Condition(
            user_id=user_id,
            cost_per_request=conditions["cost_per_request"],
            max_request_count_per_month=conditions["max_requests"]
        )
        self._conditions.add_condition(user_condition)

    def _calculate_initial_balance(self) -> Decimal:
        balance_options = [
            Decimal("25.00"),
            Decimal("50.00"),
            Decimal("100.00"),
            Decimal("200.00"),
            Decimal("500.00")
        ]
        return random.choice(balance_options)

    def _generate_user_conditions(self) -> dict:
        cost_per_request = Decimal(str(round(random.uniform(0.10, 15.00), 2)))
        max_requests = random.randint(50, 2000)

        return {
            "cost_per_request": cost_per_request,
            "max_requests": max_requests
        }
