from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from enum import Enum


class TransactionType(Enum):
    CREDIT = "CREDIT"
    DEBIT = "DEBIT"


@dataclass(frozen=True)
class Transaction:
    amount: Decimal
    balance_id: int
    task_id: int | None
    timestamp: datetime
    transaction_type: TransactionType | None = None
    id: int | None = None

    def __post_init__(self):
        if self.transaction_type is None:
            object.__setattr__(self, 'transaction_type', TransactionType.DEBIT if self.amount < 0 else TransactionType.CREDIT)
