import pytest
from adapter.model.account_table import AccountTable
from model.account import Role
from model.credentials import Credentials
from model.jwt_token import JWTToken
from usecase.register_account_use_case import RegisterAccountUseCase


class TestRegisterAccountUseCase:

    @pytest.fixture
    def use_case(self, account_repository, balance_repository, condition_repository, transaction_repository,
                 password_hasher, jwt_service):
        return RegisterAccountUseCase(account_repository, balance_repository, condition_repository,
                                      transaction_repository, password_hasher, jwt_service)

    def test_register_new_user(self, use_case, session):
        credentials = Credentials(
            email="alex.kozhevnikov@gmail.com",
            password="MySecretP@ss2024"
        )

        jwt_token = use_case.execute(credentials)

        assert isinstance(jwt_token, JWTToken)
        assert jwt_token.token is not None
        assert jwt_token.user_id is not None

        user_in_db = session.query(AccountTable).filter_by(email="alex.kozhevnikov@gmail.com").first()
        assert user_in_db is not None
        assert user_in_db.email == "alex.kozhevnikov@gmail.com"
        assert user_in_db.name == "alex.kozhevnikov"
        assert user_in_db.role == Role.USER.value
        assert user_in_db.hashed_password != "MySecretP@ss2024"

    def test_duplicate_registration_fails(self, use_case, session):
        email = "maria.stepanova@yandex.ru"
        credentials = Credentials(email=email, password="qwerty123456")

        use_case.execute(credentials)

        with pytest.raises(ValueError, match="User already exists"):
            use_case.execute(credentials)

        count = session.query(AccountTable).filter_by(email=email).count()
        assert count == 1

    def test_short_password_rejected(self, use_case):
        credentials = Credentials(
            email="dmitry.volkov@hotmail.com",
            password="123"
        )

        with pytest.raises(ValueError):
            use_case.execute(credentials)

    def test_malformed_email_rejected(self, use_case):
        credentials = Credentials(
            email="notanemail",
            password="ValidPassword123!"
        )

        with pytest.raises(ValueError):
            use_case.execute(credentials)

    def test_password_gets_hashed_properly(self, use_case, session, password_hasher):
        plain_password = "MyRealPassword456"
        credentials = Credentials(
            email="elena.morozova@mail.ru",
            password=plain_password
        )

        use_case.execute(credentials)

        user_record = session.query(AccountTable).filter_by(email="elena.morozova@mail.ru").first()
        assert user_record is not None
        assert user_record.hashed_password != plain_password
        assert password_hasher.verify(plain_password, user_record.hashed_password)
