from abc import ABC, abstractmethod
from typing import Optional

from model.condition import Condition


class ConditionRepositoryInterface(ABC):
    @abstractmethod
    def get_by_user_id(self, user_id: int) -> Optional[Condition]:
        pass
