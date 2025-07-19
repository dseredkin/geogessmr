from abc import ABC, abstractmethod

from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from decimal import Decimal
from enum import Enum
from typing import Optional


# Условия работы на платформе для пользователей
@dataclass(frozen=True)
class Condition:
    # цена в валюте баланса, можно было бы выделить еще Currency/Money,
    # но пускай валюта будет виртуальная и одна
    cost_per_request: Decimal
    max_request_count_per_month: int


@dataclass(frozen=True)
class Country:
    name: str


class TransactionType(Enum):
    CREDIT = 1
    DEPOSIT = 2


@dataclass(frozen=True)
class Transaction:
    id: str
    type: TransactionType
    amount: Decimal
    balance_id: str
    timestamp: datetime


@dataclass(frozen=True)
class TransactionHistory:
    transactions: list[Transaction]


@dataclass(frozen=True)
class Balance:
    id: str
    owner_id: str
    amount: Decimal


class Role(Enum):
    ADMIN = 1
    USER = 2


@dataclass(frozen=True)
class Account:
    id: str
    name: str
    role: Role
    creation_date: datetime
    hashed_password: str


@dataclass(frozen=True)
class Image:
    buffer: bytearray


@dataclass(frozen=True)
class Prediction:
    country_name: str


@dataclass(frozen=True)
class Credentials:
    email: str
    password: str


@dataclass(frozen=True)
class AuthToken:
    value: str
    expires_at: datetime

# Фоновая задача, связанная с инференсом ML‑модели

class TaskStatus(Enum):
    PENDING = 1
    RUNNING = 2
    SUCCEEDED = 3
    FAILED = 4

@dataclass
class MLTask:
    id: str
    user_id: str  # владелец задачи
    created_at: datetime
    status: TaskStatus = TaskStatus.PENDING
    model_name: Optional[str] = None  # например, "StreetClip"
    result: Optional[Prediction] = None

# Любая модель для определения местоположения должна реализовать этот абстрактный класс
class GeoRecognitionModel(ABC):

    # Метод тоже возвращать название страны для входящих данных
    @abstractmethod
    def predict(self, image: Image) -> Prediction:
        pass


# Модель Street Clip, которая предсказывает страну по фото
class StreetClipModel(GeoRecognitionModel):
    def predict(self, image: Image) -> Prediction:
        pass


# Делает какое-нибудь хэширование, чтобы пароль не хранился в пустом виде
class PasswordHasher(ABC):
    @abstractmethod
    def hash(self, plain_password: str) -> str:
        pass

    @abstractmethod
    def verify(self, plain_password: str, hashed_password: str) -> bool:
        pass


# Возвращает новый токен, по которому пользователь будет к нам обращаться
class TokenProvider(ABC):
    @abstractmethod
    def create(self, account_id: str, ttl: timedelta | None = None) -> AuthToken:
        pass


class BalanceStorage(ABC):
    @abstractmethod
    def save(self, new_balance: Balance) -> None:
        pass

    @abstractmethod
    def retrieve(self, user_id: str) -> Balance:
        pass


class AccountStorage(ABC):
    @abstractmethod
    def create(self, account: Account) -> str:
        pass

    @abstractmethod
    def save(self, new_balance: Account) -> None:
        pass

    @abstractmethod
    def retrieve(self, user_id: str) -> Account:
        pass

    @abstractmethod
    def find_by_email(self, email: str) -> Account | None:
        pass


class TransactionStorage(ABC):
    @abstractmethod
    def save(self, transaction: Transaction):
        pass

    @abstractmethod
    def list_for_balance(self, balance_id: str) -> TransactionHistory:
        pass


# Локальное хранилище для аккаунта, пока не реализовали настоящий Storage
class LocalAccountStorage(BalanceStorage):
    # Создаем аккаунт и возвращаем его id
    def create(self, account: Account) -> str:
        pass

    def save(self, account: Account) -> None:
        pass

    def retrieve(self, account_id: str) -> Account:
        pass

    def find_by_email(self, email: str) -> Account | None:
        pass


# Локальное хранилище для баланса, пока не реализовали настоящий Storage
class LocalBalanceStorage(BalanceStorage):
    def save(self, new_balance: Balance):
        pass

    def retrieve(self, user_id: str) -> Balance:
        pass


class TopUpBalanceUseCase:
    def __init__(
            self,
            balance_storage: BalanceStorage,
            transaction_storage: TransactionStorage,
    ):
        self.balance_storage = balance_storage
        self.transaction_storage = transaction_storage

    def execute(self, amount: Decimal, user_id: str) -> None:
        balance = self.balance_storage.retrieve(user_id)
        new_balance = replace(balance, amount=balance.amount + amount)
        self.balance_storage.save(new_balance=new_balance)

        transaction = Transaction(
            id="123",
            type=TransactionType.DEPOSIT,
            amount=amount,
            balance_id=new_balance.id,
            timestamp=datetime.now(),
        )
        self.transaction_storage.save(transaction)


class WithdrawBalanceUseCase:
    def __init__(self, balance_storage: BalanceStorage, transaction_storage: TransactionStorage):
        self.balance_storage = balance_storage
        self.transaction_storage = transaction_storage

    def execute(self, amount: Decimal, user_id: str) -> None:
        balance = self.balance_storage.retrieve(user_id)
        new_balance = replace(balance, amount=balance.amount - amount)
        self.balance_storage.save(new_balance=new_balance)

        transaction = Transaction(
            id="123",
            type=TransactionType.CREDIT,
            amount=-amount,
            balance_id=new_balance.id,
            timestamp=datetime.utcnow(),
        )
        self.transaction_storage.save(transaction)


class GuessGeoUseCase:
    def __init__(self, model: GeoRecognitionModel):
        self.model = model

    def execute(self, image: Image) -> Country:
        result = self.model.predict(image=image).country_name
        return Country(result)


# Общий класс для того, чтообы валидировать данные для входа
class CredentialsValidator(ABC):

    @abstractmethod
    def validate(self, value) -> None:
        pass


class EmailValidator(CredentialsValidator):
    def validate(self, value: str) -> None:
        if "@" not in value:
            raise ValueError("Неверный адрес почты")


class PasswordValidator(CredentialsValidator):
    def validate(self, value: str) -> None:
        if len(value) < 10:
            raise ValueError("Пароль не меньше 10 символов")


class RegisterAccountUseCase:

    def __init__(
            self,
            account_storage: AccountStorage,
            balance_storage: BalanceStorage,
            password_hasher: PasswordHasher,
            validators: list[CredentialsValidator],
    ):
        self._accounts = account_storage
        self._balances = balance_storage
        self._hasher = password_hasher
        self._validators = validators

    def execute(self, credentials: Credentials) -> Account:
        for validator in self._validators:
            validator.validate(credentials)

        if self._accounts.find_by_email(credentials.email):
            raise ValueError("Пользователь уже существует")

        account = Account(
            id="123",
            name=credentials.email,
            hashed_password=self._hasher.hash(credentials.password),
            role=Role.USER,
            creation_date=datetime.now(),
        )
        self._accounts.save(account)

        balance = Balance(
            id="123",
            owner_id=account.id,
            amount=Decimal("123")
        )
        self._balances.save(balance)

        return account


class LoginAccountUseCase:

    def __init__(self, account_storage: AccountStorage, password_hasher: PasswordHasher, token_provider: TokenProvider):
        self._accounts = account_storage
        self._hasher = password_hasher
        self._tokens = token_provider

    def execute(self, credentials: Credentials) -> AuthToken:
        account = self._accounts.find_by_email(credentials.email)
        return self._tokens.create(account.id)
