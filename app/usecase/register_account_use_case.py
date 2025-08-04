from datetime import datetime

from interface.account_repository_interface import AccountRepositoryInterface
from model.account import Account, Role
from model.credentials import Credentials
from service.password_hasher import PasswordHasher
from usecase.email_validator import EmailValidator
from usecase.password_validator import PasswordValidator


class RegisterAccountUseCase:
    def __init__(self, account_repository: AccountRepositoryInterface, password_hasher: PasswordHasher):
        self._accounts = account_repository
        self._hasher = password_hasher
        self._email_validator = EmailValidator()
        self._password_validator = PasswordValidator()

    def execute(self, credentials: Credentials) -> None:
        self._email_validator.validate(credentials.email)
        self._password_validator.validate(credentials.password)
        if self._accounts.get_by_email(credentials.email):
            raise ValueError("Пользователь уже существует")
        account = Account(
            name=credentials.email.split('@')[0],
            email=credentials.email,
            role=Role.USER,
            creation_date=datetime.now(),
        )
        hashed_password = self._hasher.hash(credentials.password)
        self._accounts.add_account(account, hashed_password)
