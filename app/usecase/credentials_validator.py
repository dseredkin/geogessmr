from abc import ABC, abstractmethod


# Общий класс для того, чтообы валидировать данные для регистрации
class CredentialsValidator(ABC):

    @abstractmethod
    def validate(self, value) -> None:
        pass
