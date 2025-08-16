from datetime import datetime, timedelta

import pytest
from model.credentials import Credentials
from model.jwt_token import JWTToken
from usecase.login_account_use_case import LoginAccountUseCase
from usecase.register_account_use_case import RegisterAccountUseCase


class TestLoginAccountUseCase:

    @pytest.fixture
    def login_use_case(self, account_repository, password_hasher, jwt_service):
        return LoginAccountUseCase(account_repository, password_hasher, jwt_service)

    @pytest.fixture
    def register_use_case(self, account_repository, balance_repository, condition_repository, transaction_repository,
                          password_hasher, jwt_service):
        return RegisterAccountUseCase(account_repository, balance_repository, condition_repository,
                                      transaction_repository, password_hasher, jwt_service)

    def test_successful_login(self, login_use_case, register_use_case):
        email = "anna.kuznetsova@gmail.com"
        password = "SecurePassword2024!"

        register_use_case.execute(Credentials(email=email, password=password))

        token = login_use_case.execute(Credentials(email=email, password=password))

        assert isinstance(token, JWTToken)
        assert len(token.token) > 20
        assert token.expires_at > datetime.now()
        assert token.expires_at < datetime.now() + timedelta(hours=25)
        assert token.user_id is not None

    def test_wrong_password_fails(self, login_use_case, register_use_case):
        email = "dmitry.ivanov@yandex.ru"
        correct_password = "CorrectPass123"
        wrong_password = "WrongPass456"

        register_use_case.execute(Credentials(email=email, password=correct_password))

        with pytest.raises(ValueError, match="Invalid email or password"):
            login_use_case.execute(Credentials(email=email, password=wrong_password))

    def test_nonexistent_user_fails(self, login_use_case):
        with pytest.raises(ValueError, match="Invalid email or password"):
            login_use_case.execute(Credentials(
                email="nonexistent@mail.ru",
                password="AnyPassword123"
            ))

    def test_case_sensitive_password(self, login_use_case, register_use_case):
        email = "elena.petrova@outlook.com"
        password = "MyPassword123"

        register_use_case.execute(Credentials(email=email, password=password))

        with pytest.raises(ValueError, match="Invalid email or password"):
            login_use_case.execute(Credentials(email=email, password=password.lower()))

    def test_multiple_logins_same_user(self, login_use_case, register_use_case):
        import time
        email = "sergey.volkov@company.com"
        password = "WorkPassword2024"

        register_use_case.execute(Credentials(email=email, password=password))

        token1 = login_use_case.execute(Credentials(email=email, password=password))
        time.sleep(1)  # Wait to ensure different timestamps
        token2 = login_use_case.execute(Credentials(email=email, password=password))

        # JWT tokens should be different due to different timestamps
        assert token1.token != token2.token
        assert token1.expires_at != token2.expires_at

    def test_empty_password_fails(self, login_use_case, register_use_case):
        email = "maria.sokolova@hotmail.com"
        password = "ValidPassword123"

        register_use_case.execute(Credentials(email=email, password=password))

        with pytest.raises(ValueError, match="Invalid email or password"):
            login_use_case.execute(Credentials(email=email, password=""))

    def test_special_characters_in_password(self, login_use_case, register_use_case):
        email = "alexey.romanov@protonmail.com"
        password = "P@ssw0rd!@#$%^&*()"

        register_use_case.execute(Credentials(email=email, password=password))

        token = login_use_case.execute(Credentials(email=email, password=password))
        assert isinstance(token, JWTToken)
        assert token.token is not None
