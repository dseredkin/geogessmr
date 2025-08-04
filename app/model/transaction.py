from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from enum import Enum


class TransactionType(Enum):
    CREDIT = 1
    DEBIT = 2


@dataclass(frozen=True)
class Transaction:
    amount: Decimal
    balance_id: int
    task_id: int | None
    timestamp: datetime
    id: int | None = None

    @property
    def transaction_type(self) -> TransactionType:
        return TransactionType.DEBIT if self.amount < 0 else TransactionType.CREDIT
