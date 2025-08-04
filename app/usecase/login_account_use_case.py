import secrets
from datetime import datetime, timedelta

from interface.account_repository_interface import AccountRepositoryInterface
from model.auth_token import AuthToken
from model.credentials import Credentials
from service.password_hasher import PasswordHasher


class LoginAccountUseCase:

    def __init__(self, account_repository: AccountRepositoryInterface, password_hasher: PasswordHasher):
        self._accounts = account_repository
        self._hasher = password_hasher

    def execute(self, credentials: Credentials) -> AuthToken:
        account = self._accounts.get_by_email(credentials.email)
        if not account:
            raise ValueError("Неверный email или пароль")

        hashed_password = self._accounts.get_hashed_password(credentials.email)
        if not hashed_password:
            raise ValueError("Неверный email или пароль")

        if not self._hasher.verify(credentials.password, hashed_password):
            raise ValueError("Неверный email или пароль")

        # Понадобится, когда будем добавлять REST API, возможно заменить на JWT или другой вид токенов
        token_value = secrets.token_urlsafe(32)
        expires_at = datetime.now() + timedelta(hours=24)

        return AuthToken(value=token_value, expires_at=expires_at)
