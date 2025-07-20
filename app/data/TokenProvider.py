from abc import ABC, abstractmethod
from datetime import timedelta

from app.model.AuthToken import AuthToken


# Возвращает новый токен, по которому пользователь будет к нам обращаться
class TokenProvider(ABC):
    @abstractmethod
    def create(self, account_id: str, ttl: timedelta | None = None) -> AuthToken:
        pass
