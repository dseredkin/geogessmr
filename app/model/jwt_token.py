from datetime import datetime


class JWTToken:
    def __init__(self, token: str, expires_at: datetime, user_id: int):
        self.token = token
        self.expires_at = expires_at
        self.user_id = user_id
