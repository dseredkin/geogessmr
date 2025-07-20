from app.data.AccountStorage import AccountStorage
from app.data.PasswordHasher import PasswordHasher
from app.data.TokenProvider import TokenProvider
from app.model.AuthToken import AuthToken
from app.model.Credentials import Credentials


class LoginAccountUseCase:

    def __init__(self, account_storage: AccountStorage, password_hasher: PasswordHasher, token_provider: TokenProvider):
        self.__accounts = account_storage
        self.__hasher = password_hasher
        self.__tokens = token_provider

    def execute(self, credentials: Credentials) -> AuthToken:
        account = self.__accounts.find_by_email(credentials.email)
        # TODO проверка пароля
        return self.__tokens.create(account.id)
