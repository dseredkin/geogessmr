from datetime import datetime, timedelta
from typing import Optional, Dict, Any

import jwt
from settings import Settings


class JWTService:
    def __init__(self, settings: Settings):
        self.settings = settings

    def create_access_token(self, data: Dict[str, Any]) -> tuple[str, datetime]:
        to_encode = data.copy()
        expire = datetime.now() + timedelta(minutes=self.settings.jwt_expire_minutes)
        to_encode.update({"exp": expire})

        encoded_jwt = jwt.encode(
            to_encode,
            self.settings.jwt_secret_key,
            algorithm=self.settings.jwt_algorithm
        )

        return encoded_jwt, expire

    def verify_token(self, token: str) -> Optional[Dict[str, Any]]:
        try:
            payload = jwt.decode(
                token,
                self.settings.jwt_secret_key,
                algorithms=[self.settings.jwt_algorithm]
            )
            return payload
        except jwt.ExpiredSignatureError:
            return None
        except jwt.JWTError:
            return None

    def get_user_id_from_token(self, token: str) -> Optional[int]:
        payload = self.verify_token(token)
        if payload:
            user_id = payload.get("sub")
            if user_id:
                try:
                    return int(user_id)
                except ValueError:
                    return None
        return None
