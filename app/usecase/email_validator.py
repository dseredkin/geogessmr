from usecase.credentials_validator import CredentialsValidator


class EmailValidator(CredentialsValidator):
    def validate(self, value: str) -> None:
        if "@" not in value:
            raise ValueError("Invalid email address")
