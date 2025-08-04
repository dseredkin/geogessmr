from typing import Optional

from adapter.model.account_table import AccountTable
from interface.account_repository_interface import AccountRepositoryInterface
from model.account import Account, Role
from sqlalchemy import select
from sqlalchemy.orm import sessionmaker


class AccountRepository(AccountRepositoryInterface):
    def __init__(self, session_factory: sessionmaker):
        self._session = session_factory

    def add_account(self, account: Account, hashed_password: str) -> int:
        with self._session.begin() as s:
            row = AccountTable(
                name=account.name,
                email=account.email,
                role=account.role.value,
                creation_date=account.creation_date,
                hashed_password=hashed_password,
            )
            s.add(row)
            s.flush()
            return row.id

    @staticmethod
    def _to_domain(row: AccountTable) -> Account:
        return Account(
            id=row.id,
            name=row.name,
            email=row.email,
            role=Role(row.role),
            creation_date=row.creation_date,
        )

    def get_by_email(self, email: str) -> Optional[Account]:
        with self._session() as s:
            row = s.scalar(select(AccountTable).where(AccountTable.email == email))
            return None if row is None else self._to_domain(row)

    def get_by_id(self, account_id: int) -> Optional[Account]:
        with self._session() as s:
            row = s.get(AccountTable, account_id)
            return None if row is None else self._to_domain(row)

    def get_hashed_password(self, email: str) -> Optional[str]:
        with self._session() as s:
            return s.scalar(
                select(AccountTable.hashed_password).where(AccountTable.email == email)
            )

    def exists(self, email: str) -> bool:
        with self._session() as s:
            return s.scalar(select(AccountTable.id).where(AccountTable.email == email)) is not None
