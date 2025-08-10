from abc import ABC, abstractmethod
from typing import List


class TaskQueuePublisherInterface(ABC):
    @abstractmethod
    def publish_task(self, task_id: int, image_id: str, choices: List[str]):
        pass
