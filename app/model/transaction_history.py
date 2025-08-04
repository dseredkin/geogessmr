from dataclasses import dataclass

from model.Transaction import Transaction


@dataclass(frozen=True)
class TransactionHistory:
    transactions: list[Transaction]
