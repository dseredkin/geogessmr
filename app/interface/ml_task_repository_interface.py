from abc import ABC, abstractmethod
from typing import Optional, List, Union

from model.ml_task import MLTask, TaskStatus


class MLTaskRepositoryInterface(ABC):
    @abstractmethod
    def add_task(self, task: MLTask) -> int:
        pass

    @abstractmethod
    def get_by_id(self, task_id: int) -> Optional[MLTask]:
        pass

    @abstractmethod
    def get_by_user_id(self, user_id: int) -> List[MLTask]:
        pass

    @abstractmethod
    def update_status(self, task_id: int, status: Union[TaskStatus, int], result=None) -> None:
        pass

    @abstractmethod
    def exists(self, task_id: int) -> bool:
        pass
