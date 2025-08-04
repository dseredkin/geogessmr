from usecase.credentials_validator import CredentialsValidator


class PasswordValidator(CredentialsValidator):
    def validate(self, value: str) -> None:
        if len(value) < 10:
            raise ValueError("Password must be at least 10 characters")
