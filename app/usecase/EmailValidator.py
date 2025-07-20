from app.usecase.CredentialsValidator import CredentialsValidator


class EmailValidator(CredentialsValidator):
    def validate(self, value: str) -> None:
        if "@" not in value:
            raise ValueError("Неверный адрес почты")
