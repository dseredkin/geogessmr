from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class AuthToken:
    value: str
    expires_at: datetime
