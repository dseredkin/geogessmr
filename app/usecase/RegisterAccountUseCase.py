from datetime import datetime
from decimal import Decimal

from app.data.AccountStorage import AccountStorage
from app.data.BalanceStorage import BalanceStorage
from app.data.PasswordHasher import PasswordHasher
from app.model.Account import Account, Role
from app.model.Balance import Balance
from app.model.Credentials import Credentials
from app.usecase.CredentialsValidator import CredentialsValidator


class RegisterAccountUseCase:

    def __init__(self, account_storage: AccountStorage, balance_storage: BalanceStorage,
                 password_hasher: PasswordHasher, validators: list[CredentialsValidator]):
        self.__accounts = account_storage
        self.__balances = balance_storage
        self.__hasher = password_hasher
        self.__validators = validators

    def execute(self, credentials: Credentials) -> Account:
        for validator in self.__validators:
            validator.validate(credentials)

        if self.__accounts.find_by_email(credentials.email):
            raise ValueError("Пользователь уже существует")

        account = Account(
            id="123",
            email=credentials.email,
            name="SomeUser",
            hashed_password=self.__hasher.hash(credentials.password),
            role=Role.USER,
            creation_date=datetime.now(),
        )
        self.__accounts.save(account)

        balance = Balance(
            id="123",
            owner_id=account.id,
            amount=Decimal("123")
        )
        self.__balances.save(balance)

        return account
