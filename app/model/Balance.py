from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class Balance:
    id: str
    owner_id: str
    amount: Decimal
