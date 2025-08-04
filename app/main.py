import logging
from contextlib import asynccontextmanager
from functools import lru_cache
from typing import Dict

import uvicorn
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from adapter.model.base import Base
from adapter.repository.account_repository import AccountRepository
from adapter.repository.balance_repository import BalanceRepository
from adapter.repository.condition_repository import ConditionRepository
from adapter.repository.transaction_repository import TransactionRepository
from interface.account_repository_interface import AccountRepositoryInterface
from interface.balance_repository_interface import BalanceRepositoryInterface
from interface.condition_repository_interface import ConditionRepositoryInterface
from interface.transaction_repository_interface import TransactionRepositoryInterface
from model.credentials import Credentials
from service.password_hasher import PasswordHasher
from settings import Settings
from usecase.register_account_use_case import RegisterAccountUseCase

logging.basicConfig(level=logging.INFO, format="%(asctime)s — %(name)s — %(levelname)s — %(message)s")
logger = logging.getLogger(__name__)


@lru_cache
def get_settings() -> Settings:
    return Settings()


@lru_cache
def get_engine():
    s = get_settings()
    db_url = f"postgresql://{s.postgres_user}:{s.postgres_password}@{s.postgres_host}:{s.postgres_port}/{s.postgres_db}"
    return create_engine(db_url, pool_pre_ping=True)


@lru_cache
def get_sessionmaker():
    return sessionmaker(bind=get_engine())


def get_account_repository(session_factory=Depends(get_sessionmaker)) -> AccountRepositoryInterface:
    return AccountRepository(session_factory)


def get_balance_repository(session_factory=Depends(get_sessionmaker)) -> BalanceRepositoryInterface:
    return BalanceRepository(session_factory)


def get_transaction_repository(session_factory=Depends(get_sessionmaker)) -> TransactionRepositoryInterface:
    return TransactionRepository(session_factory)


def get_condition_repository(session_factory=Depends(get_sessionmaker)) -> ConditionRepositoryInterface:
    return ConditionRepository(session_factory)


def get_password_hasher() -> PasswordHasher:
    return PasswordHasher()


def get_register_usecase(
        repo: AccountRepositoryInterface = Depends(get_account_repository),
        hasher: PasswordHasher = Depends(get_password_hasher),
) -> RegisterAccountUseCase:
    return RegisterAccountUseCase(repo, hasher)


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        Base.metadata.create_all(get_engine())
    except Exception:
        logger.exception("Failed to initialize demo data")
    yield


app = FastAPI(lifespan=lifespan)


class SignUpRequest(BaseModel):
    email: str
    password: str


@app.get("/health")
async def health_check() -> Dict[str, str]:
    logger.info("health_check ok")
    return {"status": "healthy"}


@app.post("/sign_in")
async def sign_in(req: SignUpRequest, usecase: RegisterAccountUseCase = Depends(get_register_usecase)):
    try:
        credentials = Credentials(email=str(req.email), password=req.password)
        usecase.execute(credentials)
        return {"message": "Пользователь успешно добавлен"}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/sign_up")
async def sign_up(req: SignUpRequest, usecase: RegisterAccountUseCase = Depends(get_register_usecase)):
    try:
        credentials = Credentials(email=str(req.email), password=req.password)
        account = usecase.execute(credentials)
        # TODO: Пока что возвращаем просто пользователя, в следующем задании добавить токены, когда появится
        # взаимодействие
        return {"id": account.id, "email": account.email, "name": account.name, "role": account.role.name}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    logger.warning("HTTPException: %s %s", exc.detail, request.url)
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


if __name__ == "__main__":
    s = get_settings()
    uvicorn.run(s.app_name, host=s.app_host, port=s.app_port, reload=s.app_reload)
