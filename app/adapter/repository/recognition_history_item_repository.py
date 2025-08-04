import json
from datetime import datetime
from typing import Optional, List

from adapter.model.recognition_history_item_table import RecognitionHistoryItemTable
from interface.recognition_history_item_repository_interface import RecognitionHistoryItemRepositoryInterface
from model.ml_task import MLTask, TaskStatus
from model.recognition_history_item import RecognitionHistoryItem


class RecognitionHistoryItemRepository(RecognitionHistoryItemRepositoryInterface):
    def __init__(self, session_factory):
        self._session = session_factory

    @staticmethod
    def _task_to_json(task: MLTask) -> str:
        return json.dumps({
            'id': task.id,
            'user_id': task.user_id,
            'image_id': task.image_id,
            'model_name': task.model_name,
            'created_at': task.created_at.isoformat(),
            'status': task.status.value,
            'result': None if task.result is None else str(task.result),
        })

    @staticmethod
    def _task_from_json(payload: str) -> MLTask:
        d = json.loads(payload)
        return MLTask(
            user_id=d['user_id'],
            image_id=d['image_id'],
            model_name=d['model_name'],
            created_at=datetime.fromisoformat(d['created_at']),
            status=TaskStatus(d['status']),
            result=d.get('result'),
            id=d['id'],
        )

    @classmethod
    def _row_to_item(cls, row: RecognitionHistoryItemTable) -> RecognitionHistoryItem:
        return RecognitionHistoryItem(
            id=row.id,
            user_id=row.user_id,
            task=cls._task_from_json(row.task_json),
            transaction_id=row.transaction_id,
            execution_time_ms=row.execution_time_ms,
        )

    def add_item(self, item: RecognitionHistoryItem) -> int:
        with self._session.begin() as s:
            row = RecognitionHistoryItemTable(
                user_id=item.user_id,
                transaction_id=item.transaction_id,
                execution_time_ms=item.execution_time_ms,
                task_json=self._task_to_json(item.task),
            )
            s.add(row)
            s.flush()
            return row.id

    def get_by_id(self, item_id: int) -> Optional[RecognitionHistoryItem]:
        with self._session() as s:
            row = s.get(RecognitionHistoryItemTable, item_id)
            return self._row_to_item(row) if row else None

    def get_by_user_id(self, user_id: int) -> List[RecognitionHistoryItem]:
        with self._session() as s:
            rows = s.query(RecognitionHistoryItemTable).filter_by(user_id=user_id).all()
            return [self._row_to_item(r) for r in rows]

    def get_by_transaction_id(self, transaction_id: int) -> Optional[RecognitionHistoryItem]:
        with self._session() as s:
            row = s.query(RecognitionHistoryItemTable).filter_by(transaction_id=transaction_id).first()
            return self._row_to_item(row) if row else None

    def exists(self, item_id: int) -> bool:
        with self._session() as s:
            return s.get(RecognitionHistoryItemTable, item_id) is not None
