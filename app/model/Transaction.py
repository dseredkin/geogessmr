from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from enum import Enum


class TransactionType(Enum):
    CREDIT = 1
    DEBIT = 2


@dataclass(frozen=True)
class Transaction:
    id: str
    amount: Decimal
    balance_id: str
    # Номер ML задачи
    task_id: str
    timestamp: datetime

    @property
    def transaction_type(self) -> TransactionType:
        return TransactionType.DEBIT if self.amount < 0 else TransactionType.CREDIT
