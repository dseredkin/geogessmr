from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class Balance:
    owner_id: int
    amount: Decimal
    id: int | None = None
