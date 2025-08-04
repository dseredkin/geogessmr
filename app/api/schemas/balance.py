from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field


class BalanceResponse(BaseModel):
    id: int = Field(..., description="Balance ID")
    owner_id: int = Field(..., description="Balance owner ID")
    amount: Decimal = Field(..., description="Current balance amount")


class TopUpRequest(BaseModel):
    amount: Decimal = Field(..., gt=0, description="Top-up amount")


class WithdrawRequest(BaseModel):
    amount: Decimal = Field(..., gt=0, description="Withdrawal amount")


class TransactionResponse(BaseModel):
    id: int = Field(..., description="Transaction ID")
    amount: Decimal = Field(..., description="Transaction amount")
    balance_id: int = Field(..., description="Balance ID")
    task_id: int | None = Field(None, description="Task ID (null for balance operations)")
    timestamp: datetime = Field(..., description="Transaction timestamp")
    transaction_type: str = Field(..., description="Transaction type (CREDIT/DEBIT)")


class BalanceHistoryResponse(BaseModel):
    balance: BalanceResponse = Field(..., description="Current balance")
    transactions: list[TransactionResponse] = Field(..., description="Transaction history")
