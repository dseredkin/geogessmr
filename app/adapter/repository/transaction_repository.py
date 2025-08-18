from typing import Optional, List

from adapter.model.transaction_table import TransactionTable
from interface.transaction_repository_interface import TransactionRepositoryInterface
from model.transaction import Transaction
from sqlalchemy import select
from sqlalchemy.orm import sessionmaker


class TransactionRepository(TransactionRepositoryInterface):
    def __init__(self, session_factory: sessionmaker):
        self.Session = session_factory

    def add_transaction(self, tx: Transaction) -> int:
        with self.Session.begin() as s:
            row = TransactionTable(
                amount=tx.amount,
                balance_id=tx.balance_id,
                task_id=tx.task_id,
                timestamp=tx.timestamp,
                transaction_type=tx.transaction_type,
            )
            s.add(row)
            s.flush()
            return row.id

    @staticmethod
    def _to_domain(row: TransactionTable) -> Transaction:
        return Transaction(
            id=row.id,
            amount=row.amount,
            balance_id=row.balance_id,
            task_id=row.task_id,
            timestamp=row.timestamp,
            transaction_type=row.transaction_type,
        )

    def get_by_id(self, transaction_id: int) -> Optional[Transaction]:
        with self.Session() as s:
            row = s.get(TransactionTable, transaction_id)
            return None if row is None else self._to_domain(row)

    def get_by_balance_id(self, balance_id: int) -> List[Transaction]:
        with self.Session() as s:
            rows = s.scalars(select(TransactionTable).where(TransactionTable.balance_id == balance_id)).all()
            return [self._to_domain(r) for r in rows]

    def get_by_task_id(self, task_id: int) -> Optional[Transaction]:
        with self.Session() as s:
            row = s.scalar(select(TransactionTable).where(TransactionTable.task_id == task_id))
            return None if row is None else self._to_domain(row)

    def exists(self, transaction_id: int) -> bool:
        with self.Session() as s:
            return s.scalar(select(TransactionTable.id).where(TransactionTable.id == transaction_id)) is not None
