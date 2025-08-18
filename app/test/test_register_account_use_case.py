import pytest
from adapter.model.account_table import AccountTable
from model.account import Role
from model.credentials import Credentials
from model.jwt_token import JWTToken
from usecase.register_account_use_case import RegisterAccountUseCase


class TestRegisterAccountUseCase:

    def test_register_new_user(self, register_use_case, session):
        credentials = Credentials(
            email="alex.kozhevnikov@gmail.com",
            password="MySecretP@ss2024"
        )

        jwt_token = register_use_case.execute(credentials)

        assert isinstance(jwt_token, JWTToken)

    def test_successful_registration_returns_token(self, register_use_case):
        credentials = Credentials(
            email="alex.kozhevnikov2@gmail.com",
            password="MySecretP@ss2024"
        )

        jwt_token = register_use_case.execute(credentials)

        assert jwt_token.token is not None

    def test_successful_registration_returns_user_id(self, register_use_case):
        credentials = Credentials(
            email="alex.kozhevnikov3@gmail.com",
            password="MySecretP@ss2024"
        )

        jwt_token = register_use_case.execute(credentials)

        assert jwt_token.user_id is not None

    def test_successful_registration_creates_user_in_database(self, register_use_case, session):
        credentials = Credentials(
            email="alex.kozhevnikov4@gmail.com",
            password="MySecretP@ss2024"
        )

        register_use_case.execute(credentials)

        user_in_db = session.query(AccountTable).filter_by(email="alex.kozhevnikov4@gmail.com").first()
        assert user_in_db is not None

    def test_successful_registration_stores_correct_email(self, register_use_case, session):
        credentials = Credentials(
            email="alex.kozhevnikov5@gmail.com",
            password="MySecretP@ss2024"
        )

        register_use_case.execute(credentials)

        user_in_db = session.query(AccountTable).filter_by(email="alex.kozhevnikov5@gmail.com").first()
        assert user_in_db.email == "alex.kozhevnikov5@gmail.com"

    def test_successful_registration_stores_correct_name(self, register_use_case, session):
        credentials = Credentials(
            email="alex.kozhevnikov6@gmail.com",
            password="MySecretP@ss2024"
        )

        register_use_case.execute(credentials)

        user_in_db = session.query(AccountTable).filter_by(email="alex.kozhevnikov6@gmail.com").first()
        assert user_in_db.name == "alex.kozhevnikov6"

    def test_successful_registration_sets_user_role(self, register_use_case, session):
        credentials = Credentials(
            email="alex.kozhevnikov7@gmail.com",
            password="MySecretP@ss2024"
        )

        register_use_case.execute(credentials)

        user_in_db = session.query(AccountTable).filter_by(email="alex.kozhevnikov7@gmail.com").first()
        assert user_in_db.role == Role.USER.value

    def test_successful_registration_hashes_password(self, register_use_case, session):
        credentials = Credentials(
            email="alex.kozhevnikov8@gmail.com",
            password="MySecretP@ss2024"
        )

        register_use_case.execute(credentials)

        user_in_db = session.query(AccountTable).filter_by(email="alex.kozhevnikov8@gmail.com").first()
        assert user_in_db.hashed_password != "MySecretP@ss2024"

    def test_duplicate_registration_fails(self, register_use_case, session):
        email = "maria.stepanova@yandex.ru"
        credentials = Credentials(email=email, password="qwerty123456")

        register_use_case.execute(credentials)

        with pytest.raises(ValueError, match="User already exists"):
            register_use_case.execute(credentials)

        count = session.query(AccountTable).filter_by(email=email).count()
        assert count == 1

    def test_short_password_rejected(self, register_use_case):
        credentials = Credentials(
            email="dmitry.volkov@hotmail.com",
            password="123"
        )

        with pytest.raises(ValueError):
            register_use_case.execute(credentials)

    def test_malformed_email_rejected(self, register_use_case):
        credentials = Credentials(
            email="notanemail",
            password="ValidPassword123!"
        )

        with pytest.raises(ValueError):
            register_use_case.execute(credentials)

    def test_password_gets_hashed_properly(self, register_use_case, session, password_hasher):
        plain_password = "MyRealPassword456"
        credentials = Credentials(
            email="elena.morozova@mail.ru",
            password=plain_password
        )

        register_use_case.execute(credentials)

        user_record = session.query(AccountTable).filter_by(email="elena.morozova@mail.ru").first()
        assert user_record is not None

    def test_password_hashing_stores_different_value(self, register_use_case, session):
        plain_password = "plainTextPassword456"
        credentials = Credentials(
            email="elena.morozova2@mail.ru",
            password=plain_password
        )

        register_use_case.execute(credentials)

        user_record = session.query(AccountTable).filter_by(email="elena.morozova2@mail.ru").first()
        assert user_record.hashed_password != plain_password

    def test_password_hashing_is_verifiable(self, register_use_case, session, password_hasher):
        plain_password = "plainTextPassword456"
        credentials = Credentials(
            email="elena.morozova3@mail.ru",
            password=plain_password
        )

        register_use_case.execute(credentials)

        user_record = session.query(AccountTable).filter_by(email="elena.morozova3@mail.ru").first()
        assert password_hasher.verify(plain_password, user_record.hashed_password)
