import io
import tempfile
from contextlib import contextmanager
from decimal import Decimal
from unittest.mock import Mock

import di.dependencies as di
import main as main_module
import pytest
from PIL import Image as PILImage
from adapter.model.base import Base
from adapter.repository.account_repository import AccountRepository
from adapter.repository.balance_repository import BalanceRepository
from adapter.repository.condition_repository import ConditionRepository
from adapter.repository.ml_task_repository import MLTaskRepository
from adapter.repository.recognition_history_item_repository import RecognitionHistoryItemRepository
from adapter.repository.transaction_repository import TransactionRepository
from fastapi.testclient import TestClient
from main import app
from model.balance import Balance
from model.condition import Condition
from model.credentials import Credentials
from model.image import Image
from model.prediction import Prediction
from service.choice_provider import ChoiceProvider
from service.file_storage import FileStorage
from service.jwt_service import JWTService
from service.password_hasher import PasswordHasher
from settings import Settings
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from usecase.guess_geo_use_case import GuessGeoUseCase
from usecase.initialize_demo_data_use_case import InitializeDemoDataUseCase
from usecase.login_account_use_case import LoginAccountUseCase
from usecase.register_account_use_case import RegisterAccountUseCase
from usecase.top_up_balance_use_case import TopUpBalanceUseCase
from usecase.withdraw_balance_use_case import WithdrawBalanceUseCase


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


@pytest.fixture
def test_image():
    def create_small_png_bytes():
        img = PILImage.new("RGB", (10, 10), color="red")
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        return buf.getvalue()

    image_data = create_small_png_bytes()
    return Image(id="test_image_1", data=image_data)


@pytest.fixture
def mock_geo_recognition_model():
    mock_model = Mock()
            prediction = Prediction(location_name="Russia")
    mock_model.predict.return_value = prediction
    return mock_model


@pytest.fixture
def test_user_balance(balance_repository):
    test_balance = Balance(
        owner_id=1,
        amount=Decimal("100.00")
    )
    balance_id = balance_repository.add_balance(test_balance)
    return balance_repository.get_by_id(balance_id)


@pytest.fixture
def test_user_condition(session):
    from adapter.model.condition_table import ConditionTable
    condition_table = ConditionTable(
        user_id=1,
        cost_per_request=Decimal("10.00"),
        max_request_count_per_month=100
    )
    session.add(condition_table)
    session.commit()
    return condition_table


@pytest.fixture
def mock_task_queue_publisher():
    return Mock()


@pytest.fixture
def choice_provider():
    return ChoiceProvider()


@pytest.fixture
def guess_geo_use_case_with_mock(
        mock_geo_recognition_model,
        balance_repository,
        ml_task_repository,
        condition_repository,
        transaction_repository,
        mock_task_queue_publisher,
        choice_provider
):
    return GuessGeoUseCase(
        balance_repository=balance_repository,
        condition_repository=condition_repository,
        ml_task_repository=ml_task_repository,
        transaction_repository=transaction_repository,
        task_queue_publisher=mock_task_queue_publisher,
        choice_provider=choice_provider,
        model=mock_geo_recognition_model
    )


@pytest.fixture
def guess_geo_use_case_async(
        balance_repository,
        ml_task_repository,
        condition_repository,
        transaction_repository,
        mock_task_queue_publisher,
        choice_provider
):
    return GuessGeoUseCase(
        balance_repository=balance_repository,
        condition_repository=condition_repository,
        ml_task_repository=ml_task_repository,
        transaction_repository=transaction_repository,
        task_queue_publisher=mock_task_queue_publisher,
        choice_provider=choice_provider,
        model=None
    )


# Memory database helper
@contextmanager
def _memory_db():
    engine = create_engine(
        "sqlite:///:memory:",
        poolclass=StaticPool,
        connect_args={"check_same_thread": False}
    )
    Base.metadata.create_all(engine)
    yield engine


# Auth headers helper
@pytest.fixture
def auth_headers():
    def _auth_headers(token):
        return {"Authorization": f"Bearer {token}"}

    return _auth_headers


# Small PNG image helper
@pytest.fixture
def small_png_bytes():
    def _small_png_bytes():
        img = PILImage.new("RGB", (10, 10), color="red")
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        return buf.getvalue()

    return _small_png_bytes


# API client fixture
@pytest.fixture
def api_client():
    with _memory_db() as engine:
        sm = sessionmaker(bind=engine)
        original_overrides = dict(app.dependency_overrides)
        tmpdir = tempfile.TemporaryDirectory()

        def _get_engine_override():
            return engine

        def _get_sessionmaker_override():
            return sm

        def _get_file_storage_override():
            return FileStorage(tmpdir.name)

        def _get_settings_override():
            test_settings = Settings()
            test_settings.jwt_secret_key = "test_secret_key_for_testing_only"
            test_settings.jwt_algorithm = "HS256"
            test_settings.jwt_expire_minutes = 30
            return test_settings

        def _get_task_queue_publisher_override():
            return Mock()

        app.dependency_overrides[di.get_engine] = _get_engine_override
        app.dependency_overrides[di.get_sessionmaker] = _get_sessionmaker_override
        app.dependency_overrides[di.get_file_storage] = _get_file_storage_override
        app.dependency_overrides[di.get_settings] = _get_settings_override
        app.dependency_overrides[di.get_task_queue_publisher] = _get_task_queue_publisher_override

        try:
            yield TestClient(app)
        finally:
            tmpdir.cleanup()
            app.dependency_overrides.clear()
            app.dependency_overrides.update(original_overrides)


# Use case fixtures
@pytest.fixture
def topup_use_case(balance_repository, transaction_repository):
    return TopUpBalanceUseCase(balance_repository, transaction_repository)


@pytest.fixture
def withdraw_use_case(balance_repository, transaction_repository):
    return WithdrawBalanceUseCase(balance_repository, transaction_repository)


@pytest.fixture
def login_use_case(account_repository, password_hasher, jwt_service):
    return LoginAccountUseCase(account_repository, password_hasher, jwt_service)


@pytest.fixture
def register_use_case(account_repository, balance_repository, condition_repository, transaction_repository,
                      password_hasher, jwt_service):
    return RegisterAccountUseCase(account_repository, balance_repository, condition_repository, transaction_repository,
                                  password_hasher, jwt_service)


@pytest.fixture
def sample_balance(balance_repository):
    balance = Balance(
        owner_id=1,
        amount=Decimal("100.00")
    )
    balance_id = balance_repository.add_balance(balance)
    return balance_repository.get_by_id(balance_id)


@pytest.fixture
def initialize_use_case(account_repository, balance_repository, condition_repository, transaction_repository,
                        password_hasher):
    demo_settings = Settings()
    demo_settings.default_admin_password = "admin123"
    demo_settings.default_user_password = "user123"
    demo_settings.jwt_secret_key = "test_secret_key_for_testing_only"
    demo_settings.jwt_algorithm = "HS256"
    demo_settings.jwt_expire_minutes = 30

    return InitializeDemoDataUseCase(
        account_repo=account_repository,
        balance_repo=balance_repository,
        condition_repo=condition_repository,
        transaction_repo=transaction_repository,
        password_hasher=password_hasher,
        settings=demo_settings
    )
