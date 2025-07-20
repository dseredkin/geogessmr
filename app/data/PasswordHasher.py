from abc import ABC, abstractmethod


# Делает какое-нибудь хэширование, чтобы пароль не хранился в открытом виде
class PasswordHasher(ABC):
    @abstractmethod
    def hash(self, plain_password: str) -> str:
        pass

    @abstractmethod
    def verify(self, plain_password: str, hashed_password: str) -> bool:
        pass
