import json
from typing import List, Optional, Union

from adapter.model.ml_task_table import MLTaskTable
from interface.ml_task_repository_interface import MLTaskRepositoryInterface
from model.ml_task import MLTask, TaskStatus
from model.prediction import Prediction


class MLTaskRepository(MLTaskRepositoryInterface):
    def __init__(self, session_factory):
        self._session = session_factory

    @staticmethod
    def _serialize(res):
        if not res:
            return None
        payload = res.__dict__ if hasattr(res, "__dict__") else str(res)
        return json.dumps(payload)

    @staticmethod
    def _to_task(row: MLTaskTable) -> MLTask:
        deserialized_result = None
        if row.result:
            try:
                data = json.loads(row.result)
                location_name = data.get("location_name") if isinstance(data, dict) else None
                if location_name:
                    deserialized_result = Prediction(location_name=location_name)
            except Exception:
                deserialized_result = None

        return MLTask(
            id=row.id,
            user_id=row.user_id,
            image_id=row.image_id,
            model_name=row.model_name,
            created_at=row.created_at,
            status=TaskStatus(row.status),
            result=deserialized_result,
        )

    def add_task(self, task: MLTask) -> int:
        with self._session.begin() as s:
            row = MLTaskTable(
                user_id=task.user_id,
                image_id=task.image_id,
                model_name=task.model_name,
                created_at=task.created_at,
                status=task.status.value,
                result=self._serialize(task.result),
            )
            s.add(row)
            s.flush()
            return row.id

    def get_by_id(self, task_id: int) -> Optional[MLTask]:
        with self._session() as s:
            row = s.get(MLTaskTable, task_id)
            return self._to_task(row) if row else None

    def get_by_user_id(self, user_id: int) -> List[MLTask]:
        with self._session() as s:
            rows = s.query(MLTaskTable).filter_by(user_id=user_id).all()
            return [self._to_task(r) for r in rows]

    def update_status(self, task_id: int, status: Union[TaskStatus, int], result=None) -> None:
        with self._session.begin() as s:
            row = s.get(MLTaskTable, task_id)
            if not row:
                return
            row.status = status.value if hasattr(status, "value") else status
            if result is not None:
                row.result = self._serialize(result)

    def exists(self, task_id: int) -> bool:
        with self._session() as s:
            return s.get(MLTaskTable, task_id) is not None
