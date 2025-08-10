import io
import tempfile
from contextlib import contextmanager

import main as main_module
import pytest
from adapter.model.account_table import AccountTable
from adapter.model.balance_table import BalanceTable
from adapter.model.base import Base
from adapter.model.condition_table import ConditionTable
from adapter.model.ml_task_table import MLTaskTable
from adapter.model.transaction_table import TransactionTable
from di import dependencies as di
from fastapi.testclient import TestClient
from main import app
from service.file_storage import FileStorage
from settings import Settings
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool


class _DummyPublisher:
    def publish_task(self, task_id: int, image_id: str, choices: list[str]):
        return None


@contextmanager
def _memory_db(engine=None):
    if engine is None:
        engine = create_engine(
            "sqlite+pysqlite:///:memory:",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
    Base.metadata.create_all(engine)
    try:
        yield engine
    finally:
        engine.dispose()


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
            return FileStorage(storage_path=tmpdir.name)

        app.dependency_overrides[di.get_engine] = _get_engine_override
        app.dependency_overrides[di.get_sessionmaker] = _get_sessionmaker_override
        app.dependency_overrides[di.get_task_queue_publisher] = lambda: _DummyPublisher()
        app.dependency_overrides[di.get_file_storage] = _get_file_storage_override
        app.dependency_overrides[di.get_settings] = lambda: Settings(
            jwt_secret_key="test_key",
            jwt_algorithm="HS256",
            jwt_expire_minutes=30,
        )

        main_module.get_engine = _get_engine_override

        try:
            with TestClient(app) as client:
                yield client
        finally:
            app.dependency_overrides = original_overrides
            tmpdir.cleanup()


def _auth_headers(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def _small_png_bytes() -> bytes:
    try:
        from PIL import Image as PILImage
    except Exception:
        return (
            b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde"
            b"\x00\x00\x00\x0cIDAT\x08\x99c``\x00\x00\x00\x04\x00\x01\x0b\xe7\x9d\x1d\x00\x00\x00\x00IEND\xaeB`\x82"
        )
    img = PILImage.new("RGB", (1, 1), color=(0, 0, 0))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_signup_and_signin_success(api_client: TestClient):
    r = api_client.post("/api/v1/auth/signup",
                        json={"email": "user1@mail.com", "password": "Pass1234567!", "name": "User1"})
    assert r.status_code == 201
    token = r.json()["token"]
    assert token

    r2 = api_client.post("/api/v1/auth/signin", json={"email": "user1@mail.com", "password": "Pass1234567!"})
    assert r2.status_code == 200
    assert r2.json()["token"]


def test_duplicate_signup_fails(api_client: TestClient):
    api_client.post("/api/v1/auth/signup", json={"email": "dup@mail.com", "password": "Pass1234567!", "name": "Dup"})
    r = api_client.post("/api/v1/auth/signup",
                        json={"email": "dup@mail.com", "password": "Pass1234567!", "name": "Dup"})
    assert r.status_code == 400


def test_signin_invalid_credentials(api_client: TestClient):
    r = api_client.post("/api/v1/auth/signin", json={"email": "nouser@mail.com", "password": "bad"})
    assert r.status_code == 401


def test_balance_topup_withdraw_and_history(api_client: TestClient):
    token = api_client.post("/api/v1/auth/signup",
                            json={"email": "bal@mail.com", "password": "Pass1234567!", "name": "Bal"}).json()["token"]

    r0 = api_client.get("/api/v1/balance/", headers=_auth_headers(token))
    assert r0.status_code == 200
    initial_amount = r0.json()["amount"]

    r1 = api_client.post("/api/v1/balance/topup", headers=_auth_headers(token), json={"amount": "10.00"})
    assert r1.status_code == 200
    after_topup = r1.json()["amount"]
    assert str(after_topup) >= str(initial_amount)

    r2 = api_client.post("/api/v1/balance/withdraw", headers=_auth_headers(token), json={"amount": "5.00"})
    assert r2.status_code == 200

    r3 = api_client.get("/api/v1/balance/history", headers=_auth_headers(token))
    assert r3.status_code == 200
    data = r3.json()
    assert "balance" in data and "transactions" in data
    assert len(data["transactions"]) >= 2


def test_withdraw_insufficient_funds(api_client: TestClient):
    token = api_client.post("/api/v1/auth/signup",
                            json={"email": "ins@mail.com", "password": "Pass1234567!", "name": "Ins"}).json()["token"]
    r = api_client.post("/api/v1/balance/withdraw", headers=_auth_headers(token), json={"amount": "1000000.00"})
    assert r.status_code == 400


def test_prediction_invalid_file_rejected(api_client: TestClient):
    token = api_client.post("/api/v1/auth/signup",
                            json={"email": "pred@mail.com", "password": "Pass1234567!", "name": "Pred"}).json()["token"]
    r = api_client.post("/api/v1/prediction/predict", headers=_auth_headers(token),
                        files={"file": ("test.txt", b"hello", "text/plain")})
    assert r.status_code == 400


def test_prediction_corrupted_image_rejected(api_client: TestClient):
    token = api_client.post("/api/v1/auth/signup",
                            json={"email": "img@mail.com", "password": "Pass1234567!", "name": "Img"}).json()["token"]
    r = api_client.post(
        "/api/v1/prediction/predict",
        headers=_auth_headers(token),
        files={"file": ("bad.jpg", b"not-an-image", "image/jpeg")},
    )
    assert r.status_code == 400


def test_prediction_enqueue_and_balance_deduction(api_client: TestClient):
    token = api_client.post("/api/v1/auth/signup",
                            json={"email": "ok@mail.com", "password": "Pass1234567!", "name": "Ok"}).json()["token"]

    bal_before = api_client.get("/api/v1/balance/", headers=_auth_headers(token)).json()["amount"]

    png_bytes = _small_png_bytes()
    r = api_client.post(
        "/api/v1/prediction/predict",
        headers=_auth_headers(token),
        files={"file": ("img.png", png_bytes, "image/png")},
    )
    assert r.status_code == 200
    task_id = r.json()["task_id"]
    assert isinstance(task_id, int)

    bal_after = api_client.get("/api/v1/balance/", headers=_auth_headers(token)).json()["amount"]
    assert str(bal_after) < str(bal_before)

    hist = api_client.get("/api/v1/prediction/history", headers=_auth_headers(token))
    assert hist.status_code == 200
    tasks = hist.json()["tasks"]
    assert any(t["id"] == task_id for t in tasks)
