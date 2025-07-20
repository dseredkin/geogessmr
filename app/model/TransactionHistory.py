from dataclasses import dataclass

from app.model.Transaction import Transaction


@dataclass(frozen=True)
class TransactionHistory:
    transactions: list[Transaction]
