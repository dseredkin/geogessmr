from interface.account_repository_interface import AccountRepositoryInterface
from model.credentials import Credentials
from model.jwt_token import JWTToken
from service.jwt_service import JWTService
from service.password_hasher import PasswordHasher


class LoginAccountUseCase:

    def __init__(self, account_repository: AccountRepositoryInterface, password_hasher: PasswordHasher,
                 jwt_service: JWTService):
        self._accounts = account_repository
        self._hasher = password_hasher
        self._jwt_service = jwt_service

    def execute(self, credentials: Credentials) -> JWTToken:
        account = self._accounts.get_by_email(credentials.email)
        if not account:
            raise ValueError("Invalid email or password")

        hashed_password = self._accounts.get_hashed_password(credentials.email)
        if not hashed_password:
            raise ValueError("Invalid email or password")

        if not self._hasher.verify(credentials.password, hashed_password):
            raise ValueError("Invalid email or password")

        token_data = {
            "sub": str(account.id),
            "email": account.email,
            "role": account.role.name
        }

        token, expires_at = self._jwt_service.create_access_token(token_data)

        return JWTToken(token=token, expires_at=expires_at, user_id=account.id)
