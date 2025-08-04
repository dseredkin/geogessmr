import pytest
from adapter.model.base import Base
from adapter.repository.account_repository import AccountRepository
from adapter.repository.balance_repository import BalanceRepository
from adapter.repository.condition_repository import ConditionRepository
from adapter.repository.ml_task_repository import MLTaskRepository
from adapter.repository.recognition_history_item_repository import RecognitionHistoryItemRepository
from adapter.repository.transaction_repository import TransactionRepository
from service.password_hasher import PasswordHasher
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


@pytest.fixture
def engine():
    """Create a test database engine"""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    return engine


@pytest.fixture
def session_factory(engine):
    """Create a session factory for the test database"""
    return sessionmaker(bind=engine)


@pytest.fixture
def session(session_factory):
    """Create a test database session"""
    session = session_factory()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def account_repository(session_factory):
    """Create an account repository for testing"""
    return AccountRepository(session_factory)


@pytest.fixture
def balance_repository(session_factory):
    """Create a balance repository for testing"""
    return BalanceRepository(session_factory)


@pytest.fixture
def transaction_repository(session_factory):
    """Create a transaction repository for testing"""
    return TransactionRepository(session_factory)


@pytest.fixture
def ml_task_repository(session_factory):
    """Create an ML task repository for testing"""
    return MLTaskRepository(session_factory)


@pytest.fixture
def recognition_history_item_repository(session_factory):
    """Create a recognition history item repository for testing"""
    return RecognitionHistoryItemRepository(session_factory)


@pytest.fixture
def condition_repository(session_factory):
    """Create a condition repository for testing"""
    return ConditionRepository(session_factory)


@pytest.fixture
def password_hasher():
    """Create a password hasher for testing"""
    return PasswordHasher()
