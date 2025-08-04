from typing import Optional

from adapter.model.condition_table import ConditionTable
from interface.condition_repository_interface import ConditionRepositoryInterface
from model.condition import Condition
from sqlalchemy import select
from sqlalchemy.orm import sessionmaker


class ConditionRepository(ConditionRepositoryInterface):
    def __init__(self, session_factory: sessionmaker):
        self._session = session_factory

    def get_by_user_id(self, user_id: int) -> Optional[Condition]:
        with self._session() as s:
            row = s.scalar(select(ConditionTable).where(ConditionTable.user_id == user_id))
            return None if row is None else Condition(
                user_id=row.user_id,
                cost_per_request=row.cost_per_request,
                max_request_count_per_month=row.max_request_count_per_month
            )
