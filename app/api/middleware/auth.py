from di.dependencies import get_jwt_service
from fastapi import HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from service.jwt_service import JWTService

security = HTTPBearer()


def get_current_user(
        credentials: HTTPAuthorizationCredentials = Depends(security),
        jwt_service: JWTService = Depends(get_jwt_service)
) -> dict:
    token = credentials.credentials
    payload = jwt_service.verify_token(token)
    if payload is None:
        raise HTTPException(status_code=401, detail="Invalid token")

    user_id = payload.get("sub")
    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid token")

    try:
        user_id_int = int(user_id)
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid token")

    return {
        "user_id": user_id_int,
        "email": payload.get("email"),
        "role": payload.get("role")
    }


def get_current_user_id(current_user: dict = Depends(get_current_user)) -> int:
    return current_user["user_id"]
