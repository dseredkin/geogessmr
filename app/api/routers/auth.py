from api.schemas.auth import SignUpRequest, SignInRequest, AuthTokenResponse, SignUpResponse, UserResponse
from di.dependencies import get_register_account_usecase, get_login_account_usecase
from fastapi import APIRouter, HTTPException, Depends
from model.credentials import Credentials
from usecase.login_account_use_case import LoginAccountUseCase
from usecase.register_account_use_case import RegisterAccountUseCase

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/signup", response_model=AuthTokenResponse, status_code=201)
async def sign_up(
        request: SignUpRequest,
        register_usecase: RegisterAccountUseCase = Depends(get_register_account_usecase)
):
    try:
        credentials = Credentials(email=request.email, password=request.password)
        jwt_token = register_usecase.execute(credentials)

        return AuthTokenResponse(
            token=jwt_token.token,
            expires_at=jwt_token.expires_at
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/signin", response_model=AuthTokenResponse)
async def sign_in(
        request: SignInRequest,
        login_usecase: LoginAccountUseCase = Depends(get_login_account_usecase)
):
    try:
        credentials = Credentials(email=request.email, password=request.password)
        jwt_token = login_usecase.execute(credentials)

        return AuthTokenResponse(
            token=jwt_token.token,
            expires_at=jwt_token.expires_at
        )

    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
