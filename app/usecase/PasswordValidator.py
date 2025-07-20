from app.usecase.CredentialsValidator import CredentialsValidator


class PasswordValidator(CredentialsValidator):
    def validate(self, value: str) -> None:
        if len(value) < 10:
            raise ValueError("Пароль не меньше 10 символов")
