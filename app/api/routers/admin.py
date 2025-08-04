from typing import List

from api.schemas.balance import BalanceResponse
from api.schemas.common import SuccessResponse
from api.schemas.prediction import MLTaskResponse
from di.dependencies import (
    get_account_repository, get_balance_repository, get_ml_task_repository,
    get_condition_repository, get_initialize_demo_data_usecase
)
from fastapi import APIRouter, HTTPException, Depends
from interface.account_repository_interface import AccountRepositoryInterface
from interface.balance_repository_interface import BalanceRepositoryInterface
from interface.condition_repository_interface import ConditionRepositoryInterface
from interface.ml_task_repository_interface import MLTaskRepositoryInterface
from usecase.initialize_demo_data_use_case import InitializeDemoDataUseCase

router = APIRouter(prefix="/admin", tags=["Administration"])


@router.post("/initialize-demo", response_model=SuccessResponse)
async def initialize_demo_data(
        init_usecase: InitializeDemoDataUseCase = Depends(get_initialize_demo_data_usecase)
):
    try:
        init_usecase.execute()

        return SuccessResponse(
            message="Demo data successfully initialized"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
