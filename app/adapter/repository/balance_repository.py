from decimal import Decimal
from typing import Optional

from adapter.model.balance_table import BalanceTable
from interface.balance_repository_interface import BalanceRepositoryInterface
from model.balance import Balance
from sqlalchemy import select
from sqlalchemy.orm import sessionmaker


class BalanceRepository(BalanceRepositoryInterface):
    def __init__(self, session_factory: sessionmaker):
        self._session = session_factory

    def add_balance(self, balance: Balance) -> int | None:
        with self._session.begin() as s:
            row = BalanceTable(
                owner_id=balance.owner_id,
                amount=balance.amount,
            )
            s.add(row)
            s.flush()
            return row.id

    def get_by_id(self, balance_id: int) -> Optional[Balance]:
        with self._session() as s:
            row = s.get(BalanceTable, balance_id)
            return None if row is None else Balance(owner_id=row.owner_id, amount=row.amount, id=row.id)

    def get_by_owner_id(self, owner_id: int) -> Optional[Balance]:
        with self._session() as s:
            row = s.scalar(select(BalanceTable).where(BalanceTable.owner_id == owner_id))
            return None if row is None else Balance(owner_id=row.owner_id, amount=row.amount, id=row.id)

    def update_amount(self, balance_id: int, new_amount: Decimal) -> None:
        with self._session.begin() as s:
            if row := s.get(BalanceTable, balance_id):
                row.amount = new_amount

    def exists(self, balance_id: int) -> bool:
        with self._session() as s:
            return s.get(BalanceTable, balance_id) is not None
