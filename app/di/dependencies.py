import os
from functools import lru_cache

from adapter.repository.account_repository import AccountRepository
from adapter.repository.balance_repository import BalanceRepository
from adapter.repository.condition_repository import ConditionRepository
from adapter.repository.ml_task_repository import MLTaskRepository
from adapter.repository.transaction_repository import TransactionRepository
from fastapi import Depends
from infrastructure.messaging.rabbitmq_publisher import RabbitMQPublisher
from interface.account_repository_interface import AccountRepositoryInterface
from interface.balance_repository_interface import BalanceRepositoryInterface
from interface.condition_repository_interface import ConditionRepositoryInterface
from interface.ml_task_repository_interface import MLTaskRepositoryInterface
from interface.task_queue_publisher_interface import TaskQueuePublisherInterface
from interface.transaction_repository_interface import TransactionRepositoryInterface
from service.choice_provider import ChoiceProvider
from service.file_storage import FileStorage
from service.jwt_service import JWTService
from service.password_hasher import PasswordHasher
from settings import Settings
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


@lru_cache
def get_settings() -> Settings:
    return Settings()


@lru_cache
def get_engine():
    s = get_settings()
    db_url = f"postgresql://{s.postgres_user}:{s.postgres_password}@{s.postgres_host}:{s.postgres_port}/{s.postgres_db}"
    return create_engine(db_url, pool_pre_ping=True)


@lru_cache
def get_sessionmaker():
    return sessionmaker(bind=get_engine())


def get_account_repository(session_factory=Depends(get_sessionmaker)) -> AccountRepositoryInterface:
    return AccountRepository(session_factory)


def get_balance_repository(session_factory=Depends(get_sessionmaker)) -> BalanceRepositoryInterface:
    return BalanceRepository(session_factory)


def get_transaction_repository(session_factory=Depends(get_sessionmaker)) -> TransactionRepositoryInterface:
    return TransactionRepository(session_factory)


def get_condition_repository(session_factory=Depends(get_sessionmaker)) -> ConditionRepositoryInterface:
    return ConditionRepository(session_factory)


def get_ml_task_repository(session_factory=Depends(get_sessionmaker)) -> MLTaskRepositoryInterface:
    return MLTaskRepository(session_factory)


def get_password_hasher() -> PasswordHasher:
    return PasswordHasher()


def get_jwt_service(settings: Settings = Depends(get_settings)) -> JWTService:
    return JWTService(settings)


def get_file_storage() -> FileStorage:
    return FileStorage()


def get_task_queue_publisher(settings: Settings = Depends(get_settings)) -> TaskQueuePublisherInterface:
    queue_name = getattr(settings, 'rabbitmq_queue', os.getenv('RABBITMQ_QUEUE', 'ml_tasks'))
    rabbitmq_host = getattr(settings, 'rabbitmq_host', os.getenv('RABBITMQ_HOST', 'rabbitmq'))
    rabbitmq_port = getattr(settings, 'rabbitmq_port', int(os.getenv('RABBITMQ_PORT', '5672')))
    rabbitmq_username = getattr(settings, 'rabbitmq_username', os.getenv('RABBITMQ_USERNAME', 'guest'))
    rabbitmq_password = getattr(settings, 'rabbitmq_password', os.getenv('RABBITMQ_PASSWORD', 'guest'))
    rabbitmq_url = f"amqp://{rabbitmq_username}:{rabbitmq_password}@{rabbitmq_host}:{rabbitmq_port}/"
    return RabbitMQPublisher(queue_name, rabbitmq_url)


def get_register_account_usecase(
        account_repo: AccountRepositoryInterface = Depends(get_account_repository),
        balance_repo: BalanceRepositoryInterface = Depends(get_balance_repository),
        condition_repo: ConditionRepositoryInterface = Depends(get_condition_repository),
        transaction_repo: TransactionRepositoryInterface = Depends(get_transaction_repository),
        password_hasher: PasswordHasher = Depends(get_password_hasher),
        jwt_service: JWTService = Depends(get_jwt_service)
):
    from usecase.register_account_use_case import RegisterAccountUseCase
    return RegisterAccountUseCase(account_repo, balance_repo, condition_repo, transaction_repo, password_hasher,
                                  jwt_service)


def get_login_account_usecase(
        account_repo: AccountRepositoryInterface = Depends(get_account_repository),
        password_hasher: PasswordHasher = Depends(get_password_hasher),
        jwt_service: JWTService = Depends(get_jwt_service)
):
    from usecase.login_account_use_case import LoginAccountUseCase
    return LoginAccountUseCase(account_repo, password_hasher, jwt_service)


def get_top_up_balance_usecase(
        balance_repo: BalanceRepositoryInterface = Depends(get_balance_repository),
        transaction_repo: TransactionRepositoryInterface = Depends(get_transaction_repository)
):
    from usecase.top_up_balance_use_case import TopUpBalanceUseCase
    return TopUpBalanceUseCase(balance_repo, transaction_repo)


def get_withdraw_balance_usecase(
        balance_repo: BalanceRepositoryInterface = Depends(get_balance_repository),
        transaction_repo: TransactionRepositoryInterface = Depends(get_transaction_repository)
):
    from usecase.withdraw_balance_use_case import WithdrawBalanceUseCase
    return WithdrawBalanceUseCase(balance_repo, transaction_repo)


def get_guess_geo_usecase(
        balance_repo: BalanceRepositoryInterface = Depends(get_balance_repository),
        condition_repo: ConditionRepositoryInterface = Depends(get_condition_repository),
        ml_task_repo: MLTaskRepositoryInterface = Depends(get_ml_task_repository),
        transaction_repo: TransactionRepositoryInterface = Depends(get_transaction_repository),
        task_queue_publisher: TaskQueuePublisherInterface = Depends(get_task_queue_publisher)
):
    from usecase.guess_geo_use_case import GuessGeoUseCase
    return GuessGeoUseCase(
        balance_repo, condition_repo, ml_task_repo, transaction_repo, task_queue_publisher, ChoiceProvider()
    )


def get_initialize_demo_data_usecase(
        account_repo: AccountRepositoryInterface = Depends(get_account_repository),
        balance_repo: BalanceRepositoryInterface = Depends(get_balance_repository),
        condition_repo: ConditionRepositoryInterface = Depends(get_condition_repository),
        transaction_repo: TransactionRepositoryInterface = Depends(get_transaction_repository),
        password_hasher: PasswordHasher = Depends(get_password_hasher),
        settings: Settings = Depends(get_settings)
):
    from usecase.initialize_demo_data_use_case import InitializeDemoDataUseCase
    return InitializeDemoDataUseCase(account_repo, balance_repo, condition_repo, transaction_repo, password_hasher,
                                     settings)
