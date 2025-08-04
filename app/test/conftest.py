import pytest
from adapter.model.base import Base
from adapter.repository.account_repository import AccountRepository
from adapter.repository.balance_repository import BalanceRepository
from adapter.repository.condition_repository import ConditionRepository
from adapter.repository.ml_task_repository import MLTaskRepository
from adapter.repository.recognition_history_item_repository import RecognitionHistoryItemRepository
from adapter.repository.transaction_repository import TransactionRepository
from service.password_hasher import PasswordHasher
from service.jwt_service import JWTService
from settings import Settings
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


@pytest.fixture
def engine():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    return engine


@pytest.fixture
def session_factory(engine):
    return sessionmaker(bind=engine)


@pytest.fixture
def session(session_factory):
    session = session_factory()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def account_repository(session_factory):
    return AccountRepository(session_factory)


@pytest.fixture
def balance_repository(session_factory):
    return BalanceRepository(session_factory)


@pytest.fixture
def transaction_repository(session_factory):
    return TransactionRepository(session_factory)


@pytest.fixture
def ml_task_repository(session_factory):
    return MLTaskRepository(session_factory)


@pytest.fixture
def recognition_history_item_repository(session_factory):
    return RecognitionHistoryItemRepository(session_factory)


@pytest.fixture
def condition_repository(session_factory):
    return ConditionRepository(session_factory)


@pytest.fixture
def password_hasher():
    return PasswordHasher()


@pytest.fixture
def settings():
    return Settings(
        jwt_secret_key="test_secret_key_for_testing_only",
        jwt_algorithm="HS256",
        jwt_expire_minutes=30
    )


@pytest.fixture
def jwt_service(settings):
    return JWTService(settings)
