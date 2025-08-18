from api.middleware.auth import get_current_user_id
from api.schemas.balance import (
    BalanceResponse, TopUpRequest, WithdrawRequest,
    TransactionResponse, BalanceHistoryResponse
)
from di.dependencies import (
    get_balance_repository, get_transaction_repository,
    get_top_up_balance_usecase, get_withdraw_balance_usecase
)
from fastapi import APIRouter, HTTPException, Depends
from interface.balance_repository_interface import BalanceRepositoryInterface
from interface.transaction_repository_interface import TransactionRepositoryInterface
from usecase.top_up_balance_use_case import TopUpBalanceUseCase
from usecase.withdraw_balance_use_case import WithdrawBalanceUseCase

router = APIRouter(prefix="/balance", tags=["Balance"])


@router.get("/", response_model=BalanceResponse)
async def get_balance(
        user_id: int = Depends(get_current_user_id),
        balance_repo: BalanceRepositoryInterface = Depends(get_balance_repository)
):
    try:
        balance = balance_repo.get_by_owner_id(user_id)

        if not balance:
            raise HTTPException(status_code=404, detail="User balance not found")

        return BalanceResponse(
            id=balance.id,
            owner_id=balance.owner_id,
            amount=balance.amount
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/topup", response_model=BalanceResponse)
async def top_up_balance(
        request: TopUpRequest,
        user_id: int = Depends(get_current_user_id),
        topup_usecase: TopUpBalanceUseCase = Depends(get_top_up_balance_usecase),
        balance_repo: BalanceRepositoryInterface = Depends(get_balance_repository)
):
    try:
        topup_usecase.execute(request.amount, user_id)

        balance = balance_repo.get_by_owner_id(user_id)

        return BalanceResponse(
            id=balance.id,
            owner_id=balance.owner_id,
            amount=balance.amount
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/withdraw", response_model=BalanceResponse)
async def withdraw_balance(
        request: WithdrawRequest,
        user_id: int = Depends(get_current_user_id),
        withdraw_usecase: WithdrawBalanceUseCase = Depends(get_withdraw_balance_usecase),
        balance_repo: BalanceRepositoryInterface = Depends(get_balance_repository)
):
    try:
        withdraw_usecase.execute(request.amount, user_id)

        balance = balance_repo.get_by_owner_id(user_id)

        return BalanceResponse(
            id=balance.id,
            owner_id=balance.owner_id,
            amount=balance.amount
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/history", response_model=BalanceHistoryResponse)
async def get_balance_history(
        user_id: int = Depends(get_current_user_id),
        balance_repo: BalanceRepositoryInterface = Depends(get_balance_repository),
        transaction_repo: TransactionRepositoryInterface = Depends(get_transaction_repository)
):
    try:
        balance = balance_repo.get_by_owner_id(user_id)
        if not balance:
            raise HTTPException(status_code=404, detail="User balance not found")

        transactions = transaction_repo.get_by_balance_id(balance.id)

        balance_response = BalanceResponse(
            id=balance.id,
            owner_id=balance.owner_id,
            amount=balance.amount
        )

        transaction_responses = [
            TransactionResponse(
                id=tx.id,
                amount=tx.amount,
                balance_id=tx.balance_id,
                task_id=tx.task_id,
                timestamp=tx.timestamp,
                transaction_type=tx.transaction_type.name if tx.transaction_type else "UNKNOWN"
            )
            for tx in transactions
        ]

        return BalanceHistoryResponse(
            balance=balance_response,
            transactions=transaction_responses
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
