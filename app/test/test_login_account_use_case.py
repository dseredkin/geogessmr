from datetime import datetime, timedelta

import pytest
from model.credentials import Credentials
from model.jwt_token import JWTToken
from usecase.login_account_use_case import LoginAccountUseCase
from usecase.register_account_use_case import RegisterAccountUseCase


class TestLoginAccountUseCase:

    def test_successful_login(self, login_use_case, register_use_case):
        email = "anna.kuznetsova@gmail.com"
        password = "SecurePassword2024!"

        register_use_case.execute(Credentials(email=email, password=password))

        token = login_use_case.execute(Credentials(email=email, password=password))

        assert isinstance(token, JWTToken)

    def test_successful_login_token_has_minimum_length(self, login_use_case, register_use_case):
        email = "anna.kuznetsova2@gmail.com"
        password = "SecurePassword2024!"

        register_use_case.execute(Credentials(email=email, password=password))

        token = login_use_case.execute(Credentials(email=email, password=password))

        assert len(token.token) > 20

    def test_successful_login_token_expires_in_future(self, login_use_case, register_use_case):
        email = "anna.kuznetsova3@gmail.com"
        password = "SecurePassword2024!"

        register_use_case.execute(Credentials(email=email, password=password))

        token = login_use_case.execute(Credentials(email=email, password=password))

        assert token.expires_at > datetime.now()

    def test_successful_login_token_expires_within_day(self, login_use_case, register_use_case):
        email = "anna.kuznetsova4@gmail.com"
        password = "SecurePassword2024!"

        register_use_case.execute(Credentials(email=email, password=password))

        token = login_use_case.execute(Credentials(email=email, password=password))

        assert token.expires_at < datetime.now() + timedelta(hours=25)

    def test_successful_login_token_has_user_id(self, login_use_case, register_use_case):
        email = "anna.kuznetsova5@gmail.com"
        password = "SecurePassword2024!"

        register_use_case.execute(Credentials(email=email, password=password))

        token = login_use_case.execute(Credentials(email=email, password=password))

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

    def test_multiple_logins_different_expiration_times(self, login_use_case, register_use_case):
        import time
        email = "sergey.volkov2@company.com"
        password = "WorkPassword2024"

        register_use_case.execute(Credentials(email=email, password=password))

        token1 = login_use_case.execute(Credentials(email=email, password=password))
        time.sleep(1)  # Wait to ensure different timestamps
        token2 = login_use_case.execute(Credentials(email=email, password=password))

        assert token1.expires_at != token2.expires_at

    def test_empty_password_fails(self, login_use_case, register_use_case):
        email = "maria.sokolova@hotmail.com"
        password = "ValidPassword123"

        register_use_case.execute(Credentials(email=email, password=password))

        with pytest.raises(ValueError, match="Invalid email or password"):
            login_use_case.execute(Credentials(email=email, password=""))

    def test_special_characters_in_password_returns_token_type(self, login_use_case, register_use_case):
        email = "alexey.romanov@protonmail.com"
        password = "P@ssw0rd!@#$%^&*()"

        register_use_case.execute(Credentials(email=email, password=password))

        token = login_use_case.execute(Credentials(email=email, password=password))
        assert isinstance(token, JWTToken)

    def test_special_characters_in_password_returns_valid_token(self, login_use_case, register_use_case):
        email = "alexey.romanov2@protonmail.com"
        password = "P@ssw0rd!@#$%^&*()"

        register_use_case.execute(Credentials(email=email, password=password))

        token = login_use_case.execute(Credentials(email=email, password=password))
        assert token.token is not None
