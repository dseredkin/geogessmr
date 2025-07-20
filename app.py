from abc import ABC, abstractmethod

from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from decimal import Decimal
from enum import Enum


# Условия работы на платформе для пользователей
@dataclass(frozen=True)
class Condition:
    user_id: str
    # цена в валюте баланса, можно было бы выделить еще Currency/Money,
    # но пускай валюта будет виртуальная и одна
    cost_per_request: Decimal
    max_request_count_per_month: int


@dataclass(frozen=True)
class Country:
    name: str


class TransactionType(Enum):
    CREDIT = 1
    DEBIT = 2


@dataclass(frozen=True)
class Transaction:
    id: str
    amount: Decimal
    balance_id: str
    # Номер ML задачи
    task_id: str
    timestamp: datetime

    @property
    def transaction_type(self) -> TransactionType:
        return TransactionType.DEBIT if self.amount < 0 else TransactionType.CREDIT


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
    email: str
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


class TaskStatus(Enum):
    PENDING = 1
    RUNNING = 2
    SUCCEEDED = 3
    FAILED = 4


# Фоновая задача, связанная с инференсом ML‑модели
@dataclass(frozen=True)
class MLTask:
    id: str
    user_id: str
    image_id: str
    model_name: str
    created_at: datetime
    status: TaskStatus
    result: Prediction = None


@dataclass(frozen=True)
class RecognitionHistoryItem:
    id: str
    user_id: str
    task: MLTask
    transaction_id: str
    # Будем использовать timeit или какой-то другой механизм, чтобы замерять скорость работы
    execution_time_ms: int

    @property
    def is_successful(self) -> bool:
        return self.task.status is TaskStatus.SUCCEEDED


@dataclass(frozen=True)
class RecognitionHistory:
    items: list[RecognitionHistoryItem]


# Любая модель для определения местоположения должна реализовать этот абстрактный класс
class GeoRecognitionModel(ABC):

    # Метод должен возвращать название страны для входящих данных
    @abstractmethod
    def predict(self, image: Image) -> Prediction:
        pass


# Модель Street Clip, которая предсказывает страну по фото
class StreetClipModel(GeoRecognitionModel):
    def predict(self, image: Image) -> Prediction:
        pass


# Делает какое-нибудь хэширование, чтобы пароль не хранился в открытом виде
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


class RecognitionHistoryStorage(ABC):
    @abstractmethod
    def save(self, item: RecognitionHistoryItem) -> str:
        pass

    # Получить историю, возможно, с фильтрацией по user id, если надо получить для конкретных пользователей
    @abstractmethod
    def get_history(self, user_ids: list[str]) -> RecognitionHistory:
        pass


class TransactionStorage(ABC):
    @abstractmethod
    def save(self, transaction: Transaction):
        pass

    @abstractmethod
    def get_transaction_history(self, balance_id: str) -> TransactionHistory:
        pass


# Локальное хранилище для аккаунта, пока не реализовали настоящий Storage
class LocalAccountStorage(AccountStorage):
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
    def __init__(self, balance_storage: BalanceStorage, transaction_storage: TransactionStorage):
        self.__balance_storage = balance_storage
        self.__transaction_storage = transaction_storage

    def execute(self, amount: Decimal, user_id: str) -> None:
        balance = self.__balance_storage.retrieve(user_id)
        new_balance = replace(balance, amount=balance.amount + amount)
        self.__balance_storage.save(new_balance=new_balance)

        transaction = Transaction(
            id="123",
            amount=amount,
            task_id="",
            balance_id=new_balance.id,
            timestamp=datetime.now(),
        )
        self.__transaction_storage.save(transaction)


class WithdrawBalanceUseCase:
    def __init__(self, balance_storage: BalanceStorage, transaction_storage: TransactionStorage):
        self.__balance_storage = balance_storage
        self.__transaction_storage = transaction_storage

    def execute(self, amount: Decimal, user_id: str) -> None:
        balance = self.__balance_storage.retrieve(user_id)
        new_balance = replace(balance, amount=balance.amount - amount)
        self.__balance_storage.save(new_balance=new_balance)

        transaction = Transaction(
            id="123",
            amount=-amount,
            task_id="",
            balance_id=new_balance.id,
            timestamp=datetime.now(),
        )
        self.__transaction_storage.save(transaction)


class GuessGeoUseCase:
    def __init__(self, model: GeoRecognitionModel):
        self.__model = model

    def execute(self, image: Image) -> Country:
        result = self.__model.predict(image=image).country_name
        return Country(result)


# Общий класс для того, чтообы валидировать данные для регистрации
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


class LoginAccountUseCase:

    def __init__(self, account_storage: AccountStorage, password_hasher: PasswordHasher, token_provider: TokenProvider):
        self.__accounts = account_storage
        self.__hasher = password_hasher
        self.__tokens = token_provider

    def execute(self, credentials: Credentials) -> AuthToken:
        account = self.__accounts.find_by_email(credentials.email)
        # TODO проверка пароля
        return self.__tokens.create(account.id)
